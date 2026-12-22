# Pharma Engineering Intelligence

**Packaging quality, engineering project follow-up and AI-assisted reporting in one reproducible analytics project.**

Independent student portfolio demonstration · v0.5C · final portfolio release candidate · fictional data through 30 November 2026.

Packaging engineering teams need to identify quality trends, prioritise overdue work, investigate batch records and prepare consistent review reports. This project connects those tasks using validated synthetic data, editable Power BI reports and a local assistant. It is designed to demonstrate skills relevant to packaging engineering, BI and data/AI student roles, not a real pharmaceutical deployment or Novo Nordisk affiliation.

[Quick start](#quick-start) · [Demo](DEMONSTRATION.md) · [Gallery](docs/portfolio/SCREENSHOTS.md) · [Architecture](docs/portfolio/ARCHITECTURE_OVERVIEW.md) · [Evaluation](TEST_RESULTS.md)

![Executive Engineering Overview from the standalone browser dashboard](verification/phase5b/screenshots/Overview.png)

*Actual standalone HTML dashboard capture, not native Power BI.*

## What it does

| Capability | Practical question |
|---|---|
| Power BI / interactive browser dashboard | Which lines have higher defect rates and which projects or actions need attention? |
| Engineering Intelligence | Compare weighted rates across lines or periods, follow up conversationally and inspect supporting records. |
| Knowledge Assistant | Find quotations and register-linked evidence in 24 fictional documents. |
| Meeting Intelligence | Extract draft tasks, confirm missing owners/deadlines, review and export CSV. |
| Weekly Reporting | Generate a consistent comparison of complete weeks with HTML and JSON exports. |

![Offline engineering intelligence comparison in Streamlit](verification/phase5b/screenshots/Comparison.png)

*Actual Streamlit browser capture: June L03 vs L01 with retained conversational scope. [See all nine selected views](docs/portfolio/SCREENSHOTS.md).*

## Quick start

1. Download and extract the entire project. Open `demo/Engineering_Explorer.html` directly in a browser for an offline dashboard with no installation.
2. Launch the four-workspace assistant using Python 3.12 and the commands below (initial dependency installation requires internet).
3. Leave optional live AI disabled and follow the [three-minute demo](DEMONSTRATION.md). For editable native reports, use [Power BI Desktop setup](powerbi/README.md) on Windows.

### Run locally on Windows

From the repository root in PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-app.txt
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

Open the printed local URL. Stop with Ctrl+C. On macOS/Linux use `python3.12 -m venv .venv` and `.venv/bin/python` in the same commands. No API key, database service or rebuild required. The supplied snapshot is ready to use. Optional live functionality is separately documented in the [assistant guide](app/README.md#optional-openai-setup-on-windows); calls may incur charges.

## How it works

```mermaid
flowchart LR
    A["Synthetic CSVs"] --> B["Python validation"]
    B --> C[("SQLite")]
    B --> D["Python KPIs"]
    C --> E["SQL KPIs"]
    D --> F["Reconciled exports"]
    E --> F
    F --> G["Power BI / browser dashboard"]
    C --> H["Streamlit analytical functions"]
    H --> I["Evidence and review"]
    J["Optional OpenAI selection"] -. "Validated plan only" .-> H
```

The seeded generator introduces controlled quality issues. Validation quarantines invalid rows, records lineage and checks relational consistency. Separate Python and SQL calculations reconcile before export. Weighted rates use summed counts and denominators, not averages of percentages. Current project/action statuses remain at the frozen cutoff, separate from production-period filters.

**Stack:** Python, pandas, SQLite/SQL, CSV, Power BI PBIP/Power Query/DAX, HTML/CSS/JavaScript, Streamlit, optional OpenAI structured outputs, pytest, GitHub Actions configuration.

[Full architecture diagram](docs/portfolio/ARCHITECTURE_OVERVIEW.md) · [Data dictionary](DATA_DICTIONARY.md) · [KPI definitions](KPI_DEFINITIONS.md) · [Scenario design](docs/SCENARIO.md)

## Evidence, not performance promises

| Recorded evidence | Result |
|---|---|
| Synthetic pipeline | 11,828 raw records; 11,820 accepted; 8 quarantined |
| Numerical integration (final local run) | 20 KPIs, 17 exports and 396 line-month values reconciled |
| Final local regression | 268 pytest passes; 79/79 original offline cases |
| Native Power BI (owner-confirmed) | 79 passing DAX baseline rows; refresh, interactions, drill-through and corrected Back navigation |
| Genuine post-patch evaluation (owner-provided) | gpt-4.1-mini; 6/6 transport responses, 5 accepted selections, 7 correct final scenarios including a local refusal; 1 appropriate ambiguity fallback |

The seven final outcomes are not seven accepted model selections. The genuine sample is a small internal smoke test, not a general accuracy estimate. Earlier Phase 5A main cases initially passed 23/53, then 53/53 on development replay; the separate reserve passed 8/8. Earlier genuine failures and the grouping defect remain documented.

[Validation status and original JSON](docs/portfolio/VALIDATION_STATUS.md) · [Full historical test evidence](TEST_RESULTS.md) · [Phase 5A case report](Phase_5A_Evaluation.html).

## Reproduce and inspect

### Verify the checkpoint

Use the [reproducibility guide](REPRODUCIBILITY.md#verify-the-checkpoint) for dependency installation, automated checks, offline evaluations, source checks and pipeline reproduction into a separate directory. Python 3.12.16 was tested in a fresh environment; Python 3.11 and remote CI remain unrun. Package metadata 0.5rc2 identifies the unchanged technical baseline; v0.5C identifies the final portfolio release candidate.

| Want to examine | Location |
|---|---|
| Pipeline, data and independent SQL | [src/pei](src/pei/), [data](data/), [sql](sql/), [reports](reports/) |
| Native report and semantic model | [powerbi](powerbi/) |
| Standalone dashboard | [demo](demo/) |
| Assistant and automation | [app](app/), [streamlit_app.py](streamlit_app.py) |
| Testing and evidence | [tests](tests/), [evaluation](evaluation/), [verification](verification/) |
| Portfolio and interview preparation | [study guide](docs/portfolio/STUDY_GUIDE.md), [interview Q&A](docs/portfolio/INTERVIEW_QA.md), [recruiter copy](docs/portfolio/RECRUITER_COPY.md) |

## Safety and limitations

Local deterministic queries calculate analytical results. Optional AI selects approved functions or evidence, subject to validation and controlled fallback. Inspect sources and scope before making decisions. Meeting exports require review; this system cannot approve batch release or modify production settings. This project is not GxP-compliant, regulatorily validated or production-ready. No measured employee time savings, general model accuracy or independent exhaustive native validation are claimed.

[Limitations](LIMITATIONS.md) · [Development state](DEVELOPMENT_STATE.md) · [Phase 5C.3 changes](CHANGELOG_5C3.md) · [Final release notes](RELEASE_NOTES.md) · [Publication checklist](GITHUB_PUBLICATION.md).
