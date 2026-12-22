"""Start with python -m streamlit run streamlit_app.py from this folder."""
import hashlib
import json
import sqlite3

import pandas as pd
import streamlit as st

from app.intelligence import pct
from app.conversation import respond, LIMIT
from app.planner import briefing
from app.knowledge import Library
from app.live import select_evidence, settings
from app.meetings import decode_notes, export_actions, extract
from app.report import build, render
from app.store import ROOT, snapshot

st.set_page_config(page_title="Engineering Assistant | PEI",layout="wide",initial_sidebar_state="collapsed")
from app.presentation import visual, finding, bars
st.html("<style>"+(ROOT/"app/theme.css").read_text(encoding="utf-8")+"</style>")

SECTIONS=["Engineering intelligence","Knowledge assistant","Meeting intelligence","Weekly reporting"]
PROMPTS=[
    "How did L01’s rejection rate evolve from August to November?",
    "When are A00131 and the related project handover due?",
    "Compare defect rates for L03 and L01 in May",
    "Which packaging line had the highest defect rate last month?",
    "Show monthly defect rates for L03","Which equipment had the most unplanned downtime?",
    "How many units were accepted last week?","Which engineering actions are overdue?",
    "Which corrective actions are overdue?","Which projects require immediate follow-up?",
    "Which milestones are overdue?","Which quality issues are recurring?","Departmental KPIs"]
DOCS=["When is handover due for PR010?","What was decided at the PR001 meeting?",
      "How should we review downtime on E11?","What is the severity of D0002?",
      "What should we check before reporting KPIs?"]


def metrics(values):
    for col,(label,value) in zip(st.columns(len(values)),values):
        col.metric(label,value)


def prompt(key,options,button):
    def pick():
        st.session_state[key]=st.session_state["pick_"+key]
        st.session_state["submitted_"+key]=st.session_state[key]
    st.selectbox("Try a suggested question",options,index=None,placeholder="Choose an example or type below",
                 key="pick_"+key,on_change=pick)
    st.session_state.setdefault(key,st.session_state.get("submitted_"+key,options[0]))
    with st.form(key+"_form",border=False):
        a,b=st.columns([5,1],vertical_alignment="bottom")
        q=a.text_input("Your question",key=key,max_chars=450)
        if b.form_submit_button(button,type="primary",width="stretch"):
            st.session_state["submitted_"+key]=q
    return st.session_state.get("submitted_"+key,options[0])


def frame(rows):
    if not rows:
        st.info("No matching records in this snapshot.")
        return
    data=pd.DataFrame(rows)
    for k in ("defect_rate","rejection_rate","previous_rate"):
        if k in data:
            data[k]=data[k].map(pct)
    if "change_pp" in data:
        data["change_pp"]=data["change_pp"].map(lambda x:f"{x:+.2f}")
    data.columns=[c.replace("_"," ").capitalize() for c in data.columns]
    st.dataframe(data,hide_index=True,width="stretch",height=min(390,40+36*len(rows)))


