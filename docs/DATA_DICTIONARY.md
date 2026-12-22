# Data dictionary

**All data is synthetic and for demonstration only.** Raw and processed tables share names and grain. Derived `repeat_issue` is added to accepted deviations. CSV blanks represent null values only in documented nullable columns; IDs are case-sensitive strings. Dates are ISO YYYY-MM-DD and shift timestamps ISO local simulated datetime. All primary keys are unique and non-null in accepted data.

## Relational grain

```mermaid
erDiagram
    LINES ||--o{ EQUIPMENT : contains
    LINES ||--o{ BATCHES : operates
    EQUIPMENT ||--o{ BATCHES : associated
    PRODUCTS ||--o{ BATCHES : packages
    BATCHES ||--o{ DEFECTS : classifies
    DEFECT_CATEGORIES ||--o{ DEFECTS : categorises
    BATCHES ||--o{ DEVIATIONS : relates
    DEFECT_CATEGORIES ||--o{ DEVIATIONS : categorises
    OWNERS ||--o{ DEVIATIONS : owns
    OWNERS ||--o{ PROJECTS : owns
    OWNERS ||--o{ ACTIONS : assigned
    PROJECTS ||--o{ MILESTONES : has
    PROJECTS ||--o{ DEPENDENCIES : coordinates
    PROJECTS ||--o{ DEPENDENCIES : prerequisite
    PROJECTS o|--o{ ACTIONS : engineering
    DEVIATIONS o|--o{ ACTIONS : corrective
```

Each action has exactly one parent matching its action type. Each dependency has two project IDs. These physical SQLite relationships do not mandate activating all paths simultaneously in Power BI. See the [report model](../powerbi/README.md).

## Dimensions

| Table | Grain / primary key | Other columns and meaning |
|---|---|---|
| lines | One packaging line / line_id | line_name (display name), area (fictional Primary/Secondary packaging area) |
| equipment | One equipment asset / equipment_id | line_id (FK lines; assigned line), equipment_name (display name) |
| products | One product format / product_id | product_name (fictional name), format (Vial, Pen, Cartridge) |
| owners | One fictional responsible role / owner_id | owner_name (role pseudonym), team (Engineering, Quality, Projects) |
| defect_categories | One primary defect category / category_id | category_name (Label alignment, Seal defect, Print quality, Carton damage, Inspection failure) |

All dimension fields are required text. The dimension values listed are generated defaults, not external taxonomies.

## Batches

Grain: one line/date/shift observation; `batch_id` is the primary key. Natural key: (line_id, production_date, shift). Each generated row describes 480 minutes of nominal scheduled time.

| Column | Type | Meaning |
|---|---|---|
| batch_id | text / PK | Synthetic batch-shift identifier |
| line_id | text / FK lines | Packaging line |
| equipment_id | text / FK equipment | One associated asset, must belong to line |
| product_id | text / FK products | Product format |
| production_date | date | Local date of shift |
| shift | text enum | Day or Evening |
| shift_start | datetime | 06:00 or 14:00 local simulation time |
| shift_end | datetime | Exactly 8 hours after start |
| produced_units | integer | Positive total produced units |
| accepted_units | integer | Accepted quantity for analytical purposes, not batch release |
| rejected_units | integer | Rejected quantity, includes classified defects and other rejection |
| planned_downtime_min | integer | Aggregate planned minutes |
| unplanned_downtime_min | integer | Aggregate unplanned minutes |

All required. Accepted + rejected equals produced; nonnegative quantities; total downtime <= shift minutes. Associated asset is not an exhaustive equipment usage log.

## Defects

Grain: one batch and primary category (natural key batch_id + category_id), one mutually exclusive category per classified defective unit.

| Column | Type | Meaning |
|---|---|---|
| defect_id | text / PK | Defect category observation ID |
| batch_id | text / FK batches | Parent batch-shift |
| category_id | text / FK defect_categories | Primary category |
| defective_units | integer | Positive count of classified defective units |

All required; aggregate defective units may not exceed parent rejected units.

## Deviations

Grain: a single fictional quality investigation associated with a batch.

