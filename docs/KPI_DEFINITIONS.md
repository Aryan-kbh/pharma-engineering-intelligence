# KPI definitions

All values are synthetic. Store rates as decimal fractions and format as percentages in visuals. Never average precomputed percentages across batches or months. Unless indicated, counts use distinct business IDs (the ETL guarantees unique grain), sums use accepted records only, and null denominators return blank/None/SQL NULL, not zero. Source-required quantities, deadlines and dates are quarantined if missing. Null actual completion/resolution dates mean not complete/resolved, not an imputed date.

## Operational metrics

Default window: simulated operational start through snapshot (inclusive). Slice by production date, line, equipment, product or shift. Defect category can filter the numerator only; do not inadvertently narrow the denominator to batches with that category. Defects assign each defective unit one primary category, so category counts are additive. No unit-level or overlapping defect-event taxonomy is modelled.

| KPI | Purpose and formula | Unit / limits |
|---|---|---|
| Produced units | SUM(batches.produced_units); denominator for both rate measures | Units; one batch per line/date/shift |
| Defective units | SUM(defects.defective_units); classified subset of rejected units | Units; missing rejected defect rows may understate count |
| Rejected units | SUM(batches.rejected_units) | Units; includes non-defect rejection |
| Packaging defect rate | Defective units / produced units | Fraction; weighted; no causal meaning |
| Rejection rate | Rejected units / produced units | Fraction; includes non-defect rejection; not equal to defect rate |
| Accepted production volume | SUM(batches.accepted_units) | Units; produced minus rejected; not a batch release decision |
| Defect counts by category | SUM(defects.defective_units) grouped by category; categories with no accepted rows return zero | Units; primary category per defective unit |
| Downtime duration | SUM(planned_downtime_min) + SUM(unplanned_downtime_min) | Minutes; durations are batch-shift aggregate, not concurrent machine events |
| Planned downtime | SUM(batches.planned_downtime_min) | Minutes |
| Unplanned downtime | SUM(batches.unplanned_downtime_min) | Minutes; observed association is simulated |

## Engineering and quality snapshot metrics

Cutoff is `snapshot.as_of_date`, not today's runtime date. Due dates strictly before cutoff are overdue; due today is not overdue. Fixed status fields reflect this snapshot. No historical snapshot reconstruction is claimed. Use role-specific date filters for cohort analyses, not a shared operational month filter across snapshot cards.

| KPI | Purpose and formula | Unit / interpretation |
|---|---|---|
| Recurring quality issues | COUNT accepted deviations with repeat_issue=1 (same batch line + category, preceding recurrence window including earlier same-day records) | Deviation records, not unique categories or verified common causes; earliest observed history left-censored |
| Active engineering projects | COUNT projects status Active | Projects; includes on-time and delayed |
| Project completion rate | COUNT Completed projects / COUNT all registered projects (including future planned) | Fraction; portfolio-level completion, affected by scope mix |
| On-time project completion | COUNT Completed where actual_end <= planned_end / COUNT Completed projects | Fraction; excludes still-open projects, so show overdue work alongside |
| On-time milestone completion | COUNT Completed milestones where completion_date <= due_date / COUNT Completed milestones | Fraction; excludes incomplete milestones |
| Open deviations | COUNT deviation status Open or Investigating | Deviations; unresolved, not severity weighted |
| Overdue deviations | COUNT open deviations where due_date < cutoff | Deviations; due date is simulated, not a regulatory limit |
| Outstanding engineering actions | COUNT actions status Open or In progress (both Engineering and Corrective) | Actions; filter action_type for separate categories |
| Overdue actions | COUNT outstanding actions where due_date < cutoff | Actions; strict date rule |
| Average issue-resolution time | AVG(resolved_date - discovered_date in calendar days) over resolved deviations | Days; excludes unresolved records, may have resolution-selection bias |
| Corrective action completion rate | COUNT completed Corrective actions / COUNT all Corrective actions | Fraction; action completion is not CAPA effectiveness or closure approval |

**Filters:** project category/owner/status for project metrics, milestone's parent project filters for milestone metrics, deviation severity/category/line/owner for quality metrics, action type/action owner/parent for action metrics. Joining parent rows to many children must not duplicate parent counts. Null status or missing deadline is not counted as unknown; the validator reports/quarantines it. Present snapshot date clearly. Distinguish date-filtered completion cohorts from as-of stock metrics.

## Verification

`src/pei/kpis.py` and `sql/kpis.sql` express the scalar computations independently, using pandas and SQL respectively. `sql/defect_counts.sql`, `sql/monthly_lines.sql` and `sql/recurrence_check.sql` verify grouped counts, weighted line/month rollups and recurrence flags. `reports/kpi_validation.json` contains every scalar value and match flag. Hand-calculated fixtures test denominator, calendar-day and deadline boundary semantics. Rates use tolerance 1e-10; nulls must agree.

`data/exports/kpi_snapshot.csv` is a reconciliation aid, not a substitute for interactive Power BI measures on the detailed model.
