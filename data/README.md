# Synthetic data only

Every record in this directory (raw, processed, database and exports) was fabricated by the repository's seeded simulation. These tables contain no actual pharmaceutical company records or confidential information.

- **raw/**: untouched generated fixture and generation config; includes deliberately malformed rows. Do not use for analytics.
- **processed/**: accepted rows after validation, including derived recurrence flag.
- **database/**: SQLite analytical snapshot.
- **exports/**: Power BI-ready detail and derived reconciliation datasets. No real-world performance claim.

The reports folder preserves record disposition, findings, raw payloads and input fingerprints. See the root data dictionary and limitations.
