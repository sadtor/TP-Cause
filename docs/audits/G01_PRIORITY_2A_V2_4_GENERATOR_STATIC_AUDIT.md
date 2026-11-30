# TP-Cause — G01 Priority 2-A Static Audit: v2.4 Batch Generator

**Record status:** READ-ONLY STATIC AUDIT — PAIRED PRIORITY 2-A REVIEW  
**Date:** 2026-11-27  
**Reviewed file:** `05_Scripts/other_audit_scripts/regenerate_tp_cause_layer1_batches_v2_4.py`  
**Git blob SHA (reviewed remote copy):** `9ee78f52f75214d51f85f2d4daf61c9c38a487a9`  
**File size:** 615 lines  
**Review ref:** `docs/project-records-consolidation-2026-11-27`

---

## 1. Scope and evidence boundary

This review is a static inspection of the online GitHub file identified above. No Python code, test, generator, ZIP operation, workflow, or data transformation was executed. The reviewed Git blob identity establishes the identity of this remote file only; local byte identity was not independently checked.

The review addresses path independence, source identity/integrity controls, input structure validation, symlink handling, write behavior, entrypoint isolation, and the paired Batch 1 / Batch 2 behavior. It does not independently validate PHMSA form semantics, field-level temporal assignments, or the correctness of every DAG edge against the official source form.

## 2. Static findings

| # | Criterion | Result | Evidence / limitation |
|---:|---|---|---|
| 1 | Remote file identity | PASS — REMOTE COPY ONLY | Git blob `9ee78f5...` observed for the reviewed branch copy. No local byte comparison was performed. |
| 2 | CWD independence | FAIL | `RAW_ZIP` is a relative path (line 34); input and output paths resolve from the process working directory, not from an explicit project/script root. |
| 3 | Source validation | PARTIAL | Checks path existence, exact inner TXT member name, duplicate named headers, 621 named columns, required columns, and row-length consistency. It does not enforce a fixed physical header width or the expected positions of blank columns. |
| 4 | Pinned source identity | PARTIAL | SHA-256 values are computed and written to the output manifest (lines 224–242), but no comparison against a pinned expected ZIP/TXT digest is performed before processing. |
| 5 | ZIP integrity coverage | PARTIAL | The expected member is read, which exercises that member's ZIP read/CRC path; no full-archive `testzip()` check or validation of every other member is present. |
| 6 | Symlink and canonical-path safety | FAIL — CONTROL NOT DEMONSTRATED | The input check uses `Path.exists()` (line 206), which follows symlinks. No explicit symlink rejection, `lstat()`, resolved-path allowlist, or canonical-root check was observed. |
| 7 | Output overwrite / side-effect safety | FAIL — NOT READ-ONLY | Output ZIPs are opened with mode `"w"` (line 242). The Batch 1 destination is a fixed relative filename (line 350); there is no existing-file refusal, output-path safety check, dry-run mode, or atomic temporary-file/rename pattern. |
| 8 | Entrypoint isolation | FAIL — NO SAFE AUDIT ENTRYPOINT | The module entrypoint calls `main()` (lines 606–615). There is no CLI argument contract, no no-write mode, and no isolated self-test mode. Running the script performs input processing and writes Batch 1. |
| 9 | Batch 1 / Batch 2 behavior | PARTIAL — INTENT IS EXPLICIT BUT INTERFACE IS EASY TO MISREAD | `build_batch2_abc_v2()` exists (line 353), but `main()` invokes only `build_batch1()` (line 609) and explicitly says to stage the byte-verified v2.3 Batch 2 artifact separately (line 610). This agrees with the Change Record's statement that v2.4 regenerates Batch 1 only; the module docstring's two-output list is broader than the actual main workflow. |
| 10 | Required-column contract | PARTIAL | `STILL_UNDER_INVEST_IND`, `UNKNOWN_SUBTYPE`, and `OTHER_TYPE` are accessed in Batch 1 key checks (lines 331–333), but are not included in `REQUIRED_RAW_COLS` (lines 38–44). If any is absent, execution can fail later with `KeyError` rather than a controlled schema-validation error. |
| 11 | DAG approval semantics | PARTIAL — SEMANTIC REVIEW REQUIRED | Generated DAG rows are assigned `APPROVED_ACTIVE` in the static specification (lines 505–568). This code-level label is not itself evidence of independent owner approval or a fresh verification of every source-form edge. No in-script approval-registry check, duplicate-edge check, or graph-integrity gate was observed. |
| 12 | Empty-input guard | FAIL — EDGE CASE | The Batch 1 and A–C builders divide by `n_total` (lines 267–273 and 405–444) without an explicit zero-record guard. A header-only input can therefore fail during percentage calculations. |

