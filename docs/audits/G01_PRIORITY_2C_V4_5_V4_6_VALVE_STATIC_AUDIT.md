# TP-Cause — G01 Priority 2-C Static Audit: Reconciler v4.5, Reconciler v4.6, and Valve Gate Audit

**Record status:** READ-ONLY STATIC AUDIT — PRIORITY 2-C REVIEW  
**Date:** 2026-11-27  
**Review ref:** `docs/project-records-consolidation-2026-11-27`

## 1. Reviewed files and identity

| File | Remote Git blob SHA | Lines |
|---|---|---:|
| `05_Scripts/reconcile_layer1_unified_v4_5.py` | `8c68a4e19422a53f59fdfe7796991a8a43c859a8` | 1,441 |
| `05_Scripts/reconcile_layer1_unified_v4_6.py` | `2ca73aaef8705c1aa57eb498c00a79a1b89d75b4` | 1,761 |
| `05_Scripts/audit_valve_type_gates_2071.py` | `363ec2137856bea5deea9957a48573a3756a25ce` | 243 |

The review inspected the online branch copies only. Local byte identity was not independently established. No Python code, tests, scripts, data transformations, or workflows were executed.

## 2. Cross-file control assessment

| Control | v4.5 Reconciler | v4.6 Reconciler | Valve audit |
|---|---|---|---|
| Input paths independent of CWD | FAIL | FAIL | FAIL |
| Explicit symlink rejection / canonical input-root policy | NOT DEMONSTRATED | NOT DEMONSTRATED | NOT DEMONSTRATED |
| Pinned expected source digest comparison | NOT DEMONSTRATED | NOT DEMONSTRATED | NOT DEMONSTRATED |
| Read-only / no-write execution mode | FAIL | FAIL | FAIL |
| Safe output collision / overwrite handling | NOT DEMONSTRATED | NOT DEMONSTRATED | NOT DEMONSTRATED |
| Full ZIP integrity test across all members | NOT DEMONSTRATED | NOT DEMONSTRATED | NOT DEMONSTRATED |
| Input hash metadata | YES — computed and recorded | YES — computed and recorded | YES — computed and recorded |
| Output file hashes in manifest | NO — output names only | YES — per-output hashes | NO — output names only |

## 3. File-specific findings

### 3.1 Reconciler v4.5

**Path and source identity**
- `RAW_SOURCE`, audit ZIPs, DAG sources, resolution CSVs, and `OUT_DIR` are relative paths (configuration begins at line 54; `OUT_DIR` at line 153). Their resolution depends on the process CWD.
- `validate_source_exists()` checks existence and ZIP-member presence and computes file/container/member hashes (approximately lines 489–520). The hashes are recorded; no comparison to a pinned expected source digest is demonstrated.
- The input existence checks use `Path.exists()`; explicit symlink rejection, `lstat()`, and canonical-root enforcement were not observed.
- The raw loader checks row lengths and the named-column schema, but the reviewed path does not establish a fixed, externally pinned source identity.

**Execution and outputs**
- `main()` begins at line 911 and creates the output directory with `mkdir(parents=True, exist_ok=True)` before source validation (line 912).
- The normal entrypoint writes multiple CSV and JSON outputs into the timestamped relative output directory; output writes occur throughout the main workflow, and the report and manifest are written near lines 1417 and 1433.
- The manifest records output filenames, not per-output SHA-256 values.
- The file calls `main()` directly from its module entrypoint (lines 1439–1441); no CLI dry-run or no-write mode is present.
- Because the timestamp is generated at second resolution and the output directory uses `exist_ok=True`, repeated runs sharing the same run-id can reuse a directory and overwrite files.

**Assessment:** G01-D FAIL / NOT DEMONSTRATED for this script.

### 3.2 Reconciler v4.6

**Path and source identity**
- The input source, audit sources, DAG sources, resolution CSVs, and output directory remain CWD-relative (configuration begins at line 54; `OUT_DIR` at line 153).
- `validate_source_exists()` checks existence and member presence and records computed hashes and dimensions (approximately lines 644–674); it does not compare source digests against pinned expected values.
- Explicit symlink rejection and canonical input-root enforcement were not observed.
- At line 1631, `Path(__file__).resolve()` resolves the script's own path for its manifest. This does not resolve or secure the relative input paths and is not a substitute for an input-path policy.

