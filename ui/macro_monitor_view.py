"""Primary Streamlit macro monitoring view: published FRED series, no probabilities."""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from data.indicator_context import WINDOWS, economic_conditions


def _format_number(value: float | None, unit: str) -> str:
    if value is None:
        return "n/a"
    if unit == "claims":
        return f"{value:,.0f}"
    if unit.startswith("USD/"):
        return f"${value:,.2f} {unit[4:]}"
    if unit == "%":
        return f"{value:.2f}%"
    if unit == "pp":
        return f"{value:+.2f} pp" if value < 0 else f"{value:.2f} pp"
    return f"{value:+.2f}" if value < 0 else f"{value:.2f}"


def _format_change(value: float | None, unit: str) -> str:
    if value is None:
        return "n/a"
    if unit == "claims":
        return f"{value:+,.0f} claims"
    if unit.startswith("USD/"):
        return f"${value:+,.2f} {unit[4:]}"
    if unit in {"%", "pp"}:
        return f"{value:+,.2f} pp"
    return f"{value:+,.2f} index points"


def _render_context(items: list[dict]) -> None:
    st.subheader("Economic conditions")
    st.caption(
        "Direction compares the latest reading with three months earlier. Momentum compares "
        "that move with the preceding three months. Each implication describes one indicator. "
        "Relative levels use ten years of history, falling back to five or three."
    )
    data = {item["series_id"]: item for item in items}
    rows = []
    for condition in economic_conditions(items):
        item = data[condition["series_id"]]
        rows.append({
            "Dimension": condition["dimension"],
            "Series": item["series_id"],
            "Reading": _format_number(item["value"], item["unit"]),
            "Level": condition["level"],
            "3M change": _format_change(condition["change_3m"], item["unit"]),
            "Direction": condition["direction"],
            "Momentum": condition["momentum"],
            "Economic implication": condition["implication"],
            "Observation": item["observation_date"] or "n/a",
        })
    if rows:
        st.dataframe(pd.DataFrame(rows), hide_index=True)
    with st.expander("Historical percentiles, medians and ranges"):
        st.caption(
            "Ranks use published history, independent of your saved reports. A rank of 80 "
            "means the reading sits near the top fifth of earlier monthly readings. "
            "Each prior month contributes its last available value. Ties count half."
        )
        years = st.radio("Comparison window", WINDOWS, index=WINDOWS.index(10), horizontal=True,
                         format_func=lambda value: f"{value} years")
        rows = []
        for item in items:
            info = item.get("history", {}).get(str(years), {})
            usable = "percentile" in info and item["status"] == "available"
            row = {
                "Indicator": item["label"],
                "Latest": _format_number(item["value"], item["unit"]),
                "Rank (0–100)": info["percentile"] if usable else None,
                "Months": f"{info.get('months', 0)}/{12 * years}",
                "Coverage": item["status"] if item["status"] != "available" or usable else "Limited",
            }
            for key in ("median", "minimum", "maximum"):
                row[key.title()] = _format_number(info.get(key), item["unit"]) if usable else "—"
            rows.append(row)
        st.dataframe(pd.DataFrame(rows), hide_index=True, height=38 + 35 * len(rows),
                     column_config={"Rank (0–100)": st.column_config.ProgressColumn(
                         min_value=0, max_value=100, format="%.1f")})
        st.caption("Ranks require 90% coverage and data near both endpoints. "
                   "Stale and unavailable readings are excluded. Historical data can be revised.")


def render_monitor(items: list[dict]) -> None:
    st.subheader("Published macroeconomic indicators and observed changes")
    st.caption(
        "Indicators retrieved from FRED and, where labeled, original researchers; changes are simple arithmetic, "
        "not recession forecasts, investment signals, or proprietary probability scores. "
        "Source series can be revised and dates can differ across releases."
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
            "Series": item["series_id"],
            "Publisher": item.get("publisher", "FRED"),
            "Latest observation": item["observation_date"] or "n/a",
            "Latest value": _format_number(item["value"], item["unit"]),
            "3-month change": _format_change(item["change_3m"], item["unit"]),
            "12-month change": _format_change(item["change_12m"], item["unit"]),
            "Status": {"stale": "⚠ Stale", "unavailable": "✕ Unavailable"}.get(item["status"], "Available"),
        })
    st.dataframe(pd.DataFrame(rows), hide_index=True, height=38 + 35 * len(rows))

    st.caption(
        "Changes are differences in series units: percentage-point changes for "
        "rates/spreads, index-point changes for NFCI/GPR, and price-unit changes for energy. Initial claims use 13- "
        "and 52-week comparison windows. Unavailable comparisons display n/a."
    )

    _render_context(items)
    groups = list(dict.fromkeys(i["group"] for i in items))
    tabs = st.tabs(groups)
    for tab, group in zip(tabs, groups):
        with tab:
            for item in items:
                if item["group"] != group:
                    continue
                with st.container(border=True):
                    st.markdown(f"**{item['label']}** — `{item['series_id']}`")
                    st.caption(f"Publisher: {item.get('publisher', 'FRED')}")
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
                        st.markdown(f"[View original source]({item['source_url']})")
                        st.caption(f"3-month change: {_format_change(item['change_3m'], item['unit'])}")
                        st.caption(f"12-month change: {_format_change(item['change_12m'], item['unit'])}")

                    chart = item.get("chart") or []
                    if len(chart) >= 2:
                        frame = pd.DataFrame(chart)
                        frame["date"] = pd.to_datetime(frame["date"])
                        fig = px.line(frame, x="date", y="value", height=235)
                        fig.update_xaxes(tickformat="%b %Y", title=None, nticks=7)
                        fig.update_yaxes(title=item["unit"])
                        fig.update_layout(margin=dict(l=10, r=10, t=10, b=10))
                        st.plotly_chart(fig, key=f"monitor_{item['series_id']}")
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
