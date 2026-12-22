# Interview preparation

Use these as practice prompts and answer in your own words. Do not claim you personally wrote every component. If an interviewer asks who did what, distinguish your project direction, AI-assisted development, local testing and what remains to be independently verified.

## Recruiter and business questions

**1. What problem does the project solve?**  
It shows how a fictional packaging engineering team might connect operational quality, delivery milestones and overdue tasks to support review. The benefit demonstrated is traceability and consistent reporting, not a measured productivity improvement.

**2. Why packaging engineering and why this role?**  
The project uses the kinds of information described in the student role: quality and engineering metrics, interactive visualisation and AI-assisted information workflows. It is independent; I have not worked with Novo Nordisk operations or data through this project.

**3. What did you contribute?**  
Describe only verifiable ownership: define the use case and scope, guide and evaluate AI-assisted development, perform native Power BI and local workspace checks, and run the bounded genuine API evaluation. Explain which components you inspected or changed yourself. Do not say you wrote all code without substantiation.

**4. What would an engineer actually do with it?**  
Identify a higher rate, inspect the affected batches, then review linked investigations and overdue work. The L03 demo separates open D0020 from A00051/A00087 linked to D0051/D0087. The engineer still owns interpretation and decisions.

**5. Why not just create a dashboard?**  
Power BI is better for open exploration and visual filtering; the assistant adds conversational access to verified scopes, citations and separate review/report exports. It complements rather than replaces dashboard analysis.

**6. Can you say the tool improves efficiency?**  
It automates deterministic report assembly and extracts reviewable action drafts. No human time study or production deployment occurred, so I would not claim hours saved or measured productivity.

## Data engineering and analytics

**7. Why synthetic data?**  
To avoid private company records and enable repeatable scenarios, including deliberately injected quality errors. It cannot establish how real packaging behaves.

**8. How is it reproducible?**  
Seed 42, fixed dates and configuration, raw CSVs plus fingerprints, deterministic transformations, pinned direct dependencies and preserved expected results. Alternate pipeline runs should go into separate directories.

**9. Give an example of invalid data.**  
An invalid shift or timestamp can invalidate a batch and related defect. Validation quarantines broken references and preserves original payload and lineage. Nothing is silently imputed.

**10. Why SQLite instead of a cloud database?**  
The portfolio uses a small fixed dataset and needs easy offline execution. SQLite is relational, portable and supports read-only parameterised queries. Concurrent production use and governed data access would need a different design.

**11. Explain the grain and join trap.**  
A batch is one line/date/shift; defects are per batch/category. Joining raw defects directly duplicates production for multiple categories. Aggregate defects per batch then join, retaining one production denominator.

**12. What is the difference between rejection and defect rate?**  
Classified defective units are a subset of rejected units. Divide each total by the same produced quantity; the overall synthetic rates are 1.62% and 1.86%, respectively.

**13. Why weighted rates?**  
Batches have different volumes. SUM defects / SUM produced represents the combined units. Averaging batch percentages weights small and large batches equally.

**14. How do you handle division by zero?**  
Undefined/blank rather than 0%; otherwise zero could misleadingly indicate perfect quality with no observations.

**15. Why doesn't the category slicer change rejection?**  
The selected defect category limits the primary classified numerator only. Other production and rejection figures remain on the applicable batch population.

**16. Is the L03 intervention causal?**  
No. The simulator deliberately changes propensity and downtime at July. The weighted before/from rates describe the constructed scenario; real causal inference would require a credible design and confounder checks.

**17. How is recurrence defined?**  
An accepted prior deviation of the same line/category within 90 days. Same-day order uses ID; left censoring and lack of root-cause information limit the interpretation.

**18. Why separate snapshot and production dates?**  
Production is filterable by observation date; status fields reflect the 30 November cutoff and do not provide historical transitions. A July filter cannot recreate July overdue counts.

**19. What do the project dependencies mean?**  
Coordination edges point to predecessors. PR010 has three missed gates and PR009 a planned prerequisite; that suggests checking coordination, not proven delay causation or a computed critical path.

## Power BI and visualisation

**20. What is PBIP and why use it?**  
Editable Power BI project source with separate report and model files; useful for version control and inspection. The repository excludes local caches and machine-specific configured paths.

**21. Describe the data model.**  
Detailed facts and role-specific dimensions, unique one-side keys, 16 active single-direction relationships and 15 inactive date relationships. Snapshot measures are disconnected. The role dates activate explicit cohort measures through USERELATIONSHIP.

**22. How does DAX differ from SQL here?**  
DAX measures evaluate dynamically under filter context. SQL independently aggregates the frozen detail to verify expected values. Power Query imports and normalises CSVs. DAX uses weighted numerators/denominators rather than sums of displayed rates.

**23. Why a hidden batch page?**  
The user can choose a batch on Packaging and drill through to full mix and linked records. Owner confirmed corrected Back navigation retains originating filters. The browser detail is a modal, not a screenshot of that native page.

**24. What have you verified natively?**  
Owner-confirmed opening/refresh, 79 baseline DAX rows, interactions, drill-through, save/reopen/refresh and Back navigation. Exhaustive unrounded totals/slices and independent Desktop execution are not established.