**Execution and outputs**
- `main()` creates the timestamped output directory with `exist_ok=True` (lines 1074–1075) and writes CSV/JSON outputs.
- The manifest records the script's own SHA-256 and per-output byte counts/SHA-256 values (approximately lines 1631–1650). This is a useful provenance improvement over v4.5, but it does not pin or enforce the expected hashes of inputs.
- The entrypoint runs the 34 unit tests and writes the test report before checking `--self-test` (lines 1747–1759). Therefore `--self-test` is not a no-write mode: it still writes `tp_cause_v4_6_unit_test_report.json` or the user-specified `--test-report` destination.
- Without `--self-test`, the main data workflow runs (line 1760), creating further outputs. The CLI does not provide a true read-only validation path.
- The timestamped output directory also uses `exist_ok=True`, so same-second run-id collisions can reuse an existing directory.

**Assessment:** G01-D FAIL / NOT DEMONSTRATED for this script. The output-hash and script-identity manifest fields improve traceability but do not cure CWD dependence, unpinned inputs, symlink controls, or write behavior.

### 3.3 Valve type response-gate audit

**Path and source identity**
- The raw ZIP path is relative (line 39).
- `load_raw_strict()` uses `Path.exists()` (line 74), opens the ZIP, reads the expected TXT member, and checks the 621 named-column count and row-length consistency (approximately lines 73–104).
- No duplicate named-header check or fixed physical-header-width/blank-position contract was observed.
- No explicit symlink rejection, canonical-root policy, or pinned expected ZIP/TXT digest comparison was observed.
- The script records computed input ZIP/TXT hashes in its manifest, but that is provenance metadata rather than fail-fast identity enforcement.

**Execution and outputs**
- `audit_valve_gates()` creates its timestamped output directory with `exist_ok=True` (line 112) and writes cross-tabs, out-of-gate records, year/report-type summaries, and JSON.
- The manifest's `outputs` field is a sorted list of filenames (line 216); it does not contain per-output SHA-256 values, despite the module docstring's broader “manifest + SHA-256 hashes” wording. Input hashes are recorded.
- The script name/docstring refers to a 2,071-record audit, but the reviewed loader/main path does not assert that the loaded record count equals 2,071.
- The timestamped output directory is CWD-relative; no no-write mode or isolated test entrypoint is present. The module calls `main()` directly (lines 226–243).

**Assessment:** G01-D FAIL / NOT DEMONSTRATED for this script.

## 4. Comparative interpretation

1. v4.6 improves output provenance relative to v4.5 by recording the script hash and output hashes. It still does not compare source files against pinned expected hashes.
2. v4.6's `--self-test` is not side-effect-free because the test report is always written before the branch that suppresses `main()`.
3. The valve audit preserves raw and normalized strings separately, which is useful for evidence review; however, its output manifest records names rather than output hashes, and its source schema validation lacks an explicit duplicate-header check.
4. All three scripts create outputs. None should be treated as read-only merely because their purpose is audit or reconciliation.
5. No evidence in this review establishes that the current local raw archive or local audit ZIPs match the remote scripts' expected inputs.

## 5. Gate interpretation

- **G01-D:** FAIL / NOT DEMONSTRATED for all three inspected scripts.
- **Priority 2-C:** static inspection of the three named files is complete.
- **G01 overall:** remains `UNRESOLVED`; the remaining Priority 2-D script family has not yet been reviewed.
- This record does not alter Layer 1 lock status or grant execution permission.

## 6. Next audit order

Per the G01 handover sequence, the next static review is Priority 2-D:
1. `reconcile_layer1_unified_v4_7.py`
2. `reconcile_layer1_unified_v4_3.py` — a prior Drive copy was reportedly static-failed; local byte identity remains unverified.
3. `reconcile_layer1_unified_v4_4.py`
4. `regenerate_tp_cause_layer1_batches_v2_2.py`

**Non-authorization boundary:** No code edits, script execution, ZIP generation, manifest edits, symlink operations, or raw/batch artifact changes are authorized by this report. `MDM = NOT AUTHORIZED`; `Training = STOPPED`; `Empirical Validation = PENDING`.
