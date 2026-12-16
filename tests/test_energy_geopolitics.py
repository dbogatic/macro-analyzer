"""Regression tests for optional geopolitical-risk and EIA energy coverage.

All tests use synthetic values for code paths only; these are not claims about
historical market or geopolitical conditions.
"""
from datetime import date

import pandas as pd
import pytest

from data.geopolitical_loader import (
    AI_GPR_PAGE,
    GPR_SERIES,
    fetch_geopolitical_snapshots,
    parse_ai_gpr_csv,
)
from data.monitor_indicators import INDICATORS, make_snapshot
from ui.macro_monitor_view import _format_change, _format_number


def test_eia_energy_catalog_has_four_direct_source_series():
    series = {x.key: x for x in INDICATORS if x.group == "Energy"}
    assert {x.series_id for x in series.values()} == {
        "DCOILWTICO", "DCOILBRENTEU", "DHHNGSP", "GASREGW"
    }
    assert all("Energy Information Administration" in x.publisher for x in series.values())
    assert all(x.source_url.endswith(x.series_id) for x in series.values())


def test_energy_snapshot_has_true_units_date_and_source():
    spec = next(x for x in INDICATORS if x.key == "wti_oil")
    observations = pd.Series(
        [70.2, 72.3],
        index=pd.to_datetime(["2026-09-15", "2026-12-15"]),
    )
    item = make_snapshot(spec, observations, date(2026, 12, 16))
    assert item["unit"] == "USD/bbl"
    assert item["publisher"].startswith("U.S. Energy")
    assert item["observation_date"] == "2026-12-15"
    assert item["value"] == pytest.approx(72.3)
    assert item["change_3m"] == pytest.approx(2.1)
    assert _format_number(item["value"], item["unit"]) == "$72.30 bbl"
    assert _format_change(item["change_3m"], item["unit"]) == "$+2.10 bbl"


@pytest.mark.parametrize("date_text", [
    "2026-01", "202601", "2026m1", "2026m01", "2026-01-01"
])
def test_researcher_csv_parses_supported_month_formats(date_text):
    csv = "date,GPR_AI,GPR_OIL\n" + f"{date_text},123.5,75.25\n"
    data, errors = parse_ai_gpr_csv(csv)
    assert errors == {}
    assert data["ai_gpr"].iloc[-1] == pytest.approx(123.5)
    assert data["oil_gpr"].iloc[-1] == pytest.approx(75.25)
    assert data["ai_gpr"].index[-1].year == 2026
    assert data["ai_gpr"].index[-1].month == 1


def test_researcher_csv_parses_explicit_numeric_year_month():
    csv = "year,month,GPR_AI,GPR_OIL\n2026,1,125,48\n2026,2,135,40\n"
    data, errors = parse_ai_gpr_csv(csv)
    assert errors == {}
    assert list(data["oil_gpr"]) == [48, 40]


def test_researcher_index_lacks_missing_oil_column_without_substitution():
    data, errors = parse_ai_gpr_csv("date,GPR_AI\n2026-01,110\n")
    assert "ai_gpr" in data
    assert "oil_gpr" not in data
    assert "oil_gpr" in errors
    snapshots = fetch_geopolitical_snapshots(
        date(2026, 2, 15), csv_text="date,GPR_AI\n2026-01,110\n"
    )
    assert len(snapshots) == len(GPR_SERIES)
    assert snapshots[0]["status"] == "available"
    assert snapshots[0]["source_url"] == AI_GPR_PAGE
    assert snapshots[0]["publisher"].startswith("Iacoviello")
    assert snapshots[1]["status"] == "unavailable"
    assert "not recognized" in snapshots[1]["error"]


def test_researcher_invalid_schema_returns_explicit_unavailable():
    items = fetch_geopolitical_snapshots(
        date(2026, 12, 16), csv_text="unknown,foo\n1,2\n"
    )
    assert len(items) == 2
    assert all(i["status"] == "unavailable" for i in items)
    assert all(i["error"] and "schema" in i["error"] for i in items)


def test_external_risk_series_does_not_create_custom_probabilities():
    assert len(GPR_SERIES) == 2
    for name, label, aliases, notes in GPR_SERIES:
        assert "probability" not in label.lower()
        assert aliases
    assert not any(i.group == "Geopolitical risk" for i in INDICATORS)
