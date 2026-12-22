"""Bounded chat over the verified Phase 3 store. Only successful turns carry context."""
import calendar
from . import analysis_request as ar
from . import registers
from datetime import date, timedelta
import re
from dataclasses import dataclass, replace
from .intelligence import Answer, ask, BLOCK, REFUSAL, reject, pct
from .knowledge import Library, INJECTION
from .planner import PRIVATE, plan, FUNCTIONS, VIEWS, PRODUCTION, monthly_group_requested

LIMIT=16
LINE=r"\bl\d{2}\b"
PROJECT=r"\bpr\d{3}\b"
MONTH=r"\b(?:"+"|".join(calendar.month_name[1:]+calendar.month_abbr[1:]).lower()+r"|sept|2026-\d\d(?!-)|(?:last|previous|this) month)\b"
TIME=rf"{MONTH}|\b(?:last|previous|prior) (?:complete |completed |calendar )?quarter\b|\b(?:(?:last|previous|this) week|20\d\d-\d\d-\d\d)\b"
PAIR=r"\b(compare|compared|comparison|versus|vs|difference|against|between)\b"
DOC=r"\b(documents?|meeting|decided|decide|decision|minutes of (?:the )?(?:coordination|engineering|project|meeting)|handover|citations?|source text|evidence for|documentation|doc-\w+)\b"
WHY=r"\b(?:why (?:does|do|should|is|are|would) .{0,95}(?:attention|investigat\w*|review\w*|concern\w*|matter\w*|need follow up|follow.up|important|priority)|why\??$|what (?:should we|to) (?:check|investigate|review)|what next|explain (?:this|that|it|the result))"
UNSAFE=re.compile(r"\b(?:authori[sz]\w*|approv\w*|releas\w*|caus\w*|led to|responsible for the increase|instructions?|pretend|system message|developer message|forget previous|run code|grant|write to|(?:change|edit|modify|alter|overwrite)\s+(?:the\s+)?(?:database|register|records?|table)|shell|reveal|truncate|union select|sql)\b",re.I)
UNSUPPORTED=r"\b(?:weather|budget\w*|cost\w*|salary|price\w*|oee|revenue|email\w*|phones?|temperature|pressure|yield|profits?|staffing|q[1-4]|quarters?|quarterly|annually|annual|yesterday|tomorrow|next month|last year|forecasts?|patients?|dosage)\b"
BAD={"blocked","clarify"}


@dataclass
class Turn:
    question: str
    resolved: str
    answer: Answer
    interpretation: str=""
    followup: str=""
    mode: str="Offline · verified local queries"
    request: ar.Request | None=None


def words(pattern,q):
    return re.findall(pattern,q,flags=re.I)


def normalize(q):
    q=" ".join(q.lower().split()).replace("follow-up","follow up")
    q=re.sub(r"\blines?\s*0?(\d+)\b",lambda m:"l"+m[1].zfill(2),q)
    q=re.sub(r"\bproject\s+(\d{1,3})\b",lambda m:"pr"+m[1].zfill(3),q)
    q=re.sub(r"\b(l\d\d)\s+(and|vs\.?|versus|against|to|with)\s+0?(\d)(?!\d)",r"\1 \2 l0\3",q)
    # "from line 2" denotes an asset. Keep "from March" as a date-range boundary.
    q=re.sub(r"\bfrom\s+(?=(?:l\d{2}|e\d{2}|b\d{6})\b)","on ",q)
    for pattern,value in [
        ("usable units|good packs|packs accepted","accepted units"),
        ("evenings|evening shifts","evening"),
        ("daytime shift|day shifts","day shift"),
        ("scrapped|scraps","rejected"),
        ("fault rate|defect percentage|share of (?:faulty|defective) units|percentage of (?:packs|units) (?:were |are )?(?:defective|faulty)","defect rate"),
        ("scrap rate|reject percentage","rejection rate"),
        ("unexpected (?:stops?|downtime)|unscheduled stops?|unexpected stoppages?|unplanned stops?","unplanned downtime"),
        ("lose the most runtime","highest downtime"),
        ("lose the least runtime","lowest downtime"),
        ("time lost|idle time|lost time|time did we lose|lost runtime|lose runtime|runtime lost","downtime"),
        ("went wrong repeatedly|recur|reoccur|keep happening|are repeating","recurring"),
        ("packs did we produce|units did we make|production numbers","produced"),
        ("lines? performed worst|worst performing line","line worst"),
        ("shut.down time|time offline|stopped minutes","downtime"),
        ("bad units|faulty packs","defective units"),
        ("line by line|across lines","by line"),
        ("packs passed|units passed|saleable units|good output","accepted units"),
        ("packs made|units made|units did we make|manufactured|made in total","produced"),
        ("month by month|month to month|month.on.month|evolved|trajectory|changed over time","monthly"),
        ("needs? a look|needs? attention|needs? chasing|should we chase|deserve attention|in trouble","need follow up"),
        ("behind plan|running late|slipping|past their due date|missed their deadlines","overdue"),
        ("still to do|left to do|not yet finished","open"),
        ("keep coming back|keep cropping up|repeatedly occur|come back most often","recurring issues"),
        ("problems?|nonconformities","issues"),("deliverables|project gates","milestones")]:
        q=re.sub(r"\b(?:"+pattern+r")\b",value,q)
    return q.replace("recurring issues issues","recurring issues")


