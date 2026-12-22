'use strict';
// Each input table retains its own grain. Defect detail is indexed once by batch.
function model(raw) {
  const db = {};
  for (const [table, [keys, ...rows]] of Object.entries(raw)) {
    db[table] = rows.map(row => Object.fromEntries(keys.map((k,i) => [k,row[i]])));
  }
  const {batches,defects,projects,actions,deviations,milestones} = db;
  const {as_of_date:cutoff,intervention_date:split} = db.snapshot[0];
  const byBatch = new Map(batches.map(b => [b.batch_id, b]));
  for (const b of batches) {
    b.month = b.production_date.slice(0,7);
    b.parts = {};
    b.defective_units = 0;
  }
  for (const d of defects) {
    const b = byBatch.get(d.batch_id);
    b.parts[d.category_id] = (b.parts[d.category_id] || 0) + +d.defective_units;
    b.defective_units += +d.defective_units;
  }
  for (const d of deviations) d.line_id = byBatch.get(d.batch_id).line_id;
  const sum = (rows, key) => rows.reduce((a,r) => a + Number(r[key]),0);
  const div = (a,b) => b ? a/b : null;
  const days = (a,b) => (Date.parse(b)-Date.parse(a))/86400000;
  const open = a => a.status !== 'Completed';
  const late = a => open(a) && a.due_date < cutoff;
  const unresolved = d => d.status !== 'Resolved';
  function production(rows=batches, cat='') {
    const made=sum(rows,'produced_units'), rejected=sum(rows,'rejected_units');
    const bad=cat ? rows.reduce((a,r)=>a+(r.parts[cat]||0),0) : sum(rows,'defective_units');
    const planned=sum(rows,'planned_downtime_min'), unplanned=sum(rows,'unplanned_downtime_min');
    return {produced_units:made, defective_units:bad, rejected_units:rejected,
      accepted_production_volume:sum(rows,'accepted_units'), packaging_defect_rate:div(bad,made),
      rejection_rate:div(rejected,made), downtime_duration:planned+unplanned,
      planned_downtime:planned, unplanned_downtime:unplanned};
  }
  function delivery(rows=projects) {
    const ids=new Set(rows.map(r=>r.project_id));
    const gates=milestones.filter(g=>ids.has(g.project_id));
    const work=actions.filter(a=>a.action_type==='Engineering' && ids.has(a.project_id));
    const done=rows.filter(p=>!open(p)), closed=gates.filter(g=>!open(g));
    const timely=closed.filter(g=>g.completion_date<=g.due_date).length;
    return {gates,work,done,closed,timely,kpi:{
      active_engineering_projects:rows.filter(p=>p.status==='Active').length,
      project_completion_rate:div(done.length,rows.length),
      on_time_project_completion:div(done.filter(p=>p.actual_end<=p.planned_end).length,done.length),
      on_time_milestone_completion:div(timely,closed.length)}};
  }
  function improvement(rows=deviations) {
    const ids=new Set(rows.map(r=>r.deviation_id));
    const work=actions.filter(a=>a.action_type==='Corrective' && ids.has(a.deviation_id));
    const pending=rows.filter(unresolved), resolved=rows.filter(d=>!unresolved(d));
    const total=resolved.reduce((a,d)=>a+days(d.discovered_date,d.resolved_date),0);
    return {work,pending,resolved,kpi:{
      open_deviations:pending.length, overdue_deviations:pending.filter(d=>d.due_date<cutoff).length,
      recurring_quality_issues:sum(rows,'repeat_issue'), average_issue_resolution_time:div(total,resolved.length),
      corrective_action_completion_rate:div(work.filter(a=>!open(a)).length,work.length)}};
  }
  const totals={...production(),...delivery().kpi,...improvement().kpi,
    outstanding_engineering_actions:actions.filter(open).length, overdue_actions:actions.filter(late).length};
  return {db,totals,production,delivery,improvement,cutoff,split,days,open,late,unresolved,byBatch};
}
