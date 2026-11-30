# TP-Cause — G01 Priority 2-D Static Audit: Reconciler v4.7, v4.3, v4.4, and Batch Generator v2.2

**Record status:** READ-ONLY STATIC AUDIT — PRIORITY 2-D REVIEW  
**Date:** 2026-11-27  
**Review ref:** `docs/project-records-consolidation-2026-11-27`

## 1. Reviewed files and identity

| File | Remote Git blob SHA | Lines |
|---|---|---:|
| `05_Scripts/reconcile_layer1_unified_v4_7.py` | `684987e1f1d871c4040803556a6cb94c82a4303d` | 1,989 |
| `05_Scripts/other_audit_scripts/reconcile_layer1_unified_v4_3.py` | `830148ce5721526d79b89d27c18cf66d13575e01` | 1,275 |
| `05_Scripts/other_audit_scripts/reconcile_layer1_unified_v4_4.py` | `fdfb64b9c40cb7cdccd658644077a14b938b9d8f` | 1,437 |
| `05_Scripts/other_audit_scripts/regenerate_tp_cause_layer1_batches_v2_2.py` | `7aff43c9b22dc0d0e1f284c43c7f2fdfe15bcb82` | 607 |

The identities above are Git blob identifiers for the reviewed online branch files, not SHA-256 hashes of the file bytes. Local byte identity was not independently checked. No script, test, workflow, ZIP operation, or data transformation was executed.

### v4.3 identity qualification

The G01 handover refers to a previously inspected Drive copy of v4.3 and explicitly records that local byte identity was unverified. This report reviews the repository copy at `05_Scripts/other_audit_scripts/reconcile_layer1_unified_v4_3.py`. It does not assert that this online copy is byte-identical to the earlier Drive copy or to the SHA-256 claim in `BASELINE_IMPORT_MANIFEST.csv`.

## 2. Cross-file findings

| Control | v4.7 | v4.3 | v4.4 | v2.2 |
|---|---|---|---|---|
| Input paths independent of CWD | FAIL | FAIL | FAIL | FAIL |
| Explicit symlink rejection / canonical input-root policy | NOT DEMONSTRATED | NOT DEMONSTRATED | NOT DEMONSTRATED | NOT DEMONSTRATED |
| Pinned expected source digest comparison | NOT DEMONSTRATED | NOT DEMONSTRATED | NOT DEMONSTRATED | NOT DEMONSTRATED |
| No-write / read-only entrypoint | FAIL | FAIL | FAIL | FAIL |
| Output overwrite / collision safeguards | NOT DEMONSTRATED | NOT DEMONSTRATED | NOT DEMONSTRATED | FAIL — fixed ZIP names opened with `w` |
| Input hash metadata | YES — computed and recorded | YES — computed and recorded | YES — computed and recorded | YES — computed and recorded |
| Output hash metadata | YES — per-output hashes | NO — output names only | NO — output names only | Per-member hashes inside ZIP manifest; no pinned output artifact identity |

## 3. File-specific findings

### 3.1 Reconciler v4.7

- `RAW_SOURCE`, audit sources, DAG sources, resolution inputs, and `OUT_DIR` are relative paths (configuration begins at line 54; `OUT_DIR` at line 153). Their resolution depends on the process CWD.
- `validate_source_exists()` checks existence and member presence and records computed hashes (approximately lines 765–808). No comparison to pinned expected source digests is demonstrated.
- Input checks use `Path.exists()`; no explicit symlink rejection or canonical input-root policy was observed.
- `main()` creates a timestamped output directory with `exist_ok=True` (lines 1190–1191) and writes multiple outputs.
- The manifest records the script's own hash and per-output hashes (approximately lines 1749–1767). `Path(__file__).resolve()` resolves the script path only; it does not secure the relative input paths.
- The entrypoint runs the 56-test suite and writes the test report before checking `--self-test` (lines 1975–1987). Thus `--self-test` still writes `tp_cause_v4_7_unit_test_report.json` or the supplied `--test-report` path. Without `--self-test`, the data workflow runs.
- Same-second run-id collisions can reuse the output directory because it is created with `exist_ok=True`.

**Assessment:** G01-D FAIL / NOT DEMONSTRATED. Output hashing is a traceability improvement, not source identity enforcement or read-only isolation.

### 3.2 Reconciler v4.3 (repository copy)

