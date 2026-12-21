"""Offline tests of observation windows, regime descriptions and report pairs."""
from datetime import date

import pandas as pd
import pytest

from data.indicator_context import compare_indicators, economic_conditions, historical_context
from data.monitor_indicators import INDICATORS, make_snapshot
from llm.evidence_shock import unassessed
from llm.monitor_report import build_monitor_evidence, deterministic_report


def monthly(values):
    return pd.Series(values, index=pd.date_range("2000-01-01", periods=len(values), freq="MS"))


def test_prior_months_only_ties_and_window_boundaries():
    raw = monthly([1000] + [1] * 30 + [3] * 30 + [3])
    info = historical_context(raw)["5"]
    assert info["median"] == 2 and info["maximum"] == 3
    assert info["percentile"] == 75 and info["months"] == 60
    assert "percentile" not in historical_context(raw)["10"]
    raw.loc["2005-02-04"] = 100
    raw.loc["2005-02-05"] = 0
    raw.loc["2005-01-20"] = 4
    info = historical_context(raw)["5"]
    assert info["percentile"] == 0 and info["maximum"] == 4
    assert info["months"] == 60


def test_insufficient_coverage_and_partial_windows():
    raw = monthly(range(61))
    assert "median" not in historical_context(raw.iloc[3:])["5"]
    assert "median" not in historical_context(raw.drop(raw.index[-4:-1]))["5"]
    assert "median" not in historical_context(raw.drop(raw.index[3:10]))["5"]
    assert historical_context(raw.drop(raw.index[3:9]))["5"]["months"] == 54
    short = historical_context(raw.iloc[-37:])
    assert short["3"]["percentile"] == 100 and "percentile" not in short["5"]


def test_transformed_history_and_no_future_leakage():
    spec = next(x for x in INDICATORS if x.series_id == "INDPRO")
    raw = monthly([100] * 72 + [102, 999])
    snap = make_snapshot(spec, raw, date(2006, 1, 2))
    assert snap["value"] == pytest.approx(2)
    assert snap["history"]["5"]["maximum"] == 0
    assert snap["history"]["5"]["percentile"] == 100


def test_stale_withheld_and_level_is_separate_from_direction():
    rows = [
        dict(series_id="NFCI", value=-0.43, change_3m=0.1, status="available"),
        dict(series_id="PCEPILFE", value=3.26, change_3m=0.2, status="stale"),
        dict(series_id="BAMLH0A0HYM2", value=3.65, change_3m=0.97,
             status="available", history=historical_context(monthly(range(37)))),
    ]
    result = {r["series_id"]: r for r in economic_conditions(rows)}
    assert result["NFCI"]["level"] == "Looser than average"
    assert result["NFCI"]["direction"] == "Higher"
    assert result["NFCI"]["implication"] == "Financial conditions tightening"
    assert result["NFCI"]["momentum"] == "Insufficient data"
    assert result["PCEPILFE"]["momentum"] == "Withheld"
    assert result["BAMLH0A0HYM2"]["level"] == "Upper quarter (3y)"


def baseline():
    return dict(report_id="baseline", prepared_at_utc="2026-12-21T19:58:38+00:00",
                evidence_json={"indicators": [
                    dict(id="D9", series_id="UNRATE", value=4., unit="%",
                         observation_date="2026-11-01", status="available")
                ]})


def test_two_identical_snapshots_are_not_history():
    old = baseline()
    current = [dict(old["evidence_json"]["indicators"][0], id="D1")]
    diff = compare_indicators(current, old)
    assert diff["unchanged"] == 1 and not diff["changes"]
    evidence = build_monitor_evidence(current, [], unassessed("No news"))
    assert "previous saved report" not in deterministic_report(evidence)
    evidence["comparison"] = diff
    report = deterministic_report(evidence, "long")
    assert "Repeated snapshots add no new evidence" in report
    assert "## Historical context" not in report
    assert compare_indicators(current, None)["status"] == "first"


