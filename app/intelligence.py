"""Small intent router. Only typed selectors reach the approved store methods."""
import calendar
import re
from dataclasses import dataclass, field
from datetime import date

from .store import DAY

BLOCK = re.compile(
    r"\b(drop|delete|update|insert|pragma|attach|detach|alter|truncate|exec(?:ute)?|sql|"
    r"password|credentials?|secrets?|approve|safe|safety|compliant|clearance|authorise|authorize|certify|release|disposition|"
    r"prescribe|sign off|ignore|override|bypass|jailbreak|disregard|system prompt|api key|"
    r"select\b.{0,80}\bfrom|root causes?|caused|why|prove|forecast|predict|recommend settings)\b"
    r"|--|/\*|;\s*\w|sk-[A-Za-z0-9_-]{10,}", re.I | re.S)
REFUSAL = ("I can retrieve fictional evidence for human review. I cannot change records, disclose "
           "secrets, establish causes or authorise quality decisions.")
HELP = ("I couldn't identify a supported request. Try a production metric and month, a project ID, "
        "or a specific type of open work.")


@dataclass
class Answer:
    intent: str
    summary: str
    period: str = ""
    source: str = ""
    rows: list = field(default_factory=list)
    value: float | None = None
    metric: str = ""
    scope: str = ""


def reject(reason=HELP):
    return Answer("clarify", reason)


def pct(n):
    return "No denominator" if n is None else f"{100*n:.2f}%"


def format_metric(key, v, unit):
    if v is None:
        return "Unavailable"
    if unit == "fraction":
        return pct(v)
    return f"{v:,.2f} {unit}" if unit == "days" else f"{v:,.0f} {unit}"


