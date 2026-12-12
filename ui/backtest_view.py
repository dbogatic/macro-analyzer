from __future__ import annotations

import streamlit as st

from backtesting.evaluator import extract_downside_prob, evaluate_trend, summarize_backtest_coverage
from backtesting.historical_cases import HISTORICAL_CASES
from backtesting.plots import plot_downside
from backtesting.runner import run_backtest

# HY spread (BAMLH0A0HYM2) is restricted to ~3 years on the free FRED API tier.
# Cases that fall outside that window run without the financial constraint signal.
_HY_SPREAD_AVAILABLE = {"inflation_cycle"}

_SIGNAL_NOTES = {
    "gfc": (
        "warning",
        "High-yield spread observations may be replaced by a 3.5x-scaled Baa–10y "
        "proxy. This scaling is not empirically validated or equivalent to actual "
        "high-yield spreads; interpret threshold crossings cautiously."
    ),
    "soft_landing": (
        "warning",
        "High-yield spread observations may be replaced by the same unvalidated "
        "3.5x-scaled Baa–10y proxy; data availability must be verified at runtime."
    ),
    "inflation_cycle": (
        "info",
        "Historical indicator coverage is checked at runtime. This analysis "
        "reconstructs past scenarios; it is not an out-of-sample forecast test."
    ),
}


def render_backtest() -> None:
    st.subheader("Backtesting")
    case_key = st.selectbox("Case", list(HISTORICAL_CASES.keys()))

    level, note = _SIGNAL_NOTES.get(case_key, ("info", ""))
    if level == "warning":
        st.warning(note)
    elif level == "success":
        st.success(note)
    else:
        st.info(note)

    if st.button("Run backtest"):
        results = run_backtest(HISTORICAL_CASES[case_key])
        df = extract_downside_prob(results)
        coverage = summarize_backtest_coverage(results)
        st.caption(
            f"Historical coverage: {coverage['valid_months']} of "
            f"{coverage['total_months']} months generated scenarios; "
            f"{coverage['excluded_months']} excluded for incomplete inputs."
        )
        if coverage["excluded_months"]:
            st.warning(
                "Historical scenario reconstructions are not validated point-in-time forecasts. "
                "Missing inputs are not imputed or treated as benign conditions."
            )
            if coverage["missing_components"]:
                st.write("Missing fragility components (months affected):", coverage["missing_components"])
            st.write("Exclusion reasons (months affected):", coverage["exclusion_reasons"])
        trend = evaluate_trend(df)

        if "error" in trend:
            st.error(trend["error"])
        else:
            col1, col2, col3 = st.columns(3)
            col1.metric("Start", f"{trend['start']:.0%}")
            col2.metric("End", f"{trend['end']:.0%}")
            col3.metric("Change", f"{trend['change']:+.0%}")
            st.plotly_chart(plot_downside(df, HISTORICAL_CASES[case_key]["name"]), use_container_width=True)
