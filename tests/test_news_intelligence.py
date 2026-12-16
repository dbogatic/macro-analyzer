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


def test_no_news_cannot_be_automatically_classified_none():
    result = classify_shock_evidence([], _indicators())
    assert result["level"] == "Unassessed"
    assert result["method"] == "not_assessed"


def test_severe_requires_two_distinct_news_publishers():
    news = _headlines()
    raw = {
        "level": "Severe", "shock_type": "Shipping/trade", "reason": "Reported material transport disruption.",
        "evidence_ids": ["N1"], "limitations": "Unconfirmed reports.",
    }
    result = validate_assessment(raw, news, now=NOW)
    assert result["level"] == "Unassessed"
    raw["evidence_ids"] = ["N1", "N2"]
    result = validate_assessment(raw, news, now=NOW)
    assert result["level"] == "Severe"
    assert len(result["evidence"]) == 2
    assert result["evidence"][0]["url"].startswith("https://")


def test_unknown_and_invented_article_ids_are_rejected():
    news = _headlines()
    assessment = {
        "level": "Moderate", "shock_type": "Military/security", "reason": "Risks appear elevated",
        "evidence_ids": ["N999"], "limitations": "Limited corroboration.",
    }
    assert validate_assessment(assessment, news)["level"] == "Unassessed"


def test_none_is_evidence_limited_not_no_risk():
    assessment = {
        "level": "None", "shock_type": "None identified", "reason": "No disruption identified in this news set.",
        "evidence_ids": [], "limitations": "",
    }
    result = validate_assessment(assessment, _headlines(), now=NOW)
    assert result["level"] == "None"
    assert "absence" in result["limitations"]


def test_classifier_uses_market_as_context_and_validates_json():
    class FakeClient:
        def __init__(self):
            self.chat = SimpleNamespace(
                completions=SimpleNamespace(create=self.create)
            )
        def create(self, **kwargs):
            assert kwargs["response_format"] == {"type": "json_object"}
            return SimpleNamespace(choices=[
                SimpleNamespace(message=SimpleNamespace(content=(
                    '{"level":"Moderate","shock_type":"Military/security","reason":"Reported escalation",'
                    '"evidence_ids":["N1"],"limitations":"No confirmed supply loss"}'
                )))
            ])
    result = classify_shock_evidence(_headlines(), _indicators(), client=FakeClient())
    assert result["level"] == "Moderate"
    assert result["evidence_ids"] == ["N1"]
    assert result["method"] == "automated_news_classification"
    assert result["shock_type"] == "Military/security"


def test_report_short_long_and_source_links_offline():
    news = _headlines()
    level = validate_assessment({
        "level": "Moderate", "shock_type": "Energy supply", "reason": "Reported threat; operations not confirmed.",
        "evidence_ids": ["N1"], "limitations": "One account.",
    }, news, now=NOW)
    evidence = build_monitor_evidence(_indicators(), news, level, now=NOW)
    short, method = create_monitor_report(evidence, mode="short", use_ai=False)
    long, method2 = create_monitor_report(evidence, mode="long", use_ai=False)
    assert method == method2 == "deterministic"
    assert "Moderate" in short and "D1" in short and "N1" in short
    assert "**Disruption type:** Energy supply" in short
    assert "**Severity:** Moderate" in short
    assert evidence["assessment"]["shock_type"] == "Energy supply"
    assert "https://fred.stlouisfed.org/series/DCOILWTICO" in short
    assert "https://example.org/news" in short
    assert "Planning considerations" not in short
    assert "Planning considerations" in long
    assert len(long) > len(short)


def test_user_manual_override_is_explicitly_attributed_in_report():
    news = _headlines()
    auto = unassessed("No model credentials.")
    override = {
        **auto, "level": "Severe", "shock_type": "Shipping/trade",
        "method": "manual_override",
        "reason": "User-assessed disruption",
    }
    report = deterministic_report(build_monitor_evidence(
        _indicators(), news, override, now=NOW
    ), mode="short")
    assert "Severe" in report
    assert "manual override" in report
    assert "User-assessed" in report
    assert "**Disruption type:** Shipping/trade" in report


def test_unassessed_keeps_type_unknown_in_short_and_long_reports():
    news = _headlines()
    assessment = unassessed("No current evidence available.")
    evidence = build_monitor_evidence(_indicators(), news, assessment, now=NOW)
    assert evidence["assessment"]["shock_type"] == "Unknown"
    for mode in ("short", "long"):
        report = deterministic_report(evidence, mode=mode)
        assert "**Severity:** Unassessed" in report
        assert "**Disruption type:** Unknown" in report


def test_ai_draft_fallback_does_not_invent_sourced_report():
    class BrokenClient:
        def __init__(self):
            self.responses = SimpleNamespace(create=self.create)
        def create(self, **kwargs):
            raise ValueError("Provider error")
    evidence = build_monitor_evidence(
        _indicators(), _headlines(), unassessed("No assessment"), now=NOW
    )
    report, method = create_monitor_report(
        evidence, mode="short", use_ai=True, client=BrokenClient()
    )
    assert method == "deterministic_fallback"
    assert "Automated narrative unavailable" in report
    assert "https://fred.stlouisfed.org/series/DCOILWTICO" in report
