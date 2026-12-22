"""Generate the latest due Friday report without Streamlit or AI calls."""
from __future__ import annotations

import argparse
from datetime import date, datetime, time, timedelta, timezone
from uuid import NAMESPACE_URL, uuid5
from zoneinfo import ZoneInfo

from psycopg.errors import UniqueViolation

from config.settings import settings
from data.geopolitical_loader import fetch_geopolitical_snapshots
from data.indicator_context import compare_indicators
from data.monitor_indicators import fetch_monitor_snapshots
from data.news_intelligence import fetch_recent_news
from data.storage.research_reports import PostgresResearchReportStore
from llm.evidence_shock import unassessed
from llm.monitor_report import build_monitor_evidence, create_monitor_report


CHICAGO = ZoneInfo("America/Chicago")


def latest_slot(now, at=time(17)):
    if now.tzinfo is None or at.tzinfo is not None:
        raise ValueError("Expected an aware timestamp and a Chicago wall time.")
    local = now.astimezone(CHICAGO)
    friday = local.date() - timedelta(days=(local.weekday() - 4) % 7)
    slot = datetime.combine(friday, at, CHICAGO)
    return slot if slot <= local else slot - timedelta(days=7)


def weekly_id(slot):
    # One row per Chicago Friday, even across schedule changes and concurrent starts.
    return str(uuid5(NAMESPACE_URL, f"macro-analyzer/weekly/{slot.date()}"))


def collect(now):
    today = now.astimezone(CHICAGO).date()
    fred = fetch_monitor_snapshots(as_of=today)
    if not any(r["status"] == "available" for r in fred):
        raise RuntimeError("No current FRED readings.")
    items = fred + fetch_geopolitical_snapshots(as_of=today)
    headlines = []
    reason = "Weekly run without a configured news source."
    if settings.newsapi_key:
        try:
            headlines = fetch_recent_news(settings.newsapi_key, now=now)
            reason = "Weekly run uses the rule-based incident watchlist. AI classification was disabled."
        except Exception:
            reason = "The weekly news request failed. News coverage is unavailable."
    return build_monitor_evidence(items, headlines, unassessed(reason), now=now)


def run(now, *, first_friday, at=time(17), store=None):
    if first_friday.weekday() != 4:
        raise ValueError("The first scheduled date must be a Friday.")
    slot = latest_slot(now, at)
    if slot.date() < first_friday:
        return "Not due"
    ident = weekly_id(slot)
    if store is not None and store.get_report(ident):
        return "Already saved"
    evidence = collect(now)
    evidence.update(origin="weekly", scheduled_for=slot.isoformat())
    if store is not None:
        previous = store.previous_report(now)
        evidence["comparison"] = compare_indicators(evidence["indicators"], previous)
    report, method = create_monitor_report(evidence, mode="long", use_ai=False)
    if store is None:
        return f"Preview only. Generated {len(report)} characters without database access."
    try:
        store.save_report(report_id=ident, report_markdown=report, evidence=evidence,
                          mode="long", method=method)
    except UniqueViolation:
        if not store.get_report(ident):
            raise
        return "Already saved"
    return "Saved"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--at", type=time.fromisoformat, default=time(17))
    parser.add_argument("--first-friday", type=date.fromisoformat)
    parser.add_argument("--save", action="store_true", help="Enable PostgreSQL reads and writes.")
    args = parser.parse_args()
    if args.save and not args.first_friday:
        parser.error("--save requires --first-friday YYYY-MM-DD")
    now = datetime.now(timezone.utc)
    try:
        if not settings.fred_api_key:
            raise ValueError("FRED is required.")
        store = None
        if args.save:
            if not settings.database_url or not settings.report_history_access_token:
                raise ValueError("Archive settings required.")
            store = PostgresResearchReportStore(settings.database_url)
        first = args.first_friday or latest_slot(now, args.at).date()
        print(run(now, first_friday=first, at=args.at, store=store))
        return 0
    except Exception as exc:
        # A provider exception can contain credentials. Task Scheduler retries nonzero exits.
        print(f"Weekly report failed ({type(exc).__name__}). Check provider and archive settings.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
