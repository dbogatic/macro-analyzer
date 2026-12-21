"""News and report contracts — all synthetic, no external credentials required."""
import json
from datetime import datetime, timezone
from types import SimpleNamespace

from data.news_intelligence import normalize_headlines, fetch_recent_news
from llm.evidence_shock import (
    classify_shock_evidence, unassessed, validate_assessment,
)
from llm.monitor_report import (
    build_monitor_evidence, create_monitor_report, deterministic_report,
)


NOW = datetime(2026, 12, 16, 18, 0, tzinfo=timezone.utc)


def _raw(title, source, date="2026-12-16T16:00:00Z", url=None):
    return {
        "title": title,
        "source": {"name": source},
        "publishedAt": date,
        "url": url or f"https://example.org/news/{title.replace(' ', '-')}",
        "description": "Reported event, not independently confirmed.",
    }


def _headlines():
    return normalize_headlines([
        _raw("Pipeline shut down", "Publisher A"),
        _raw("Refinery supply interruption", "Publisher B"),
    ], now=NOW)


def _indicators():
    return [{
        "key": "wti_oil", "label": "WTI spot oil", "value": 76.4,
        "unit": "USD/bbl", "change_3m": 3.2, "change_12m": 4.0,
        "observation_date": "2026-12-15", "status": "available",
        "publisher": "EIA via FRED",
        "source_url": "https://fred.stlouisfed.org/series/DCOILWTICO",
        "notes": "Observed spot price",
    }]


def test_news_normalization_filters_stale_future_removed_and_invalid_urls():
    data = normalize_headlines([
        _raw("Pipeline shut down", "Publisher A"),
        _raw("Pipeline shut down", "Publisher A"),  # same URL
        _raw("[Removed]", "Publisher A"),
        _raw("Old report", "Publisher A", "2026-11-01T00:00:00Z"),
        _raw("Future news", "Publisher A", "2026-12-18T00:00:00Z"),
        _raw("Broken url", "Publisher A", url="javascript:alert(1)"),
        _raw("Refinery supply interruption", "Publisher B"),
    ], now=NOW)
    assert [a["id"] for a in data] == ["N1", "N2"]
    assert {a["source"] for a in data} == {"Publisher A", "Publisher B"}


def test_news_fetch_filters_7_days_and_supports_keywords():
    class FakeClient:
        def get_everything(self, **kwargs):
            self.params = kwargs
            return {"status": "ok", "articles": [
                _raw("Hormuz update today", "Publisher A"),
                _raw("Old", "Publisher B", "2026-12-01T12:00:00Z"),
            ]}
    client = FakeClient()
    news = fetch_recent_news(
        "fake", keywords=["Hormuz"], now=NOW, client=client, limit=5
    )
    assert len(news) == 1
    assert news[0]["published"] == "2026-12-16"
    assert "Hormuz" in client.params["q"]
    assert client.params["from_param"] == "2026-12-09"


def _raw_event(**overrides):
    base = {
        "title": "Regional pipeline threat",
        "shock_types": ["Energy supply"],
        "severity": "Moderate",
        "status": "Emerging threat",
        "channels": ["Inflation", "Trade/production"],
        "confidence": "Low",
        "reason": "Publisher reported a supply threat; no operational outage confirmed.",
        "evidence_ids": ["N1"],
        "limitations": "Only one reporting source.",
    }
    return {**base, **overrides}


def _valid_assessment(**updates):
    raw = {
        "events": [_raw_event()],
        "summary": "One energy threat in sampled reports.",
    }
    return {**raw, **updates}


def test_no_news_cannot_mean_no_risk():
    result = classify_shock_evidence([], _indicators(), now=NOW)
    assert result["status"] == "Unassessed"
    assert result["events"] == []


def test_severe_requires_two_publishers_and_reported_disruption():
    raw = _valid_assessment(events=[_raw_event(
        severity="Severe", status="Reported disruption",
        confidence="Medium",
    )])
    assert validate_assessment(raw, _headlines(), now=NOW)["status"] == "Unassessed"
    raw["events"][0]["evidence_ids"] = ["N1", "N2"]
    result = validate_assessment(raw, _headlines(), now=NOW)
    assert result["events"][0]["severity"] == "Severe"
    assert {s["source"] for s in result["events"][0]["evidence"]} == {
        "Publisher A", "Publisher B",
    }
    raw["events"][0]["status"] = "Emerging threat"
    assert validate_assessment(raw, _headlines(), now=NOW)["status"] == "Unassessed"


