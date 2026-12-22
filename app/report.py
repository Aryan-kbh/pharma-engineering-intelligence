"""Management reporting from a single read-only transaction. No API dependency."""
import argparse
import json
import logging
import os
from collections import Counter
from html import escape
from pathlib import Path
from tempfile import NamedTemporaryFile

from .store import ROOT, snapshot, require
from .intelligence import pct, format_metric

LOG=logging.getLogger("pei.reporting")


def build(s):
    """Return one serialisable evidence package for both CLI and Streamlit."""
    s.audit()
    k=s.kpis
    start,end=s.week()
    previous_start,previous_end=s.week(1)
    require(previous_start>=s.start, "Two full operational weeks required.")
    current=s.operations(start,end)
    previous=s.operations(previous_start,previous_end)
    prior={r["segment"]:r for r in previous}
    require(current and {r["segment"] for r in current}==set(prior), "Incomparable weekly coverage.")
    totals=s.operations(start,end,"all")[0]
    before=s.operations(previous_start,previous_end,"all")[0]
    for r in current:
        r["previous_rate"]=prior[r["segment"]]["defect_rate"]
        r["change_pp"]=100*(r["defect_rate"]-r["previous_rate"])
    change=100*(totals["defect_rate"]-before["defect_rate"])
    largest=max(current,key=lambda r:abs(r["change_pp"]))
    repeat=s.issues(repeats=True)
    priority=s.projects(priority=True)
    projects=s.projects()
    engineering=s.actions("Engineering")
    corrective=s.actions("Corrective")
    late_corrective=[r for r in corrective if r["days_late"]]
    late_engineering=sum(bool(r["days_late"]) for r in engineering)
    late_gates=s.milestones(state="Overdue")
    closed=s.milestones(state="done")
    on_time=s.milestones(state="On time")
    require(len(engineering)+len(corrective)==k["outstanding_engineering_actions"] and
            len(late_corrective)+late_engineering==k["overdue_actions"], "Action totals differ.")
    require(sum(r["recurring_deviations"] for r in repeat)==k["recurring_quality_issues"],
            "Repeat issue count differs.")
    labels=Counter(p["status"] for p in projects)
    summary=(
        f"{totals['accepted']:,} accepted units in the latest complete week. The weighted defect rate "
        f"moved from {pct(before['defect_rate'])} to {pct(totals['defect_rate'])} ({change:+.2f} percentage points). "
        f"{len(priority)} active projects need review. Of {k['overdue_actions']} overdue actions, "
        f"{late_engineering} are engineering and {len(late_corrective)} are corrective.")
    review=[f"Ask the {largest['segment']} lead to compare batch mix and unplanned downtime across the two weeks. "
            "The rate change alone does not establish a cause."]
    if repeat:
        g=repeat[0]
        review.append(f"Review {g['line_id']} / {g['category_name']} with an investigator. Check whether "
                      f"the {g['recurring_deviations']} repeat flags describe related events.")
    if late_gates:
        review.append(f"Confirm a revised evidence date with {late_gates[0]['project_lead']} for "
                      f"{late_gates[0]['milestone_id']}, the earliest missed milestone.")
    if late_corrective:
        review.append(f"Request a documented update on {late_corrective[0]['action_id']} from "
                      f"{late_corrective[0]['owner_name']}. Keep closure decisions with the responsible reviewer.")
    scorecard=[{"indicator":"All outstanding actions" if key=="outstanding_engineering_actions" else key.replace("_"," ").capitalize(),
                "value":format_metric(key,value,s.units[key]),"key":key} for key,value in k.items()]
    return dict(synthetic=True,as_of=str(s.cutoff),start=str(s.start),
        period=f"{start} to {end}",previous_period=f"{previous_start} to {previous_end}",
        summary=summary,week=totals,prior_week=before,weekly_lines=current,change_pp=change,
        trend=(f"{largest['segment']} had the largest absolute movement ({largest['change_pp']:+.2f} percentage points). "
               "The comparison is descriptive. No significance test was applied."),
        repeat_window=s.window,recurrence=repeat,portfolio=dict(labels),priority=priority,
        delivery=(f"{labels['Completed']} completed, {labels['Active']} active and {labels['Planned']} planned projects. "
                  f"{sum(p['past_target'] for p in projects)} active projects are past target. "
                  f"{len(on_time)} of {len(closed)} completed milestones were on time. "
                  f"{len(late_gates)} unfinished milestones are overdue."),
        late_milestones=late_gates,engineering=engineering,late_corrective=late_corrective,
        open_corrective=len(corrective),late_engineering=late_engineering,review=review,kpis=k,
        scorecard=scorecard,accepted=s.quality["accepted_rows"],quarantined=s.quality["quarantined_rows"],
        sources=["data/database/engineering.sqlite · batches and defects at batch grain",
                 "deviations, defect_categories and batches · original repeat flags",
                 "projects, milestones, actions, dependencies and owners · as-of register",
                 "sql/kpis.sql · reports/kpi_validation.json · data/exports/kpi_snapshot.csv",
                 "reports/data_quality_summary.json · accepted rows only"])


