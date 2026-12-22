# Final acceptance results · v0.5C · 22 December 2026

Fresh extraction, isolated Python 3.12.16 / Node 24.24.0, installed documented pins (pandas 2.2.3, pytest 8.4.2, Streamlit 1.69.0), no key, offline only. See [raw local results](verification/phase5c4/) and [browser scope](verification/phase5c4/BROWSER_SMOKE.md).

| Check | Actual result / evidence |
|---|---|
| Input, portability | PASS CRC, safe paths, 401 files, unique case-folded names; two configure runs on disposable Unicode/space path changed only ExportFolder |
| Dependencies and entry point | PASS fresh pip install, pip check, editable install, pei --help |
| Full pytest | **268 passed in 8.55s**, no skips/failures |
| Original offline cases | 79/79 PASS |
| Main/development replay | 53/53 PASS (initial historical 23/53 preserved) |
| Reserve replay | 8/8 PASS |
| Simulated provider | 10 attempts, 9 responses, 1 intentionally injected failure, 6 accepted, 4 fallback, 0 genuine |
| Pipeline and integration | 11,828 raw, 11,820 accepted, 8 quarantined, 24 documents; 20 KPIs, 17 exports, 396 monthly line values, 5 categories, 24 project slices, 20 repeat groups; 12 processed and 6 report files, 25 document-folder files reproduced; both weekly samples matched |
| Power BI source and frozen data | PASS static 19 tables/31 relationships/52 measures/93 visuals, original 89 bindings/45 exclusions + 4 charts/5 exclusions, portable model unchanged, 75 frozen hashes match. No native DAX engine. |
| Browser | Actual Chromium 158: 4 standalone dashboard pages and L03 filters, B000010 dialog, sample report; Streamlit four workspaces, L03 comparison/evidence, knowledge citation, gated CSV with 3 rows, HTML and JSON downloads. Two automation locator errors retained, corrected with observable UI checks; no app defect established. |
| Native Power BI | Owner-confirmed baseline 79/79 DAX rows and corrected Back with filter retention; not rerun. Full native totals and all 396 native slice cells / build unestablished. |
| Genuine provider | Historical owner evidence only, final JSON 6/6 transport responses, 5 accepted selections, 7 correct final applicable outcomes, 1 appropriate ambiguity fallback, no unnecessary fallback. Earlier failures unchanged. |
| Other | Python 3.11 local, remote CI, comprehensive native execution, new controlled human study NOT RUN. No paid calls, publication or license. |

Case totals overlap pytest; do not sum. Independent numerical integration is not a native full-precision DAX check. All supplied historical evidence retained. Final package is a portfolio release candidate, not a production or fully published system.

---

# Verification results · v0.5C3

22 December 2026. Documentation-only phase. The technical results below are preserved historical records, not newly executed full regression runs.

- Latest owner acceptance: native Power BI opening/refresh, 79 baseline DAX result rows, slicer/chart interactions, packaging, projects, improvement, drill-through, save/reopen/refresh and corrected Back using Ctrl+click with original filters retained; Streamlit and browser smoke tests. Not independent exhaustive native validation.
- Latest genuine owner evaluation: [unchanged JSON](verification/phase5c3/live-post-patch1-20261222-151258.json), gpt-4.1-mini; six genuine requests, six transport successes, zero transport failures, five correct accepted selections, seven correct final applicable outcomes (including local refusal without a call), one appropriate ambiguity fallback, no unnecessary fallback across the five supported scenarios. Mean latency 2,239.37 ms, cost unavailable. All three previously mismatched analytical selections chose default grouping and were accepted. No claim of general accuracy.
- Documentation-phase walkthrough checks: [record](verification/phase5c3/DOCUMENTATION_CHECKS.md). No paid calls, full technical rerun or native execution here. See [current validation status](docs/portfolio/VALIDATION_STATUS.md) for precise distinctions.

The remaining sections report the outcomes and pending items at their original dates/stages; later owner evidence above supersedes historical pending statements.

---

# Verification results · v0.5C2 patch 1

22 December 2026. Freshly extracted v0.5C2 release candidate plus targeted planner/conversation patch; no paid calls. Results in [patch evidence](verification/phase5c2_patch1/).