def test_two_independent_events_with_multiple_categories():
    raw = _valid_assessment(events=[
        _raw_event(shock_types=["Energy supply", "Trade/supply chain"]),
        _raw_event(
            title="Regional credit-market strain",
            shock_types=["Financial system"],
            channels=["Credit availability", "Liquidity/financial stability"],
            status="Reported disruption",
            evidence_ids=["N2"], confidence="Medium",
        ),
    ])
    result = validate_assessment(raw, _headlines(), now=NOW)
    assert result["status"] == "Assessed"
    assert [x["id"] for x in result["events"]] == ["E1", "E2"]
    assert result["events"][0]["shock_types"] == [
        "Energy supply", "Trade/supply chain",
    ]
    assert result["events"][1]["channels"] == [
        "Credit availability", "Liquidity/financial stability",
    ]


def test_hallucinated_or_stale_article_ids_fail_closed():
    for ids in (["N999"], ["N1", "N1"]):
        raw = _valid_assessment(events=[_raw_event(evidence_ids=ids)])
        assert validate_assessment(raw, _headlines(), now=NOW)["status"] == "Unassessed"
    stale = validate_assessment(_valid_assessment(), _headlines(),
                                now=datetime(2027, 1, 1, tzinfo=timezone.utc))
    assert stale["status"] == "Unassessed"


def test_empty_event_list_does_not_mean_zero_world_risk():
    result = validate_assessment({"events": [], "summary": ""},
                                 _headlines(), now=NOW)
    assert result["status"] == "Assessed"
    assert result["events"] == []
    assert "No material" in result["reason"]


def test_model_parsing_multiple_events_with_fake_client():
    class FakeClient:
        def __init__(self):
            self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))
        def create(self, **kwargs):
            assert kwargs["response_format"] == {"type": "json_object"}
            import json
            return SimpleNamespace(choices=[
                SimpleNamespace(message=SimpleNamespace(
                    content=json.dumps(_valid_assessment())
                ))
            ])
    result = classify_shock_evidence(
        _headlines(), _indicators(), client=FakeClient(), now=NOW,
    )
    assert result["events"][0]["severity"] == "Moderate"
    assert result["events"][0]["method"] == "automated_news_classification"


def test_manual_event_override_is_distinguished_and_does_not_modify_other_events():
    from llm.evidence_shock import apply_manual_override
    raw = _valid_assessment(events=[
        _raw_event(), _raw_event(title="Credit stress", evidence_ids=["N2"],
                                shock_types=["Financial system"]),
    ])
    base = validate_assessment(raw, _headlines(), now=NOW)
    edited = apply_manual_override(
        base, event_id="E1", title="Manually reviewed pipeline event",
        shock_types=["Energy supply", "Trade/supply chain"],
        severity="Severe", status="Reported disruption",
        channels=["Inflation"], rationale="User judgment after external review.",
    )
    assert edited["events"][0]["method"] == "manual_override"
    assert edited["events"][0]["confidence"] == "Not independently assessed"
    assert edited["events"][1] == base["events"][1]
    assert base["events"][0]["severity"] == "Moderate"
    with __import__("pytest").raises(ValueError):
        apply_manual_override(
            base, event_id=None, title="No rationale", shock_types=["Energy supply"],
            severity="Moderate", status="Unclear",
            channels=[], rationale="",
        )


def test_short_long_source_linked_reports_and_constraints():
    from llm.constraint_analysis import validate_constraint_analysis
    headlines = _headlines()
    assessment = validate_assessment(_valid_assessment(), headlines, now=NOW)
    headlines[0]["description"] = "Energy ministry proposes export restrictions due to domestic costs."
    raw_constraints = {
        "items": [{
            "event_id": "E1", "applicable": True,
            "actor": "Energy ministry", "proposed_action": "proposes export restrictions",
            "action_evidence_ids": ["N1"],
            "constraints": [{
                "category": "Economic", "effect": "Limits",
                "strength": "Uncertain",
                "statement": "due to domestic costs",
                "evidence_ids": ["N1"],
            }],
            "counterevidence_ids": ["N2"],
            "conditional_outcomes": ["If export restrictions are delayed, impacts may differ."],
            "monitoring_triggers": ["Look for a signed policy announcement."],
        }],
    }
    constraints = validate_constraint_analysis(
        raw_constraints, assessment["events"], headlines, now=NOW,
    )
    evidence = build_monitor_evidence(
        _indicators(), headlines, assessment, now=NOW,
        constraint_analysis=constraints,
    )
    short, method = create_monitor_report(evidence, mode="short", use_ai=False)
    long, method2 = create_monitor_report(evidence, mode="long", use_ai=False)
    assert method == method2 == "deterministic"
    for text in (short, long):
        assert "Regional pipeline threat" in text
        assert "**Severity:** Moderate" in text
        assert "Energy supply" in text
        assert "Economic (Limits; Uncertain)" in text
        assert "https://fred.stlouisfed.org/series/DCOILWTICO" in text
        assert "https://example.org/news/" in text
    assert "Conditional outcome (not forecast)" not in short
    assert "Conditional outcome (not forecast)" in long
    assert "Financial-planning considerations" in long
    assert len(long) > len(short)


