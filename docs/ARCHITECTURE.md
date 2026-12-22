# Architecture and data lineage

## Design

A small Python package, pandas for data frames, CSV interchange and a local SQLite database. No service is required. There is one fixed scenario snapshot and one source of truth for reporting: accepted records.

```mermaid
flowchart LR
    C[JSON scenario configuration] --> G[Seeded generator]
    G --> R[Raw synthetic CSVs]
    R --> V[Schema and row validation]
    V --> Q[Quarantine and issue log]
    V --> L[Row lineage]
    V --> A[Accepted records]
    A --> DB[(SQLite)]
    A --> P[Python KPIs]
    DB --> S[Independent SQL KPIs]
    P --> X[Reconciliation]
    S --> X
    X --> E[Power BI exports]
    DB --> QA[Reference questions and answers]
    A --> D[Fictional documents]
```

1. `generate.py`: a local random generator; dates and volumes are configurable. Synthetic anomalies are appended deliberately.
2. `schema.py`: typed relational contract with primary keys, nullable fields, enums and foreign keys.
3. `validate.py`: reads values without coercing missing strings; checks structure, dates, numeric ranges and status consistency. Applies duplicate, grain, relationship, chronology, dependency and balance rules; derives repeat indicators. Records one finding per violated rule when applicable.
4. `database.py`: builds named SQLite tables with explicit types, foreign keys, keys and indexes. The `batch_quality` view aggregates defect category counts before joining to batches. It avoids multiplying the production denominator by the number of categories. Snapshot metadata stores seed, time boundaries and recurrence window.
5. `kpis.py` and `sql/`: separate implementations of 20 scalar KPIs, defect distribution and monthly line rollups. SQL also independently reconstructs recurrence. Reconciliation is fail-closed.
6. `documents.py`: generates retrieval-ready fictional markdown documents and a structured source manifest from accepted records only.
7. `pipeline.py`: orchestration, configuration checking, export, content hashes, reporting and reference queries. No API calls.

## Validation policy

- A missing or unexpected CSV header aborts processing with an explicit error. Missing required fields, whitespace-only text, malformed integers, negatives, unknown categories and malformed dates or timestamps quarantine a record.
- Integers are preserved exactly after type conversion. Dates retain canonical ISO strings; timestamps are local simulation wall-clock times without timezone offset. No value is silently imputed.
- A batch must have positive production, accepted + rejected = produced, correct shift time, non-future observation and downtime <= 480 minutes; equipment must belong to its line.
- Defect rows require positive counts and unique batch/category grain. A batch with accepted classified defect counts above rejected units is quarantined with its downstream rows. Lower totals are permitted because some rejections are not classified defects. Missing defect rows can understate defect rates; analysts must inspect quality reports.
- Required parent references must exist in the accepted set. Validation repeats until all cascading broken references are removed. A dependency cycle is quarantined edge by edge. Dependencies express coordination, not an enforced scheduling constraint.
- Project, deviation, milestone and action status must agree with presence and chronology of actual dates at the snapshot. A corrective action links to a deviation only; an engineering action links to a project only. Deadlines may be in the future.
- First **structurally valid** primary key or analytical grain wins; subsequent valid occurrences quarantine as duplicates. No fallback promotes a later duplicate if the first valid occurrence subsequently fails relational checks. This is deliberate, auditable, conservative behavior.
- Recurrence is derived from accepted deviations on the same line and category: another accepted record in the preceding configured window (default 90 days). Same-day ordering is by deviation ID. It is not a causal or medical classification.

**Lineage:** `reports/row_lineage.csv` enumerates each raw table and source data-record ordinal (header = 1, first record = 2; not physical line for quoted multiline CSV). Each is linked by table/record ID to processed rows, or by table/source_row to `validation_findings.csv` and `quarantine.csv`, whose raw JSON payload preserves text from ingestion. Raw CSVs are retained, and `data_quality_summary.json` stores SHA-256 fingerprints of their exact bytes. Accepted + quarantined = raw for each table.

The default fixture adds exactly eight bad rows: a duplicate batch, malformed number, malformed timestamp, invalid shift, missing defect ID, orphan defect, orphan corrective action, and a defect referencing a quarantined invalid batch. Errors are intentionally separate from simulated operating patterns.

## Run boundaries

Generation, ingestion and processing can be invoked separately. Raw configuration is saved and must match the requested processing configuration. SQLite is rebuilt in a temporary file with foreign keys enabled and integrity checks before replacement. The whole filesystem output set is not transactionally committed as a single unit: after any failed run, discard its derived outputs or rerun into a clean output directory. Review data quality before interpreting the exports. Schema and high-detail numeric rules are validated by the ETL, not every constraint is duplicated in SQLite DDL.

## Assistant and reporting paths

`streamlit_app.py` presents four workspaces. They share the frozen project configuration. Optional provider calls are confined to chat intent selection, a requested review brief and document evidence selection.

| Entry point | Data and control flow | Result |
|---|---|---|
| Engineering intelligence | `app/intelligence.py` resolves intent, IDs and period. `app/store.py` binds parameters to fixed SQL with approved grouping fields. | Summary, scope, units, evidence rows and relevant charts |
| Knowledge assistant | `app/knowledge.py` verifies the manifest and documents, indexes sections, weights terms by inverse document frequency and applies record filters. | Source quotes with document, line, section and record links, or clarification |
| Live selection | On explicit request, `app/live.py` sends a question and up to five eligible excerpts to OpenAI. Returned IDs must belong to that request. | Up to three locally sourced passages. Failures leave offline results available. |
| Meeting intelligence | `app/meetings.py` parses user-supplied synthetic text separately from the approved registers. Review state depends on the draft content. | Reviewed CSV with original lines and editable extracted values |
| Weekly reporting | `app/report.py` checks the database, reads the scorecard and registers, compares complete production weeks and applies follow-up rules. | The interface and CLI share one report builder. HTML and JSON are derived from the same object. |

