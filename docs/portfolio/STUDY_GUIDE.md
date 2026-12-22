# Project study guide

For a third-year BSc Data Science student preparing to explain the project to a recruiter, BI developer or engineer. Focus on the reasoning and the actual code. Do not memorise unsupported claims or imply that AI-assisted functionality was independently authored by you.

## 1. Explain the business problem

A fictional packaging engineering department tracks volumes, defect categories, downtime, deviations (investigations), engineering initiatives, milestones and actions. Those entities have different grains and time semantics. An engineer wants to know where a rate has changed, which batch or investigation supports the observation, what is overdue, and what to discuss at the next review.

The project demonstrates the information workflow, not a validated method for deciding whether a batch is safe. A deviation is an investigation; a corrective action is work related to it; completing the action does not automatically close the deviation. Engineering actions instead link to projects. The distinction is important in the L03 demo.

## 2. Synthetic data: why and how

Open [config/default.json](../../config/default.json), [generate.py](../../src/pei/generate.py) and [scenario documentation](../SCENARIO.md). Seed 42 and configuration generate a fixed snapshot from 1 January to 30 November 2026. Four packaging lines, eight pieces of associated equipment, three product formats, up to two weekday shifts, and five primary defect categories are fictional. One observation represents a line/date/shift, not a true manufacturing lot.

Generation simulates quantities from available runtime and variable unit rates, and line-specific defect probabilities. L03 has an intentionally designed intervention at 1 July that changes downtime, defect propensity and mix. Deviations, milestones and tasks have controlled dates and statuses, with late and unresolved records. Eight intentionally invalid raw records exercise the quality gate. This is a designed association; the before/after drop does not demonstrate causal effectiveness. Real data would require provenance, access controls, domain review, richer event history and appropriate validation.

Learn the inventory: 11,828 raw, 11,820 accepted, eight quarantined; 1,904 batches, 9,519 defect rows, 125 deviations, 145 actions, 24 projects, 72 milestones and 24 fictional documents. These are row/entity counts, not physical quantities.

## 3. Pipeline and data quality

Follow [pipeline.py](../../src/pei/pipeline.py), [schema.py](../../src/pei/schema.py), [validate.py](../../src/pei/validate.py), [database.py](../../src/pei/database.py), [kpis.py](../../src/pei/kpis.py).

1. Generation saves raw CSVs and matching config. Ingestion reads strings to retain raw information and fingerprints. A missing/unexpected header aborts; invalid data rows are quarantined instead of silently imputed.
2. Validate required values, typed dates/integers, enums, keys, business grain, referential integrity, chronology and status, production balance, downtime boundaries and category totals. First structurally valid duplicate wins; subsequent valid duplicates quarantine. Broken references cascade until the accepted set is consistent.
3. Derive recurrence from earlier accepted deviations of the same line/category during the configured 90-day window. Same-day order uses ID. No assumed root cause.
4. Save accepted CSVs, findings, raw quarantine payload and per-row lineage. Write SQLite with foreign keys, indexes and a batch-quality view. Build into a temporary DB and check integrity before replacement.
5. Compute KPIs with pandas and independent SQL. Compare scalar values (including null handling), category totals, monthly rollups and recurrence flags. Stop on mismatch. Export detailed facts/dimensions, calendar/snapshot and comparison targets.
6. Generate fictional source documents and manifest from accepted records. The browser bundle is built from exports; it is static until rebuilt, not a live feed.

Try tracing one quarantined parent to its dependent row in the [findings](../../reports/validation_findings.csv) and [quarantine](../../reports/quarantine.csv). Use [row lineage](../../reports/row_lineage.csv) to see the raw record ordinal. The whole filesystem output set is not atomic; reproduce into a separate folder.

## 4. Database: facts, dimensions and grain

