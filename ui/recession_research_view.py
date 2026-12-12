"""Read-only presentation of explicitly retrospective recession research artifacts.

Never issues or registers forecasts; uploaded/saved research results are not
production forecasts. Historical USREC labels are final hindsight outcomes.
"""
from __future__ import annotations

import json

import pandas as pd
import plotly.graph_objects as go
import streamlit as st


def render_recession_research() -> None:
    st.subheader("Recession Research — retrospective validation")
    st.warning(
        "Research prototype, not a deployed recession forecasting service. "
        "The historical classifications use final USREC outcomes and the "
        "NBER announcement timeline has not been reconstructed. "
        "Predictions shown here were retrospectively simulated, not issued at the time."
    )
    st.caption(
        "Generate results locally with: "
        "python -m scripts.run_recession_research --start 1980-01 "
        "--end 2023-12 --horizon 6"
    )
    uploaded = st.file_uploader(
        "Open a recession research JSON report",
        type=["json"],
        key="recession_research_report",
    )
    if uploaded is None:
        st.info("No research report loaded. Run the research script, then upload its JSON output.")
        return
    try:
        data = json.load(uploaded)
    except (ValueError, UnicodeDecodeError):
        st.error("Invalid JSON research artifact.")
        return
    if not isinstance(data, dict) or not isinstance(data.get("forecasts"), list) or not isinstance(data.get("evaluation"), dict):
        st.error("This file is not a compatible recession research artifact.")
        return
    evaluation = data["evaluation"]
    frame = pd.DataFrame(data["forecasts"])
    total = int(evaluation.get("origins", 0))
    evaluated = int(evaluation.get("evaluated", 0))
    excluded = int(evaluation.get("excluded", 0))
    horizon = evaluation.get("horizon_months", "?")
    st.caption(f"Forecast horizon: {horizon} complete future calendar months | Retrospective model: {data.get('model_version', 'unknown')}")
    c1, c2, c3 = st.columns(3)
    c1.metric("Attempted historical origins", total)
    c2.metric("Scored origins", evaluated)
    c3.metric("Excluded origins", excluded)
    st.write("Exclusion reasons:", evaluation.get("exclusion_reasons", {}))
    model = evaluation.get("model", {})
    base = evaluation.get("expanding_base_rate", {})
    st.dataframe(pd.DataFrame([
        {"Research model": "Penalized logistic regression", "Brier score": model.get("brier"), "Log loss": model.get("log_loss")},
        {"Research model": "Expanding historical base rate", "Brier score": base.get("brier"), "Log loss": base.get("log_loss")},
    ]), use_container_width=True, hide_index=True)
    if not frame.empty and {"origin", "probability", "baseline", "outcome"}.issubset(frame):
        fig = go.Figure()
        frame = frame.sort_values("origin")
        fig.add_trace(go.Scatter(x=frame["origin"], y=frame["probability"], name="Retrospective estimate"))
        fig.add_trace(go.Scatter(x=frame["origin"], y=frame["baseline"], name="Expanding base rate"))
        fig.update_layout(
            title="Research-only estimated recession frequency",
            xaxis_title="Historical forecast origin",
            yaxis_title="Estimated probability (not calibrated)",
            yaxis=dict(range=[0, 1]),
        )
        st.plotly_chart(fig, use_container_width=True)
        with st.expander("Historical origin detail"):
            st.dataframe(frame, use_container_width=True, hide_index=True)
    st.caption(str(evaluation.get("warning", "")))
    st.caption(
        "Overlapping 6/12-month target windows create serial dependence. "
        "Descriptive Brier/log-loss differences do not establish significant skill. "
        "No historical simulations have been written to the issued-forecast registry."
    )
