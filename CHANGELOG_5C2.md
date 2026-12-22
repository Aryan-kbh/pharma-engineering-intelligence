# Phase 5C.2 patch 1 | v0.5C2 patch 1

22 December 2026. Targeted AI correction, not a new development phase.

- Owner-verified native Back action works using Ctrl+click, returning with filters retained. Power BI source and model unchanged.
- Preserved the original genuine post-correction report: six responses, seven successful final scenario outcomes, two accepted provider selections, four fallbacks. Three date-filtered analytical scenarios incorrectly chose grouping=month.
- Clarify grouping versus date filtering in provider instructions; expose month in the strict schema only for explicit monthly output requests in bounded resolved context; reject unoffered month choices and use the same local cue predicate; recognise trend and monthly as equivalent local view cues. No changes to analytical computation, reference model, safety, fallback or existing datasets.
- 14 new regression cases; full 268/268, original 79/79, main 53/53, reserve 8/8, ten simulated attempts and source/frozen checks passed. No genuine post-patch request made; one bounded retest remains.
- [Correction evidence](verification/phase5c2_patch1/CORRECTION.md) and [handover](NEXT_STAGE.md). Phase 5C.3 has not begun.

---

## Historical v0.5C2 release candidate changelog

# Phase 5C.2 | v0.5C2 release candidate

22 December 2026. Targeted correction only; not a public release or regulated system.

- AI: safeguard ambiguous performance requests, preserve verified fallback answers on provider abstention, recognise runtime-loss phrasing, pass bounded resolved context with approved function definitions, constrain contextual selection; use a structured detail/focus selection and local rendering for review briefs. Add 13 targeted regression probes and sanitised provider diagnostic fields. No live improvement claim.
- Power BI: replace the Back to quality textbox with an actionButton using the native Back action. Keep original ID, geometry, colour and label; remaining report and semantic model unchanged. Native confirmation pending. Source authoring reference: Microsoft Skills for Fabric [button guide](https://github.com/microsoft/skills-for-fabric/blob/main/skills/powerbi-report-cli/references/authoring/button.md) and [action types](https://github.com/microsoft/skills-for-fabric/blob/main/skills/powerbi-report-cli/references/authoring/button-part-02.md).
- Preserve all three genuine historical files and sanitised owner acceptance notes. Preserve frozen original and Phase 5A expected answers, 23/53 first-pass result, offline workflow, analytical exports and KPI definitions.
- Release hygiene: separate original private archives, remove nested recovery and local artefacts, replace earlier report backup with invariant references, pin tested direct dependencies, align package version/CI and update instructions.
- Verification: 254 pytest passes, 79/79 original, 53/53 main, 8/8 reserve, ten simulated attempts and integration pass. Full genuine provider retest and native Back action pending.

See [AI correction report](verification/phase5c2/AI_CORRECTIONS.md), [repository hygiene](verification/phase5c2/REPOSITORY_HYGIENE.md), [test results](TEST_RESULTS.md) and [handover](NEXT_STAGE.md).
