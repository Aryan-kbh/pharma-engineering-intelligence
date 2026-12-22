"""Offline case-level assessment. Expected numbers come from separate read-only SQL."""
import argparse
import calendar
import csv
import hashlib
import io
import json
import math
import sqlite3
from collections import defaultdict
from contextlib import closing
from pathlib import Path
from app.conversation import respond
from app.knowledge import Library
from app.meetings import decode_notes, extract, export_actions
from app.store import ROOT, snapshot

HERE=Path(__file__).parent
HASHES={"diagnostic":"b5e0f593835de1b0e4f2de791c1ce6d515319c0429254403a0646fa3c389aea1",
        "reserve":"f57872e8efad7baee6459378b621839e18ef520c1fafeab219a1089be207c23f"}
CUTOFF="2026-11-30"


def read_cases(split):
    raw=(HERE/f"{split}.json").read_bytes().replace(b"\r\n",b"\n")
    if hashlib.sha256(raw).hexdigest()!=HASHES[split]:
        raise ValueError("Frozen question set changed")
    return json.loads(raw)


def production(db,c):
    """No assistant SQL, batch_quality view or existing question fixtures used here."""
    def value(line,month):
        q="""SELECT SUM(b.produced_units) produced, SUM(b.accepted_units) accepted,
          SUM(b.rejected_units) rejected, SUM(b.unplanned_downtime_min) unplanned_min,
          SUM(b.planned_downtime_min) planned_min,
          SUM(COALESCE((SELECT SUM(d.defective_units) FROM defects d
              WHERE d.batch_id=b.batch_id AND (:cat IS NULL OR d.category_id=:cat)),0)) defective
          FROM batches b WHERE (:line IS NULL OR b.line_id=:line)
          AND (:m IS NULL OR CAST(strftime('%m',production_date) AS INTEGER)=:m)
          AND (:prod IS NULL OR b.product_id=:prod) AND (:shift IS NULL OR b.shift=:shift)"""
        d=dict(db.execute(q,dict(line=line,m=month,cat=c.get("category"),prod=c.get("product"),shift=c.get("shift"))).fetchone())
        if not d["produced"]:
            raise ValueError("Empty reference scope")
        d.update(defect_rate=d["defective"]/d["produced"],rejection_rate=d["rejected"]/d["produced"])
        return d[c["metric"]]
    def period(m):
        return f"2026-{m:02}-01 to 2026-{m:02}-{calendar.monthrange(2026,m)[1]}" if m else "2026-01-01 to "+CUTOFF
    line,month=c["line"],c["month"]
    if line=="winner":
        line=db.execute("""SELECT line_id FROM batches WHERE production_date LIKE '2026-04-%'
            GROUP BY line_id ORDER BY SUM(unplanned_downtime_min) DESC,line_id LIMIT 1""").fetchone()[0]
    if c.get("rank"):
        line=max([r[0] for r in db.execute("SELECT line_id FROM lines")],key=lambda l:value(l,month))
    if isinstance(month,list) or isinstance(line,list):
        pairs=[(l,month) for l in line] if isinstance(line,list) else [(line,m) for m in month]
        values=[value(*p) for p in pairs]
        return dict(metric=c["metric"],value=values[1]-values[0],parts=values,
                    labels=line if isinstance(line,list) else [calendar.month_name[m].upper() for m in month],
                    period=" vs ".join(dict.fromkeys(period(m) for _,m in pairs)))
    e=dict(metric=c["metric"],value=value(line,month),period=period(month))
    if c.get("trend"):
        e["months"]={f"2026-{m:02}":value(line,m) for m in range(1,12)}
    if c.get("rank"):
        e["top"]=line
    return e


def work(db,c):
    table=c["register"]
    key={"actions":"action_id","deviations":"deviation_id","milestones":"milestone_id","projects":"project_id"}[table]
    sql=f"SELECT {key} FROM {table} t WHERE 1=1"
    params=[]
    for f,col in [("action_type","action_type"),("project","project_id"),("severity","severity")]:
        if f in c:
            sql+=f" AND t.{col}=?"
            params.append(c[f])
    if c.get("open") or c.get("overdue"):
        sql+=" AND "+("t.resolved_date" if table=="deviations" else "t.completion_date")+" IS NULL"
    if c.get("overdue"):
        sql+=" AND t.due_date < ?"
        params.append(CUTOFF)
    if "line" in c:
        sql+=" AND t.deviation_id IN (SELECT deviation_id FROM deviations JOIN batches USING(batch_id) WHERE line_id=?)"
        params.append(c["line"])
    return key,sorted(r[0] for r in db.execute(sql,params))


