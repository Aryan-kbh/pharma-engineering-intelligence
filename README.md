
# Pharma Engineering Intelligence

An end-to-end analytics and AI-assisted decision support platform for pharmaceutical packaging engineering, combining data engineering, interactive dashboards, operational analytics and automated reporting.

**Python · SQL · Power BI · Streamlit · OpenAI · SQLite**

![Executive Engineering Overview](docs/screenshots/Overview.png)

*Interactive browser dashboard displaying synthetic packaging quality, production performance and engineering project information.*

[Project Demonstration](docs/DEMONSTRATION.md) · [Dashboard Gallery](docs/SCREENSHOTS.md) · [System Architecture](docs/ARCHITECTURE.md) · [Validation Results](docs/VALIDATION.md)

## Project Overview

Pharmaceutical packaging engineering teams work with production data, quality deviations, engineering projects and corrective actions. Bringing these different sources together can support more informed investigations, project follow-up and operational reporting.

Pharma Engineering Intelligence demonstrates how these workflows can be integrated into a single analytical system through validated data pipelines, interactive business intelligence dashboards and evidence-grounded AI assistance.

The project uses a reproducible synthetic pharmaceutical packaging dataset and was developed as an independent data science portfolio project.

## Key Features

### Interactive Engineering Dashboards

- Editable Power BI reports and a standalone interactive browser dashboard.
- Production performance, defect rates, rejection rates and downtime analysis.
- Engineering project tracking, milestone monitoring and dependency analysis.
- Continuous improvement analytics and batch-level investigation.
- Interactive filtering and comparisons across packaging lines and production periods.

### AI-Assisted Engineering Analytics

- Natural language querying of engineering and production data.
- Contextual follow-up questions and comparisons across packaging lines and time periods.
- Deterministic analytical calculations with supporting source records.
- Optional OpenAI integration with structured output validation and controlled fallback.
- Evidence-grounded responses based on validated analytical datasets.

![Engineering Intelligence Assistant](docs/screenshots/Comparison.png)

### Knowledge Assistant

- Search and retrieval across 24 synthetic engineering documents.
- Source citations and document-level evidence.
- Register-linked verification of project milestones, deviations and actions.
- Identification of relevant engineering information without relying solely on generated responses.

### Meeting Intelligence

- Extraction of action items, ownership and deadlines from meeting notes.
- Identification of incomplete or ambiguous information.
- Human review and structured CSV export.

### Automated Reporting

- Automated weekly engineering performance reports.
- Comparisons across completed production periods.
- Summaries of quality deviations, project milestones and outstanding actions.
- Downloadable HTML and JSON reports.

[View the complete dashboard and application gallery](docs/SCREENSHOTS.md)

## Data Engineering and Analytics

The analytical foundation is built on a reproducible Python and SQL pipeline that transforms raw synthetic data into validated datasets for reporting and analysis.

| Component | Implementation |
|---|---|
| Data generation | Seeded synthetic manufacturing and engineering datasets |
| Data validation | Schema, relational integrity and business-rule checks |
| Data quality | Invalid record quarantine and traceable validation findings |
| Storage | Relational SQLite database |
| KPI calculation | Independent Python and SQL calculations |
| Transformation | Structured analytical datasets and reusable exports |
| Business intelligence | Power Query, DAX and Power BI semantic modelling |
| Data lineage | Traceability between source records, validation findings and processed datasets |

The pipeline reconciles analytical outputs across Python, SQL, Power BI source definitions and the standalone dashboard.

## System Architecture

```mermaid
flowchart TD
    A[Synthetic Source Data] --> B[Data Validation and Transformation]
    B --> C[(SQLite Database)]
    C --> D[SQL Analytics]
    B --> E[Python KPI Calculations]
    D --> F[Reconciled Analytical Datasets]
    E --> F
    F --> G[Power BI Dashboards]
    F --> H[Interactive Browser Dashboard]
    C --> I[Streamlit Application]
    J[Optional OpenAI Integration] --> K[Structured Request Validation]
    K --> I
    I --> L[Engineering Analytics]
    I --> M[Knowledge Retrieval]
    I --> N[Meeting Intelligence]
    I --> O[Automated Reporting]
```

The architecture separates data processing, analytical calculations, visualisation and AI-assisted functionality. This allows the core analytical system to operate independently of external AI services while supporting optional natural language interaction.

[Detailed system architecture](docs/ARCHITECTURE.md)

## Technology Stack

