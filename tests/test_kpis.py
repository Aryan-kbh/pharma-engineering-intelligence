import pandas as pd
import pytest
from pei.kpis import calculate,operations,ratio,UNITS

def test_weighted_rate_not_average():
    b=pd.DataFrame({"produced_units":[100,900],"rejected_units":[20,9],"accepted_units":[80,891],"planned_downtime_min":[10,20],"unplanned_downtime_min":[30,40]})
    f=pd.DataFrame({"defective_units":[10,9]})
    out=operations(b,f)
    assert out["packaging_defect_rate"]==pytest.approx(.019)
    assert out["rejection_rate"]==pytest.approx(.029)
    assert out["accepted_production_volume"]==971
    assert out["downtime_duration"]==100

def test_zero_denominator_is_missing():
    assert ratio(0,0) is None

def test_manual_snapshot_metrics():
    c={
        "batches":pd.DataFrame({"produced_units":[100],"accepted_units":[95],"rejected_units":[5],"planned_downtime_min":[10],"unplanned_downtime_min":[2]}),
        "defects":pd.DataFrame({"defective_units":[4]}),
        "deviations":pd.DataFrame({"status":["Resolved","Open","Investigating"],"repeat_issue":[0,1,1],"due_date":["2026-01-05","2026-01-10","2026-01-15"],"discovered_date":["2026-01-01","2026-01-01","2026-01-02"],"resolved_date":["2026-01-05",None,None]}),
        "projects":pd.DataFrame({"status":["Completed","Completed","Active","Planned"],"actual_end":["2026-01-03","2026-01-06",None,None],"planned_end":["2026-01-03","2026-01-05","2026-01-12","2026-02-01"]}),
        "milestones":pd.DataFrame({"status":["Completed","Completed","Open"],"completion_date":["2026-01-03","2026-01-08",None],"due_date":["2026-01-03","2026-01-05","2026-01-08"]}),
        "actions":pd.DataFrame({"status":["Completed","Open","Open"],"due_date":["2026-01-02","2026-01-10","2026-01-15"],"action_type":["Corrective","Corrective","Engineering"]})
    }
    out=calculate(c,{"as_of_date":"2026-01-15"})
    expected={"produced_units":100,"defective_units":4,"rejected_units":5,"packaging_defect_rate":.04,"rejection_rate":.05,"accepted_production_volume":95,"downtime_duration":12,"planned_downtime":10,"unplanned_downtime":2,"recurring_quality_issues":2,"active_engineering_projects":1,"project_completion_rate":.5,"on_time_project_completion":.5,"on_time_milestone_completion":.5,"open_deviations":2,"overdue_deviations":1,"outstanding_engineering_actions":2,"overdue_actions":1,"average_issue_resolution_time":4,"corrective_action_completion_rate":.5}
    assert out==expected and set(out)==set(UNITS)
