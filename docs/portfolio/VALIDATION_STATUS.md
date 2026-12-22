# Validation status · 22 December 2026

Phase 5C.4 is final local acceptance. The table distinguishes current technical runs, owner-confirmed observations and pending checks.

| Area | Status and scope |
|---|---|
| Pipeline/integration | Fresh PASS in v0.5C: 20 scalar KPIs, 17 exports and 44 × 9 line-month values plus grouped checks.  |
| Regression | Fresh PASS in v0.5C: 268 pytest tests, original 79/79, main replay 53/53, reserve 8/8. Overlapping case counts are not additive. |
| Simulated provider | Fresh ten simulated attempts, nine responses, one injected failure, six accepted, four fallbacks. Not genuine API results. |
| Native Power BI | Owner-confirmed PASS: open/refresh, 79 baseline DAX result rows, slicer/chart and packaging/project/improvement interactions, batch drill-through, save/reopen/refresh, corrected Back using Ctrl+click with originating filters retained. |
| Exhaustive native validation | NOT ESTABLISHED: Desktop build, complete unrounded native totals and all 396 native slice cells. No independent Desktop execution here. |
| Browser and Streamlit | Fresh Chromium 158 representative dashboard and all four Streamlit workspaces, comparison/evidence, review-gated CSV and weekly HTML/JSON downloads; two locator errors retained and corrected. Gallery uses archived real screenshots. |
| Genuine OpenAI | Owner-provided post-patch JSON: six requests, six successful responses, zero transport failures, five correctly accepted selections, seven correct final applicable outcomes, one appropriate ambiguity fallback, no unnecessary fallback among five supported requests. |
| Other | Python 3.11 local execution, remote CI, human productivity study and production/security/regulatory validation NOT RUN / not established. |

## Genuine post-patch evaluation

[Unmodified owner JSON](../../verification/phase5c3/live-post-patch1-20261222-151258.json). Model `gpt-4.1-mini`; mean latency across six transport responses = 2,239.37 ms (approximately 2.24 s); cost unavailable.

| Scenario | Provider result | Final result |
|---|---|---|
| Interpret | downtime_min / highest / default grouping accepted | Correct intent and grounding |
| Context | downtime_min / highest / default grouping accepted | Correct intent and grounding |
| Compare | defect_rate / default / default grouping accepted | Correct intent and grounding |
| Brief | Approved detail/focus accepted | Grounded; intent not separately scored |
| Ambiguity | scorecard rejected; local fallback | Correct intent and grounding / clarification |
| Citation | Approved passage selection accepted | Grounded; intent not separately scored |
| Local refusal | No API request | Correct refusal and grounding |

Earlier [post-correction JSON](../../verification/phase5c2_patch1/live-post-correction-20261222-145811.json) had six responses, two accepted selections, four fallbacks and seven correct final applicable outcomes. Three analytical responses selected invalid month grouping for date-filtered requests. Patch 1 clarified grouping and conditionally exposed the monthly enum only for explicit monthly outputs; shared local validation rejects unsupported selections rather than coercing them. All three are accepted with default grouping in the final owner retest. This supports the targeted correction only. It cannot establish general AI accuracy or causality. No paid calls made during 5C.3.

[Original owner acceptance](../../evaluation/phase5c1/OWNER_ACCEPTANCE.md) · [Grouping correction](../../verification/phase5c2_patch1/CORRECTION.md) · [Historical tests](../../TEST_RESULTS.md) · [Limitations](../../LIMITATIONS.md).
