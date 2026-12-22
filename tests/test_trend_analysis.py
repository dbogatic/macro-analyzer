from datetime import date

import pandas as pd
import pytest

from data.indicator_context import compare_indicators
from data.monitor_indicators import INDICATORS
from data.geopolitical_loader import GPR_SERIES
from data.trend_analysis import (
    LIMITS, material_changes, quarter_history, transmission, transmission_markdown,
)


def record(code, values=(), **extra):
    return {"series_id": code, "unit": "%", "status": "available", "value": 4.,
            "observation_date": "2026-11-01", "change_3m": .2,
            "quarter_closes": dict(zip(("2025Q4", "2026Q1", "2026Q2", "2026Q3"), values)), **extra}


def test_native_screens_cover_every_series():
    assert set(LIMITS) == {s.series_id for s in INDICATORS} | {s[0].upper() for s in GPR_SERIES}
    for code, threshold in LIMITS.items():
        for move in (-threshold, threshold):
            result, = material_changes([record(code, change_3m=move, prior_change_3m=0.)])
            assert result["state"] == "Emerging" and result["multiple"] == 1


@pytest.mark.parametrize("prior,move,state", [
    (None, .2, "Material, prior unknown"), (.2, .21, "Persistent"),
    (-.3, .2, "Changed direction"), (.3, -.19, "Fading"),
    (0, .199, "Below threshold"), (.3, None, "Missing"),
])
def test_trend_transitions(prior, move, state):
    result, = material_changes([record("UNRATE", change_3m=move, prior_change_3m=prior)])
    assert result["state"] == state


def test_history_omits_overlapping_periods_and_never_bridges_gaps():
    idx = pd.date_range("2015-01-01", "2026-10-01", freq="QS")
    series = pd.Series(range(len(idx)), index=idx, dtype=float)
    series.iloc[-2] = -100
    series = series.drop(pd.Timestamp("2025-04-01"))
    history = quarter_history(series, "quarterly", date(2026, 12, 1))
    assert max(history) == "2026Q3"
    row, = material_changes([record("DRTSCILM", quarter_closes=history)])
    a, b = row["history"]
    assert a["n"] == 20 and b["n"] == 18
    assert b["hits"] == 0 and b["end"] == "2026Q2"


@pytest.mark.parametrize("freq,stamp", [("daily", "2026-09-18"), ("weekly", "2026-09-22"),
                                         ("monthly", "2026-08-01")])
def test_missing_quarter_close(freq, stamp):
    raw = pd.Series([3.], index=pd.to_datetime([stamp]))
    assert quarter_history(raw, freq, date(2026, 10, 1))["2026Q3"] is None


def test_follow_up_uses_only_subsequent_quarters_and_distinguishes_stale():
    data = [record("BAMLH0A0HYM2", [3, 4, 4, 5]),
            record("ICSA", [0, 20000, 41000, 1000]),
            record("PAYEMS", [4, 4, 3.9, 3.4]),
            record("PCEC96", [3, 2, 1, 0], status="stale")]
    channel, = transmission(data)
    assert channel["anchor"] == 0 and channel["pending"]
    states = {r["code"]: r["states"] for r in channel["rows"]}
    assert states["ICSA"] == ["", "Supports", "Contradicts"]
    assert states["PAYEMS"] == ["", "Small", "Supports"]
    assert states["PCEC96"] == ["Missing"] * 3
    assert "awaits a follow-up" in transmission_markdown([channel], detailed=False)


def test_falling_lead_and_recent_move_without_completed_followup():
    channel, = transmission([record("DGS10", [4, 4, 3, 3]), record("MORTGAGE30US", [7, 7, 7, 6])])
    assert channel["rows"][1]["states"][-1] == "Supports"
    assert "Lower yields" in channel["explanation"]
    channel, = transmission([record("DGS10", [4, 4, 4, 3])])
    assert channel["anchor"] is None and channel["pending"]


def test_revised_baseline_is_distinct_from_a_new_observation():
    row = record("UNRATE", id="D3")
    previous = {"report_id": "old", "prepared_at_utc": "2026-12-10T00:00:00Z",
                "evidence_json": {"indicators": [dict(row, change_3m=.4)]}}
    diff = compare_indicators([row], previous)
    assert diff["changes"][0]["kind"] == "Same date, changed comparison"


@pytest.mark.parametrize("prior,move,event", [
    (.1, .2, "Newly meets threshold"), (.3, .25, "Still meets threshold"),
    (-.3, .25, "Material direction changed"), (.3, .1, "Now below threshold"),
    (None, .3, None), (.1, 0, None),
])
def test_archive_crossing_requires_comparable_moves(prior, move, event):
    row = record("UNRATE", id="D3", change_3m=move)
    baseline = dict(row, observation_date="2026-10-01", change_3m=prior)
    previous = {"report_id": "old", "prepared_at_utc": "2026-11-10T00:00:00Z",
                "evidence_json": {"indicators": [baseline]}}
    diff = compare_indicators([row], previous)
    assert diff["changes"][0].get("threshold_event") == event
