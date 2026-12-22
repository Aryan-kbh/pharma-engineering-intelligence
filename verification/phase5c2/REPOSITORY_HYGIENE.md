# Release tree and preservation

Authoritative baseline is the original v0.5B attachment, retained privately unchanged. The local Power BI ZIP is also retained privately unchanged. A comparison of the two identified Desktop save serialisation differences: schema/version metadata, explicit default projection activity and slicer format objects, omitted displayUnits values, minor floating-point geometry differences, filter state on drill-through, report UI defaults, compatibility/model serialization changes, local platform IDs, diagram layout, query tabs, caches and configured model. No independently justified intentional analytical or visual redesign was identified. Preserve the authoritative portable report instead of merging those differences, particularly the saved batch filter and configured model. All original report files except the single Back control match v0.5B byte-for-byte; source check enforces this. Native acceptance of the owner copy does not establish native acceptance of the modified portable copy.

Excluded from public-ready tree:
- Entire recovery/ folder (nested checkpoint ZIP and transient browser scripts); original archive and private checkpoint 01 retain these.
- verification/phase5b/PEI.Report_v0.5A.zip replaced by an invariant manifest extracted from its original bytes (archive SHA retained). Prior 89 visual identities/bindings, page interactions, slicer objects and static resources remain verifiable; additionally all unchanged v0.5B report file hashes are checked.
- Local Desktop .pbi, .platform, configured model, diagram and query tabs not imported. Baseline DAX query files remain.
- Virtual environment, bytecode, pytest caches, editable-install egg-info and generated CI run outputs excluded from ZIP. Historical curated results, screenshots and synthetic snapshot remain.
- Historical development state is in the immutable input archive, not duplicated in the active release tree.

Metadata: PEP 440 0.5rc2 maps to human label v0.5C2. Python 3.11–3.12 support target; 3.12.16 tested locally. Direct pandas 2.2.3, pytest 8.4.2, Streamlit 1.69.0 pinned to verified versions; platform-dependent transitive dependencies may differ. Source-tree launch and editable console entry point supported. Existing CI matrix preserved with explicit Node 22, read-only integration, source checks and frozen snapshot digest verification. No remote execution.

No license chosen, no GitHub publish, no paid requests. Heuristic scan of text for key patterns, private user paths and email addresses produced zero matches (not an exhaustive security proof; binary images/SQLite not scanned by this text pattern check). The original synthetic data and historical screenshots remain. No detected credential values printed.