def table(headers, records, caption):
    if not records:
        return "<p>No matching records.</p>"
    def cell(x):
        return escape(str(x)) if x is not None else "Unspecified"
    head="".join(f'<th scope="col">{cell(h)}</th>' for h in headers)
    body="".join("<tr>"+"".join(f"<td>{cell(r[k])}</td>" for k in headers.values())+"</tr>" for r in records)
    return (f'<div class="scroll"><table><caption>{cell(caption)}</caption>'
            f'<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')


def render(r):
    weekly=[{**a,"rate":pct(a["defect_rate"]),"prior":pct(a["previous_rate"]),
             "diff":f"{a['change_pp']:+.2f}","reject":pct(a["rejection_rate"])} for a in r["weekly_lines"]]
    css="""
    *{box-sizing:border-box}body{margin:0;color:#102e46;background:#eff4f8;font:15px/1.55 'Segoe UI',Arial,sans-serif}
    main{max-width:1060px;background:white;margin:auto;padding:4%}header{background:#102e46;padding:26px;color:white;border-radius:12px}
    h1,h2,p{margin:0 0 10px}h1{font-size:30px;letter-spacing:-.7px}h2{font-size:21px;margin-top:30px}
    header b{color:#89e1ce;letter-spacing:1.6px;font-size:12px}section{border-left:4px solid #008379;background:#e9f8f6;padding:14px 20px}
    .scroll{overflow:auto}table{border-collapse:collapse;width:100%;font-size:13px;margin:6px 0 15px}
    caption{text-align:left;color:#00726d;font-weight:bold;padding:8px 0}th,td{text-align:left;padding:8px;border-bottom:1px solid #dfe7ed}
    th{background:#edf3f8}tr:nth-child(even){background:#f8fafc}footer{font-size:12px;color:#425d76}li{margin:5px 0}
    @media print{body{background:white}main{padding:0}header{background:white;color:#102e46}
    header b{color:#00726d}.scroll{overflow:visible}table{font-size:10px}tr,h2,caption{break-inside:avoid}
    th,td{padding:4px}h2,caption{break-after:avoid}}
    """
    parts=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">',
           '<title>Weekly engineering review · '+r["as_of"]+'</title><style>'+css+'</style><main>',
           f'<header><b>SYNTHETIC DATA &nbsp; / &nbsp; HUMAN REVIEW REQUIRED</b><h1>Weekly engineering review</h1>'
           f'Operations {r["period"]} &nbsp; / &nbsp; Register as of {r["as_of"]}</header>',
           '<h2>Executive summary</h2><section>'+escape(r["summary"])+'</section>',
           '<h2>Packaging performance</h2><p>Compared with '+r["previous_period"]+'. '+escape(r["trend"])+'</p>',
           table({"Line":"segment","Produced":"produced","Accepted":"accepted","Prior defects":"prior","Defects":"rate",
                  "Change (pp)":"diff","Reject rate":"reject","Unplanned min":"unplanned_min","Total min":"downtime_min"},
                 weekly,"Last complete Monday to Sunday against the preceding week"),
           '<p>Rates divide summed units by total production. Percentage point changes use unrounded rates. '
           'Rejected units also include other losses.</p>',
           '<h2>Recurring issues</h2><p>'+str(r["kpis"]["recurring_quality_issues"])+' repeat records in the snapshot. '
           'The original '+str(r["repeat_window"])+'-day rule uses line and category. Early history is incomplete.</p>',
           table({"Line":"line_id","Issue":"category_name","Repeats":"recurring_deviations","Deviation IDs":"records"},
                 r["recurrence"][:5],"Five largest repeat groups"),
           '<h2>Delivery and coordination</h2><p>'+escape(r["delivery"])+'</p>',
           table({"Project":"project_id","Lead":"owner_name","Target":"planned_end","Past target (1=yes)":"past_target",
                  "Late gates":"late_milestones","Late actions":"late_actions"},r["priority"],
                 "Active projects past target or with overdue milestones or actions"),
           table({"Project":"project_id","ID":"milestone_id","Milestone":"milestone_name","Lead":"project_lead",
                  "Due":"due_date"},r["late_milestones"],"Missed milestones, earliest due first"),
           '<h2>Outstanding work</h2><p>'+str(len(r["engineering"]))+' engineering actions open, including '+
           str(r["late_engineering"])+' overdue. '+str(r["open_corrective"])+' corrective actions open, including '+
           str(len(r["late_corrective"]))+' overdue. A deadline on the cutoff is still current.</p>']
    for key,label,col in [("engineering","All open engineering actions","project_id"),
                          ("late_corrective","Overdue corrective actions","deviation_id")]:
        parts.append(table({"Action":"action_id","Parent":col,"Assignee":"owner_name","Task":"description",
                            "Due":"due_date","Days late":"days_late"},r[key],label))
    parts.extend(['<h2>Suggested human follow-up</h2><section>Rule-based prompts for review. No AI approval or operational instruction.<ul>',
                  *["<li>"+escape(v)+"</li>" for v in r["review"]],'</ul></section><h2>Departmental scorecard</h2>',
                  table({"Indicator":"indicator","Result":"value","SQL key":"key"},r["scorecard"],
                        f'Production {r["start"]} to {r["as_of"]}. Work status at cutoff only.'),
                  '<footer><h2>Evidence and scope</h2><p>'+f'{r["accepted"]:,} accepted rows and {r["quarantined"]} quarantined. '
                  'This fictional snapshot cannot reconstruct historical open work. No quality, corrective or release decision is authorised.</p><ul>',
                  *["<li>"+escape(v)+"</li>" for v in r["sources"]],'</ul></footer></main></html>'])
    return "\n".join(parts)


def export(destination,root=ROOT):
    LOG.info("Checking frozen snapshot and KPI evidence")
    with snapshot(root) as s:
        report=build(s)
    payloads={"html":render(report),"json":json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)}
    destination.mkdir(parents=True,exist_ok=True)
    for ext,body in payloads.items():
        path=destination/f"Engineering_Review_{report['as_of']}.{ext}"
        with NamedTemporaryFile(mode="w",dir=destination,encoding="utf-8",delete=False) as tmp:
            tmp.write(body)
        try:
            os.replace(tmp.name,path)
        finally:
            Path(tmp.name).unlink(missing_ok=True)
        LOG.info("Saved %s",path)
    return report


def main(args=None):
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output",type=Path,default=ROOT/"build/weekly")
    options=cli.parse_args(args)
    logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(message)s")
    try:
        report=export(options.output)
        LOG.info("Completed. Cutoff %s, 20 checks matched.",report["as_of"])
        return 0
    except Exception as exc:
        LOG.error("Report failed (%s): %s",type(exc).__name__,exc)
        return 1


if __name__=="__main__":
    raise SystemExit(main())