## 3. Positive controls observed

- The parser rejects duplicate named headers and checks for exactly 621 named columns (lines 173–185).
- It checks every data row against the physical header length before constructing the DataFrame (lines 187–198).
- Batch 1 enforces exactly 95 Part J fields and the required exclusion triple (lines 304–320).
- The generated manifest records both raw ZIP and raw TXT SHA-256 values and keeps `layer1_locked: false` (lines 224–242).
- Unclassified A–C fields are assigned `PENDING_REVIEW`, rather than being silently defaulted to Set C (lines 435–438).

These controls are useful but do not remedy the path, pinned-identity, symlink, and write-safety gaps above.

## 4. Additional structural observations

1. The parser derives `expected_len` from the supplied header itself (line 173). It checks row consistency against that derived value, but does not assert a fixed physical column count or exact blank-column positions. The variable named `trailing_empty` records every blank header position, not only trailing positions (line 175).
2. The Batch 2 builder's output manifest defaults to generator version `v2.3` (line 224), and its README identifies the v2.3 regeneration lineage. The v2.4 `main()` does not call that builder. This is consistent with the Change Record's Batch 1-only regeneration boundary, but the top-level docstring should not be read as proof that the normal entrypoint regenerates both archives.
3. The script's fixed Batch 1 output name can collide with an existing root-level `tp_cause_audit_batch1.zip`. In the current project worktree that ZIP is deliberately untracked; executing this script from the repository root could overwrite that local artifact. This audit therefore does not recommend execution.
4. The review did not verify that the controlled vocabularies, all `APPROVED_ACTIVE` DAG labels, or the temporal assignments match the authoritative PHMSA form wording. They remain source-semantic review items, not validated facts.

## 5. Gate interpretation

- **This script's G01-D controls:** FAIL / NOT DEMONSTRATED, principally due to CWD-dependent paths, absent pinned-digest enforcement, absent explicit symlink/path safeguards, and overwrite-capable output behavior.
- **Paired Priority 2-A file review:** the two named files — `reconcile_layer1_unified_v4_9.py` and `regenerate_tp_cause_layer1_batches_v2_4.py` — now have separate read-only static audit records.
- **G01-D overall:** remains FAIL for the inspected scripts; the complete operational script family has not been reviewed.
- **G01 overall:** remains `UNRESOLVED`.

The Batch 2 function's presence does not mean Batch 2 was regenerated by the normal v2.4 entrypoint. No ZIP was opened, overwritten, generated, or validated during this review.

## 6. Required follow-up — separate authorization required

1. Complete the remaining script-family review in the approved Priority 2 order.
2. Define an explicit project-root/input-path contract and pinned source digest policy.
3. Define symlink and canonical-path rejection rules for both input and output paths.
4. Require safe output handling (no silent overwrite; isolated destination; atomic write/verification).
5. Separate static/self-test behavior from all data-processing and output-writing entrypoints.
6. Verify the DAG edge approval states and temporal semantics against authoritative PHMSA source material and the applicable owner decisions.

**Non-authorization boundary:** This record does not authorize code edits, script execution, ZIP regeneration, manifest edits, symlink operations, or changes to raw/batch artifacts. `MDM = NOT AUTHORIZED`; `Training = STOPPED`; `Empirical Validation = PENDING`.