Read [data dictionary](../../DATA_DICTIONARY.md) and [schema SQL](../../sql/). Twelve source tables model dimensions (lines, equipment, products, owners, defect categories) and facts/related records (batches, defects, deviations, projects, milestones, actions, dependencies).

- Batches: one line/date/shift with batch_id. Multiple defects can point to it; direct joins can fan out the denominator.
- Defects: one primary category per batch/category pair; a classified subset of rejected units. Aggregate counts before joining batches.
- Deviations: one investigation linked to batch and category. Corrective actions have a deviation parent. Engineering actions have a project parent. Neither has both.
- Projects have milestones and coordination edges. A prerequisite edge is not a critical path or scheduling constraint.

SQLite uses explicit keys, FK checks and indexes. [Store](../../app/store.py) opens a read-only URI, enables query_only and begins a transaction. It reconciles its 20 SQL values against both CSV and recorded reconciliation before serving the assistant. Fixed SQL with bound values and an allowlisted grouping dimension prevents model-authored arbitrary SQL. Reports also check table counts and database integrity.

## 5. KPI reasoning

Use [KPI definitions](../../KPI_DEFINITIONS.md) and [kpi_snapshot.csv](../../data/exports/kpi_snapshot.csv).

| Measure | Formula / interpretation |
|---|---|
| Defect rate | SUM(classified defective units) / SUM(produced units) |
| Rejection rate | SUM(rejected units) / SUM(produced units), which includes other rejection |
| Accepted volume | SUM(accepted units); not a release approval |
| Downtime | SUM(planned + unplanned minutes) at batch/shift grain |
| Recurrence | Count flagged accepted deviation records, not unique root causes |
| Overdue deviations/actions | Unfinished records, due date strictly before snapshot |
| On-time milestone rate | Completed on/before due date / all completed milestones |
| Mean resolution time | Mean days from discovery to resolution among resolved records only |

Example: a 100-unit batch with 10 defects and a 900-unit batch with 9 defects give 19/1000 = 1.9%, not (10% + 1%)/2 = 5.5%. Null denominator returns undefined, not zero. Filter category only for the defect numerator; retaining all applicable production avoids selection bias.

June L03: 9,404/279,188 = 3.37%; L01: 3,142/297,703 = 1.06%; unrounded gap 2.313 percentage points. Seal contribution = 100 × (5,285/279,188 − 330/297,703) = +1.782 points. A signed contribution describes arithmetic difference, not causal contribution. 3.42% versus 1.54% L03 before/from July describes a deliberately built simulation.

Snapshot measures stay at 30 November, not today or an arbitrary selected production month. An overdue rule excludes due-today and completed items. Resolution averages exclude unresolved records, potentially biasing interpretation. Historical status needs events that do not exist in this snapshot.

## 6. Power BI semantic modelling and dashboard design

Read [Power BI model guide](../../powerbi/README.md) and the [model.bim](../../powerbi/PEI.SemanticModel/model.bim). The editable PBIP is report (PBIR) plus semantic model (TMSL). Power Query imports typed detailed CSVs, normalises blank fields and splits actions by mutually exclusive parent type. The summary exports are check targets rather than the interactive model.

19 tables, 31 relationships (16 active, 15 inactive) and 52 measures were counted in historical static verification. Active filters propagate single direction from one side to many. Calendar governs operational production dates, while RoleDates and USERELATIONSHIP support explicit alternate date cohorts; the snapshot is disconnected and hosts measures. Independent role dimensions avoid ambiguous filtering. Avoid bidirectional fact-to-fact shortcuts.

DAX is evaluated under filter context: SUM aggregates quantities; DIVIDE supports blank safe ratios; CALCULATE modifies filter context, and USERELATIONSHIP selects the intended inactive date relationship. The design protects snapshot counts from unrelated production filters and category filters from changing volume/rejection unexpectedly. Inspect the actual measures in model.bim and [native baseline](../../powerbi/CheckBaseline.dax).

