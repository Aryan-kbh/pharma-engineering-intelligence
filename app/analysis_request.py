"""Typed scope shared by extended requests, provider context and follow-up resolution."""
import re
from dataclasses import dataclass
from datetime import date,timedelta
from .intelligence import Answer,period,reject

SOURCE="batches · defects aggregated by batch_id"
METRICS={"defect_rate":"defect rate","rejection_rate":"rejection rate","produced":"produced units",
         "accepted":"accepted units","rejected":"rejected units","defective":"defective units",
         "unplanned_min":"unplanned downtime","planned_min":"planned downtime","downtime_min":"total downtime"}
TOKEN=re.compile(r"\b(?:pr|[abdcemopl])\d+\b",re.I)


@dataclass(frozen=True)
class Request:
    metrics:tuple=()
    lines:tuple=()
    product:str=""
    equipment:str=""
    shift:str=""
    batch:str=""
    category:str=""
    records:tuple=()
    group:str="line"
    rank:str=""
    periods:tuple=()
    inherited:bool=False

    def params(self):
        return {key:getattr(self,key) for key in ("product","equipment","shift","batch","category") if getattr(self,key)}

    def portable(self):
        # Only locally extracted fields. A provider never receives historical question text.
        return dict(metrics=self.metrics,lines=self.lines,filters=self.params(),records=self.records,
                    group=self.group,rank=self.rank,periods=self.periods,inherited=self.inherited)


def describe(s,q,dates=(),answer=None,inherited=False):
    """Recognise only named dimensions and registered IDs. Retain the order of comparisons."""
    tokens=tuple(dict.fromkeys(i.upper() for i in TOKEN.findall(q)))
    def single(code,role=None):
        vals={v for v in tokens if re.fullmatch(code+r"\d+",v)}
        if role:
            vals.update(k for k,v in s.lookup(role).items() if re.search(r"\b"+re.escape(v.lower())+r"s?\b",q))
        if len(vals)>1:
            raise ValueError("Choose one "+(role or "batch")+" per request.")
        return next(iter(vals),"")
    lines=tuple(t for t in tokens if t.startswith("L"))
    product,equipment,category=single("P","product"),single("E","equipment"),single("C","category")
    batch=single("B")
    shift="Evening" if re.search(r"\bevening\b",q) else "Day" if "day shift" in q else ""
    if shift=="Evening" and "day shift" in q:
        raise ValueError("Choose one shift or ask for a breakdown by shift.")
    if equipment and lines:
        parent=s._rows("SELECT line_id FROM equipment WHERE equipment_id=?",(equipment,))
        if not parent or lines!=(parent[0]["line_id"],):
            raise ValueError("That equipment and line do not match in the equipment register.")
    rate=bool(re.search(r"\b(?:rates?|percentages?|percent|share|fraction)\b",q))
    metrics=[]
    if re.search(r"\b(?:defect\w*|faulty)\b",q):
        metrics.append("defect_rate" if rate or not re.search(r"units|count|number",q) else "defective")
    if re.search(r"\b(?:reject\w*|scrap)\b",q):
        metrics.append("rejection_rate" if rate or not re.search(r"units|count|number",q) else "rejected")
    if re.search(r"\b(?:accepted|good units)\b",q):
        metrics.append("accepted")
    if re.search(r"\bproduced\b",q) or (not metrics and re.search(r"\b(?:output|production|volume|throughput)\b",q)):
        metrics.append("produced")
    if re.search(r"downtime|stoppages?|lost minutes",q):
        planned=re.search(r"\b(?:planned|scheduled)\b",q)
        unplanned=re.search(r"\b(?:unplanned|unscheduled)\b",q)
        if planned: metrics.append("planned_min")
        if unplanned: metrics.append("unplanned_min")
        if not planned and not unplanned: metrics.append("downtime_min")
    group="month" if re.search(r"monthly|trend|over time|by month",q) else "equipment" if re.search(r"equipment|machine|station",q) and not equipment else "shift" if "by shift" in q else "line"
    rank=next((x for x in ("highest","lowest","best","worst","most","least") if re.search(r"\b"+x+r"\b",q)),"")
    if re.search(r"\b(?:by product|per product|which product)\b",q):
        group="product"
    if answer and answer.metric:
        metrics=[answer.metric]
        if answer.intent=="comparison" and all(re.fullmatch(r"L\d\d",r["segment"]) for r in answer.rows):
            lines=tuple(r["segment"] for r in answer.rows)
    return Request(tuple(metrics),lines,product,equipment,shift,batch,category,
                   tuple(i for i in tokens if i.startswith(("PR","M","D","A","O"))),group,rank,tuple(dates),inherited)


