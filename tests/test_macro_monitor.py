"""Offline contract tests for the FRED-based monitor (no API key required)."""
from datetime import date

import pandas as pd
import pytest

from data.monitor_indicators import (
    INDICATORS, IndicatorSpec, fetch_monitor_snapshots, make_snapshot,
)


def _spec(frequency="monthly", transformation="level", max_age_days=65):
    return IndicatorSpec(
        key="test", label="Test economic series", series_id="UNRATE",
        group="Labor market", unit="%", frequency=frequency,
        max_age_days=max_age_days, transformation=transformation,
        notes="Published data only",
    )


def test_monthly_snapshot_keeps_source_and_observation_date():
    series = pd.Series(
        [4.0, 4.1, 4.2],
        index=pd.to_datetime(["2026-06-01", "2026-09-01", "2026-12-01"]),
    )
    item = make_snapshot(_spec(), series, date(2026, 12, 16))
    assert item["status"] == "available"
    assert item["series_id"] == "UNRATE"
    assert item["source_url"] == "https://fred.stlouisfed.org/series/UNRATE"
    assert item["observation_date"] == "2026-12-01"
    assert item["value"] == pytest.approx(4.2)
    assert item["change_3m"] == pytest.approx(0.1)
    assert item["change_12m"] is None


def test_staleness_not_confused_with_missing():
    series = pd.Series([4.0], index=pd.to_datetime(["2026-01-01"]))
    item = make_snapshot(_spec(), series, date(2026, 12, 16))
    assert item["status"] == "stale"
    assert item["age_days"] == 349
    missing = make_snapshot(_spec(), pd.Series(dtype=float), date(2026, 12, 16))
    assert missing["status"] == "unavailable"
    assert missing["value"] is None


def test_monthly_yoy_requires_corresponding_calendar_month():
    # No matching month in 2025 for Dec 2026; should not shift one position.
    series = pd.Series(
        [100.0, 102.0, 106.0, 108.0],
        index=pd.to_datetime(
            ["2025-10-01", "2025-11-01", "2026-10-01", "2026-12-01"]
        ),
    )
    item = make_snapshot(
        _spec(transformation="yoy12"), series, date(2026, 12, 16)
    )
    assert item["value"] == pytest.approx(6.0)
    assert item["observation_date"] == "2026-10-01"


def test_weekly_comparisons_exactly_13_and_52_weeks():
    index = pd.date_range("2025-01-03", periods=76, freq="7D")
    series = pd.Series(range(100, 176), index=index, dtype=float)
    as_of = index[-1].date()
    item = make_snapshot(_spec(frequency="weekly", max_age_days=21), series, as_of)
    assert item["value"] == pytest.approx(175.0)
    assert item["change_3m"] == pytest.approx(13.0)
    assert item["change_12m"] == pytest.approx(52.0)


def test_latest_point_is_not_future_observation():
    series = pd.Series(
        [4.1, 9.9], index=pd.to_datetime(["2026-01-01", "2027-01-01"])
    )
    item = make_snapshot(_spec(), series, date(2026, 12, 16))
    assert item["value"] == 4.1
    assert item["observation_date"] == "2026-01-01"


def test_missing_series_or_provider_failure_is_isolated():
    def fake_fetcher(series_id, start, end):
        if series_id == INDICATORS[0].series_id:
            raise ValueError("SECRET-API-KEY-DO-NOT-EXPOSE")
        return pd.Series([100.0, 110.0], index=pd.to_datetime(["2025-12-01", "2026-12-01"]))

    rows = fetch_monitor_snapshots(date(2026, 12, 16), fetcher=fake_fetcher)
    assert len(rows) == len(INDICATORS)
    assert rows[0]["status"] == "unavailable"
    assert "SECRET" not in rows[0]["error"]
    assert all(row["status"] == "available" for row in rows[1:])
    assert all(row["source_url"].startswith("https://fred.stlouisfed.org/series/") for row in rows)


def test_recession_nowcast_is_external_not_a_custom_probability_model():
    nowcasts = [spec for spec in INDICATORS if spec.key == "recession_nowcast"]
    assert len(nowcasts) == 1
    assert nowcasts[0].series_id == "RECRISKUSP50"
    assert "NOT" in nowcasts[0].notes
    assert "USREC" not in {i.series_id for i in INDICATORS}
    assert "RECPROUSM156N" not in {i.series_id for i in INDICATORS}


def test_app_does_not_import_legacy_scenario_engine():
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    source = (root / "app.py").read_text(encoding="utf-8")
    assert "engine.scenario_probabilities" not in source
    assert "build_scenarios" not in source
    assert "recession_research_view" not in source
    assert "render_monitor" in source
