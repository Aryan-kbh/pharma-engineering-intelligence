# Fictional engineering scenario

A simulated packaging engineering department is responsible for a mixed fleet of four lines, each with a packaging machine and an inspection station, across primary and secondary packaging. Seven fictional role-based owners coordinate engineering work and quality follow-up. Three fictional product formats are assigned to batch-shift observations.

## Baseline parameters

The default configuration spans 1 January to 30 November 2026, weekdays only, up to two 8-hour shifts (06:00 and 14:00) per line. Each batch represents a unique line-date-shift observation with one associated equipment identifier, not a physical manufacturing batch genealogy. Dates and owners are invented. The simulation includes planned and unplanned downtime, accepted and rejected quantities, and classified defective units spread over five mutually exclusive primary defect categories.

The baseline intentionally creates:
- Different line-specific defect propensities; L03 has the highest pre-intervention base probability.
- More downtime associated with lower production volume: produced quantities are simulated using available running minutes and a variable unit rate.
- Defect propensity increases with unplanned downtime in the generator. This is a designed association, not causal evidence from observations.
- A simulated L03 intervention on 1 July lowers its downtime distribution and base defect propensity and changes its category mix. Before/after rates use weighted totals and are not compared as raw counts across unequal periods.
- Recurrent defect categories, quality deviations more likely when defect propensity is higher, variable resolution durations by severity, corrective action deadlines, and unresolved or overdue items.
- 24 projects across equipment, digitalisation, quality improvement and process improvement, with milestones and a handful of coordination dependencies. Some tasks and projects finish late, others remain planned or active.
- Retrospective documents drawn from accepted rows at the frozen as-of date. Documents are illustrative meeting notes, quality summaries, project updates and analytical guidance, explicitly not approved operating instructions.

The model does not simulate shifts at the machine-sensor level, true production scheduling constraints, individual unit genealogy, batch release, validated quality decisions or pharmaceutical GMP requirements. It is intentionally small enough for quick local execution and meaningful dashboard drilldowns.

## Intended management questions

Where are the largest defect or rejection rates, where is unplanned downtime concentrated, which projects or milestones need follow-up, and which recurring deviation groups warrant human investigation? Are all open actions assigned and visible? How can the same data reduce repetitive reporting work?

The goal is to demonstrate practical analytics and traceability. Root causes, regulatory significance and intervention effectiveness are not established by this synthetic scenario.
