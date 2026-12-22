# Limitations

Final 5C.4 acceptance ran fresh Python 3.12.16 regression and integration checks; see [final results](TEST_RESULTS.md). No new paid or native Desktop test. Historical phase-labelled limitations below reflect their original dates; final status supersedes earlier pending acceptance statements. Native full-precision totals/slices, Desktop version, Python 3.11 and remote CI remain unestablished.

## Current acceptance boundary · v0.5C

- Chromium 141 on Linux covered selected desktop, laptop and 390-pixel views. Narrow tables intentionally scroll within their containers. The checks do not certify every device, screen reader, contrast combination or Windows configuration. Initial loading was observed through to an interactive page. No controlled slow-provider UX or human usability study was conducted.
- Owner-reported native Phase 5C.1 checks include 79 baseline DAX passes, interactions and refresh. The Back control failed; v0.5C2 changes only that visual. Its source was checked and the owner subsequently confirmed native Back navigation with filters retained using Ctrl+click. This is owner-reported acceptance, not independent native execution. Exhaustive native full-precision reconciliation remains unestablished.
- Structured responses support selected independent clauses, linked record dates and one monthly production series at a time. Arbitrary compound questions may still be misread. Use the evidence drawer to check filters. Past status cannot be calculated from current registers. The weekly report is fixed to the latest complete week.
- Ten simulated requests exercised the patch provider boundary. Five genuine owner evaluation files (including initial transport failures and the latest post-patch JSON) are retained. The final gpt-4.1-mini run produced six successful responses, five accepted selections, seven correct final applicable outcomes including the local refusal and one appropriate ambiguity fallback; mean latency ~2.24 s, cost unknown. The three prior invalid month grouping selections were corrected in this tested set, not in every possible wording. See [validation status](docs/portfolio/VALIDATION_STATUS.md) and [original JSON](verification/phase5c3/live-post-patch1-20261222-151258.json). No general accuracy or independent external evaluation is established.

## Scenario and platform

- All records are generated; they are not actual Novo Nordisk or other pharmaceutical company observations. The project is not a commissioned tool or evidence of actual field expertise.
- This is not a validated GxP, GMP, quality, batch-release or manufacturing system. No regulatory or compliance certification. A qualified human must review any proposed action.
- One fictional snapshot with configurable time boundaries; current-state statuses are not an event-sourced history. Historical as-of open/overdue counts cannot be reconstructed fully without additional events.
- Batch ID means a line-date-shift observation here; equipment is one associated equipment item, not machine-level downtime or full product/lot traceability.
- Recurrence is a heuristic based on category, line and time. Earliest records are left-censored; common root cause and intervention causality are unproven. No statistical significance or external benchmarking is claimed.
- Quarantined or missing rows may bias observed metrics. In particular, lower classified defect totals can be valid or can reflect a lost defect row; this model cannot distinguish them without a separate source of truth. No automatic imputation.
- Appended fault injection tests selected errors, not every real-world data issue. The input is strictly the specified UTF-8 CSV schema. It does not infer schema mappings or repair source systems.
- SQLite constraints supplement the ETL; arbitrary writes to the database are unsupported. Whole-run outputs are not transactionally committed. Use fresh output directories for failed/alternative runs.
- Dependencies indicate coordination only; no critical path analysis, scheduling optimisation or dependency status enforcement.
- The project owner reported rendering all five Power BI pages with matching visible baseline figures. Owner-reported native baseline, interactions and drill-through subsequently passed; the corrected Back action was subsequently owner-confirmed; full-precision native reconciliation remains unconfirmed. This release contains editable PBIP source.
- The standalone demo is a separate JavaScript implementation with embedded detail from this checkpoint. It does not update automatically when CSVs change. Run the demo builder after authorised changes. The native baseline tests are frozen to seed 42. A different scenario needs a new, independently reconciled baseline.
- The demo was reviewed at multiple Chromium viewport sizes. Physical mobile hardware and other engines were not assessed. No hosted site was published.

## Assistant and reporting

