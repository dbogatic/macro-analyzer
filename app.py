"""Macro Analyzer — source-linked indicators, news, and reviewable reporting.

No proprietary recession or scenario probabilities are produced in this app.
"""
from __future__ import annotations

from datetime import datetime, timezone

import streamlit as st

from config.settings import settings
from data.geopolitical_loader import fetch_geopolitical_snapshots
from data.monitor_indicators import fetch_monitor_snapshots
from data.news_intelligence import fetch_recent_news
from llm.evidence_shock import SHOCK_TYPES, classify_shock_evidence, unassessed
from llm.monitor_report import build_monitor_evidence, create_monitor_report
from ui.macro_monitor_view import render_monitor

st.set_page_config(page_title="Macro Analyzer", layout="wide")
st.title("Macro Analyzer — Macro Risk Monitor")
st.caption(
    "Observed macro, energy and geopolitical indicators, dated news context, "
    "reviewable disruption assessments, and short or long source-linked research reports. "
    "No proprietary scenario or recession probabilities."
)


@st.cache_data(ttl=6 * 60 * 60, show_spinner=False)
def _load_monitor() -> list[dict]:
    return fetch_monitor_snapshots()


@st.cache_data(ttl=6 * 60 * 60, show_spinner=False)
def _load_geopolitical() -> list[dict]:
    # Optional researcher-hosted series; unavailable status is explicit.
    return fetch_geopolitical_snapshots()


@st.cache_data(ttl=30 * 60, show_spinner=False)
def _load_news(keywords: tuple[str, ...]) -> list[dict]:
    return fetch_recent_news(settings.newsapi_key, keywords=list(keywords))


@st.cache_data(ttl=30 * 60, show_spinner=False)
def _classify(headlines: list[dict], indicators: list[dict]) -> dict:
    return classify_shock_evidence(headlines, indicators)


st.sidebar.header("News and reports")
keywords_input = st.sidebar.text_input(
    "Additional news keywords",
    help="Optional countries, conflicts, supply routes, or other relevant topics; comma-separated.",
)
keywords = tuple(
    token.strip() for token in keywords_input.split(",") if token.strip()
)[:3]
report_length = st.sidebar.radio("Report length", ["Short", "Long"], horizontal=True)
use_ai_report = st.sidebar.checkbox(
    "AI-assisted narrative draft",
    value=bool(settings.openai_api_key),
    disabled=not bool(settings.openai_api_key),
    help="AI drafts require OPENAI_API_KEY. Deterministic source-indexed reports "
         "remain available without it.",
)

data_left, data_right = st.columns([3, 1])
with data_left:
    st.markdown("### Economic and market conditions")
with data_right:
    refresh_data = st.button("Refresh indicator data", use_container_width=True)
if refresh_data:
    _load_monitor.clear()
    _load_geopolitical.clear()
    _classify.clear()

if not settings.fred_api_key:
    st.error(
        "FRED_API_KEY is not configured. Add it to the local .env or deployment "
        "environment to load published economic and energy data."
    )
    st.stop()

with st.spinner("Loading macro, energy and geopolitical indicator observations..."):
    snapshots = _load_monitor() + _load_geopolitical()
render_monitor(snapshots)

st.divider()
st.subheader("News intelligence")
st.caption(
    "NewsAPI headlines are attributed reports, not independently fact-checked events. "
    "Recent articles are filtered to the last seven days. Missing articles do not imply no risk."
)
news_refresh = st.button("Refresh news and reassess shock", disabled=not bool(settings.newsapi_key))
if news_refresh:
    _load_news.clear()
    _classify.clear()

news_error = None
headlines: list[dict] = []
if settings.newsapi_key:
    try:
        with st.spinner("Retrieving recent published headlines..."):
            headlines = _load_news(keywords)
    except Exception as exc:
        news_error = type(exc).__name__
        st.warning("Recent news retrieval unavailable; automatic shock assessment is Unassessed.")
else:
    st.info("Configure NEWSAPI_KEY in your local .env or deployment environment to enable news retrieval.")

if news_error:
    st.caption(f"News feed error type: {news_error}; no article has been fabricated.")