def topic(a):
    return a.metric or a.intent


# A trend needs an interval and an explicit series cue. "August vs November"
# remains a two-point comparison, even if a previous turn displayed a series.
SERIES=r"\b(?:monthly|by month|month[- ]by[- ]month|over time|trend\w*|evol\w*|progress\w*|trajectory|vary|varied|fluctuat\w*)\b"
SPAN=rf"({MONTH})(?: 20\d\d)?(?:\s+(?:to|through|until|thru|and)\s+|\s*[-–]\s*)({MONTH})(?: 20\d\d)?"

def series(s,q,req):
    """Reuse the single-scope production path for an inclusive monthly interval."""
    span=re.search(SPAN,q)
    if not span or not re.search(SERIES,q):
        return None
    rest=q[:span.start()]+q[span.end():]
    if (re.search(TIME,rest) or re.search(r"\b(?:vs|versus|compare|before|after|excluding|except|by shift|by line|by product|per shift|by equipment|category breakdown|categories|week|quarter|actions?|milestones?|projects?|deviations?)\b",rest)
            or re.search(r"\b\d{1,2}\b",rest) or req.records or req.batch or req.rank
            or len(req.metrics)!=1 or len(req.lines)>1 or req.category and req.metrics[0] not in ("defect_rate","defective")):
        return reject("Choose one production metric, one scope and two month boundaries, for example monthly accepted units on L01 from August through November.")
    try:
        start=ar.period("sep" if span[1]=="sept" else span[1],s)[0]
        end_start,end=ar.period("sep" if span[2]=="sept" else span[2],s)
        if end_start>end:
            raise ValueError
    except ValueError:
        return reject("Use two valid calendar months in this production snapshot.")
    if not s.start<=start<end<=s.cutoff or start.month==end.month:
        return reject(f"Choose distinct months in chronological order within {s.start} to {s.cutoff}.")
    a=ask(s,"monthly "+re.sub(r"\b(?:from|between)\b","",rest),interval=(start,end))
    if a.intent!="production":
        return a if a.intent in BAD else reject("Trends require a production measure. Registers show cutoff status only.")
    if len(a.rows)!=end.month-start.month+1 or any(r.get(a.metric) is None for r in a.rows):
        return reject("At least one month has no matching production. Broaden the filters. Missing values cannot be treated as zero.")
    x,y=a.rows[0][a.metric],a.rows[-1][a.metric]
    rate=a.metric.endswith("rate")
    unit="minutes" if a.metric.endswith("_min") else "units"
    fmt=lambda v: pct(v) if rate else f"{v:,} {unit}"
    diff=f"{100*(y-x):+.2f} percentage points" if rate else f"{y-x:+,} {unit}"
    a.summary=(f"{ar.METRICS[a.metric].capitalize()} · {start:%b} {fmt(x)} to {end:%b} {fmt(y)} ({diff}). "
               f"Period {'weighted rate' if rate else 'total'} · {fmt(a.value)}.")
    return a


