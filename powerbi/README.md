# Power BI Desktop project

The project owner reported Phase 5C.1 native refresh, 79 passing baseline DAX result rows and interaction checks; subsequently confirmed corrected Back navigation using Ctrl+click with originating filters retained. Exhaustive unrounded native totals and slice reconciliation are not established. Phase 4B and later technical checks verified analytical exports and project structure. The project includes four visible pages, a hidden batch drill-through destination, a local import model, native visuals and an embedded colour theme. There is no PBIX, cached data model or native Power BI screenshot in this checkpoint. The [gallery](../docs/portfolio/SCREENSHOTS.md) shows separate browser and Streamlit applications.

## First open on Windows

1. Extract the whole ZIP to a short folder such as `C:\Work`. Keep the report, model and data folders together.
2. With Desktop closed, run the following from the extracted repository in PowerShell. The helper uses only Python's standard library. It sets the local folder parameter in model.bim and leaves the exports alone. Avoid committing a personal path to Git.

   ```powershell
   py .\powerbi\configure.py
   Start-Process .\powerbi\PEI.pbip
   ```

3. Use a current Power BI Desktop build with project files and the enhanced report format enabled. Select **Home > Refresh**. The first open can show empty visuals before import. If prompted for source access, review the path to the supplied fictional CSVs.
4. Without Python, open `PEI.pbip`, choose **Transform data > Edit parameters**, set **ExportFolder** to the absolute path ending in `data\exports` without a trailing slash, apply and refresh. The shipped placeholder is `C:\PEI\data\exports`. Repeat the parameter step if the project moves.
5. Use the bottom page tabs to navigate. Clear individual slicers with their eraser. On Packaging, right-click a batch ID and choose **Drill through > Batch investigation**. Return using Back (Ctrl+click when editing if required). For a machine without Desktop, open the independent HTML report in the demo folder.

## What to inspect

| Page | Decision | Scope |
|---|---|---|
| Executive Engineering Overview | Which line and overdue work need review? | Month, line, product and shift control production. Explicit interaction exclusions protect snapshot cards, assignees and delayed projects. |
| Packaging Quality Analytics | Where is loss concentrated and which batch warrants inspection? | Defect type limits primary classified units. Rejection, volume and downtime stay on the original production scope. Before/from rates intersect the selected dates with the split in Snapshot. |
| Engineering Project Management | Which leads should revisit their deadlines? | Project filters propagate to gates, coordination edges and engineering actions. The action assignee affects only action measures. Compare actual and planned dates in the schedule. |
| Continuous Improvement | Which repeat groups and open corrective actions merit attention? | Line, issue type, severity and investigator define a deviation cohort. The corrective assignee filters follow-up only. Repeat flags retain the full original history. |
| Batch investigation | What happened on this shift? | Only the batch key is passed. The destination shows the full defect mix and related deviations and corrective work. |

The browser demo provides a Gantt-style timeline and a recurrence heatmap. The PBIP uses a schedule table with a missed-milestone chart and a ranked recurrence table, so its visuals can be edited without custom visual packages.

## Model design

`PEI.Report/definition` contains PBIR pages, filters, bindings and visual definitions. `PEI.SemanticModel/model.bim` holds TMSL, Power Query M, relationships and measures. The Snapshot table hosts the explicit measures in display folders. It has no relationships. Only detailed exports, calendar and snapshot metadata are imported. Summary files are comparison targets.

| One side | Many side | Filter key |
|---|---|---|
| Calendar, Lines, Equipment, Products | Batches | Production date, line ID, equipment ID, product ID respectively |
| Batches | Defects, Deviations | Batch ID |
| DefectTypes, IssueTypes | Defects, Deviations respectively | Category ID in separate roles |
| ProjectOwners, IssueOwners | Projects, Deviations respectively | Owner ID |
| Projects | Milestones, Dependencies, EngineeringActions | Project ID |
| Deviations | CorrectiveActions | Deviation ID |
| ActionOwners | Both action facts | Owner ID |

All 16 active paths are single-direction from the unique key. No equipment-to-lines shortcut or bidirectional fact join is present. Power Query promotes UTF-8 headers, normalises empty fields to null, types ISO dates and timestamps separately from identifiers, and looks up display names on unique owner IDs. Dependencies retain one active project edge and expand the prerequisite name and status in Power Query. The non-loaded ActionRows expression feeds two mutually exclusive import queries. The legacy scalar called `outstanding_engineering_actions` counts both types. The display label is **All outstanding actions**.

Calendar is the continuous production spine through the cutoff. RoleDates retains future dates for delivery and follow-up. Both have a Time category and a unique date key. Fifteen inactive relationships support alternate dates. Use RoleDates with the explicit cohort measures in folder 05, which activate a single date role using USERELATIONSHIP. No status trend is inferred from these roles. The deadline rule is strictly earlier than the snapshot. No timer or current system date is used. See [KPI definitions](../KPI_DEFINITIONS.md).

## Native acceptance checklist

Use the [step-by-step Windows acceptance record](ACCEPTANCE.md) for the portable project (v0.5C2). Check the portable model before configuring the export path. The following list is a quick reference.

Record the Desktop version and any import or rendering errors before calling the report validated.

- Confirm a clean refresh, both marked date tables, 1,904 batches, 9,519 defect records, 20 engineering actions and 125 corrective actions. Confirm four main tabs, no broken fields, readable labels, working selections and a hidden detail page.
- In DAX query view run [CheckBaseline.dax](CheckBaseline.dax). It compares the delivered scenario with 79 frozen expectations, including 20 KPIs, 44 line/month rates, five categories, 17 timely milestones, cutoff, action split and an empty denominator. Inspect every result. This check is intentionally specific to the delivered snapshot.
- [CheckTotals.dax](CheckTotals.dax) returns one wide row for direct comparison to `kpi_snapshot.csv`. [CheckSlices.dax](CheckSlices.dax) returns all nine production values for each month and line for comparison by column name to `monthly_line_metrics.csv`. Compare decimal fractions before display rounding, with absolute tolerance 1e-10.
- Select July on Overview. Expect 1,224,934 accepted units, 10 active projects and 26 overdue actions. Clear filters. Select Seal defect on Packaging. Expect 76,058 defective units over 12,727,929 produced. Confirm no change to rejected units.
- Check B000010 in drill-through. Expect 6,285 produced, 51 rejected, 46 classified defects, deviation D0001 and action A00001. Confirm Back preserves the source selection.
- Filter to PR010. Check the PR009 prerequisite, three missed milestones and zero open engineering actions. A00140 on PR020 is due on 30 November and is not overdue. Select L02 and Seal defect on Improvement. Expect 15 repeats among 16 records.
- Confirm a filter with no production returns a blank rate, no lost category denominators and no duplicate parent rows. Save a working copy, reopen and inspect it before capturing any native screenshots.

File format references from Microsoft Learn include the [project report folder](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report) and [semantic model folder](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-dataset).