Dashboard decisions: Overview is triage; Packaging provides rate and category detail; Projects shows schedule, missed gates and dependencies; Improvement shows recurrence and corrective work; hidden Batch Investigation drills through on an ID. Browser equivalents use local JavaScript and embedded data with distinct visual implementations. No inference that browser screenshots show native Desktop.

## 7. AI request interpretation and structured outputs

Open [conversation.py](../../app/conversation.py), [analysis_request.py](../../app/analysis_request.py), [planner.py](../../app/planner.py), [intelligence.py](../../app/intelligence.py), [store.py](../../app/store.py).

Offline rules normalise supported phrasing, resolve known IDs and periods, and construct a typed request (metric, ordered lines, optional product/shift/equipment/category, date, work IDs, grouping/rank). Context comes from the most recent successful turn; unsupported turns do not supply scope. A follow-up changes compatible filters, not all previous values. The user can reset, with a 16-question cap and 450-character inputs.

When explicitly enabled, OpenAI sees the question, approved function vocabulary, topic label and bounded resolved wording, not the entire database/history. A strict JSON schema enumerates function, view, grouping and register; for example `{"function":"downtime_min","view":"highest","grouping":"default","register":"default"}`. The app checks fields and combinations against the allowed choices and the resolved scope. It then uses deterministic read-only functions; provider cannot supply SQL, arbitrary filters or calculated figures.

A request rejected by validation, failed transport or invalid selection returns an appropriate local answer or clarification. If the intent itself is unsafe, screening refuses locally before provider calls. No key is required. A schema-valid selection is not necessarily semantically valid.

## 8. Grounding and the grouping correction

Evidence means scope/period, units, raw numerator/denominator, exact IDs, locally sourced records and citations. Comparison arithmetic uses unrounded values. An optional brief selects verified detail and focus; local rendering controls the factual content. It is not unrestricted LLM-generated analysis.

Earlier genuine post-correction evaluation yielded 6 transport responses, 2 accepted selections, 4 fallbacks, 7 correct final scenarios. Interpret/context/compare wrongly returned grouping=month for date-filtered questions. The system safely rejected them, but unnecessary fallback reduced usefulness. The problem was a distinction between a temporal FILTER (e.g. November) and a GROUP BY output (e.g. monthly trend).

Patch 1 changed the prompt explanation and only offers month in the schema for explicit cues such as monthly, trend, over time, by month. The conversation validator uses the shared predicate; unsupported grouping is rejected, not silently rewritten. One targeted test exposed trend/monthly view equivalence, corrected narrowly. 14 targeted regression tests then passed. Latest genuine evaluation accepted all three affected plans with default grouping. That is evidence of a targeted fix, not a claim about the model's internal reasoning or unseen cases.

## 9. Document retrieval and citations

Study [knowledge.py](../../app/knowledge.py), [corpus hash inventory](../../app/corpus_hashes.json), [document manifest](../../synthetic_documents/manifest.json). The retriever verifies SHA-256 of the fixed fictional corpus and manifest, indexes sections/lines, normalises lexical terms and uses IDF-weighted overlap with record restrictions. It quotes actual text and shows source IDs rather than generating unsupported narrative. Multiple evidence obligations must be supported. Register conflict checks identify certain inconsistent dates/records. Hashes detect changes relative to the pack, not authenticity.

Knowledge assistant: “When is handover due for PR010?” DOC-P04 milestone register line 13, M0103 due 28 November. Optional provider selection only sees eligible snippets and may choose up to three; IDs must belong to the supplied set. No embedding/vector DB or fine-tuning required. Limitations: lexical retrieval can miss paraphrases or completeness; always inspect the authoritative register.

## 10. Meeting intelligence

