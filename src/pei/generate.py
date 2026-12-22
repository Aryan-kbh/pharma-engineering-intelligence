"""Generate fictional, correlated engineering observations using a local RNG."""
from datetime import date, datetime, time, timedelta
import random
import pandas as pd
from .schema import SCHEMA, CATEGORIES

def parse(s): return date.fromisoformat(s)
def iso(d): return d.isoformat() if d is not None else None
def day(d, n): return d + timedelta(days=n)

def validate_config(c):
    start, end, intervention = map(parse, (c["start_date"], c["as_of_date"], c["intervention_date"]))
    if not start < intervention <= end or (end-start).days < 120:
        raise ValueError("Require at least 121 days and an intervention within the simulation period.")
    if c["shifts_per_day"] not in (1, 2) or not 8 <= c["project_count"] <= 100 or c["repeat_window_days"] < 1:
        raise ValueError("Choose 1–2 shifts, 8–100 projects, and a positive recurrence window.")

def generate(c, *, inject=None):
    validate_config(c)
    rng = random.Random(c["seed"])
    start, end, intervention = map(parse, (c["start_date"], c["as_of_date"], c["intervention_date"]))
    d = {t: [] for t in SCHEMA}
    def add(t, **row): d[t].append(row)
    for i in range(1,5):
        add("lines",line_id=f"L{i:02}",line_name=f"Packaging line {i}",area="Primary" if i <= 2 else "Secondary")
        for j,name in enumerate(("Inspection station","Packaging machine"),1):
            add("equipment",equipment_id=f"E{i}{j}",line_id=f"L{i:02}",equipment_name=f"{name} {i}")
    for i,(name,fmt) in enumerate((("Fictional vial A","Vial"),("Fictional pen B","Pen"),("Fictional cartridge C","Cartridge")),1):
        add("products",product_id=f"P{i:02}",product_name=name,format=fmt)
    for i,(name,team) in enumerate((("Engineer A","Engineering"),("Engineer B","Engineering"),("Quality Specialist A","Quality"),("Project Lead A","Projects"),("Engineer C","Engineering"),("Quality Specialist B","Quality"),("Project Lead B","Projects")),1):
        add("owners",owner_id=f"O{i:02}",owner_name=name,team=team)
    for i,name in enumerate(CATEGORIES,1): add("defect_categories",category_id=f"C{i:02}",category_name=name)
    n=0
    while start+timedelta(days=n)<=end:
        dt=day(start,n); n+=1
        if dt.weekday()>=5: continue
        for line in range(1,5):
            for shift in range(c["shifts_per_day"]):
                bid=f"B{len(d['batches'])+1:06}"
                improved = line==3 and dt>=intervention
                planned = rng.randint(15,35)
                unplanned = max(0,round(rng.gauss([12,24,46,19][line-1] - (24 if improved else 0),15)))
                unplanned=min(unplanned,150)
                produced=max(1,round((480-planned-unplanned)*rng.uniform(14,17)))
                rate=[.008,.013,.028,.011][line-1] * (.45 if improved else 1) + unplanned*.00013
                defective=min(produced, max(0,round(produced*rate*rng.uniform(.72,1.3))))
                other=min(produced-defective,rng.randint(4,28))
                shift_start=datetime.combine(dt,time(6+8*shift))
                primary=1 if line==3 else (line-1)%5
                weights=[1,1,1,1,1]; weights[primary]=5 if not improved else 2
                counts=[0]*5
                for _ in range(defective): counts[rng.choices(range(5),weights=weights,k=1)[0]]+=1
                add("batches",batch_id=bid,line_id=f"L{line:02}",equipment_id=f"E{line}{1+rng.randrange(2)}",product_id=f"P{1+rng.randrange(3):02}",production_date=iso(dt),shift=("Day","Evening")[shift],shift_start=iso(shift_start),shift_end=iso(shift_start+timedelta(hours=8)),produced_units=produced,accepted_units=produced-defective-other,rejected_units=defective+other,planned_downtime_min=planned,unplanned_downtime_min=unplanned)
                for k, count in enumerate(counts,1):
                    if count: add("defects",defect_id=f"F{len(d['defects'])+1:07}",batch_id=bid,category_id=f"C{k:02}",defective_units=count)
                if rng.random() < (.016 + rate*2.7):
                    k=rng.choices(range(1,6),weights=counts if sum(counts) else None,k=1)[0]
                    did=f"D{len(d['deviations'])+1:04}"
                    sev=rng.choices(("Low","Medium","High"),[.35,.48,.17])[0]
                    target={"Low":21,"Medium":14,"High":7}[sev]
                    due=day(dt,target)
                    resolution=day(dt,rng.randint(3,30 if sev!="High" else 45))
                    if resolution>end or rng.random()<.12: resolution=None
                    status="Resolved" if resolution else rng.choice(("Open","Investigating"))
                    owner=f"O{rng.choice((2,3,5,6)):02}"
                    add("deviations",deviation_id=did,batch_id=bid,category_id=f"C{k:02}",description=f"Synthetic investigation: {CATEGORIES[k-1]} trend flagged for review.",severity=sev,discovered_date=iso(dt),due_date=iso(due),resolved_date=iso(resolution),status=status,owner_id=owner)
                    adue=day(dt,target+7)
                    completed=day(dt,rng.randint(4,42))
                    if completed>end or rng.random()<.22: completed=None
                    add("actions",action_id=f"A{len(d['actions'])+1:05}",project_id=None,deviation_id=did,action_type="Corrective",description=f"Review evidence and document proposed follow-up for {did}.",owner_id=owner,created_date=iso(dt),due_date=iso(adue),completion_date=iso(completed),status="Completed" if completed else rng.choice(("Open","In progress")))
    span=(end-start).days
    for i in range(1,c["project_count"]+1):
        pid=f"PR{i:03}"
        ps=day(start,rng.randint(0,span+30)); pe=day(ps,rng.randint(45,115))
        astart=day(ps,rng.randint(0,20))
        if astart>end: astart=None
        ae=day(max(pe,astart),rng.randint(-12,35)) if astart else None
        if ae and (ae>end or rng.random()<.27): ae=None
        stat="Completed" if ae else ("Active" if astart else "Planned")
        owner=f"O{rng.choice((1,2,4,5,7)):02}"
        cat=("Equipment","Digitalisation","Quality improvement","Process improvement")[(i-1)%4]
        name=f"{cat} initiative {i:02}"
        add("projects",project_id=pid,project_name=name,category=cat,owner_id=owner,planned_start=iso(ps),planned_end=iso(pe),actual_start=iso(astart),actual_end=iso(ae),status=stat)
        for j,label in enumerate(("Scope agreed","Review checkpoint","Handover"),1):
            due=ps+timedelta(days=round((pe-ps).days*j/3))
            comp=day(due,rng.randint(-8,25)) if astart else None
            if ae: comp=min(max(comp,astart),ae)
            elif comp and (comp>end or rng.random()<.35): comp=None
            elif comp: comp=max(comp,astart)
            add("milestones",milestone_id=f"M{i:03}{j}",project_id=pid,milestone_name=label,due_date=iso(due),completion_date=iso(comp),status="Completed" if comp else "Open")
        if i%5==0: add("dependencies",dependency_id=f"DP{i:03}",project_id=pid,depends_on_project_id=f"PR{i-1:03}")
        if astart and not ae:
            for j in range(2):
                due=day(astart,30+20*j); comp=day(astart,rng.randint(10,65))
                if comp>end or rng.random()<.5: comp=None
                add("actions",action_id=f"A{len(d['actions'])+1:05}",project_id=pid,deviation_id=None,action_type="Engineering",description=f"Prepare {'design review' if j==0 else 'handover evidence'} for {pid}.",owner_id=owner,created_date=iso(astart),due_date=iso(due),completion_date=iso(comp),status="Completed" if comp else "Open")
    inject_faults = c["inject_data_quality_issues"] if inject is None else inject
    if inject_faults:
        # Append malformed copies with unique invalid IDs except the deliberate duplicate.
        # Keeping clean originals avoids corrupting the designed operational trends.
        d["batches"].append(dict(d["batches"][0]))
        d["batches"].append({**d["batches"][1],"batch_id":"BAD-NUM","accepted_units":-5})
        d["batches"].append({**d["batches"][2],"batch_id":"BAD-TIME","shift_end":"2026-99-99T12:00:00"})
        d["batches"].append({**d["batches"][3],"batch_id":"BAD-SHIFT","shift":"Night?"})
        d["defects"].append({**d["defects"][0],"defect_id":"","defective_units":3})
        d["defects"].append({**d["defects"][1],"defect_id":"BAD-FK","batch_id":"MISSING-BATCH"})
        d["actions"].append({**d["actions"][0],"action_id":"BAD-PARENT","deviation_id":"MISSING-DEV"})
        d["defects"].append({**d["defects"][1],"defect_id":"BAD-CHILD","batch_id":"BAD-NUM"})
    return {t:pd.DataFrame(rows,columns=list(SCHEMA[t].columns)) for t,rows in d.items()}
