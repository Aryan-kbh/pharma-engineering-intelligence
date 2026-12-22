'use strict';
const $=s=>document.querySelector(s);
const M=model(JSON.parse($('#data').textContent));
const {db,totals:T,production,delivery,improvement,cutoff,split,days,open,late,unresolved,byBatch}=M;
const {batches,actions,deviations,projects,defect_categories:cats,lines}=db;
const look=(rows,k,v)=>Object.fromEntries(rows.map(r=>[r[k],r[v]]));
const owner=look(db.owners,'owner_id','owner_name'), category=look(cats,'category_id','category_name');
const product=look(db.products,'product_id','product_name'), equipment=look(db.equipment,'equipment_id','equipment_name');
const fmt=(x,n=0)=>x==null?'–':x.toLocaleString('en-GB',{minimumFractionDigits:n,maximumFractionDigits:n});
const pct=(x,n=2)=>x==null?'–':fmt(x*100,n)+'%';
const date=(s,year=true)=>s?new Date(s).toLocaleDateString('en-GB',{day:'numeric',month:'short',year:year?'numeric':undefined,timeZone:'UTC'}):'–';
const mon=s=>new Date(s+'-01').toLocaleDateString('en-GB',{month:'short',timeZone:'UTC'});
const unique=(rows,k)=>[...new Set(rows.map(r=>r[k]))].sort();
const months=unique(batches,'month');
const titles=['Executive Engineering Overview','Packaging Quality Analytics','Engineering Project Management','Continuous Improvement'];
const tabs=['Overview','Packaging','Projects','Improvement'];
const descriptions=['Compare production performance with the work awaiting follow-up.','Trace losses from line and defect category to a single batch.','Review planned and actual dates, missed milestones and engineering actions.','Review recurring deviations and track corrective work through completion.'];
const state=[{},{},{},{}];
let batchPage=0, page=0, f=state[0], queue='Overdue', search='', issueMode='Corrective actions';
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
for(const t of ['owners','projects','defect_categories','products','equipment','deviations','actions','milestones']){
  for(const r of db[t])for(const k in r)if(/name|description|category$/.test(k))r[k]=esc(r[k]);
}
const empty=(msg='No matching records. Clear a filter to expand the selection.')=>'<div class="empty">'+msg+'</div>';
const tag=(s,c='')=>'<span class="tag '+c+'">'+s+'</span>';
const due=a=>late(a)?tag(days(a.due_date,cutoff)+' d late','warn'):tag(a.due_date===cutoff?'Due today':'Upcoming','dim');
const note=(s,w=false)=>'<div class="note '+(w?'warm':'')+'">'+s+'</div>';
const link=(text,id)=>'<button class="link" data-detail="'+id+'">'+text+'</button>';
const tiles=arr=>'<div class="tiles" style="--n:'+arr.length+'">'+arr.map(([k,v,s='',c=''])=>'<div class="tile"><div>'+k+'</div><strong class="'+c+'">'+v+'</strong><small>'+s+'</small></div>').join('')+'</div>';
const grid=(a,b,eq=false)=>'<div class="grid '+(eq?'equal':'')+'"><section>'+a+'</section><section>'+b+'</section></div>';
const heading=(t,s='',extra='')=>'<div class="panelhead"><h2>'+t+'</h2>'+extra+'</div>'+(s?'<p>'+s+'</p>':'');
const legend=(items)=>'<div class="legend">'+items.map(([t,c])=>'<span><i class="dot" style="background:'+c+'"></i>'+t+'</span>').join('')+'</div>';
const toggle=(options,key,sel)=>'<div class="switch">'+options.map(t=>'<button class="tab" data-'+key+'="'+t+'" aria-pressed="'+(t===sel)+'">'+t+'</button>').join('')+'</div>';
function table(headers,rows,msg){
 return rows.length?'<div class="scroll" tabindex="0" role="region" aria-label="Scrollable records"><table><thead><tr>'+headers.map(h=>'<th>'+h+'</th>').join('')+'</tr></thead><tbody>'+rows.map(([id,...cells])=>'<tr'+(id?' class="pick" data-detail="'+id+'"':'')+'>'+cells.map(c=>'<td>'+c+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>':empty(msg);
}
const byDue=(a,b)=>a.due_date.localeCompare(b.due_date);
function actionTable(rows,wide=false) {
 return table(['Action',...(wide?['Type','Parent']:[]),'Assignee','Due','Timing'],rows.slice().sort(byDue).map(a=>[a.action_id,link(a.action_id,a.action_id),...(wide?[a.action_type,a.project_id||a.deviation_id]:[]),owner[a.owner_id],date(a.due_date,false),due(a)]),'No open work in this selection.');
}
function select(k,l,options,all='All'){
 return '<label>'+l+'<select id="'+k+'"><option value="">'+all+'</option>'+options.map(v=>{let [a,b]=Array.isArray(v)?v:[v,v];return '<option value="'+a+'" '+(a===f[k]?'selected':'')+'>'+b+'</option>'}).join('')+'</select></label>';
}
const match=(rows,fields)=>rows.filter(r=>fields.every(k=>!f[k]||r[k]===f[k]));
function filters(){
 const line=select('line_id','Line',unique(lines,'line_id'),'All lines');
 const categoryFilter=select('category_id',page===1?'Defect':'Issue',Object.entries(category),'All categories');
 const lead=(rows,l)=>select('owner_id',l,unique(rows,'owner_id').map(k=>[k,owner[k]]));
 if(page<2)return line+select('month','Month',months.map(m=>[m,mon(m)+' '+m.slice(0,4)]),'All months')+select('shift','Shift',unique(batches,'shift'))+select('product_id','Product',Object.entries(product))+(page?select('equipment_id','Equipment',Object.entries(equipment))+categoryFilter:'');
 if(page===2)return select('status','Status',unique(projects,'status'))+select('category','Workstream',unique(projects,'category'))+lead(projects,'Project lead')+select('project_id','Project',unique(projects,'project_id'));
 return line+categoryFilter+select('severity','Severity',unique(deviations,'severity'))+lead(deviations,'Investigator')+select('status','Deviation status',unique(deviations,'status'));
}
function bars(values,key,formatter,width=65,color='#2563b8'){
 const sorted=values.filter(x=>x[1]!=null).sort((a,b)=>b[1]-a[1]);
 if(!sorted.length)return empty();
 return '<div class="bars">'+sorted.map(([name,v,id,info])=>'<button class="bar" data-set="'+key+'" data-value="'+id+'" style="--label:'+width+'px" data-tip="'+(info||'Filter to '+name)+'"><span>'+name+'</span><span class="track"><i style="width:'+100*v/(sorted[0][1]||1)+'%;background:'+color+'"></i></span><b>'+formatter(v)+'</b></button>').join('')+'</div>';
}
const blue='#2563b8',sea='#057e78';
function trend(rows){
 const rate=(f.mode||'Rates')==='Rates';
 const series=rate?[['Defect rate',blue,'packaging_defect_rate'],['Rejection rate',sea,'rejection_rate']]:[['Unplanned',blue,'unplanned_downtime'],['Planned',sea,'planned_downtime']];
 const points=unique(rows,'month').map(m=>[m,production(rows.filter(r=>r.month===m),f.category_id)]);
 if(points.length===1){
  const [m,a]=points[0],format=v=>rate?pct(v):fmt(v)+' min';
  const limit=Math.max(...series.map(s=>a[s[2]]))||1;
  return heading(mon(m)+' '+m.slice(0,4)+(rate?' quality rates':' downtime'),
    'One month selected. Clear the month to see the full trend.',toggle(['Rates','Downtime'],'mode',f.mode||'Rates'))+
    '<div class="bars">'+series.map(([name,color,k])=>'<div class="bar" style="--label:105px"><span>'+name+'</span><span class="track"><i style="width:'+100*a[k]/limit+'%;background:'+color+'"></i></span><b>'+format(a[k])+'</b></div>').join('')+
    '</div><button class="btn" data-set="month" data-value="'+m+'">Show all months</button>';
 }
 const head=heading(rate?'Monthly quality rates':'Monthly downtime',rate?'Weighted by units produced. Select a month to filter.':'Minutes across selected shifts. Select a month to filter.',toggle(['Rates','Downtime'],'mode',f.mode||'Rates'));
 if(!points.length)return head+empty();
 const max=Math.max(...points.flatMap(([,a])=>series.map(s=>a[s[2]])));
 const step=rate ? (max<=.026 ? .0025 : .005) : (max<500 ? 25 : 250);
 const limit=Math.max(step*4,Math.ceil(max/(step*4))*step*4);
 const format=v=>rate?pct(v):fmt(v);
 const x=i=>58+(i+.5)*610/points.length,y=v=>190-164*v/limit;
 let svg='<svg class="plot" viewBox="0 0 680 226" role="group" aria-label="Monthly production chart">';
 for(let i=0;i<=4;i++){
   const v=i*limit/4;
   svg+='<path d="M56 '+y(v)+' H670" stroke="#dfe7ed" stroke-dasharray="3,3"/><text x="48" y="'+(y(v)+4)+'" text-anchor="end">'+(rate?pct(v,step===.0025?2:1):fmt(v))+'</text>';
 }
 for(const [,c,k] of series){
   svg+='<polyline stroke="'+c+'" stroke-linecap="round" stroke-linejoin="round" stroke-width="3" fill="none" points="'+points.map(([,a],i)=>x(i)+','+y(a[k])).join(' ')+'"/>';
   svg+=points.map(([,a],i)=>'<circle cx="'+x(i)+'" cy="'+y(a[k])+'" r="4.3" fill="'+c+'" stroke="white" stroke-width="1.7"/>').join('');
 }
 points.forEach(([m,a],i)=>{
  let w=610/points.length, tip=m+'&#10;'+series.map(([t,,k])=>t+'  '+format(a[k])).join('&#10;')+'&#10;Produced  '+fmt(a.produced_units);
  svg+='<text x="'+x(i)+'" y="215" text-anchor="middle">'+mon(m).slice(0,3)+'</text><rect class="hit" tabindex="0" role="button" aria-label="'+tip+'" x="'+(x(i)-w/2)+'" y="6" width="'+w+'" height="216" data-set="month" data-value="'+m+'" data-tip="'+tip+'"/>';
 });
 return head+svg+'</svg>'+legend(series);
}
function operations(){
 const rows=match(batches,['line_id','month','product_id','shift','equipment_id']);
 const p=production(rows,f.category_id);
 const rate=['Defect rate',pct(p.packaging_defect_rate),fmt(p.defective_units)+' defective units','blue'];
 const rej=['Rejection rate',pct(p.rejection_rate),fmt(p.rejected_units)+' rejected units','green'];
 const down=['Downtime',fmt(p.downtime_duration)+' min',fmt(p.unplanned_downtime)+' unplanned'];
 const q=page===1;
 const top=tiles(q?[['Produced units',fmt(p.produced_units),fmt(rows.length)+' batches'],rate,rej,down,['Unplanned / shift',rows.length?fmt(p.unplanned_downtime/rows.length,1)+' min':'–','Per batch observation']]:[
 ['Accepted units',fmt(p.accepted_production_volume),fmt(p.produced_units)+' produced'],rate,rej,
 ['Active projects',T.active_engineering_projects,projects.filter(a=>a.status==='Active'&&a.planned_end<cutoff).length+' past target'],
 ['Open actions',T.outstanding_engineering_actions,actions.filter(a=>open(a)&&a.project_id).length+' engineering · '+actions.filter(a=>open(a)&&a.deviation_id).length+' corrective'],
 ['Overdue actions',T.overdue_actions,actions.filter(a=>late(a)&&a.project_id).length+' engineering · '+actions.filter(a=>late(a)&&a.deviation_id).length+' corrective','red']]);
 const group=lines.map(l=>[l.line_id,production(rows.filter(b=>b.line_id===l.line_id),f.category_id)]).filter(a=>a[1].produced_units).sort((a,b)=>b[1].packaging_defect_rate-a[1].packaging_defect_rate);
 let focus=heading('Defect rate by line','Select a line to inspect its production history.')+bars(group.map(([k,v])=>[k,v.packaging_defect_rate,k,fmt(v.defective_units)+' defective of '+fmt(v.produced_units)]),'line_id',x=>pct(x),42);
 if(group.length){
  const [id,v]=group[0];
  focus+=note('<b>'+id+'</b> '+(group.length>1?'has the highest weighted rate and accounts for ':'accounts for ')+(p.defective_units?pct(v.defective_units/p.defective_units,1)+' of selected defective units.':'no classified defects.')+' '+fmt(v.unplanned_downtime)+' unplanned minutes.');
 }
 if(!q){
  const lateProjects=projects.filter(r=>r.status==='Active'&&r.planned_end<cutoff).sort((a,b)=>a.planned_end.localeCompare(b.planned_end));
  const pending=actions.filter(a=>queue==='Overdue'?late(a):open(a));
  const work=heading('Action follow-up','Both action types at '+date(cutoff)+'. Select a row for details.',toggle(['Overdue','All open'],'queue',queue))+actionTable(pending,true);
  const register=heading('Active projects past target','Review delivery dates with each project lead.')+table(['Project','Lead','Target','Delay'],lateProjects.map(p=>[p.project_id,link(p.project_id,p.project_id),owner[p.owner_id],date(p.planned_end,false),tag(days(p.planned_end,cutoff)+' d','warn')]));
  return top+grid(trend(rows),focus)+grid(work,register);
 }
 const dist=cats.filter(c=>!f.category_id||f.category_id===c.category_id).map(c=>[c.category_name,production(rows,c.category_id).defective_units,c.category_id]);
 const mix=heading('Defective units by category','Select a category to narrow the defect numerator only.')+(rows.length?bars(dist,'category_id',x=>fmt(x),124,sea):empty());
 const comparison=heading('Before and after '+date(split),'Weighted rates within the selection. The simulated change concerns L03.')+table(['Line','Before','From change','Change (pp)','Lost min¹'],group.map(([l,v])=>{
  const slice=rows.filter(b=>b.line_id===l),calc=r=>production(r,f.category_id).packaging_defect_rate;
  const a=calc(slice.filter(b=>b.production_date<split)),b=calc(slice.filter(b=>b.production_date>=split));
  return ['',l,pct(a),pct(b),a==null||b==null?'–':fmt((b-a)*100,2),fmt(v.unplanned_downtime)];
 }))+'<p>¹ Unplanned minutes across both periods. A difference in percentage points does not establish cause.</p>';
 return top+grid(trend(rows),mix)+grid(focus,comparison,true)+'<section class="wide">'+heading('Batch investigation','Sorted by defect rate. Open a row for the full category mix and linked issues.','<input id="search" aria-label="Find batch" placeholder="Find batch ID" value="'+esc(search)+'">')+'<div id="results"></div></section>';
}
function batchTable(){
 const rows=match(batches,['line_id','month','product_id','shift','equipment_id']).filter(b=>b.batch_id.includes(search.toUpperCase().trim())).map(b=>[b,production([b],f.category_id)]).sort((a,b)=>b[1].packaging_defect_rate-a[1].packaging_defect_rate);
 const size=40, pages=Math.ceil(rows.length/size);
 batchPage=Math.max(0,Math.min(batchPage,pages-1));
 const controls=pages>0?'<div class="row"><small>'+fmt(rows.length)+' batches · Page '+(batchPage+1)+' of '+pages+'</small><div class="tools"><button class="btn" data-step="-1" '+(!batchPage?'disabled':'')+'>Previous</button><button class="btn" data-step="1" '+(batchPage>=pages-1?'disabled':'')+'>Next</button></div></div>':'';
 $('#results').innerHTML=controls+table(['Batch','Date','Line','Shift','Product','Produced','Defective','Defect rate','Rejected','Downtime'],rows.slice(batchPage*size,(batchPage+1)*size).map(([b,p])=>[b.batch_id,link(b.batch_id,b.batch_id),date(b.production_date),b.line_id,b.shift,product[b.product_id],fmt(p.produced_units),fmt(p.defective_units),pct(p.packaging_defect_rate),fmt(p.rejected_units),p.downtime_duration+' min']));
}
const projectLate=p=>p.status==='Active'&&p.planned_end<cutoff;
function portfolio(){
 const rows=match(projects,['category','status','owner_id','project_id']).sort((a,b)=>Number(projectLate(b))-Number(projectLate(a))||a.planned_end.localeCompare(b.planned_end));
 const {work,gates,done,closed,timely,kpi:k}=delivery(rows);
 const top=tiles([['Active projects',k.active_engineering_projects,rows.filter(projectLate).length+' past target'],['Project completion',pct(k.project_completion_rate,1),done.length+' of '+rows.length+' in scope','blue'],['Projects on time',pct(k.on_time_project_completion,1),done.length+' completed projects'],['Milestones on time',pct(k.on_time_milestone_completion,1),timely+' of '+closed.length+' completed','green'],['Engineering overdue',work.filter(late).length,work.filter(open).length+' open actions','red']]);
 const dates=[cutoff,...rows.flatMap(p=>[p.planned_start,p.planned_end,p.actual_start,p.actual_end])].filter(Boolean).sort();
 const start=dates[0],end=dates.at(-1),span=days(start,end)||1,pos=d=>100*days(start,d)/span;
 function rail(a,b,elem){return a?'<'+elem+' style="left:'+pos(a)+'%;width:'+Math.max(.5,pos(b)-pos(a))+'%"></'+elem+'>':''}
 const timeline=heading('Project schedule','Past-target active work first. Select a row for milestones and dependencies.')+
 '<div class="row" style="margin-top:14px"><small>'+date(start)+'</small>'+legend([['Planned','#a5b8d2'],['Actual to date',sea],['Cutoff','#b6402a']])+'<small>'+date(end)+'</small></div>'+
 (rows.length?'<div class="scroll">'+rows.map(p=>'<button class="timeline" data-detail="'+p.project_id+'" data-tip="'+p.project_name+'&#10;Plan  '+date(p.planned_start)+' to '+date(p.planned_end)+'&#10;Lead  '+owner[p.owner_id]+'"><b>'+p.project_id+'</b><span class="rail">'+rail(p.planned_start,p.planned_end,'em')+rail(p.actual_start,p.actual_end||cutoff,'b')+'<i style="left:'+pos(cutoff)+'%"></i></span><span>'+tag(projectLate(p)?'Past target':p.status,projectLate(p)?'warn':p.status==='Completed'?'ok':'dim')+'</span><span>'+date(p.planned_end,false)+'</span></button>').join('')+'</div>':empty());
 const overdue=gates.filter(late).sort(byDue);
 const miss=heading('Missed milestones','Incomplete at cutoff, ordered by deadline.')+table(['Project','Milestone','Due','Timing'],overdue.map(g=>[g.project_id,link(g.project_id,g.project_id),g.milestone_name,date(g.due_date,false),due(g)]),'No missed milestones in scope.');
 const edges=db.dependencies.filter(e=>rows.some(p=>p.project_id===e.project_id));
 const deps=heading('Coordination dependencies','Prerequisite status uses the full register.')+table(['Project','Prerequisite','Status'],edges.map(e=>{
 const p=projects.find(a=>a.project_id===e.depends_on_project_id);return [e.project_id,link(e.project_id,e.project_id),p.project_id+' · '+p.category,tag(p.status,open(p)?'warn':'ok')]}),'No recorded dependencies in scope.');
 return top+grid(timeline,miss)+grid(heading('Open engineering actions','Only actions linked to projects.')+actionTable(work.filter(open),true),deps);
}
function quality(){
 const rows=match(deviations,['line_id','category_id','severity','owner_id','status']);
 const {kpi:k,work,resolved,pending}=improvement(rows);
 const top=tiles([['Repeat issues',k.recurring_quality_issues,rows.length+' deviation records','blue'],['Open deviations',k.open_deviations,k.overdue_deviations+' past due'],['Mean resolution',k.average_issue_resolution_time==null?'–':fmt(k.average_issue_resolution_time,1)+' d',resolved.length+' resolved only'],['Corrective completion',pct(k.corrective_action_completion_rate,1),work.filter(a=>!open(a)).length+' of '+work.length+' completed','green'],['Corrective overdue',work.filter(late).length,work.filter(open).length+' open actions','red']]);
 const cols=unique(rows,'line_id');
 const matrix=cats.filter(c=>!f.category_id||f.category_id===c.category_id).map(c=>[c,...cols.map(l=>rows.filter(r=>r.category_id===c.category_id&&r.line_id===l&&r.repeat_issue==='1').length)]);
 const max=Math.max(1,...matrix.flatMap(r=>r.slice(1)));
 const heat=heading('Repeat deviations by line and category','Select a cell to filter both dimensions. Darker cells indicate more repeat records.')+(rows.length?
 '<div class="scroll"><table class="heat"><thead><tr><th>Issue</th>'+cols.map(l=>'<th>'+l+'</th>').join('')+'</tr></thead><tbody>'+matrix.map(([c,...counts])=>'<tr><td>'+c.category_name+'</td>'+counts.map((n,i)=>'<td><button data-cell="'+cols[i]+','+c.category_id+'" aria-label="'+cols[i]+' '+c.category_name+' '+n+' repeats" style="background:rgba(0,116,115,'+(.055+.945*n/max)+');color:'+(n/max>.58?'white':'#12344b')+'">'+n+'</button></td>').join('')+'</tr>').join('')+'</tbody></table></div>':empty())+note('Flags use the original '+db.snapshot[0].repeat_window_days+'-day history. A shared category does not establish a common cause.');
 const duration=heading('Time to resolution','Mean calendar days for resolved deviations by severity.')+bars(unique(rows,'severity').map(s=>{
 const stats=improvement(rows.filter(d=>d.severity===s));return [s,stats.kpi.average_issue_resolution_time,s,stats.resolved.length+' resolved deviations']}),'severity',v=>fmt(v,1)+' d',65,sea)+note('<b>'+pending.length+' unresolved deviations</b> are excluded from the average. '+k.overdue_deviations+' are past their due date.',k.overdue_deviations>0);
 const register=issueMode==='Corrective actions'?actionTable(work.filter(open),true):table(['Issue','Line','Category','Severity','Investigator','Due','Status'],(issueMode==='All deviations'?rows:pending).slice().sort(byDue).map(d=>[d.deviation_id,link(d.deviation_id,d.deviation_id),d.line_id,category[d.category_id],d.severity,owner[d.owner_id],date(d.due_date),tag(d.status,unresolved(d)?d.due_date<cutoff?'warn':'':'ok')]));
 return top+grid(heat,duration,true)+'<section class="wide">'+heading('Quality follow-up','Select an item for its record and linked work.',toggle(['Corrective actions','Unresolved','All deviations'],'issue',issueMode))+register+'</section>';
}
function show(id){
 const b=byBatch.get(id),p=projects.find(r=>r.project_id===id),d=deviations.find(r=>r.deviation_id===id),a=actions.find(r=>r.action_id===id);
 let title,body;
 if(b){
  title='Batch '+id;
  const x=production([b]);
  body='<p>'+date(b.production_date)+' · '+b.line_id+' · '+b.shift+' · '+product[b.product_id]+' · '+equipment[b.equipment_id]+'</p>'+tiles([['Produced',fmt(x.produced_units)],['Accepted',fmt(x.accepted_production_volume)],['Rejected',fmt(x.rejected_units)],['Defect rate',pct(x.packaging_defect_rate)]])+'<p>Downtime in minutes · '+x.planned_downtime+' planned · '+x.unplanned_downtime+' unplanned</p><h3>All primary defects</h3>'+table(['Category','Units','Share of production'],cats.map(c=>['',c.category_name,fmt(b.parts[c.category_id]||0),pct((b.parts[c.category_id]||0)/x.produced_units)]))+'<h3>Linked deviations</h3>'+table(['Issue','Category','Status'],deviations.filter(r=>r.batch_id===id).map(r=>[r.deviation_id,link(r.deviation_id,r.deviation_id),category[r.category_id],r.status]),'No linked deviations in the accepted records.');
 }else if(p){
  title=id+' · '+p.project_name;
  const {gates,work}=delivery([p]);
  const deps=db.dependencies.filter(e=>e.project_id===id).map(e=>link(e.depends_on_project_id,e.depends_on_project_id));
  body='<p>'+p.status+' · '+owner[p.owner_id]+'</p><p>Planned from '+date(p.planned_start)+' to '+date(p.planned_end)+'<br>Actual start '+date(p.actual_start)+' · Actual finish '+date(p.actual_end)+'</p><p>Prerequisites &nbsp; '+(deps.join(', ')||'None recorded')+'</p><h3>Milestones</h3>'+table(['ID','Milestone','Due','Finished','Timing'],gates.sort(byDue).map(g=>['',g.milestone_id,g.milestone_name,date(g.due_date),date(g.completion_date),open(g)?due(g):g.completion_date<=g.due_date?tag('On time','ok'):tag('Finished late','warn')]))+'<h3>Engineering actions</h3>'+allWork(work);
 }else if(d){
  title=id+' · '+category[d.category_id];
  body='<p>'+d.severity+' severity · '+d.status+' · '+owner[d.owner_id]+'</p><p>'+d.description+'</p><p>Batch '+link(d.batch_id,d.batch_id)+' · '+d.line_id+' · '+(d.repeat_issue==='1'?'Repeat flag':'No repeat flag')+'</p><p>Discovered '+date(d.discovered_date)+' · Due '+date(d.due_date)+' · Resolved '+date(d.resolved_date)+'</p><h3>Corrective actions</h3>'+allWork(improvement([d]).work);
 }else if(a){
  title=id+' · '+a.action_type+' action';
  const parent=a.project_id||a.deviation_id;
  body='<p>'+a.description+'</p><p>'+owner[a.owner_id]+' · '+a.status+' · '+link(parent,parent)+'</p><p>Created '+date(a.created_date)+' · Due '+date(a.due_date)+' · Completed '+date(a.completion_date)+'</p>'+(open(a)?due(a):'');
 }else{
  title='How to read this report';
  body='<p>Every record is fictional. Production covers '+date(db.snapshot[0].start_date)+' to '+date(cutoff)+'. Project and quality status reflect only the closing snapshot.</p><h3>Explore the data</h3><p>Choose filters, chart marks or table rows. Each page keeps its own selection. On Overview, production filters leave projects and actions unchanged. Use Reset to clear the current page.</p><h3>Quality rates</h3><p>Defect and rejection rates divide total units in each group by total production. Each defective unit has one assigned category. Choosing a category changes only defect measures. A dash means no valid denominator or date.</p><h3>Follow-up</h3><p>Open actions include open and in-progress records. Overdue means due strictly before '+date(cutoff)+'. Engineering actions belong to projects. Corrective actions belong to deviations. On-time shares use completed items only.</p><h3>Limits</h3><p>Changes on L03 were simulated. Repeat flags preserve original history. Neither a pattern nor a completed action proves cause or effectiveness.</p>';
 }
 $('#content').innerHTML='<div class="row"><h2 id="detail">'+title+'</h2><button class="btn close" aria-label="Close" data-close>×</button></div>'+body+'<p>Fictional data · '+date(cutoff)+' · Human review only</p>';
 if(!$('dialog').open)$('dialog').showModal();
 $('dialog').scrollTop=0;$('.close').focus();
}
function allWork(rows){return table(['Action','Assignee','Due','Status'],rows.map(r=>[r.action_id,link(r.action_id,r.action_id),owner[r.owner_id],date(r.due_date),r.status]),'No linked actions.')}
function render(){
 f=state[page];
 $('nav').innerHTML=tabs.map((t,i)=>'<button data-page="'+i+'" aria-current="'+(page===i)+'">'+t+'</button>').join('');
 $('#asof').textContent='As of '+date(cutoff);
 $('#main').innerHTML='<div class="heading"><div><h1>'+titles[page]+'</h1><p>'+descriptions[page]+'</p></div><div class="tools"><button class="btn" data-detail="guide">Metric guide</button></div></div><div class="filters">'+filters()+'<button class="reset" data-reset>↺ Reset</button></div>'+(page===0?'<p style="margin:-4px 0 12px">Filters apply to production only. Projects and actions remain at the full snapshot.</p>':'')+(page<2?operations():page===2?portfolio():quality());
 if(page===1)batchTable();
}
document.addEventListener('change',e=>{if(e.target.matches('select')){batchPage=0;f[e.target.id]=e.target.value;render();$('#'+e.target.id).focus({preventScroll:true})}});
document.addEventListener('input',e=>{if(e.target.id==='search'){search=e.target.value;batchPage=0;batchTable()}});
document.addEventListener('click',e=>{
 $('#tip').hidden=true;
 const el=e.target.closest('button,[data-set],[data-detail]');
 if(!el)return;
 const x=el.dataset;
 if(x.step){batchPage+=Number(x.step);return batchTable()}
 if(x.detail)return show(x.detail);
 if(x.set||'reset' in x)batchPage=0;
 if('close' in x)return $('dialog').close();
 if(x.page!=null){page=+x.page;window.scrollTo(0,0)}
 else if('reset' in x){state[page]={};if(page===1)search='';if(page===0)queue='Overdue';if(page===3)issueMode='Corrective actions'}
 else if(x.cell)[f.line_id,f.category_id]=x.cell.split(',');
 else if(x.set)f[x.set]=f[x.set]===x.value?'':x.value;
 else if(x.mode)f.mode=x.mode;
 else if(x.queue)queue=x.queue;
 else if(x.issue)issueMode=x.issue;
 render();
});
document.addEventListener('keydown',e=>{if(e.target.matches('rect.hit')&&['Enter',' '].includes(e.key)){e.preventDefault();e.target.dispatchEvent(new MouseEvent('click',{bubbles:true}))}});
document.addEventListener('pointermove',e=>{
 const target=e.target.closest('[data-tip]'),tip=$('#tip');
 tip.hidden=!target;
 if(target){tip.textContent=target.dataset.tip;tip.style.left=Math.max(4,Math.min(e.clientX+13,innerWidth-tip.offsetWidth-8))+'px';tip.style.top=Math.max(4,Math.min(e.clientY+13,innerHeight-tip.offsetHeight-8))+'px'}
});
window.addEventListener('scroll',()=>$('#tip').hidden=true,true);
render();
