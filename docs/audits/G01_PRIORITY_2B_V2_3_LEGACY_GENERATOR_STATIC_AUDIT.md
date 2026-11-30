# TP-Cause — G01 Priority 2-B Static Audit: v2.3 Legacy Generator

**Record status:** READ-ONLY STATIC AUDIT — LEGACY WORKFLOW RISK REVIEW  
**Date:** 2026-11-27  
**Reviewed file:** `05_Scripts/other_audit_scripts/regenerate_tp_cause_layer1_batches_v2_3.py`  
**Git blob SHA (reviewed remote copy):** `f7b4a015e65df0dfaa5107bf914d451f399119b4`  
**File size:** 607 lines  
**Review ref:** `docs/project-records-consolidation-2026-11-27`

---

## 1. Scope and evidence boundary

This is a static inspection of the online GitHub file identified above. No Python code, test, generator, ZIP operation, workflow, or data transformation was executed. The Git blob identity identifies the reviewed remote copy only; local byte identity was not independently checked.

The project Change Record identifies v2.3 as the retained legacy workflow and v2.4 as the v4.9 validation component. This report evaluates the v2.3 script as a historical regeneration path and explicitly does not recommend running it against the current working tree.

## 2. Static findings

| # | Criterion | Result | Evidence / limitation |
|---:|---|---|---|
| 1 | Remote file identity | PASS — REMOTE COPY ONLY | Reviewed remote Git blob is `f7b4a01...`; no local byte comparison was performed. |
| 2 | CWD independence | FAIL | `RAW_ZIP` is relative (line 34); input and both output destinations resolve from the process working directory. |
| 3 | Source validation | PARTIAL | Checks path existence, exact inner TXT member name, duplicate named headers, 621 named columns, required columns, and row-length consistency. It does not enforce a fixed physical header width or exact blank-column positions. |
| 4 | Pinned source identity | PARTIAL | ZIP/TXT SHA-256 values are computed and written to the manifest (lines 224–242); no comparison to pinned expected digests is performed before processing. |
| 5 | ZIP integrity coverage | PARTIAL | The expected TXT member is read, but there is no full-archive `testzip()` check or validation of every other member. |
| 6 | Symlink and canonical-path safety | FAIL — CONTROL NOT DEMONSTRATED | Input uses `Path.exists()` (line 206), which follows symlinks. No explicit symlink rejection, `lstat()`, resolved-path allowlist, or canonical-root check was observed. |
| 7 | Output overwrite / side-effect safety | FAIL — NOT READ-ONLY | ZIP outputs are opened with mode `"w"` (line 242). Both fixed relative destinations — Batch 1 (line 341) and Batch 2 (line 594) — can overwrite existing files. No output refusal, dry-run, isolated destination, or atomic-write safeguard is present. |
| 8 | Entrypoint isolation | FAIL — NO SAFE AUDIT ENTRYPOINT | The module entrypoint calls `main()` (lines 597–607). The normal path loads the raw source and invokes both builders; no no-write or self-test mode is provided. |
| 9 | Part J leakage policy | FAIL FOR CURRENT V2.4 POLICY — LEGACY SEMANTICS | Part J fields are assigned `SET_B_CANDIDATE_WITH_CONDITIONALITY` with status `unresolved_requires_eligible_subpopulation_design` (lines 286–289). This is not the v2.4 rule that excludes all 95 Part J fields from Primary A/B. |
| 10 | Part J contract enforcement | FAIL — NO 95-FIELD ASSERTION | Unlike v2.4, this file does not assert that Part J contains exactly 95 fields or that every row carries the approved exclusion triple. |
| 11 | Required-column contract | PARTIAL | `STILL_UNDER_INVEST_IND`, `UNKNOWN_SUBTYPE`, and `OTHER_TYPE` are accessed in Batch 1 key checks (lines 322–324), but are not included in `REQUIRED_RAW_COLS` (lines 38–44). Their absence would cause a later `KeyError`. |
| 12 | DAG approval semantics | PARTIAL — SEMANTIC REVIEW REQUIRED | The A–C DAG specifications assign `APPROVED_ACTIVE` to edges in code (lines 496–559). That literal is not itself independent evidence of owner approval or source-form verification. No in-script approval-registry or graph-integrity gate was observed. |
| 13 | Empty-input guard | FAIL — EDGE CASE | Percentage calculations divide by `n_total` without an explicit zero-record guard (lines 267–273 and 396–435). |

