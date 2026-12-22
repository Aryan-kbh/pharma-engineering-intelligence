"""Read-only access to the existing analytical store. No user-authored SQL."""
import csv
import json
import math
import sqlite3
from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DAY = timedelta(days=1)


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


@contextmanager
def snapshot(root=ROOT):
    db = (root / "data/database/engineering.sqlite").resolve(strict=True)
    conn = sqlite3.connect(db.as_uri() + "?mode=ro", uri=True, timeout=3)
    try:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA query_only=ON")
        conn.execute("BEGIN")
        yield Store(conn, root)
    finally:
        conn.close()


class Store:
    def __init__(self, conn, root):
        self._conn = conn
        self.root = root
        cfg = load(root / "config/default.json")
        self.quality = load(root / "reports/data_quality_summary.json")
        metadata = self._rows("SELECT * FROM snapshot")
        require(len(metadata) == 1 and metadata[0]["synthetic"] == 1, "Expected one synthetic snapshot.")
        meta = metadata[0]
        require(all(meta[k] == cfg[k] for k in ("as_of_date", "start_date", "seed", "repeat_window_days")),
                "Snapshot and configuration differ.")
        self.cutoff = date.fromisoformat(meta["as_of_date"])
        self.start = date.fromisoformat(meta["start_date"])
        self.window = meta["repeat_window_days"]
        require(self.quality["synthetic"] and self.quality["snapshot"] == self.cutoff.isoformat(),
                "Data quality evidence is stale.")
        self.kpis = self._reconcile()

    def _rows(self, sql, params=()):
        return [dict(row) for row in self._conn.execute(sql, params)]

    def _reconcile(self):
        raw = self._rows((self.root / "sql/kpis.sql").read_text(encoding="utf-8"))
        values = {r["metric"]: r["value"] for r in raw}
        checked = load(self.root / "reports/kpi_validation.json")["metrics"]
        with (self.root / "data/exports/kpi_snapshot.csv").open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        export = {r["metric"]: r for r in rows}
        require(len(values) == len(raw) == len(rows) == 20 and values.keys() == checked.keys() == export.keys(),
                "KPI inventory does not match the approved snapshot.")
        self.units = {}
        for k, v in values.items():
            r, c = export[k], checked[k]
            self.units[k] = r["unit"]
            require(r["as_of_date"] == self.cutoff.isoformat() and c["match"] is True and
                    all(math.isclose(v, float(other), rel_tol=0, abs_tol=1e-10)
                        for other in (r["value"], c["python"], c["sql"])), "Unreconciled KPI: " + k)
        return values

    def audit(self):
        require(self._conn.execute("PRAGMA integrity_check").fetchone()[0] == "ok" and
                self._conn.execute("PRAGMA foreign_key_check").fetchone() is None, "Database integrity check failed.")
        names = ("lines equipment products batches defects defect_categories owners projects "
                 "milestones deviations actions dependencies").split()
        counts = {t: self._conn.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in names}
        require(sum(counts.values()) == self.quality["accepted_rows"] and
                all(n == self.quality["tables"][t]["accepted"] for t, n in counts.items()),
                "Accepted table counts have changed.")
        return counts

    def week(self, offset=0):
        end = self.cutoff - DAY * ((self.cutoff.weekday() + 1) % 7 + 7 * offset)
        return end - DAY * 6, end

    def operations(self, start, end, group="line", line=None, equipment=None, category=None,
                   batch=None, shift=None, product=None):
        """One base row per shift. A category parameter only restricts the numerator."""
        dimension = {"line": "b.line_id", "month": "substr(b.production_date,1,7)",
                     "equipment": "b.equipment_id", "shift": "b.shift",
                     "all": "'All'", "batch": "b.batch_id"}[group]
        return self._rows(f"""
            WITH detail AS (
              SELECT batch_id, SUM(defective_units) AS n FROM defects
              WHERE (:category IS NULL OR category_id=:category) GROUP BY batch_id
            )
            SELECT {dimension} AS segment, count(*) AS batches, sum(b.produced_units) AS produced,
              sum(b.accepted_units) AS accepted, sum(b.rejected_units) AS rejected,
              coalesce(sum(d.n),0) AS defective,
              1.0*coalesce(sum(d.n),0)/nullif(sum(b.produced_units),0) AS defect_rate,
              1.0*sum(b.rejected_units)/nullif(sum(b.produced_units),0) AS rejection_rate,
              sum(b.planned_downtime_min) AS planned_min,
              sum(b.unplanned_downtime_min) AS unplanned_min,
              sum(b.planned_downtime_min+b.unplanned_downtime_min) AS downtime_min
            FROM batches b LEFT JOIN detail d USING(batch_id)
            WHERE b.production_date BETWEEN :start AND :end AND (:line IS NULL OR b.line_id=:line)
              AND (:equipment IS NULL OR b.equipment_id=:equipment)
              AND (:batch IS NULL OR b.batch_id=:batch) AND (:shift IS NULL OR b.shift=:shift)
              AND (:product IS NULL OR b.product_id=:product)
            GROUP BY 1 ORDER BY 1""", dict(category=category, start=start.isoformat(), end=end.isoformat(),
                                          line=line, equipment=equipment, batch=batch, shift=shift, product=product))

    def actions(self, kind=None, overdue=False, project=None, owner=None, action=None, deviation=None,
                state="open", line=None):
        return self._rows("""
            SELECT a.action_id,a.action_type,a.project_id,a.deviation_id,a.owner_id,o.owner_name,
                   a.due_date,a.status,a.description,a.completion_date,
                   CASE WHEN a.completion_date IS NULL AND a.due_date < s.as_of_date
                   THEN CAST(julianday(s.as_of_date)-julianday(a.due_date) AS INTEGER) ELSE 0 END days_late
            FROM actions a JOIN owners o USING(owner_id) CROSS JOIN snapshot s
            LEFT JOIN deviations d ON d.deviation_id=a.deviation_id LEFT JOIN batches b ON d.batch_id=b.batch_id
            WHERE (:state='all' OR (:state='open' AND a.completion_date IS NULL)
                 OR (:state='closed' AND a.completion_date IS NOT NULL))
              AND (:late=0 OR (a.due_date<s.as_of_date AND a.completion_date IS NULL))
              AND (:kind IS NULL OR a.action_type=:kind) AND (:project IS NULL OR a.project_id=:project)
              AND (:owner IS NULL OR a.owner_id=:owner) AND (:id IS NULL OR a.action_id=:id)
              AND (:deviation IS NULL OR a.deviation_id=:deviation) AND (:line IS NULL OR b.line_id=:line)
            ORDER BY a.due_date,a.action_id""",
            dict(state=state, late=overdue, kind=kind, project=project, owner=owner, id=action,
                 deviation=deviation, line=line))

    def milestones(self, project=None, state="all", milestone=None):
        return self._rows("""
            SELECT m.milestone_id,m.project_id,m.milestone_name,m.due_date,m.completion_date,
                   p.owner_id, o.owner_name project_lead, CASE
                   WHEN m.completion_date<=m.due_date THEN 'On time'
                   WHEN m.completion_date IS NOT NULL THEN 'Completed late'
                   WHEN m.due_date<s.as_of_date THEN 'Overdue' ELSE 'Open' END timing
            FROM milestones m JOIN projects p USING(project_id) JOIN owners o ON p.owner_id=o.owner_id
            CROSS JOIN snapshot s WHERE (:p IS NULL OR m.project_id=:p)
              AND (:id IS NULL OR m.milestone_id=:id)
              AND (:state='all' OR timing=:state OR (:state='pending' AND m.completion_date IS NULL)
                  OR (:state='done' AND m.completion_date IS NOT NULL))
            ORDER BY m.due_date,m.milestone_id""", dict(p=project, state=state, id=milestone))

    def projects(self, project=None, state=None, priority=False, delayed=False, owner=None):
        return self._rows("""
            WITH portfolio AS (
              SELECT p.project_id,p.project_name,p.status,p.planned_end,p.actual_end,p.owner_id,o.owner_name,
                CASE WHEN p.status='Active' AND p.planned_end<s.as_of_date THEN 1 ELSE 0 END past_target,
                (SELECT count(*) FROM milestones m WHERE m.project_id=p.project_id
                   AND m.completion_date IS NULL AND m.due_date<s.as_of_date) late_milestones,
                (SELECT count(*) FROM actions a WHERE a.project_id=p.project_id
                   AND a.completion_date IS NULL AND a.due_date<s.as_of_date) late_actions,
                (SELECT group_concat(dep.depends_on_project_id) FROM dependencies dep
                   WHERE dep.project_id=p.project_id) prerequisites
              FROM projects p JOIN owners o USING(owner_id) CROSS JOIN snapshot s
            ) SELECT * FROM portfolio WHERE (:p IS NULL OR project_id=:p)
              AND (:state IS NULL OR status=:state) AND (:owner IS NULL OR owner_id=:owner)
              AND (:priority=0 OR (status='Active' AND (past_target+late_milestones+late_actions)>0))
              AND (:delay=0 OR past_target=1)
            ORDER BY planned_end,project_id""", dict(p=project,state=state,priority=priority,delay=delayed,owner=owner))

    def issues(self, line=None, category=None, severity=None, deviation=None, state="all", repeats=False):
        detail = """SELECT d.deviation_id,d.batch_id,b.line_id,d.category_id,c.category_name,
              d.severity,d.status,d.owner_id,d.discovered_date,d.due_date,d.resolved_date,d.repeat_issue,
              CAST(julianday(d.resolved_date)-julianday(d.discovered_date) AS INTEGER) resolution_days
            FROM deviations d JOIN batches b USING(batch_id) JOIN defect_categories c USING(category_id)
            CROSS JOIN snapshot s WHERE (:line IS NULL OR b.line_id=:line)
            AND (:cat IS NULL OR d.category_id=:cat) AND (:sev IS NULL OR d.severity=:sev)
            AND (:dev IS NULL OR d.deviation_id=:dev)
            AND (:state='all' OR (:state='resolved' AND d.resolved_date IS NOT NULL)
             OR (:state='investigating' AND d.status='Investigating')
             OR (:state='open' AND d.resolved_date IS NULL)
             OR (:state='late' AND d.resolved_date IS NULL AND d.due_date<s.as_of_date))"""
        if repeats:
            detail = """SELECT line_id,category_id,category_name,count(*) recurring_deviations,
                       group_concat(deviation_id,', ') records FROM (""" + detail + """)
                       WHERE repeat_issue=1 GROUP BY line_id,category_id,category_name
                       ORDER BY recurring_deviations DESC,line_id,category_id"""
        else:
            detail += " ORDER BY d.due_date,d.deviation_id"
        return self._rows(detail, dict(line=line,cat=category,sev=severity,dev=deviation,state=state))

    def lookup(self, role):
        sql = {"category": "SELECT category_id,category_name FROM defect_categories",
               "owner": "SELECT owner_id,owner_name FROM owners",
               "equipment": "SELECT equipment_id,equipment_name FROM equipment",
               "product": "SELECT product_id,format FROM products"}[role]
        return dict(self._conn.execute(sql))