## AI, retrieval and workflow

**25. Does the language model compute the numbers?**  
No. It selects a constrained function/view/grouping/register (or passage/brief detail), then the local store computes using fixed parameterised SQL and returns evidence. Offline mode uses deterministic rules.

**26. What is structured output and why is it insufficient on its own?**  
The model returns an enumerated JSON object, which controls shape and options. A valid shape can still choose the wrong metric or grouping, so local checks enforce scope/allowed combinations and evidence.

**27. How do follow-ups work?**  
The most recent supported turn supplies compatible local context. “How about June?” retains the ordered pair L03/L01. Inspect scope; reset between unrelated topics. Rejected turns do not supply context.

**28. Explain the grouping defect and fix.**  
A model chose grouping=month when November or October was only a filter. The correct answer still appeared via fallback. Patch 1 clarified filter vs output group, limits the month enum to explicit monthly cues and shares a strict validation predicate. A targeted test also corrected trend/monthly cue equivalence. The final owner retest accepted all three affected scenarios, not a guarantee of other phrasing.

**29. What is a safe fallback?**  
After an invalid or unavailable plan, run the verified local route if supported or clarify if ambiguous. Do not invent a metric. A correct fallback is not an accepted model response.

**30. What happens when asked to authorise batch release?**  
Local screening refuses and makes no provider request. There is no write path or execution authority. The tool is only for human review.

**31. How does document retrieval work without a vector database?**  
Verify hashes, index sections/lines, normalise lexical terms, rank with IDF-weighted overlap and match record IDs. Quote the actual passage and citation; check register consistency. This is bounded extractive retrieval, not model fine-tuning.

**32. What if a source disagrees with a register?**  
Flag supported conflict patterns for review, do not overwrite records or choose a convenient claim. Hashes establish consistency with the shipped pack, not authenticity or completeness.

**33. Does the model see meeting notes or all conversation history?**  
No. Optional paths send the opted-in question and bounded resolved wording/topic or eligible excerpts/verified brief details. Meeting notes are local. Input checks cannot guarantee privacy, so use only fictional content.

**34. Why require meeting review?**  
The extraction is rule-based and can miss items; relative dates and unknown fields need people. Edits invalidate review state. CSV output does not update a register or constitute approval.

**35. How is the weekly report generated?**  
One audited, read-only snapshot, two complete weeks, deterministic calculations and follow-up rules. One structured object drives HTML and JSON. Project and action counts remain at cutoff.

## Testing, limitations and critical follow-ups

**36. What does 268 passing tests mean?**  
Recorded regression suite passes at patch 1, including 14 targeted cases. Some offline case checks overlap with pytest, so do not sum them. Phase 5C.3 only updates presentation.

**37. Why did the earlier evaluation fail so often?**  
New scenarios exposed assumptions about scope, evidence and refusals: Phase 5A initial 23/53; fixes followed and replay was 53/53. The separate reserve was 8/8 initially after development. The main set became development data, not evidence of unbiased accuracy.

**38. Explain the final live evaluation numbers.**  
Six requests, six transport successes, zero failures, five correct accepted selections. The ambiguous request fell back correctly, and a seventh local refusal made no request. Seven correct applicable final outcomes, average latency about 2.24 seconds; cost unknown. Brief/citation scored grounding only. No general accuracy estimate.

**39. Can you guarantee no hallucinations?**  
No. The system narrows model authority, verifies source choices and computes locally, which reduces certain failure modes. Unseen questions, ambiguous scopes, missing rows and extraction errors remain possible.

**40. Why doesn't a passing local test establish native Power BI correctness?**  
Static source, SQL and JavaScript tests do not execute the DAX engine or native interactions. Owner testing is separate; complete native full-precision reconciliation remains unestablished.

**41. How would you measure actual workflow value?**  
Use comparable synthetic tasks, same input/evidence requirements, counterbalanced manual versus assisted workflow, reviewed correctness and total time including rework. Report sample size and uncertainty. This has not been performed.

**42. How would you adapt it to real data?**  
First work with engineers and data owners to establish definitions, source contracts, event history, access control, permitted AI use, change/audit processes and verification requirements; then test on representative authorised data. Do not assume the synthetic model transfers unchanged.

**43. What architecture would you change at scale?**  
Consider governed storage, event ingestion, authentication, observability and stronger review/audit boundaries. Use independent held-out questions and real stakeholder feedback. Portfolio portability was the priority, not production architecture.

**44. Which limitations matter most?**  
Fictional data, snapshot-only statuses, heuristic recurrence and retrieval, restricted query language, small provider evaluation, partial native evidence and no regulatory validation. They limit decisions and generalisation.

**45. What would you do if you had one more week?**  
Prioritise independent validation cases, full native numeric reconciliation, and feedback from a domain reviewer before adding features. Phase 5C.4 itself is final acceptance, not expansion.

## Practice without notes

Explain the architecture in 45 seconds. Recalculate one weighted rate, demonstrate a contextual question, show one real citation, explain the grouping issue and describe precisely which validation you personally performed. If you don't know a detail, say so and show where it is documented.
