// Execute the exact metric source and data embedded in the delivered offline HTML.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const html = fs.readFileSync(__dirname+'/../demo/Engineering_Explorer.html','utf8');
const parts = [...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
const raw = JSON.parse(parts[0]);
const m = vm.runInNewContext(parts[1]+'\nmodel(raw)',{raw});
const {production,delivery,improvement,totals,db,late,open,cutoff}=m;
const months={}, categories={};
for(const b of db.batches) (months[b.month+'/'+b.line_id]??=[]).push(b);
for(const k in months)months[k]=production(months[k]);
for(const c of db.defect_categories){
  const selection=production(db.batches,c.category_id);
  categories[c.category_id]=selection.defective_units;
  assert.equal(selection.produced_units,totals.produced_units);
  assert.equal(selection.rejection_rate,totals.rejection_rate);
  assert.equal(selection.packaging_defect_rate,selection.defective_units/totals.produced_units);
}
assert.equal(production([]).packaging_defect_rate,null);
assert.equal(production([]).rejection_rate,null);
assert.equal(delivery([]).kpi.on_time_project_completion,null);
assert.equal(improvement([]).kpi.average_issue_resolution_time,null);
assert.equal(improvement([]).kpi.corrective_action_completion_rate,null);
assert.equal(late({status:'Open',due_date:cutoff}),false);
assert.equal(late({status:'In progress',due_date:'2026-11-29'}),true);
assert.equal(late({status:'Completed',due_date:'2026-11-29'}),false);
assert.equal(delivery().timely,17);
assert.equal(delivery().closed.length,42);
const split=[delivery().work,improvement().work].map(a=>[a.filter(open).length,a.filter(late).length]);
assert.deepEqual(split,[[9,4],[29,22]]);
assert.equal(totals.outstanding_engineering_actions,split[0][0]+split[1][0]);
assert.equal(totals.overdue_actions,split[0][1]+split[1][1]);
const sample=production([{produced_units:10,defective_units:5},{produced_units:90,defective_units:5}]);
assert.equal(sample.packaging_defect_rate,.10);
assert.equal(db.batches.length,1904);
assert.equal(new Set(db.batches.map(r=>r.batch_id)).size,1904);
const projectSlices=Object.fromEntries(db.projects.map(p=>{
 const x=delivery([p]);
 return [p.project_id,[x.gates.length,x.closed.length,x.timely,x.work.filter(open).length,x.work.filter(late).length]];
}));
const repeats={};
for (const l of db.lines) for(const c of db.defect_categories) {
 const rows=db.deviations.filter(d=>d.line_id===l.line_id && d.category_id===c.category_id);
 repeats[l.line_id+'/'+c.category_id]=improvement(rows).kpi.recurring_quality_issues;
}
process.stdout.write(JSON.stringify({totals,months,categories,projectSlices,repeats}));
