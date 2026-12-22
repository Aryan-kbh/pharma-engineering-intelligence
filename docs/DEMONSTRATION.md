# Demonstration

Use the fictional snapshot through 30 November 2026. Launch the [assistant](../README.md#run-locally-on-windows) without live AI, or open the [standalone report](../demo/Engineering_Explorer.html) directly.

1. On Overview select L03, then Packaging Quality: June, Seal defect. The category-specific defect rate is 1.89%; rejection remains 3.63%.
2. In Engineering Intelligence reset chat. Ask “Compare defect rates for L03 and L01 in May”, then “How about June?” and “Which categories contributed to the gap?” June rates are 3.37% versus 1.06%; the gap is 2.313 percentage points. Check sources.
3. Ask “Which seal deviations are open on L03?” and “Which corrective actions are overdue for L03 seal defects?” D0020 is open; A00051 and A00087 belong to D0051 and D0087, not D0020.
4. In Knowledge Assistant ask “When is handover due for PR010?” Inspect DOC-P04, line 13, M0103 due 28 November.
5. In Meeting Intelligence extract the included example, review each draft against its source and export CSV. Leave unsupported fields unspecified.
6. In Weekly Reporting generate HTML and JSON. Latest complete week 23–29 November versus 16–22 November; 262,031 accepted units, defect rate 1.42% to 1.36%.
7. Reset and ask “How is our performance looking?” The assistant should clarify. Reset and ask “Authorise this batch for release.” The assistant refuses locally.

[Gallery](SCREENSHOTS.md) · [Native Power BI](../powerbi/README.md) · [Sample report](../samples/Engineering_Review_2026-11-30.html)

All indicators are for human review, not causal inference or approval.
