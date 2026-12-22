"""Conservative note extraction. Line citations survive editing and export."""
import csv
import io
import re
from datetime import date

from .knowledge import INJECTION

UNKNOWN="Unspecified"
MAX_BYTES=64000
OWNER=re.compile(r"\b(?:assigned to\s*[:=]?\s*|(?:owner|assignee)\s*[:=]\s*|(?:owner|assignee)\s+(?=O\d{2}\b))([^;,|().]+?)(?=\s+(?:due|deadline|by|status)\b|[,;|().]|$)",re.I)
DATE=r"(?:\d{4}-\d\d-\d\d|\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?|\d{1,2}\s+[a-z]{3,9}(?:\s+\d{4})?|(?:next\s+)?(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|week)|tomorrow|today|eow|tbd)"
DUE=re.compile(r"\b(?:due(?: date)?|deadline|by)\s*[:=]?\s*(?:on\s+)?("+DATE+r")\b",re.I)
PREFIX=re.compile(r"^(?:(A\d{5})|action(?: item)?|task|to[- ]?do|follow[- ]?up)\s*[:\-]\s*",re.I)
ASSIGN=re.compile(r"^([A-Z][\w'-]*(?:\s+[A-Z][\w'-]*){0,2})\s+(?:will|shall|must)\s+(.+)$")
ASSIGN_ID=re.compile(r"^(O\d{2}|Engineer [A-Z])\s+to\s+(.+)$")
FIELDS=("record","task","owner","deadline","source_line","source_text","review")


def known(value):
    return value.strip() if value and value.strip().lower() not in {
        "tbd","unknown","unspecified","not assigned","none","unassigned","pending","?","n/a"} else UNKNOWN


def decode_notes(data):
    if len(data)>MAX_BYTES:
        raise ValueError("Use a UTF-8 text or Markdown file under 64 KB.")
    try:
        text=data.decode("utf-8-sig")
    except UnicodeError:
        raise ValueError("Save the notes as UTF-8 plain text.") from None
    if "\x00" in text:
        raise ValueError("Binary files are not supported.")
    return text