def test_unassessed_report_does_not_invent_events_or_constraints():
    assessment = unassessed("No current evidence")
    evidence = build_monitor_evidence(
        _indicators(), [], assessment, now=NOW,
    )
    for mode in ("short", "long"):
        report = deterministic_report(evidence, mode=mode)
        assert "**Assessment status:** Unassessed" in report
        assert "not evidence of zero real-world risk" in report


def test_ai_failure_returns_deterministic_source_linked_fallback():
    class BrokenClient:
        def __init__(self):
            self.responses = SimpleNamespace(create=self.create)
        def create(self, **kwargs):
            raise ValueError("Provider error")
    evidence = build_monitor_evidence(
        _indicators(), _headlines(), unassessed("No assessment"), now=NOW,
    )
    report, method = create_monitor_report(
        evidence, mode="short", use_ai=True, client=BrokenClient(),
    )
    assert method == "deterministic_fallback"
    assert "Automated narrative unavailable" in report
    assert "https://fred.stlouisfed.org/series/DCOILWTICO" in report


def test_news_ranking_precedes_limit_and_deduplicates_titles():
    articles = [
        _raw("Movie box office", "A"), _raw("Holiday gift guide", "B"),
        _raw("Oil supply disruption", "C"), _raw("Oil supply disruption!", "D"),
        _raw("Canal closure", "E"), _raw("Interest rates rise", "F"),
    ]
    client = SimpleNamespace(get_everything=lambda **kw: {"status": "ok", "articles": articles})
    result = fetch_recent_news("fake", now=NOW, client=client, keywords=["Canal"], limit=3)
    assert [(r["id"], r["title"]) for r in result] == [
        ("N1", "Canal closure"), ("N2", "Oil supply disruption"), ("N3", "Interest rates rise"),
    ]


def test_classifier_rejects_copied_prompt_text():
    for field, placeholder in [
        ("summary", "sample-limited overview"),
        ("reason", "reported facts and uncertainty"),
        ("limitations", "what is not independently established"),
    ]:
        raw = _valid_assessment()
        target = raw if field == "summary" else raw["events"][0]
        target[field] = placeholder
        assert validate_assessment(raw, _headlines(), now=NOW)["status"] == "Unassessed"


def _report_example():
    indicators = [
        dict(_indicators()[0], series_id="RECRISKUSP50", group="Recession nowcast",
             label="Published nowcast", value=0.0565, unit="%", change_3m=-0.0242,
             change_12m=-1.79, notes="", source_url="https://example.org/nowcast"),
        dict(_indicators()[0], series_id="DCOILWTICO", group="Energy"),
        dict(_indicators()[0], series_id="UNRATE", group="Labor market",
             label="Unemployment rate", unit="%", value=4.0, change_3m=-0.1),
    ]
    news = _headlines() + normalize_headlines([_raw("Unrelated update", "Publisher C")], now=NOW)
    news[-1]["id"] = "N3"
    return build_monitor_evidence(
        indicators, news, validate_assessment(_valid_assessment(), news, now=NOW), now=NOW,
    )


def _response(text):
    return SimpleNamespace(responses=SimpleNamespace(create=lambda **kw: SimpleNamespace(output_text=text)))