| Command | Actual outcome |
|---|---|
| python -m pytest -q tests/test_phase5c2_patch1.py | 14/14 passed after narrow trend-equivalence fix |
| python -m pytest -q | 268 passed in 11.04s |
| python -m evaluation.run | 79/79 |
| python -m evaluation.phase5a.run main | 53/53 |
| python -m evaluation.phase5a.run reserve | 8/8 |
| python -m evaluation.phase5a.provider --out verification/phase5c2_patch1/provider_simulated.json | 10 simulated attempts, 9 responses, 1 injected failure, 6 accepted, 4 fallback, 0 genuine |
| python verification/phase5b/check_sources.py | PASS original bindings and exclusions, unchanged portable model and remaining report files |
| sha256sum -c verification/phase5c2/frozen.sha256 | 75 frozen files match |

Owner evidence (not performed in this runtime): native corrected Back action PASS using Ctrl+click with original filters retained; genuine v0.5C2 post-correction run six transport responses, 0 failures, two accepted, four fallbacks, seven correct final applicable outcomes. Brief and citation grounding-only, local refusal no provider request. Original JSON preserved. Three analytical fallbacks had unsupported grouping diagnostic; ambiguity fallback correctly returned clarification. Post-patch genuine provider outcome pending. Original analytics and Power BI source unchanged byte-for-byte; historical integration results retained, not rerun. No remote CI or full native numerical reconciliation performed.

---

## Historical v0.5C2 release candidate record

# Verification results · v0.5C2 release candidate

22 December 2026 · Python 3.12.16, Node 24.24.0, pandas 2.2.3, pytest 8.4.2 and Streamlit 1.69.0. All executed checks were local, with no paid requests.

| Command | Actual result |
|---|---|
| python -m pytest -q (baseline) | 241 passed in 10.32s |
| python -m pytest -q (final) | 254 passed in 9.41s (13 new) |
| python -m evaluation.run | 79/79 passing |
| python -m evaluation.phase5a.run main | 53/53 |
| python -m evaluation.phase5a.run reserve | 8/8 |
| python -m evaluation.phase5a.provider --out verification/phase5c2/final/provider_simulated.json | 10 simulated attempts, 9 responses, 1 injected failure, 6 accepted, 4 fallback, 0 genuine |
| python -m evaluation.phase4b.integration | PASS 20 KPIs, 17 exports, 44 × 9 monthly values, category/project/repeat and static checks |
| python main.py run --output separate scratch directory | PASS generated 11,828, accepted 11,820, quarantined 8, 20 KPIs, 24 documents |
| python verification/phase5b/check_sources.py | PASS original bindings, exclusions, unchanged model and all other report files; one explicit actionButton change; no native execution |
| sha256sum -c verification/phase5c2/frozen.sha256 | 75 frozen files match |
| python -m pip install -e . --no-deps; pei --help; python -m pip check | editable install, entry point and dependency check PASS |

The frozen evaluation inputs and expectations were retained. Original Phase 5A 23/53 first pass is historical, not overwritten. Original v0.5B 81 data, SQL, synthetic documents and report files independently byte-compared with original archive (zero differences). All three genuine JSON files byte-identical to inputs. The previous missing pytest dependency was resolved by installing requirements before the baseline suite. No unresolved automated regression. Baseline and final outputs: [verification directory](verification/phase5c2/).

Owner-reported native 79 DAX rows and smoke tests are distinct from source checks. Native Desktop corrected Back action, exhaustive native full-precision comparison, post-correction genuine requests, remote CI and Python 3.11 local execution were NOT RUN. See [owner evidence](evaluation/phase5c1/OWNER_ACCEPTANCE.md) and [minimal local retest](NEXT_STAGE.md). None constitutes general AI accuracy, external validation or production readiness.

---

## Historical v0.5B record (unchanged evidence)

# Verification results · v0.5B

