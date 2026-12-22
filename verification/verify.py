"""Read-only Phase 2 checks. Run with Python 3.10+ and Node.js 18+."""
import csv
import json
import math
import re
import runpy
import sqlite3
import subprocess
from pathlib import Path
from itertools import combinations

ROOT = Path(__file__).resolve().parents[1]
PBI = ROOT / 'powerbi'
DATA = ROOT / 'data/exports'
REPORT = PBI / 'PEI.Report/definition'
read = lambda file: json.loads(file.read_text(encoding='utf-8-sig'))


def csv_rows(name):
    with (DATA / (name+'.csv')).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def reconcile():
    html = (ROOT / 'demo/Engineering_Explorer.html').read_text(encoding='utf-8')
    assert html == runpy.run_path(str(ROOT / 'demo/build.py'))['bundle']()
    result = json.loads(subprocess.check_output(['node', str(ROOT/'verification/check_demo.js')]))
    db = sqlite3.connect((ROOT/'data/database/engineering.sqlite').as_uri()+'?mode=ro', uri=True)
    db.row_factory = sqlite3.Row
    sql = lambda name: db.execute((ROOT/'sql'/f'{name}.sql').read_text(encoding='utf-8')).fetchall()
    same = lambda a,b: math.isclose(float(a), float(b), abs_tol=1e-10, rel_tol=0)
    expected = {r['metric']:r['value'] for r in sql('kpis')}
    baseline = {r['metric']:r['value'] for r in csv_rows('kpi_snapshot')}
    assert len(expected) == 20 and expected.keys() == baseline.keys() == result['totals'].keys()
    for k,v in expected.items():
        assert same(v,result['totals'][k]) and same(v,baseline[k]), k
    for group in [sql('monthly_lines'),csv_rows('monthly_line_metrics')]:
        assert len(group) == len(result['months']) == 44
        for row in group:
            key = row['month']+'/'+row['line_id']
            metric = result['months'][key]
            assert len(metric)==9 and all(same(v,row[k]) for k,v in metric.items()), key
    for group in [sql('defect_counts'),csv_rows('defect_counts_by_category')]:
        assert result['categories']=={r['category_id']:int(r['defective_units']) for r in group}
    assert db.execute('SELECT COUNT(*) FROM milestones WHERE completion_date<=due_date').fetchone()[0]==17
    for pid,values in result['projectSlices'].items():
        gates = db.execute('SELECT count(*), count(completion_date), coalesce(sum(completion_date<=due_date),0) FROM milestones WHERE project_id=?',(pid,))
        tasks = db.execute('SELECT count(*), coalesce(sum(due_date<as_of_date),0) FROM actions,snapshot WHERE project_id=? AND completion_date IS NULL',(pid,))
        assert list(gates.fetchone())+list(tasks.fetchone())==values, pid
    for pair,n in result['repeats'].items():
        assert db.execute('SELECT coalesce(sum(repeat_issue),0) FROM deviations JOIN batches USING(batch_id) WHERE line_id=? AND category_id=?',pair.split('/')).fetchone()[0]==n
    db.close()
    print('PASS 20 KPIs, 44 x 9 monthly line values, 5 categories, 24 project slices, 20 repeat groups and boundary fixtures')
    return expected


def static_checks(expected):
    model=read(PBI/'PEI.SemanticModel/model.bim')['model']
    tables={t['name']:t for t in model['tables']}
    cols={k:{v['name'] for v in t['columns']} for k,t in tables.items()}
    measures={m['name']:m['expression'] for m in tables['Snapshot']['measures']}
    assert len(measures)==len(tables['Snapshot']['measures'])
    assert 'TODAY(' not in str(measures).upper()
    mapping=dict(re.findall(r'"(\w+)", \[([^\]]+)\]',(PBI/'CheckTotals.dax').read_text()))
    assert set(mapping)==set(expected)|{'on_time_milestones'} and set(mapping.values())<=measures.keys()
    for name,expr in measures.items():
        for table,col in re.findall(r'(\w*)\[([^\]]+)\]',expr):
            assert (col in cols[table] if table else col in measures), (name,table,col)
    sources={}
    for t,table in tables.items():
        m='\n'.join(table['partitions'][0]['source']['expression'])
        if t.endswith('Actions'):
            role=t[:-7]
            assert f'[action_type] = "{role}"' in m
            sources[t]=[r for r in csv_rows('actions') if r['action_type']==role]
        else:
            filename=re.search(r'(\w+)\.csv',m)[1]
            sources[t]=csv_rows(filename)
        if t=='Calendar':
            sources[t]=[r for r in sources[t] if r['is_after_snapshot']=='0']
        assert cols[t]-{'assigned_to','prerequisite','prerequisite_status'}<=sources[t][0].keys()
    graph={t:[] for t in tables}
    for r in model['relationships']:
        t,o=r['fromTable'],r['toTable']
        fk,pk=r['fromColumn'],r['toColumn']
        one={row[pk] for row in sources[o]}
        assert '' not in one and len(one)==len(sources[o])
        assert all(not row[fk] or row[fk] in one for row in sources[t]),(t,fk)
        if r['isActive']:graph[o].append(t)
    for start in graph:
        visited=set()
        todo=[start]
        while todo:
            node=todo.pop()
            assert node not in visited,(start,node)
            visited.add(node)
            todo.extend(graph[node])
    pages=read(REPORT/'pages/pages.json')['pageOrder']
    assert len(pages)==5
    count=0
    for i,ident in enumerate(pages):
        folder=REPORT/'pages'/ident
        page=read(folder/'page.json')
        assert page['name']==ident
        assert (page.get('visibility')=='HiddenInViewMode')==(i==4)
        if i==4:
            binding=page['pageBinding']['parameters'][0]
            filt=page['filterConfig']['filters'][0]
            assert binding['boundFilter']==filt['name'] and binding['fieldExpr']==filt['field']
            assert filt['field']['Column']['Property']=='batch_id'
        visuals=[read(file) for file in folder.glob('visuals/*/visual.json')]
        ids={v['name'] for v in visuals}
        assert len(ids)==len(visuals)>0
        count+=len(visuals)
        for obj in page.get('visualInteractions',[]):
            assert {obj['source'],obj['target']}<=ids
        for v in visuals:
            box=v['position']
            for axis,dim in [('x','width'),('y','height')]:
                assert box[axis]>=0 and box[dim]>0 and box[axis]+box[dim]<=page[dim]+.001
            for role in v['visual'].get('query',{}).get('queryState',{}).values():
                for pr in role['projections']:
                    typ,field=next(iter(pr['field'].items()))
                    name=field['Property']
                    table=field['Expression']['SourceRef']['Entity']
                    assert name in (measures if typ=='Measure' and table=='Snapshot' else cols[table]),(table,name)
        for a,b in combinations([v['position'] for v in visuals],2):
            assert any(a[k]+a[s]<=b[k] or b[k]+b[s]<=a[k] for k,s in [('x','width'),('y','height')])
    print(f'PASS {len(tables)} tables, {len(model["relationships"])} relationships, {len(measures)} measures, {count} visual containers and 4 main pages + batch drill-through (static only)')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without -O so assertions are active.')
    static_checks(reconcile())
