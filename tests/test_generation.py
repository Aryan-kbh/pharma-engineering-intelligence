import pandas as pd
import pytest
from pei.generate import generate,validate_config
from pei.schema import SCHEMA
from pei.validate import validate
from pei.kpis import monthly_lines

def test_same_seed_reproducibility(raw,config):
    again=generate(config)
    for t in raw: pd.testing.assert_frame_equal(raw[t],again[t])

def test_different_seed_changes_batches(raw,config):
    other=generate({**config,"seed":config["seed"]+1})
    assert not raw["batches"].equals(other["batches"])

@pytest.mark.parametrize("table",list(SCHEMA))
def test_raw_schema(raw,table):
    assert list(raw[table].columns)==list(SCHEMA[table].columns)

@pytest.mark.parametrize("change",[{"shifts_per_day":3},{"project_count":2},{"repeat_window_days":0},{"intervention_date":"2027-01-01"}])
def test_bad_configuration(config,change):
    with pytest.raises(ValueError): validate_config({**config,**change})

def test_intervention_and_line_differences(validated):
    clean,*_=validated
    m=monthly_lines(clean); l3=m[m.line_id=="L03"]
    before=l3[l3.month<"2026-07"]; after=l3[l3.month>="2026-07"]
    def rate(x): return x.defective_units.sum()/x.produced_units.sum()
    assert rate(after)<.75*rate(before)
    assert rate(before)>rate(m[m.line_id=="L01"])*2
    assert after.unplanned_downtime.sum()/len(after)<before.unplanned_downtime.sum()/len(before)
    assert clean["batches"][["unplanned_downtime_min","produced_units"]].corr().iloc[0,1]<0

def test_no_faults_matches_accepted(validated,config):
    clean,*_=validated
    baseline=generate(config,inject=False)
    base,issues,_,_=validate(baseline,config)
    assert issues.empty
    for t in clean: pd.testing.assert_frame_equal(clean[t],base[t])
