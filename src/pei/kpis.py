"""Canonical Python metrics (rates stored as fractions, not percentages)."""
import pandas as pd

UNITS={
"produced_units":"units","defective_units":"units","rejected_units":"units","packaging_defect_rate":"fraction","rejection_rate":"fraction","accepted_production_volume":"units","downtime_duration":"minutes","planned_downtime":"minutes","unplanned_downtime":"minutes","recurring_quality_issues":"deviations","active_engineering_projects":"projects","project_completion_rate":"fraction","on_time_project_completion":"fraction","on_time_milestone_completion":"fraction","open_deviations":"deviations","overdue_deviations":"deviations","outstanding_engineering_actions":"actions","overdue_actions":"actions","average_issue_resolution_time":"days","corrective_action_completion_rate":"fraction"}
def ratio(n,d): return float(n/d) if d else None

def operations(b,f):
    produced=int(b.produced_units.sum()); rejected=int(b.rejected_units.sum())
    defective=int(f.defective_units.sum())
    planned=int(b.planned_downtime_min.sum()); unplanned=int(b.unplanned_downtime_min.sum())
    return {"produced_units":produced,"defective_units":defective,"rejected_units":rejected,
            "packaging_defect_rate":ratio(defective,produced),"rejection_rate":ratio(rejected,produced),
            "accepted_production_volume":int(b.accepted_units.sum()),"downtime_duration":planned+unplanned,
            "planned_downtime":planned,"unplanned_downtime":unplanned}

def calculate(clean,config):
    b,f,d,p,m,a=(clean[x] for x in ("batches","defects","deviations","projects","milestones","actions"))
    # Whole exported operational window; snapshot metrics use the configured cutoff.
    cutoff=config["as_of_date"]
    completed=p[p.status=="Completed"]; cm=m[m.status=="Completed"]
    od=d[d.status!="Resolved"]; oa=a[a.status!="Completed"]; ca=a[a.action_type=="Corrective"]
    rd=d[d.status=="Resolved"]
    days=(pd.to_datetime(rd.resolved_date)-pd.to_datetime(rd.discovered_date)).dt.days
    result=operations(b,f)
    result.update(recurring_quality_issues=int(d.repeat_issue.sum()),active_engineering_projects=int((p.status=="Active").sum()),
        project_completion_rate=ratio(len(completed),len(p)),on_time_project_completion=ratio((completed.actual_end<=completed.planned_end).sum(),len(completed)),
        on_time_milestone_completion=ratio((cm.completion_date<=cm.due_date).sum(),len(cm)),
        open_deviations=len(od),overdue_deviations=int((od.due_date<cutoff).sum()),
        outstanding_engineering_actions=len(oa),overdue_actions=int((oa.due_date<cutoff).sum()),
        average_issue_resolution_time=float(days.mean()) if len(days) else None,
        corrective_action_completion_rate=ratio((ca.status=="Completed").sum(),len(ca)))
    return result

def defect_counts(clean):
    return clean["defect_categories"].merge(clean["defects"].groupby("category_id",as_index=False)["defective_units"].sum(),on="category_id",how="left").fillna({"defective_units":0}).astype({"defective_units":"int64"})

def monthly_lines(clean):
    b=clean["batches"].copy()
    f=clean["defects"]
    b["month"]=b.production_date.str[:7]
    records=[]
    for (month,line), group in b.groupby(["month","line_id"]):
        records.append({"month":month,"line_id":line,**operations(group,f[f.batch_id.isin(group.batch_id)])})
    return pd.DataFrame(records)
