"""Constraint screening contracts, using synthetic dated news only.

Never turn unsupported legal assertions into binding findings or probabilities.
"""
from datetime import datetime, timezone
from types import SimpleNamespace
import json

from data.news_intelligence import normalize_headlines
from llm.constraint_analysis import (
    CONSTRAINT_CATEGORIES, analyze_constraints, empty_constraint_analysis,
    validate_constraint_analysis,
)

NOW = datetime(2026, 12, 16, 18, tzinfo=timezone.utc)


def fixture():
    raw = [
        {
            "title": "Government considering export controls",
            "source": {"name": "Publisher A"},
            "publishedAt": "2026-12-16T16:00:00Z",
            "url": "https://news.example.com/a",
        },
        {
            "title": "Industry warns of costs",
            "source": {"name": "Publisher B"},
            "publishedAt": "2026-12-16T15:00:00Z",
            "url": "https://news.example.com/b",
        },
    ]
    news = normalize_headlines(raw, now=NOW)
    event = {
        "id": "E1",
        "title": "Proposed export controls",
        "status": "Emerging threat",
        "shock_types": ["Trade/supply chain"],
        "reason": "A reported proposal.",
        "evidence_ids": ["N1", "N2"],
    }
    return [event], news


def valid_raw():
    return {
        "items": [{
            "event_id": "E1", "applicable": True,
            "actor": "Government officials",
            "proposed_action": "Considering export restrictions",
            "action_evidence_ids": ["N1"],
            "constraints": [{
                "category": "Political", "effect": "Limits",
                "strength": "Uncertain",
                "statement": "Reported industry opposition to the proposal.",
                "evidence_ids": ["N2"],
            }, {
                "category": "Time", "effect": "Unclear",
                "strength": "Uncertain",
                "statement": "The reported implementation schedule is unresolved.",
                "evidence_ids": ["N1"],
            }],
            "counterevidence_ids": ["N2"],
            "conditional_outcomes": ["If implementation is delayed, timing may change."],
            "monitoring_triggers": ["Watch for an official published notice."],
        }],
    }


def test_categories_keep_economic_and_financial_separate_and_time_overlay():
    assert "Economic" in CONSTRAINT_CATEGORIES
    assert "Financial" in CONSTRAINT_CATEGORIES
    assert "Time" in CONSTRAINT_CATEGORIES
    assert "Constitutional/legal" in CONSTRAINT_CATEGORIES


def test_valid_constraint_records_are_event_linked_and_source_attributed():
    events, news = fixture()
    result = validate_constraint_analysis(valid_raw(), events, news, now=NOW)
    item = result["items"][0]
    assert item["event_id"] == "E1"
    assert item["status"] == "Preliminary"
    assert item["actor"] == "Government officials"
    assert item["constraints"][0]["category"] == "Political"
    assert item["constraints"][1]["category"] == "Time"
    assert item["constraints"][0]["source_status"].startswith("Attributed")
    assert item["counterevidence_ids"] == ["N2"]
    assert len(item["monitoring_triggers"]) == 1


def test_missing_or_fabricated_constraint_source_fails_closed():
    events, news = fixture()
    for invalid_ids in ([], ["N999"], ["N1", "N1"]):
        raw = valid_raw()
        raw["items"][0]["constraints"][0]["evidence_ids"] = invalid_ids
        result = validate_constraint_analysis(raw, events, news, now=NOW)
        assert result["items"][0]["status"] == "Unassessed"
    old = validate_constraint_analysis(valid_raw(), events, news,
        now=datetime(2027, 1, 1, tzinfo=timezone.utc))
    assert old["items"][0]["status"] == "Unassessed"


def test_headline_claim_cannot_be_declared_legally_binding():
    events, news = fixture()
    raw = valid_raw()
    raw["items"][0]["constraints"][0]["strength"] = "Binding"
    result = validate_constraint_analysis(raw, events, news, now=NOW)
    assert result["items"][0]["status"] == "Unassessed"


def test_only_event_linked_evidence_can_establish_constraint():
    events, news = fixture()
    events[0]["evidence_ids"] = ["N1"]
    result = validate_constraint_analysis(valid_raw(), events, news, now=NOW)
    assert result["items"][0]["status"] == "Unassessed"


def test_natural_disaster_without_decision_is_not_applicable():
    events, news = fixture()
    events[0]["title"] = "Storm damages infrastructure"
    raw = {"items": [{"event_id": "E1", "applicable": False}]}
    result = validate_constraint_analysis(raw, events, news, now=NOW)
    assert result["items"][0]["status"] == "Not applicable"


def test_missing_actor_and_policy_action_is_unassessed():
    events, news = fixture()
    raw = valid_raw()
    raw["items"][0]["actor"] = ""
    result = validate_constraint_analysis(raw, events, news, now=NOW)
    assert result["items"][0]["status"] == "Unassessed"


def test_missing_llm_key_does_not_generate_constraints():
    events, news = fixture()
    result = empty_constraint_analysis(events, "No model credentials.")
    assert result["items"][0]["status"] == "Unassessed"
    assert result["items"][0]["constraints"] == []


def test_fake_model_validated_without_network_calls():
    events, news = fixture()
    class FakeClient:
        def __init__(self):
            self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))
        def create(self, **kwargs):
            return SimpleNamespace(choices=[SimpleNamespace(
                message=SimpleNamespace(content=json.dumps(valid_raw()))
            )])
    result = analyze_constraints(events, news, client=FakeClient(), now=NOW)
    assert result["items"][0]["status"] == "Preliminary"
    assert result["items"][0]["constraints"][0]["evidence_ids"] == ["N2"]


def test_repeated_event_id_is_not_admitted():
    events, news = fixture()
    item = valid_raw()["items"][0]
    result = validate_constraint_analysis(
        {"items": [item, item]}, events, news, now=NOW
    )
    assert result["items"][0]["status"] == "Unassessed"
