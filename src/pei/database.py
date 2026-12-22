"""Build SQLite with foreign keys, primary keys and immutable snapshot metadata."""
import sqlite3
from contextlib import closing
from .schema import SCHEMA

def ddl():
    statements=[]
    for t,s in SCHEMA.items():
        parts=[]
        for col,kind in s.columns.items():
            term=f'"{col}" '+("INTEGER" if kind=="int" else "TEXT")
            if col not in s.nullable: term+=" NOT NULL"
            if col==s.pk: term+=" PRIMARY KEY"
            if col in s.refs:
                parent=s.refs[col]; term+=f' REFERENCES "{parent}"("{SCHEMA[parent].pk}")'
            parts.append(term)
        if t=="deviations": parts.append("repeat_issue INTEGER NOT NULL CHECK (repeat_issue IN (0,1))")
        statements.append(f'CREATE TABLE "{t}" ('+", ".join(parts)+");")
    statements += ["CREATE TABLE snapshot (as_of_date TEXT NOT NULL, start_date TEXT NOT NULL, seed INTEGER NOT NULL, repeat_window_days INTEGER NOT NULL, synthetic INTEGER NOT NULL CHECK(synthetic=1));",
                   "CREATE INDEX idx_batch_date_line ON batches(production_date,line_id);",
                   "CREATE INDEX idx_defects_batch ON defects(batch_id);",
                   "CREATE INDEX idx_milestones_project ON milestones(project_id);",
                   "CREATE INDEX idx_actions_project ON actions(project_id);",
                   "CREATE INDEX idx_actions_deviation ON actions(deviation_id);",
                   "CREATE INDEX idx_deviations_batch ON deviations(batch_id);",
                   "CREATE VIEW batch_quality AS SELECT b.*, COALESCE(f.defective_units,0) AS defective_units FROM batches b LEFT JOIN (SELECT batch_id,SUM(defective_units) AS defective_units FROM defects GROUP BY batch_id) f USING(batch_id);"]
    return "\n".join(statements)+"\n"

def build_database(path, clean, config):
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix(".tmp")
    temp.unlink(missing_ok=True)
    try:
        with closing(sqlite3.connect(temp)) as conn, conn:
            conn.execute("PRAGMA foreign_keys=ON")
            conn.executescript(ddl())
            for t,frame in clean.items():
                frame.to_sql(t,conn,if_exists="append",index=False)
            conn.execute("INSERT INTO snapshot VALUES (?,?,?,?,1)",(config["as_of_date"],config["start_date"],config["seed"],config["repeat_window_days"]))
            if conn.execute("PRAGMA foreign_key_check").fetchall() or conn.execute("PRAGMA integrity_check").fetchone()[0]!="ok":
                raise RuntimeError("Database integrity check failed.")
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)
