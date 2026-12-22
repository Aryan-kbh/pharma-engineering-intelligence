"""Targeted Phase 5C2 regression probes, all injected transports."""
import json
import pytest
from app.conversation import respond
from app.planner import briefing
from app.store import snapshot
from evaluation.phase5a.provider import selection, simulate

@pytest.fixture
def store(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY","test-only")
    monkeypatch.setenv("PEI_LIVE_LIMIT","6")
    with snapshot() as s:
        yield s

def fake(obj):
    return lambda *_: {"choices":[{"message":{"content":json.dumps(obj)}}]}

@pytest.mark.parametrize("q",["How is our performance looking?", "How are we doing?", "How did we do in October?"])
@pytest.mark.parametrize("fn",["produced","scorecard","defect_rate"])
def test_no_arbitrary_measure(store,q,fn):
    t=respond(store,q,live=True,session={"_diagnostics":True},send=fake(selection(fn)))
    assert t.answer.intent=="clarify" and not t.answer.rows and t.answer.value is None
    assert t.mode.startswith("Offline fallback")

@pytest.mark.parametrize("q",["Where did we lose the most runtime in November?",
                            "Which line had the most lost runtime in November?"])
def test_rank_and_followup_survive_wrong_provider(store,q):
    state={"_diagnostics":True}
    t=respond(store,q,live=True,session=state,send=fake(selection("unsupported")))
    assert t.mode.startswith("Offline fallback")
    assert state["selection_diagnostic"]=="conflicting abstention"
    for turn,month in [(t,"2026-11"),(respond(store,"And how about October?",[t],
            live=True,session=state,send=fake(selection("defect_rate"))),"2026-10")]:
        expected=store._rows("SELECT line_id,sum(planned_downtime_min+unplanned_downtime_min) n "
            "FROM batches WHERE substr(production_date,1,7)=? GROUP BY line_id ORDER BY n DESC",(month,))[0]
        assert turn.answer.metric=="downtime_min"
        assert turn.answer.period.startswith(month)
        assert turn.answer.rows[0]["segment"]==expected["line_id"]
        assert turn.answer.value==expected["n"]

def test_context_request_and_brief_schema(store):
    state={}
    t=respond(store,"Highest downtime in November")
    def context(payload,key):
        data=json.loads(payload["messages"][1]["content"])
        assert "october" in data["resolved_question"] and "downtime" in data["resolved_question"]
        assert data["previous_topic"]=="downtime_min"
        return fake(selection("existing"))()
    b=respond(store,"How about October?",[t],live=True,session=state,send=context)
    assert b.mode.startswith("Live AI") and b.answer.period.startswith("2026-10")
    def select(payload,key):
        assert set(payload["response_format"]["json_schema"]["schema"]["properties"])=={"detail","focus"}
        return fake({"detail":"none","focus":"the batch mix"})()
    result=briefing(b,state,select)
    assert b.answer.summary in result and b.interpretation in result and b.followup in result
    assert "Can we check the batch mix?" in result
    assert "No live brief accepted" in briefing(b,state,fake({"detail":"none","focus":"approve release"}))

def test_simulation_diagnostics_no_raw_messages():
    report=simulate()
    assert report["real_requests"]==0 and report["simulated_requests"]==10
    assert all(r["grounding_correct"] for r in report["results"])
    assert "simulation-only" not in json.dumps(report)
    assert report["results"][0]["allowed_choices"]["function"]=="downtime_min"
