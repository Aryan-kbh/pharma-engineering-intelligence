# Limitations

- All data and documents are synthetic and describe a fixed snapshot. There is no pharmaceutical deployment or connection to Novo Nordisk.
- The model is not validated for GxP, regulatory decisions or batch release. It cannot change operational settings or approve actions.
- Weighted rates and recurrence are descriptive, not causal. Current work status cannot reconstruct historical statuses without event history.
- Local analytical queries use bounded scopes; unsupported requests may require clarification. Document retrieval may miss paraphrases or relevant source lines.
- Optional provider responses are constrained and validated, but novel phrasing may fail. The small synthetic evaluation does not establish general model accuracy. Keep credentials and real operational information out of the system.
- Meeting drafts must be reviewed against source notes; exports never modify the register. Weekly reports compare complete weeks with status at cutoff.
- Native Power BI acceptance is owner-confirmed; exhaustive full-precision native reconciliation and platform-specific validation remain unestablished. Browser screenshots are from the standalone report and Streamlit, not native Desktop.
- Automation is demonstrated, but no employee time savings, production readiness or regulatory compliance have been measured.

See [validation](VALIDATION.md).
