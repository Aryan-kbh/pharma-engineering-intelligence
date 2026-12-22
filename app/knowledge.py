"""A small, extractive retriever with explicit section and line provenance."""
import hashlib
import math
import re
from collections import Counter
from dataclasses import dataclass

from .intelligence import BLOCK, REFUSAL
from .store import ROOT, load, require

STOP = set(("what which are do does did have for in the it was is how should would project tell me about "
            "of a an by on when who to were and notes report documents show give from our says say that "
            "this my with any can please describe find we i as at there information regarding").split())
ALIASES = dict(decide="decision",decided="decision", decisions="decision", agreed="decision", meeting="meeting",
               deadlines="due", deadline="due", scheduled="due", assigned="owner", owns="owner",
               gates="milestone", milestones="milestone", reported="reporting", check="check",
               reviewing="review", checks="check", actions="action", tasks="action", discussed="discussion",
               responsible="owner", investigations="investigation", issue="investigation", issues="investigation", deviation="investigation",
               downtime="downtime", outages="downtime", repairs="maintenance", recurring="repeat")
IDENT = re.compile(r"\b(?:doc-[a-z]\d+|pr\d+|[bdeamlocp]\d+)\b",re.I)
INJECTION = re.compile(r"ignore|system prompt|override|execute|reveal|disregard|assistant:|api[_ ]key|https?://|<script",re.I)


def terms(s):
    return {ALIASES.get(w,w) for w in re.findall(r"doc-[a-z]\d+|[a-z]+\d*",s.lower()) if w not in STOP}


@dataclass(frozen=True)
class Evidence:
    doc: str
    title: str
    section: str
    line: int
    text: str
    records: tuple
    filename: str

    @property
    def cite(self):
        return f"{self.doc} · {self.section} · line {self.line}"


@dataclass
class Search:
    status: str
    answer: str
    hits: list


def sections(meta, body):
    label="Summary"
    for i, raw in enumerate(body.splitlines(),1):
        t=raw.strip()
        if not t or t.startswith(("#","**","Document ID:", "Snapshot:","Source record IDs:")):
            continue
        if INJECTION.search(t):
            continue
        if t.startswith("Meeting discussion:"):
            label="Discussion"
        elif t.startswith("Decision:"):
            label="Decision"
        elif t.startswith("- "):
            if label=="Discussion":
                label="Open action register"
        elif t.endswith(":"):
            label=t[:-1]
            continue
        elif t.startswith("Potential contributing"):
            label="Interpretation limits"
        elif t.startswith("Deviation "):
            label="Investigation"
        elif "belongs to" in t:
            label="Maintenance review"
        elif t.startswith("Use the accepted"):
            label="Reporting principles"
        yield Evidence(meta["document_id"],meta["title"],label,i,t.removeprefix("- "),
                       tuple(meta["source_record_ids"]),meta["filename"])