## 3. Critical distinction from v2.4

The v2.3 and v2.4 files share the same broad parser, relative-path model, hash-recording approach, ZIP-writing pattern, and A–C generator structure. Their important operational and policy differences are:

| Topic | v2.3 legacy workflow | v2.4 validation component |
|---|---|---|
| Part J assignment | `SET_B_CANDIDATE_WITH_CONDITIONALITY`; unresolved eligible-subpopulation design | `EXCLUDE` with target-dependent reporting-leakage rationale |
| Part J contract | No exact 95-field / exclusion-triple assertion | Enforces exactly 95 fields and the approved exclusion triple |
| Main entrypoint | Regenerates Batch 1 and Batch 2 | Regenerates Batch 1 only; stages the byte-verified v2.3 Batch 2 artifact separately |
| Output overwrite scope | Can overwrite both root ZIP destinations | Normal entrypoint writes Batch 1 only |
| Intended role | Retained legacy workflow | v4.9 validation workflow component |

The v2.3 Part J logic is explicitly marked unresolved in its own output. It must not be interpreted as an approval to use those fields in the current primary feature matrix.

## 4. Operational risk for the current worktree

The repository root currently contains three untracked ZIP artifacts, including `tp_cause_audit_batch1.zip` and `tp_cause_audit_batch2_ABC_v2.zip`. If v2.3 is executed from the repository root, its normal entrypoint is designed to write both of those exact relative filenames in ZIP mode `"w"`. It can therefore overwrite the existing untracked Batch 1 and Batch 2 artifacts.

**Execution recommendation: DO NOT RUN v2.3 in the current repository worktree.** This is a preservation warning, not a request to delete, move, rename, stage, or otherwise manipulate the ZIP files.

## 5. Additional structural observations

1. The parser derives physical row width from the supplied header and checks rows against that derived width; it does not pin the physical header width or blank-column positions.
2. The `REQUIRED_RAW_COLS` list does not cover every field later accessed by the Batch 1 key-check block.
3. The manifest records `layer1_locked: false`, which is consistent with the script's own README statement that full reconciliation and human review are required before a lock.
4. The audit did not validate the PHMSA controlled vocabulary or DAG semantics against the authoritative form. Those remain separate source-semantic review items.

## 6. Gate interpretation

- **This script's G01-D controls:** FAIL / NOT DEMONSTRATED due to CWD-dependent paths, missing pinned-digest enforcement, absent explicit symlink/path safeguards, and overwrite-capable output behavior.
- **Legacy workflow status:** retain as historical v2.3 code; do not use it as a substitute for the v2.4/v4.9 validation path.
- **G01-D overall:** remains FAIL for the inspected scripts; remaining operational script-family review is still required.
- **G01 overall:** remains `UNRESOLVED`.

## 7. Required follow-up — separate authorization required

1. Continue the next static audit in the approved handover order: `reconcile_layer1_unified_v4_5.py`, `reconcile_layer1_unified_v4_6.py`, and `audit_valve_type_gates_2071.py`.
2. Keep v2.3 excluded from current regeneration unless a separate, isolated historical-reproduction task is explicitly approved.
3. Resolve the common path, digest, symlink, and safe-output controls across the script family before any execution is considered.
4. Verify DAG edge approval states and temporal semantics against authoritative PHMSA source material and applicable owner decisions.

**Non-authorization boundary:** This record does not authorize code edits, script execution, ZIP regeneration, manifest edits, symlink operations, or changes to raw/batch artifacts. `MDM = NOT AUTHORIZED`; `Training = STOPPED`; `Empirical Validation = PENDING`.
