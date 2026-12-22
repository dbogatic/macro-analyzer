"""Offline checks for publication dates, grounded notes and model input."""
from datetime import date, datetime, timezone
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from data.reader_briefing import reader_briefing
from data.research_library import LIBRARY, retrieve_research
from data.trend_analysis import LIMITS
from llm.evidence_shock import unassessed
from llm.monitor_report import build_monitor_evidence, create_monitor_report


def row(code, value, move, unit="%", **extra):
    return dict(series_id=code, label=code, value=value, change_3m=move, unit=unit,
                observation_date="2026-07-01", status="available") | extra


def stress():
    return [
        row("PAYEMS", -1.5, -2), row("AWHAETP", 33.5, -.9, "hours"),
        row("CCSA", 2_150_000, 400_000, "claims"), row("ICSA", 181_000, -17_000, "claims"),
        row("UNRATE", 4., -.1), row("INDPRO", 2., .3), row("BAMLH0A0HYM2", 4., .8, "pp"),
    ]


def test_catalog_metadata_and_valid_codes():
    assert len({study.url for study in LIBRARY}) == len(LIBRARY)
    for study in LIBRARY:
        assert date.fromisoformat(study.published)
        assert study.url.startswith("https://")
        assert study.title and study.topic and study.publisher and study.note
        assert study.series and set(study.series) <= LIMITS.keys()


@pytest.mark.parametrize("cutoff,expected", [(3, False), (4, False), (5, True)])
def test_no_same_day_or_later_research(cutoff, expected):
    notes = retrieve_research(reader_briefing(stress()), date(2026, 8, cutoff))
    assert any(item["publisher"] == "Cleveland Fed" for item in notes) is expected
    assert notes[0]["topic"] == "Job finding"
    assert set(notes[0]["matches"]) == {"PAYEMS", "AWHAETP", "CCSA"}
    assert notes == retrieve_research(reader_briefing(stress()[::-1]), date(2026, 8, cutoff))


def test_no_evidence_no_study():
    rows = [row("ICSA", 200000, 19999, "claims"), row("PAYEMS", 2, -1, status="stale"),
            row("UNRATE", 5, .3, observation_date="2027-01-01"),
            row("CCSA", 2_000_000, None, "claims"), row("AWHAETP", 33, -.5, status="unavailable")]
    assert not retrieve_research(reader_briefing(rows), date(2026, 8, 5))


@pytest.mark.parametrize("mode,count", [("short", 2), ("long", 4)])
def test_ai_and_fallback_share_the_archived_research(mode, count):
    now = datetime(2026, 8, 5, tzinfo=timezone.utc)
    evidence = build_monitor_evidence(stress(), [], unassessed("No news"), now=now)
    notes = evidence["research"]
    assert len(notes) == 4
    assert json.loads(json.dumps(notes)) == notes
    client = Mock()
    client.responses.create.return_value = SimpleNamespace(
        output_text=json.dumps({"questions": ["income"] if mode == "short" else ["income", "credit"]}))
    report, method = create_monitor_report(evidence, mode=mode, client=client)
    assert method == "ai_draft"
    request = json.loads(client.responses.create.call_args.kwargs["input"])
    assert request["research"] == notes[:count]
    client.responses.create.side_effect = RuntimeError("unavailable")
    fallback, method = create_monitor_report(evidence, mode=mode, client=client)
    assert method == "deterministic_fallback"
    for text in (report, fallback):
        assert text.count("## Research context") == 1
        for i, item in enumerate(notes):
            assert (item["url"] in text) == (i < count)
            assert (item["note"] in text) == (i < count)
        assert "Longer job searches" in text.split("## Executive summary")[1].split("\n\n")[1]
        closing = text.split("## Decisions and next checks")[1]
        assert "liquid savings" in closing and "JOLTS" in closing
    # Reports created before this feature remain renderable without retrofitting citations.
    evidence.pop("research")
    original, _ = create_monitor_report(evidence, mode=mode, use_ai=False)
    assert "## Research context" not in original
