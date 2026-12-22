"""Fail closed on schema errors; quarantine row errors with exact source locators."""
from collections import defaultdict
from datetime import date, datetime
import re
import pandas as pd
from .schema import SCHEMA

ISSUE_COLUMNS = ["table","source_row","record_id","code","column","detail"]

def validate(raw, config):
    issues=[]; bad={t:set() for t in SCHEMA}; rows={t:{} for t in SCHEMA}
    cutoff=config["as_of_date"]
    def flag(t,i,code,col,detail):
        bad[t].add(i)
        row=rows[t][i]
        issues.append(dict(zip(ISSUE_COLUMNS,[t,i,str(row.get(SCHEMA[t].pk) or ""),code,col,detail])))
    def check(t,i,condition,code,column,detail):
        if not condition: flag(t,i,code,column,detail)

    for t,s in SCHEMA.items():
        if t not in raw or set(raw[t].columns)!=set(s.columns) or len(raw[t].columns)!=len(s.columns):
            raise ValueError(f"{t}: CSV schema mismatch; expected {list(s.columns)}")
        for i, original in enumerate(raw[t].to_dict("records"),2):
            r={k:None if pd.isna(v) or str(v)=="" else str(v) for k,v in original.items()}
            rows[t][i]=r
            for col,kind in s.columns.items():
                v=r[col]
                if v is None:
                    if col not in s.nullable: flag(t,i,"MISSING_REQUIRED",col,"Required field is empty.")
                    continue
                try:
                    if kind=="int":
                        if not re.fullmatch(r"-?\d+",v): raise ValueError()
                        parsed=int(v)
                        if not 0<=parsed<=2**31-1:
                            flag(t,i,"INVALID_RANGE",col,"Expected nonnegative 32-bit integer.")
                        r[col]=parsed
                    elif kind=="date":
                        parsed=date.fromisoformat(v)
                        if parsed.isoformat()!=v: raise ValueError()
                    elif kind=="datetime":
                        parsed=datetime.fromisoformat(v)
                        if parsed.tzinfo or parsed.isoformat(timespec="seconds")!=v: raise ValueError()
                    elif not v.strip(): flag(t,i,"MISSING_REQUIRED",col,"Whitespace-only text.")
                except ValueError:
                    flag(t,i,"INVALID_TIMESTAMP" if kind in ("date","datetime") else "INVALID_TYPE",col,f"Expected {kind}.")
                if col in s.enums and v not in s.enums[col]: flag(t,i,"INVALID_CATEGORY",col,"Value is outside allowed categories.")
            if i in bad[t]: continue
            if t=="batches":
                check(t,i,r["accepted_units"]+r["rejected_units"]==r["produced_units"] and r["produced_units"]>0,"UNIT_BALANCE","produced_units","Produced must equal accepted plus rejected and be positive.")
                st,en=map(datetime.fromisoformat,(r["shift_start"],r["shift_end"]))
                check(t,i,(en-st).total_seconds()==480*60 and st.date().isoformat()==r["production_date"] and st.hour==(6 if r["shift"]=="Day" else 14) and st.minute==st.second==0,"INVALID_PERIOD","shift_end","Expected 8-hour shift beginning at scheduled time.")
                check(t,i,config["start_date"]<=r["production_date"]<=cutoff,"OUTSIDE_WINDOW","production_date","Production outside configured operational window.")
                check(t,i,r["planned_downtime_min"]+r["unplanned_downtime_min"]<=480,"INVALID_RANGE","unplanned_downtime_min","Total downtime exceeds shift length.")
            elif t=="defects":
                check(t,i,r["defective_units"]>0,"INVALID_RANGE","defective_units","Defect counts must be positive.")
            elif t=="deviations":
                check(t,i,r["discovered_date"]<=r["due_date"] and r["discovered_date"]<=cutoff,"INVALID_CHRONOLOGY","due_date","Discovery must precede due date and snapshot.")
                check(t,i,(r["status"]=="Resolved")==bool(r["resolved_date"]) and (not r["resolved_date"] or r["discovered_date"]<=r["resolved_date"]<=cutoff),"INVALID_STATUS_DATE","resolved_date","Resolution date/status inconsistent.")
            elif t=="projects":
                check(t,i,r["planned_start"]<=r["planned_end"],"INVALID_CHRONOLOGY","planned_end","Planned end before start.")
                expected="Completed" if r["actual_end"] else ("Active" if r["actual_start"] else "Planned")
                check(t,i,r["status"]==expected and (not r["actual_start"] or r["actual_start"]<=cutoff) and (not r["actual_end"] or (r["actual_start"] is not None and r["actual_start"]<=r["actual_end"]<=cutoff)),"INVALID_STATUS_DATE","actual_end","Actual dates/status inconsistent.")
            elif t in ("milestones","actions"):
                complete=r["completion_date"]
                check(t,i,(r["status"]=="Completed")==bool(complete) and (not complete or complete<=cutoff),"INVALID_STATUS_DATE","completion_date","Completion date/status inconsistent.")
                if t=="actions":
                    check(t,i,r["created_date"]<=r["due_date"] and r["created_date"]<=cutoff and (not complete or complete>=r["created_date"]),"INVALID_CHRONOLOGY","due_date","Invalid action dates.")
                    check(t,i,(r["action_type"]=="Engineering" and bool(r["project_id"]) and not r["deviation_id"]) or (r["action_type"]=="Corrective" and bool(r["deviation_id"]) and not r["project_id"]),"INVALID_PARENT","action_type","Exactly one matching parent required.")
            elif t=="dependencies":
                check(t,i,r["project_id"]!=r["depends_on_project_id"],"INVALID_DEPENDENCY","depends_on_project_id","Self-dependency.")
        seen=set(); natural=set()
        keys={"batches":("line_id","production_date","shift"),"defects":("batch_id","category_id"),"dependencies":("project_id","depends_on_project_id")}
        for i,r in rows[t].items():
            if i in bad[t]: continue
            if r[s.pk] in seen:
                flag(t,i,"DUPLICATE_ID",s.pk,"First structurally valid occurrence retained.")
                continue
            seen.add(r[s.pk])
            if t in keys:
                k=tuple(r[x] for x in keys[t])
                if k in natural: flag(t,i,"DUPLICATE_GRAIN",",".join(keys[t]),"Repeated analytical grain.")
                else: natural.add(k)
    def lookup(t):
        return {r[SCHEMA[t].pk]:r for i,r in rows[t].items() if i not in bad[t]}
    def cascade():
        while True:
            count=sum(map(len,bad.values())); indexes={t:lookup(t) for t in SCHEMA}
            for t,s in SCHEMA.items():
                for i,r in rows[t].items():
                    if i in bad[t]: continue
                    for col,parent in s.refs.items():
                        if r[col] is not None and r[col] not in indexes[parent]:
                            flag(t,i,"BROKEN_REFERENCE",col,f"Not in accepted {parent} records.")
            if sum(map(len,bad.values()))==count: return
    cascade()
    eq,batches,projects,deviations=map(lookup,("equipment","batches","projects","deviations"))
    for i,r in rows["batches"].items():
        if i not in bad["batches"] and eq[r["equipment_id"]]["line_id"]!=r["line_id"]:
            flag("batches",i,"LINE_MISMATCH","equipment_id","Equipment belongs to another line.")
    for i,r in rows["deviations"].items():
        if i not in bad["deviations"] and r["discovered_date"]<batches[r["batch_id"]]["production_date"]:
            flag("deviations",i,"INVALID_CHRONOLOGY","discovered_date","Discovery precedes associated batch.")
    for i,r in rows["milestones"].items():
        if i in bad["milestones"]: continue
        p=projects[r["project_id"]]; comp=r["completion_date"]
        if not p["planned_start"]<=r["due_date"]<=p["planned_end"] or (comp and (not p["actual_start"] or comp<p["actual_start"] or (p["actual_end"] and comp>p["actual_end"]))) or (p["status"]=="Completed" and not comp):
            flag("milestones",i,"PROJECT_DATE_MISMATCH","completion_date","Milestone dates/status inconsistent with parent project.")
    for i,r in rows["actions"].items():
        if i in bad["actions"]: continue
        parent=projects[r["project_id"]]["actual_start"] if r["project_id"] else deviations[r["deviation_id"]]["discovered_date"]
        if not parent or r["created_date"]<parent:
            flag("actions",i,"PARENT_DATE_MISMATCH","created_date","Action precedes its parent activity.")
    # Detect each edge that participates in a directed cycle.
    graph=defaultdict(set)
    for i,r in rows["dependencies"].items():
        if i not in bad["dependencies"]: graph[r["project_id"]].add(r["depends_on_project_id"])
    def reachable(src,dst):
        stack=[src]; seen=set()
        while stack:
            node=stack.pop()
            if node==dst: return True
            if node not in seen: seen.add(node); stack.extend(graph[node])
        return False
    for i,r in rows["dependencies"].items():
        if i not in bad["dependencies"] and reachable(r["depends_on_project_id"],r["project_id"]):
            flag("dependencies",i,"DEPENDENCY_CYCLE","depends_on_project_id","Cyclic dependency.")
    cascade()
    # Do not silently rescale defect counts; quarantine an inconsistent batch and children.
    totals=defaultdict(int)
    for i,r in rows["defects"].items():
        if i not in bad["defects"]: totals[r["batch_id"]]+=r["defective_units"]
    for i,r in rows["batches"].items():
        if i not in bad["batches"] and totals[r["batch_id"]]>r["rejected_units"]:
            flag("batches",i,"DEFECT_BALANCE","rejected_units","Classified defective units exceed rejected units.")
    cascade()
    clean={}; lineage=[]; quarantine=[]
    for t,s in SCHEMA.items():
        keep=[]
        for i,r in rows[t].items():
            status="quarantined" if i in bad[t] else "accepted"
            lineage.append({"table":t,"source_row":i,"record_id":r[s.pk] or "","disposition":status})
            if status=="accepted": keep.append(r)
            else: quarantine.append({"table":t,"source_row":i,"record_id":r[s.pk] or "","raw_payload":raw[t].iloc[i-2].fillna("").to_json()})
        clean[t]=pd.DataFrame(keep,columns=list(s.columns))
    # Recurrence is an as-of derived indicator based solely on accepted history.
    dev=clean["deviations"]; batch_lines=clean["batches"].set_index("batch_id")["line_id"].to_dict()
    last={}; repeat={}
    for r in dev.sort_values(["discovered_date","deviation_id"]).itertuples(index=False):
        key=(batch_lines[r.batch_id],r.category_id); dt=date.fromisoformat(r.discovered_date)
        repeat[r.deviation_id]=int(key in last and (dt-last[key]).days<=config["repeat_window_days"])
        last[key]=dt
    dev["repeat_issue"]=dev["deviation_id"].map(repeat).astype("int64")
    return clean,pd.DataFrame(issues,columns=ISSUE_COLUMNS),pd.DataFrame(lineage),pd.DataFrame(quarantine,columns=["table","source_row","record_id","raw_payload"])
