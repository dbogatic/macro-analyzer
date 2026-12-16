"""Primary Streamlit macro monitoring view: published FRED series, no probabilities."""
from __future__ import annotations

import pandas as pd
import streamlit as st


def _format_number(value: float | None, unit: str) -> str:
    if value is None:
        return "n/a"
    if unit == "claims":
        return f"{value:,.0f}"
    if unit == "%":
        return f"{value:.2f}%"
    if unit == "pp":
        return f"{value:+.2f} pp" if value < 0 else f"{value:.2f} pp"
    return f"{value:+.2f}" if value < 0 else f"{value:.2f}"


def _format_change(value: float | None, unit: str) -> str:
    if value is None:
        return "n/a"
    suffix = " pp" if unit in {"%", "pp"} else (" claims" if unit == "claims" else " index points")
    return f"{value:+,.2f}{suffix}" if unit != "claims" else f"{value:+,.0f}{suffix}"


def render_monitor(items: list[dict]) -> None:
    st.subheader("Published indicators and observed changes")
    st.caption(
        "Series retrieved from FRED; derived changes are simple arithmetic, "
        "not recession forecasts, investment signals, or proprietary probability scores. "
        "FRED series can be revised and dates can differ across releases."
    )

    if not items:
        st.error("No indicator specifications are configured.")
        return

    good = sum(i["status"] == "available" for i in items)
    stale = sum(i["status"] == "stale" for i in items)
    unavailable = sum(i["status"] == "unavailable" for i in items)
    a, b, c = st.columns(3)
    a.metric("Available sources", good)
    b.metric("Stale sources", stale)
    c.metric("Unavailable sources", unavailable)

    if stale or unavailable:
        st.warning(
            "Some series are stale or unavailable. They are shown explicitly as such; "
            "do not interpret missing data as economic stability."
        )

    rows = []
    for item in items:
        rows.append({
            "Indicator": item["label"],
            "FRED series": item["series_id"],
            "Latest observation": item["observation_date"] or "n/a",
            "Latest value": _format_number(item["value"], item["unit"]),
            "3-month change": _format_change(item["change_3m"], item["unit"]),
            "12-month change": _format_change(item["change_12m"], item["unit"]),
            "Status": item["status"],
        })
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

    st.caption(
        "Changes are differences in series units: percentage-point changes for "
        "rates/spreads and index-point changes for NFCI. Initial claims use 13- "
        "and 52-week comparison windows. Unavailable comparisons display n/a."
    )

    groups = list(dict.fromkeys(i["group"] for i in items))
    tabs = st.tabs(groups)
    for tab, group in zip(tabs, groups):
        with tab:
            for item in items:
                if item["group"] != group:
                    continue
                with st.container(border=True):
                    st.markdown(f"**{item['label']}** — `{item['series_id']}`")
                    x, y = st.columns([2, 1])
                    with x:
                        st.metric(
                            "Latest reported observation",
                            _format_number(item["value"], item["unit"]),
                        )
                        st.caption(
                            f"Observation date: {item['observation_date'] or 'unavailable'} "
                            f"· status: {item['status']}"
                        )
                    with y:
                        st.markdown(f"[View original FRED series]({item['source_url']})")
                        st.caption(f"3-month change: {_format_change(item['change_3m'], item['unit'])}")
                        st.caption(f"12-month change: {_format_change(item['change_12m'], item['unit'])}")

                    chart = item.get("chart") or []
                    if len(chart) >= 2:
                        frame = pd.DataFrame(chart)
                        frame["date"] = pd.to_datetime(frame["date"])
                        st.line_chart(frame.set_index("date")["value"], height=190)
                    else:
                        st.info("Historical chart unavailable for this indicator.")

                    st.caption(item["notes"])
                    if item.get("error"):
                        st.caption(f"Data issue: {item['error']}")

    st.info(
        "Interpretation: compare indicator directions and timing, not an invented "
        "aggregate recession probability. For example, an inverted yield curve "
        "and a rising Sahm indicator convey different types of evidence. "
        "Neither is a guarantee of recession."
    )