- `RAW_SOURCE`, audit inputs, DAG inputs, resolution inputs, and `OUT_DIR` are CWD-relative (configuration begins at line 54; `OUT_DIR` at line 142).
- `validate_source_exists()` uses `exists()`, checks ZIP member presence, and computes file/container/member hashes (approximately lines 456–488). It does not compare them with pinned expected digests.
- The raw loader checks row-length consistency; the main flow checks 621 named columns and duplicate raw headers. Those structural checks do not establish source binary identity.
- `main()` creates the output directory with `exist_ok=True` (lines 820–821), then writes CSV and JSON files. Its manifest records output filenames, not per-output hashes (approximately lines 1251–1267).
- The module entrypoint invokes `main()` directly (lines 1273–1275); no no-write or self-test mode was observed.
- Explicit symlink rejection and canonical input-root enforcement were not observed.

**Assessment:** G01-D FAIL / NOT DEMONSTRATED for the repository copy. This does not retroactively verify the separate Drive-copy finding.

### 3.3 Reconciler v4.4

- The source and supporting audit/DAG/resolution paths are relative (configuration begins at line 54; `OUT_DIR` at line 149).
- `validate_source_exists()` checks existence and ZIP-member presence and records computed hashes (approximately lines 485–520), but no pinned expected digest comparison is demonstrated.
- The path checks use `exists()`; explicit symlink rejection and canonical-root enforcement were not observed.
- `main()` creates a timestamped output directory with `exist_ok=True` (lines 907–908) and writes CSV/JSON outputs. The manifest records output filenames, not per-output hashes (approximately lines 1413–1429).
- The module entrypoint invokes `main()` directly (lines 1435–1437); no no-write mode or isolated self-test mode was observed.
- Same-second run-id collisions can reuse the output directory.

**Assessment:** G01-D FAIL / NOT DEMONSTRATED.

### 3.4 Batch generator v2.2

- `RAW_ZIP` is a relative path (line 34). The missing-file message uses `zip_path.resolve()` (line 208), but this is only diagnostic path rendering; it is not a symlink rejection or canonical-root security control.
- The loader checks ZIP existence and expected member name and validates the raw TSV header/row lengths. It computes SHA-256 values for the manifest but does not compare the source against a pinned expected digest.
- `write_zip_from_dict()` opens the output ZIP in mode `"w"` (line 242). The Batch 1 and Batch 2 builders target fixed relative root filenames (approximately lines 341 and 594).
- `main()` invokes both `build_batch1()` and `build_batch2_abc_v2()` (lines 597–605). Running it from the repository root can overwrite both existing untracked Batch ZIP files.
- The Part J assignment remains the legacy conditional candidate with unresolved eligible-subpopulation design; it does not enforce the v2.4 95-field exclusion contract.
- The manifest records `layer1_locked: false` (line 238), consistent with the script's non-locking role.

**Assessment:** G01-D FAIL / NOT DEMONSTRATED. **Do not execute v2.2 in the current repository worktree.** It is a legacy generator with overwrite-capable output paths and a Part J policy that predates v2.4.

## 4. v2.2 versus v2.3 comparison

A line-level comparison of the two repository files found the differences confined to version labels, the referenced compatible reconciler version, and row-length diagnostic wording. No substantive behavioral change was identified in the reviewed source. Both versions:
- use CWD-relative raw and output paths;
- compute hashes without enforcing pinned expected source digests;
- write Batch 1 and Batch 2 ZIPs using fixed filenames and mode `w`;
- retain the legacy unresolved Part J conditional-candidate assignment;
- lack the v2.4 exact 95-field exclusion assertion.

This comparison is limited to the two online repository copies.

## 5. Gate interpretation and Priority 2 completion

- **Priority 2-A:** paired static review completed for Reconciler v4.9 and Generator v2.4.
- **Priority 2-B:** static review completed for legacy Generator v2.3.
- **Priority 2-C:** static review completed for Reconciler v4.5, Reconciler v4.6, and Valve Gate Audit.
- **Priority 2-D:** static review completed for Reconciler v4.7, repository-copy Reconciler v4.3, Reconciler v4.4, and legacy Generator v2.2.
- **Priority 2 script inventory:** the handover's 10-file script inventory has now been covered by separate Priority 2-A through 2-D audit records.
- **G01-D:** remains `FAIL — INSPECTED SCRIPTS`; common path, pinned-identity, symlink, and write-safety gaps remain.
- **G01 overall:** remains `UNRESOLVED`.

Completing the static review order is not equivalent to repairing the controls, proving local/remote binary identity, or authorizing execution.

## 6. Next governance stage

The handover identifies Priority 3 as future design work: operationalize the principles in the Manifest & Symlink Proposal and G01 Owner Decision across the confirmed operational scripts. This is a design/review stage only. Any code changes, manifest edits, symlink disposition, or controlled execution require separate explicit owner authorization.

**Non-authorization boundary:** No code edits, script execution, ZIP generation, manifest edits, symlink operations, or raw/batch artifact changes are authorized by this report. `MDM = NOT AUTHORIZED`; `Training = STOPPED`; `Empirical Validation = PENDING`.