def show_turn(turn,latest):
    a=turn.answer
    with st.chat_message("user"):
        st.text(turn.question)
    with st.chat_message("assistant"):
        if a.intent in ("blocked","clarify"):
            st.caption(("Request declined" if a.intent=="blocked" else "Clarification needed")+" · "+turn.mode)
            (st.warning if latest else st.caption)(a.summary)
            return
        heading={"comparison":"Calculated comparison","contribution":"Calculated contributions",
                 "recap":"Verified review notes","documents":"Quoted evidence","deadline":"Registered dates"}.get(a.intent,"Verified observation")
        scope=a.scope
        if not scope and turn.request and a.intent in ("actions","deviations"):
            scope=", ".join(turn.request.lines)
        st.caption("  ·  ".join(filter(None,[heading,a.period if a.intent!="recap" else "",scope,turn.mode])))
        main,_,gap=a.summary.partition("Unresolved · ")
        if latest and a.intent not in ("recap","documents"):
            finding(main)
        else:
            st.text(main)
        if gap:
            if latest:
                st.warning("Unresolved request")
                st.text(gap)
            else:
                st.text("Unresolved · "+gap)
        if latest:
            visual(a)
            if a.intent in ("actions","deviations","projects","milestones") and a.rows:
                keys=[k for k in ("action_id","milestone_id","project_id","deviation_id","line_id","category_name",
                      "status","due_date","planned_end","owner_id","days_late") if any(r.get(k) is not None for r in a.rows)]
                frame([{k:r.get(k) for k in keys} for r in a.rows[:5]])
                if len(a.rows)>5:
                    st.caption(f"Showing 5 of {len(a.rows)}. Open the sources for all matching records.")
            if turn.interpretation:
                st.markdown("**Interpretation**  "+turn.interpretation)
            if turn.followup:
                st.markdown("**For review**  "+turn.followup)
        with st.expander(f"Inspect sources and records · {len(a.rows)}"):
            st.text(a.source)
            if a.intent=="compound":
                st.json(a.rows,expanded=False)
            elif latest:
                frame(a.rows)
            else:
                st.json(a.rows,expanded=False)
                st.text(turn.interpretation+" "+turn.followup)
            st.caption("Resolved question and applied filters")
            st.text(turn.resolved)
            if turn.request:
                st.json(turn.request.portable(),expanded=False)