def test_ai_cannot_replace_observations_events_or_sources():
    questions = ["fuel", "reserves"]
    for mode, count in [("short", 1), ("long", 2)]:
        client = _response(json.dumps({"questions": questions[:count]}))
        report, method = create_monitor_report(_report_example(), mode=mode, client=client)
        assert method == "ai_draft"
        assert "commuting costs? [D2] [D3]" in report
        assert ("loss of income? [D1] [D3]" in report) == (mode == "long")
        assert "0.06%" in report and "-0.02 percentage points" in report
        assert "5.65%" not in report and r"\n" not in report
        assert "### E1" in report and "**N1**" in report
        # N2 is now an independently surfaced refinery interruption.
        assert "Watchlist" in report and "**N2**" in report and "**N3**" not in report
        assert "2026-12-16T18:00:00+00:00" in report
        assert "### Energy" in report if mode == "long" else "| Indicator |" in report


def test_invalid_ai_output_falls_back_with_correct_units():
    for text in [
        "The current published recession probability is 5.65%, down 2.42% [D1].",
        '{"questions":[{"ids":["D1","D2"],"question":"If RECRISKUSP50 is 5.65%, will DCOILWTICO rise?"}]}',
        '{"questions":[{"ids":["D1","E1"],"question":"If RECRISKUSP50 and E1 rise, what changes?"}]}',
    ]:
        report, method = create_monitor_report(_report_example(), mode="short", client=_response(text))
        assert method == "deterministic_fallback"
        assert "0.06%" in report and "5.65%" not in report and r"\n" not in report


def test_unsupported_severe_does_not_suppress_supported_event():
    raw = _valid_assessment(summary="Unsupported severe claim", events=[
        _raw_event(title="Excluded proposal", severity="Severe"),
        _raw_event(title="Supported report", evidence_ids=["N2"]),
    ])
    result = validate_assessment(raw, _headlines(), now=NOW)
    assert result["status"] == "Partially assessed"
    assert [(e["id"], e["title"]) for e in result["events"]] == [("E1", "Supported report")]
    assert "Unsupported severe claim" not in result["reason"]
    assert "two different publishers" in result["reason"]


def test_planning_diagnostics_do_not_echo_provider_output():
    for response, reason in [
        ("private data", "malformed planning questions"),
        ('{"questions":[]}', "Missing monitoring questions"),
    ]:
        report, method = create_monitor_report(_report_example(), mode="short", client=_response(response))
        assert method == "deterministic_fallback"
        assert reason in report and "private data" not in report


def test_long_report_distinguishes_levels_from_changes_and_excludes_stale_data():
    rows = [
        dict(_indicators()[0], series_id=code, value=value, change_3m=delta)
        for code, value, delta in [
            ("NFCI", -0.43, 0.10), ("DCOILWTICO", 77.73, -29.29),
            ("DCOILBRENTEU", 83.33, -47.47), ("GASREGW", 3.39, -0.93),
        ]
    ]
    evidence = build_monitor_evidence(rows, [], unassessed("No news"), now=NOW)
    report = deterministic_report(evidence, "long")
    assert "looser than their historical average. [D1]" in report
    assert "more than a year ago. [D2] [D3] [D4]" in report
    evidence["indicators"][0]["value"] = 0.1
    evidence["indicators"][2]["status"] = "stale"
    assert "How the signals fit together" not in deterministic_report(evidence, "long")


def test_report_five_triage_keeps_background_out_of_shock_list():
    news = normalize_headlines([
        _raw("Long-term unemployment rises among Black women", "A"),
        _raw("Senate approves chip export control bills, sends to House", "B"),
        _raw("Concerns about Taiwan military equipment", "C"),
    ], now=NOW)
    raw = _valid_assessment(events=[
        _raw_event(title=h["title"], evidence_ids=[h["id"]],
                   shock_types=["Trade/supply chain"], channels=["Trade/production"])
        for h in news
    ])
    result = validate_assessment(raw, news, now=NOW)
    assert [e["evidence_ids"] for e in result["events"]] == [["N2"]]
    assert [d["id"] for d in result["developments"]] == ["N1", "N3"]
    report = deterministic_report(build_monitor_evidence([], news, result, now=NOW), "long")
    assert "### Background developments" in report and "### E2" not in report
    assert "Check U.S. import lead times" in report
    for ref in ("N1", "N2", "N3"):
        assert f"**{ref}**" in report


def test_opinion_and_stock_picks_filtered_even_with_keywords():
    items = [_raw(t, "A") for t in (
        "Opinion: Why oil prices could rise", "Oil stocks to buy", "Oil refinery shutdown",
    )]
    client = SimpleNamespace(get_everything=lambda **kw: {"status": "ok", "articles": items})
    news = fetch_recent_news("fake", client=client, keywords=["oil"], now=NOW)
    assert [h["title"] for h in news] == ["Oil refinery shutdown"]