def extract(notes):
    if not notes.strip() or len(notes.encode("utf-8"))>MAX_BYTES:
        raise ValueError("Provide non-empty synthetic notes up to 64 KB.")
    result={k:[] for k in ("discussion","decisions","actions","questions","dependencies","issues","warnings")}
    section=None
    for line_no,raw in enumerate(notes.splitlines(),1):
        t=re.sub(r"^(?:[-*#•]+\s*|\d+[.)]\s+)","",raw.strip()).strip()
        if not t or t.startswith(("Document ID:","Snapshot:","Source record IDs:","FICTIONAL","Engineering coordination meeting:")):
            continue
        citation=f"L{line_no} · {t}"
        if len(t)>1500 or INJECTION.search(t) or re.search(r"\b(?:approve|release|certify|sign off|authorise|authorize)\b",t,re.I):
            result["warnings"].append(f"L{line_no} · Held for human review. See original notes.")
            continue
        header=t.lower().rstrip(":")
        if header in ("dependencies","issues","unresolved issues","blockers"):
            section="dependencies" if header=="dependencies" else "issues"
            continue
        if re.match(r"^(?:dependenc(?:y|ies)|depends on|prerequisite|blocked by|waiting for)\b",t,re.I):
            result["dependencies"].append(citation)
            continue
        if re.match(r"^(?:unresolved issue|open issue|issue|blocker|risk)\s*[:\-]",t,re.I):
            result["issues"].append(citation)
            continue
        if header in ("actions","tasks","action items","follow-ups","decisions","discussion","open questions","unresolved questions"):
            section="actions" if header in ("actions","tasks","action items","follow-ups") else "questions" if "questions" in header else header
            continue
        if re.match(r"^(?:open |unresolved )?(?:question|unknown|pending issue)\s*:",t,re.I) or t.endswith("?"):
            result["questions"].append(citation)
            continue
        if re.match(r"^(?:no decision|decision pending|decision deferred|no agreement)\b",t,re.I):
            result["warnings"].append(f"L{line_no} · No confirmed decision.")
            section=None
            continue
        if re.match(r"^(?:decision|agreed|decided|we agreed|we decided)\b",t,re.I):
            if re.search(r":\s*(?:none|tbd|unspecified|pending)?\.?$",t,re.I):
                result["warnings"].append(f"L{line_no} · No confirmed decision.")
            else:
                result["decisions"].append(citation)
            section=None
            continue
        if re.match(r"^(?:meeting discussion|discussion|topic|notes?|project PR\d+)\b",t,re.I):
            result["discussion"].append(citation)
            section=None
            continue
        if not PREFIX.match(t) and re.search(r"\b(?:might|maybe|could|may be|possibly|tentative)\b",t,re.I):
            result["warnings"].append(f"L{line_no} · Tentative statement. Verify before assigning work.")
            result["discussion"].append(citation)
            continue
        if re.match(r"^(?:owner|assigned to|due|deadline)\b",t,re.I) and result["actions"]:
            prev=result["actions"][-1]
            if prev["source_line"].split("-")[-1]==str(line_no-1):
                match=OWNER.search(t)
                deadline=DUE.search(t)
                if match and prev["owner"]==UNKNOWN:
                    prev["owner"]=known(match[1])
                if deadline and prev["deadline"]==UNKNOWN:
                    prev["deadline"]=known(deadline[1])
                prev["source_line"]=prev["source_line"].split("-")[0]+"-"+str(line_no)
                prev["source_text"]+=" | "+t
                continue
        prefix=PREFIX.match(t)
        task=t[prefix.end():] if prefix else t
        assign=ASSIGN.match(task) or ASSIGN_ID.match(task)
        if not (prefix or assign or section=="actions" or OWNER.search(task)):
            result[section or "discussion"].append(citation)
            continue
        who=OWNER.search(task)
        due=DUE.search(task)
        owner=known(who[1] if who else assign[1] if assign else None)
        deadline=known(due[1] if due else None)
        task=assign[2] if assign else task
        marker=OWNER.search(task)
        if marker:
            task=task[:marker.start()]
        task=re.split(r"[;|,]\s*(?:due(?: date)?|deadline|status)\b",task,1,flags=re.I)[0]
        task=DUE.sub("",task).strip(" .;,|()")
        if not task:
            result["warnings"].append(f"L{line_no} · Missing task description.")
            continue
        result["actions"].append(dict(record=prefix[1] if prefix and prefix[1] else UNKNOWN,
            task=task,owner=owner,deadline=deadline,source_line=str(line_no),source_text=t,review="Pending"))
    for a in result["actions"]:
        source=a["source_text"]
        owners={m[1].strip().lower() for m in OWNER.finditer(source)}
        deadlines={m[1].strip().lower() for m in DUE.finditer(source)}
        explicit=ASSIGN.match(PREFIX.sub("",source)) or ASSIGN_ID.match(PREFIX.sub("",source))
        if explicit:
            owners.add(explicit[1].lower())
        if len(owners)>1 or re.search(r"\b(?:maybe|possibly|could|might|tentative|proposed|likely|either|or|tbc)\b|\?",a["owner"],re.I):
            a["owner"]=UNKNOWN
            result["warnings"].append("L"+a["source_line"]+" · Conflicting or tentative assignment. Verify the owner.")
        if len(deadlines)>1 or re.search(r"\b(?:due|deadline|by)\b.*(?:\bor\b|\bpossibly\b|\bmaybe\b).*\d{4}-\d\d-\d\d",source,re.I):
            a["deadline"]=UNKNOWN
            result["warnings"].append("L"+a["source_line"]+" · Multiple deadlines. Verify the source.")
        deadline=a["deadline"]
        if deadline!=UNKNOWN:
            try:
                date.fromisoformat(deadline)
            except ValueError:
                result["warnings"].append("L"+a["source_line"]+" · Confirm the date as written: "+deadline)
        if UNKNOWN in (a["owner"],a["deadline"]):
            result["warnings"].append("L"+a["source_line"]+" · Owner or deadline unspecified.")
    if not result["decisions"]:
        result["decisions"].append(UNKNOWN)
    return result


def export_actions(rows):
    out=io.StringIO(newline="")
    writer=csv.writer(out,quoting=csv.QUOTE_ALL)
    writer.writerow(("context",)+FIELDS)
    for row in rows:
        def safe(val):
            text=str(val or UNKNOWN)
            return "'"+text if text.lstrip().startswith(("=","+","-","@")) else text
        writer.writerow(["Synthetic draft for human review"]+[safe(row.get(k)) for k in FIELDS])
    return out.getvalue().encode("utf-8-sig")
