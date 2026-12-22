"""Macro Analyzer — source-linked indicators, news, and reviewable reporting.

No proprietary recession or scenario probabilities are produced in this app.
"""
from __future__ import annotations

from datetime import datetime, timezone

import streamlit as st

from config.settings import settings
from data.conditional_scenarios import evaluate_scenarios
from data.geopolitical_loader import fetch_geopolitical_snapshots
from data.indicator_context import compare_indicators
from data.monitor_indicators import fetch_monitor_snapshots
from data.news_intelligence import fetch_recent_news
from llm.evidence_shock import (
    us_transmission, with_watchlist,
    SHOCK_TYPES, SEVERITIES, EVENT_STATUSES, TRANSMISSION_CHANNELS,
    apply_manual_override, classify_shock_evidence, unassessed,
)
from llm.constraint_analysis import analyze_constraints, empty_constraint_analysis
from llm.monitor_report import build_monitor_evidence, create_monitor_report
from data.storage.research_reports import (
    PostgresResearchReportStore, archive_access_allowed,
)
from ui.macro_monitor_view import render_monitor

st.set_page_config(page_title="Macro Analyzer", layout="wide")
st.title("Macro Analyzer — Macro Risk Monitor")
st.caption(
    "Observed macro, energy and geopolitical indicators, dated news context, "
    "reviewable disruption assessments, and short or long source-linked research reports. "
    "No proprietary scenario or recession probabilities."
)


@st.cache_data(ttl=6 * 60 * 60, show_spinner=False)
def _load_monitor(utc_day: str) -> list[dict]:
    """Cache snapshots by day and invalidate them when a timed release comes due."""
    return fetch_monitor_snapshots()


@st.cache_data(ttl=6 * 60 * 60, show_spinner=False)
def _load_geopolitical() -> list[dict]:
    """Load the geopolitical series with the same monthly context windows."""
    # Optional researcher-hosted series; unavailable status is explicit.
    return fetch_geopolitical_snapshots()


@st.cache_data(ttl=30 * 60, show_spinner=False)
def _load_news(keywords: tuple[str, ...]) -> list[dict]:
    return fetch_recent_news(settings.newsapi_key, keywords=list(keywords))


@st.cache_data(ttl=30 * 60, show_spinner=False)
def _classify(headlines: list[dict], indicators: list[dict]) -> dict:
    return classify_shock_evidence(headlines, indicators)


@st.cache_data(ttl=30 * 60, show_spinner=False)
def _constraints(events: list[dict], headlines: list[dict]) -> dict:
    return analyze_constraints(events, headlines)


st.sidebar.header("News and reports")
keywords_input = st.sidebar.text_input(
    "Additional news keywords",
    help="Optional countries, conflicts, supply routes, or other relevant topics; comma-separated.",
)
keywords = tuple(
    token.strip() for token in keywords_input.split(",") if token.strip()
)[:3]
report_length = st.sidebar.radio("Report length", ["Short", "Long"], horizontal=True)
# Archive permissions are separate from viewing the live public-data monitor.
# Deny save and read unless the operator has explicitly configured a token.
archive_authorized = False
if settings.database_url and settings.report_history_access_token:
    entered_archive_token = st.sidebar.text_input(
        "Private report archive access token",
        type="password", key="private_report_archive_token",
        help="Required to save and open archived reports. Do not share this token."
    )
    archive_authorized = archive_access_allowed(
        settings.database_url, settings.report_history_access_token,
        entered_archive_token,
    )

compare_previous = archive_authorized and st.sidebar.checkbox(
    "Compare with previous saved report", value=True,
    help="Includes the earlier report ID, date and changed indicator readings in the download."
)

