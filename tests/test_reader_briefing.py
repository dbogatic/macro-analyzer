from datetime import date

import pandas as pd
import pytest

from data.monitor_indicators import INDICATORS, make_snapshot
from data.reader_briefing import THEMES, briefing_markdown, reader_briefing
from llm.evidence_shock import unassessed
from llm.monitor_report import build_monitor_evidence, deterministic_report


SPECS = {spec.series_id: spec for spec in INDICATORS}


def row(code, delta, value=4., **extra):
    spec = SPECS[code]
    return dict(dict(vars(spec), source_url=spec.source_url, value=value, change_3m=delta,
                     observation_date="2026-10-01", status="available"), **extra)


def test_ranking_uses_native_thresholds_limits_results_and_preserves_ties():
    rows = [row("UNRATE", .20), row("MORTGAGE30US", -.50), row("PCEC96", -1.5),
            row("GASREGW", -.50), row("BAMLH0A0HYM2", .4999), row("PCEPILFE", 0)]
    result = reader_briefing(rows)
    assert result == reader_briefing(rows[::-1])
    assert result["qualified"] == 4 and not result["missing"]
    assert [f["series_id"] for f in result["findings"]] == ["PCEC96", "GASREGW", "MORTGAGE30US"]


def test_insufficient_and_quiet_are_different():
    rows = [row("GASREGW", 5, status="stale"), row("PCEC96", None),
            row("MORTGAGE30US", float("nan")), row("UNRATE", .8, observation_date=None)]
    assert "Insufficient" in briefing_markdown(reader_briefing(rows))
    rows.append(row("BAMLH0A0HYM2", .01))
    assert "No available" in briefing_markdown(reader_briefing(rows))
    assert not reader_briefing(rows)["findings"]


@pytest.mark.parametrize("theme", THEMES, ids=lambda t: t.code)
@pytest.mark.parametrize("direction", [1, -1])
def test_each_direction_at_boundary_and_partial_data(theme, direction):
    data = [row(theme.code, direction * theme.threshold)]
    finding, = reader_briefing(data)["findings"]
    assert finding["title"] == theme.titles[int(direction < 0)]
    assert finding["takeaway"] == theme.unresolved
    assert set(finding["checks"]) == {"Missing"}
    assert all(finding[field] for field in ("economy", "markets", "household", "watch"))
    code, _, sign = theme.checks[0]
    check = row(code, sign * direction * (20_000 if code == "ICSA" else 1))
    expected = theme.aligned.format(direction="higher" if sign * direction > 0 else "lower")
    assert reader_briefing(data + [check])["findings"][0]["takeaway"] == expected


def test_credit_conflict_freshness_and_flat_checks():
    data = [row("BAMLH0A0HYM2", .75), row("BAMLC0A0CM", .15),
            row("ICSA", -25000, 190000), row("DRTSCILM", .001),
            row("PCEC96", -2, status="stale")]
    finding, = reader_briefing(data)["findings"]
    assert "conflicting" in finding["takeaway"]
    checks = finding["checks"]
    assert "Investment-grade" in checks["Consistent"][0]
    assert "-25,000 claims" in checks["Contrary"][0]
    assert "bank tightening" in checks["Flat"][0]
    assert checks["Missing"] == ["Real spending growth (stale)"]


@pytest.mark.parametrize("mode", ["short", "long"])
def test_report_glossary_explains_units_and_historical_counts(mode):
    evidence = build_monitor_evidence([], [], unassessed("No news"))
    report = deterministic_report(evidence, mode)
    assert report.index("[Glossary](#glossary)") < report.index("## Executive summary")
    assert report.count("## Glossary") == 1
    glossary = report.split("## Glossary")[1].split("## Sources and methodology")[0]
    assert "4% to 5%" in glossary and "25% increase" in glossary
    assert "100 basis points equal 1 pp" in glossary
    assert "Earlier 5y" in glossary and "Recent 5y" in glossary
    assert "3 of 20 observed quarters" in glossary


@pytest.mark.parametrize("mode", ["short", "long"])
def test_shared_briefing_with_annual_conflict_and_household_arithmetic(mode):
    rows = [row("GASREGW", -.40, 3.20, change_12m=.25, prior_change_3m=.3),
            row("MORTGAGE30US", 1, 7)]
    evidence = build_monitor_evidence(rows, [], unassessed("No news"))
    report = deterministic_report(evidence, mode)
    expected = briefing_markdown(reader_briefing(rows))
    assert expected in report
    assert report.index(expected) < report.index("## Observed economic")
    assert "USD 20.00 less per month" in expected
    assert "USD 12.50 more per month than a year ago" in expected
    assert "higher than a year ago" in expected and "preceding three-month" in expected
    # Monthly payments at 7% and 6% are 665.3025 and 599.5505 before rounding.
    assert "USD 65.75 more per month" in expected
    assert "https://fred.stlouisfed.org/series/GASREGW" in expected
    assert "2026-10-01" in expected


def test_bank_survey_uses_prior_quarters_without_filling_gaps():
    spec = SPECS["DRTSCILM"]
    raw = pd.Series(range(13), index=pd.date_range("2023-01-01", periods=13, freq="QS"))
    result = make_snapshot(spec, raw, date(2026, 3, 1))
    assert result["history"]["3"]["quarters"] == result["history"]["3"]["expected"] == 12
    assert result["history"]["3"]["median"] == 5.5
    assert result["change_3m"] == 1 and result["change_12m"] == 4
    missing = make_snapshot(spec, raw.drop(raw.index[-2]), date(2026, 8, 1))
    assert missing["change_3m"] is None and missing["status"] == "stale"
    assert "percentile" not in missing["history"]["3"]


@pytest.mark.parametrize("code", ["PCEC96", "DSPIC96", "PAYEMS"])
def test_new_growth_rates_require_matched_months(code):
    raw = pd.Series([100., 103., 106.], index=pd.to_datetime(["2025-02-01", "2026-02-01", "2026-03-01"]))
    result = make_snapshot(SPECS[code], raw, date(2026, 3, 31))
    assert result["observation_date"] == "2026-02-01"
    assert result["value"] == pytest.approx(3.)
    assert result["change_3m"] is None


@pytest.mark.parametrize("value,level", [(1.5, "above"), (-1.5, "below")])
def test_lower_growth_is_distinct_from_lower_spending(value, level):
    result = reader_briefing([row("PCEC96", -.7, value)])
    text = briefing_markdown(result)
    assert "growth is lower" in text
    assert f"Real spending is 1.50% {level}" in text
