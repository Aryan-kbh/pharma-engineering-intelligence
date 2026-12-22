"""Non-destructive release check. Reprocess the supplied raw inputs in a temporary directory."""
import argparse
import csv
import json
import math
import platform
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import date,timedelta
from pathlib import Path
from app.report import export
from app.store import ROOT, snapshot
from app.conversation import respond
from app.knowledge import Library
from .workflow import TABLES, WINDOWS, read_db, require, report_sheet, worksheet


def read_csv(path):
    with path.open(encoding="utf-8-sig",newline="") as stream:
        return list(csv.DictReader(stream))


def csv_content(path):
    return path.read_bytes().replace(b"\r\n",b"\n")


def flat(cursor):
    return Counter(tuple("" if x is None else str(x) for x in row) for row in cursor)


def compare_detail(db,folder,table):
    require(table in TABLES,"Unexpected table")
    cur=db.execute(f'SELECT * FROM "{table}"')
    header=[col[0] for col in cur.description]
    with (folder/(table+".csv")).open(encoding="utf-8-sig",newline="") as f:
        reader=csv.reader(f)
        require(next(reader)==header,table+" columns")
        data=Counter(map(tuple,reader))
    require(data==flat(cur),table+" detail differs from SQLite")
    return sum(data.values())


def verify_exports(db,folder):
    counts={t:compare_detail(db,folder,t) for t in TABLES}
    require(sum(counts.values())==11820,"Accepted rows")
    cfg=json.loads((ROOT/"config/default.json").read_text())
    meta=read_csv(folder/"snapshot.csv")
    require(meta==[{k:str(v) for k,v in dict(cfg,synthetic=1).items()}],"Snapshot metadata")
    cursor=db.execute("SELECT * FROM snapshot")
    require([tuple(meta[0][c[0]] for c in cursor.description)]==[tuple(map(str,r)) for r in cursor],"Database snapshot")
    dates=[]
    for table in TABLES:
        for col in db.execute(f'PRAGMA table_info("{table}")'):
            key=col[1]
            if key.endswith("_date") or key in ("planned_start","planned_end","actual_start","actual_end"):
                dates.extend(r[0] for r in db.execute(f'SELECT "{key}" FROM "{table}" WHERE "{key}" IS NOT NULL'))
    calendar=read_csv(folder/"calendar.csv")
    start=date.fromisoformat(min(dates+[cfg["start_date"]]))
    last=date.fromisoformat(max(dates+[cfg["as_of_date"]]))
    require(len(calendar)==(last-start).days+1,"Calendar coverage")
    for n,r in enumerate(calendar):
        day=start+timedelta(days=n)
        require(r==dict(date=str(day),year=str(day.year),month=str(day)[:7],month_name=day.strftime("%B"),
                        weekday=day.strftime("%A"),is_after_snapshot=str(int(str(day)>cfg["as_of_date"]))),"Calendar row")
    for name,file in (("monthly_line_metrics","monthly_lines"),("defect_counts_by_category","defect_counts"),("kpi_snapshot","kpis")):
        cursor=db.execute((ROOT/"sql"/(file+".sql")).read_text())
        rows=[dict(zip((i[0] for i in cursor.description),r)) for r in cursor]
        exported=read_csv(folder/(name+".csv"))
        key={"monthly_lines":("month","line_id"),"defect_counts":("category_id",),"kpis":("metric",)}[file]
        idx=lambda r:tuple(r[k] for k in key)
        require(len(rows)==len(exported)==len(set(map(idx,rows))),name+" grain")
        for a,b in zip(sorted(rows,key=idx),sorted(exported,key=idx)):
            for k,value in a.items():
                ok=b[k]==value if isinstance(value,str) else math.isclose(value,float(b[k]),abs_tol=1e-10,rel_tol=0)
                require(ok,f"{name} {idx(a)} {k}")
            if file=="kpis":
                from src.pei.kpis import UNITS
                require(b["unit"]==UNITS[b["metric"]] and b["as_of_date"]==cfg["as_of_date"],"KPI units or date")
    files=set(TABLES)|{"calendar","snapshot","kpi_snapshot","monthly_line_metrics","defect_counts_by_category"}
    require({p.stem for p in folder.glob("*.csv")}==files,"Export inventory")
    return {"detail_rows":counts,"calendar_rows":len(calendar),"export_files":len(files)}


def verify():
    if not __debug__:
        raise RuntimeError("Run without -O")
    evidence={"python":platform.python_version(),"node":subprocess.check_output(["node","--version"],text=True).strip()}
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        for folder in ("data/raw","config","sql"):
            shutil.copytree(ROOT/folder,tmp/folder)
        run=subprocess.run([sys.executable,"main.py","process","--output",str(tmp)],cwd=ROOT,
                           capture_output=True,text=True,check=True)
        evidence["etl"]=run.stderr.strip().splitlines()[-1]
        for folder in ("data/exports","data/processed","reports","synthetic_documents"):
            before=ROOT/folder
            after=tmp/folder
            names={f.name for f in before.glob("*") if f.is_file()}
            require(names=={f.name for f in after.glob("*") if f.is_file()},folder+" inventory")
            for name in names:
                require(csv_content(before/name)==csv_content(after/name),folder+"/"+name)
            evidence[folder+"_reproduced"]=len(names)
        with read_db() as db,read_db(tmp) as replay:
            evidence.update(verify_exports(db,ROOT/"data/exports"))
            for table in TABLES+["snapshot"]:
                query=f'SELECT * FROM "{table}"'
                require(flat(db.execute(query))==flat(replay.execute(query)),table+" replay")
            require(dict(db.execute((ROOT/"sql/recurrence_check.sql").read_text()))==
                    dict(db.execute("SELECT deviation_id,repeat_issue FROM deviations")),"Repeat flags")
        with snapshot(tmp) as store:
            require(sum(store.audit().values())==11820,"Replay integrity")
            lib=Library(store.cutoff)
            require(len(lib.documents)==24,"Evidence collection")
            project=respond(store,"Show PR007")
            action=respond(store,"List its open engineering actions",[project])
            require([r["action_id"] for r in action.answer.rows]==["A00131"],"Project register")
            require("A00131" in lib.search("What actions are open for PR007?").answer,"Meeting linkage")
            evidence["project_trace"]="PR007 / A00131 / DOC-M03"
        r=export(tmp/"output",tmp)
        require(report_sheet(r)==worksheet(tmp/"reference"),"Weekly worksheet")
        require(r["period"]==" to ".join(WINDOWS["week"]) and r["previous_period"]==" to ".join(WINDOWS["prior_week"]),"Reporting weeks")
        require(any(a["action_id"]=="A00131" for a in r["engineering"]),"Missing project action")
        for ext in ("json","html"):
            name=f"Engineering_Review_{r['as_of']}.{ext}"
            require(csv_content(tmp/"output"/name)==csv_content(ROOT/"samples"/name),"Sample "+ext)
        evidence["report"]="verified against worksheet, both samples and action register"
        evidence["browser_and_static"]=subprocess.check_output([sys.executable,"verification/verify.py"],
            cwd=ROOT,text=True).strip().splitlines()
    return evidence


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--out",type=Path)
    opt=cli.parse_args()
    evidence=verify()
    if opt.out:
        opt.out.parent.mkdir(parents=True,exist_ok=True)
        with opt.out.open("x",encoding="utf-8") as f:
            json.dump(evidence,f,indent=2)
    print(json.dumps(evidence,indent=2))
