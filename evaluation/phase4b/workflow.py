"""Reconcile a common evidence sheet and measure two scripted paths on the same host."""
import argparse
import csv
import json
import platform
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path
from statistics import median, quantiles
from time import perf_counter_ns

from app.report import export
from app.store import ROOT

# The frozen review follows the completed Monday-Sunday weeks before 30 November.
WINDOWS={"prior_week":("2026-11-16","2026-11-22"),"week":("2026-11-23","2026-11-29")}
FIELDS="batches produced accepted rejected defective planned_min unplanned_min".split()
TABLES="actions batches defect_categories defects dependencies deviations equipment lines milestones owners products projects".split()


def read_db(root=ROOT):
    return closing(sqlite3.connect((root/"data/database/engineering.sqlite").as_uri()+"?mode=ro",uri=True))


def require(test,reason):
    if not test:
        raise ValueError(reason)


def indicators(rows):
    # Round only the final presentation of decimal fractions.
    out={}
    for item in rows:
        key=item["segment"]
        d={k:int(item[k]) for k in FIELDS}
        d.update(defect_rate=round(float(item["defect_rate"]),10),
                 rejection_rate=round(float(item["rejection_rate"]),10),
                 downtime_min=int(item["downtime_min"]))
        out[key]=d
    return out


def report_sheet(report):
    """Project the automated deliverable onto the same fields as the worksheet."""
    sheet={"cutoff":report["as_of"],"portfolio":report["portfolio"],
           "kpis":{k:round(v,10) for k,v in report["kpis"].items()},
           "engineering_late":report["late_engineering"],"corrective_open":report["open_corrective"],
           "repeat":{r["line_id"]+"/"+r["category_id"]:sorted(r["records"].split(", ")) for r in report["recurrence"]},
           "movement_pp":round(report["change_pp"],10),
           "by_line":indicators(report["weekly_lines"]),
           "line_changes":{r["segment"]:[round(r["previous_rate"],10),round(r["change_pp"],10)] for r in report["weekly_lines"]}}
    for key in WINDOWS:
        sheet[key]=indicators([report[key]])["All"]
    for key,ident in [("priority","project_id"),("late_milestones","milestone_id"),
                      ("engineering","action_id"),("late_corrective","action_id")]:
        sheet[key]=sorted(row[ident] for row in report[key])
    return sheet


