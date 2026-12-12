from backtesting.evaluator import (
    evaluate_trend,
    extract_downside_prob,
    summarize_backtest_coverage,
)
from backtesting.data_loader import BACKTEST_MARKET_SIGNALS
import pandas as pd


def test_evaluate_trend():
    df = pd.DataFrame({"date": [1, 2], "downside_prob": [0.2, 0.4]})
    out = evaluate_trend(df)
    assert out["change"] == 0.2


def test_historical_backtest_requests_debt_service():
    # Regression: without TDSP every month lacked the leverage component.
    assert BACKTEST_MARKET_SIGNALS["debt_service"] == "TDSP"


def test_backtest_coverage_counts_missing_components_and_valid_months():
    results = [
        {
            "date": "2007-01-31",
            "scenarios": [],
            "error": "Incomplete fragility data",
            "missing_components": ["leverage", "institutional"],
        },
        {
            "date": "2007-02-28",
            "scenarios": [
                {"name": "Downside Break", "probability": (0.2, 0.3)}
            ],
        },
        {
            "date": "2007-03-31",
            "scenarios": [],
            "error": "Incomplete fragility data",
            "missing_components": ["institutional"],
        },
    ]
    coverage = summarize_backtest_coverage(results)
    assert coverage == {
        "total_months": 3,
        "valid_months": 1,
        "excluded_months": 2,
        "missing_components": {"institutional": 2, "leverage": 1},
        "exclusion_reasons": {"Incomplete fragility data": 2},
    }
    downside = extract_downside_prob(results)
    assert len(downside) == 1
    assert downside["downside_prob"].iloc[0] == 0.25


def test_backtest_coverage_all_missing_is_explicit():
    coverage = summarize_backtest_coverage([
        {
            "date": "2008-01-31",
            "scenarios": [],
            "error": "Incomplete fragility data",
            "missing_components": ["liquidity"],
        }
    ])
    assert coverage["valid_months"] == 0
    assert coverage["excluded_months"] == 1
    assert coverage["missing_components"]["liquidity"] == 1
    assert evaluate_trend(extract_downside_prob([
        {"date": "2008-01-31", "scenarios": []}
    ]))["error"] == "No downside scenario data."