def test_hypothetical_closure_cannot_establish_disruption():
    news = normalize_headlines([_raw("Possible port closure", "A")], now=NOW)
    raw = _valid_assessment(events=[_raw_event(status="Reported disruption")])
    assert validate_assessment(raw, news, now=NOW)["events"] == []


def test_interpretations_are_individually_screened_and_cited():
    note = "Fuel costs could strain cash flow if employment weakens."
    payload = {"questions": ["fuel", "reserves"],
               "interpretations": [note, "A decline of 5.65% could happen [D999]."]}
    report, method = create_monitor_report(
        _report_example(), mode="long", client=_response(json.dumps(payload)),
    )
    assert method == "ai_draft"
    assert note + " [D2] [D3]" in report
    assert "5.65%" not in report and "D999" not in report
    assert "loss of income? [D1] [D3]" in report


def test_unemployment_rate_cannot_support_a_claims_interpretation():
    payload = {"questions": ["reserves"], "interpretations": [
        "Household budgets may come under pressure if new claims for unemployment rise."
    ]}
    report, method = create_monitor_report(
        _report_example(), mode="short", client=_response(json.dumps(payload)),
    )
    assert method == "ai_draft"
    assert "new claims for unemployment" not in report
    assert "Standard explanation" in report and "overlapping labor data" in report
    assert "loss of income? [D1] [D3]" in report


def test_tanker_claim_prioritized_above_personnel_change_without_promoting_to_shock():
    articles = [
        _raw("Iran names new oil minister amid sanctions", "A"),
        _raw("Iran claims two more tankers hit mines in Hormuz", "B"),
    ]
    client = SimpleNamespace(get_everything=lambda **kw: {"status": "ok", "articles": articles})
    news = fetch_recent_news("fake", now=NOW, client=client)
    assert news[0]["source"] == "B"
    raw = _valid_assessment(events=[
        _raw_event(title=h["title"], evidence_ids=[h["id"]]) for h in news
    ])
    result = validate_assessment(raw, news, now=NOW)
    assert not result["events"]
    assert [r["id"] for r in result["watchlist"]] == ["N1"]
    assert [r["id"] for r in result["developments"]] == ["N2"]
    for mode in ("short", "long"):
        report = deterministic_report(build_monitor_evidence([], news, result, now=NOW), mode)
        assert "Watchlist" in report and "vessel transit" in report and "**N1**" in report
        assert "### E1" not in report


def test_watchlist_survives_provider_failure_and_excludes_negation_and_stale_news():
    news = normalize_headlines([
        _raw("Port closed after storm", "A"),
        _raw("No pipeline closure", "B"),
        _raw("Tanker could be attacked", "C"),
        _raw("Emergency drill simulates refinery shutdown", "D"),
    ], now=NOW)
    evidence = build_monitor_evidence([], news, unassessed("No key"), now=NOW)
    assert [r["id"] for r in evidence["assessment"]["watchlist"]] == ["N1"]
    later = datetime(2027, 1, 2, tzinfo=timezone.utc)
    assert not build_monitor_evidence([], news, unassessed("No key"), now=later)["assessment"]["watchlist"]


def test_watchlist_does_not_duplicate_accepted_event():
    result = validate_assessment(_valid_assessment(), _headlines(), now=NOW)
    assert [r["id"] for r in result["watchlist"]] == ["N2"]
    assert result["events"][0]["evidence_ids"] == ["N1"]


def test_rejected_severe_still_has_a_watchlist_path():
    raw = _valid_assessment(events=[_raw_event(severity="Severe", status="Reported disruption")])
    result = validate_assessment(raw, _headlines(), now=NOW)
    assert not result["events"]
    assert "N1" in {r["id"] for r in result["watchlist"]}


def test_macro_prose_cannot_establish_household_savings_or_loan_terms():
    from llm.monitor_report import _qualitative
    pair = ("INDPRO", "ICSA")
    for note in (
        "If industrial production rises and claims fall, savings could last longer.",
        "If industrial production slows and claims rise, a household might miss payments.",
        "If industrial production rises and claims fall, families could receive better loan terms.",
        "If industrial production improves, this could reduce inventory pressure.",
    ):
        assert not _qualitative(note, pair)
    assert _qualitative("If industrial production slows, initial claims could rise as employers reduce staffing.", pair)