Open [samples/meeting.txt](../../samples/meeting.txt) and [meetings.py](../../app/meetings.py). Local parser separates discussion, decision, action, open issues and questions. Example includes a fully specified task, a relative “Friday” date and a task with no owner/deadline. Fields remain Unspecified or flagged until a human checks source text. No guessed owner/deadline. Review flags depend on draft content; edits reset review. CSV escapes spreadsheet formula prefixes. Neither notes nor export writes to SQLite or feeds the model; this is transcription review, not approval.

## 11. Weekly reporting

Open [report.py](../../app/report.py) and [sample report](../../samples/Engineering_Review_2026-11-30.html). The same builder serves Streamlit and CLI. It audits the read-only snapshot, compares latest complete Monday–Sunday week (23–29 November) with 16–22 November, validates coverage and computes weighted rates, on-time work and follow-ups. Production: 262,031 accepted, 1.42% to 1.36% defect rate. Work register counts are at cutoff; 26 overdue actions split 4 engineering and 22 corrective. HTML and JSON derive from one evidence object. Human prompts are deterministic, not causal recommendations. No scheduler, email or autonomous updates.

## 12. Testing and evaluation methodology

[TEST_RESULTS](../../TEST_RESULTS.md) and [validation status](VALIDATION_STATUS.md) separate:
- Unit/fixture tests: date boundaries, denominator arithmetic, schema/fault injection, recurrence, hash checks, context, refusal and transport simulation.
- Integration/replay: raw input reprocessing, Python/SQL/JS numerical checks, 17 exports, 20 KPIs, 396 grouped values, reports and portable source structure.
- Native owner acceptance: 79 baseline DAX result rows, slicers, chart interactions, batch drill-through and corrected Back; not independent exhaustive verification.
- Offline benchmark: original 79/79; Phase 4B first 34/44, reserve 9/10; Phase 5A first 23/53, replay 53/53; reserve 8/8 first run. Main cases informed improvements; no independent random sample.
- Patch 1: 268 pytest passes including 14 added targeted tests, overlapping case counts not additive. Simulated transport separate from genuine API calls.
- Genuine owner test: gpt-4.1-mini six transport responses, five accepted selections, seven correct outcomes including local refusal, one appropriate ambiguity fallback, ~2.24 s mean latency, cost unavailable. Brief/citation scored grounding, not intent separately.

Discuss why transport success is not correct intent, or provider acceptance not identical to final correctness. Report historical failures rather than hiding them. A human timing study would need controlled tasks, equivalent sources, quality checks and counterbalanced order; no measured employee savings.

## 13. Trade-offs and future work

SQLite+CSV is portable and easy to reproduce but not concurrent or governed production storage. Frozen snapshots make test assertions stable but cannot reconstruct historical statuses. Local rules give explainability and offline robustness but cover limited language; models widen phrasing while requiring tight validation. Hashing verifies the supplied pack but not origin; lexical search is fast and limited. Native PBIP is editable but Windows-oriented; separate browser demo broadens access but has no automatic sync.

Possible future work only after scope approval: real-world schema/domain review and permissions, event-sourced statuses, externally authored evaluation cases, diverse held-out phrasing, more extensive native reconciliation, authenticated deployment and audit/review design, measured human reporting study. None is claimed implemented. See [limitations](../../LIMITATIONS.md).

## 14. Active study exercises

- Recalculate one line/month rate from CSV and compare with native DAX or the browser.
- Trace a quarantined source row, its finding and related accepted/excluded record.
- Diagram the one-to-many joins; explain why aggregating defects first matters.
- Run the L03 demonstration offline and inspect the three different linked deviation/action IDs.
- Explain a valid provider plan and why an invalid month grouping is rejected.
- Open the exact cited document and its source register. Explain what verification cannot prove.
- Review every example meeting line, then generate the weekly report; compare HTML and JSON.
- Explain all evaluation counts without adding overlapping tests or treating the final outcomes as general accuracy.

Use [interview questions](INTERVIEW_QA.md) for active recall. For exact reproducibility commands, use [technical guide](../../REPRODUCIBILITY.md).
