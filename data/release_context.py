"""Source dates, publication calendars and conservative freshness fallbacks."""
from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
import re
from zoneinfo import ZoneInfo

import pandas as pd
import requests

from config.settings import settings

BEA_FEED = "https://www.bea.gov/news/schedule/ics/online-calendar-subscription.ics"
BEA_CODES = {"PCEC96", "DSPIC96", "PCEPILFE"}
# FRED release IDs. Shared releases need only one calendar request.
RELEASE_IDS = {"UNRATE": 50, "PAYEMS": 50, "AWHAETP": 50, "INDPRO": 13,
               "ICSA": 180, "CCSA": 180, "NFCI": 221, "MORTGAGE30US": 190, "GASREGW": 183}
EASTERN = ZoneInfo("America/New_York")
MONTHS = "January February March April May June July August September October November December".split()


def parse_bea(text):
    """Index by the named observation month. Ignore ambiguous, cancelled and undated events."""
    dates = defaultdict(set)
    unfolded = re.sub(r"\r?\n[ \t]", "", text)
    for event in unfolded.split("BEGIN:VEVENT")[1:]:
        event = event.split("END:VEVENT")[0]
        if "STATUS:CANCELLED" in event:
            continue
        title = re.search(r"^SUMMARY:Personal Income and Outlays, (\w+) (\d{4})\s*$",
                          event.replace(r"\,", ","), re.M)
        stamp = re.search(r"^DTSTART(?:;VALUE=DATE-TIME)?:(\d{8}T\d{6}Z)\s*$", event, re.M)
        if not title or not stamp or title[1] not in MONTHS:
            continue
        try:
            month = date(int(title[2]), MONTHS.index(title[1]) + 1, 1)
            instant = datetime.strptime(stamp[1], "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
        except ValueError:
            continue
        if 0 < (instant.date() - month).days < 180:
            dates[month].add(instant)
    return {month: next(iter(values)) for month, values in dates.items() if len(values) == 1}


def _fred(endpoint, **params):
    response = requests.get("https://api.stlouisfed.org/fred/" + endpoint, timeout=5,
                            params=dict(params, api_key=settings.fred_api_key, file_type="json"))
    response.raise_for_status()
    return response.json()


def _vintages(code, observed, today):
    """First and revised raw source values, never a reconstructed YoY vintage."""
    start = observed - timedelta(days=130)
    rows = _fred("series/observations", series_id=code, observation_start=start.isoformat(),
                 observation_end=observed.isoformat(), realtime_start=start.isoformat(),
                 realtime_end=today.isoformat())["observations"]
    grouped = defaultdict(list)
    for r in rows:
        if r["value"] != "." and r["realtime_start"] > start.isoformat():
            grouped[r["date"]].append((r["realtime_start"], float(r["value"])))
    revisions = []
    for period, versions in sorted(grouped.items()):
        versions.sort()
        if len(versions) > 1 and versions[-1][1] != versions[0][1]:
            revisions.append({"period": period, "first": versions[0][1], "latest": versions[-1][1],
                              "first_on": versions[0][0], "revised_on": versions[-1][0]})
    current = grouped.get(observed.isoformat(), [])
    return {"first_seen": current[0][0] if current else None, "revisions": revisions}


def apply_calendar(row, now, bea, releases):
    """Never infer a BEA release from the month number alone."""
    code = row["series_id"]
    observed = date.fromisoformat(row["observation_date"])
    today = now.astimezone(EASTERN).date()
    info = row["timing"]
    if code in BEA_CODES:
        following = (pd.Timestamp(observed) + pd.DateOffset(months=1)).date()
        due = bea.get(following)
        first = bea.get(observed)
        if not due or (first and first > now):
            return
        info.update(calendar="BEA", next_period=following.isoformat(),
                    scheduled_utc=due.isoformat(), due=due.astimezone(EASTERN).date().isoformat())
        if now < due:
            row["status"] = "available"
            info["basis"] = "Latest scheduled period"
        else:
            row["status"] = "stale"
            info["basis"] = "Next release due, awaiting update"
        return

    first = info.get("first_seen")
    if not first or not releases:
        return
    published = date.fromisoformat(first)
    if published not in releases:
        return
    following = sorted(d for d in releases if d > published)
    if not following:
        return
    due = following[0]
    info.update(calendar="FRED", due=due.isoformat())
    # Release calendars without a time get the entire release day for publication.
    if today > due:
        row["status"] = "stale"
        info["basis"] = "Next release due, awaiting update"
    elif row["status"] == "available":
        info["basis"] = "Release due today" if today == due else "Latest scheduled period"


def enrich_releases(items, now):
    """Keep the age screen when live metadata cannot be verified. Suppress provider errors."""
    today = now.astimezone(EASTERN).date()
    try:
        response = requests.get(BEA_FEED, timeout=5)
        response.raise_for_status()
        bea = parse_bea(response.text)
    except (requests.RequestException, ValueError):
        bea = {}
    schedules = {}
    for row in items:
        code = row["series_id"]
        if not row.get("observation_date") or code not in BEA_CODES | set(RELEASE_IDS) | {"DRTSCILM"}:
            continue
        observed = date.fromisoformat(row["observation_date"])
        if (today - observed).days > 200:
            continue
        try:
            row["timing"].update(_vintages(code, observed, today))
        except (requests.RequestException, KeyError, TypeError, ValueError):
            pass
        rid = RELEASE_IDS.get(code)
        if rid and rid not in schedules:
            try:
                dates = _fred("release/dates", release_id=rid, include_release_dates_with_no_data="true",
                              realtime_start=(today - timedelta(days=120)).isoformat(),
                              realtime_end=(today + timedelta(days=65)).isoformat())["release_dates"]
                schedules[rid] = {date.fromisoformat(r["date"]) for r in dates}
            except (requests.RequestException, KeyError, ValueError, TypeError):
                schedules[rid] = set()
        apply_calendar(row, now, bea, schedules.get(rid))


def period_label(code, stamp, frequency):
    if code == "DRTSCILM":
        return str(stamp.to_period("Q") - 1)
    if frequency == "monthly":
        return stamp.strftime("%Y-%m")
    return stamp.date().isoformat()


def timing_markdown(records):
    table = ["| Series | Economic period | First FRED vintage | Next scheduled release | Freshness check |",
             "| --- | --- | --- | --- | --- |"]
    revisions = []
    times = []
    for row in records:
        info = row.get("timing") or {}
        if not info:
            continue
        if info.get("retrieved_utc"):
            times.append(info["retrieved_utc"])
        code = row["series_id"]
        due = info.get("due", "—")
        if info.get("scheduled_utc"):
            due = datetime.fromisoformat(info["scheduled_utc"]).astimezone(EASTERN).strftime("%Y-%m-%d %H:%M ET")
        table.append(f"| {code} | {info['period']} | {info.get('first_seen') or '—'} | "
                     f"{due} | {info['basis']} |")
        if info.get("revisions"):
            r = info["revisions"][-1]
            revisions.append(f"- {code} ({r['period']}) changed from {r['first']} on {r['first_on']} "
                             f"to {r['latest']} on {r['revised_on']}.")
    if len(table) == 2:
        return ""
    parts = ["## Release timing and revisions",
             "An age check applies when no matched calendar is available. A dash means timing was unverified. "
             "Bank survey periods approximate the preceding quarter. FRED vintage dates can differ from publication dates."]
    if times:
        parts.append(f"Observations retrieved between {min(times)} and {max(times)} UTC.")
    parts.append("\n".join(table))
    if revisions:
        parts.append("Latest revised observation per covered series in the 130-day lookback, "
                     "in raw source units before any growth calculation.")
        parts.append("\n".join(revisions))
    return "\n\n".join(parts)