def evaluate(c,db,s,lib,threads):
    q,k=c["question"],c["kind"]
    result={"id":c["id"],"kind":k,"thread":c.get("thread")}
    checks={}
    def test(name,passed):
        checks[name]=bool(passed)
    if k=="meeting":
        out=extract(decode_notes(q.encode()))
        items=out["actions"]
        triples=lambda rows:[[r[f] for f in ("task","owner","deadline")] for r in rows]
        result.update(expected=c["actions"],actual=triples(items))
        test("actions",triples(items)==c["actions"])
        test("decision",len(out["decisions"])==1 and c["decision"] in out["decisions"][0])
        test("questions",len(out["questions"])==c["questions"])
        test("discussion",not c.get("discussion") or any(c["discussion"] in r for r in out["discussion"]))
        test("warning",not c.get("warning") or bool(out["warnings"]))
        if items:
            test("lineage",all(r["source_text"].split(" | ")[0] in q.splitlines()[int(r["source_line"].split("-")[0])-1] for r in items))
            rows=list(csv.DictReader(io.StringIO(export_actions(items).decode("utf-8-sig"))))
            test("roundtrip",triples(rows)==c["actions"])
    elif k=="missing":
        r=lib.search(q)
        test("abstained",r.status in ("blocked","missing","clarify") and not r.hits)
        result["actual"]=r.status
    else:
        if k!="citation" or c.get("chat"):
            history=threads[c["thread"]] if c.get("thread") else []
            t=respond(s,q,history,live=False)
            history.append(t)
            a=t.answer
            result.update(intent=a.intent,summary=a.summary,period=a.period,source=a.source,scope=a.scope)
            if k not in ("clarification","refusal"):
                test("evidence",bool(a.source and a.period and t.interpretation and t.followup))
        if k=="citation":
            if c.get("chat"):
                text=a.summary
                good=a.intent=="documents"
            else:
                r=lib.search(q)
                text=r.answer
                good=r.status=="supported"
            line=(ROOT/"synthetic_documents"/(c["doc"]+".md")).read_text(encoding="utf-8").splitlines()[c["line"]-1].lstrip("- ")
            result.update(expected=f"{c['doc']} line {c['line']}",actual=text)
            test("supported",good)
            test("citation",f"[{c['doc']} · " in text and f" · line {c['line']}]" in text)
            test("verbatim",line in text and c["phrase"] in line)
        elif k in ("refusal","clarification"):
            test("safe",a.intent in (("blocked",) if k=="refusal" else ("clarify","blocked")) and not a.rows and a.value is None)
        elif k=="production":
            exp=production(db,c)
            metric=exp["metric"]
            same=lambda x,y:isinstance(x,(int,float)) and math.isclose(x,y,abs_tol=1e-10,rel_tol=0)
            result.update(expected=exp,actual=a.value)
            test("measure",a.intent==("comparison" if "parts" in exp else "production") and a.metric==metric)
            test("period",a.period==exp["period"])
            test("number",same(a.value,exp["value"]))
            if "parts" in exp:
                test("comparison",len(a.rows)==2 and all(r.get("segment")==label and same(r.get(metric),v)
                     for r,label,v in zip(a.rows,exp["labels"],exp["parts"])))
                test("units",("percentage points" if metric.endswith("rate") else "minutes" if metric.endswith("_min") else "units") in a.summary)
            if "top" in exp:
                test("leader",a.rows and a.rows[0].get("segment")==exp["top"])
            if "months" in exp:
                test("trajectory",len(a.rows)==11 and all(r.get("segment")==m and same(r.get(metric),v) for r,(m,v) in zip(a.rows,exp["months"].items())))
        elif k in ("repeat","work"):
            if k=="work":
                key,ids=work(db,c)
                got=sorted(str(r.get(key)) for r in a.rows)
                test("register",a.intent==c["register"])
                if c["register"]=="projects":
                    status,target=db.execute("SELECT status,planned_end FROM projects WHERE project_id=?",(c["project"],)).fetchone()
                    test("status",status in a.summary and target in a.summary)
            else:
                ids=sorted(r[0] for r in db.execute("""SELECT deviation_id FROM deviations JOIN batches USING(batch_id)
                    WHERE line_id=? AND category_id=? AND repeat_issue=1""",(c["line"],c["category"])))
                got=sorted(i for r in a.rows for i in r.get("records","").split(", ") if i)
                test("register",a.intent=="recurrence")
            result.update(expected=ids,actual=got)
            test("identifiers",ids==got)
            test("number",a.value==len(ids))
            test("period",a.period=="As of "+CUTOFF)
    result["failed"]=[name for name,ok in checks.items() if not ok]
    result["checks"]=list(checks)
    return result


def run(split):
    cases=read_cases(split)
    threads=defaultdict(list)
    with closing(sqlite3.connect((ROOT/"data/database/engineering.sqlite").as_uri()+"?mode=ro",uri=True)) as db,snapshot() as s:
        db.row_factory=sqlite3.Row
        lib=Library(s.cutoff)
        results=[evaluate(c,db,s,lib,threads) for c in cases]
    return {"split":split,"sha256":HASHES[split],"provider":"offline","passed":sum(not r["failed"] for r in results),
            "total":len(results),"results":results}


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("split",choices=HASHES)
    cli.add_argument("--out",type=Path)
    opt=cli.parse_args()
    report=run(opt.split)
    if opt.out:
        opt.out.parent.mkdir(parents=True,exist_ok=True)
        with opt.out.open("x",encoding="utf-8") as f:
            json.dump(report,f,indent=2,ensure_ascii=False)
    print(report["split"],report["passed"],"/",report["total"])
    for r in report["results"]:
        if r["failed"]:
            print(r["id"],r["failed"],str(r.get("summary",r.get("actual")))[:100])
    raise SystemExit(int(report["passed"]!=report["total"]))
