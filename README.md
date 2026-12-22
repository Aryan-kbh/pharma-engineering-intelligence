
# Pharma Engineering Intelligence

An end-to-end analytics and AI-assisted decision support platform for pharmaceutical packaging engineering, combining data engineering, interactive dashboards, operational analytics and automated reporting.

**Python · SQL · Power BI · Streamlit · OpenAI · SQLite**

![Executive Engineering Overview](docs/screenshots/Overview.png)

*Interactive engineering dashboard displaying synthetic packaging quality, production performance and project information.*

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

### AI-Assisted Engineering Analytics

- Natural language querying of engineering and production data.
- Contextual follow-up questions and comparisons across packaging lines and time periods.
- Deterministic analytical calculations with supporting source records.
- Optional OpenAI integration with structured output validation and controlled fallback.

![Engineering Intelligence Assistant](docs/screenshots/Comparison.png)

### Knowledge Assistant

- Search and retrieval across 24 synthetic engineering documents.
- Source citations and document-level evidence.
- Register-linked verification of project milestones, deviations and actions.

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

[Validation methodology and results](docs/VALIDATION.md)

## Getting Started

### Interactive Dashboard

Open the following file directly in your browser:

```text
demo/Engineering_Explorer.html
```

The dashboard works offline and does not require installation or an API key.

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

The repository includes editable Power BI project files and the required analytical datasets.

[Power BI setup instructions](powerbi/README.md)

### Run Automated Tests

After installing both dependency files:

```bash
python -m pip install -r requirements.txt -r requirements-app.txt
python -m pytest -q
```

[Full reproducibility guide](docs/REPRODUCIBILITY.md)

## Repository Structure

| Directory | Contents |
|---|---|
| `app/` | Analytical assistant and reporting modules |
| `src/pei/` | Data generation, validation and transformation pipeline |
| `data/` | Raw, processed and analytical datasets |
| `sql/` | Database schema and independent analytical queries |
| `powerbi/` | Editable reports and Power BI semantic model |
| `demo/` | Standalone interactive dashboard |
| `synthetic_documents/` | Engineering document collection |
| `reports/` | Data quality and analytical reconciliation outputs |
| `samples/` | Example engineering reports and meeting notes |
| `tests/` | Automated regression tests |
| `evaluation/` | Analytical and AI evaluation utilities |
| `verification/` | Integration and source integrity checks |
| `docs/` | Technical documentation and screenshots |

## Documentation

- [Application gallery](docs/SCREENSHOTS.md)
- [Project demonstration](docs/DEMONSTRATION.md)
- [System architecture](docs/ARCHITECTURE.md)
- [Data dictionary](docs/DATA_DICTIONARY.md)
- [KPI definitions](docs/KPI_DEFINITIONS.md)
- [Validation results](docs/VALIDATION.md)
- [Reproducibility guide](docs/REPRODUCIBILITY.md)

## Limitations

This project uses synthetic data and is intended for educational and portfolio demonstration purposes. It is not a deployed pharmaceutical manufacturing system or a regulatorily validated quality management platform.

AI-assisted outputs are subject to validation and human review. The system does not authorise operational changes or batch release decisions.

[Detailed limitations](docs/LIMITATIONS.md)

