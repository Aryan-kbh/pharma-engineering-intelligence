"""Resolve a date to its owning register. Notes and document excerpts are evidence only."""
import re
from datetime import date
from .intelligence import Answer,reject

ID=re.compile(r"(?<!doc-)\b(?:pr|a|d|m)\d+\b",re.I)
DATE=re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
TABLES={
    "P":("projects","project_id","planned_end","actual_end","Project target"),
    "M":("milestones","milestone_id","due_date","completion_date","Milestone"),
    "A":("actions","action_id","due_date","completion_date","Action"),
    "D":("deviations","deviation_id","due_date","resolved_date","Investigation"),
}
WHEN=re.compile(r"\b(due|deadlines?|dates?|target|finish(?:ed)?|planned end|planned completion|when|scheduled|actual(?:ly)?|by when|as planned|on time|timely)\b")
REFER=re.compile(r"\b(it|its|this|that|same|their|they|and|what about|how about)\b")
NAMED={"Handover":r"handover|hand[- ]?off|hand[- ]over","Review checkpoint":r"review checkpoint|checkpoint","Scope agreed":r"scope agreed|scope agreement|scope milestone"}


def lookup(s,ident):
    table,key,due,done,label=TABLES[ident[0]]
    rows=s._rows(f"SELECT * FROM {table} WHERE {key}=?",(ident,))
    if len(rows)!=1:
        return None
    r=rows[0]
    if table=="actions":
        label=r["action_type"]+" action"
    if table=="milestones":
        label+=" · "+r["milestone_name"]
    return dict(register=table,record=ident,kind=label,due=r[due],actual=r[done],status=r["status"],
                owner=r.get("owner_id"),project=r.get("project_id"),deviation=r.get("deviation_id"))


def check_excerpts(s,hits):
    """Match only dates attached to a record on the same quoted line."""
    flags=[]
    for h in hits:
        for i in ID.findall(h.text):
            ident=i.upper()
            # A project reference in a task is a parent, never a project target.
            if ident.startswith("PR") and not h.text.startswith("Project "+ident):
                continue
            field={"P":"planned (?:end|completion)","A":"due","M":"due","D":"review due"}[ident[0]]
            if ident.startswith("D") and not h.text.startswith("Deviation "):
                continue
            if ident.startswith(("A","M")) and not h.text.startswith(ident):
                continue
            match=re.search(r"\b"+field+r"\s*[:=]?\s*(\d{4}-\d\d-\d\d)",h.text,re.I)
            if match:
                ref=lookup(s,ident)
                if ref and ref["due"]!=match[1]:
                    flags.append(f"Conflict for {ident}. {h.cite} gives {match[1]}. "
                                 f"The {ref['register']} register gives {ref['due']}. Request human review.")
    return flags


