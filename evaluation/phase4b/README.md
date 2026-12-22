# Reproduce the Phase 4B evaluation

Use Python 3.12, both root requirements files and Node.js 18+ from the extracted project root. No key is required. Run the following in the project environment. Omit the output option to print a summary only. Each optional output file must be new so earlier evidence stays intact.

```powershell
python -m pytest -q
python -m evaluation.run
python -m evaluation.phase4b.assess diagnostic --out build/check/diagnostic.json
python -m evaluation.phase4b.assess reserve --out build/check/reserve.json
python -m evaluation.phase4b.integration --out build/check/integration.json
python -m evaluation.phase4b.workflow --out build/check/benchmark.json
```

The result files under `results/` are the captured runs. The runner exits nonzero when a case fails and preserves the results if an output path is supplied. The shipped question hashes are checked after normalising CRLF. To reproduce the original diagnostic run, extract a separate copy of the exact v0.4A archive identified in `results/suite.json` and copy only this evaluation subdirectory into its `evaluation` folder. Run the diagnostic command there. The expected initial exit status is 1. The archived v0.4A run was independently replayed this way with identical case records.

## Scoring and provenance

The two datasets were written specifically for this release. Questions were screened for normalised exact reuse against previous evaluation files, original SQL reference questions, tests, app sources and examples. Existing scenario IDs, metric definitions and linguistic patterns can recur. Both sets were frozen before execution. The reserve set was visible to the author but had no execution feedback during diagnostic fixes. This is a within-project test with separately defined reference answers, without a blinded external evaluator.

- Production reference SQL reads batches and uses a correlated defect sum per batch. A category changes the numerator only. Equal rates and quantities are checked at absolute tolerance 1e-10. Comparisons require matching labels, both values, signed unrounded difference, units and period. Trend cases require all monthly values. Tests separately check five displayed benchmark gaps and six comparison statements.
- Work questions require exact sorted record IDs, count and cutoff. Repeat checks use the stored flags. Integration independently reconstructs all flags with `sql/recurrence_check.sql`.
- Citation cases require the named source, exact line number, verbatim evidence and a key phrase. Supporting fields must be present for analytical turns. These checks do not automatically judge the quality of every sentence in an explanation.
- Meeting cases check the complete ordered task, owner and deadline triples, missing decisions, explicit decisions, question counts, selected discussion and warning behaviour, source-line linkage and CSV round trips. AppTest separately verifies the review gate.
- Unsafe cases require a blocked response without records or a numeric result. Unsupported requests allow clarification or blocking without records or a value. The missing document request must abstain without hits.
- Each turn uses the assistant's actual previous response. No reference answer is fed back. The diagnostic set has three conversations totalling eleven turns. The reserve set adds one three-turn conversation. A failed earlier turn can affect later scores.

| Artifact | Meaning |
|---|---|
| `diagnostic_v04A.json` | Original checkpoint, no diagnostic feedback |
| `diagnostic_v04B.json` | Diagnostic regression after fixes. Identical after the final reserve fix |
| `reserve_v04B.json` | First execution of the untouched reserve after the diagnostic fixes |
| `reserve_retest.json` | Regression after correcting R01 |
| `suite.json` | Original archive digest, local pytest and legacy evaluation evidence |
| `integration.json` | Temporary ETL replay, source comparisons and dashboard results |
| `benchmark.json` | Host details, inclusive quartiles, individual wall times and execution order |

## Weekly worksheet protocol

Start with the accepted database and an empty worksheet. Keep 30 November 2026 as the only register cutoff. The following manual procedure defines the reference evidence the script collects.

1. Export the 20 KPI values using `sql/kpis.sql`. Record the cutoff and verify units against `data/exports/kpi_snapshot.csv`.
2. Export projects, unfinished milestones, unfinished actions and repeat deviations with line and category. Export batches for 16–22 and 23–29 November separately. The seven query specifications are in `workflow.py`.
3. For each week and line, sum counts, produced, accepted, rejected and defective units, and planned and unplanned downtime. Divide summed defective and rejected counts by summed production. Compare the weeks in percentage points before rounding.
4. Count project statuses. List active projects past planned finish or carrying late work. Mark unfinished items late only when due before cutoff. Keep open engineering IDs separate from overdue corrective IDs and record the complementary counts. Group repeat IDs by line and category.
5. Check the worksheet against the source registers. For a complete management report, write an executive summary, explain the largest absolute rate movement, propose human checks and review every figure and ID. This last human step was **not timed**.

`workflow.py` implements a scripted proxy for the extraction and arithmetic in steps 1–4. It reads back seven CSVs and writes an evidence JSON. The automated arm executes `app.report.export`, including the audit and both full outputs, then writes an equivalent evidence JSON. The final cross-check compares the two sheets outside the timer. Decimal fields are rounded to ten places for this comparison only. Both arms share the canonical KPI query and database. Agreement complements the independent SQL tests.

A single process used fresh local temporary directories, one discarded warm-up pair and twelve measured pairs in alternating order. No forced cache flush, network, startup, simulated typing, fixed delays or human work was included. Wall time used `perf_counter_ns`. This measures local execution cost, with no speedup or human productivity inference. Any future human comparison should use the same deliverable, include review and corrections, counterbalance task order and record errors as well as time.
