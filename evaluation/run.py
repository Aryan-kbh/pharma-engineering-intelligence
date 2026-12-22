"""Check point answers. No live calls, latency measurements or claims of generalisation."""
import json
import math
from app.store import ROOT, snapshot, load
from app.knowledge import Library
from app.intelligence import ask
from app.meetings import extract


def cases():
    inherited=load(ROOT/"reports/assistant_reference_questions.json")
    return [dict(id=r["question_id"],type="original",q=r["question"],expected=r["expected_rows"]) for r in inherited]+load(ROOT/"evaluation/cases.json")


def check(c,s,lib):
    q=c["q"]
    if c["type"]=="meeting":
        out=extract(q)
        assert [[r[k] for k in ("task","owner","deadline")] for r in out["actions"]]==c["items"]
        assert c.get("decision","Unspecified") in out["decisions"][0]
        for k in ("questions","warnings"):
            if k in c:
                assert len(out[k])==c[k]
    elif c["type"]=="search":
        result=lib.search(q)
        assert result.status==c["status"],result
        if "doc" in c:
            r=result.hits[0]
            assert (r.doc,r.line)==(c["doc"],c["line"]),r
            assert c["contains"] in result.answer and r.cite in result.answer
            assert r.text in lib.documents[r.doc].splitlines()[r.line-1]
    elif c["type"]=="ask":
        result=ask(s,q)
        assert result.intent==c["intent"],result.summary
        if "count" in c:
            assert len(result.rows)==c["count"]
        if "first" in c:
            assert result.rows[0]["segment"]==c["first"]
        if "contains" in c:
            assert c["contains"] in result.summary
        expected=c.get("value")
        if "ratio" in c:
            expected=c["ratio"][0]/c["ratio"][1]
        if "kpi" in c:
            expected=s.kpis[c["kpi"]]
        if expected is not None:
            assert math.isclose(result.value,expected,abs_tol=1e-10,rel_tol=0),result.summary
            assert result.source and result.period
        if c["intent"] in ("blocked","clarify"):
            assert not result.rows and result.value is None
    else:
        answer=ask(s,q)
        rows=answer.rows
        if c["id"]=="Q1":
            top=rows[0]
            rows=[dict(line_id=top["segment"],defective_units=top["defective"],
                       produced_units=top["produced"],defect_rate=top["defect_rate"])]
        if c["id"]=="Q3":
            rows=[{"on_time_completed":answer.value}]
        cols=c["expected"][0].keys()
        assert [{k:r[k] for k in cols} for r in rows]==c["expected"]


def run():
    if not __debug__:
        raise RuntimeError("Run without -O to enable assertions.")
    results=[]
    with snapshot() as s:
        lib=Library(s.cutoff)
        for c in cases():
            try:
                check(c,s,lib)
                status="pass"
            except Exception as exc:
                status="fail: "+type(exc).__name__+" "+str(exc)[:160]
            results.append({"id":c["id"],"type":c["type"],"status":status})
    return results


if __name__=="__main__":
    results=run()
    print(json.dumps(results,indent=2))
    raise SystemExit(int(any(r["status"]!="pass" for r in results)))
