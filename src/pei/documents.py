"""Deterministic fictional retrieval corpus grounded in accepted source IDs."""
import json

def create_documents(root, clean, config):
    root.mkdir(exist_ok=True,parents=True)
    for old in root.glob("DOC-*.md"): old.unlink()
    p=clean["projects"]; active=p[p.status=="Active"].sort_values("project_id")
    a=clean["actions"]; d=clean["deviations"]; batches=clean["batches"]
    asof=config["as_of_date"]; catalog=[]
    def write(doc_id,kind,title,body,refs):
        path=root/f"{doc_id}.md"
        path.write_text(f"# {title}\n\n**FICTIONAL / SYNTHETIC — portfolio demonstration only. Not an approved procedure or actual company record.**\n\nDocument ID: {doc_id}\nSnapshot: {asof}\n\n{body}\n\nSource record IDs: {', '.join(refs) if refs else 'None (fictional guidance).'}\n",encoding="utf-8")
        catalog.append({"document_id":doc_id,"kind":kind,"title":title,"filename":path.name,"as_of_date":asof,"source_record_ids":refs,"synthetic":True})
    for j,r in enumerate(active.head(6).itertuples(index=False),1):
        acts=a[(a.project_id==r.project_id)&(a.status!="Completed")].sort_values("action_id")
        text=f"Project {r.project_id}: {r.project_name}. Owner {r.owner_id}; planned completion {r.planned_end}; status {r.status}.\n\nMeeting discussion: review dependencies and upcoming evidence handover. Open action register:\n"
        for x in acts.itertuples(index=False): text+=f"- {x.action_id}: {x.description} Assigned to {x.owner_id}; due {x.due_date}; status {x.status}.\n"
        if acts.empty: text+="No open project action in the accepted register.\n"
        text+="\nDecision: human project owner to review outstanding evidence before any status change."
        write(f"DOC-M{j:02}","meeting_notes",f"Engineering coordination meeting: {r.project_id}",text,[r.project_id,*acts.action_id.tolist()])
        milestones=clean["milestones"]; ms=milestones[milestones.project_id==r.project_id]
        status_text=f"Project {r.project_id}, status {r.status}, planned end {r.planned_end}.\n\nMilestone register:\n"+"\n".join(f"- {m.milestone_id} {m.milestone_name}: due {m.due_date}; {m.status}." for m in ms.itertuples(index=False))
        write(f"DOC-P{j:02}","project_status",f"Status report: {r.project_id}",status_text,[r.project_id,*ms.milestone_id.tolist()])
    for j,r in enumerate(d[d.status!="Resolved"].sort_values(["due_date","deviation_id"]).head(6).itertuples(index=False),1):
        b=batches[batches.batch_id==r.batch_id].iloc[0]; acts=a[a.deviation_id==r.deviation_id]
        body=f"Deviation {r.deviation_id} concerns batch {r.batch_id} on {b.line_id}. {r.description} Severity: {r.severity}; status: {r.status}; review due {r.due_date}. Repeat flag: {bool(r.repeat_issue)}.\n\nPotential contributing factors require confirmation; no root cause or disposition is established.\n\nCorrective action register:\n"+"\n".join(f"- {x.action_id}: {x.description} Owner {x.owner_id}; due {x.due_date}; {x.status}." for x in acts.itertuples(index=False))
        write(f"DOC-Q{j:02}","quality_investigation",f"Investigation summary: {r.deviation_id}",body,[r.deviation_id,r.batch_id,*acts.action_id.tolist()])
    for j,e in enumerate(clean["equipment"].head(4).itertuples(index=False),1):
        write(f"DOC-E{j:02}","maintenance_note",f"Maintenance review note: {e.equipment_id}",f"{e.equipment_name} belongs to {e.line_id}. Suggested analysis: compare observed downtime by batch and shift; escalate anomalies for qualified review. This note provides no operating settings or instructions.",[e.equipment_id,e.line_id])
    write("DOC-G01","mock_guidance","Engineering review principles","Use the accepted snapshot for reporting. Check data-quality exceptions before interpreting KPIs. Open items require accountable human review. This is illustrative analytical guidance, not an operating procedure.",[])
    open_actions=a[a.status!="Completed"].sort_values(["due_date","action_id"]).head(12)
    write("DOC-A01","action_register","Department follow-up extract","Selected open items (not complete register):\n"+"\n".join(f"- {r.action_id}: {r.owner_id}; due {r.due_date}; {r.status}." for r in open_actions.itertuples(index=False)),open_actions.action_id.tolist())
    (root/"manifest.json").write_text(json.dumps(catalog,indent=2),encoding="utf-8")
    return catalog