use_ai_report = st.sidebar.checkbox(
    "AI-assisted analysis and planning questions",
    value=bool(settings.openai_api_key),
    disabled=not bool(settings.openai_api_key),
    help="AI interprets current indicator pairs and selects planning questions. Source-indexed reports "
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
    _constraints.clear()

if not settings.fred_api_key:
    st.error(
        "FRED_API_KEY is not configured. Add it to the local .env or deployment "
        "environment to load published economic and energy data."
    )
    st.stop()

with st.spinner("Loading macro, energy and geopolitical indicator observations..."):
    now_utc = datetime.now(timezone.utc)
    monitor = _load_monitor(now_utc.date().isoformat())
    if any(t.get("scheduled_utc") and t.get("basis") == "Latest scheduled period"
           and datetime.fromisoformat(t["scheduled_utc"]) <= now_utc
           for t in (row.get("timing", {}) for row in monitor)):
        _load_monitor.clear()
        monitor = _load_monitor(now_utc.date().isoformat())
    snapshots = monitor + _load_geopolitical()
render_monitor(snapshots)

with st.expander("Conditional scenarios · evidence and monitoring checks"):
    st.caption("Three-month changes at the latest available dates. All three directions must agree "
               "to support a pattern. The opposite pattern invalidates it. No probabilities are assigned.")
    for case in evaluate_scenarios(snapshots):
        st.markdown(f"**{case['name']} · {case['state']}**")
        for signal in case["signals"]:
            st.write(f"{signal['label']} · observed {signal['observed']} · "
                     f"scenario requires {signal['expected']}")
        st.caption(case["mechanism"] + " " + case["check"])

st.divider()
st.subheader("News intelligence")
st.caption(
    "NewsAPI headlines are attributed reports, not independently fact-checked events. "
    "Articles from the last seven days are ranked by topic and keyword matches. Missing articles do not imply no risk."
)
news_refresh = st.button("Refresh news and reassess shock", disabled=not bool(settings.newsapi_key))
if news_refresh:
    _load_news.clear()
    _classify.clear()
    _constraints.clear()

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
st.subheader("Macro Shock Intelligence")
st.caption(
    "Each reported event has an independent type, severity, status, possible "
    "transmission channels and qualitative evidence confidence. Severity is NOT "
    "a recession probability or a single aggregate macro risk score. Two "
    "different publishers for Severe is a guardrail, not proof of factual accuracy."
)
if headlines and settings.openai_api_key:
    with st.spinner("Assessing source-linked macro shock reports..."):
        auto_assessment = _classify(headlines, snapshots)
else:
    auto_assessment = unassessed(
        "No qualifying articles." if not headlines
        else "OPENAI_API_KEY is not configured."
    )

auto_assessment = with_watchlist(auto_assessment, headlines)
st.write(f"**Automatic assessment status: {auto_assessment['status']}**")
st.write(auto_assessment["reason"])
st.caption(auto_assessment["limitations"])
if auto_assessment["watchlist"]:
    st.markdown("### Watchlist · unverified incident reports")
    st.caption("These claims need independent checks. No severity or probability has been assigned.")
    for story in auto_assessment["watchlist"]:
        source = next(h for h in headlines if h["id"] == story["id"])
        with st.expander(f"{story['channel']} · {story['title']}", expanded=True):
            st.link_button(f"{story['id']} · {source['source']} · {source['published']}", source["url"])
            st.write(story["pathway"])
            st.write(story["check"])
            st.caption(story["weaken"])
if auto_assessment.get("developments"):
    st.markdown("**Background developments without a documented shock**")
    for story in auto_assessment["developments"]:
        st.text(f"{story['id']} · {story['title']}")
events = auto_assessment.get("events", [])
if events and headlines and settings.openai_api_key:
    with st.spinner("Screening source-linked policymaker constraints..."):
        constraint_screen = _constraints(events, headlines)
else:
    constraint_screen = empty_constraint_analysis(
        events, "No automatic source-linked event screening available."
    )

st.divider()
st.subheader("Manual event review")
mode = st.radio(
    "Assessment included in the research report",
    ["Automatic", "Manual override"], horizontal=True,
    help="An override changes only the selected event and is explicitly "
         "labeled a user judgment, never independently verified.",
)
effective_assessment = dict(auto_assessment)
if mode == "Manual override":
    options = ["Add a new event"] + [
        f"{e['id']}: {e['title']}" for e in events
    ]
    selected = st.selectbox("Event to add or revise", options)
    event_id = None if selected == "Add a new event" else selected.split(":")[0]
    previous = next((e for e in events if e["id"] == event_id), {})
    manual_title = st.text_input(
        "Event title", value=previous.get("title", "")
    )
    manual_types = st.multiselect(
        "Shock category (up to three)",
        SHOCK_TYPES, default=previous.get("shock_types", []),
        max_selections=3,
    )
    manual_severity = st.selectbox(
        "Event severity", SEVERITIES,
        index=SEVERITIES.index(previous.get("severity", "Moderate")),
    )
    manual_status = st.selectbox(
        "Event status", EVENT_STATUSES,
        index=EVENT_STATUSES.index(previous.get("status", "Unclear")),
    )
    manual_channels = st.multiselect(
        "Potential economic transmission channels (up to five)",
        TRANSMISSION_CHANNELS,
        default=previous.get("channels", []), max_selections=5,
    )
    manual_reason = st.text_area(
        "Written override rationale",
        help="Describe the basis and the uncertainty. This remains user judgment."
    )
    if manual_reason.strip() and manual_title.strip() and manual_types:
        try:
            effective_assessment = apply_manual_override(
                auto_assessment, event_id=event_id, title=manual_title,
                shock_types=manual_types, severity=manual_severity,
                status=manual_status, channels=manual_channels,
                rationale=manual_reason,
            )
            st.info("Manual event judgment is applied to this report only.")
        except ValueError as exc:
            st.warning(str(exc))
    else:
        st.warning(
            "Enter a title, at least one category and a written rationale "
            "to apply a manual event judgment."
        )

st.divider()
st.subheader("Event evidence and policy constraints")
st.caption(
    "Separate policy-response screen. Political, economic, financial, "
    "geopolitical, constitutional/legal, and time constraints are based on "
    "attributed sources, not verified legal holdings. An unrelated natural "
    "disaster may have no applicable policymaker decision."
)
screens_by_event = {
    item["event_id"]: item for item in constraint_screen.get("items", [])
}
if not effective_assessment.get("events"):
    st.info("No individually classified events to display. Unassessed is not no risk.")
for event in effective_assessment.get("events", []):
    with st.expander(
        f"{event['id']} — {event['title']} | {event['severity']} | "
        f"{', '.join(event['shock_types'])}",
        expanded=True,
    ):
        st.write(
            f"**Status:** {event['status']} · "
            f"**Evidence confidence:** {event['confidence']} · "
            f"**Method:** {event['method'].replace('_', ' ')}"
        )
        st.write(event["reason"])
        st.caption(
            "Potential (not confirmed) economic channels: " +
            (", ".join(event["channels"]) or "Unassessed")
        )
        st.caption("U.S. transmission checks · " + us_transmission(event))
        st.caption(event["limitations"])
        for source in event.get("evidence", []):
            st.markdown(
                f"[{source['id']} · {source['source']} · {source['published']}]"
                f"({source['url']})"
            )
        screen = screens_by_event.get(event["id"])
        if event.get("method") == "manual_override":
            st.info("Constraints are unassessed for user-overridden events.")
        elif not screen or screen.get("status") == "Unassessed":
            st.caption(
                "Constraints: Unassessed — " +
                (screen or {}).get("reason", "No source-linked screening was possible.")
            )
        elif screen["status"] == "Not applicable":
            st.caption("Constraint analysis not applicable to a documented policy action.")
        else:
            st.write(
                f"**Reported actor:** {screen['actor']} · "
                f"**Proposed action:** {screen['proposed_action']}"
            )
            for constraint in screen["constraints"]:
                st.write(
                    f"- {constraint['category']} — {constraint['effect']} "
                    f"({constraint['strength']}): {constraint['statement']} "
                    f"[{', '.join(constraint['evidence_ids'])}]"
                )
            for outcome in screen["conditional_outcomes"]:
                st.caption("Conditional path (not forecast): " + outcome)
            for trigger in screen["monitoring_triggers"]:
                st.caption("Monitor: " + trigger)
            st.caption(
                "Reported sources only; no conclusion of legal bindingness."
            )

st.divider()
st.subheader("Source-linked research report")
st.caption(
    "Short and long reports distinguish event evidence, constraint interpretations, "
    "source dates and manual judgments. Reports cannot independently verify claims."
)
if st.button("Generate report", type="primary"):
    evidence = build_monitor_evidence(
        snapshots, headlines, effective_assessment,
        now=datetime.now(timezone.utc), constraint_analysis=constraint_screen,
    )
    if compare_previous:
        try:
            previous = PostgresResearchReportStore(settings.database_url).previous_report(
                datetime.fromisoformat(evidence["prepared_at_utc"])
            )
            evidence["comparison"] = compare_indicators(evidence["indicators"], previous)
        except Exception:
            # Never expose connection details or mistake a failed read for an empty archive.
            evidence["comparison"] = {"status": "unavailable"}
    with st.spinner("Preparing source-indexed report..."):
        report, method = create_monitor_report(
            evidence, mode=report_length.lower(), use_ai=use_ai_report
        )
    st.session_state["monitor_report_compared"] = compare_previous
    st.session_state["monitor_report"] = report
    st.session_state["monitor_report_method"] = method
    st.session_state["monitor_report_mode"] = report_length
    # Persistence is best effort. A DB outage must never suppress the report.
    st.session_state["monitor_report_id"] = None
    if archive_authorized:
        try:
            store = PostgresResearchReportStore(settings.database_url)
            st.session_state["monitor_report_id"] = store.save_report(
                report_markdown=report, evidence=evidence,
                mode=report_length.lower(), method=method,
            )
            st.session_state["monitor_save_status"] = "Saved to PostgreSQL."
        except Exception:
            # Connection errors may contain credentials or hostnames. Do not show
            # or log exception content to end users.
            st.session_state["monitor_save_status"] = (
                "Could not save the report to PostgreSQL. "
                "The generated report remains available for download."
            )
    else:
        st.session_state["monitor_save_status"] = (
            "Report not archived: PostgreSQL and a valid private archive "
            "access token must be configured. The report remains downloadable."
        )

if not archive_authorized and st.session_state.get("monitor_report_compared"):
    st.session_state.pop("monitor_report", None)

if st.session_state.get("monitor_report"):
    st.caption(
        "Report method: " + st.session_state["monitor_report_method"] +
        " · " + st.session_state["monitor_report_mode"] +
        " · Generated at user request; refresh and regenerate if sources change."
    )
    st.caption(st.session_state.get("monitor_save_status", ""))
    if st.session_state.get("monitor_report_id"):
        st.caption("Archived report ID: " + st.session_state["monitor_report_id"])
    st.markdown(st.session_state["monitor_report"])
    st.download_button(
        "Download Markdown report",
        st.session_state["monitor_report"],
        file_name="macro_risk_monitor_report.md",
        mime="text/markdown",
    )

st.divider()
st.subheader("Saved research report history")
st.caption(
    "Optional PostgreSQL archive. Every generation creates a new immutable "
    "report and preserves its evidence snapshot, creation date, method and hashes. "
    "The archive requires a separate access token and has no per-user accounts."
)
if not settings.database_url:
    st.info("Configure DATABASE_URL to enable private report archival.")
elif not settings.report_history_access_token:
    st.warning(
        "Configure REPORT_HISTORY_ACCESS_TOKEN as a deployment secret to "
        "enable saving or reading report history. No reports are saved without it."
    )
elif not archive_authorized:
    st.info(
        "Enter the private archive access token in the sidebar to enable "
        "report saving and history. The monitor remains usable without it."
    )
else:
    if st.button("Load saved reports", key="load_report_history"):
        st.session_state["show_report_history"] = True
    if st.session_state.get("show_report_history"):
        try:
            history_store = PostgresResearchReportStore(settings.database_url)
            saved_rows = history_store.list_reports(limit=50)
            if not saved_rows:
                st.info("No archived reports have been saved yet.")
            else:
                report_choices = {
                    (
                        row["created_at_utc"][:19].replace("T", " ") + " UTC"
                        + " · " + row.get("origin", "manual").title()
                        + " · " + row["report_mode"].title()
                        + " · " + row["report_method"].replace("_", " ")
                        + " · " + row["report_id"][:8]
                    ): row["report_id"]
                    for row in saved_rows
                }
                chosen = st.selectbox(
                    "Archived reports (most recent first)",
                    list(report_choices), key="selected_archived_report",
                )
                if st.button("Open archived report", key="open_archived_report"):
                    selected_id = report_choices[chosen]
                    record = history_store.get_report(selected_id)
                    st.session_state["opened_archived_report"] = record
                    if record is None:
                        st.warning("The selected archived report was not found.")
        except Exception:
            st.warning(
                "PostgreSQL report history is unavailable. "
                "Generated reports remain downloadable."
            )
        archived = st.session_state.get("opened_archived_report")
        if archived:
            st.caption(
                "Archived " + archived["created_at_utc"] + " · "
                + archived["report_mode"].title() + " · "
                + archived["report_method"].replace("_", " ")
                + " · " + archived["report_id"]
            )
            st.markdown(archived["report_markdown"])
            st.download_button(
                "Download archived Markdown report",
                archived["report_markdown"],
                file_name="macro_report_" + archived["report_id"][:8] + ".md",
                mime="text/markdown", key="download_archived_report",
            )
            with st.expander("Archived evidence and provenance"):
                st.caption(
                    "Methodology: " + archived["methodology_version"]
                    + " · Evidence SHA-256: " + archived["evidence_sha256"]
                )
                st.json(archived["evidence_json"])

st.divider()
st.caption(
    "Information and education only. News reports may be mistaken or incomplete, "
    "external economic data may be revised, and all event/constraint screening "
    "requires human review. The retired proprietary forecasting and weighting "
    "modules remain preserved in the repository for historical research."
)