| Column | Type | Meaning |
|---|---|---|
| deviation_id | text / PK | Unique investigation ID |
| batch_id | text / FK batches | Associated batch, from which line/equipment may be found |
| category_id | text / FK defect_categories | Issue category |
| description | text | Fictional issue narrative |
| severity | text enum | Low, Medium, High (simulated, not actual risk classification) |
| discovered_date | date | Date issue identified, on/after batch date |
| due_date | date | Simulated investigation deadline |
| resolved_date | date / nullable | Closure date; blank if unresolved |
| status | text enum | Open, Investigating, Resolved |
| owner_id | text / FK owners | Accountable fictional role |
| repeat_issue | integer / derived | 1 if accepted earlier issue on same line/category in configured lookback window, otherwise 0; processed/export/database only |

## Projects

Grain: one registered engineering initiative.

| Column | Type | Meaning |
|---|---|---|
| project_id | text / PK | Unique project ID |
| project_name | text | Fictional initiative name |
| category | text enum | Equipment, Digitalisation, Quality improvement, Process improvement |
| owner_id | text / FK owners | Accountable project role |
| planned_start | date | Planned initiation |
| planned_end | date | Planned completion |
| actual_start | date / nullable | Actual start; blank for Planned |
| actual_end | date / nullable | Actual finish; present only for Completed |
| status | text enum | Planned, Active or Completed at snapshot |

## Milestones

Grain: one milestone within one project.

| Column | Type | Meaning |
|---|---|---|
| milestone_id | text / PK | Unique milestone ID |
| project_id | text / FK projects | Parent project |
| milestone_name | text | Scope agreed, Review checkpoint or Handover in generator |
| due_date | date | Deadline within planned project interval |
| completion_date | date / nullable | Actual completion, blank if incomplete |
| status | text enum | Open or Completed |

## Dependencies

Grain: one directed project coordination edge.

| Column | Type | Meaning |
|---|---|---|
| dependency_id | text / PK | Unique edge ID |
| project_id | text / FK projects | Dependent project |
| depends_on_project_id | text / FK projects | Referenced predecessor project |

Required; distinct endpoints and edges, no directed cycles. Does not enforce finish-to-start scheduling.

## Actions

Grain: one engineering or corrective action (not autonomous approval).

| Column | Type | Meaning |
|---|---|---|
| action_id | text / PK | Action ID |
| project_id | text / nullable FK projects | Project if Engineering, blank otherwise |
| deviation_id | text / nullable FK deviations | Deviation if Corrective, blank otherwise |
| action_type | text enum | Engineering or Corrective |
| description | text | Fictional work item |
| owner_id | text / FK owners | Assigned fictional role |
| created_date | date | Creation date, no earlier than parent's actual start/discovery |
| due_date | date | Action deadline |
| completion_date | date / nullable | Actual completion, blank if open |
| status | text enum | Open, In progress, Completed |

## Additional derived tables and reports

| Output | Grain / contents |
|---|---|
| SQLite snapshot | One run: start_date, as_of_date, seed, repeat_window_days, synthetic flag |
| SQLite batch_quality view | One batch; batch fields plus sum of classified defective units, 0 if no accepted defect rows |
| Exports snapshot.csv | One run; full generation parameters and synthetic=1 |
| Exports calendar.csv | One calendar day spanning operational observation dates and future deadlines; date, year, ISO year-month label, month_name, weekday, is_after_snapshot |
| Exports monthly_line_metrics.csv | One calendar month / line, weighted operational measures and additive volumes/downtime |
| Exports defect_counts_by_category.csv | One category, aggregated defective units (including zero counts) |
| Exports kpi_snapshot.csv | One metric, numeric value (blank if undefined), unit and as_of_date |
| Reports validation_findings.csv | One finding: table, source_row, record_id, code, column, detail |
| Reports row_lineage.csv | One raw record: table, source_row, record_id, disposition |
| Reports quarantine.csv | One rejected raw record: table, source_row, record_id, raw_payload JSON |
| Reports data_quality_summary.json | Row counts, issue classes, snapshot and exact raw CSV hashes |
| Reports kpi_validation.json | Python/SQL value pairs, match flags and grouped reconciliation checks |
| Reports assistant_reference_questions.json | Five question IDs, criteria, SQL, expected result rows, synthetic flag |
| Synthetic documents manifest.json | One document entry with document_id, kind, title, filename, as_of_date, accepted source_record_ids, synthetic flag |

Refer to [KPI_DEFINITIONS.md](KPI_DEFINITIONS.md) for formulas, denominators, units, filters, missing handling and caveats.
