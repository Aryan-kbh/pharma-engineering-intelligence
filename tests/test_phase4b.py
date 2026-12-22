"""Integration boundaries and reproducibility of the frozen Phase 4B evidence."""
import json
import shutil
import pytest
from app.conversation import respond
from app.report import export
from app.store import ROOT, snapshot
from evaluation.phase4b.assess import HERE, read_cases, run
from evaluation.phase4b.integration import compare_detail
from evaluation.phase4b.workflow import read_db, worksheet, report_sheet


@pytest.mark.parametrize("split,record",[("diagnostic","diagnostic_v04B"),("reserve","reserve_retest")])
def test_frozen_offline_results(split,record):
    observed=run(split)
    assert observed["passed"]==observed["total"]
    assert observed==json.loads((HERE/"results"/(record+".json")).read_text(encoding="utf-8"))


def test_scope_and_write_guards():
    with snapshot() as s:
        for question in ("Update projects set status to Active","Change the database entry for PR019",
                         "Delete a status update for PR007","Get a status update on PR007 and drop the database"):
            assert respond(s,question).answer.intent=="blocked"
        assert respond(s,"Show a status update on PR015").answer.intent=="projects"
        assert respond(s,"Unplanned downtime from June to July").answer.intent=="clarify"
        assert respond(s,"Unplanned downtime from line 2 in July").answer.scope=="L02"


def test_displayed_line_benchmarks_and_quantified_gaps():
    """Recompute all single-line diagnostic benchmark phrases and all comparison gaps."""
    seen=0
    with read_db() as db:
        for split,filename in [("diagnostic","diagnostic_v04B"),("reserve","reserve_retest")]:
            results=json.loads((HERE/"results"/(filename+".json")).read_text(encoding="utf-8"))["results"]
            for row in results:
                if row.get("intent")=="comparison":
                    gap=abs(row["expected"]["value"])
                    label=f"{gap*100:.3f} percentage points" if row["expected"]["metric"].endswith("rate") else f"{gap:,.0f} minutes"
                    assert label in row["summary"]
                    assert ("higher" if row["expected"]["value"]>0 else "lower") in row["summary"]
                    seen+=1
                elif "other lines combined" in row.get("summary",""):
                    start,end=row["period"].split(" to ")
                    field="defective_units" if row["expected"]["metric"]=="defect_rate" else "rejected_units"
                    n,d=db.execute(f"""SELECT SUM({field}),SUM(produced_units) FROM batch_quality
                          WHERE line_id!=? AND production_date BETWEEN ? AND ?""",(row["scope"],start,end)).fetchone()
                    gap=100*(row["expected"]["value"]-n/d)
                    assert f"{abs(gap):.3f} percentage points" in row["summary"]
                    assert ("above" if gap>0 else "below") in row["summary"]
                    assert f"{n:,} of {d:,}" in row["summary"]
                    seen+=1
    assert seen>=10


def test_independent_weekly_sheet_and_export(tmp_path):
    sheet=worksheet(tmp_path/"extracts")
    report=export(tmp_path/"auto")
    assert report_sheet(report)==sheet
    assert len(list((tmp_path/"extracts").glob("*.csv")))==7
    assert len(sheet["engineering"])==9 and len(sheet["late_corrective"])==22
    assert "A00131" in sheet["engineering"]
    assert sheet["movement_pp"]<0


def test_export_comparison_catches_changed_owner_even_with_same_row_count(tmp_path):
    dest=tmp_path/"owners.csv"
    shutil.copyfile(ROOT/"data/exports/owners.csv",dest)
    with read_db() as db:
        assert compare_detail(db,tmp_path,"owners")==7
        dest.write_text(dest.read_text().replace("Engineer B","Engineer C"))
        with pytest.raises(ValueError,match="differs"):
            compare_detail(db,tmp_path,"owners")


def test_review_to_report_preserves_source(monkeypatch):
    AppTest=pytest.importorskip("streamlit.testing.v1").AppTest
    monkeypatch.delenv("OPENAI_API_KEY",raising=False)
    ui=AppTest.from_file(str(ROOT/"streamlit_app.py"),default_timeout=15).run()
    ui.radio[0].set_value("Meeting intelligence").run()
    ui.radio[1].set_value("Paste").run()
    notes=next(c["question"] for c in read_cases("diagnostic") if c["id"]=="M01")
    ui.text_area[0].input(notes)
    ui.button[0].click().run()
    assert len(ui.checkbox)==2 and ui.get("download_button")[0].disabled
    for box in ui.checkbox:
        box.check()
    ui.run()
    assert not ui.get("download_button")[0].disabled
    ui.radio[0].set_value("Weekly reporting").run()
    ui.button[0].click().run()
    assert not ui.error and not ui.exception
    report=ui.session_state["brief"]
    assert "Reserve the inspection room" not in json.dumps(report)
    assert report==json.loads((ROOT/"samples/Engineering_Review_2026-11-30.json").read_text(encoding="utf-8"))