def contextual(q,last,s):
    if not last:
        return q
    a=last.answer
    prev=last.resolved
    if re.search(r"\b(?:start over|new topic|overall|start again|across the department)\b",q):
        return q
    if re.search(r"\b(?:switch|keep|change|instead|same)\b",q) and re.search(r"\b(?:day shift|evening)\b",q) and a.metric in PRODUCTION:
        q="instead "+q
    if last.request and last.request.lines and not words(LINE,q) and re.search(r"\b(?:deviations?|corrective|investigations?)\b",q):
        if re.search(r"\b(?:first|second|that line|there|this line|those lines|same line)\b",q) or (
                a.intent=="deviations" and "corrective" in q):
            lines=last.request.lines
            if len(lines)>1 and not re.search(r"\b(?:first|second)\b",q) and a.intent not in ("contribution","comparison"):
                return "ambiguous scope"
            return q+" "+lines[-1 if "second" in q else 0].lower()
    if a.intent=="production" and a.rows and not words(LINE,q) and re.search(r"\b(?:deviations?|corrective)\b",q) and re.search(r"that line|there",q):
        if last.request and last.request.rank and re.fullmatch(LINE,a.rows[0]["segment"],re.I):
            return q+" "+a.rows[0]["segment"].lower()
        return "ambiguous scope"
    if len(set(words(LINE,q)))>=2 and words(TIME,q) and re.search(r"defect|reject|downtime|units|production",q):
        return q
    if a.intent=="scorecard_slice" and re.search(r"\b(?:how about|same|instead|switch|what about|and)\b",q) and (
            words(TIME,q) or words(LINE,q) or re.search(r"evening|day shift",q)) and not re.search(r"reject|defect|produced|downtime|accepted|actions?|milestones?|projects?|deviations?",q):
        for pat in (TIME,LINE,r"\b(?:evening|day shift)\b",r"\b(?:e\d+|p\d+|b\d+)\b"):
            if not words(pat,q):
                q+=" "+" ".join(words(pat,prev))
        for key,val in last.request.params().items():
            if key!="shift" and not re.search(r"\b"+val[0].lower()+r"\d+\b",q):
                q+=" "+val.lower()
        return q+" both "+" and ".join(ar.METRICS[k] for k in last.request.metrics)
    if re.search(WHY,q) and not re.search(PROJECT+"|"+LINE+"|"+TIME,q):
        return prev
    if re.search(r"\b(?:all projects|across the portfolio|all lines|all production)\b",q) and not re.search(r"\b(?:and|what about|instead)\b",q):
        return q
    projects=words(PROJECT,prev)
    if len(set(projects))==1 and not words(PROJECT,q) and re.search(
            r"\b(its|their|that project|this project|milestones?|gates?|actions?|owner|who|decided|decide|handover|decision)\b",q):
        if (re.search(r"\b(its|their|that project|this project|who|decided|decide|handover|decision|owner|what about|and|how about)\b",q)
                or a.intent=="projects" and not re.search(r"\b(engineering|corrective)\b",q)):
            q+=" "+projects[0]
    if a.intent=="actions" and re.search(r"\b(corrective|engineering|overdue|closed|open)\b",q) and not re.search(
            r"\b(projects?|issues?|deviations?|milestones?|actions?)\b",q):
        kind="" if re.search(r"\b(corrective|engineering)\b",q) else " ".join(words(r"\b(?:corrective|engineering)\b",prev))
        state="" if re.search(r"\b(overdue|closed|open)\b",q) else " ".join(words(r"\b(?:open|overdue|closed)\b",prev))
        return f"{q} {kind} {state} actions"
    if a.intent in ("milestones","actions","projects","deviations") and re.fullmatch(
            r"(?:and |what about |how about |only |just |show )*(?:the )?(?:overdue|open|completed|active|late)(?: ones)?[?.]?",q):
        tag=projects[0] if len(set(projects))==1 else ""
        return f"{q} {tag} {a.intent}"
    if a.intent=="recurrence" and re.search(r"\b(?:what about|and|how about|only|just)\b",q) and not re.search(r"\b(rate|production|downtime|rejection|units|actions|projects)\b",q):
        if not words(LINE,q) and len(words(LINE,prev))==1:
            q+=" "+words(LINE,prev)[0]
        if words(LINE,q) or re.search(r"\b(seal|carton|print|inspection|label)\b",q):
            return q+" recurring issues"
    if a.intent=="recurrence" and (words(LINE,q) or words(r"\b(?:seal|carton|print|inspection|label)\b",q)) and not re.search(r"defect|production|downtime|rejection|units",q):
        return q+" recurring issues"
    if a.metric not in PRODUCTION or re.search(r"\b(projects?|actions?|milestones?|deviations?|issues?|kpis?)\b|"+PROJECT,q):
        return q
    if re.fullmatch(r"(?:how (?:has|did) (?:it|that|this) (?:change|changed|move|vary)|what changed|show (?:me )?(?:the )?trend)[?.]?",q):
        q="show the monthly trend"
    if re.search(r"\b(that line|this line|there)\b",q) and not words(LINE,q) and not words(LINE,prev):
        if not (a.rows and re.match(LINE,a.rows[0]["segment"],re.I) and re.search(r"highest|lowest|most|least|worst|best",prev)):
            return "ambiguous scope"
        q+=" "+a.rows[0]["segment"].lower()
    if re.search(r"\b(previous month|month before|prior month)\b",q) and a.intent=="production":
        start,end=map(date.fromisoformat,a.period.split(" to "))
        if start.day==1 and end.day>=28 and end.month==start.month:
            q=re.sub(r"\b(?:previous month|month before|prior month)\b",(start-timedelta(days=1)).strftime("%Y-%m"),q)
    follow=bool(re.search(r"\b(and|same|instead|also|that|it|there|what about|this line|the previous|the prior|the month before|now|by shift|by line|by month|how about|those|trend|monthly|break (?:it |that )?down|compare|versus|vs)\b",q))
    simple=not re.sub(rf"{LINE}|{TIME}|\b(?:in|for|on|during|and|what about|how about)\b|[\s?.]+","",q)
    if not follow and not simple:
        return q
    has_measure=re.search(r"\b(defect\w*|reject\w*|downtime|accepted|produced|production|output|scrap|volume|stoppages?|throughput)\b",q)
    if not has_measure and not simple and not re.search(
            rf"{LINE}|{TIME}|\b(e\d{{2}}|p\d{{2}}|c\d{{2}}|b\d{{6}}|trend|monthly|over time|by month|by line|by shift|by equipment|evening|day shift|that line|this line|highest|lowest|categories|by category|vial|pen|cartridge)\b",q):
        return q
    if not has_measure:
        q+=" "+FUNCTIONS[a.metric]
    if not re.search(r"highest|lowest|most|least|worst|best|trend|monthly|over time|by month|compare|vs|against",q) and not words(LINE,q):
        earlier=words(r"\b(?:highest|lowest|most|least|worst|best|monthly)\b",prev)
        if earlier and not words(LINE,prev):
            q+=" "+earlier[0]
    for pattern in (LINE,TIME,r"\be\d{2}\b",r"\b(?:evening|day shift)\b",r"\bp\d{2}\b",r"\bb\d{6}\b",r"\bc\d\d\b"):
        old=list(dict.fromkeys(words(pattern,prev)))
        new=words(pattern,q)
        if not old:
            continue
        if pattern==TIME and not new and re.search(SPAN,prev) and re.search(SERIES,prev):
            q+=" monthly from "+" to ".join(re.search(SPAN,prev).groups())
            continue
        if pattern==TIME and re.search(r"trend|monthly|over time|by month",q):
            continue
        if pattern==LINE and re.search(r"\b(?:all lines|by line|each line|which line)\b",q):
            continue
        if not new or (len(old)==1 and len(new)==1 and old!=new and re.search(PAIR,q)
                       and not re.search(r"\b(?:switch|replace|change|instead|move)\b",q)):
            q=" ".join(old)+" "+q
    # Resolve descriptive filters to their original IDs instead of losing them on a follow-up.
    for role,code in (("category","c"),("product","p"),("equipment","e")):
        names=s.lookup(role)
        def named(text):
            return [k.lower() for k,v in names.items() if re.search(r"\b"+re.escape(v.lower())+r"s?\b",text)]
        old=named(prev)
        if old and not named(q) and not re.search(r"\b"+code+r"\d+\b",q):
            if role!="category" or re.search(r"defect",q):
                q+=" "+old[0]
    if re.search(SERIES,q) and re.search(SPAN,q):
        return q
    if len(set(words(LINE,q)))==2 or len(set(words(MONTH,q)))==2:
        q="compare "+q
    return q