| Area | Technologies |
|---|---|
| Programming and data processing | Python, pandas |
| Database and analytics | SQLite, SQL |
| Business intelligence | Power BI, DAX, Power Query |
| Application development | Streamlit, HTML, CSS, JavaScript |
| AI integration | OpenAI API, structured outputs |
| Testing and automation | pytest, GitHub Actions |
| Version control | Git, GitHub |

## Testing and Validation

The project was evaluated through automated regression testing, independent numerical reconciliation, analytical verification and application testing.

| Metric | Result |
|---|---:|
| Synthetic source records | 11,828 |
| Validated and accepted records | 11,820 |
| Quarantined invalid records | 8 |
| Reconciled KPIs | 20 |
| Analytical exports | 17 |
| Reconciled line-month values | 396 |
| Passing automated tests | 268 |
| Passing offline evaluation cases | 79/79 |
| Owner-verified Power BI baseline assertions | 79/79 |

Optional OpenAI functionality was evaluated separately through a small genuine API evaluation, covering analytical interpretation, contextual follow-ups, evidence selection and safe fallback handling.

The validation documentation distinguishes between automated testing, offline analytical evaluation, simulated provider testing, genuine API evaluation and owner-performed native Power BI verification.

[Validation methodology and results](docs/VALIDATION.md)

## Getting Started

### Interactive Dashboard

Open the following file directly in your browser:

```text
demo/Engineering_Explorer.html
```

The dashboard works offline and does not require installation or an API key.

It provides a convenient way to explore the project's analytical capabilities without installing Python or Power BI.

### Streamlit Application

**Requirements:** Python 3.12.

Clone the repository and navigate to the project directory:

```bash
git clone https://github.com/Aryan-kbh/pharma-engineering-intelligence.git
cd pharma-engineering-intelligence
```

Create a virtual environment on Windows:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-app.txt
```

Launch the application:

```powershell
.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

On macOS or Linux, use `python3.12 -m venv .venv` and the executable `.venv/bin/python`.

All core application features operate offline. OpenAI integration is optional and can be configured separately.

[Application setup and configuration](app/README.md)

### Power BI

The repository includes editable Power BI project files, a semantic model and the required analytical datasets.

The Power BI project is stored in the Power BI Project (`.pbip`) format, allowing its report and semantic model definitions to be maintained under version control.

[Power BI setup instructions](powerbi/README.md)

### Run Automated Tests

After installing both dependency files:

```bash
python -m pip install -r requirements.txt -r requirements-app.txt
python -m pytest -q
```

[Full reproducibility guide](docs/REPRODUCIBILITY.md)

## Repository Structure

The repository is organised into separate components for data engineering, analytics, business intelligence, application development, AI integration and system validation.

| Directory | Description |
|---|---|
| [`src/pei/`](src/pei/) | Core Python data engineering package. Contains synthetic data generation, schema definitions, data validation, database management, KPI calculations and the main data processing pipeline. |
| [`app/`](app/) | Application backend and AI-assisted functionality. Contains natural language request handling, analytical planning, conversational context, knowledge retrieval, meeting intelligence, provider integration and automated reporting. |
| [`data/`](data/) | Complete analytical data foundation, including raw synthetic source records, validated datasets, analytical CSV exports and the relational SQLite database. |
| [`sql/`](sql/) | Database schema and reusable SQL queries for KPI calculations, defect analysis, monthly packaging line performance, recurrence checks and analytical assistant questions. |
| [`powerbi/`](powerbi/) | Editable Power BI project, report definitions, semantic model, DAX measures, analytical verification queries and configuration instructions. |
| [`demo/`](demo/) | Standalone interactive browser dashboard, including HTML, CSS, JavaScript, analytical visualisations and the dashboard build script. |
| [`synthetic_documents/`](synthetic_documents/) | Collection of 24 fictional engineering documents covering packaging operations, quality deviations, engineering projects and related procedures. Used as the knowledge assistant's document corpus. |
| [`reports/`](reports/) | Generated data quality and analytical verification outputs, including quarantined records, validation findings, KPI reconciliation results and source-record lineage. |
| [`samples/`](samples/) | Example application outputs and demonstration inputs, including generated engineering review reports in HTML and JSON formats and sample meeting notes. |
| [`tests/`](tests/) | Automated regression tests covering data generation, validation, analytical calculations, application functionality, AI safeguards and reporting behaviour. |
| [`evaluation/`](evaluation/) | Analytical and AI evaluation scenarios, evaluation scripts and recorded results used to assess response correctness, evidence grounding, contextual reasoning and fallback behaviour. |
| [`verification/`](verification/) | System integration checks, source integrity verification, browser dashboard checks and recorded verification evidence. |
| [`config/`](config/) | Central configuration settings supporting reproducible data generation and project execution. |
| [`docs/`](docs/) | Technical documentation, architecture descriptions, data dictionaries, KPI definitions, demonstration guides, validation methodology, limitations and application screenshots. |
| [`.github/workflows/`](.github/workflows/) | GitHub Actions workflow configuration for automated testing and continuous integration. |
| [`.streamlit/`](.streamlit/) | Streamlit application configuration, including interface settings. |