def paired_metrics(s,q,req):
    if len(req.metrics)<2:
        return None
    if not re.search(r"\b(both|together|side by side|alongside|as well as|plus)\b",q) and "accepted" not in req.metrics:
        return reject("Choose one measure or ask for both measures side by side.")
    if (len(req.lines)>1 or req.records or req.rank or req.group!="line" or
        req.category or re.search(r"compare|vs|versus|average|project|milestones?|tasks?|actions?|deviations?|issues?|per |by category|by product",q)):
        return reject("Use a single production scope for a paired scorecard.")
    try:
        start,end=period(q,s)
    except ValueError:
        return reject("Choose one supported production period.")
    if start<s.start or end>s.cutoff or end<start:
        return reject("No data for this period.")
    raw=s.operations(start,end,"all",line=next(iter(req.lines),None),**req.params())
    if not raw:
        return reject("No production in the requested scope.")
    d=raw[0]
    def label(k):
        return f"{100*d[k]:.2f}%" if k.endswith("_rate") else f"{d[k]:,} "+("minutes" if k.endswith("_min") else "units")
    labels=[METRICS[k].removesuffix(" units").capitalize()+" · "+label(k) for k in req.metrics]
    if any(k.endswith("_rate") for k in req.metrics):
        labels.append(f"Denominator · {d['produced']:,} produced units")
    return Answer("scorecard_slice","\n".join(labels),f"{start} to {end}",SOURCE,raw,
                  scope=", ".join([*req.lines,*req.params().values()]) or "All production")


def bounds(a):
    if a.intent not in ("production","comparison","contribution","scorecard_slice"):
        return []
    return re.findall(r"(\d{4}-\d\d-\d\d) to (\d{4}-\d\d-\d\d)",a.period)


def breakdown(s,req):
    if not req or len(req.lines)!=2 or len(req.periods)!=1 or req.metrics!=("defect_rate",) or req.category:
        return reject("Compare two lines on their overall defect rate in one period first.")
    start,end=map(date.fromisoformat,req.periods[0])
    rows=[]
    for cat,name in s.lookup("category").items():
        values=[s.operations(start,end,"all",line=l,category=cat,**req.params()) for l in req.lines]
        if not all(values):
            return reject("No common production scope for this comparison.")
        a,b=[r[0] for r in values]
        rows.append(dict(category_id=cat,category=name,first_defective=a["defective"],first_produced=a["produced"],
                         second_defective=b["defective"],second_produced=b["produced"],
                         change_pp=100*(a["defect_rate"]-b["defect_rate"])))
    rows.sort(key=lambda r:abs(r["change_pp"]),reverse=True)
    total=sum(r["change_pp"] for r in rows)
    first,second=req.lines
    lead=rows[0]
    return Answer("contribution",
        f"{first} minus {second} is {total:+.3f} percentage points. The largest absolute contribution is "
        f"{lead['category']} ({lead['change_pp']:+.3f} percentage points).",
        f"{start} to {end}",SOURCE+" · defect_categories",rows,total,
        scope=" · ".join([f"{first} first, {second} second",*req.params().values()]))


