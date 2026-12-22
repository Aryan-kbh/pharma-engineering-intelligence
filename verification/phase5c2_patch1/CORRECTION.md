# Phase 5C.2 patch 1: date filter versus grouping

## Observed owner evidence (22 December 2026)

Native Power BI: owner reports the corrected Back action works using Ctrl+click in Desktop, navigates to the originating report page and retains the original filters. PASS (owner-verified, not independently executed here). No further report edits required. Full-precision native reconciliation remains outside this targeted acceptance.

The original attached [genuine post-correction evaluation](live-post-correction-20261222-145811.json) is preserved byte-for-byte. Model: gpt-4.1-mini. Six genuine requests, six transport responses, zero failures, two accepted selections (brief, citation), four fallbacks (interpret, context, compare, ambiguity). All seven final scenarios passed their applicable intent/grounding checks (brief and citation have grounding-only checks; local refusal made no request). Cost unavailable. The ambiguity scorecard choice was correctly refused by the application; the final answer was a safe clarification.

Interpret, context and compare each returned a schema-valid grouping=month although they asked for period-filtered line results/comparison. The first two selected downtime_min/highest; compare selected defect_rate/default. Validation rejected each as unsupported grouping; verified local results were returned. This directly establishes the recurring selection mismatch, not the model's internal reasoning.

## Cause and small correction

The prior prompt said grouping should be explicit, but the schema always offered month, provided no concrete distinction between a temporal filter and output-row grouping, and the original conversation validator used a broad month/trend/over-time substring check (which could incorrectly treat "last month" as a grouping cue).

- The prompt now defines grouping as the output dimension, distinguishes named/relative/ISO dates and period comparisons from month buckets, and explains that default preserves the deterministic scope, including follow-up ranking.
- The provider schema exposes month only when the same bounded resolved context has explicit monthly cues already supported by the local parser: monthly, trend(s), over time or by month. The conversation normaliser already maps supported paraphrases. Shift/equipment choices and function/view/register constraints remain unchanged.
- Unoffered month selections explicitly raise unsupported grouping. The same predicate is used in the conversation validator, rather than silently accepting or rewriting a returned selection. Existing fallback, grounding, comparison, and safety checks remain.
- The existing view conflict check treated the word trend as different from monthly even though the deterministic parser treats both as monthly output. The patch recognises those equivalent local cues, allowing an explicit trend plus monthly grouping without changing resulting data. This was exposed by a targeted test.
- No changes to SQL, data, metric calculations, reference model, frozen evaluation answers, provider model, Power BI or dashboard definitions. No paid calls made during this patch.

## Evidence and remaining limitation

14 additional injected-transport cases cover alternative ranking, date filters (named month, ISO month and relative month), two-line and two-period comparison, date-only follow-ups using existing or explicit matching function, invalid month selections, explicit monthly/trend requests, incompatible nonproduction combinations and ambiguity. Correct responses are compared against identical deterministic answer objects and inappropriate grouping must fall back, not be coerced. This is diagnostic regression evidence, not a population accuracy estimate.

Initial targeted run: 13 passed, one failed on explicit "trend" because of the existing view conflict check. After the narrow equivalence correction: 14/14 pass. Full suite: 268/268, 14 additional tests. Original 79/79, Phase 5A main 53/53 and reserve 8/8; ten simulated attempts, nine responses, one injected failure, six accepted, four fallbacks, zero genuine requests. All historical evidence remains unchanged. The source verifier and frozen file hashes pass.

A constrained schema removes the invalid month option for ordinary date-filtered requests, but genuine post-patch selection is not measured. The model may still choose a different inappropriate selection or misunderstand novel wording. Safe fallback remains the correct response to unsupported choices, not an accepted live result. No guarantee of five or six accepted genuine selections. One bounded six-request retest is sufficient for the targeted acceptance; no indefinite retries or broader development.
