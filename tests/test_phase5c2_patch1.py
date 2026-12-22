"""Temporal filters are not output groupings. All provider responses are injected."""
import json

import pytest

from app.conversation import respond
from app.store import snapshot
from evaluation.phase5a.provider import selection


@pytest.fixture
def store(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY","test-only")
    monkeypatch.setenv("PEI_LIVE_LIMIT","6")
    with snapshot() as s:
        yield s


def transport(obj, *, month_allowed):
    def send(payload,key):
        schema=payload["response_format"]["json_schema"]["schema"]
        assert schema["additionalProperties"] is False
        assert set(schema["required"])=={"function","view","grouping","register"}
        enum=schema["properties"]["grouping"]["enum"]
        assert ("month" in enum)==month_allowed
        assert {"default","shift","equipment"}<=set(enum)
        return {"choices":[{"message":{"content":json.dumps(obj)}}]}
    return send


@pytest.mark.parametrize("q,fn,view",[
    ("Which line had the highest downtime during September?","downtime_min","highest"),
    ("Highest total downtime last month","downtime_min","highest"),
    ("Which line had the highest downtime in 2026-09?","downtime_min","highest"),
    ("What was production this month?","produced","default"),
    ("Compare defect rates for L02 versus L03 in July.","defect_rate","default"),
    ("Compare total downtime in June vs July","downtime_min","default"),
])
def test_period_filter_does_not_offer_month(store,q,fn,view):
    expected=respond(store,q)
    assert expected.answer.rows and expected.request.group=="line"
    state={"_diagnostics":True}
    accepted=respond(store,q,live=True,session=state,
        send=transport(selection(fn,view),month_allowed=False))
    assert accepted.mode.startswith("Live AI")
    assert accepted.answer==expected.answer
    assert accepted.request.group=="line"
    # Malformed/nonconformant response must not be silently corrected or accepted.
    rejected=respond(store,q,live=True,session=state,
        send=transport(selection(fn,view,group="month"),month_allowed=False))
    assert rejected.mode.startswith("Offline fallback")
    assert state["selection_diagnostic"]=="unsupported grouping"
    assert rejected.answer==expected.answer
    assert rejected.request.group=="line"


@pytest.mark.parametrize("fn,view",[("existing","default"),("downtime_min","highest")])
def test_period_followup_keeps_ranking(store,fn,view):
    previous=respond(store,"Which line had the highest downtime during September?")
    q="And for August?"
    expected=respond(store,q,[previous])
    assert expected.request.group=="line" and expected.request.rank=="highest"
    state={"_diagnostics":True}
    accepted=respond(store,q,[previous],live=True,session=state,
        send=transport(selection(fn,view),month_allowed=False))
    assert accepted.mode.startswith("Live AI") and accepted.answer==expected.answer
    rejected=respond(store,q,[previous],live=True,session=state,
        send=transport(selection(fn,view,group="month"),month_allowed=False))
    assert rejected.mode.startswith("Offline fallback")
    assert state["selection_diagnostic"]=="unsupported grouping"
    assert rejected.answer==expected.answer


@pytest.mark.parametrize("q,fn,view",[
    ("Show defect rate by month","defect_rate","default"),
    ("Monthly production volume","produced","trend"),
    ("Plot the downtime trend","downtime_min","trend"),
    ("Show accepted units month by month","accepted","default"),
])
def test_requested_monthly_aggregation_remains_available(store,q,fn,view):
    expected=respond(store,q)
    assert expected.request.group=="month" and len(expected.answer.rows)>1
    actual=respond(store,q,live=True,session={"_diagnostics":True},
        send=transport(selection(fn,view,group="month"),month_allowed=True))
    assert actual.mode.startswith("Live AI")
    assert actual.answer==expected.answer and actual.request.group=="month"
    assert all(len(row["segment"])==7 for row in actual.answer.rows)


def test_ambiguous_request_in_month_is_not_a_scorecard(store):
    state={"_diagnostics":True}
    actual=respond(store,"How did we do last month?",live=True,session=state,
        send=transport(selection("scorecard"),month_allowed=False))
    assert actual.mode.startswith("Offline fallback")
    assert state["selection_diagnostic"]=="ambiguous request"
    assert actual.answer.intent=="clarify" and not actual.answer.rows


def test_nonproduction_month_grouping_still_invalid(store):
    # The explicit cue makes month available at schema level, but the
    # function/view combination must still pass the original allowlist.
    state={"_diagnostics":True}
    actual=respond(store,"Show projects by month",live=True,session=state,
        send=transport(selection("projects",group="month"),month_allowed=True))
    assert actual.mode.startswith("Offline fallback")
    assert state["selection_diagnostic"]=="invalid grouping"
