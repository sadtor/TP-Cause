# TP-Cause — Project Governance & Audit Records Index (2026-11-27)

**Document Status:** CONSOLIDATION INDEX — GOVERNANCE RECORD ONLY  
**Base Commit:** `57d459f67a5759883292b0a5c2864436d5224ccd` (`docs/layer2-approved-spec-v1`)  
**Consolidation Branch:** `docs/project-records-consolidation-2026-11-27`  
**Non-Authorization Boundary:** Consolidating and committing these records does **not** pass `G01` or `G04`, does **not** authorize editing scripts, manifests, or symlinks, and does **not** authorize `MDM`, `Model Fitting`, `CV`, `Calibration`, `Conformal Score Fitting`, `SHAP`, or `Training`.

---

## 1. Consolidated Gate & Project Posture (2026-11-27)

| Component / Gate | Recorded Status | Notes |
| :--- | :--- | :--- |
| `Layer 1` | `LOCKED` | Immutable baseline (`pr/layer1-v4.9-to-main` merged into `main` at `534177f`) |
| `Layer 2` | `SPEC COMMITTED — 57d459f` | Registered in `docs/layer2-approved-spec-v1` |
| `G01 — Overall` | `UNRESOLVED` | Priority 1 completed; reconciler v4.9 static review recorded; paired v2.4 review and remaining script-family review pending |
| `G01-A` (Binary Identity) | `PASS — REPORTED AND CROSS-CHECKED` | Matched against recorded audit expectations |
| `G01-B` (Manifest Semantics) | `APPROVED — DESIGN ONLY` | Option B approved as design; no edit to `SOURCE_INVENTORY.csv` authorized |
| `G01-C` (Symlink & Path State) | `BROKEN SYMLINK CONFIRMED` | Repo-root raw ZIP is broken symlink; root batch ZIPs are `REGULAR_FILE` (path mismatch with `02_Batch_Inputs/` pending) |
| `G01-D` (Script Independence) | `FAIL — INSPECTED SCRIPTS` | CWD dependency confirmed in inspected families; fail-fast reference hash check not demonstrated |
| `G04 — Temporal Descriptive Re-audit` | `COMPLETED & OWNER-ACCEPTED` | Re-audited on `IYEAR` across approved splits and 4 expanding-window folds |
| `G04 — Overall` | `UNRESOLVED` | Pending `Raw CAUSE Mapping` and methodological decisions |
| `Raw CAUSE Mapping Approval` | `PENDING` | Not yet formally registered/approved |
| `Mondrian Insufficient-Support Policy` | `PENDING — METHODOLOGICAL DECISION` | Policy preference (`UNAVAILABLE`) not yet locked |
| `Model Design Matrix (MDM)` | `NOT AUTHORIZED` | Prohibited |
| `Training` | `STOPPED` | Prohibited |
| `Empirical Validation` | `PENDING` | Prohibited |

---

## 2. Repository-Tracked Documentation (Already in `57d459f`)
* `docs/governance/CHANGE_RECORD_LAYER1_v4_9.md`
* `docs/governance/CHANGE_RECORD_TEMPLATE.md`
* `docs/governance/LAYER1_LOCK_RECORD_v4_9.md`
* `docs/governance/METHODOLOGY_CLARIFICATION_CV_v1_0.md`
* `docs/governance/REVIEW_AND_LAYER1_LOCK.md`
* `docs/governance/VERSIONING_AND_IMMUTABILITY.md`
* `docs/layer2/LAYER2_DESIGN_AND_AUDIT_SPEC_v1_0.md`

---

## 3. Audit & Decision Records Consolidated in This Branch
* `docs/governance/OWNER_DECISION_G01_G04.md` — `DECISION PROPOSED — NO NEW EXECUTION AUTHORIZATION IMPLIED`
* `docs/audits/G04_TEMPORAL_DESCRIPTIVE_REAUDIT.md` — `COMPLETED & OWNER-ACCEPTED`
* `docs/audits/G01_MANIFEST_PATH_INTEGRITY_DECISION.md` — `OWNER DECISION RECORD — DESIGN ONLY`
* `docs/audits/MANIFEST_SYMLINK_PROPOSAL_DRAFT_R3.md` — `DRAFT r3 — REVIEWER-APPROVED DESIGN`
* `docs/audits/G01_AUDIT_PROGRESS_HANDOVER.md` — `FINALIZED (WITH PRIORITY 1 ADDENDUM)`\n* `docs/audits/G01_PRIORITY_2A_RECONCILER_V4_9_STATIC_AUDIT.md` — `READ-ONLY STATIC AUDIT FINDINGS; RECONCILER ONLY`\n* `docs/audits/ENV01_SOURCE_ARCHIVE_INTEGRITY_EVIDENCE.md` — `OWNER-PROVIDED LOCAL VERIFICATION EVIDENCE`\n* `docs/audits/G01_PRIORITY_2A_V2_4_GENERATOR_STATIC_AUDIT.md` — `READ-ONLY STATIC AUDIT FINDINGS; V2.4 GENERATOR ONLY`\n* `docs/audits/G01_PRIORITY_2B_V2_3_LEGACY_GENERATOR_STATIC_AUDIT.md` — `READ-ONLY STATIC AUDIT FINDINGS; LEGACY V2.3 GENERATOR`\n* `docs/audits/G01_PRIORITY_2C_V4_5_V4_6_VALVE_STATIC_AUDIT.md` — `READ-ONLY STATIC AUDIT FINDINGS; V4.5, V4.6, VALVE AUDIT`

---

## 4. Prior Out-of-Repository Governance Records (Referenced by Status Only — Full Text Pending Recovery)
The following prior records remain valid at their recorded statuses. Their full texts were not reconstructed from memory and will only be added if recovered verbatim from original records:

| Document | Recorded Status |
| :--- | :--- |
| `Raw Data Policy v1.0` | `OWNER-RECORDED` |
| `Restore Drill Protocol v1.0` | `RATIFIED` (`Restore Drill — Core = COMPLETED — CORE RECOVERABILITY & BINARY INTEGRITY VERIFIED`) |
| `Data Provenance Record v1.0` | `REVIEWER-ACCEPTED` |
| `Addendum v1.0` | `RATIFIED` |
| `Governance Record v1.0` | `APPROVED FOR OWNER RECORDING` (not yet owner-recorded) |

---

## 5. Audit Coverage Boundary\nPriority 2-A is complete for its paired files: `reconcile_layer1_unified_v4_9.py` and `regenerate_tp_cause_layer1_batches_v2_4.py`. Priority 2-B (`regenerate_tp_cause_layer1_batches_v2_3.py`) and Priority 2-C (`reconcile_layer1_unified_v4_5.py`, `reconcile_layer1_unified_v4_6.py`, `audit_valve_type_gates_2071.py`) have separate static audit records. Next in the approved order is Priority 2-D: `reconcile_layer1_unified_v4_7.py`, `reconcile_layer1_unified_v4_3.py`, `reconcile_layer1_unified_v4_4.py`, and `regenerate_tp_cause_layer1_batches_v2_2.py`. Remaining script-family reviews are pending. G01-D and G01 overall remain unresolved. ENV-01 archive integrity is recorded as owner-provided local evidence, not as an independent GitHub-side verification.\n\n---\n\n## 6. Excluded Artifacts (Not Tracked in Git)
Per `Raw Data Policy v1.0`, raw PHMSA archives and untracked root ZIPs (`incident_gas_transmission_gathering_jan2010_present.zip`, `tp_cause_audit_batch1.zip`, `tp_cause_audit_batch2_ABC_v2.zip`) are explicitly excluded from Git commits.