def resolve(s,q,last):
    if not WHEN.search(re.sub(r"\bpast due\b","",q)):
        return None
    ids=list(dict.fromkeys(i.upper() for i in ID.findall(q)))
    if not ids and not re.search(r"\b(milestone|project|checkpoint|task|handover|action|investigation|deadline)\b",q) and not REFER.search(q):
        return None
    if not ids and last and (REFER.search(q) or re.search(r"\bthe (?:linked )?(?:deviation|project|action|investigation)\b",q)):
        if last.answer.intent=="deadline":
            previous=last.answer.rows[0]
            ids=[r["record"] for r in last.answer.rows]
            if len(ids)==1 and previous.get("deviation") and re.search(r"\b(deviation|investigation)\b",q):
                ids=[previous["deviation"]]
            elif len(ids)==1 and previous.get("project") and re.search(r"\b(?:project|handover|milestone|checkpoint)\b",q):
                ids=[previous["project"]]
            if len(ids)>1:
                return reject("Several deadlines were shown. Choose one record ID.")
        elif last.answer.intent in ("projects","actions","milestones","deviations","documents"):
            field={"actions":"action_id","milestones":"milestone_id","deviations":"deviation_id"}.get(last.answer.intent)
            if field and len(last.answer.rows)==1:
                ids=[last.answer.rows[0][field]]
            elif field:
                return reject("Choose the record ID whose date you want to inspect.")
            else:
                ids=list(dict.fromkeys(i.upper() for i in ID.findall(last.resolved)))
    if not ids:
        if "doc-" in q:
            return None
        if re.search(r"\b(deadline|meeting task|this task|its due date)\b",q):
            return reject("Which register and record ID? Meeting drafts cannot establish a registered deadline.")
        return None
    if any(v.startswith(("L","E","B","C","O")) for v in re.findall(r"\b(?:L|E|B|C|O)\d+\b",q.upper())):
        return reject("Verify one register deadline without extra batch, asset or owner filters.")
    if len(ids)>4:
        return reject("Choose up to four linked record IDs for a deadline review.")
    if re.search(r"\b(last|previous|prior|next|this) (?:month|week|quarter)|\b(?:in|during|as of) (?:20\d\d|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)",q):
        return reject("Registered dates are available at the snapshot only. Remove the historical status filter.")
    projects=[i for i in ids if i.startswith("PR")]
    children=[i for i in ids if not i.startswith("PR")]
    names=[name for name,pattern in NAMED.items() if re.search(pattern,q)]
    joined=bool(re.search(r"\b(?:and|plus|alongside|also|as well as|both|versus|vs|with)\b|[&;]",q))
    target=bool(re.search(r"\b(?:target|planned end|project end|planned completion)\b",q))
    issues=[]
    # Distinguish a parent used as a filter from a parent requested as a result.
    action=False
    if len(projects)==1 and not children:
        p=projects[0]
        action=bool(re.search(r"\b(?:tasks?|actions?|evidence)\b",q))
        if names and not action:
            rows=s.milestones(p)
            ids=[r["milestone_id"] for r in rows if r["milestone_name"] in names]
            if len(ids)!=len(names):
                return reject("No unique matching milestone in the project register.")
            if target and joined:
                ids.insert(0,p)
        elif action:
            candidates=s.actions(project=p,state="all")
            if "handover" in q:
                candidates=[r for r in candidates if "handover" in r["description"].lower()]
            if len(candidates)!=1:
                return reject("Specify the engineering action ID. Project targets and task deadlines are separate.")
            ids=[candidates[0]["action_id"]]
        elif re.search(r"\b(?:deadline|due|milestone)\b",q) and not re.search(r"end|finish|target|planned completion",q):
            return reject("Do you mean the project target, a named milestone or an action deadline?")
    if len(ids)==1 and ids[0].startswith("D") and re.search(r"\b(?:corrective|action)\b",q):
        linked=s.actions(deviation=ids[0],state="all")
        if len(linked)!=1:
            return reject("Provide the linked corrective action ID.")
        ids=([ids[0]] if "investigation" in q or joined else [])+[linked[0]["action_id"]]
    records=[lookup(s,i) for i in ids]
    if not all(records):
        missing=[ident for ident,row in zip(ids,records) if not row]
        present=[row for row in records if row]
        if not present or not joined or projects or names:
            return reject("Missing record "+", ".join(missing)+". Verify the ID and register before comparing.")
        issues.append("No registered date found for "+", ".join(missing)+". Verify the ID.")
        records=present
    parents={r["project"] for r in records if r["project"]}
    if children and len(projects)==1 and any(r["project"]!=projects[0] for r in records):
        return reject("The records do not share that project. Verify the link.")
    if (children or (len(projects)==1 and action and joined)) and (names or target or "milestone" in q):
        if len(parents)>1:
            return reject("Which project owns the requested milestone or target? Provide a project ID.")
        if parents:
            project=next(iter(parents))
            if target and joined and project not in ids:
                records.append(lookup(s,project))
            for name in names:
                linked=[m["milestone_id"] for m in s.milestones(project) if m["milestone_name"]==name]
                if len(linked)!=1:
                    issues.append(f"No unique {name} gate for {project}. Supply the milestone ID.")
                elif linked[0] not in ids:
                    if not joined and any(r["register"]=="milestones" for r in records):
                        return reject("The milestone name differs from that ID. Verify the record.")
                    if not joined:
                        records=[]
                    records.append(lookup(s,linked[0]))
            if not names and "milestone" in q and not any(r["register"]=="milestones" for r in records):
                issues.append("Which milestone? Supply the milestone ID or name.")
        else:
            issues.append("No registered project link for the requested milestone or target. Provide the project ID.")
    if joined and len(ids)==1 and ids[0].startswith("A") and re.search(r"\b(?:deviation|investigation)\b",q):
        dev=records[0].get("deviation")
        if dev:
            records.append(lookup(s,dev))
        else:
            issues.append("No linked investigation. Provide a deviation ID.")
    owner=bool(re.search(r"\b(?:owner|assignee|who|responsible)\b",q))
    if joined and re.search(r"\b(?:budget\w*|cost\w*|price\w*|revenue|salary)\b",q):
        issues.append("Financial information is unavailable in the engineering registers.")
    if joined and len(records)==1 and not issues and len(ids)==1 and not owner and not re.search(
            r"\b(?:actual|completed|completion|status|on time|finished|document|notes|minutes|doc-)\b",q):
        issues.append("Only one registered date was identified. Specify the other record ID or named milestone.")
    if joined and len(records)>1 and not issues:
        for part in re.split(r"\s+(?:and|plus|alongside|as well as)\s+|[&;]",q)[1:]:
            if not (ID.search(part) or any(re.search(pat,part) for pat in NAMED.values()) or re.search(
                    r"\b(?:owner|assignee|who|target|planned end|project end|planned completion|completion|status|completed|actual|investigation|deviation|corrective action|engineering action|action|task|document|notes|minutes|doc-)\b",part)):
                issues.append("Additional request not verified: "+part.strip()[:95]+". Please specify a record and field.")
    if len(records)>4:
        return reject("Choose up to four linked records for one deadline review.")
    if len(ids)==1:
        r=lookup(s,ids[0])
        if (len(records)==1 and not issues and r["register"]=="actions" and re.search(r"\b(?:milestone|project target|investigation deadline)\b",q)):
            return reject("That ID belongs to an action. Supply the related milestone, project or deviation ID.")
        if (("corrective" in q and r["kind"]=="Engineering action") or
                ("engineering action" in q and r["kind"]=="Corrective action")):
            return reject("That action belongs to a different register. Check its ID and action type.")
    if len({r["project"] for r in records if r["project"]})>1 and projects and children:
        return reject("Those records do not share the named project. Check the link before comparing.")
    if any(i.startswith("D") for i in ids) and any(i.startswith("A") for i in ids):
        if len({r["deviation"] for r in records})!=1:
            return reject("The action is not linked to that deviation. Verify both IDs.")
    if children and len(projects)==1 and not target and not re.search(r"\b(?:compare|contrast|versus|vs|both|target|planned end)\b",q):
        records=[r for r in records if r["register"]!="projects"]
    lines=[]
    for r in records:
        actual=r["actual"]
        phrase=f"{r['record']} · {r['kind']} · {r['status']}. Registered date {r['due']}."
        if actual:
            delta=(date.fromisoformat(actual)-date.fromisoformat(r["due"])).days
            gap=f"{abs(delta)} days {'early' if delta<0 else 'late'}" if delta else "on the registered date"
            phrase+=f" Actual completion {actual} ({gap})."
        else:
            phrase+=" No completion recorded at cutoff."
        if owner:
            phrase+=f" Owner {r['owner'] or 'not recorded'}."
        if r["project"] and r["project"]!=r["record"]:
            phrase+=f" Project {r['project']}."
        lines.append(phrase)
    if issues:
        lines.append("Unresolved · "+" ".join(issues))
    claimed=DATE.findall(q)
    if len(records)==1 and not claimed:
        import calendar
        for num in range(1,13):
            name=calendar.month_name[num].lower()
            match=re.search(r"\b(?:(\d{1,2}) "+name+"|"+name+r" (\d{1,2}))(?:,? (20\d\d))?\b",q)
            if match:
                try:
                    claimed.append(str(date(int(match[3] or records[0]["due"][:4]),num,int(match[1] or match[2]))))
                except ValueError:
                    return reject("The supplied date is invalid. Check the original entry.")
    if claimed and len(records)==1 and any(d!=records[0]["due"] for d in claimed) and not re.search(r"actual|completed on|finished on",q):
        lines.append("The supplied date differs from the registered deadline. Review the original source with the owner.")
    if "doc-" in q or re.search(r"\b(?:document|notes|minutes|report says)\b",q):
        from .knowledge import Library
        explicit={doc.upper() for doc in re.findall(r"\bdoc-[a-z]\d+\b",q)}
        hits=[h for h in Library(s.cutoff).index if (not explicit or h.doc in explicit) and
              any(re.match(r"^(?:Project |Deviation )?"+re.escape(r["record"])+r"\b",h.text) for r in records)]
        for h in hits[:6]:
            if DATE.search(h.text):
                lines.append(f"{h.text} [{h.cite}]")
        lines.extend(check_excerpts(s,hits))
        if not hits:
            lines.append("The requested document evidence does not establish this record’s date. Use the register and verify the source with the owner.")
    return Answer("deadline","\n".join(lines),f"As of {s.cutoff}"," · ".join(dict.fromkeys(r["register"] for r in records)),records,len(records))
