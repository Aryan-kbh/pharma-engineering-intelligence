# Owner acceptance | Power BI Desktop on Windows

**Current status (v0.5C):** Owner-confirmed baseline DAX (79/79), refresh, interactions, drill-through, save/reopen and corrected Back navigation. Complete unrounded totals/slices and Desktop version remain unestablished. This procedure is retained for acceptance of a fresh working copy; do not describe it as independent execution. Screenshots in the project show browser applications. Record any new checks separately.

## 1. Configure a working copy

Keep the ZIP untouched. Extract it into a short local folder such as `C:\PEI`. Do not open the project inside the compressed folder. Install Python 3.12 if using the helper. In PowerShell, with Power BI Desktop closed, run the following.

```powershell
Set-Location 'C:\PEI\pharma-engineering-intelligence'
py -3.12 .\verification\phase5b\check_sources.py
if ($LASTEXITCODE -ne 0) { throw 'Check the pristine copy before configuring it.' }
py -3.12 .\powerbi\configure.py
if ($LASTEXITCODE -ne 0) { throw 'The export path was not configured.' }
Start-Process .\powerbi\PEI.pbip
```

The first command verifies the portable model hash. It must precede configuration. The second sets ExportFolder in the working copy. If Python is unavailable, open PEI.pbip and choose **Home > Transform data > Edit parameters**. Set ExportFolder to the full extracted `data\exports` path without a final slash, then apply changes. If you move the folder, repeat configuration. Use a Desktop build supporting Power BI projects and enhanced report format. If the file type is unavailable, check the installed build and its project options before opening a fresh copy. See Microsoft's [project guide](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview).

Choose **Home > Refresh**. Confirm that file permissions refer to the supplied local data. Record any import warnings. Inspect four visible pages, the hidden Batch investigation destination, the Calendar and RoleDates date keys, and the absence of broken fields. Expected row counts are 1,904 batches, 9,519 defects, 20 engineering actions and 125 corrective actions.

## 2. Run the three DAX queries

Select **DAX query view** on the left. Create a new query for each file below. Open the file in a text editor, paste the complete query into the query tab, click inside the editor without selecting a fragment and choose **Run**. Use only these read-only queries. No model update is needed. See [DAX query view](https://learn.microsoft.com/en-us/power-bi/transform-model/dax-query-view).

| File | Expected result |
|---|---|
| [CheckBaseline.dax](CheckBaseline.dax) | 79 result rows, every Result equal to PASS. Capture any FAIL with Test, SQL baseline and Observed. These are native assertions, separate from the assistant's 79 cases. |
| [CheckTotals.dax](CheckTotals.dax) | One row. Match 20 names to the metric and value columns of [kpi_snapshot.csv](../data/exports/kpi_snapshot.csv). The extra on_time_milestones field is 17. |
| [CheckSlices.dax](CheckSlices.dax) | 44 unique month and line pairs. Compare all nine numeric columns to [monthly_line_metrics.csv](../data/exports/monthly_line_metrics.csv) by column name and key, independent of order. |

Use underlying decimal values and absolute tolerance 0.0000000001. A blank is distinct from zero. Copy the results with headers to a local worksheet if helpful. A displayed percentage alone cannot verify the unrounded value. Keep any precision-limited comparison marked pending.

## 3. Verify report interactions

Clear slicers with their erasers and click blank canvas to clear chart selections before each independent row. Restore all filters between pages. Record the initial state, selected values and result.

| Page and selection | Expected evidence |
|---|---|
| Overview, all | 12,491,260 accepted, 1.62% defective and 1.86% rejected. L03 leads at 2.53%. Workload is 10 active projects, 38 open actions and 26 overdue. |
| Overview, select July in Production month | 1,224,934 accepted. Clear the slicer, select July on the accepted volume chart and verify production highlighting or filtering. The three workload totals and delayed-project table must remain fixed. |
| Overview, select June 2026, L03, Day, Fictional vial A | 23,392 accepted from 24,384 produced. 913 defective (3.74%) and 992 rejected (4.07%). Clear the line slicer and select the L03 bar. Check the other production views respond and workload remains fixed. |
| Packaging, all then Seal defect | 76,058 defective over 12,727,929 produced. Rejections stay at 236,669. Clear all before the next test. |
| Packaging, L03 and June, then add Seal defect | 9,404 defective becomes 5,285. Production stays 279,188, rejection stays 3.63%, unplanned downtime stays 2,095 minutes. Confirm no false zero rate in any empty production selection. |
| Packaging, January, L01, Evening | Find B000010 in Batch review. Right-click the batch ID and choose **Drill through > Batch investigation**. Check B000010 alone, 2 January, 6,285 produced, 6,234 accepted, 51 rejected, 46 classified defects and linked D0001 and A00001. Use Back, with Ctrl+click in edit mode if required. Verify the source filters remain. See [drill-through guidance](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-drillthrough). |
| Projects, all | Status counts 11 completed, 10 active, 3 planned. Digitalisation has 8 of 18 milestones completed and 5 overdue. Completion uses all milestones. Timeliness uses completed milestones. Select a workstream and verify its schedule and related work. |
| Projects, Digitalisation initiative 10 (PR010) | PR009 prerequisite, three missed milestones, zero open engineering actions. Switch to Process improvement initiative 20 (PR020). A00140 is due at the cutoff and is not overdue. |
| Improvement, all then selected categories | Open deviations by severity are 5 high, 8 medium and 8 low. Select L02 and Seal defect for 15 repeats among 16 records. Change to L03 and Seal defect for 13 repeats among 14, one unresolved deviation and two overdue corrective actions. Check the investigator and corrective owner filters separately. |

Inspect the four added charts, labels, legends, tooltips, scrollbars, status tables and drill-through identity at your normal screen scaling. Check that the selected chart changes the intended records, then clear it. Treat unexplained deviations as open defects.

## 4. Save, reopen and record

Clear filters and return to Overview. Save the configured working copy with Ctrl+S. Close Desktop, reopen its PEI.pbip, refresh and repeat the baseline query, combined June slice and batch return. Save evidence privately. Avoid sharing local paths, caches or credentials. If a change breaks the report, preserve the failed copy and re-extract the original archive. The earlier report backup remains in the private v0.5B input archive. The public-ready tree uses a [source invariant reference](../verification/phase5b/source_reference.json) instead. For v0.5C2, only repeat the Back button drill-through test as described in [NEXT_STAGE](../NEXT_STAGE.md).

| Owner record | Observed, evidence path and pass / fail / pending |
|---|---|
| Desktop version, date, refresh and row counts | Pending |
| Three DAX queries and differences | Pending |
| Filters, added visuals and workload isolation | Pending |
| Batch detail, navigation, save and reopen | Pending |