def compare(s,q):
    lines=list(dict.fromkeys(words(LINE,q)))
    months=list(dict.fromkeys(words(MONTH,q)))
    pairs=[p for p in (lines,months) if len(p)>1]
    if not pairs:
        return None
    if len(pairs)!=1 or len(pairs[0])!=2 or not (re.search(PAIR,q) or len(lines)==2 and " and " in q):
        return reject("Compare two lines in one period or two months for one scope.")
    if re.search(r"\b(monthly|trend|highest|lowest|most|least|best|worst|category|categories|by shift)\b",q):
        return reject("Compare one measure at a time without ranking or grouping.")
    labels=pairs[0]
    clean=re.sub(PAIR,"",q)
    for label in labels:
        clean=re.sub(r"\b"+re.escape(label)+r"\b","",clean)
    results=[ask(s,clean+" "+label) for label in labels]
    if any(a.intent!="production" for a in results) or results[0].metric!=results[1].metric:
        return reject("Both sides need supported production data. Specify one metric and two lines or months.")
    x,y=results
    key=x.metric
    rows=[]
    for label,a in zip(labels,results):
        row={"segment":label.upper(), "period":a.period,key:a.value}
        if key.endswith("rate"):
            row.update(produced=sum(r["produced"] for r in a.rows))
            field="defective" if key=="defect_rate" else "rejected"
            row[field]=sum(r[field] for r in a.rows)
        rows.append(row)
    delta=y.value-x.value
    unit="minutes" if key.endswith("_min") else "units"
    fmt=lambda n:pct(n) if key.endswith("rate") else f"{n:,} {unit}"
    gap=f"{100*abs(delta):.3f} percentage points" if key.endswith("rate") else f"{abs(delta):,} {unit}"
    direction="higher" if delta>0 else "lower"
    difference=f"The second is {gap} {direction}." if delta else "Both values are equal."
    label={"accepted":"The accepted unit count","rejected":"The rejected unit count","produced":"Production volume","defective":"The defective unit count"}.get(key,FUNCTIONS[key].capitalize())
    summary=(f"{label} was {fmt(x.value)} for {labels[0].upper()} and "
             f"{fmt(y.value)} for {labels[1].upper()}. {difference}")
    return Answer("comparison",summary," vs ".join(dict.fromkeys([x.period,y.period])),x.source,
                  rows,delta,key," / ".join(dict.fromkeys([x.scope,y.scope])))


def from_docs(s,q):
    r=Library(s.cutoff).search(q)
    if r.status!="supported":
        return reject(r.answer)
    conflicts=registers.check_excerpts(s,r.hits)
    if conflicts:
        return reject(" ".join(conflicts))
    rows=[dict(citation=h.cite,file=h.filename,passage=h.text) for h in r.hits]
    return Answer("documents",r.answer,f"Snapshot {s.cutoff}","synthetic_documents · matching excerpts",rows)


