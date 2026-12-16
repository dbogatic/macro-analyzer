"""Audit contracts for the planned macro indicator data layer.

Expected failures make acknowledged defects visible without quietly changing
the legacy model or passing off behavior as validated.
"""

from pathlib import Path

import pandas as pd
import pytest

from data.loaders import fred_loader


@pytest.mark.xfail(
    strict=True,
    reason="get_series_latest currently returns float without observation metadata",
)
def test_latest_observation_preserves_date_and_source(monkeypatch):
    observations = pd.Series(
        [4.1, 4.2],
        index=pd.to_datetime(["2025-09-01", "2025-10-01"]),
    )
    monkeypatch.setattr(fred_loader, "_fetch_with_retry", lambda _series: observations)

    result = fred_loader.get_series_latest("UNRATE")

    assert result.value == 4.2
    assert result.observation_date == pd.Timestamp("2025-10-01").date()
    assert result.series_id == "UNRATE"


@pytest.mark.xfail(
    strict=True,
    reason="weekly ICSA YoY currently compares to a >=365-day-old observation, not 52 weeks",
)
def test_weekly_claims_yoy_compares_exactly_52_weeks(monkeypatch):
    observations = pd.Series(
        [float(100 + i) for i in range(110)],
        index=pd.date_range("2023-09-01", periods=110, freq="7D"),
    )
    monkeypatch.setattr(fred_loader, "_fetch_with_retry", lambda _series: observations)

    result = fred_loader.get_series_yoy("ICSA")
    expected = (observations.iloc[-1] / observations.iloc[-53] - 1) * 100

    assert result == pytest.approx(expected)


@pytest.mark.xfail(
    strict=True,
    reason="app.py currently derives prior unemployment from Streamlit session runs",
)
def test_labor_momentum_does_not_depend_on_previous_app_run():
    app = (Path(__file__).resolve().parents[1] / "app.py").read_text(
        encoding="utf-8"
    )
    assert 'st.session_state.get("previous_unemployment")' not in app
    assert 'st.session_state["previous_unemployment"]' not in app


def test_scenario_view_discloses_heuristic_probabilities():
    view = (Path(__file__).resolve().parents[1] / "ui" / "scenarios_view.py").read_text(
        encoding="utf-8"
    )
    assert "Illustrative scenario weights only" in view
    assert "not statistically calibrated" in view
