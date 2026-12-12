from datetime import date

import pandas as pd
import pytest

from data.loaders.alfred_loader import AsOfObservation
from forecasting.recession_model import OriginRow, recession_outcomes, walk_forward
from forecasting.recession_research import _feature_vector, build_research_rows


def _origin(month: pd.Period) -> date:
    return month.end_time.date()


def test_recession_target_requires_full_future_window():
    s = pd.Series([0, 0, 1, 0], index=pd.date_range("2020-02-01", periods=4, freq="MS"))
    out = recession_outcomes([date(2020, 1, 31)], s, 6)
    assert out[date(2020, 1, 31)][1] is None  # missing two future months
    s = pd.Series([0, 0, 1, 0, 0, 0], index=pd.date_range("2020-02-01", periods=6, freq="MS"))
    assert recession_outcomes([date(2020, 1, 31)], s, 6)[date(2020, 1, 31)][1] == 1


def test_recession_target_does_not_include_origin_month():
    s = pd.Series([1] + [0] * 6, index=pd.date_range("2020-01-01", periods=7, freq="MS"))
    assert recession_outcomes([date(2020, 1, 31)], s, 6)[date(2020, 1, 31)][1] == 0


def test_recession_targets_reject_gapped_and_duplicate_labels():
    dates = pd.to_datetime(["2020-02-01", "2020-04-01"])
    with pytest.raises(ValueError, match="Multiple"):
        recession_outcomes(
            [date(2020, 1, 31)],
            pd.Series([0, 1], index=pd.to_datetime(["2020-02-01", "2020-02-28"])), 6,
        )
    s = pd.Series([0, 1], index=dates)
    assert recession_outcomes([date(2020, 1, 31)], s, 6)[date(2020, 1, 31)][1] is None


def test_walkforward_excludes_unmatured_training_labels():
    periods = pd.period_range("2000-01", periods=145, freq="M")
    rows = []
    for i, month in enumerate(periods):
        target_end = (month + 6).end_time.date()
        # Recession periods are artificially injected ONLY for unit testing.
        label = int(15 <= i <= 38 or 95 <= i <= 110)
        features = (4.5 + (i % 9) * 0.1, 1.5 - (i % 11) * 0.13, (i % 5) * 0.05)
        rows.append(OriginRow(_origin(month), features, target_end, label))
    history, metrics = walk_forward(rows, horizon=6, min_train=12, outcome_lag_months=12)
    assert history
    assert metrics["evaluated"] + metrics["excluded"] == len(rows)
    assert metrics["model"]["brier"] is not None
    assert 0 <= metrics["model"]["brier"] <= 1
    assert all(0 <= entry["probability"] <= 1 for entry in history)
    assert all(entry["training_n"] >= 12 for entry in history)
    assert all(entry["training_events"] > 0 for entry in history)


def test_walkforward_only_one_class_never_fabricates_probability():
    periods = pd.period_range("2000-01", periods=100, freq="M")
    rows = [
        OriginRow(_origin(m), (4.0, 1.0, 0.1), (m + 12).end_time.date(), 0)
        for m in periods
    ]
    history, metrics = walk_forward(rows, horizon=12, min_train=12)
    assert history == []
    assert metrics["exclusion_reasons"]["training_has_one_class"] > 0


def test_missing_vintage_feature_is_reported_not_imputed():
    series = pd.Series([0] * 6, index=pd.date_range("2000-07-01", periods=6, freq="MS"))

    def unavailable(series_id, asof, history_start):
        raise RuntimeError("upstream unavailable")

    build = build_research_rows(
        [date(2000, 6, 30)], horizon=6, fetcher=unavailable, outcome_series=series
    )
    assert build.rows[0].features is None
    assert "2000-06-30" in build.retrieval_errors


def test_asof_vintage_feature_vector_no_revised_fallback():
    asof = date(2000, 6, 30)
    start = date(1999, 1, 1)

    def obs(series_id, observation_date, value):
        return AsOfObservation(series_id, asof, observation_date, value, asof, asof)

    def fetcher(series_id, origin, history_start):
        assert origin == asof
        if series_id == "UNRATE":
            return [obs("UNRATE", date(2000, 2, 1), 4.0),
                    obs("UNRATE", date(2000, 5, 1), 4.4)]
        if series_id == "DGS10":
            return [obs("DGS10", date(2000, 6, 29), 5.2)]
        if series_id == "DGS2":
            return [obs("DGS2", date(2000, 6, 29), 4.6)]
        raise AssertionError(series_id)

    features = _feature_vector(asof, start, fetcher=fetcher)
    assert features == pytest.approx((4.4, 0.6, 0.4))
