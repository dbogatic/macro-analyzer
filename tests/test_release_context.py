from datetime import date, datetime, timezone

import pandas as pd
import pytest
import requests

from data import release_context as rc
from data.monitor_indicators import INDICATORS, make_snapshot
from data.trend_analysis import frequency_check, transmission

SPECS = {s.series_id: s for s in INDICATORS}
NOW = datetime(2026, 12, 22, 15, tzinfo=timezone.utc)
FEED = """BEGIN:VCALENDAR
BEGIN:VEVENT
SUMMARY:Personal Income and Outlays\\, October 2026
DTSTART;VALUE=DATE-TIME:20261125T133000Z
END:VEVENT
BEGIN:VEVENT
SUMMARY:Personal Income and Outlays\\, November 2026
DTSTART:20261223T133000Z
END:VEVENT
END:VCALENDAR"""


def bea_row(code="PCEC96"):
    raw = pd.Series([90., 100., 102.], index=pd.to_datetime(["2025-10-01", "2026-07-01", "2026-10-01"]))
    return make_snapshot(SPECS[code], raw, NOW.date())


@pytest.mark.parametrize("code", sorted(rc.BEA_CODES))
def test_latest_release_is_current_until_next_publication(code):
    row = bea_row(code)
    assert row["status"] == "stale" and row["age_days"] == 82
    assert row["annualized_3m"] == pytest.approx(100 * (1.02 ** 4 - 1))
    calendar = rc.parse_bea(FEED)
    rc.apply_calendar(row, NOW, calendar, [])
    assert row["status"] == "available"
    assert row["timing"]["due"] == "2026-12-23"
    assert row["timing"]["next_period"] == "2026-11-01"
    assert "08:30 ET" in rc.timing_markdown([row])
    rc.apply_calendar(row, datetime(2026, 12, 23, 13, 30, tzinfo=timezone.utc), calendar, [])
    assert row["status"] == "stale"


def test_missing_or_ambiguous_calendar_never_promotes_old_periods():
    canceled = FEED.replace("DTSTART:", "STATUS:CANCELLED\nDTSTART:")
    for text in ("", canceled, FEED + FEED.replace("20261223", "20261224")):
        row = bea_row()
        rc.apply_calendar(row, NOW, rc.parse_bea(text), [])
        assert row["status"] == "stale"
    row = bea_row()
    row["observation_date"] = "2026-09-01"
    rc.apply_calendar(row, NOW, rc.parse_bea(FEED), [])
    assert row["status"] == "stale"


def test_fred_schedule_requires_matching_vintage_and_allows_release_day():
    row = dict(series_id="ICSA", status="available", observation_date="2026-12-12",
               timing={"first_seen": "2026-12-17"})
    dates = [date(2026, 12, 17), date(2026, 12, 24)]
    rc.apply_calendar(row, NOW, {}, dates[1:])
    assert "due" not in row["timing"]
    rc.apply_calendar(row, NOW.replace(day=24), {}, dates)
    assert row["status"] == "available"
    rc.apply_calendar(row, NOW.replace(day=25), {}, dates)
    assert row["status"] == "stale"


def test_source_revisions_omit_truncated_initial_vintages(monkeypatch):
    data = [
        {"date": "2026-09-01", "realtime_start": "2026-10-29", "value": "120"},
        {"date": "2026-09-01", "realtime_start": "2026-11-25", "value": "121"},
        {"date": "2026-10-01", "realtime_start": "2026-11-25", "value": "125"},
    ]
    monkeypatch.setattr(rc, "_fred", lambda *args, **kwargs: {"observations": data})
    info = rc._vintages("PCEC96", date(2026, 10, 1), NOW.date())
    assert info["first_seen"] == "2026-11-25"
    assert info["revisions"][0]["latest"] == 121
    data[0]["realtime_start"] = "2026-05-24"
    assert not rc._vintages("PCEC96", date(2026, 10, 1), NOW.date())["revisions"]


def test_provider_outage_preserves_age_screen_without_errors_in_evidence(monkeypatch):
    def offline(*args, **kwargs):
        raise requests.Timeout("private-provider-url")

    monkeypatch.setattr(rc.requests, "get", offline)
    row = bea_row()
    rc.enrich_releases([row], NOW)
    assert row["status"] == "stale" and "private-provider-url" not in str(row)


def test_bank_history_aligns_by_economic_quarter_and_uses_net_level():
    raw = pd.Series([5.3, 8.1, 0., 1.7], index=pd.date_range("2026-01-01", periods=4, freq="QS"))
    row = make_snapshot(SPECS["DRTSCILM"], raw, NOW.date())
    assert row["observation_date"] == "2026-10-01"
    assert row["timing"]["period"] == "2026Q3"
    assert row["quarter_closes"]["2026Q3"] == 1.7
    lead = dict(series_id="BAMLH0A0HYM2", status="available", unit="pp",
                quarter_closes={"2025Q4": 3., "2026Q1": 4., "2026Q2": 4., "2026Q3": 4.})
    bank = transmission([row, lead])[0]["rows"][1]
    assert bank["moves"] == [8.1, 0., 1.7]
    assert bank["states"] == ["", "Small", "Small"]


def test_relative_size_requires_coverage_and_positive_scale():
    row = dict(change_3m=-4., observation_date="2026-11-01")
    for step in (0, 2):
        row["quarter_closes"] = {str(q): i * step for i, q in enumerate(
            pd.period_range("2021Q2", periods=21, freq="Q"))}
        earlier, recent = frequency_check(row, 1)
        assert "relative_size" not in earlier
        assert recent.get("relative_size") == (2. if step else None)