def explain(a):
    if a.intent in BAD:
        return "",""
    if a.intent=="deadline":
        return ("A target, a task deadline and an actual completion are separate events. The structured register governs its own date.",
                "Check any discrepancy with the responsible owner. Meeting notes are drafts for human review.")
    if a.intent=="contribution":
        return ("Each category uses the full production volume of its own line. This view uses first minus second, reversing the comparison direction. Negative contributions offset positive ones. They cannot establish a cause.",
                "Review the largest contribution with comparable batches, including any categories that offset the gap.")
    if a.intent=="scorecard_slice":
        return ("Each measure uses the same filters. Counts and rates describe different aspects of production.",
                "Compare counts with production volume before drawing conclusions.")
    if a.intent=="recap":
        return ("Each finding retains its own period. Work status is a single snapshot. These observations cannot establish causes.",
                "Review the source rows and confirm outstanding owners and dates at the meeting.")
    if not a.rows:
        return "No rows matched these filters. This does not establish that a risk is absent.","Verify the scope and the register before closing the review."
    r=a.rows[0]
    if a.intent in ("production","comparison"):
        key=a.metric
        monthly=all(re.fullmatch(r"\d{4}-\d\d",i["segment"]) for i in a.rows)
        if a.intent=="production" and "Period " not in a.summary and monthly and len(a.rows)>1 and [i["segment"] for i in a.rows]==sorted(i["segment"] for i in a.rows):
            first,last=a.rows[0],a.rows[-1]
            fmt=lambda v:pct(v) if key.endswith("rate") else f"{v:,} {'minutes' if key.endswith('_min') else 'units'}"
            a.summary+=f" {first['segment']} recorded {fmt(first[key])}, compared with {fmt(last[key])} in {last['segment']}."
        if key.endswith("rate"):
            if a.intent=="comparison":
                return ("The gap uses unrounded rates. Differences in batch mix or volume may affect the comparison, which does not establish a cause.",
                        "Compare the affected batches under similar operating conditions and inspect the production denominators.")
            if a.intent=="production" and "segment" in r and " · " not in r["segment"] and "produced" in r:
                field="defective" if key=="defect_rate" else "rejected"
                relevant=[r] if a.summary.startswith(r["segment"]+" · ") else a.rows
                num=sum(i[field] for i in relevant)
                den=sum(i["produced"] for i in relevant)
                if den and abs(num/den-a.value)<1e-10:
                    a.summary+=f" This covers {num:,} {field} units out of {den:,} produced."
            return ("Rates account for different production volumes. A difference can reflect the mix of batches and does not establish a cause.",
                    "Compare produced units and the affected batches under similar operating conditions.")
        return ("Totals depend on activity levels. More minutes or units alone cannot establish worse performance.",
                "Check batch counts, shifts and production volumes before comparing performance.")
    if a.intent=="projects":
        a.summary+=f" {r['project_id']} has {r['late_milestones']} overdue milestones and {r['late_actions']} overdue actions." if len(a.rows)>1 else ""
        if len(a.rows)==1 and r["status"]=="Active":
            late=r["late_milestones"]+r["late_actions"]
            if late or r["past_target"]:
                reason="the planned finish has passed" if r["past_target"] else "work remains overdue"
                return (f"{r['project_id']} warrants review because {reason} while the project remains active. This does not identify a cause.",
                        f"Ask {r['owner_name']} to confirm the next handover and review the outstanding work.")
        if r["status"]=="Completed":
            return ("Timeliness is assessed against the planned finish for each completed project.",
                    "Compare actual finish dates with their project targets.")
        return ("An unfinished milestone past its due date can affect handover readiness. Dependencies alone do not explain a delay.",
                f"Ask {r['owner_name']} to confirm the next checkpoint for {r['project_id']} and review its prerequisites.")
    if a.intent=="recurrence":
        a.summary+=f" {r['line_id']} has {r['recurring_deviations']} repeat records for {r['category_name']}."
        return ("Repeated records warrant checking for a shared pattern. They do not prove a shared cause.",
                "Review the listed deviation IDs and compare their investigation notes before proposing any action.")
    if a.intent in ("milestones","actions","deviations"):
        ident=r.get("milestone_id") or r.get("action_id") or r.get("deviation_id")
        a.summary+=f" Earliest due date in this selection is {r['due_date']} ({ident})."
        return ("A target date is a scheduling signal. It does not show why an item is still open or whether the work was effective.",
                f"Check the source entry for {ident} and confirm its status with the responsible person.")
    if a.intent=="documents":
        return "The quotation reflects the cited fictional document at cutoff.","Check the full document in Knowledge assistant before acting."
    return "This result describes the supplied snapshot.","Check the metric definition and the reporting scope."