def intelligence(s):
    k=s.kpis
    state=st.session_state
    history=state.setdefault("conversation",[])
    key,model,cap=settings()
    live=False
    def pick():
        state["queued"]=state["starter"]
    def reset():
        state["conversation"]=[]
        state["starter"]=None
        for field in ("queued","chat_brief","use_live","continue_with"):
            state.pop(field,None)
        state["chat_id"]=state.get("chat_id",0)+1
    overview=st.empty()
    if not history:
        with overview.container(),st.container(key="snapshot"):
            metrics([("Defect rate",pct(k["packaging_defect_rate"])),
                     ("Accepted units",f"{k['accepted_production_volume']:,}"),
                     ("Active projects",k["active_engineering_projects"]),("Overdue actions",k["overdue_actions"])])
    if key:
        usage=st.empty()
        live=st.toggle("Use OpenAI for my next questions and previous topic label",key="use_live")
        if live:
            st.caption("Only the current question and a topic label go to OpenAI for routing. Never paste notes, personal data or secrets. Numbers are calculated locally.")
    q=state.pop("queued",None)
    fresh=q is not None
    if not q:
        q=state.pop("continue_with",None)
    full=len(history)>=LIMIT
    with st.container(key="compose"):
        title,examples=st.columns([1.45,1],vertical_alignment="center")
        title.subheader("Engineering conversation")
        examples.selectbox("Start a topic",PROMPTS+["Compare defect rates for L02 and L03 in October",
                 "What did the team decide for PR010?"],index=None,key="starter",on_change=pick,
                 placeholder="Browse example questions",label_visibility="collapsed",disabled=full)
        with st.form("conversation_form",clear_on_submit=True,border=False):
            a,b=st.columns([6,1],vertical_alignment="bottom")
            msg=a.text_input("Ask a question or follow up",max_chars=450,label_visibility="collapsed",
                  placeholder="Ask a question or follow up",
                  disabled=full,key="question_"+str(state.get("chat_id",0)))
            if b.form_submit_button("Send",type="primary",width="stretch",disabled=full):
                q=msg
        if q is not None and not q.strip():
            st.info("Enter a question or choose an example.")
        if q and q.strip() and not full:
            overview.empty()
            state.pop("chat_brief",None)
            with st.spinner("Checking sources…"):
                history.append(respond(s,q,[] if fresh else history,live=live,session=state))
            if len(history)>=LIMIT:
                st.rerun()
        a,b=st.columns([6,1],vertical_alignment="center")
        mode="Live routing enabled" if live else "Offline · Local calculations"
        a.caption(f"{mode}  ·  {len(history)} / {LIMIT} questions  ·  Project and action status fixed at {s.cutoff:%d %b %Y}")
        b.button("Reset chat",on_click=reset,width="stretch",help="Clears the conversation and keeps the API counter.")
    def queue(message,context=False):
        state["continue_with" if context else "queued"]=message
    with st.container():
        if not history:
            left,right=st.columns(2)
            with left,st.container(key="overview"):
                rows=sorted(s.operations(s.start,s.cutoff,"line"),key=lambda r:-r["defect_rate"])
                bars(rows,"defect_rate","Weighted defect rate by line")
                st.caption(f"{s.start:%d %b} to {s.cutoff:%d %b %Y} · Defective units / produced units")
            with right,st.container(key="quick"):
                st.html('<div class="series">Start an investigation</div>')
                for message in [PROMPTS[2],PROMPTS[0],PROMPTS[1],"Which corrective actions are overdue?"]:
                    st.button(message,on_click=queue,args=(message,),width="stretch")
        else:
            if len(history)>1:
                with st.expander(f"Earlier conversation · {len(history)-1}"):
                    for t in history[:-1]:
                        show_turn(t,False)
            show_turn(history[-1],True)
            last=history[-1].answer
            if len(history)<LIMIT and last.intent not in ("blocked","clarify","recap"):
                question="Summarise the findings for an engineering review meeting."
                if last.intent=="comparison" and last.metric=="defect_rate" and all(str(r["segment"]).startswith("L") for r in last.rows):
                    question="Which categories contributed to the gap?"
                elif last.intent=="production" and last.metric and len(last.rows)==1:
                    question="Why does this matter?"
                st.button(question,on_click=queue,args=(question,True),key="follow_up")
            if live and history[-1].answer.rows and history[-1].answer.intent not in ("contribution","recap","deadline","scorecard_slice","compound"):
                st.caption("Optional live brief · sends verified synthetic statements only. One additional API call. The model arranges evidence and drafts a constrained review question.")
                if st.button("Draft a review brief with OpenAI",disabled=state.get("live_calls",0)>=cap):
                    with st.spinner("Checking the draft against verified evidence…"):
                        state["chat_brief"]=briefing(history[-1],state)
                if state.get("chat_brief"):
                    st.text(state["chat_brief"])
        if key:
            usage.caption(f"{model} · {state.get('live_calls',0)} of {cap} requests used. Only send fictional questions. Charges may apply.")
        if len(history)>=LIMIT:
            st.info("Conversation limit reached. Reset chat to continue.")


def knowledge(s):
    lib=Library(s.cutoff)
    left,right=st.columns([1.65,1])
    with left,st.container(border=True):
        st.subheader("Find evidence in 24 fictional documents")
        question=prompt("docs",DOCS,"Search")
        result=lib.search(question)
        from app.registers import check_excerpts
        for conflict in check_excerpts(s,result.hits):
            st.warning(conflict)
        if result.status=="supported":
            st.caption("OFFLINE  /  Extractive answer")
            st.text(result.answer)
            st.caption(f"Matching passages · {len(result.hits)}. Check the quoted lines against the source below.")
        else:
            st.warning(result.answer)
        for i,r in enumerate(result.hits):
            with st.expander(r.cite,expanded=i==0):
                st.markdown("**"+r.title+"**")
                finding(r.text)
                st.caption(r.filename+" · Document records "+(", ".join(r.records) or "None"))
                with st.expander("Read full document · "+r.doc):
                    st.code(lib.documents[r.doc],language=None,wrap_lines=True)
    with right,st.container(border=True):
        st.subheader("Evidence controls")
        st.write("Use a record ID for a precise match. The closest passage is quoted with its document, section and line. Similar matches are shown for inspection.")
        st.caption("All files are checked against the approved snapshot. These are illustrative records only.")
        st.divider()
        st.subheader("Optional live AI")
        key,model,cap=settings()
        if not key:
            st.caption("Offline mode is active. Set OPENAI_API_KEY outside the app to enable live evidence selection.")
        else:
            st.caption(f"{model} · {st.session_state.get('live_calls',0)} of {cap} requests used in this session.")
            st.write("Live selection sends your question and up to five synthetic excerpts to OpenAI. Use fictional questions only. API charges may apply.")
            if st.button("Send for live selection",disabled=result.status!="supported",width="stretch"):
                with st.spinner("Selecting relevant excerpts…"):
                    msg,selected=select_evidence(question,result,st.session_state)
                st.info(msg)
                for r in selected:
                    st.text(r.text)
                    st.caption(r.cite)
                st.caption(f"Session requests used · {st.session_state.get('live_calls',0)} of {cap}")


