"""News and report contracts — all synthetic, no external credentials required."""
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
                _raw("Today", "Publisher A"),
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
    raw_constraints = {
        "items": [{
            "event_id": "E1", "applicable": True,
            "actor": "Reported policymakers", "proposed_action": "Restrict exports",
            "action_evidence_ids": ["N1"],
            "constraints": [{
                "category": "Economic", "effect": "Limits",
                "strength": "Uncertain",
                "statement": "Domestic cost concerns are reported.",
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