def follow(s,q,last):
    """Handle a comparison as a pair, not a string containing two unrelated filters."""
    if not last or not last.request:
        return None
    req=last.request
    a=last.answer
    if re.search(r"\b(?:categories|types|contributors|breakdown|drivers)\b",q) and re.search(r"\b(?:gap|difference|contribut\w*|delta|between them)\b",q):
        return breakdown(s,req)
    if a.intent not in ("production","comparison","contribution"):
        return None
    if re.search(r"\b(?:l\d+|e\d+|p\d+|c\d+|b\d+|jan\w*|feb\w*|mar\w*|apr\w*|may|jun\w*|jul\w*|aug\w*|sep\w*|oct\w*|nov\w*|dec\w*|evening|day shift)\b",q):
        return None
    if a.intent=="production" and req.rank and re.search(r"\b(?:compare|against|versus|vs|relative|than)\b",q) and re.search(r"\b(?:lowest|best|highest|worst)\b",q):
        key=a.metric
        if not a.rows or not all(re.fullmatch(r"L\d\d",r["segment"]) for r in a.rows) or req.lines or len(a.rows)<2:
            return reject("Rank all lines on one measure first.")
        if re.search(r"\b(?:l\d+|(?:last|previous|prior|this) month|20\d\d|shift)\b",q):
            return reject("Compare the current ranking first, then change the period or line.")
        high=bool(re.search(r"highest|worst",q))
        if re.search(r"best|worst",q) and key in ("accepted","produced"):
            high=not high
        winner=(max if high else min)(a.rows,key=lambda r:r[key])
        first=a.rows[0]["segment"]
        if first==winner["segment"]:
            return reject("The selected line already holds that rank. Name another line.")
        return pair(s,req,(first,winner["segment"]),req.periods[0])
    if len(req.lines)==2 and len(req.periods)==1 and re.search(r"\b(?:previous month|prior month|month before|preceding month)\b",q):
        start,end=map(date.fromisoformat,req.periods[0])
        if start.day!=1 or start.month!=end.month or end.day<28:
            return reject("Specify a single calendar month for the comparison.")
        end=start-timedelta(days=1)
        if end<s.start:
            return reject("The prior month is outside the available records.")
        return pair(s,req,req.lines,(str(end.replace(day=1)),str(end)))
    return None


def pair(s,req,lines,periods):
    start,end=map(date.fromisoformat,periods)
    key=req.metrics[0]
    data=[]
    for line in lines:
        rows=s.operations(start,end,"all",line=line,**req.params())
        if not rows:
            return reject("No data for the comparison. A missing rate cannot be counted as zero.")
        data.append(dict(rows[0],segment=line))
    delta=data[1][key]-data[0][key]
    def fmt(x):
        return f"{x:.2%}" if key.endswith("rate") else f"{x:,} "+("minutes" if key.endswith("_min") else "units")
    gap=f"{100*delta:+.3f} percentage points" if key.endswith("rate") else fmt(delta)
    return Answer("comparison",f"{METRICS[key].capitalize()} · {lines[0]} {fmt(data[0][key])} and "
        f"{lines[1]} {fmt(data[1][key])}. {lines[1]} minus {lines[0]} is {gap}.",
        f"{start} to {end}",SOURCE,data,delta,key,", ".join([*lines,*req.params().values()]))


def recap(history):
    items=[]
    for i,t in enumerate(history,1):
        a=t.answer
        if a.intent in ("blocked","clarify","recap") or not a.source:
            continue
        items.append(dict(turn=i,period=a.period,scope=a.scope,source=a.source,observation=a.summary))
    if not items:
        return reject("Ask an engineering question before requesting a review summary.")
    items=items[-6:]
    summary="\n\n".join(" · ".join(x for x in [r["period"],r["scope"],r["observation"]] if x) for r in items)
    return Answer("recap",summary,items[-1]["period"],"Earlier verified answers · source per row",items)
