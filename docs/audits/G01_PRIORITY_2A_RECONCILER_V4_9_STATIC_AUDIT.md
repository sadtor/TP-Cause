# TP-Cause — G01 Priority 2-A Static Audit: Reconciler v4.9

**Record status:** READ-ONLY STATIC AUDIT FINDINGS — PROVISIONAL G01-D EVIDENCE  
**Date:** 2026-11-27  
**Reviewed file:** `05_Scripts/reconcile_layer1_unified_v4_9.py`  
**Git blob SHA (reviewed remote copy):** `ce09d8c841539f4a2860d6e43e2aa2e654eb8af2`  
**Reported file size:** 3,097 lines; 164,283 characters  
**Scope limitation:** Static source inspection only. No script, self-test, workflow, data transformation, or model code was executed. Findings below describe the reviewed online file and are not a runtime test report.

---

## 1. File identity and provenance boundary

The reviewed file was observed with the same Git blob identity across the remote refs examined during this audit. This establishes consistency among those examined remote copies only; it does not establish byte identity with any unverified local copy or with the local Layer 2 commit. The Git blob SHA above is not a SHA-256 digest of the source file.

The Change Record contains a claimed source SHA-256 (`a1db153781a4409dc678130e6037033ba52c77eee495c619a45458248f7797c0`). That digest was not independently recomputed in this static review and is therefore retained as a recorded claim, not a newly verified result.

## 2. Eight-criterion static review

| # | Criterion | Result | Evidence / limitation |
|---:|---|---|---|
| 1 | File identity | PASS — REMOTE REFS ONLY | Same Git blob observed across the remote refs examined; local byte identity not established. |
| 2 | Input path configuration | PARTIAL | Inputs use relative `Path(...)` names; resolution depends on the process current working directory (CWD). |
| 3 | Source validation | PARTIAL | `validate_source_exists` checks source existence, ZIP member presence, size, and computes SHA-256 metadata; a generic pinned expected-SHA-256 comparison was not demonstrated in that validation path. |
| 4 | SHA-256 integrity enforcement | PARTIAL | Hash functions compute digests for metadata/logging, but fail-fast comparison against a pinned reference digest was not demonstrated. |
| 5 | Environment and CLI behavior | PARTIAL | Relative path assumptions remain; the reviewed CLI does not establish an explicit, configurable external source-path contract. |
| 6 | Symlink and path safety | FAIL — STATIC CONTROL GAP | No explicit `is_symlink()`, `lstat()`, or canonical-path policy was observed in the inspected source sections; ordinary existence checks follow symlinks. This is a missing demonstrated safeguard, not proof of malicious substitution. |
| 7 | Output side effects | FAIL — NOT READ-ONLY | The code creates output directories and the normal entrypoint writes CSV/JSON artifacts. It must not be treated as a read-only audit command. |
| 8 | Self-test and entrypoint isolation | FAIL — CLI SEMANTICS / SIDE EFFECTS | The test suite runs before the `--self-test` branch; the test report is written regardless; `--self-test` suppresses the subsequent main workflow but does not suppress the test-report write. Without `--self-test`, `main()` is called. |

## 3. Test-count discrepancy

The CLI help text advertises **134 tests**. The static sum of the four test-group counts is **135** (34 + 22 + 22 + 57). The Change Record also reports 135/135. This is a confirmed documentation/count discrepancy in the inspected source and governance record. No test suite was run as part of this audit.

## 4. Static control-flow observations

- Source path constants include relative paths such as `Path("incident_gas_transmission_gathering_jan2010_present.zip")`; execution behavior is therefore CWD-sensitive unless the caller establishes the expected working directory.
- `validate_source_exists` (reviewed around lines 811–843) checks existence, ZIP member presence and size, and records a computed digest; no general comparison to a pinned expected digest was demonstrated there.
- Output directory creation occurs in the main workflow; the code is not safe to invoke under a read-only audit assumption.
- The CLI writes the test report before deciding whether to invoke the main workflow. Consequently, `--self-test` is not a no-write mode.

## 5. Gate interpretation

These findings support a static **FAIL for the inspected reconciler's demonstrated CWD independence / read-only safety controls**, but they do not by themselves close the full G01-D review across every operational script.

- `G01-D`: FAIL / NOT DEMONSTRATED for this inspected reconciler, pending broader script-family audit and owner disposition.
- `G01 Overall`: `UNRESOLVED`.
- `G01 Priority 2-A`: this record covers the reconciler only. The paired `regenerate_tp_cause_layer1_batches_v2_4.py` review is not represented as completed by this document.
- No code edit, workflow edit, manifest edit, symlink operation, or execution authorization is granted.

## 6. Required follow-up (not authorized by this record)

1. Complete the separate static review of `regenerate_tp_cause_layer1_batches_v2_4.py`.
2. Continue the remaining script-family review in the approved Priority 2 order.
3. Design an explicit external input-path contract and fail-fast identity check, then seek separate owner authorization before implementation.
4. Design and verify a genuinely no-write test/audit entrypoint before any controlled execution is considered.

**Non-authorization boundary:** `MDM = NOT AUTHORIZED`; `Training = STOPPED`; `Empirical Validation = PENDING`. No model fitting, CV, calibration, conformal fitting, SHAP, or training was performed or authorized.
