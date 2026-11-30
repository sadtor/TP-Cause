# TP-Cause — Owner Decision on G01/G04 and Governance Documentation

**Status:** `DECISION PROPOSED — NO NEW EXECUTION AUTHORIZATION IMPLIED`  
**Date:** 2026-11-27  
**Baseline:** `Layer 1 = LOCKED` | `Layer 2 = SPEC COMMITTED (57d459f)`

---

## Decision Terms

1. **Document Independence:** `Data Access & Manifest Semantics Proposal` and `G01-G04 Audit Findings and Owner Decision` remain independent documents and shall not be merged into a single file.
2. **Non-Destructive G01 Status Tracking:** Historical G01 status records are preserved non-destructively. The overall `G01` gate status is `UNRESOLVED`; completed structural checks may be recorded separately as `PASS`. The unresolved status reflects pending formal reconciliation of reference hashes and symlink/path disposition.
3. **Preservation of Prior Governance Records:** Statuses of prior governance records (`Raw Data Policy v1.0`, `Restore Drill Protocol v1.0`, `Data Provenance Record v1.0`, `Addendum v1.0`, `Governance Record v1.0`) do not change without independent review and decision. Omission from a summary table does not revoke prior status.
4. **G04 Temporal Re-audit Mandate:** The prior G04 temporal table is not accepted for governance decisions due to `Test_1` and `Test_2` boundary discrepancies. Descriptive re-audit must be executed on `IYEAR` using approved boundaries:
   * `Train`: `2010–2017`
   * `Validation`: `2018–2020`
   * `Test_1`: `2021–2022`
   * `Test_2`: `2023–2025`
   * `Partial`: `2026`
5. **Descriptive Fold Presence Only:** Class presence in `Train` across all four expanding-window folds is counted descriptively only; no CV or Model Fitting is executed.
6. **Mondrian Policy Posture:** Preference for reporting `UNAVAILABLE` for class-conditional Mondrian thresholds under insufficient calibration support is retained as a policy proposal only and is not locked until formal behavior definition and approval. Approved `α` levels and temporal boundaries remain unchanged.
7. **Class Weighting Posture:** Proposed inverse-frequency class weighting remains at methodological review stage and is not converted into execution specifications.
8. **Non-Authorization Boundary:** All repository edits, commits, pushes, PRs, merges, symlink repairs, manifest edits, `MDM`, encoding, imputation, model fitting, CV, calibration, conformal score fitting, SHAP, and `Training` remain unauthorized under this decision.

---

## Governance Status at Decision Time
* `Layer 1`: `LOCKED`
* `Layer 2`: `SPEC COMMITTED (57d459f)`
* `G01`: `UNRESOLVED`
* `G04`: `UNRESOLVED — Temporal Re-audit Required` (subsequently updated to `G04 Temporal Re-audit = COMPLETED & OWNER-ACCEPTED`; `G04 Overall = UNRESOLVED`)
* `Methodological Decisions`: `PENDING`
* `Model Design Matrix`: `NOT AUTHORIZED`
* `Training`: `STOPPED`
* `Empirical Validation`: `PENDING`