def meetings():
    st.subheader("1   Prepare meeting notes")
    st.caption("Use synthetic text only. Local extraction never calls the API or writes to the register.")
    source=st.radio("Note source",["Example","Paste","Upload"],horizontal=True)
    if source=="Upload":
        file=st.file_uploader("UTF-8 text or Markdown · up to 64 KB",type=["md","txt"])
        if not file:
            st.info("Choose a file to begin.")
            return
        notes=decode_notes(file.getvalue())
        with st.expander("Original notes"):
            st.text(notes)
    else:
        text=(ROOT/"samples/meeting.txt").read_text(encoding="utf-8") if source=="Example" else ""
        notes=st.text_area("Fictional meeting notes",value=text,height=190,key="notes_"+source,
                           placeholder="Action: Review evidence; Owner: Engineer A; Due: 2026-12-04")
    token=hashlib.sha256(notes.encode()).hexdigest()
    if st.button("Extract for review",type="primary"):
        st.session_state["extraction"]=(token,extract(notes))
    saved=st.session_state.get("extraction")
    if not saved or token!=saved[0]:
        st.caption("Extract again after changing the input. Unspecified fields remain visible.")
        return
    result=saved[1]
    st.subheader("2   Check the extracted notes")
    cols=st.columns(3)
    for c,k,label in zip(cols,("discussion","decisions","questions"),("Discussion","Decisions","Unresolved questions")):
        with c,st.container(border=True):
            st.subheader(label)
            for item in result[k] or ["None identified"]:
                st.text(item)
    for k,label in [("dependencies","Dependencies"),("issues","Unresolved issues")]:
        if result.get(k):
            st.subheader(label)
            for item in result[k]:
                st.text(item)
    for warning in result["warnings"]:
        st.warning(warning)
    st.subheader("3   Review actions and export")
    if not result["actions"]:
        st.info("No explicit action items identified. Check the original text.")
        return
    st.caption("Check each draft against its source line. Mark every row as Reviewed to enable CSV export. Edits reset that row’s review.")
    if len(result["actions"])>60:
        st.warning("Split notes into groups of 60 actions or fewer before reviewing.")
        return
    rows=[]
    for i,origin in enumerate(result["actions"]):
        item=origin.copy()
        key=f"draft_{token}_{i}_"
        with st.container(border=True):
            st.text(f"Line {origin['source_line']} · {origin['source_text']}")
            missing=[name for name in ("owner","deadline") if item[name]=="Unspecified"]
            if missing:
                st.warning("Confirm with the meeting owner · "+", ".join(missing)+" unspecified.")
            task,owner,due,confirm=st.columns([3,1.7,1.5,1.1],vertical_alignment="bottom")
            for column,name in [(task,"task"),(owner,"owner"),(due,"deadline")]:
                value=column.text_input(name.capitalize(),item[name],key=key+name)
                item[name]=value.strip() or "Unspecified"
            revision=hashlib.sha256(repr(item).encode()).hexdigest()
            if confirm.checkbox("Reviewed",key=key+revision):
                item["review"]="Reviewed"
        rows.append(item)
    ready=all(r["review"]=="Reviewed" and r["task"]!="Unspecified" for r in rows)
    st.caption(f"{sum(r['review']=='Reviewed' for r in rows)} of {len(rows)} actions reviewed")
    st.download_button("Download reviewed CSV",export_actions(rows),"Meeting_actions.csv","text/csv",disabled=not ready)
    st.caption("Review confirms transcription only. It cannot change a project or quality decision.")


