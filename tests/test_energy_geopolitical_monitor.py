"""Offline energy and geopolitical source contracts: never fabricate risk."""
from datetime import date

import pandas as pd
import pytest

from data.monitor_indicators import (
    INDICATORS, fetch_monitor_snapshots, make_snapshot,
)
from data.geopolitical_loader import (
    AI_GPR_PAGE, GPR_SERIES, fetch_geopolitical_snapshots, parse_ai_gpr_csv,
    _parse_monthly_dates,
)


def test_energy_indicator_catalog_is_eia_and_keeps_original_units():
    expected = {
        "wti_oil": ("DCOILWTICO", "USD/bbl", "daily"),
        "brent_oil": ("DCOILBRENTEU", "USD/bbl", "daily"),
        "natural_gas": ("DHHNGSP", "USD/MMBtu", "daily"),
        "gasoline": ("GASREGW", "USD/gal", "weekly"),
    }
    found = {s.key: s for s in INDICATORS}
    for key, (series_id, unit, freq) in expected.items():
        item = found[key]
        assert (item.series_id, item.unit, item.frequency) == (
            series_id, unit, freq
        )
        assert "Energy Information Administration" in item.publisher
        assert item.source_url.endswith("/" + series_id)
        assert item.transformation == "level"


def test_energy_snapshot_dollar_units_and_date_preserved():
    spec = next(s for s in INDICATORS if s.key == "brent_oil")
    values = pd.Series(
        [88.0, 91.0], index=pd.to_datetime(["2026-09-16", "2026-12-15"])
    )
    item = make_snapshot(spec, values, date(2026, 12, 16))
    assert item["observation_date"] == "2026-12-15"
    assert item["value"] == 91.0
    assert item["change_3m"] == 3.0
    assert item["status"] == "available"
    assert item["unit"] == "USD/bbl"
    assert "Energy Information Administration" in item["publisher"]


def test_researcher_csv_can_be_parsed_without_any_credentials():
    csv = (
        "date,GPR_AI,GPR_OIL\n"
        "2026-09-01,120.5,50\n"
        "2026-10-01,140.0,64\n"
        "2026-11-01,150.0,73\n"
    )
    series, errors = parse_ai_gpr_csv(csv)
    assert errors == {}
    assert float(series["ai_gpr"].iloc[-1]) == 150.0
    assert float(series["oil_gpr"].iloc[-1]) == 73.0
    rows = fetch_geopolitical_snapshots(
        date(2026, 12, 16), csv_text=csv
    )
    assert len(rows) == len(GPR_SERIES)
    assert all(row["status"] == "available" for row in rows)
    assert all(row["source_url"] == AI_GPR_PAGE for row in rows)
    assert all(row["publisher"].startswith("Iacoviello") for row in rows)
    assert all(row["unit"] == "index" for row in rows)


@pytest.mark.parametrize(
    "entry,expected",
    [("2026m10", "2026-10-01"), ("202611", "2026-11-01"), ("2026-12", "2026-12-01")],
)
def test_researcher_date_formats(entry, expected):
    frame = pd.DataFrame({"month": [entry]})
    assert _parse_monthly_dates(frame).iloc[0].date().isoformat() == expected


def test_researcher_csv_partial_columns_fail_explicitly():
    rows = fetch_geopolitical_snapshots(
        date(2026, 12, 16), csv_text="month,GPR_AI\n2026m11,102.5\n"
    )
    assert rows[0]["status"] == "available"
    assert rows[1]["status"] == "unavailable"
    assert "not recognized" in rows[1]["error"]
    assert rows[1]["value"] is None


def test_unrecognized_csv_layout_never_generates_values():
    rows = fetch_geopolitical_snapshots(
        date(2026, 12, 16), csv_text="field,unknown\none,99\n"
    )
    assert all(row["status"] == "unavailable" for row in rows)
    assert all("schema" in row["error"] for row in rows)


def test_stale_geopolitical_risk_is_not_reported_as_current():
    rows = fetch_geopolitical_snapshots(
        date(2026, 12, 16), csv_text="date,GPR_AI,GPR_OIL\n2025-01-01,100,50\n"
    )
    assert all(row["status"] == "stale" for row in rows)


def test_no_arbitrary_geopolitical_probability_or_oil_multiplier():
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    app = (root / "app.py").read_text(encoding="utf-8")
    assert "fetch_geopolitical_snapshots" in app
    assert "scenario_probabilities" not in app
    assert "_HY_PROXY_SCALE" not in app
