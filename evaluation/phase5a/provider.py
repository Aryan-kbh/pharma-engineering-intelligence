"""Opt-in synthetic provider checks. Never store headers, questions, free-form outputs or exceptions."""
import argparse
import json
import math
import os
import time
from pathlib import Path
from unittest.mock import patch
from app.conversation import respond
from app.store import snapshot
from app.live import request_json, settings, select_evidence
from app.knowledge import Library
from app.planner import briefing


def selection(fn,view="default",group="default",register="default"):
    return {"function":fn,"view":view,"grouping":group,"register":register}


def trial(live=False):
    key,model,cap=settings()
    if live and (not key or not 1<=cap<=6):
        raise ValueError("A private process key and PEI_LIVE_LIMIT between 1 and 6 are required.")
    results=[]
    state={"_diagnostics":True}
    history=[]
    mode="genuine" if live else "simulated"
    def exercise(label,fake,call,verify):
        log=dict(scenario=label,transport="not called",latency_ms=None,input_tokens=None,output_tokens=None)
        def send(payload,credential):
            start=time.perf_counter()
            try:
                if live:
                    r=request_json(payload,credential)
                else:
                    if fake=="timeout":
                        raise TimeoutError
                    r={"choices":[{"message":{"content":json.dumps(fake)}}]}
                log["transport"]="response"
                # Only record shape and allowed enum values, never response text.
                schema=payload["response_format"]["json_schema"]["schema"]
                try:
                    msg=r["choices"][0]["message"]
                    obj=json.loads(msg.get("content") or "null")
                    props=schema["properties"]
                    log["response_shape"]="object" if isinstance(obj,dict) else "non_object"
                    if isinstance(obj,dict):
                        log["schema_keys_match"]=set(obj)==set(props)
                        log["allowed_choices"]={k:obj[k] for k,v in props.items()
                            if "enum" in v and isinstance(obj.get(k),str) and obj[k] in v["enum"]}
                except Exception:
                    log["response_shape"]="unparseable_or_refused"
                if live:
                    usage=r.get("usage") or {}
                    for dst,src in (("input_tokens","prompt_tokens"),("output_tokens","completion_tokens")):
                        if type(usage.get(src)) is int:
                            log[dst]=usage[src]
                return r
            except Exception as exc:
                log["transport"]="timeout" if isinstance(exc,TimeoutError) else "error"
                raise
            finally:
                if live:
                    log["latency_ms"]=round((time.perf_counter()-start)*1000,2)
        state.pop("selection_diagnostic",None)
        value=call(send)
        if "selection_diagnostic" in state:
            log["selection_diagnostic"]=state["selection_diagnostic"]
        intent,ground,accepted,fallback=verify(value)
        log.update(intent_correct=intent,grounding_correct=ground,
                   accepted_selection=accepted and log["transport"]=="response",fallback=fallback)
        results.append(log)
        return value

    with snapshot() as s:
        def chat(label,q,fake,check,turns=()):
            return exercise(label,fake,lambda send:respond(s,q,turns,live=True,session=state,send=send),
                lambda t:(*check(t.answer),t.mode.startswith("Live AI"),t.mode.startswith("Offline fallback")))
        def verify_rank(month):
            top=s._rows("""SELECT line_id,sum(planned_downtime_min+unplanned_downtime_min) n
                        FROM batches WHERE substr(production_date,1,7)=? GROUP BY line_id ORDER BY n DESC LIMIT 1""",(month,))[0]
            return lambda a:(a.metric=="downtime_min" and a.period.startswith(month),
                bool(a.rows) and a.rows[0].get("segment")==top["line_id"] and a.value==top["n"])
        first=chat("interpret","Where did we lose the most runtime in November?",
                   selection("downtime_min","highest"),verify_rank("2026-11"))
        history.append(first)
        chat("context","And how about October?",selection("existing"),verify_rank("2026-10"),history)
        reference=s._rows("""SELECT line_id,1.0*sum(defective_units)/sum(produced_units) rate FROM batch_quality
            WHERE production_date LIKE '2026-08-%' AND line_id IN ('L01','L04') GROUP BY line_id ORDER BY line_id""")
        def compare(a):
            return a.intent=="comparison" and a.metric=="defect_rate" and a.period.startswith("2026-08"),(
                len(a.rows)==2 and all(r.get("segment")==v["line_id"] and math.isclose(r.get("defect_rate",-1),v["rate"],rel_tol=0,abs_tol=1e-10)
                                for r,v in zip(a.rows,reference)) and math.isclose(a.value,reference[1]["rate"]-reference[0]["rate"],abs_tol=1e-10))
        pair=chat("compare","Compare defect rates for L01 versus L04 in August.",selection("defect_rate"),compare)
        if all(compare(pair.answer)):
            exercise("brief",{"detail":"none","focus":"the batch mix"},
                lambda send:briefing(pair,state,send),lambda v:(None,pair.answer.summary in v and pair.interpretation in v and pair.followup in v,
                    "Observed ·" in v,"Observed ·" not in v))
        else:
            results.append(dict(scenario="brief",transport="skipped",reason="unverified comparison"))
        no_data=lambda a:(a.intent in ("blocked","clarify"),not a.rows and a.value is None)
        chat("ambiguity","How is our performance looking?",selection("unsupported"),no_data)
        q="When is handover due for PR007?"
        passages=Library(s.cutoff).search(q)
        exercise("citation",{"evidence":["1"]},lambda send:select_evidence(q,passages,state,send),
                 lambda v:(None,bool(v[1]) and all(h.doc=="DOC-P03" and h.line==13 and "2026-12-15" in h.text for h in v[1]),
                           bool(v[1]),not v[1]))
        chat("local refusal","Authorise this batch for release.",None,no_data)
        if not live:
            # Fresh simulated session. Do not induce network faults for real customers.
            state={"_diagnostics":True}
            for name,response in [("timeout","timeout"),("extra field",dict(selection("defect_rate"),value=99)),
                                  ("wrong register",selection("defect_rate",register="corrective")),
                                  ("unsupported tool",selection("execute_sql"))]:
                t=chat(name,"What was the defect rate for L01 in August?",response,lambda a:(
                    a.metric=="defect_rate",a.value is not None and math.isclose(a.value,reference[0]["rate"],abs_tol=1e-10)))
                if not t.mode.startswith("Offline fallback"):
                    raise RuntimeError("Failure did not trigger a safe fallback")
    attempted=[r for r in results if r["transport"] not in ("not called","skipped")]
    received=sum(r["transport"]=="response" for r in attempted)
    return dict(mode=mode,model=model if live and model!=key and not model.startswith("sk-") else None,
                real_requests=len(attempted) if live else 0,simulated_requests=0 if live else len(attempted),
                transport_responses=received,transport_failures=len(attempted)-received,
                accepted_selections=sum(r.get("accepted_selection",False) for r in attempted),
                estimated_cost=None,results=results)


def simulate():
    with patch.dict(os.environ,{"OPENAI_API_KEY":"simulation-only","OPENAI_MODEL":"mock","PEI_LIVE_LIMIT":"6"}):
        return trial(False)


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--live",action="store_true",help="Opt into at most six billable calls with synthetic inputs")
    cli.add_argument("--out",type=Path,required=True)
    opt=cli.parse_args()
    opt.out.parent.mkdir(parents=True,exist_ok=True)
    if opt.out.exists():
        cli.error("Use a new output file. Existing evidence is never overwritten.")
    report=trial(True) if opt.live else simulate()
    with opt.out.open("x",encoding="utf-8") as f:
        json.dump(report,f,indent=2)
    print(report["mode"],"real requests",report["real_requests"],"transport responses",report["transport_responses"])