def worksheet(folder,root=ROOT):
    """Script the analyst's SQL exports and spreadsheet calculations, without human delays."""
    folder.mkdir(parents=True,exist_ok=True)
    with read_db(root) as db:
        def extract(name,sql,params=()):
            path=folder/(name+".csv")
            cur=db.execute(sql,params)
            with path.open("w",encoding="utf-8",newline="") as f:
                writer=csv.writer(f)
                writer.writerow([d[0] for d in cur.description])
                writer.writerows(cur)
            with path.open(encoding="utf-8",newline="") as f:
                return list(csv.DictReader(f))
        cutoff=db.execute("SELECT as_of_date FROM snapshot").fetchone()[0]
        require(cutoff=="2026-11-30","Different cutoff requires a new worksheet")
        kpis=extract("scorecard",(root/"sql/kpis.sql").read_text())
        projects=extract("projects","SELECT project_id,status,planned_end FROM projects")
        gates=extract("milestones","SELECT milestone_id,project_id,due_date FROM milestones WHERE completion_date IS NULL")
        actions=extract("actions","SELECT action_id,action_type,due_date,project_id FROM actions WHERE completion_date IS NULL")
        repeats=extract("repeat","""SELECT b.line_id,d.category_id,d.deviation_id FROM deviations d
            JOIN batches b ON d.batch_id=b.batch_id WHERE repeat_issue=1""")
        periods={w:extract(w,"""SELECT line_id,produced_units produced,accepted_units accepted,
            rejected_units rejected,defective_units defective,planned_downtime_min planned_min,
            unplanned_downtime_min unplanned_min FROM batch_quality WHERE production_date BETWEEN ? AND ?""",dates)
                 for w,dates in WINDOWS.items()}
    def aggregate(rows):
        d={k:sum(int(r[k]) for r in rows) for k in FIELDS[1:]}
        d["batches"]=len(rows)
        d["downtime_min"]=d["planned_min"]+d["unplanned_min"]
        d["defect_rate"]=d["defective"]/d["produced"]
        d["rejection_rate"]=d["rejected"]/d["produced"]
        return d
    late=[a for a in actions if a["due_date"]<cutoff]
    missed=[g for g in gates if g["due_date"]<cutoff]
    late_ids={i["project_id"] for i in missed+late}
    portfolio={}
    groups={}
    for p in projects:
        portfolio[p["status"]]=portfolio.get(p["status"],0)+1
    for r in repeats:
        groups.setdefault(r["line_id"]+"/"+r["category_id"],[]).append(r["deviation_id"])
    totals={k:aggregate(rows) for k,rows in periods.items()}
    current,prior=totals["week"],totals["prior_week"]
    sheet={"cutoff":cutoff,"kpis":{r["metric"]:round(float(r["value"]),10) for r in kpis},
           "portfolio":portfolio,"repeat":{k:sorted(v) for k,v in groups.items()},
           "priority":sorted(p["project_id"] for p in projects if p["status"]=="Active" and
                        (p["planned_end"]<cutoff or p["project_id"] in late_ids)),
           "late_milestones":sorted(g["milestone_id"] for g in missed),
           "engineering":sorted(a["action_id"] for a in actions if a["action_type"]=="Engineering"),
           "late_corrective":sorted(a["action_id"] for a in late if a["action_type"]=="Corrective"),
           "engineering_late":sum(a["action_type"]=="Engineering" for a in late),
           "corrective_open":sum(a["action_type"]=="Corrective" for a in actions),
           "movement_pp":round(100*(current["defect_rate"]-prior["defect_rate"]),10),
           "by_line":{},"line_changes":{}}
    def rounded(d):
        return {k:round(v,10) for k,v in d.items()}
    for k,d in totals.items():
        sheet[k]=rounded(d)
    for line in sorted({b["line_id"] for b in periods["week"]}):
        rows={w:aggregate([r for r in period if r["line_id"]==line]) for w,period in periods.items()}
        sheet["by_line"][line]=rounded(rows["week"])
        prev=rows["prior_week"]["defect_rate"]
        sheet["line_changes"][line]=[round(prev,10),round(100*(rows["week"]["defect_rate"]-prev),10)]
    return sheet


def run_pair(folder,order):
    sheets={}
    times={}
    for key in order:
        dest=folder/key
        start=perf_counter_ns()
        sheet=worksheet(dest) if key=="worksheet" else report_sheet(export(dest))
        (dest/"evidence.json").write_text(json.dumps(sheet,sort_keys=True),encoding="utf-8")
        times[key]=(perf_counter_ns()-start)/1_000_000
        sheets[key]=sheet
    require(sheets["worksheet"]==sheets["automated"],"Worksheet and report disagree")
    return dict(order=order,ms=times,match=True)


def benchmark():
    keys=["worksheet","automated"]
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp)
        # One discarded warm-up pair. Use new output folders for every pair.
        run_pair(base/"warmup",keys)
        runs=[run_pair(base/str(i),keys[::-1] if i%2 else keys) for i in range(12)]
    summary={}
    for k in keys:
        v=[r["ms"][k] for r in runs]
        q1,_,q3=quantiles(v,n=4,method="inclusive")
        summary[k]={"median_ms":median(v),"q1_ms":q1,"q3_ms":q3,"min_ms":min(v),"max_ms":max(v)}
    return {"scope":"scripted local wall time only, no humans or API calls",
            "host":dict(system=platform.system(),machine=platform.machine(),python=platform.python_version(),
                        sqlite=sqlite3.sqlite_version,clock="perf_counter_ns"),
            "warmup_pairs":1,"measured_pairs":len(runs),"summary":summary,"pairs":runs}


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--out",type=Path)
    opt=cli.parse_args()
    data=benchmark()
    if opt.out:
        opt.out.parent.mkdir(parents=True,exist_ok=True)
        with opt.out.open("x",encoding="utf-8") as f:
            json.dump(data,f,indent=2)
    print(json.dumps(data["summary"],indent=2))