- The offline assistant uses rules and ranked quotations. It can miss paraphrases or misread a filter. Confirm the scope, evidence and denominators before relying on any result. It cannot infer causes or authorise an action.
- The 24 documents form a fixed fictional collection. Integrity checks detect changed files against the packaged hashes. These checks do not authenticate the publisher. Retrieval can omit relevant text. Read the underlying register when completeness matters.
- Optional live functionality covers intent selection, constrained brief generation and passage selection. Owner-confirmed genuine connectivity and bounded post-patch outcomes exist for gpt-4.1-mini; general provider quality and cost are unknown. Per-session limits reset and cannot enforce a global budget.
- Meeting extraction favours explicit labels and one item per line. Review all source lines for missed items. Ambiguous names, pronouns and relative dates require a person. CSV review flags record a local transcription check, with no identity verification or audit system.
- The weekly comparison is descriptive and uses complete Monday to Sunday periods. Suggested follow-ups use documented rules. There is no scheduler, email delivery or automatic update to a work register.
- The interface is intended for local use with synthetic inputs. It has no production authentication or multi-user controls. Use the supplied frozen data only.
- Passing regression cases demonstrate behaviour on those examples. No general accuracy, statistical improvement or workflow time saving has been measured.

## Phase 4A scope

- History is local to the active session. Context resolution uses the last successful turn, with limited support for pronouns, changes of scope and paraphrases. Check the displayed request and period. Reset when a prior filter is no longer relevant.
- Comparisons support two lines or two months per production measure. Broader multi-part analysis may need separate questions. Unsupported idioms can be missed. Interpretations and review prompts use local analytical rules.
- Live planning can misclassify intent even with valid parameters. Brief generation deliberately restricts prose to evidence-backed clauses and a bounded review question. No unconstrained generated statements are accepted. A provider may produce an invalid draft or refuse.
- The current live question is transmitted after opt-in. The application does not send files, chat history or the meeting workspace. Input checks are not a guarantee of redaction. Restrict use to synthetic material.
- All provider testing used injected responses. No real API call, live model assessment, comprehensive benchmark or final visual audit was performed. The user reported successful Windows launch and native rendering of the five Power BI pages before this phase. This release was tested locally in the development environment.

## Phase 4B interpretation

The 44 diagnostic and ten reserve cases are developer-authored synthetic examples, with separate expected values and no prior execution feedback on the reserve before its first run. Follow-ups within a thread are dependent. Retest results include fixes motivated by these questions. No general accuracy estimate, live model performance result, or productivity claim follows from them. The tests verify specified fields, citations and selected numerical statements. They cannot establish that all possible interpretations are correct.

The measured reference workflow is a local script using seven CSVs and spreadsheet-style arithmetic. The report builder performs additional validation and formatting. No analyst was timed. The existing Power BI files were checked structurally and against SQL. Native interaction and DAX execution evidence is still incomplete.

## Phase 5A limits

- The initial 43.4% main result missed the requested target. All main items subsequently became development cases. The eight reserve scenarios were withheld from execution, not created by a separate reviewer. Initial equality screens do not eliminate familiar language or entities. These results cannot establish general conversational accuracy.
- Structured filters coexist with the original rule-based router. Complex combinations, unsupported names, relative dates outside the documented periods and ambiguous pronouns can still be misunderstood. The previous completed quarter is supported. High-dimensional comparisons may require separate requests. An explicit paired request is preferable to an ambiguous list of measures.
- Evidence checks cover specified registers, explicit ISO dates, selected natural date formats, line citations, tested statements and conflict patterns. Contradictions outside these forms may be missed. Source integrity failures stop retrieval. The conflict fixture was synthetic and held in memory. There is no claim of an actual source conflict in the shipped data.
- The system retains local computation and constrained model selection. No genuine provider credential was configured during Phase 5A or Phase 5C.2 development. Neither the simulated outcome nor a successful local answer demonstrates live model quality. Input screening is a precaution. Never enter private data into a live application.
- Reporting measurements remain scripted computation only. For a future human comparison, define identical source packets, delivery templates, review requirements and error thresholds. Use matched alternative synthetic periods and counterbalance the order of manual and assisted preparation across reviewers. Time from opening inputs through independent sign-off including discrepancy resolution and rework. Record pass rates, missing records, incorrect figures and time for each participant and task. Compare paired completion times only alongside reviewed quality and publish the sample size, uncertainty and exclusions. No such study occurred here.

## Historical Phase 5C.3 outstanding

- No native Desktop execution or genuine paid requests were performed by the implementation environment. Native Back navigation is owner-verified; the bounded owner retest supports the tested patch 1 scenarios only. No native full-precision reconciliation, human study or fresh end-to-end Phase 5C.4 acceptance has been performed.
- Python 3.12.16 and Node 24.24.0 tested locally. Python 3.11 and remote GitHub Actions remain unrun; direct pinned packages have platform-dependent transitive dependencies.
- Credential and path scans are heuristic and not a security certification. A wheel without the source tree is not supported. No license chosen, no publication authorised.
