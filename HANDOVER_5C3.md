# Exact Phase 5C.4 handover | v0.5C3

**Status: ready for separately authorised final acceptance; not yet a final verified release. Phase 5C.4 has not begun.** Keep v0.5C3 and the prior checkpoints immutable. No new features or redesign. No paid requests or publication.

## Input and scope

Use the complete `Pharma_Engineering_Intelligence_v0.5C3.zip` from Phase 5C.3. Read [development state](DEVELOPMENT_STATE.md), [changelog](CHANGELOG_5C3.md), [test results](TEST_RESULTS.md), [limitations](LIMITATIONS.md), [validation status](docs/portfolio/VALIDATION_STATUS.md) and section 5C.4 of [master specification](PHASE_5C_MASTER_SPEC.md). The latest owner evidence is already incorporated; do not repeat the paid provider retest or the corrected native Back check unnecessarily. Retain all original JSONs and historical first-run evidence.

## When separately authorised, execute once in a fresh environment

1. Clean-extract into a disposable directory; verify archive integrity, path safety, source tree, portability and immutable backup.
2. Install documented dependencies using Python 3.12 and Node 18+; record exact runtime and versions. Run from extracted repository root. Example commands on Windows (macOS/Linux use the corresponding venv executable):
   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-app.txt
   .\.venv\Scripts\python.exe -m pip check
   .\.venv\Scripts\python.exe -m pytest -q
   .\.venv\Scripts\python.exe -m evaluation.run
   .\.venv\Scripts\python.exe verification\phase5b\check_sources.py
   .\.venv\Scripts\python.exe -m evaluation.phase4b.integration
   .\.venv\Scripts\python.exe -m evaluation.phase5a.run main
   .\.venv\Scripts\python.exe -m evaluation.phase5a.run reserve
   .\.venv\Scripts\python.exe -m evaluation.phase5a.provider --out build/final-provider-simulated.json
   ```
   Last command is simulated only. Preserve outputs, failures and environment details. Verify frozen digests before configuring any native working copy; use `sha256sum -c verification/phase5c2/frozen.sha256` where available or equivalent Python verification. Do not write to the frozen data.
3. Representative offline dashboard and Streamlit smoke checks (all workspaces, L03 comparison/evidence, review/export and weekly HTML/JSON). Use [DEMONSTRATION](DEMONSTRATION.md); distinguish actual UI checks from local logic checks. Check report/semantic-model source and avoid claiming unexecuted native DAX or remote CI. Owner acceptance remains recorded. Native full-precision totals/slices and Desktop build remain unestablished unless new owner evidence supplied.
4. Confirm README links, screenshot paths, package/release labels, docs and evidence, no secrets/private paths, no local caches or unrelated material. If a material reproducible defect prevents acceptance, document and narrowly correct only within authorised scope; retain the failure. No redundant audits without reason.
5. Produce complete final `Pharma_Engineering_Intelligence_v0.5C.zip`, change/verification notes, release checklist and exact GitHub publication steps; preserve immutable prior checkpoint. Explicitly distinguish release candidate from fully verified publication if owner checks or remote CI pending. Do not select a license or publish. Await separate owner approval of destination, visibility, content and license choice.

## Copy/paste continuation prompt

> Execute only Phase 5C.4 using the attached Pharma_Engineering_Intelligence_v0.5C3.zip and the embedded PHASE_5C_MASTER_SPEC.md. Follow NEXT_STAGE.md exactly. Run one fresh-extraction final acceptance, preserve actual results and failures, verify documentation and portable tree, deliver the final v0.5C ZIP and release checklist. Do not redesign, expand features, make paid API requests or publish to GitHub. Stop after final acceptance and delivery.
