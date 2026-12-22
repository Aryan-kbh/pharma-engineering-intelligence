"""Small regressions from the owner review. No new accuracy estimate."""
import pytest
from app.conversation import respond
from app.store import snapshot


@pytest.fixture(scope="module")
def store():
    with snapshot() as s:
        yield s


@pytest.mark.parametrize("q,expected",[
    ("What is the deadline for A00131 and its related project's handover?",["A00131","M0073"]),
    ("When are A00127 plus the associated review checkpoint due?",["A00127","M0012"]),
    ("Give both PR007 target and handover dates",["PR007","M0073"]),
    ("What are the deadlines for A00001 and its linked investigation?",["A00001","D0001"]),
    ("When are PR007 handover and the related action due?",["A00131","M0073"])
])
def test_linked_deadlines(store,q,expected):
    t=respond(store,q)
    assert list(t.request.records)==expected
    for r in t.answer.rows:
        field,key={"actions":("due_date","action_id"),"milestones":("due_date","milestone_id"),
                   "projects":("planned_end","project_id"),"deviations":("due_date","deviation_id")}[r["register"]]
        date=store._rows(f"SELECT {field} AS d FROM {r['register']} WHERE {key}=?",(r["record"],))[0]["d"]
        assert date==r["due"] and date in t.answer.summary
    assert "Unresolved" not in t.answer.summary


def test_partial_and_disputed(store):
    for clause in ("a linked milestone","its budget","A99999","the supplier visit"):
        a=respond(store,"When is A00131 due and "+clause+"?").answer
        assert "2026-11-26" in a.summary and "Unresolved" in a.summary
    assert "O02" in respond(store,"When is A00131 due and who is the owner?").answer.summary
    assert respond(store,"When are A00131 and PR001's handover due?").answer.intent=="clarify"
    assert respond(store,"When is A00131 due and approve it").answer.intent=="blocked"


def test_monthly_interval_and_context(store):
    a=respond(store,"How did L01's rejection rate evolve from August to November?")
    b=respond(store,"And for line 2?",[a])
    for turn,line in [(a,"L01"),(b,"L02")]:
        rows=store._rows("""SELECT substr(production_date,1,7) m, sum(rejected_units) n, sum(produced_units) d
        FROM batches WHERE line_id=? AND production_date BETWEEN '2026-08-01' AND '2026-11-30'
        GROUP BY 1 ORDER BY 1""",(line,))
        assert turn.request.group=="month" and turn.request.lines==(line,)
        assert len(turn.answer.rows)==len(rows)==4
        for r,v in zip(turn.answer.rows,rows):
            assert r["segment"]==v["m"] and r["rejection_rate"]==pytest.approx(v["n"]/v["d"])
        assert turn.answer.value==pytest.approx(sum(r['n'] for r in rows)/sum(r['d'] for r in rows))
    assert respond(store,"How about October?",[a,b]).answer.period=="2026-10-01 to 2026-10-31"
    assert respond(store,"Compare L01 rejection rates in August vs November").answer.intent=="comparison"


def test_interval_guards(store):
    for q in ["Monthly defect rate from November to August","Trend in open actions from May to July",
              "Monthly production from September to December","Monthly downtime for L99 from July through October",
              "Monthly defect rate from March to June and November"]:
        assert respond(store,q).answer.intent=="clarify",q
    a=respond(store,"Monthly accepted units from Feb through May for L03 evening shift")
    assert a.request.shift=="Evening" and len(a.answer.rows)==4 and a.answer.metric=="accepted"


def test_two_explicit_requests_do_not_mix_scopes(store):
    t=respond(store,"When is A00131 due and what was the L03 defect rate in June?")
    assert t.answer.intent=="compound"
    assert "2026-11-26" in t.answer.summary and "3.37%" in t.answer.summary
    assert [r["period"] for r in t.answer.rows]==["As of 2026-11-30","2026-06-01 to 2026-06-30"]
    assert respond(store,"What is the budget and which corrective actions are overdue?").answer.summary.count("Unresolved")==1
    assert respond(store,"When is D0001 and its corrective action due?").request.records==("D0001","A00001")


def test_demo_across_sql_exports_and_assistant(store):
    import csv
    from app.store import ROOT
    with (ROOT/"data/exports/monthly_line_metrics.csv").open(encoding="utf-8-sig") as file:
        exported={(r["line_id"],r["month"]):r for r in csv.DictReader(file)}
    turns=[]
    for q in ["Compare defect rates for L03 and L01 in May","How about June?",
              "Which categories contributed to the gap?","Which seal deviations are open on L03?",
              "Which corrective actions are overdue for L03 seal defects?",
              "Summarise the findings for an engineering review meeting."]:
        turns.append(respond(store,q,turns))
    for turn,month in zip(turns,["2026-05","2026-06"]):
        assert turn.answer.intent=="comparison"
        for row in turn.answer.rows:
            line=row["segment"]
            raw=store._rows("""select sum(b.produced_units) d,sum(x.n) n from batches b join
                (select batch_id,sum(defective_units) n from defects group by batch_id) x using(batch_id)
                where line_id=? and substr(production_date,1,7)=?""",(line,month))[0]
            assert raw["n"]==int(exported[line,month]["defective_units"])==row["defective"]
            assert raw["d"]==int(exported[line,month]["produced_units"])==row["produced"]
            assert row["defect_rate"]==pytest.approx(raw["n"]/raw["d"],abs=1e-10)
    r=turns[2].answer.rows[0]
    assert r["category_id"]=="C02" and r["change_pp"]==pytest.approx(100*(5285/279188-330/297703))
    assert [r["deviation_id"] for r in turns[3].answer.rows]==["D0020"]
    assert [(r["action_id"],r["deviation_id"]) for r in turns[4].answer.rows]==[("A00051","D0051"),("A00087","D0087")]
    assert "C02" in turns[4].answer.scope and len(turns[5].answer.rows)==5
    assert all(t.answer.summary in turns[-1].answer.summary for t in turns[:-1])
