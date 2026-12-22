# Validation

Recorded local release acceptance (Python 3.12.16; Node 24.24.0).

| Check | Result |
|---|---|
| Automated regression | 268 pytest passes; 79/79 original offline cases |
| Numerical integration | 20 KPIs; 17 exports; 396 monthly line values reconciled |
| Browser | Representative real Chromium smoke tests: four dashboard views and all four Streamlit workspaces, citation and review-gated downloads |
| Native Power BI | Owner-confirmed 79 DAX baseline passes; refresh, slicers, drill-through and corrected Back navigation |
| Simulated provider | 10 attempts, nine responses, one injected failure, six accepted, four fallbacks |
| Small genuine owner test | gpt-4.1-mini: six successful requests, five accepted selections, seven correct final applicable outcomes including a local refusal, one appropriate ambiguity fallback |

[Recorded pytest output](../verification/results/pytest.txt) · [Integration details](../verification/results/integration.txt) · [Genuine provider JSON](../verification/results/live-provider.json).

Initial synthetic development cases passed 23/53; corrected replay 53/53 and the reserve 8/8. Earlier provider responses incorrectly grouped date-filtered questions by month; validated grouping constraints resolved the tested defect. These are small project-specific evaluations, not estimates of general model accuracy. The genuine model's mean latency was approximately 2.24 seconds; cost unavailable. No exhaustive independent native full-precision DAX or regulatory validation. See [limitations](LIMITATIONS.md). Full historical development artifacts are retained privately; only the reproducible regression fixtures and selected acceptance evidence are included here.
