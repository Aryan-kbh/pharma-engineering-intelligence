# System architecture at a glance

All sources are fictional, and everything except the optional OpenAI endpoint runs locally. Arrows describe actual data/control dependencies, not infrastructure deployments.

```mermaid
flowchart TD
    G["Seeded synthetic CSV generator"] --> V["Validation and transformation"]
    V --> Q["Quarantine, findings and lineage"]
    V --> A["Accepted records"]
    A --> DB[("SQLite analytical store")]
    A --> P["Python KPI calculations"]
    DB --> S["Independent SQL calculations"]
    P --> R["Reconcile KPIs and rollups"]
    S --> R
    R --> E["17 reporting CSV exports"]
    E --> BI["Power BI import model and DAX"]
    BI --> B["Four report pages and batch investigation"]
    E --> H["Standalone HTML dashboard with embedded records"]
    A --> D["24 fictional documents + manifest"]
    U["Streamlit: four workspaces"] --> C["Local intent, scope and context resolution"]
    C --> F["Deterministic approved analytical functions"]
    F --> DB
    C --> K["Verified lexical document retrieval"]
    D --> K
    C -. "Explicit opt-in only" .-> O["OpenAI structured selection"]
    K -. "Eligible passages only" .-> O
    O --> J{"Schema, allowed choices and grounding"}
    J -- "Accepted choice" --> F
    J -- "Accepted passage / brief selection" --> L["Locally rendered evidence or brief"]
    J -- "Invalid, ambiguous or unavailable" --> T["Controlled local fallback / clarification"]
    T --> F
    K --> L
    F --> L
    U --> M["Meeting notes → extracted draft tasks"]
    U --> W["Weekly report builder"]
    DB --> W
    M --> HR["Human review before CSV export"]
    W --> EX["HTML and JSON exports"]
    L --> RV["Evidence inspection and human review"]
    EX --> RV
    B --> RV
    H --> RV
    HR --> RV
    RV --> SAFE["No batch release, approvals or operational control"]
```

The optional model chooses a bounded plan, passage or brief detail; it does not calculate the numbers or execute SQL. A rejected selection can produce a correct offline answer or clarification. The same frozen snapshot feeds the two independent dashboard implementations and assistant; there is no live synchronisation. Meeting notes are isolated from the registers and reporting path.

**Deep dive:** [architecture and lineage](../../ARCHITECTURE.md) · [semantic model](../../powerbi/README.md) · [assistant guide](../../app/README.md) · [KPI methodology](../../KPI_DEFINITIONS.md).
