import json
import shutil
from pathlib import Path

import pytest

from app.report import build, export, main, render
from app.store import ROOT, snapshot


def test_weekly_report_evidence(tmp_path):
    r=export(tmp_path)
    assert r["period"]=="2026-11-23 to 2026-11-29"
    assert r["previous_period"]=="2026-11-16 to 2026-11-22"
    assert len(r["late_milestones"])==11 and len(r["priority"])==8
    assert len(r["engineering"])==9 and len(r["late_corrective"])==22
    assert len(r["scorecard"])==20 and r["synthetic"]
    assert {row["action_type"] for row in r["late_corrective"]}=={"Corrective"}
    with snapshot() as s:
        for period,key in (("period","week"),("previous_period","prior_week")):
            dates=r[period].split(" to ")
            row=s._rows("""SELECT SUM(accepted_units) accepted, SUM(produced_units) produced,
                    SUM(defective_units) defective, SUM(unplanned_downtime_min) unplanned_min
                    FROM batch_quality WHERE production_date BETWEEN ? AND ?""",dates)[0]
            assert all(row[k]==r[key][k] for k in row)
            assert r[key]["defect_rate"]==row["defective"]/row["produced"]
    assert json.loads(next(tmp_path.glob("*.json")).read_text(encoding="utf-8"))==r
    assert next(tmp_path.glob("*.html")).read_text(encoding="utf-8")==render(r)
    assert json.loads((ROOT/"samples/Engineering_Review_2026-11-30.json").read_text(encoding="utf-8"))==r
    assert (ROOT/"samples/Engineering_Review_2026-11-30.html").read_text(encoding="utf-8")==render(r)
    assert export(tmp_path)==r
    r["engineering"][0]["description"]="<script>alert(1)</script>"
    assert "<script>" not in render(r) and "&lt;script&gt;" in render(r)


def test_samples_export_failure_is_logged(tmp_path,caplog):
    bad=tmp_path/"file"
    bad.write_text("unchanged")
    assert main(["--output",str(bad)])==1 and "Report failed" in caplog.text
    assert bad.read_text()=="unchanged"


@pytest.mark.parametrize("filename,old,new",[
    ("reports/kpi_validation.json",'"match": true','"match": false'),
    ("reports/data_quality_summary.json",'"accepted_rows": 11820','"accepted_rows": 11819'),
    ("config/default.json","2026-11-30","2026-11-29"),
    ("data/exports/kpi_snapshot.csv","12727929","12727928")])
def test_fail_closed(tmp_path,filename,old,new):
    for folder in ("config","data","sql","reports"):
        shutil.copytree(ROOT/folder,tmp_path/folder)
    file=tmp_path/filename
    text=file.read_text(encoding="utf-8")
    assert old in text
    file.write_text(text.replace(old,new,1),encoding="utf-8")
    with pytest.raises(ValueError):
        export(tmp_path/"out",tmp_path)
    assert not (tmp_path/"out").exists()