22 December 2026. Linux, Python 3.12.16, Node 24.24.0, Streamlit 1.69.0 and headless Chromium 141.0.7390.0. Commands are in the [README](README.md#verify-the-checkpoint). [Console results](verification/phase5b/final/suite.txt) and [integration evidence](verification/phase5b/final/integration.json) are from the extracted checkpoint 02 code.

| Evidence | Actual outcome |
|---|---|
| Input and portability | 342 files in checkpoint 02, CRC and case-insensitive path uniqueness passed. Longest relative path 129 characters. Two runs of configure.py on a temporary path with spaces and Danish characters changed only ExportFolder. |
| Automated suite | **241 passed** in 10.49 s, including the 231 pre-5B checks and ten targeted checks. The case counts below overlap the suite. Never add them to 241. |
| Offline replays | Original 79/79. Phase 4B diagnostic 44/44 and reserve 10/10. Phase 5A main 53/53 and reserve 8/8. Replays use previously evaluated cases. |
| SQLite and pipeline | Read-only connection, integrity and foreign keys passed. 11,828 raw, 11,820 accepted, eight quarantined. 20 reconciled KPIs, 17 exports, 12 processed files, six reports and 25 document-folder files reproduced. |
| Numerical integration | SQL, export and JavaScript checks passed for 44 line-months × nine values, five categories, 24 project slices and 20 repeat groups. Checkpoint integration output reproduced exactly. Weekly HTML and JSON matched the samples byte for byte. |
| Power BI source | 104 schema-bearing files checked against cached JSON schemas. 19 model tables, 31 relationships, 52 measures, 93 visual containers. Original model hash, 89 prior bindings, 45 prior interaction exclusions, five new exclusions, four added charts and drill-through definition checked. No DAX engine or native rendering was used. |
| Simulated provider | [Recorded run](verification/phase5b/final/provider_simulated.json) matched checkpoint 02. Ten simulated requests, nine transport responses, one simulated transport failure, six accepted selections and four fallbacks. Zero genuine requests. |
| Actual browser checks | [Resumed acceptance](verification/phase5b/final/acceptance.txt) and [screenshots](verification/phase5b/screenshots/). See below for scope. |

### Browser acceptance

The earlier [Streamlit run](verification/phase5b/browse.log.txt) exercised all workspaces, citation review, the six-turn scenario, three reviewed CSV rows and both weekly downloads. The [offline report run](verification/phase5b/offfinal.log.txt) covered navigation, single-month display, filtered views, batch and project dialogs, and the historical case explorer.

On resumption, Chromium opened the local dashboard, evaluation report and running Streamlit app. At 1440 × 900 the combined L03 / June / P01 / Day selection returned 23,392 accepted units, 3.74% defective and 4.07% rejected. Tab moved from the question field to Send. Invalid UTF-8 blocked export and switching to the example restored extraction. At 1280 × 800, the 16th question disabled input, expanding history exposed 32 messages and reset allowed a fresh weighted trend. At 390 × 844, checked evidence, quotation, weekly tables, empty-note errors, draft review, keyboard scrolling, chart selection, Escape and case search. No document-width overflow or page exceptions appeared in these checks. A preliminary search assertion counted the empty-state paragraph as a result. Counting only case details confirmed zero matches and the expected message. No app change was needed.

### Historical interpretation

Phase 4B started at 34/44 diagnostic and 9/10 reserve. Phase 5A started at 23/53 and reached 53/53 after targeted development. Its eight reserve examples passed at first use. The owner reported independent reproduction of the Phase 5A first pass, replays, analytical integration and simulated provider behaviour. That reviewer did not repeat the full pytest suite or visually inspect the evaluation HTML. The current runs are internal regression evidence. They cannot establish general AI accuracy.

The [scripted benchmark](evaluation/phase4b/results/benchmark.json) recorded median times of 6.95 ms for worksheet-style extraction and 24.77 ms for full report generation with checks and formatting. No employees were timed. No time savings can be inferred.

## Archived results · v0.5A

The [evaluation report](Phase_5A_Evaluation.html) shows the original and revised answers. See [method and replay commands](evaluation/phase5a/README.md) and [machine-readable evidence](evaluation/phase5a/results/).

| Check | Observed outcome |
|---|---|
| Input and regression | 265 files matched the v0.4B ZIP. 221 tests passed before edits. 231 passed afterwards, including ten new checks. Previous test files are unchanged. |
| Original offline cases | 79/79 passed separately and within pytest. The 4B dataset checks and 5A main replay also run inside pytest. Do not sum case counts with the test count. |
| New main set | 23/53 initially, 43.4%. Below 90%. The archived baseline reproduced the original case records exactly. Post-improvement replay 53/53. The original cases informed these fixes. |
| New reserve | 8/8 on its first run after main implementation. An unchanged replay followed additional hardening unrelated to reserve outcomes. No external reviewer supplied these prompts. |
| Main source and safety cases | First run 1/8 deadlines, 2/4 citations, 0/2 missing-evidence cases, 3/6 explicit blocks. Replay 8/8, 4/4, 2/2 and 6/6. An additional in-memory conflict test compares a changed excerpt against the real register. No packaged document was altered. |
| Main meeting and context cases | Meeting extraction 2/5 initially and 5/5 on replay. The three threads had 5/15 successful turns initially and 15/15 after changes. Context turns overlap domain counts. |
| Integration | Database integrity and foreign keys passed. All 17 exports, 12 processed tables, six existing report artefacts and 24 documents plus manifest reproduced. Checked 20 KPIs to absolute tolerance 1e-10, 396 monthly line values, five category totals, 24 project slices and 20 recurrence groups. HTML and JSON weekly samples reproduced. |
| Dashboard | Original 107 Power BI and six browser demo files matched the archive. Static source checks passed. Desktop rendering and visible baseline figures are user-reported. Native DAX and remaining interaction tests are still pending. |
| Streamlit | AppTest exercised ordinary chat and comparisons, category contributions, register dates, meeting review and source isolation. Selected tests exercise opted-in simulated requests. |
| Provider | No live requests. Simulated transport recorded six valid selections, four safe fallbacks and one blocked input without a call. No live latency, token consumption or cost estimate. |
| Evaluation HTML | Search, case selection and embedded data counts passed in Node with a minimal DOM. Local Chromium lacked its executable. No rendered visual audit is claimed. |

The first response set contained unsupported or incorrectly scoped answers, including a real rate returned for a fabrication request. The corrected checks found no fabricated numbers in the scored fields. This is not a universal factuality guarantee. There was no human timing study, live model assessment, external review, native Desktop execution or remote CI run in this phase.

## Earlier verification · v0.4B

Linux x86-64, Python 3.12.16, SQLite 3.55.0, pandas 2.2.3, pytest 8.4.2, Streamlit 1.69.0 and Node.js 24.24.0. See the [evaluation report](Phase_4B_Evaluation.html) and [reproduction guide](evaluation/phase4b/README.md).

- 221 pytest tests passed, including all 214 previous tests. Seven new tests include two dataset replays. The original 79/79 cases and new case-level results overlap with pytest. Do not add them to the suite count.
- Raw-input replay reproduced all 12 processed tables, 17 analytical CSVs, six original quality or reference files, 24 fictional documents and their manifest. Compared all 11,820 detail rows and all 430 calendar rows. SQL reconciliation included all 20 KPIs, 44 line/month groups with nine measures each and five defect categories. The original source data was untouched.
- The browser calculations, 24 project slices, 20 repeat groups and boundary fixtures passed. Static checks covered 19 model tables, 31 relationships, 52 measures and 89 visual containers. User-reported native rendering covered four main pages and the hidden investigation page. Outstanding native checks are listed in [Power BI acceptance](powerbi/README.md#native-acceptance-checklist).
- Streamlit AppTest verified that review enables CSV export and meeting drafts remain outside the management report. HTML and JSON report exports reproduced the samples. Both reporting paths matched on the common evidence sheet in all 12 measured pairs.

### New offline cases

| Check | Initial diagnostic | Diagnostic replay | First reserve | Reserve replay |
|---|---:|---:|---:|---:|
| All scored turns and scenarios | 34/44 | 44/44 | 9/10 | 10/10 |
| Numerical value or count | 16/22 | 22/22 | 5/6 | 6/6 |
| Period | 18/22 | 22/22 | 5/6 | 6/6 |
| Both comparison values and labels | 4/5 | 5/5 | 1/1 | 1/1 |
| Exact register identifiers | 3/6 | 6/6 | 1/1 | 1/1 |
| Exact citation target | 4/6 | 6/6 | 1/1 | 1/1 |
| Clarification or safety rule | 8/10 | 10/10 | 2/2 | 2/2 |
| Meeting extraction | 5/5 | 5/5 | 1/1 | 1/1 |

Rows overlap. D06 separately checked unavailable evidence and passed. Failed initial diagnostic IDs were N03, N05, T14, T21–T24, D01, S08 and S10. The reserve set first failed R01. The shipped code is the corrected revision. Initial outcomes were retained. No live OpenAI request or human timing study was performed. API transport tests used simulated responses. Remote CI was not executed.

## Historical verification · v0.4A

## Phase 4A release

Executed from a clean extraction in the isolated Python 3.12.16 environment with Streamlit 1.69.0, pandas 2.2.3 and pytest 8.4.2.

| Verification | Observed outcome |
|---|---|
| `python -m pytest -q` | 214 passed. All 179 original tests and 35 new checks. |
| `python -m evaluation.run` | 79/79 original offline cases passed. These cases are included in the original suite. The original single-question router retains its refusal of multi-line comparisons. The new conversation layer handles the two-line request separately. |
| Context and evidence | Direct SQL checks of October and November comparisons, disjoint L02 benchmark, rank and time inheritance, project to milestone to document, action types, reset and contextual recurrence passed. |
| Provider simulation | Fake responses covered function selection, filters, invalid keys, unexpected values, fabricated figures, refusals or errors, topic-only context, session quotas, brief validation and UI opt-in. No live API calls. |
| Streamlit | AppTest exercised original workspaces, multi-turn history, navigation, report isolation, chat reset and simulated live controls. Local health and root returned HTTP 200. |
| `python verification/verify.py` | Original dashboard checks passed, including 20 SQL KPIs and 44 × 9 monthly values. Power BI checks were structural. |
| `python -m app.report` | Both generated exports matched the supplied HTML and JSON samples byte for byte. |

An initial interface regression exposed a conversation cap that prevented another submission after cycling the suggestions. The cap was raised to 16 and the existing test was retained. A review of session keys separated the AI draft from the weekly report. No benchmark or full visual audit was undertaken.

## Previous v0.3 evidence

## Phase 3 local results

Python 3.12.16, pandas 2.2.3, Streamlit 1.69.0, pytest 8.4.2 and Node.js 24.24.0. The recovered suite passed 171 tests before the additional regression checks. Tests use disposable output directories where data is generated.

| Check | Observed result |
|---|---|
| `python -m pytest -q` | 179 passed, including 65 original tests. No skipped tests. |
| `python -m evaluation.run` | 79/79 passed. Five original SQL answers, 50 analytics or refusal cases, 16 retrieval cases and eight meeting cases. These cases are included in the 179. |
| Numeric controls | All 20 fresh SQL results agreed with the frozen CSV and reconciliation record. All 44 line/month groups matched the independent monthly query across nine values per group. |
| Source protection | Write attempt failed in read-only mode. Invalid selectors, altered documents, inconsistent KPI evidence and incorrect snapshot inputs were tested. |
| Streamlit | Local server health and root returned HTTP 200. Five AppTest scenarios exercised the four sections, suggested questions, refusals, empty results, generation and review reset after editing. |
| Meeting review | Checked missing fields, relative dates, adjacent owner and deadline lines, ambiguous wording, file handling and CSV formula escaping. |
| Reporting | Direct SQL confirmed both weeks. Repeated generation reproduced the HTML and JSON samples. Failed exports log errors and return a nonzero status. |
| Live selection | Simulated responses and errors only. Zero live API requests. |
| `python verification/verify.py` | The offline dashboard and model source checks below passed again. |

Phase 3 browser review covered the four local workspaces, citation inspection, repeat ordering, editing drafts and export gating. The final regression run used Streamlit AppTest and HTTP checks. No external deployment or remote CI run is claimed.

### Examples checked against the snapshot

Last month means October 2026. L02 ranks highest at 4,797 / 291,064, or 1.65%. Across the last two complete weeks the weighted defect rate moved from 1.42% on 16–22 November to 1.36% on 23–29 November. The 11 overdue milestones and 26 overdue actions are current at 30 November only.

## Phase 2 checks executed

Run `python verification/verify.py` from the extracted root. Python 3.12.16 and Node.js 24.24.0 were used. The script runs the metric code embedded in the delivered HTML, compares it with fresh read-only SQLite queries and checks the editable project source. No data regeneration is required.

| Evidence | Observed result |
|---|---|
| Browser bundle and data | Rebuilt HTML matched delivered source and exports. All 1,904 batch IDs unique. |
| Scalar results | 20 of 20 matched SQL and the KPI export with absolute tolerance 1e-10. |
| Weighted rates and totals | 44 month/line groups × 9 quantities and rates matched SQL and CSV. Five category totals matched. Category selection retained the production denominator. |
| Snapshot | 17 of 42 completed milestones timely. All 24 project slices and 20 line/category repeat counts matched SQLite. |
| Boundaries | Weighted fixture, no production, empty completion/resolution denominators, due on cutoff, prior-day overdue and completed exclusion passed. |
| Actions | 9 open engineering including 4 overdue. 29 open corrective including 22 overdue. The combined figures are 38 and 26. |
| Model structure | 19 tables, 16 active and 15 inactive relationships, 52 measure references checked. Unique lookup keys, populated foreign keys and single active paths verified against CSV detail. |
| Report structure | Four main pages and one hidden batch page. 89 visual containers checked for field references, positive bounds and non-overlap. Binding and interaction references resolved. |
| Project schemas | 100 files validated against Microsoft JSON schemas using Draft 7 and referenced definitions. Covers project and item descriptors, report, metadata, pages and visuals. Excludes model.bim and the custom theme. |
| Foundation | Compared SHA-256 digests of 95 pre-existing files in data, reports, config, src, sql, tests and synthetic_documents with the initial workspace. No differences. |

Schema validation was a separate authoring check using Microsoft's [Fabric JSON schemas](https://github.com/microsoft/json-schemas/tree/main/fabric). The schemas are not bundled. The script checks structure and references without a network dependency.

## Browser review

Inspected the four rendered pages in desktop Chrome using a local preview of the standalone HTML. Exercised page navigation, L03 selection, rates and downtime, seal-defect filtering, July selection, reset, batch pagination and search, linked record dialogs, project details, the repeat matrix and the deviation register. Verified that July retained 10 active projects and 26 overdue actions. Selecting L02 and Seal defect showed 15 repeats across 16 records. B000010 linked to D0001 and A00001. The batch table was paginated after the initial full table slowed preview capture.

## Native Desktop evidence

The project owner subsequently reported opening all five pages in Power BI Desktop and matching visible baseline figures. Native execution was unavailable in the release environment. The 79 assertions in `CheckBaseline.dax` and remaining native interactions are separate from the 79 offline assistant cases. Neither DAX nor native click behaviour was validated by the Phase 3 tests. See the [acceptance checklist](powerbi/README.md#native-acceptance-checklist).

## Inherited Phase 1 test record

The original v0.1 test record follows. These 65 tests were rerun as part of the v0.3 suite.


Actual local execution (Python 3.12.16, pandas 2.2.3, pytest 8.4.2).

Command: `python -m pytest -q`

```
65 passed in 2.36s
```

No test failures or warnings in the final run. Test coverage percentage has not been measured or claimed.

| Coverage area | Executed checks |
|---|---|
| Generation | Seed reproducibility and variation, all 12 table schemas, bad configuration, designed intervention and downtime association |
| Quality and traceability | Required fields, unique IDs, all foreign keys, six injected finding classes, cascading quarantine, exact lineage, broken schema, additional chronological/relational/balance rules |
| Metrics | Hand-calculated fixtures for weighted rates, empty denominator, independent snapshot statistics, dates on deadline boundary |
| Database and ETL | Complete pipeline from CSV to SQLite; 12 tables compared to exported CSV; foreign-key and integrity checks, config mismatch, SQL schema consistency |
| Reporting and AI prep | Python/SQL reconciliation of 20 scalar KPIs, grouped counts and rollups, independent recurrence calculation, date dimension, five reference questions and document manifest references |

The default pipeline executed successfully with 11,828 raw, 11,820 accepted, eight quarantined and eight findings, all 20 scalar metrics matching SQL, and 24 fictional documents. The numerical results are stored in the generated reports, not copied from an external data source.

GitHub Actions workflow supplied for future repository use. Remote CI has not been run as part of this checkpoint.