if not headlines:
    st.caption("No qualifying headlines in the available news sample.")

with st.expander(f"Recent source-linked headlines ({len(headlines)})", expanded=bool(headlines)):
    for h in headlines:
        st.write(f"{h['id']} · {h['title']}")
        st.caption(f"{h['source']} · Published {h['published_at']}")
        st.markdown(f"[Read original article]({h['url']})")

st.divider()
st.subheader("Reported disruption: type and severity")
st.caption(
    "Automatic classification is the default. Severe requires news evidence from "
    "at least two distinct publishers; this corroboration check does not guarantee "
    "factual correctness. Market prices are context, not proof of disruptions."
)
if headlines and settings.openai_api_key:
    with st.spinner("Assessing reported disruption evidence..."):
        auto_assessment = _classify(headlines, snapshots)
else:
    reason = (
        "No qualifying recent news articles."
        if not headlines else "OPENAI_API_KEY is not configured."
    )
    auto_assessment = unassessed(reason)

st.write(f"**Automatic severity: {auto_assessment['level']}**")
st.write(f"**Primary disruption type: {auto_assessment.get('shock_type', 'Unknown')}**")
st.write(auto_assessment["reason"])
st.caption(auto_assessment["limitations"])
for h in auto_assessment.get("evidence", []):
    st.caption(f"Evidence {h['id']}: {h['source']} · {h['published']} · {h['title']}")
    st.markdown(f"[Open evidence {h['id']}]({h['url']})")

mode = st.radio(
    "Assessment used for the report",
    ["Automatic", "Manual override"],
    horizontal=True,
    help="Manual changes are labeled user judgments and never adjust "
         "economic probabilities or portfolio weights.",
)
effective_assessment = dict(auto_assessment)
if mode == "Manual override":
    manual_level = st.selectbox(
        "Your severity assessment", ["Unassessed", "None", "Moderate", "Severe"]
    )
    if manual_level == "None":
        manual_type = "None identified"
    elif manual_level == "Unassessed":
        manual_type = "Unknown"
    else:
        manual_type = st.selectbox("Primary disruption type", SHOCK_TYPES)
    manual_reason = st.text_input(
        "Override rationale", placeholder="Explain the evidence supporting your judgment"
    )
    if manual_reason.strip():
        effective_assessment = {
            **auto_assessment,
            "level": manual_level,
            "shock_type": manual_type,
            "reason": manual_reason.strip()[:700],
            "method": "manual_override",
            "limitations": "User-selected assessment; not an independently validated "
                           "event determination. " + auto_assessment["limitations"],
        }
        st.info("Manual override applied to reporting only.")
    else:
        st.warning("Enter an override rationale; otherwise the automatic assessment remains in use.")

st.divider()
st.subheader("Source-linked research report")
st.caption(
    "Short and long reports use observed source dates, reported headlines, and "
    "the effective shock assessment. Reports cannot supply independent verification."
)
if st.button("Generate report", type="primary"):
    evidence = build_monitor_evidence(
        snapshots, headlines, effective_assessment,
        now=datetime.now(timezone.utc),
    )
    with st.spinner("Preparing source-indexed report..."):
        report, method = create_monitor_report(
            evidence, mode=report_length.lower(), use_ai=use_ai_report
        )
    st.session_state["monitor_report"] = report
    st.session_state["monitor_report_method"] = method
    st.session_state["monitor_report_mode"] = report_length

if st.session_state.get("monitor_report"):
    st.caption(
        "Report method: " + st.session_state["monitor_report_method"] +
        " · " + st.session_state["monitor_report_mode"] +
        " · Generated at user request; refresh and regenerate if sources change."
    )
    st.markdown(st.session_state["monitor_report"])
    st.download_button(
        "Download Markdown report",
        st.session_state["monitor_report"],
        file_name="macro_risk_monitor_report.md",
        mime="text/markdown",
    )

st.divider()
st.caption(
    "Information and education only. News reports may be mistaken or incomplete, "
    "external economic data may be revised, and automatic classifications "
    "require human review. The retired proprietary forecasting and weighting "
    "modules remain preserved in the repository for historical research."
)
