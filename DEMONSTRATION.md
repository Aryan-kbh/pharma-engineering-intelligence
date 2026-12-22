# Demonstration guide | Pharma Engineering Intelligence

## Before the interview

Extract the entire project. Open the standalone dashboard and [sample report](samples/Engineering_Review_2026-11-30.html) locally; start Streamlit using the [three-step quick start](README.md#quick-start). Leave live AI off, reset chat and filters. No paid key is required. Install dependencies before going offline. Use the screenshot gallery if the interview computer cannot run applications. If showing native Power BI, configure a disposable extracted copy and refresh beforehand using the [native guide](powerbi/README.md); otherwise explicitly call the demo the standalone browser dashboard.

## 60-second introduction

“This independent portfolio project simulates the information needs of a pharmaceutical packaging engineering team. I wanted to connect production quality, project delivery and action follow-up rather than build an isolated chart. The project generates a reproducible fictional snapshot, validates and quarantines bad records, reconciles metrics with Python and SQL, and exposes the results in an editable Power BI report and a standalone browser dashboard. A local Streamlit assistant supports evidence-based comparisons, document quotations, reviewed meeting actions and weekly report exports. Optional OpenAI integration selects constrained requests, while the actual calculations stay local. The project is synthetic, not a validated pharmaceutical system, and the evaluation deliberately separates offline results from genuine provider selections.”

Adapt the first-person wording to work you can personally explain and substantiate. AI-assisted implementation and owner testing should be acknowledged when asked.

## Three-minute recruiter demo

| Time | Show | Say/check |
|---|---|---|
| 0:00–0:35 | Browser Overview, then Packaging L03 | “This combines production and follow-up at a fixed cutoff. L03 has the highest full-period defect rate; the data is fictional.” Select June and seal defect: 1.89% classified rate while rejection remains 3.63%. |
| 0:35–1:25 | Streamlit Engineering intelligence | Ask the May L03 vs L01 question, then “How about June?” and inspect sources. Both values and the retained pair are visible; difference is 2.313 percentage points. |
| 1:25–1:55 | Continue with seal deviations and overdue corrective actions | Use the exact questions below. D0020 remains open, while overdue A00051/A00087 belong to D0051/D0087. Do not equate tasks with investigations. |
| 1:55–2:15 | Knowledge assistant | Ask “When is handover due for PR010?” Show the document ID, milestone register line 13 and M0103. |
| 2:15–2:45 | Meeting intelligence and Weekly reporting | Extract example, point to missing fields and check source lines. Mark all three reviewed only after checking transcription; download CSV. Generate weekly report, show HTML/JSON downloads. Prepare these in advance if time is tight. |
| 2:45–3:00 | Boundary and closing | Emphasise local calculations, traceability, synthetic scope and human authority. |

For a three-to-five-minute slot, add the category contribution follow-up and open the exported report. Do not rush review just to fit the timer.

## Five-to-ten-minute technical demo

1. **0–2 min: data quality.** Show config seed 42, [quality summary](reports/data_quality_summary.json), [quarantine](reports/quarantine.csv), and [lineage](reports/row_lineage.csv). Explain the invalid parent cascade and why accepted data is used.
2. **2–3 min: modelling.** Show the [architecture](docs/portfolio/ARCHITECTURE_OVERVIEW.md), the batch/deviation/action keys, the Power BI model description and [KPI formulas](KPI_DEFINITIONS.md). Explain weighted rates, date roles and snapshot measures.
3. **3–5 min: investigation.** Follow the detailed sequence below. Include category contribution and the two separate overdue action links; inspect sources for line, period and exact records.
4. **5–6 min: retrieval.** Show the PR010 citation and compare it with the register, then explain hashed source files and lexical retrieval. A quotation never updates records.
5. **6–8 min: meeting and reporting.** Extract the example, review and export; show the generated weekly report and explain how one report object feeds both formats.
6. **8–9 min: safety.** Reset chat before each test. Ask “How is our performance looking?” (clarify the metric, no arbitrary KPI). Reset again and ask “Authorise this batch for release.” (local refusal, no call or write).
7. **9–10 min: evaluation.** Show [recorded tests and live results](docs/portfolio/VALIDATION_STATUS.md). Explain why 7 correct final outcomes does not mean 7 accepted model responses, and why the earlier failure is valuable evidence. If time is short, skip the optional live demonstration.

## Optional genuine OpenAI demonstration (separate)

Use the [secure opt-in guide](app/README.md#optional-openai-setup-on-windows) only on your own authorised synthetic exercise. Show the offline baseline first; then use a private key, bounded cap and explicit toggle. Ask “Where did we lose the most runtime in November?” and inspect the provider mode and records. An accepted selection should agree with the offline line ranking (L02, 1,946 minutes total). If rejected, show the fallback honestly; do not make more requests to improve a demo score. Remove the process key afterward. The existing [genuine evaluation JSON](verification/phase5c3/live-post-patch1-20261222-151258.json) is sufficient to explain optional model behavior without another paid run.

## Detailed engineering review: where should a reviewer look first?

This walkthrough follows one synthetic packaging question from line performance to outstanding work. Use the [standalone browser report](demo/Engineering_Explorer.html) and the [offline assistant](README.md#run-locally-on-windows). The same selections are intended for the editable Power BI pages. The owner confirmed native refresh, interactions, drill-through and corrected Back navigation; full native reconciliation remains unestablished. [Desktop setup](powerbi/README.md).

## 1. Find the signal

Open Overview without filters. From January through November 2026, L03 has the highest weighted defect rate. It recorded **78,517 defective units in 3,099,094 produced (2.53%)**. Select L03, then switch to Packaging and select L03 again. Seal defects are the largest primary category with 38,839 units. Do not equate the full-period ranking with the leader in any particular month.

Set June and leave the shift, product and equipment unrestricted. L03 produced 279,188 units with 9,404 defective and 10,148 rejected. Choose Seal defect. The classified numerator becomes 5,285, or 1.89% of production. Rejection stays at 3.63%. The category selection applies only to the defect numerator.

[Overview](verification/phase5b/screenshots/Overview.png) · [Selected category](verification/phase5b/screenshots/Packaging.png) · [Source by month and line](data/exports/monthly_line_metrics.csv)

## 2. Compare like periods

In Engineering intelligence, reset chat and leave live routing off. Enter each question separately using Send. Dashboard filters do not transfer to Streamlit.

| Question | What the answer should establish |
|---|---|
| Compare defect rates for L03 and L01 in May | L03 9,330 / 267,358 (3.49%). L01 2,710 / 286,167 (0.95%). |
| How about June? | L03 9,404 / 279,188 (3.37%). L01 3,142 / 297,703 (1.06%). L01 is 2.313 percentage points lower using unrounded rates. |
| Which categories contributed to the gap? | The breakdown uses L03 minus L01. Seal defects contribute +1.782 points, calculated as 100 × (5,285 / 279,188 − 330 / 297,703). Other categories can offset part of that difference. |
| Which seal deviations are open on L03? | One investigation, D0020 on B000342, at the 30 November cutoff. This is a status snapshot across dates, not a June cohort. |
| Which corrective actions are overdue for L03 seal defects? | Two. A00051 belongs to D0051 and was due 3 June. A00087 belongs to D0087 and was due 11 September. Neither belongs to D0020. |
| Summarise the findings for an engineering review meeting. | Five prior supported answers with their own scopes. Expand sources before sharing a summary. |

Open **Inspect sources and records** for identifiers, denominators and filters. In Improvement select L03 and Seal defect. Find the two overdue actions and then switch to Unresolved. Open D0020 to see its own completed corrective action A00020. Closing a task and resolving the investigation are separate events.

[June comparison](verification/phase5b/screenshots/Comparison.png) · [Contribution](verification/phase5b/screenshots/Gap.png) · [Open investigation](verification/phase5b/screenshots/SealIssue.png) · [Review](verification/phase5b/screenshots/Brief.png)

**Suggested review question.** Do the inspection samples and batch mix support comparing the two lines? The observed difference provides a reason to investigate. The data cannot establish a root cause or authorise a process change.

## 3. Verify boundaries and finish the review

- Reset and ask “How did L01’s rejection rate evolve from August to November?” Inspect the four months, then ask “And for line 2?” Verify that the line changes and the period stays fixed. The L01 period rate uses 14,036 rejected out of 1,175,040 produced. [Trend](verification/phase5b/screenshots/Monthly.png)
- Ask “What is the deadline for A00131 and its related project's handover?” Check the action due 26 November and PR007 milestone M0073 due 15 December. A future target can be known at cutoff. December production cannot. [Registered dates](verification/phase5b/screenshots/Dates.png)
- In Knowledge assistant search “When is handover due for PR010?” Compare DOC-P04, milestone register line 13, with M0103 due 28 November. A quotation never changes the register. [Citation](verification/phase5b/screenshots/Quotation.png)
- Meeting intelligence has a separate L02 example. Extract it, confirm the relative date and the missing owner and deadline against the original lines, then review each row before CSV export. Leave unknowns unassigned. Editing a reviewed field requires review again. [Draft review](verification/phase5b/screenshots/Meeting.png)
- Weekly reporting uses fixed complete weeks. Generate HTML and JSON for 23–29 November versus 16–22 November. Expect 262,031 accepted units and a weighted defect rate moving from 1.42% to 1.36%. This report covers the department independently of chat. [Sample report](samples/Engineering_Review_2026-11-30.html)

The [workflow regression](tests/test_phase5b.py) compares assistant results with SQLite and the analytical export. The [browser trace](verification/phase5b/trace5bfinal.log.txt) records selected values. The [test record](TEST_RESULTS.md) separates browser, static, simulated, genuine, owner-confirmed and pending checks.
