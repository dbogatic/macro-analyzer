from datetime import date, datetime, time, timezone
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from psycopg.errors import UniqueViolation

from scripts import weekly_report as weekly


NOW = datetime(2026, 12, 29, 15, tzinfo=timezone.utc)
FIRST = date(2026, 12, 25)


@pytest.mark.parametrize("stamp,expected", [
    ("2026-03-13T21:59:00+00:00", "2026-03-06T17:00:00-06:00"),
    ("2026-03-13T22:00:00+00:00", "2026-03-13T17:00:00-05:00"),
    ("2026-11-06T22:59:00+00:00", "2026-10-30T17:00:00-05:00"),
    ("2026-11-06T23:00:00+00:00", "2026-11-06T17:00:00-06:00"),
])
def test_dst_and_boundary(stamp, expected):
    assert weekly.latest_slot(datetime.fromisoformat(stamp)).isoformat() == expected


@pytest.fixture
def providers(monkeypatch):
    monkeypatch.setattr(weekly, "settings", SimpleNamespace(newsapi_key="fake"))
    fred = Mock(return_value=[dict(series_id="UNRATE", status="available", value=4.2, unit="%",
                                   change_3m=.3, observation_date="2026-11-01")])
    monkeypatch.setattr(weekly, "fetch_monitor_snapshots", fred)
    monkeypatch.setattr(weekly, "fetch_geopolitical_snapshots", lambda **kwargs: [])
    monkeypatch.setattr(weekly, "fetch_recent_news", Mock(side_effect=RuntimeError("sensitive URL")))
    return fred


def test_missed_week_archives_only_latest_slot_and_skips_duplicate(providers):
    store = Mock()
    store.get_report.side_effect = [None, {"report_id": "exists"}]
    store.previous_report.return_value = None
    assert weekly.run(NOW, first_friday=date(2026, 12, 4), store=store) == "Saved"
    args = store.save_report.call_args.kwargs
    assert args["evidence"]["scheduled_for"] == "2026-12-25T17:00:00-06:00"
    assert args["evidence"]["prepared_at_utc"] == NOW.isoformat()
    assert args["evidence"]["origin"] == "weekly"
    assert args["mode"] == "long" and args["method"] == "deterministic"
    assert "news request failed" in args["report_markdown"]
    assert "sensitive URL" not in str(args)
    assert weekly.run(NOW, first_friday=FIRST, at=time(16), store=store) == "Already saved"
    assert store.get_report.call_args.args[0] == args["report_id"]
    assert store.save_report.call_count == providers.call_count == 1


def test_no_early_run_and_offline_preview(providers):
    store = Mock()
    assert weekly.run(NOW, first_friday=date(2027, 1, 1), store=store) == "Not due"
    assert not providers.called and not store.mock_calls
    assert "Preview only" in weekly.run(NOW, first_friday=FIRST)


def test_total_outage_retries_and_concurrent_insert_is_idempotent(providers):
    store = Mock()
    store.get_report.side_effect = [None, None, {"report_id": "winner"}]
    store.previous_report.return_value = None
    items = providers.return_value
    providers.return_value = []
    with pytest.raises(RuntimeError):
        weekly.run(NOW, first_friday=FIRST, store=store)
    store.save_report.assert_not_called()
    providers.return_value = items
    store.save_report.side_effect = UniqueViolation()
    assert weekly.run(NOW, first_friday=FIRST, store=store) == "Already saved"