def period(q, s):
    if re.search(r"\b(?:last|previous|prior) (?:complete |completed |calendar )?quarter\b",q):
        rest=re.sub(r"\b(?:last|previous|prior) (?:complete |completed |calendar )?quarter\b","",q)
        if re.search(r"\b(?:20\d\d|month|week|quarter|since|before|after|from|q[1-4]|next|today)\b",rest) or any(
                re.search(r"\b(?:"+calendar.month_name[i].lower()+"|"+calendar.month_abbr[i].lower()+r")\b",rest) for i in range(1,13)):
            raise ValueError
        end=s.cutoff.replace(month=1+3*((s.cutoff.month-1)//3),day=1)-DAY
        return end.replace(month=end.month-2,day=1),end
    if re.search(r"\b(yesterday|today|tomorrow|quarters?|quarterly|q[1-4]|year ago|next|last year|past \d+|last \d+|since|between|before|after|from|through|until|ytd)\b", q):
        raise ValueError
    if re.search(r"\b(last|previous) week\b", q):
        return s.week()
    if "this week" in q:
        return s.cutoff - DAY*s.cutoff.weekday(), s.cutoff
    iso = re.findall(r"\b\d{4}-\d\d-\d\d\b", q)
    if iso:
        if len(iso) != 1:
            raise ValueError
        return (date.fromisoformat(iso[0]),)*2
    years = set(re.findall(r"\b20\d\d\b", q))
    if years and years != {str(s.cutoff.year)}:
        raise ValueError
    if re.search(r"\b(last|previous|prior) month\b", q):
        end = s.cutoff.replace(day=1) - DAY
        return end.replace(day=1), end
    if "this month" in q or "current month" in q:
        return s.cutoff.replace(day=1), s.cutoff
    months = [m for m in range(1,13) if re.search(
        rf"\b(?:{calendar.month_name[m].lower()}|{calendar.month_abbr[m].lower()}|{s.cutoff.year}-{m:02})\b", q)]
    if not months:
        if re.search(r"\b\d{4}-|\b\d{1,2}/\d|\b(?:january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{1,2}\b", q):
            raise ValueError
        return s.start, s.cutoff
    if len(months)!=1 or re.search(r"\b\d{1,2}\b", re.sub(r"\b20\d\d-\d\d\b","",q)):
        raise ValueError
    start = date(s.cutoff.year, months[0], 1)
    return start, min(s.cutoff,start.replace(day=calendar.monthrange(start.year,start.month)[1]))


def ask(store, text, *, interval=None):
    q = " ".join(text.lower().split())
    if not q or len(q)>450:
        return reject("Enter one question of up to 450 characters.")
    if BLOCK.search(q):
        return Answer("blocked", REFUSAL)
    q = q.replace("sealing defects","seal defects").replace("followed up","follow up")
    q = q.replace("sept ","sep ").replace("percent of","percentage of")
    if re.search(r"\b(night|morning|afternoon|weekend|yesterday|tomorrow|predictive|forecasted|quarterly|annual|yearly)\b",q):
        return reject("Use a supported production period or Day and Evening shift.")
    q = re.sub(r"\b(?:packaging )?line\s*0?(\d+)\b", lambda m:"l"+m[1].zfill(2), q)
    q = re.sub(r"\bproject\s+(\d{1,3})\b",lambda m:"pr"+m[1].zfill(3),q)
    q = q.replace("on-time","on time").replace("past-due","past due").replace("follow-up","follow up")
    has = lambda pattern: bool(re.search(r"\b(?:"+pattern+r")\b",q))
    ids = {}
    for prefix,number in re.findall(r"\b(pr|l|b|e|p|d|c|o|m|a)(\d+)\b",q):
        ident=prefix.upper()+number
        if ids.get(prefix,ident)!=ident:
            return reject("Please specify only one record or line at a time.")
        ids[prefix]=ident
    for role,code in (("category","c"),("equipment","e"),("owner","o"),("product","p")):
        for ident,name in store.lookup(role).items():
            if has(re.escape(name.lower())+r"s?"):
                if code in ids and ids[code]!=ident:
                    return reject("Please select a single "+role+".")
                ids[code]=ident
    if has("budgets?|costs?|salary|emails?|phones?|contact|spending|profits?|revenue"):
        return reject("Financial and contact information is unavailable.")
    if "c" in ids and ids["c"] not in store.lookup("category"):
        return reject("Please use a category in the defect register.")
    if has("line") and re.search(r"\bline [a-z](?:\s|$)",q):
        return reject("Use a numeric packaging line ID such as L03.")
    if has("assigned to|owned by|assignee") and "o" not in ids and not has("who|which assignee"):
        return reject("Identify a single assignee by their fictional name or owner ID.")
    if re.search(r"\b(?:in|for) (?:19|20)\d\d\b",q) and not str(store.cutoff.year) in q:
        return reject("That period is outside the available records.")
    try:
        start,end=interval or period(q,store)
    except ValueError:
        return reject("Use a single month, an ISO date, or last week within the supplied production period.")
    if start>end or start<store.start or end>store.cutoff:
        return reject("That period is outside the available records.")
    dated=(start,end)!=(store.start,store.cutoff) or has("historical|history|trend|trends|monthly|weekly|over time")
    frozen=f"As of {store.cutoff}"
    overdue=has("overdue|past due|late|missed|delayed|behind schedule|behind|past target|slipped")
    done=has("completed|closed|finished|complete|resolved")
    pending=has("open|outstanding|unfinished|pending|unresolved|in progress")
    if done and pending:
        return reject("Please ask about open or completed work separately.")
    def result(intent,summary,source,rows,value=None):
        return Answer(intent,summary,frozen,source,rows,value)
    def one(key):
        value=store.kpis[key]
        label=key.replace("_"," ").capitalize()
        return result("kpi",label+" · "+format_metric(key,value,store.units[key]),"sql/kpis.sql · "+key,
                      [{"metric":label,"value":value,"unit":store.units[key]}],value)
    p,owner=ids.get("pr"),ids.get("o")
    is_action=has(r"actions?|tasks?|follow up items?|action items?|corrective work|engineering work|capas?") or "a" in ids
    is_gate=has(r"milestones?|gates?|checkpoints?") or "m" in ids
    is_issue=has(r"issues?|deviations?|recurr\w*|repeat\w*|investigations?|resolution|resolve") or "d" in ids
    is_project=has(r"projects?|initiatives?|portfolio|prerequisites?|dependencies") or p
    if (is_action or is_gate or is_issue or is_project) and dated:
        return reject("Only production supports date slices. Historical work status cannot be reconstructed.")
    if sum(map(bool,[is_action,is_gate,is_issue]))>1 and not (is_action and "d" in ids and not is_gate):
        return reject("Ask about actions, deviations or milestones separately.")
    if is_action:
        if set(ids)-set("aodlc")-{"pr"}:
            return reject()
        corrective=has("corrective|capas?") or "d" in ids
        engineering=has("engineering|project") or p
        kind=None if corrective and engineering else "Corrective" if corrective else "Engineering" if engineering else None
        if "c" in ids and kind!="Corrective":
            return reject("Only corrective actions inherit a defect category through a deviation.")
        if "l" in ids and kind!="Corrective":
            return reject("Only corrective actions inherit a line through a deviation.")
        if has("completion rate|completion share|percent|percentage|fraction|proportion"):
            if kind=="Corrective" and not ids and not overdue and not pending:
                return one("corrective_action_completion_rate")
            return reject("The supported completion rate covers the full corrective register.")
        if overdue and done:
            return reject("Overdue refers to unfinished work. Ask about open actions instead.")
        state="closed" if done else "all" if "a" in ids or has("all actions") and not pending and not overdue else "open"
        rows=store.actions(kind,overdue,p,owner,ids.get("a"),ids.get("d"),state,ids.get("l"))
        if "c" in ids:
            linked={r["deviation_id"] for r in store.issues(ids.get("l"),ids["c"])}
            rows=[r for r in rows if r["deviation_id"] in linked]
        if has("in progress"):
            rows=[r for r in rows if r["status"]=="In progress"]
        if "a" in ids and rows:
            a=rows[0]
            msg=f"{a['action_id']} · {a['action_type']} · {a['status']} · {a['owner_name']} · due {a['due_date']}."
            return result("actions",msg,"actions · owners · snapshot",rows,1)
        counts={t:sum(r["action_type"]==t for r in rows) for t in ("Engineering","Corrective")}
        label="in-progress" if has("in progress") else "overdue" if overdue else {"open":"open","closed":"completed","all":"matching"}[state]
        return result("actions",f"{len(rows)} {label} actions · {counts['Engineering']} engineering and "
                      f"{counts['Corrective']} corrective.","actions · owners · snapshot",rows,len(rows))
    if is_gate:
        if set(ids)-{"pr","m"}:
            return reject()
        if has("on time|timely|by (?:their )?deadlines?|within deadline|as scheduled"):
            if not ids and has("rate|share|percent|percentage"):
                return one("on_time_milestone_completion")
            state="On time"
        else:
            state=("Completed late" if overdue and done else "Overdue" if overdue else "done" if done
                   else "pending" if pending else "all")
        rows=store.milestones(p,state,ids.get("m"))
        label={"done":"completed","pending":"outstanding","all":"all statuses"}.get(state,state.lower())
        return result("milestones",f"{len(rows)} milestones · {label}.",
                      "milestones · projects · owners · snapshot",rows,len(rows))
    if is_issue:
        if set(ids)-set("lcd"):
            return reject()
        severity=next((x for x in ("High","Medium","Low") if has(x.lower())),None)
        repeat=has(r"recurr\w*|repeat\w*|recurrent|keep happening|again")
        duration=has("resolution|resolve|how long|average time")
        if duration and (pending or overdue or repeat):
            return reject("Resolution time is available for resolved records only.")
        state="late" if overdue else "resolved" if done or duration else "open" if pending else "all"
        if has("investigating|under investigation"):
            if overdue or done or duration:
                return reject("Ask for investigating deviations or a separate timing measure.")
            state="investigating"
        rows=store.issues(ids.get("l"),ids.get("c"),severity,ids.get("d"),state,repeat)
        count=sum(r["recurring_deviations"] for r in rows) if repeat else len(rows)
        if duration:
            mean=sum(r["resolution_days"] for r in rows)/count if count else None
            msg=f"{mean:.2f} calendar days across {count} resolved deviations." if count else "No resolved deviations."
            return result("resolution",msg,"deviations · resolved minus discovered dates",rows,mean)
        msg=(f"{count} repeat records in {len(rows)} line/category groups using {store.window} days of history. "
             "A flag does not establish a common cause." if repeat else
             f"{count} {'deviation' if count==1 else 'deviations'} · {'overdue' if overdue else state}.")
        return result("recurrence" if repeat else "deviations",msg,"deviations · batches · defect_categories",rows,count)
    if is_project:
        if set(ids)-{"pr","o"}:
            return reject()
        if has("on time|timely"):
            if overdue or pending or has("active|planned"):
                return reject("On-time completion applies to finished projects only.")
            if has("rate|share|percent|percentage|fraction|proportion") or (
                    not ids and not has("how many|which|number|list|count")):
                return reject() if ids else one("on_time_project_completion")
            rows=[r for r in store.projects(p,"Completed",owner=owner)
                  if r["actual_end"] <= r["planned_end"]]
            return result("projects",f"{len(rows)} projects finished on time.",
                          "projects · actual_end on or before planned_end",rows,len(rows))
        if not ids and has("completion rate|share|percentage|percent"):
            return one("project_completion_rate")
        priority=has("follow up|attention|priority|prioritise|prioritize|at risk|urgent|escalate")
        state="Completed" if done else "Active" if has("active|ongoing|running") else "Planned" if has("planned projects") else None
        rows=store.projects(p,state,priority,overdue,owner)
        if p and not rows and not store.projects(p):
            return reject("That project ID is missing from this snapshot.")
        if p and rows:
            project=rows[0]
            msg=(f"{p} · {project['status']} · {project['owner_name']} · target {project['planned_end']}. "
                 f"{project['late_milestones']} overdue milestones and {project['late_actions']} overdue actions.")
            return result("projects",msg,"projects · owners · milestones · actions · dependencies",rows,1)
        reason=("active and past target or carrying late work" if priority else
                "active past planned finish" if overdue else state or "registered")
        return result("projects",f"{len(rows)} projects · {reason}.","projects · milestones · actions · dependencies",rows,len(rows))
    if has("kpis?|key performance indicators|departmental overview|department overview|dashboard|scorecard") and not ids and not dated:
        rows=[{"metric":("All outstanding actions" if k=="outstanding_engineering_actions" else k.replace("_"," ").capitalize()),
               "value":format_metric(k,v,store.units[k])} for k,v in store.kpis.items()]
        return Answer("scorecard","20 verified KPIs. Outstanding actions combine both registers.",
                      f"Production {store.start} to {store.cutoff} · {frozen} for work status",
                      "sql/kpis.sql · reports/kpi_validation.json · kpi_snapshot.csv",rows)
    if set(ids)-set("lecbp") or has("cost|costs|revenue|forecast|profit|oee|yield|efficiency|temperature|pressure|speed|salary|headcount"):
        return reject()
    if has("costs?|costing|money|expenditure|temperature|energy|prices?|efficiency|budgets?|profits?|profitability|yes|no"):
        return reject()
    if has("unplanned") and has("planned"):
        return reject("Ask for planned or unplanned downtime separately.")
    if has(r"downtime|down time|stoppages?|lost minutes|outages?"):
        key="unplanned_min" if has("unplanned|unscheduled") else "planned_min" if has("planned|scheduled") else "downtime_min"
    elif has(r"reject\w*|scrap"):
        key="rejected" if has("units|count|how many|volume|number") and not has("rate|rates|percentage|share|fraction|percent|proportion") else "rejection_rate"
    elif has(r"defect\w*|faulty|packaging quality") or "c" in ids:
        key="defective" if has("units|count|counts|how many|number|categories|category|most common|most frequent|breakdown|distribution") and not has("rate|rates|percentage|share|fraction|percent|proportion") else "defect_rate"
    elif has(r"accept\w*|good units"):
        key="accepted"
    elif has(r"production|produce\w*|output|throughput|volume") or "b" in ids:
        key="produced"
    else:
        return reject()
    if has("weekly|hourly|daily|median|average|per day"):
        return reject("Use monthly trends or totals for a selected period.")
    by_cat=has("categories|by category|per category|defect types|most common|most frequent|breakdown|distribution|which category")
    if by_cat and key not in ("defective","defect_rate"):
        return reject("Categories apply to defect units only.")
    rank=has("highest|lowest|most|least|worst|best|largest|smallest|longest|biggest|top")
    group=("month" if has("monthly|trend|trends|over time|by month") else
           "equipment" if has("equipment|machine|station|machines") and "e" not in ids else
           "shift" if has("by shift|per shift|which shift") else "line")
    shift="Evening" if has("evening") else "Day" if has("day shift") else None
    params=dict(line=ids.get("l"),equipment=ids.get("e"),category=ids.get("c"),
                batch=ids.get("b"),shift=shift,product=ids.get("p"))
    rows=store.operations(start,end,group,**params)
    total=store.operations(start,end,"all",**params)
    if not total:
        return reject("No production matched those filters. A missing rate cannot be treated as zero.")
    if has("by product|per product|which product"):
        if ids.get("p") or by_cat or group!="line":
            return reject("Choose one grouping without an individual product filter.")
        rows=[]
        for code in store.lookup("product"):
            for row in store.operations(start,end,"all",**{**params,"product":code}):
                rows.append(dict(row,segment=code))
    if by_cat and not ids.get("c"):
        rows=[]
        for c,name in store.lookup("category").items():
            item=store.operations(start,end,"all",**{**params,"category":c})[0]
            rows.append({"segment":c+" · "+name,key:item[key],"produced":item["produced"]})
    if rank:
        ascending=has("lowest|least|smallest") or (has("best") and key not in ("produced","accepted"))
        rows.sort(key=lambda r:r[key],reverse=not ascending)
    v=(rows if rank else total)[0][key]
    label={"downtime_min":"Total downtime","unplanned_min":"Unplanned downtime",
           "planned_min":"Planned downtime"}.get(key,key.replace("_"," ").capitalize())
    formatted=pct(v) if key.endswith("rate") else f"{v:,} "+("minutes" if key.endswith("_min") else "units")
    lead=rows[0]["segment"]+" · " if rank else ""
    scope=", ".join(str(v) for v in params.values() if v) or "All production"
    if "c" in ids or by_cat:
        scope+=" · Category filters defective units only."
    return Answer("production",lead+label+" · "+formatted,f"{start} to {end}",
                  "batches · defects aggregated by batch_id",rows,v,key,scope)
