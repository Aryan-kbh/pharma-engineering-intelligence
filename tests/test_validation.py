import pandas as pd
import pytest
from pei.schema import SCHEMA
from pei.validate import validate

@pytest.mark.parametrize("code,count", [("DUPLICATE_ID",1),("INVALID_RANGE",1),("INVALID_TIMESTAMP",1),("INVALID_CATEGORY",1),("MISSING_REQUIRED",1),("BROKEN_REFERENCE",3)])
def test_injected_findings(validated,code,count):
    _,issues,_,_=validated
    assert (issues.code==code).sum()==count

@pytest.mark.parametrize("table",list(SCHEMA))
def test_accepted_unique_and_required(validated,table):
    clean,*_=validated; spec=SCHEMA[table]; f=clean[table]
    assert f[spec.pk].is_unique
    for col in spec.columns:
        if col not in spec.nullable: assert f[col].notna().all()
    for col,parent in spec.refs.items():
        assert set(f[col].dropna())<=set(clean[parent][SCHEMA[parent].pk])

def test_lineage_and_quarantine(raw,validated):
    clean,issues,lineage,q=validated
    assert len(q)==8 and len(lineage)==sum(map(len,raw.values()))
    assert sum(map(len,clean.values()))+len(q)==len(lineage)
    assert not lineage.duplicated(["table","source_row"]).any()
    assert set(zip(q.table,q.source_row))==set(zip(issues.table,issues.source_row))
    cascade=issues[issues.record_id=="BAD-CHILD"].iloc[0]
    assert cascade.code=="BROKEN_REFERENCE"
    assert lineage[(lineage.table=="batches")&(lineage.record_id==raw["batches"].iloc[0].batch_id)].disposition.tolist()==["accepted","quarantined"]

def test_schema_error_is_not_silently_ignored(raw,config):
    bad={**raw,"batches":raw["batches"].drop(columns="produced_units")}
    with pytest.raises(ValueError,match="schema mismatch"): validate(bad,config)

def test_extra_cross_record_rules(raw,config):
    altered={t:f.copy() for t,f in raw.items()}
    altered["batches"].loc[0,"equipment_id"]="E21"
    altered["batches"].loc[1,"accepted_units"]=1
    altered["batches"].loc[2,"planned_downtime_min"]=999
    altered["defects"].loc[15,"defective_units"]=99999
    altered["actions"].loc[0,"project_id"]="PR001"
    altered["projects"].loc[0,"planned_end"]="2000-01-01"
    altered["deviations"].loc[0,"resolved_date"]="2099-01-01"
    pair=altered["dependencies"].iloc[0]
    altered["dependencies"]=pd.concat([altered["dependencies"],pd.DataFrame([{"dependency_id":"CYCLE","project_id":pair.depends_on_project_id,"depends_on_project_id":pair.project_id}])],ignore_index=True)
    _,issues,_,_=validate(altered,config)
    assert {"LINE_MISMATCH","UNIT_BALANCE","INVALID_RANGE","DEFECT_BALANCE","INVALID_PARENT","INVALID_CHRONOLOGY","INVALID_STATUS_DATE","DEPENDENCY_CYCLE"}<=set(issues.code)

def test_unit_balances(validated):
    c,*_=validated; b=c["batches"]; f=c["defects"]
    assert (b.accepted_units+b.rejected_units==b.produced_units).all()
    sums=f.groupby("batch_id").defective_units.sum()
    assert (b.set_index("batch_id").rejected_units>=sums).all()
    assert (b.planned_downtime_min+b.unplanned_downtime_min<=480).all()
    assert not f.duplicated(["batch_id","category_id"]).any()
    assert not b.duplicated(["line_id","production_date","shift"]).any()

def test_recurrence_is_not_a_cause(validated):
    clean,*_=validated
    assert set(clean["deviations"].repeat_issue)=={0,1}