def reporting(s):
    st.subheader("Weekly management review")
    start,end=s.week()
    prev,prev_end=s.week(1)
    st.markdown(f"**Latest complete week**   {start:%d %b} to {end:%d %b %Y}   ·   **Comparison**   {prev:%d %b} to {prev_end:%d %b %Y}")
    st.caption(f"Fixed weekly report · Project and quality registers stay at {s.cutoff}.")
    if st.button("Generate management report",type="primary"):
        with st.spinner("Checking sources and reconciling the register…"):
            st.session_state.pop("brief",None)
            st.session_state.brief=build(s)
    r=st.session_state.get("brief")
    if not r or r["as_of"]!=str(s.cutoff):
        st.info("Generate an offline report to inspect the evidence and download both formats.")
        return
    st.success(r["summary"])
    a,b=st.columns(2)
    name="Engineering_Review_"+r["as_of"]
    a.download_button("Download printable HTML",render(r),name+".html","text/html",width="stretch")
    b.download_button("Download evidence JSON",json.dumps(r,indent=2,ensure_ascii=False),name+".json","application/json",width="stretch")
    st.subheader("Production by line")
    st.caption("Change pp measures percentage points against "+r["previous_period"]+". "+r["trend"])
    frame(r["weekly_lines"])
    st.subheader("Delivery and quality")
    st.write(r["delivery"])
    for label,key in [("Repeat groups","recurrence"),("Priority projects","priority"),("Overdue milestones","late_milestones"),
                      ("Open engineering actions","engineering"),("Overdue corrective actions","late_corrective"),
                      ("Reconciled scorecard","scorecard")]:
        with st.expander(f"{label} · {len(r[key])}"):
            frame(r[key])
    with st.container(border=True):
        st.subheader("Suggested human follow-up")
        st.caption("Deterministic review prompts based on this snapshot. No live AI is used.")
        for item in r["review"]:
            st.write("• "+item)


def main():
    with snapshot() as s:
        st.markdown(f'<div class="pei"><div><small>PHARMA ENGINEERING INTELLIGENCE</small>'
                    f'<strong>Engineering Assistant</strong></div><div><small>SYNTHETIC DATA  /  HUMAN REVIEW</small>'
                    f'<span>Snapshot &nbsp; {s.cutoff:%d %b %Y}</span></div></div>',unsafe_allow_html=True)
        page=st.radio("Workspace",SECTIONS,horizontal=True,label_visibility="collapsed",key="workspace")
        st.caption(f"Snapshot totals   ·   {s.quality['accepted_rows']:,} accepted records   ·   "
                   f"{s.quality['quarantined_rows']} quarantined   ·   20 reconciled KPIs")
        if page==SECTIONS[0]:
            intelligence(s)
        elif page==SECTIONS[1]:
            knowledge(s)
        elif page==SECTIONS[2]:
            meetings()
        else:
            reporting(s)
        st.divider()
        st.caption("Independent portfolio simulation. No company data or validated procedure. Human review is required. "
                   "This assistant cannot authorise quality decisions or establish root causes.")


try:
    main()
except (OSError,ValueError,KeyError,sqlite3.Error,TypeError) as exc:
    st.error("Unable to complete that request. Check the snapshot files or input format.")
    if isinstance(exc,ValueError) and type(exc) is ValueError:
        st.text(str(exc)[:180])
