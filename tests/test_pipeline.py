import json
import sqlite3
import pandas as pd
import pytest
from pathlib import Path
from pei.database import ddl
from pei.pipeline import read_raw
from pei.schema import SCHEMA

@pytest.mark.parametrize("table",list(SCHEMA))
def test_database_rows_and_csv_agree(output,table):
    root,summary=output
    with sqlite3.connect(root/"data/database/engineering.sqlite") as db:
        data=pd.read_sql_query(f'SELECT * FROM "{table}"',db)
    csv=pd.read_csv(root/f"data/exports/{table}.csv")
    pd.testing.assert_frame_equal(data.fillna(""),csv.fillna(""),check_dtype=False)
    assert len(data)==summary["rows"][table]["accepted"]

def test_db_integrity(output):
    root,_=output
    with sqlite3.connect(root/"data/database/engineering.sqlite") as db:
        assert db.execute("PRAGMA integrity_check").fetchone()==("ok",)
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
        db.execute("PRAGMA foreign_keys=ON")
        with pytest.raises(sqlite3.IntegrityError):
            db.execute("INSERT INTO equipment VALUES ('bad','bad','bad')")

def test_exact_schema_sql():
    assert (Path(__file__).resolve().parents[1]/"sql/schema.sql").read_text()==ddl()

def test_all_kpi_agreement(output):
    root,_=output; check=json.loads((root/"reports/kpi_validation.json").read_text())
    assert len(check["metrics"])==20 and all(x["match"] for x in check["metrics"].values())
    assert check["defect_counts_by_category_match"] and check["monthly_line_metrics_match"] and check["recurrence_rule_match"]

def test_raw_config_mismatch(output,config):
    root,_=output
    with pytest.raises(ValueError,match="configuration differs"):
        read_raw(root,{**config,"seed":999})

def test_reference_questions(output):
    root,_=output
    questions=json.loads((root/"reports/assistant_reference_questions.json").read_text())
    q={x["question_id"]:x["expected_rows"] for x in questions}
    monthly=pd.read_csv(root/"data/exports/monthly_line_metrics.csv")
    oct=monthly[monthly.month=="2026-10"].sort_values(["packaging_defect_rate","line_id"],ascending=[False,True]).iloc[0]
    assert q["Q1"][0]["line_id"]==oct.line_id
    assert q["Q1"][0]["defect_rate"]==pytest.approx(oct.packaging_defect_rate)
    actions=pd.read_csv(root/"data/exports/actions.csv")
    assert set(x["action_id"] for x in q["Q2"])==set(actions[(actions.status!="Completed")&(actions.due_date<"2026-11-30")].action_id)
    milestones=pd.read_csv(root/"data/exports/milestones.csv")
    assert q["Q3"][0]["on_time_completed"]==len(milestones[milestones.completion_date.fillna("9999-12-31")<=milestones.due_date])
    assert sum(x["recurring_deviations"] for x in q["Q4"])==pd.read_csv(root/"data/exports/deviations.csv").repeat_issue.sum()
    assert q["Q5"]
def test_documents_traceable(output):
    root,_=output
    docs=json.loads((root/"synthetic_documents/manifest.json").read_text())
    keys=set()
    for t,s in SCHEMA.items(): keys.update(pd.read_csv(root/f"data/exports/{t}.csv")[s.pk])
    assert len(docs)>=12
    assert len({d["document_id"] for d in docs})==len(docs)
    for doc in docs:
        assert doc["synthetic"] and set(doc["source_record_ids"])<=keys
        text=(root/"synthetic_documents"/doc["filename"]).read_text()
        assert "FICTIONAL / SYNTHETIC" in text
        assert doc["document_id"] in text

def test_calendar_covers_dates(output):
    root,_=output
    cal=pd.read_csv(root/"data/exports/calendar.csv")
    assert len(cal)==len(set(cal.date))
    for t,s in SCHEMA.items():
        f=pd.read_csv(root/f"data/exports/{t}.csv")
        for col,kind in s.columns.items():
            if kind=="date": assert set(f[col].dropna())<=set(cal.date)