Each store opens SQLite in read-only mode with `query_only` and an explicit transaction. Configuration and evidence dates must agree. All 20 SQL values must match the KPI export and both recorded reconciliation values within absolute tolerance 1e-10. Reports additionally check table counts, integrity and foreign keys. A failure stops generation. File replacement is atomic per file, with no transaction spanning both exports.

Production uses sums at batch grain. Category filters change the defect numerator while retaining the applicable production denominator. Project status, work and deviation registers are evaluated at cutoff. Deadline comparisons use strict inequality for overdue unfinished work. Completed work uses actual dates. Project counts use correlated subqueries to avoid multiplying actions by milestone rows.

There is no SQL generation, execution of document instructions or database write path in the assistant. The model cannot author report figures or approve work. The CLI works independently of the web interface and the optional provider. The five original reference cases and 74 additional cases are checked through `evaluation/run.py`.

## Phase 4A conversation

`app/conversation.py` stores bounded turns in Streamlit session state. Each turn keeps question text, resolved filters, the answer, its execution mode and separate interpretation and human review fields. The most recent successful turn supplies compatible filters. Suggestions start a new topic. Corrections can replace a line or month. The local resolver handles date interpretation and explicit comparisons. It rejects unsupported time windows and unknown IDs. Only the original analytical store reads rows.

`app/planner.py` uses the existing HTTP transport. Live routing produces a JSON object with an approved function name and an allowed view. No arbitrary strings, identifiers, SQL, provider-supplied values or tool names are accepted as database parameters. The application validates combinations, checks conflicts and passes approved vocabulary to the existing analytical functions. Unsupported or invalid responses lead to clarification or local fallback. Approved outputs remain subject to the same period and register rules.

Comparisons run the same metric for each scope and subtract unrounded results in the stated order. A rate difference is multiplied by 100 for percentage points. Where a single line and period are isolated, the benchmark sums numerator and denominator over the remaining lines, excluding that line entirely. No historical project status is inferred. Document questions use the existing hashed collection and citations.

A separate, optional model call selects an allowed detail ID and review focus. The application renders the review question and original verified clauses locally; earlier replay-shaped responses retain their strict original validation. The model cannot write numerical assertions. Model-selected statements may omit details, so the complete source panel remains available. The chat brief and weekly report use independent session keys. No inputs from the meeting workspace are used by either provider path.

## Phase 4B verification boundary

The `evaluation/phase4b` modules are local checks. The application does not import the question sets, scores or benchmark results. `assess.py` checks hash-frozen cases with separate reference SQL and source-file lines. `integration.py` copies the existing raw input into a temporary directory, runs the process command, and compares replayed records with the shipped database and exports. The dashboard check executes embedded JavaScript through Node. Power BI checks cover static source and the import files.

`workflow.py` creates a worksheet using the accepted database and seven temporary extracts. It compares a shared set of evidence fields with the report builder. No output is written back into the original data directories. See the [method and case records](../evaluation/phase4b/README.md).

## Phase 5A request boundaries

| Layer | Responsibility |
|---|---|
| Input and context | `app/conversation.py` screens sensitive or unsafe text before live use, resolves references and retains the most recent supported scope. Local register, recap and extended comparison routes do not need a model. |
| Structured interpretation | `app/analysis_request.py` uses an immutable Request with metric names, ordered lines, product, equipment, shift, category, batch, work IDs, grouping, rank, date bounds and an inheritance flag. Normal requests use the established router. Typed scopes drive paired measures and follow-ups, with the applied context available in Streamlit. |
| Function selection | `app/planner.py` accepts enumerated function, view, grouping and work register choices. Earlier two-field responses receive default grouping and register. Unexpected fields or incompatible choices are rejected. The current opted-in question, previous topic label, bounded locally resolved question (including inherited scope) and approved function meanings are used in live planning. No complete chat history is sent. A broad ambiguous performance request cannot acquire an invented measure, and a conflicting provider abstention cannot discard a locally verified result. The provider cannot submit queries, dates, record values or calculations. |
| Retrieval | `app/store.py` and `app/intelligence.py` retain the original parameterised read-only retrieval. `app/registers.py` maps fixed ID prefixes to a fixed table, key and date pair. Only values are bound from records. Missing IDs and incompatible linked records require clarification. Deadline claims and document dates are compared with the owning register. |
| Evidence | `app/knowledge.py` uses the original verified documents and lexical index. Multi-source answers require a passage for each supported subrequest. A same-record dispute requires review. `app/meetings.py` retains source lines separately and flags tentative or competing assignments. |
| Explanation | Direct wording, changes and recaps use recorded answers. Extended rate comparisons use full precision. Each signed category component equals 100 times the difference between the two category counts divided by their respective full production denominators. No causal inference is made. Optional briefs still accept only verified clauses and bounded questions. |
| Presentation | The existing interface exposes the applied scope and supporting records. Meeting dependencies and issues are separate from draft tasks. Original report generation, Power BI and the browser project remain independent of provider availability. |

The separate `evaluation/phase5a` package holds the frozen scenarios and a synthetic transport harness. No application module imports the test oracles. Live smoke testing requires an explicit command-line switch and a private process credential.
