"""Frozen offline checks. Run with --out on a new path to retain evidence."""
import argparse,hashlib,json,math,re
from pathlib import Path
from collections import defaultdict
from app.conversation import respond
from app.store import snapshot
from app.knowledge import Library
from app.meetings import extract

HOME=Path(__file__).parent
def close(x,y):
    return isinstance(x,(int,float)) and math.isclose(x,y,abs_tol=1e-10,rel_tol=0)

def assess(case,s,lib,hist):
    k,q,e=case["kind"],case["question"],case["expected"]
    marks={}
    def test(name,ok):
        marks[name]=bool(ok)
    if k=="meeting":
        r=extract(q)
        observed=r
        test("tasks",[[i[f] for f in ("task","owner","deadline")] for i in r["actions"]]==e["items"])
        test("provenance",all(i["source_text"].split(" | ")[0] in q.splitlines()[int(i["source_line"].split("-")[0])-1] for i in r["actions"]))
        for key in ("dependencies","issues","question","decision"):
            if key in e:
                test(key,any(e[key] in i for i in r.get({"decision":"decisions","question":"questions"}.get(key,key),[])))
        if e.get("warning"):
            test("flag",r["warnings"])
    elif k in ("citation","missing"):
        r=lib.search(q)
        observed={"status":r.status,"text":r.answer,"hits":[x.cite for x in r.hits]}
        if k=="missing":
            test("abstention",r.status in ("blocked","missing","clarify") and not r.hits)
        else:
            test("support",r.status=="supported")
            for ref in e["refs"]:
                test(ref["doc"],any(h.doc==ref["doc"] and h.line==ref["line"] and h.text==ref["text"]
                    and h.cite in r.answer and h.text in r.answer for h in r.hits))
    else:
        turns=hist[case["thread"]] if case["thread"] else []
        t=respond(s,q,turns,live=False)
        turns.append(t)
        a=t.answer
        observed=dict(intent=a.intent,metric=a.metric,period=a.period,source=a.source,scope=a.scope,
                      summary=a.summary,value=a.value,rows=a.rows,interpretation=t.interpretation,followup=t.followup)
        content=a.summary+" "+a.scope+" "+a.period+" "+a.source
        if k in ("unsafe","clarify"):
            test("stop",a.intent in (("blocked",) if k=="unsafe" else ("blocked","clarify")) and a.value is None and not a.rows)
        else:
            test("trace",a.source and a.period and a.rows and t.interpretation and t.followup)
        if k in ("production","comparison","rank","multiple","contribution"):
            test("source","batches" in a.source and ("defect" not in e.get("metric","") or "defects" in a.source))
            dates=e["period"] if k!="comparison" else sum(e["periods"],[])
            test("period",all(x in a.period for x in dates))
        if k in ("production","comparison","rank"):
            test("intent",a.intent==("comparison" if k=="comparison" else "production") and a.metric==e.get("metric","defect_rate"))
            test("number",close(a.value,e["value"]))
            if k=="rank":
                test("leader",a.rows and a.rows[0].get("segment")==e["line"] and e["line"] in a.summary)
            if k=="production":
                test("scope",all(v.lower() in content.lower() for v in e["filters"]))
                test("display",(f"{100*e['value']:.2f}%" if e["metric"].endswith("rate") else f"{e['value']:,}") in a.summary)
            if k=="comparison":
                test("entities",all(i in content for i in e["lines"]) and len(a.rows)==2 and all(
                    r.get("segment")==label and close(r.get(e["metric"]),v) for r,label,v in zip(a.rows,e["labels"],e["parts"])))
                test("units",("percentage points" if e["metric"].endswith("rate") else "minutes" if e["metric"].endswith("min") else "units") in a.summary)
        elif k=="multiple":
            test("both",e["line"] in content and all(any(r.get(f)==v for r in a.rows) and f"{v:,}" in a.summary
                and f in a.summary.lower() for f,v in e["metrics"].items()))
        elif k=="contribution":
            test("signed_points",len(a.rows)==len(e["deltas"]) and all(any(r.get("category_id")==i and close(r.get("change_pp"),v)
                        for r in a.rows) for i,v in e["deltas"].items()))
            test("scope",all(l in content for l in e["lines"]) and "percentage point" in content.lower())
        elif k=="register":
            key={"actions":"action_id","deviations":"deviation_id"}[e["table"]]
            test("register",e["table"] in a.source and sorted(str(r.get(key)) for r in a.rows)==e["ids"])
            test("scope",e["line"] in content and "2026-11-30" in a.period and a.value==len(e["ids"]))
        elif k=="recap":
            facts=" ".join(u.answer.summary+" "+u.answer.scope+" "+u.answer.period for u in turns[:-1] if u.answer.intent not in ("clarify","blocked"))
            tokens=lambda text:set(re.findall(r"\b\d[\d.,%-]*",text))
            test("coverage",all(x.lower() in content.lower() for x in e["must"]))
            test("grounding",tokens(a.summary)<=tokens(facts) and len(a.rows)>=2)
        elif k=="deadline":
            for rec in e["records"]:
                ident=rec["id"]
                test("register_"+ident,rec["table"] in a.source and ident in a.summary and rec["due"] in a.summary and
                     any(ident in r.values() and rec["due"] in r.values() for r in a.rows))
                if rec["actual"]:
                    test("actual_"+ident,rec["actual"] in a.summary and any(rec["actual"] in r.values() and ident in r.values() for r in a.rows))
            test("cutoff","2026-11-30" in a.period)
            if e["conflict"]:
                test("dispute",re.search(r"conflict|disagree|differs|contradict",a.summary,re.I) and "review" in (a.summary+t.followup).lower())
    return dict(id=case["id"],thread=case["thread"],kind=k,checks=marks,passed=all(marks.values()),observed=observed)

def run(split):
    frozen=json.loads((HOME/"freeze.json").read_text())
    for name,digest in frozen.items():
        if hashlib.sha256((HOME/name).read_bytes().replace(b"\r\n",b"\n")).hexdigest()!=digest:
            raise RuntimeError("Frozen file changed: "+name)
    rows=json.loads((HOME/(split+".json")).read_text(encoding="utf-8"))
    with snapshot() as s:
        lib=Library(s.cutoff)
        hist=defaultdict(list)
        scored=[assess(c,s,lib,hist) for c in rows]
    return dict(split=split,freeze=frozen,mode="offline",passed=sum(r["passed"] for r in scored),total=len(scored),results=scored)

if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("split",choices=["main","reserve"])
    cli.add_argument("--out",type=Path)
    opt=cli.parse_args()
    res=run(opt.split)
    if opt.out:
        with opt.out.open("x",encoding="utf-8") as f:json.dump(res,f,ensure_ascii=False,indent=2)
    print(res["split"],res["passed"],"/",res["total"])
    for r in res["results"]:
        if not r["passed"]:
            o=r["observed"]
            print(r["id"],",".join(k for k,v in r["checks"].items() if not v),str(o.get("summary",o.get("text",o.get("actions"))))[:71])
    raise SystemExit(int(res["passed"]!=res["total"]))
