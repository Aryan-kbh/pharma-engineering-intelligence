"""Command line entry point for generation, ingestion, validation and analysis."""
import argparse
from contextlib import closing
import hashlib
import json
import logging
import math
from pathlib import Path
import sqlite3
import pandas as pd
from .schema import SCHEMA
from .generate import generate, validate_config
from .validate import validate
from .database import build_database
from .kpis import calculate, defect_counts, monthly_lines, UNITS
from .documents import create_documents

ROOT=Path(__file__).resolve().parents[2]
LOGGER=logging.getLogger(__name__)

def dump(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,indent=2,allow_nan=False)+"\n",encoding="utf-8")

def csv(frame,path):
    path.parent.mkdir(parents=True,exist_ok=True)
    frame.to_csv(path,index=False,lineterminator="\n",encoding="utf-8")

def write_raw(config,out):
    raw=generate(config)
    root=out/"data/raw"
    for t,frame in raw.items(): csv(frame,root/f"{t}.csv")
    dump(root/"generation_config.json",config)
    LOGGER.info("Generated %s synthetic raw records across %s tables",sum(map(len,raw.values())),len(raw))

def read_raw(out,config):
    root=out/"data/raw"; tables={}; fingerprints={}
    if json.loads((root/"generation_config.json").read_text(encoding="utf-8"))!=config:
        raise ValueError("Raw generation configuration differs. Regenerate or use the matching config.")
    for t in SCHEMA:
        path=root/f"{t}.csv"
        tables[t]=pd.read_csv(path,dtype=str,keep_default_na=False,encoding="utf-8")
        fingerprints[t]={"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"rows":len(tables[t]),"path":f"data/raw/{t}.csv"}
    return tables,fingerprints

def independent_check(conn,clean,metrics,monthly,categories):
    sql=dict(conn.execute((ROOT/"sql/kpis.sql").read_text(encoding="utf-8")).fetchall())
    if set(sql)!=set(metrics): raise RuntimeError("Python and SQL KPI keys differ")
    checks={}
    for k,v in metrics.items():
        sv=sql[k]
        ok=(v is None and sv is None) or (v is not None and sv is not None and math.isclose(v,sv,abs_tol=1e-10,rel_tol=1e-10))
        checks[k]={"python":v,"sql":sv,"match":ok}
    qcat=pd.read_sql_query((ROOT/"sql/defect_counts.sql").read_text(encoding="utf-8"),conn)
    qmonth=pd.read_sql_query((ROOT/"sql/monthly_lines.sql").read_text(encoding="utf-8"),conn)
    qrepeat=pd.read_sql_query((ROOT/"sql/recurrence_check.sql").read_text(encoding="utf-8"),conn)
    pd.testing.assert_frame_equal(categories.sort_values("category_id").reset_index(drop=True),qcat,check_dtype=False)
    pd.testing.assert_frame_equal(monthly.sort_values(["month","line_id"]).reset_index(drop=True),qmonth,check_dtype=False,rtol=1e-10,atol=1e-10)
    pd.testing.assert_frame_equal(clean["deviations"][["deviation_id","repeat_issue"]].sort_values("deviation_id").reset_index(drop=True),qrepeat,check_dtype=False)
    if not all(x["match"] for x in checks.values()): raise RuntimeError("KPI reconciliation failed.")
    return {"metrics":checks,"defect_counts_by_category_match":True,"monthly_line_metrics_match":True,"recurrence_rule_match":True}

def questions(conn):
    descriptions=[
        ("Q1","Which packaging line had the highest defect rate last month?","Previous calendar month relative to snapshot; ties resolved by line ID."),
        ("Q2","Which actions are overdue?","Both corrective and engineering types; open strictly before snapshot date."),
        ("Q3","How many milestones were completed on time?","Count completed on or before due date."),
        ("Q4","Which quality issues are recurring?","Flagged deviations grouped by line and category."),
        ("Q5","Which projects require immediate follow-up?","Active projects with overdue project end, milestone or engineering action; illustrative rule, not prioritisation approval.")]
    stmts=[s.strip() for s in (ROOT/"sql/assistant_questions.sql").read_text(encoding="utf-8").split(";") if s.strip()]
    # SQL file comments must not contain semicolons.
    if len(stmts)!=len(descriptions): raise RuntimeError("Question SQL count differs")
    answer=[]
    for (qid,q,criterion),statement in zip(descriptions,stmts):
        cur=conn.execute(statement)
        rows=[dict(zip([c[0] for c in cur.description],r)) for r in cur.fetchall()]
        answer.append({"question_id":qid,"question":q,"criterion":criterion,"sql":statement,"expected_rows":rows,"synthetic":True})
    return answer

def process(config,out):
    raw,fingerprints=read_raw(out,config)
    clean,issues,lineage,quarantine=validate(raw,config)
    for t,frame in clean.items():
        csv(frame,out/f"data/processed/{t}.csv")
        csv(frame,out/f"data/exports/{t}.csv")
    # Lineage and quality artefacts are separate from clean reporting tables.
    for name,frame in (("validation_findings",issues),("row_lineage",lineage),("quarantine",quarantine)):
        csv(frame,out/f"reports/{name}.csv")
    counts={t:{"raw":len(raw[t]),"accepted":len(clean[t]),"quarantined":len(raw[t])-len(clean[t])} for t in SCHEMA}
    if not all(len(clean[t]) for t in SCHEMA if t not in ("deviations","dependencies","actions")):
        raise RuntimeError("An essential table is empty after validation.")
    if sum(c["quarantined"] for c in counts.values())!=len(quarantine):
        raise RuntimeError("Lineage reconciliation failed.")
    dump(out/"reports/data_quality_summary.json",{"synthetic":True,"snapshot":config["as_of_date"],"tables":counts,
        "raw_fingerprints":fingerprints,"issue_counts":{str(k):int(v) for k,v in issues.code.value_counts().items()},
        "raw_rows":sum(map(len,raw.values())),"accepted_rows":sum(map(len,clean.values())),"quarantined_rows":len(quarantine),"findings":len(issues)})
    db=out/"data/database/engineering.sqlite"
    build_database(db,clean,config)
    metrics=calculate(clean,config); categories=defect_counts(clean); monthly=monthly_lines(clean)
    with closing(sqlite3.connect(db)) as conn:
        check=independent_check(conn,clean,metrics,monthly,categories)
        expected=questions(conn)
    dump(out/"reports/kpi_validation.json",check)
    dump(out/"reports/assistant_reference_questions.json",expected)
    csv(pd.DataFrame([{"metric":k,"value":v,"unit":UNITS[k],"as_of_date":config["as_of_date"]} for k,v in metrics.items()]),out/"data/exports/kpi_snapshot.csv")
    csv(categories,out/"data/exports/defect_counts_by_category.csv")
    csv(monthly,out/"data/exports/monthly_line_metrics.csv")
    all_dates=[v for t,f in clean.items() for col,kind in SCHEMA[t].columns.items() if kind=="date" for v in f[col].dropna()]
    calendar=pd.date_range(min([config["start_date"],*all_dates]),max([config["as_of_date"],*all_dates]),freq="D")
    csv(pd.DataFrame({"date":calendar.strftime("%Y-%m-%d"),"year":calendar.year,"month":calendar.strftime("%Y-%m"),"month_name":calendar.month_name(),"weekday":calendar.day_name(),"is_after_snapshot":(calendar>pd.Timestamp(config["as_of_date"])).astype(int)}),out/"data/exports/calendar.csv")
    csv(pd.DataFrame([{**config,"synthetic":1}]),out/"data/exports/snapshot.csv")
    docs=create_documents(out/"synthetic_documents",clean,config)
    LOGGER.info("Accepted %s records, quarantined %s, reconciled %s KPIs, created %s documents",sum(map(len,clean.values())),len(quarantine),len(metrics),len(docs))
    return {"rows":counts,"metrics":metrics,"documents":len(docs),"quarantined":len(quarantine)}

def main():
    parser=argparse.ArgumentParser(description="Fictional packaging engineering intelligence pipeline")
    parser.add_argument("command",choices=["run","generate","process"],nargs="?",default="run")
    parser.add_argument("--config",type=Path,default=ROOT/"config/default.json")
    parser.add_argument("--output",type=Path,default=ROOT)
    args=parser.parse_args()
    logging.basicConfig(level=logging.INFO,format="%(levelname)s %(message)s")
    config=json.loads(args.config.read_text(encoding="utf-8")); validate_config(config)
    if args.command in ("run","generate"): write_raw(config,args.output)
    if args.command in ("run","process"): process(config,args.output)

if __name__=="__main__": main()
