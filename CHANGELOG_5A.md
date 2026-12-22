# v0.5A changes

This release focuses on internal engineering review, coordination and evidence access using the existing fictional packaging snapshot.

- Added structured scope records for metrics, periods, line and product filters, equipment, shift, batch, linked record IDs, grouping, ranking and context inheritance. The original intent router and read-only store still handle ordinary requests.
- Added prior completed calendar quarters, paired measures, line-to-line reference comparisons, category contributions, linked open work and source-backed review recaps. The comparison and contribution views explicitly show their subtraction order.
- Added authoritative deadline lookup, actual dates, cross-register link checks and warnings for conflicting claims. A document name such as DOC-M03 cannot be read as a milestone ID.
- Added multi-source quotations and abstention on missing evidence. The document set and hash inventory were preserved.
- Added meeting dependencies and unresolved issues, uncertainty checks for owners and dates, and a review warning for tentative statements. The human-reviewed export remains separate from the database.
- Extended optional live selection with grouping and register choices constrained by the original question. Improved private input handling. Added a synthetic opt-in provider harness with separate genuine and simulated records.
- Added 53 frozen main cases, eight reserve cases and ten pytest checks. The first-pass target was missed. See [the report](Phase_5A_Evaluation.html) and [the method](evaluation/phase5a/README.md).
- No new runtime dependencies, visual redesign, dashboard changes, publishing or portfolio work.