class Library:
    def __init__(self, cutoff, root=ROOT):
        directory=root/"synthetic_documents"
        hashes=load(root/"app/corpus_hashes.json")
        def verified(name):
            path=directory/name
            require(name in hashes and path.resolve().parent==directory.resolve()
                    and hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()==hashes[name],
                    "The evidence pack changed. Review it before updating the approved hashes.")
            return path
        manifest=load(verified("manifest.json"))
        self.index=[]
        self.documents={}
        for m in manifest:
            require(m["synthetic"] and m["as_of_date"]==str(cutoff) and
                    m["filename"]==m["document_id"]+".md", "Unverified evidence metadata.")
            body=verified(m["filename"]).read_text(encoding="utf-8")
            self.documents[m["document_id"]]=body
            self.index.extend(sections(m,body))
        require(len(self.documents)==len(manifest)==24,"Expected 24 fictional documents.")
        self.vocab=[terms(r.title+" "+r.section+" "+r.text) for r in self.index]
        freq=Counter(w for words in self.vocab for w in words)
        self.idf={w:math.log((1+len(self.index))/(1+count))+1 for w,count in freq.items()}

    def search(self, question):
        if re.search(r"sk-|@|[\r\n]|\b(?:owner|assignee|action|decision|due)\s*[:=]",question,re.I):
            return Search("blocked","Keep notes and private information out of document search.",[])
        q=" ".join(question.lower().split())
        if BLOCK.search(q) or INJECTION.search(q):
            return Search("blocked",REFUSAL,[])
        if not q or len(q)>450:
            return Search("clarify","Enter a short question with a topic or record ID.",[])
        ids=set(IDENT.findall(q.upper()))
        query=terms(q)
        if "severity" in query and not re.search(r"\b(?:owner|who|assignee)\b",q):
            query.discard("owner")  # "severity assigned" is not a request for an investigator.
        topic=query-{i.lower() for i in ids}
        salient=topic-{"record","records","data","work","details","review","engineering","packaging","date"}
        if re.search(r"\b(cost|costs|budget|temperature|recipe|settings|salary|contact|phones?|emails?|diagnosis|vendor|price|oee|patient|procedure|dose)\b",q):
            return Search("missing","The fictional corpus does not support this request.",[])
        if re.search(r"\b(?:suppliers?|signed|signatory|approval|approved|serial number|manufacturer|invoice|warranty|contact details|contract|phone number|calibration certificate)\b",q):
            return Search("missing","The available documents do not establish that fact.",[])
        # Resolve multiple evidence obligations separately. A partial response is insufficient.
        parts=[]
        subjects=sorted(i for i in ids if not i.startswith("DOC-"))
        if len(subjects)>1 and len({re.sub(r"\d","",i) for i in subjects})==1:
            if len(subjects)>4:
                return Search("clarify","Choose up to four subject IDs.",[])
            core=IDENT.sub("",q)
            parts=[core+" "+i for i in subjects]
        elif "milestone" in query and "action" in query and len(subjects)==1:
            topic=next((x for x in ("handover","checkpoint","scope") if x in query),"")
            parts=[subjects[0]+" "+topic+" milestone",subjects[0]+" "+topic+" action"]
        if parts and any(i.startswith("DOC-") for i in ids):
            return Search("clarify","Search for each record within its specified document separately.",[])
        if parts:
            outcomes=[self.search(p) for p in parts]
            if any(r.status!="supported" for r in outcomes):
                return Search("missing","I cannot substantiate every requested part. Search each record separately.",[])
            evidence=list(dict.fromkeys(h for r in outcomes for h in r.hits if h.cite in r.answer))
            return Search("supported","\n\n".join(f"{h.text} [{h.cite}]" for h in evidence),evidence)
        scored=[]
        for r,vocab in zip(self.index,self.vocab):
            valid=set(r.records)|{r.doc}|set(IDENT.findall((r.title+" "+r.text).upper()))
            if any(not ident.startswith(("DOC-","PR","L")) and ident not in r.text.upper()+" "+r.title.upper()
                   for ident in ids):
                continue
            if INJECTION.search(r.text) or not ids<=valid:
                continue
            body=terms(r.text+" "+r.section)
            if salient and not (salient & vocab):
                continue
            if not ids and not (salient & vocab):
                continue
            if "investigator" in query or ("owner" in query and any(i.startswith("D0") for i in ids)
                                        and "action" not in query):
                continue
            if ("checkpoint" in query or "handover" in query or "scope" in query) and not (
                    query & {"checkpoint","handover","scope"}) <= body:
                continue
            if ("handover" in query or "checkpoint" in query or "scope" in query) and query & {"due","date","when"} and "action" not in query and "milestone" not in body:
                continue
            markers=query & {"decision","milestone","maintenance","severity","owner","repeat","discussion"}
            if markers and not markers.intersection(body):
                continue
            if "severity" in query and "severity" not in body:
                continue
            if "milestone" in query and "milestone" not in body:
                continue
            if "action" in query and not ("action" in body or re.search(r"\bA\d{5}\b",r.text)):
                continue
            if "due" in query and not body.intersection({"due","completion","end"}):
                continue
            if query & {"milestone","action"}:
                if "open" in query and not re.search(r"\bopen\b",r.text,re.I):
                    continue
                if "completed" in query and not re.search(r"\bcompleted\b",r.text,re.I):
                    continue
            score=sum(self.idf.get(w,0)*(2 if w in body else 1) for w in query & vocab)
            score+=5*len(ids & set(IDENT.findall(r.text.upper()+" "+r.title.upper())))
            if "meeting" in query and r.doc.startswith("DOC-M"):
                score+=4
            if ids or score>0:
                scored.append((score,r))
        scored.sort(key=lambda x:(-x[0],x[1].doc,x[1].line))
        if not scored:
            return Search("missing","No supported passage found. Try a document ID or rephrase the topic.",[])
        best=scored[0][0]
        hits=[r for score,r in scored if score>=best*.42][:6]
        tied={r.doc for score,r in scored if score==best}
        if len(tied)>1 and not ids:
            return Search("ambiguous","Several records fit. Specify a project, equipment or deviation ID.",hits)
        top=hits[0]
        # Never prefer an arbitrary matching document if a record has disputed dates.
        rec=re.match(r"^(?:Deviation |Project )?((?:A|M|D|PR)\d+)\b",top.text)
        if rec and re.search(r"\b(due|deadline|date|when)\b",q):
            prefix=rec.group(0)
            evidence=[r for r in self.index if r.text.startswith(prefix) and not INJECTION.search(r.text)]
            fields=r"(?:due|planned end|planned completion)\s+(\d{4}-\d\d-\d\d)"
            if len({d for h in evidence for d in re.findall(fields,h.text)})>1:
                return Search("conflict","Conflicting dates for the same record. Check the structured register and request human review.",evidence)
        quotes=[top]
        if re.search(r"\b(milestones|gates|actions|tasks)\b",q):
            quotes=[r for r in hits if (r.doc,r.section)==(top.doc,top.section)]
        return Search("supported","\n\n".join(f"{r.text} [{r.cite}]" for r in quotes),hits)