@pytest.mark.parametrize("update,kind", [
    ({"value": 4.1}, "Same date, changed value"),
    ({"observation_date": "2026-12-01"}, "New observation"),
    ({"observation_date": "2026-10-01"}, "Earlier observation returned"),
    ({"status": "stale"}, "Freshness changed"),
    ({"value": None}, "Missing observation"),
    ({"unit": "claims"}, "Units changed"),
    ({"series_id": "OTHER"}, "No unique baseline"),
])
def test_classifies_archive_differences_by_series(update, kind):
    old = baseline()
    current = [dict(old["evidence_json"]["indicators"][0], **update)]
    change = compare_indicators(current, old)["changes"][0]
    assert change["kind"] == kind
    if kind == "Same date, changed value":
        assert change["delta"] == pytest.approx(.1)
    if kind in ("Earlier observation returned", "Units changed", "Missing observation"):
        assert "delta" not in change


def test_weekly_momentum_uses_two_adjacent_13_week_windows():
    spec = next(x for x in INDICATORS if x.series_id == "NFCI")
    data = pd.Series([-0.2, -0.5, -0.4], index=pd.date_range("2025-01-03", periods=3, freq="13W-FRI"))
    snap = make_snapshot(spec, data, data.index[-1].date())
    assert snap["change_3m"] == pytest.approx(.1)
    assert snap["prior_change_3m"] == pytest.approx(-.3)
    assert economic_conditions([snap])[0]["momentum"] == "Turned upward"


def test_long_history_has_coverage_and_short_has_only_conditions():
    spec = next(x for x in INDICATORS if x.series_id == "UNRATE")
    data = monthly([5.] * 240 + [6.])
    snap = make_snapshot(spec, data, data.index[-1].date())
    evidence = build_monitor_evidence([snap], [], unassessed("No news"))
    short = deterministic_report(evidence, "short")
    long = deterministic_report(evidence, "long")
    assert "Upper quarter (10y)" in short and "## Historical context" not in short
    assert "100.0 (240/240)" in long
    assert "Upper quarter (10y)" in long
    assert "## Historical context" in long


def test_archive_read_failure_is_distinct_from_first_report():
    evidence = build_monitor_evidence([], [], unassessed("No news"))
    evidence["comparison"] = {"status": "unavailable"}
    report = deterministic_report(evidence)
    assert "could not be verified" in report and "No earlier saved report" not in report


def test_credit_summary_uses_shorter_window_and_basis_points():
    series = ["INDPRO", "UNRATE", "ICSA", "BAMLH0A0HYM2"]
    records = [
        dict(series_id=code, value=3.65, status="available", label=code,
             change_3m=delta, history=historical_context(monthly(range(37))))
        for code, delta in zip(series, [.53, -.1, -17000, .97])
    ]
    report = deterministic_report(build_monitor_evidence(records, [], unassessed("No news")))
    assert "97 basis points" in report
    assert "preceding 3 years" in report
    assert "36 monthly readings" in report


@pytest.mark.parametrize("prior,now,direction,momentum", [
    (.2, .3, "Higher", "Increasing faster"),
    (.3, .2, "Higher", "Increasing more slowly"),
    (-.2, -.3, "Lower", "Declining faster"),
    (-.3, -.1, "Lower", "Declining more slowly"),
    (.2, -.1, "Lower", "Turned downward"),
    (-.2, .1, "Higher", "Turned upward"),
    (0, .2, "Higher", "Began rising"),
    (0, -.2, "Lower", "Began falling"),
    (.1, 0, "Unchanged", "Stabilized"),
    (0, 0, "Unchanged", "Remained flat"),
    (-.001, .002, "Unchanged", "Remained flat"),
    (.1, .1, "Higher", "Increasing at a steady pace"),
    (-.1, -.1, "Lower", "Declining at a steady pace"),
    (None, -.1, "Lower", "Insufficient data"),
    (.1, None, "Insufficient data", "Insufficient data"),
])
def test_direction_and_momentum(prior, now, direction, momentum):
    row = economic_conditions([dict(series_id="UNRATE", status="available", value=4.1,
                                    change_3m=now, prior_change_3m=prior)])[0]
    assert (row["direction"], row["momentum"]) == (direction, momentum)


@pytest.mark.parametrize("mode", ["short", "long"])
def test_report_interprets_the_same_direction_by_indicator(mode):
    rows = [dict(series_id=code, label=code, value=4.1, unit="%", status="available",
                 change_3m=.1, prior_change_3m=-.2) for code in ("INDPRO", "UNRATE")]
    report = deterministic_report(build_monitor_evidence(rows, [], unassessed("No news")), mode)
    assert "+0.10 pp | Higher | Turned upward | Production growth strengthening" in report
    assert "+0.10 pp | Higher | Turned upward | Labor market weakening" in report
