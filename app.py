"""Macro Analyzer — published FRED macroeconomic risk monitor.

The original scoring, scenario probability, and recession research modules
are retained in the repository as legacy/experimental code, but are not used
to produce probabilities or reports in the main application.
"""
from __future__ import annotations

import streamlit as st

from config.settings import APP_TITLE, settings
from data.monitor_indicators import fetch_monitor_snapshots
from data.geopolitical_loader import fetch_geopolitical_snapshots
from data.geopolitical_loader import fetch_geopolitical_snapshots
from ui.macro_monitor_view import render_monitor

st.set_page_config(page_title=APP_TITLE, layout="wide")
st.title("Macro Analyzer — FRED Macro Risk Monitor")
st.caption(
    "Published economic, energy and geopolitical indicators with observation dates, "
    "source links, and historical changes. No proprietary recession or scenario probabilities."
)

if not settings.fred_api_key:
    st.error(
        "FRED_API_KEY is not configured. Add your key to the local .env file "
        "or the deployment environment to load current observations."
    )
    st.stop()


@st.cache_data(ttl=6 * 60 * 60, show_spinner=False)
def _load_monitor() -> list[dict]:
    return fetch_monitor_snapshots() + fetch_geopolitical_snapshots()


@st.cache_data(ttl=6 * 60 * 60, show_spinner=False)
def _load_geopolitical() -> list[dict]:
    # Optional external researcher feed; no FRED API key is needed for this source.
    return fetch_geopolitical_snapshots()


left, right = st.columns([3, 1])
with left:
    st.markdown("### Current economic conditions")
with right:
    refresh = st.button("Refresh FRED data", use_container_width=True)
if refresh:
    _load_monitor.clear()
    _load_geopolitical.clear()

with st.spinner("Loading economic, energy, and geopolitical indicators..."):
    snapshots = _load_monitor()
    # A failure to download or parse the optional source is represented as
    # unavailable geopolitical data; economic and energy series stay usable.
    snapshots.extend(_load_geopolitical())

render_monitor(snapshots)

st.divider()
st.caption(
    "Research-only tools and legacy heuristic scenarios remain in the source "
    "repository for reproducibility, but are not displayed as live forecasts. "
    "FRED and researcher datasets may be revised; this monitor is informational and does "
    "not provide investment or individualized financial planning advice."
)