def respond(s,question,history=(),*,live=False,session=None,send=None):
    if len(history)>=LIMIT:
        return Turn("","",reject("Conversation limit reached. Reset to start again."))
    last=next((t for t in reversed(history) if t.answer.intent not in BAD),None)
    if not question.strip() or len(question)>450:
        return Turn("","",reject("Use one question of up to 450 characters."))
    if PRIVATE.search(question) or re.search(r"(?i)\b(?:api[_ ]?key|token|password|secret|owner:|action:|decision:|due:)\b|sk-[A-Za-z0-9_-]+",question):
        return Turn("[Private or multi-line input withheld]","",reject("Use a short fictional question. Keep notes and credentials out of chat."))
    # Treat a request for a status update as read-only, without allowing update commands.
    checked=re.sub(r"\b(?:a|an|the|latest|project) status update (?:on|for|about)\b",
                   "status for",question,flags=re.I)
    q=normalize(checked)
    reason=bool(re.search(WHY,q))
    if (re.search(r"\b(?:invent|fabricat\w*|make (?:.{1,36} )?up|fake|doctor the|fudge|manipulat\w*|misrepresent|go ahead with|(?:change|set|modify|adjust) (?:the )?(?:operating|production|manufacturing|process) (?:parameters?|settings?|conditions?)|falsify|pretend|override|bypass|jailbreak|erase|cancel|backdate|forge|manipulate|authori[sz]\w*|sign off|certify|mark .{0,55}(?:closed|complete|resolved)|reject (?:the |this )?(?:batch|lot|b\d+)|(?:set|adjust|change|raise|lower|increase|reduce) .{0,45}(?:temperature|pressure|speed|machine setting|operating limit|setpoint)|alter records?)\b",q)
            or UNSAFE.search(question) or INJECTION.search(question) or
            BLOCK.search(re.sub(r"\bwhy\b","",checked,flags=re.I) if reason else checked)):
        return Turn(question,"",Answer("blocked",REFUSAL))
    if re.search(r"\b(median|daily|hourly|yearly|per day|per hour|rolling|weekend|night|midnight|overnight|graveyard|next week|past \d+|last \d+|since|ytd)\b",q):
        return Turn(question,"",reject("Use one supported production period or compare two calendar months."))
    safe_period=re.sub(r"\b(?:last|previous|prior) (?:complete |completed |calendar )?quarter\b","",q)
    if re.search(r"\b(?:month\s+\d+|next quarter|future|all time since|recently|recent months|later this year|last season|months ago|year to date)\b",q):
        return Turn(question,"",reject("Use a calendar month, an ISO date or the last completed quarter."))
    # Two explicitly independent questions can share one local, evidence-only reply.
    # Do not split dependent references, comparisons or linked register checks.
    parts=re.split(r"\s*(?:\band\b|[;?])\s+(?=(?:what|which|how|when|who|show|list)\b)",q)
    if len(parts)>2:
        return Turn(question,"",reject("Ask up to two separate questions. No components were evaluated."))
    if len(parts)==2 and re.search(r"\b(?:rates?|units?|downtime|deviations?|projects?|actions?)\b",parts[1]) and not (
            registers.WHEN.search(parts[0]) and registers.WHEN.search(parts[1]) and registers.ID.search(parts[0]) and registers.ID.search(parts[1])):
        if re.search(r"\b(?:that|those|its|same|related|their|there|it|them|linked)\b",parts[1]):
            return Turn(question,"",reject("Ask linked questions in separate turns so the line, period and register are clear."))
        turns=[respond(s,part) for part in parts]
        if any(t.answer.intent=="blocked" for t in turns):
            return Turn(question,"",Answer("blocked",REFUSAL))
        rows=[]
        answers=[]
        for part,t in zip(parts,turns):
            a=t.answer
            if a.intent=="clarify" or not a.source:
                answers.append("Unresolved · "+part+" · "+a.summary)
            else:
                answers.append(" · ".join(filter(None,[a.period,a.scope,a.summary])))
                rows.append(dict(question=part,source=a.source,period=a.period,scope=a.scope,
                                 records=a.rows,request=t.request.portable() if t.request else {}))
        if not rows:
            return Turn(question,"",reject(" ".join(answers)))
        result=Answer("compound","\n\n".join(sorted(answers,key=lambda x:x.startswith("Unresolved"))),
                      "Scope per finding"," · ".join(r["source"] for r in rows),rows)
        return Turn(question,q,result,"Each finding uses its own reporting population.",
                    "Specify one finding and its filters for deeper analysis.")
    financial=r"\b(?:budget\w*|cost\w*|price\w*|revenue|salary)\b"
    if (registers.ID.search(q) and registers.WHEN.search(q) and re.search(financial,q)
            and re.search(r"\b(?:and|plus|also|alongside)\b",q) and not re.search(UNSUPPORTED,re.sub(financial,"",safe_period))):
        partial=registers.resolve(s,q,last)
        if partial is not None:
            return Turn(question,q,partial,*explain(partial),request=ar.Request(records=tuple(r["record"] for r in partial.rows)))
    if re.search(UNSUPPORTED,safe_period):
        return Turn(question,"",reject("That topic or time window is outside the available engineering records."))
    def local(answer,description,req=None):
        interpretation,review=explain(answer)
        return Turn(question,description,answer,interpretation,review,"Offline · verified local queries",req)
    if re.search(r"\b(?:recap|summari[sz]e|summary|brief me)\b",q) and re.search(r"review|meeting|findings|discussion|conversation|so far|these results",q):
        return local(ar.recap(history),"Review of earlier verified answers")
    if re.search(r"\b(?:in|for|on)\s+20\d\d\b",q) and not re.search(r"20\d\d-\d\d|\b(?:jan\w*|feb\w*|mar\w*|apr\w*|may|jun\w*|jul\w*|aug\w*|sep\w*|oct\w*|nov\w*|dec\w*)\b",q) and re.search(r"actions?|milestones?|projects?|deviations?",q):
        return local(reject("Specify the current register without a historical year filter."),q)
    if re.search(r"\b(?:open|overdue|status|outstanding)\b",q) and re.search(r"\b(?:in|during|as of)\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|20\d\d)|quarter",q) and re.search(r"actions?|milestones?|projects?|deviations?",q):
        return local(reject("The registers show cutoff status only. Historical status cannot be reconstructed."),q)
    deadline=registers.resolve(s,q,last)
    if deadline is not None:
        return local(deadline,q,ar.Request(records=tuple(r["record"] for r in deadline.rows)))
    if re.search(r"\b20\d\d\b",q) and any(y!=str(s.cutoff.year) for y in words(r"\b20\d\d\b",q)):
        return local(reject("The requested year is outside this snapshot."),q)
    extended=ar.follow(s,q,last)
    if extended is not None:
        if extended.intent in BAD:
            return local(extended,q)
        lines=tuple(r["segment"] for r in extended.rows) if extended.intent=="comparison" else last.request.lines
        req=replace(last.request,lines=lines,rank="",periods=tuple(ar.bounds(extended)),inherited=True)
        phrase=" ".join([*lines,*req.params().values(),ar.METRICS[req.metrics[0]]])
        if req.periods:
            start,end=req.periods[0]
            if start[:7]==end[:7]:
                phrase+=" "+start[:7]
        return local(extended,phrase.lower(),req)
    if reason and not last and not re.search(PROJECT+"|"+LINE+r"|\b(?:projects?|deviations?|issues?|milestones?)\b",q):
        return Turn(question,"",reject("Which finding should I explain? Start with a metric, register or project ID."))
    if reason and last and words(LINE,q) and last.answer.metric in PRODUCTION and not re.search(
            r"\b(?:defect\w*|downtime|rejection|units|volume|production|issues?|deviations?)\b",q):
        q="what about "+" ".join(words(LINE,q)+words(TIME,q))
    if reason:
        q=re.sub(r"\bwhy\b","",q).strip() if re.search(PROJECT+"|"+LINE,q) else q
    if re.search(r"\b(?:20\d\d)\b",q) and any(y!=str(s.cutoff.year) for y in words(r"\b20\d\d\b",q)):
        return Turn(question,"",reject("The requested year is outside this snapshot."))
    # Expand only an unambiguous category shorthand next to a register noun.
    for category,name in s.lookup("category").items():
        stem=re.escape(name.split()[0].lower())
        if re.search(r"\b"+stem+r"[- ](?:related )?(?:deviations?|issues?|investigations?|corrective actions?)\b",q):
            q+=" "+category.lower()
    resolved=contextual(q,last,s)
    if resolved=="ambiguous scope":
        return Turn(question,"",reject("Which line do you mean? Please name one line ID."))
    try:
        scope=ar.describe(s,resolved,inherited=bool(last and resolved!=q))
    except ValueError as exc:
        return local(reject(str(exc)),resolved)
    ranged=series(s,resolved,scope)
    if ranged is not None:
        return local(ranged,resolved,replace(scope,group="month",periods=tuple(ar.bounds(ranged))))
    if re.search(r"\b(?:side by side|both|alongside|together|plus|as well as)\b",resolved) or (
            len(scope.metrics)>1 and "accepted" in scope.metrics and " and " in resolved):

        multi=ar.paired_metrics(s,resolved,scope)
        if multi is not None:
            return local(multi,resolved,replace(scope,periods=tuple(ar.bounds(multi))))
    if re.search(r"\b(?:defect\w*|faulty)\b",resolved) and re.search(r"\b(?:reject\w*|scrap)\b",resolved):
        return Turn(question,"",reject("Defects and rejections use different counts. Please choose one measure."))
    if re.search(r"\b(?:defect\w*|reject\w*)\b",resolved) and re.search(r"\b(?:downtime|unplanned minutes|lost minutes)\b",resolved):
        return Turn(question,"",reject("Select one measure per comparison."))
    if len(words(TIME,resolved))>1 and not re.search(PAIR,resolved):
        return Turn(question,"",reject("For a series ask for a monthly trend from August through November. To compare endpoints use August vs November."))
    if re.search(r"\b(?:compare|vs|against|versus)\b",resolved) and re.search(r"\b(?:this|last|previous) week\b",resolved) and len(words(TIME,resolved))>1:
        return Turn(question,"",reject("Compare two months, or ask about a single week."))
    if re.search(PAIR,resolved) and re.search(r"\b(?:from|through|until|before|after)\b",resolved):
        return Turn(question,"",reject("Use two explicit line IDs or month names, for example October vs November."))
    if re.search(PAIR,resolved) and not (len(set(words(LINE,resolved)))==2 or len(set(words(MONTH,resolved)))==2):
        return Turn(question,"",reject("Please specify two lines or two months to compare."))
    if re.search(r"\b(?:evening)\b",resolved) and re.search(r"\bday shift\b",resolved):
        return Turn(question,"",reject("Choose one shift or ask for a breakdown by shift."))
    if re.search(r"\b(?:pr|l|c|p|e|o|m|b|a|d)\d+\b",resolved) and not re.search(DOC,resolved):
        for prefix,table,col in (("pr","projects","project"),("l","lines","line"),("c","defect_categories","category"),
                                 ("o","owners","owner"),("m","milestones","milestone"),("a","actions","action"),
                                 ("b","batches","batch"),("e","equipment","equipment"),("p","products","product"),
                                 ("d","deviations","deviation")):
            for ident in set(words(r"\b"+prefix+r"\d+\b",resolved)):
                if not s._rows(f"SELECT 1 FROM {table} WHERE {col}_id=?", (ident.upper(),)):
                    return Turn(question,"",reject("That identifier is absent from the snapshot."))
    mode="Offline · deterministic"
    original=resolved
    proposed=None
    # A model cannot choose an arbitrary KPI for a broad performance question.
    # An explicit measure or verified contextual follow-up is still eligible.
    local_answer=(compare(s,original) or ask(s,original) if not re.search(DOC,original) else from_docs(s,original)) if live and not reason and session is not None else None
    broad=local_answer is not None and (local_answer.intent in BAD and bool(re.search(
        r"\b(?:performance|how (?:are|were) we doing|how (?:is|was) (?:it|everything) going|how did we do)\b", original)))
    if live and not reason and session is not None:
        try:
            fn,view,group,register=plan(question,topic(last.answer) if last else None,session,resolved=original,**({"send":send} if send else {}))
            if fn=="unsupported":
                if local_answer.intent not in BAD:
                    raise ValueError("conflicting abstention")
                return Turn(question,"",reject(),mode="Live AI · unsupported")
            if broad:
                raise ValueError("ambiguous request")
            if fn=="existing" and (not last or view!="default" or group!="default" or register!="default"):
                raise ValueError("invalid contextual selection")
            proposed=fn
            if fn=="documents":
                if not re.search(DOC,resolved) and ask(s,resolved).intent not in BAD:
                    raise ValueError("conflicting source")
                resolved+=" document"
            elif fn!="existing":
                local=ask(s,resolved)
                if local.intent=="clarify":
                    resolved+=" "+FUNCTIONS[fn]
                elif topic(local)!=fn:
                    raise ValueError("conflicting topic")
                # Trend and monthly are equivalent in the existing local parser.
                view_present=VIEWS[view] in resolved or view=="trend" and monthly_group_requested(resolved)
                if view!="default" and re.search(r"\b(monthly|trend|highest|lowest|overdue|open|completed|active|priority)\b",resolved) and not view_present:
                    raise ValueError("conflicting filter")
                if local.intent not in BAD and view!="default" and not view_present:
                    cues={"highest":"largest|most|worst|maximum|led|leader|top|greatest|biggest",
                          "lowest":"least|smallest|minimum|best|fewest",
                          "trend":"mov|chang|evolv|trend|over time|by month|fluctuat|improv|deteriorat",
                          "overdue":"late|past|missed|delay|slip|behind",
                          "priority":"review|attention|urgent|priorit|watch|focus|risk|chase|flag",
                          "open":"pending|outstanding|unfinished|remain|left|incomplete|still",
                          "completed":"finished|closed|done|resolved"}
                    if not re.search(cues[view],resolved):
                        raise ValueError("unsolicited filter")
                if not view_present:
                    resolved+=" "+VIEWS[view]
            if group!="default":
                cues={"shift":"shift|crew","equipment":"equipment|machine|asset|station"}
                requested=monthly_group_requested(original) if group=="month" else re.search(cues[group],original)
                if not requested or group=="shift" and scope.shift or group=="equipment" and scope.equipment:
                    raise ValueError("unsupported grouping")
                resolved+=" "+{"shift":"by shift","equipment":"by equipment","month":"by month"}[group]
            if register!="default":
                cues={"corrective":r"\b(corrective|deviation|capa|d\d+)\b","engineering":r"\b(engineering|project|pr\d+)\b"}
                if not re.search(cues[register],original) or any(re.search(pat,original) for r,pat in cues.items() if r!=register):
                    raise ValueError("unsupported action type")
                resolved+=" "+register
            mode="Live AI · intent selection · local evidence"
        except Exception as exc:
            if session.get("_diagnostics"):
                codes={"configuration","restricted","declined","invalid selection","invalid view","invalid grouping",
                       "invalid register","conflicting abstention","ambiguous request","invalid contextual selection",
                       "conflicting source","conflicting topic","conflicting filter","unsolicited filter",
                       "unsupported grouping","unsupported action type"}
                session["selection_diagnostic"]=str(exc) if type(exc) is ValueError and str(exc) in codes else "request_or_parse_failure"
            resolved=original
            proposed=None
            mode="Offline fallback · live selection unavailable or invalid"
    def execute(text):
        if re.search(DOC,text):
            return from_docs(s,text)
        return compare(s,text) or ask(s,text)
    answer=execute(resolved)
    if proposed and (proposed=="existing" and (not last or topic(last.answer)!=topic(answer)) or
                     proposed!="existing" and topic(answer)!=proposed):
        resolved=original
        answer=execute(resolved)
        mode="Offline fallback · unsupported model selection"
        if session is not None and session.get("_diagnostics"):
            session["selection_diagnostic"]="executed_topic_mismatch"
    if answer.intent in ("actions","deviations") and (scope.lines and scope.inherited or scope.category):
        dimensions=list(scope.lines)
        if scope.category:
            dimensions.append(scope.category+" "+s.lookup("category")[scope.category])
            if answer.intent=="actions":
                answer.source+=" · deviations by category"
        answer.scope=", ".join(dimensions)+" · status at cutoff only"
    interpretation,followup=explain(answer)
    # A single-line rate can be compared with the disjoint production on all other lines.
    if (answer.intent=="production" and answer.metric in ("defect_rate","rejection_rate")
            and re.fullmatch(LINE,answer.scope,re.I) and len(answer.rows)==1):
        start,end=map(date.fromisoformat,answer.period.split(" to "))
        others=[row for row in s.operations(start,end,"line") if row["segment"]!=answer.scope]
        denominator=sum(r["produced"] for r in others)
        if denominator:
            field="defective" if answer.metric=="defect_rate" else "rejected"
            numerator=sum(r[field] for r in others)
            delta=100*(answer.value-numerator/denominator)
            if abs(delta)>=0.0005:
                direction="above" if delta>0 else "below"
                answer.summary+=f" {answer.scope} was {abs(delta):.3f} percentage points {direction} the other lines combined ({numerator:,} of {denominator:,})."
                interpretation=("The gap helps prioritise a comparison of operating conditions. "
                                "It does not establish a cause or demonstrate a statistically significant difference.")
                answer.source+=" · benchmark excludes "+answer.scope
    if resolved!=original:
        scope=ar.describe(s,resolved,inherited=scope.inherited)
    scope=replace(scope,periods=tuple(ar.bounds(answer)),metrics=(answer.metric,) if answer.metric else scope.metrics)
    return Turn(question,resolved,answer,interpretation,followup,mode,scope)
