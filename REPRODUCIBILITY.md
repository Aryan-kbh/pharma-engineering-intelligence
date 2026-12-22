# Reproducibility and historical technical detail

**An independent, fictional pharmaceutical packaging engineering decision-support project.**
**Technical baseline v0.5C2 patch 1 (preserved in v0.5C) · Synthetic snapshot through 30 November 2026**

A reproducible data foundation for centralising packaging operations, quality investigations, engineering projects and follow-up actions. Built as a portfolio proof of concept for a data visualisation and AI student-worker role in packaging engineering. It is not affiliated with Novo Nordisk, does not use company data, and is not a validated production or quality management system.

## Phase 5C.2 | Choose a starting point

| Goal | Open |
|---|---|
| See the decision workflow | [L03 engineering review](DEMONSTRATION.md) and [browser screenshots](verification/phase5b/screenshots/) |
| Run a local demonstration | [Windows setup](#run-locally-on-windows) or the fully offline [dashboard](demo/Engineering_Explorer.html) |
| Verify the editable report | [Desktop setup and owner checks](powerbi/ACCEPTANCE.md) |
| Check the evidence | [Tests](TEST_RESULTS.md), [limitations](LIMITATIONS.md) and [changes](CHANGELOG_5C2.md) |

Phase 5B recorded 241 passing tests; see [current verification](TEST_RESULTS.md) for the new regression results. The owner confirmed corrected native Back navigation with retained filters. The genuine v0.5C2 evaluation returned seven grounded/correct final scenario outcomes, two accepted selections and four fallbacks. Patch 1 targets the recurring date-filter versus grouping mismatch; the owner retest passed the targeted scenarios. See [current validation status](docs/portfolio/VALIDATION_STATUS.md). No key is required for offline workflows.

## Start here

Open the [sample management report](samples/Engineering_Review_2026-11-30.html) in a browser to see which projects need follow-up and which actions are overdue. The [interactive dashboard](demo/Engineering_Explorer.html) works offline too. Extract the whole ZIP before launching the assistant.

### Run locally on Windows

From the extracted folder containing `streamlit_app.py`, run these PowerShell commands. Python 3.12 is the tested version. Initial package installation needs internet access.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-app.txt
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

Open the local URL printed by Streamlit. Stop with Ctrl+C. On macOS or Linux use `python3.12 -m venv .venv` and `.venv/bin/python`. The supplied snapshot is ready to use. No database build or API key is required. Direct dependencies are pinned to the tested versions; transitive dependencies may vary by platform. Launch Streamlit from this extracted source tree; no separate package installation is necessary. For the optional console entry point, use an editable source installation: python -m pip install -e . and pei --help from the extracted root. The PEP 440 package version is 0.5rc2 (unchanged technical baseline; final portfolio release label v0.5C); a standalone wheel without the source tree is not a supported distribution. Use a separate output directory for pipeline runs to avoid changing the frozen snapshot.

### Try a conversation

In **Engineering intelligence**, enter these questions in order. Use Send after each one.

1. “Compare defect rates for L02 and L03 in October.”
2. “How about November?”
3. “Why does this matter?”
4. “Show PR010.”
5. “Which milestones are overdue?”
6. “What did the team decide?”

Open the source panel to check scope, records and citations. Reset chat to clear the conversation. The default offline mode uses local rules and verified data. The [live setup guide](app/README.md#optional-openai-setup-on-windows) explains how to opt into model-assisted intent selection and constrained review briefs. No live API request was made during Phase 5C.2 implementation; owner-provided earlier genuine results are separately retained.

### Walk through one engineering review

1. **Engineering intelligence** · Ask “Which packaging line had the highest defect rate last month?” Check the October numerator and denominator for L02. Then ask “Which projects need follow-up?” and inspect PR010.
2. **Knowledge assistant** · Ask “Which milestones are open on PR010?” Expand a citation to verify the register. This workspace quotes the source and offers optional live evidence selection.
3. **Meeting intelligence** · Process the included meeting example. Review each task against its source line, confirm the relative deadline with a person and leave unknown fields unspecified. Mark every row reviewed to export the CSV.
4. **Weekly reporting** · Generate the report and download HTML for review or JSON for analysis. Production compares two complete weeks. Project and action counts describe 30 November only.

See the [assistant guide](app/README.md) for supported questions, limits and optional live settings. Use fictional material only.

### Generate a report without Streamlit

```powershell
py -3.12 -m app.report --output build/weekly
```

This command uses the Python standard library. Reruns replace the two dated exports in the chosen directory. Logs go to standard error. Exit code 1 indicates a reporting failure. Treat both exports as a single delivery and check the completion log before sharing them.

## Verify the checkpoint

Use a fresh extraction and the environment created above. Install Node.js 18+ for the dashboard checks. Run the portable model check **before** configuring Power BI Desktop. The integration command includes the original static and browser calculation checks.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-app.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m evaluation.run
.\.venv\Scripts\python.exe verification\phase5b\check_sources.py
.\.venv\Scripts\python.exe -m evaluation.phase4b.integration
.\.venv\Scripts\python.exe -m evaluation.phase5a.run main
.\.venv\Scripts\python.exe -m evaluation.phase5a.run reserve
.\.venv\Scripts\python.exe -m evaluation.phase5a.provider --out "build\mock-$(Get-Date -Format yyyyMMddHHmmss).json"
```

The evaluation runner lists a subset of the pytest suite by case ID. The integration command compares embedded JavaScript calculations with SQLite. The provider command uses simulations. For an optional genuine run, follow the [secure Windows procedure](evaluation/phase5a/README.md#optional-genuine-openai-verification-on-windows). See [test results](TEST_RESULTS.md) for scope.

## Explore the report

Open [Engineering Explorer](demo/Engineering_Explorer.html) in a browser after downloading or extracting the files. It runs offline with the accepted records embedded. No installation or server is needed. The [Power BI project](powerbi/README.md) contains four editable main pages and a hidden batch investigation. The owner reported opening, refreshing, interactions and 79 native DAX baseline passes; the corrected Back action is owner-confirmed; exhaustive full-precision native reconciliation remains unconfirmed.

**Three places to start**

- On Overview, select L03 and compare its monthly rates. On Packaging, the weighted rate moves from 3.42% before July to 1.54% from July. The shift is part of the simulation.
- In Projects, open PR010 and review the three missed gates alongside the planned prerequisite PR009. The edge flags a coordination question, without establishing why delivery slipped.
- In Improvement, select L02 and Seal defect. Fifteen of sixteen deviations are repeats. Open the register to review the individual records. Across the portfolio 22 of 26 overdue actions are corrective and four are engineering work.

## Historical Phase 5A evaluation

Open the [Phase 5A evaluation report](Phase_5A_Evaluation.html) to explore the first answers, corrections and source evidence. The starting system passed 23/53 new cases, below the target. The development replay passed 53/53. The separate reserve passed 8/8 on first use. These are internal synthetic checks. At v0.5A all 231 automated tests passed locally. No live OpenAI requests were made.

The [reproduction guide](evaluation/phase5a/README.md) contains exact offline commands, an optional private PowerShell procedure for up to six billable test requests and instructions for independent reviewers. Also see the [change log](CHANGELOG_5A.md) and [handover](NEXT_STAGE.md). The launch instructions below still apply.

## Historical Phase 4B evaluation

Read the [evaluation report](Phase_4B_Evaluation.html) for the initial failures, corrected results and scripted weekly reporting measurements. The [reproduction guide](evaluation/phase4b/README.md) links the two frozen sets and the captured evidence. The 221 tests passed locally. The first reserve run passed nine of ten cases. The tenth passed after a scope correction. At Phase 4B live model validation and a human time study were pending.

## Optional Phase 1 reproduction

Python 3.11–3.12 support target; verified locally with Python 3.12.16 and pandas 2.2.3. The 3.11 CI matrix is configured but not yet remotely executed. No credentials, OpenAI subscription, Docker or database service are needed.

```powershell
# Windows PowerShell, from the extracted repository
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py run --output demo_run
python -m pytest -q
```

On macOS/Linux, create the environment with `python3 -m venv .venv` and activate using `source .venv/bin/activate`; the remaining commands are the same.

```bash
# Optional: generate only, then ingest the saved CSVs
python main.py generate --output demo_run
python main.py process --output demo_run
# Regenerate in an alternate output directory, retaining the delivered snapshot
python main.py run --output demo_run
# Use a modified JSON configuration
python main.py run --config config/default.json --output demo_run
```

Running in the repository overwrites generated outputs. Use a new output directory to keep alternative scenarios separate. The pipeline is deterministic for the same configuration and supported runtime. See [ARCHITECTURE.md](ARCHITECTURE.md) for traceability and failure behavior.

## Verified baseline

| Evidence | Value |
|---|---:|
| Synthetic raw / accepted records | 11,828 / 11,820 |
| Quarantined records / findings | 8 / 8 |
| Analytical source tables | 12 |
| Batch-shift observations | 1,904 |
| Packaging lines / equipment | 4 / 8 |
| Defect category observations | 9,519 |
| Deviations / actions | 125 / 145 |
| Projects / milestones | 24 / 72 |
| Fictional documents | 24 |
| Scalar KPI reconciliations | 20 of 20 |
| Phase 1 tests at v0.1 | 65 passed |

### Illustrative findings from the simulated scenario

- 12,491,260 accepted units (12,727,929 produced); weighted defective-unit rate **1.62%** and rejection rate **1.86%**. The measures differ because some rejected units are not classified as packaging defects.
- Line L03's defective-unit rate is **3.42%** before the designed July intervention and **1.54%** afterward. The simulator deliberately creates this pattern; it is not evidence that a real intervention would cause the same result.
- 10 active engineering projects, 15 overdue deviations and 26 overdue actions at the frozen snapshot date. The illustrative follow-up rule returns 8 active projects.
- 93 deviation records meet the defined 90-day recurrence rule. This is a screening indicator, not a diagnosis of a common root cause.

Exact values are in `data/exports/kpi_snapshot.csv`, `reports/kpi_validation.json` and `reports/assistant_reference_questions.json`.

## Repository map

```text
src/pei/              generator, schema, validation, database, KPIs, documents, pipeline
config/               reproducible scenario parameters
data/raw/             generated CSVs including controlled anomalies
data/processed/       accepted records
data/database/        SQLite database with constraints and analytical view
data/exports/         reporting tables, date spine and reconciled rollups
sql/                  schema, independent metric and reference queries
synthetic_documents/  explicitly fictional documents and retrieval manifest
reports/              quality findings, lineage, quarantine, KPI reconciliation, QA reference
tests/                executable pytest suite
docs/                 scenario and analytical model details
powerbi/              editable PEI.pbip, semantic model, report and DAX checks
demo/                 standalone HTML, JavaScript, CSS and offline builder
verification/         read-only checks against SQLite and the project source
app/                  conversation, live planning, verified evidence, notes and reports
streamlit_app.py      local four-section interface
evaluation/           offline regression cases and runner
samples/              fictional notes and exported weekly HTML and JSON
```

### Read next
- [Architecture and lineage](ARCHITECTURE.md)
- [Data dictionary](DATA_DICTIONARY.md)
- [KPI definitions](KPI_DEFINITIONS.md)
- [Simulation design](docs/SCENARIO.md)
- [Power BI setup and native checks](powerbi/README.md)
- [Assistant guide and optional live settings](app/README.md)
- [Test results](TEST_RESULTS.md), [limitations](LIMITATIONS.md), [development state](DEVELOPMENT_STATE.md) and [next stage](NEXT_STAGE.md)

## Responsible use

All records and documents are fabricated. No claim is made about actual pharmaceutical operations, GxP compliance or regulatory approval. Indicators are for prioritising human review, never for approving deviations, corrective actions or batch releases.