### Data Directory

The data directory separates source records from validated and reporting-ready datasets.

| Directory | Description |
|---|---|
| [`data/raw/`](data/raw/) | Original synthetic manufacturing and engineering records, including deliberately introduced invalid records used to test data quality controls. |
| [`data/processed/`](data/processed/) | Cleaned and validated datasets produced by the data processing pipeline. |
| [`data/exports/`](data/exports/) | Reporting-ready analytical datasets used by Power BI and the standalone dashboard. |
| [`data/database/`](data/database/) | SQLite relational database supporting SQL analytics and application queries. |

### Main Entry Points

| File | Purpose |
|---|---|
| [`main.py`](main.py) | Main entry point for executing the data engineering pipeline. |
| [`streamlit_app.py`](streamlit_app.py) | Entry point for launching the interactive Streamlit application. |
| [`demo/Engineering_Explorer.html`](demo/Engineering_Explorer.html) | Self-contained interactive engineering dashboard that runs directly in a browser. |
| [`powerbi/PEI.pbip`](powerbi/PEI.pbip) | Entry point for opening the editable Power BI project in Power BI Desktop. |
| [`requirements.txt`](requirements.txt) | Python dependencies for the core data processing and analytical system. |
| [`requirements-app.txt`](requirements-app.txt) | Python dependencies for the Streamlit application and AI-assisted functionality. |
| [`pyproject.toml`](pyproject.toml) | Python project metadata, package configuration and development settings. |
| [`.env.example`](.env.example) | Example environment configuration for optional external service integration, without exposing credentials. |

## Documentation

| Document | Description |
|---|---|
| [Application Gallery](docs/SCREENSHOTS.md) | Screenshots demonstrating the dashboard and application functionality. |
| [Project Demonstration](docs/DEMONSTRATION.md) | Guided walkthrough of the project's main analytical and AI-assisted workflows. |
| [System Architecture](docs/ARCHITECTURE.md) | Detailed technical architecture and component interactions. |
| [Architecture Overview](docs/ARCHITECTURE_OVERVIEW.md) | High-level overview of the system design and data flow. |
| [Data Dictionary](docs/DATA_DICTIONARY.md) | Dataset definitions, fields and relationships. |
| [KPI Definitions](docs/KPI_DEFINITIONS.md) | Analytical metric definitions and calculation methodology. |
| [Validation Results](docs/VALIDATION.md) | Testing methodology, numerical reconciliation and evaluation evidence. |
| [Reproducibility Guide](docs/REPRODUCIBILITY.md) | Instructions for reproducing the project's data, analytical outputs and tests. |
| [Engineering Scenario](docs/SCENARIO.md) | Background and operational context for the fictional pharmaceutical packaging environment. |
| [Application Setup](app/README.md) | Streamlit setup and optional AI integration instructions. |
| [Power BI Setup](powerbi/README.md) | Instructions for configuring and opening the Power BI project. |
| [Limitations](docs/LIMITATIONS.md) | Known limitations, intended use and boundaries of the system. |

## Limitations

This project uses synthetic data and is intended for educational and portfolio demonstration purposes. It is not a deployed pharmaceutical manufacturing system or a regulatorily validated quality management platform.

AI-assisted outputs are subject to validation and human review. The system does not authorise operational changes or batch release decisions.

The genuine OpenAI evaluation covers a limited set of representative scenarios and should not be interpreted as evidence of production-level AI reliability.

The project is independent and is not affiliated with any pharmaceutical company.

[Detailed limitations](docs/LIMITATIONS.md)

## Author

**Aryan Anvekar**

BSc Data Science, IT University of Copenhagen

Areas of interest: Data Science, Data Engineering, Business Intelligence, Machine Learning and Applied AI.

[GitHub Profile](https://github.com/Aryan-kbh)
