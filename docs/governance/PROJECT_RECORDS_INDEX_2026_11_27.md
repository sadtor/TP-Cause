- `docs/layer2/IO_GUARD_CONTRACT_v1_0.md` — `FINAL DESIGN CONTRACT — REVIEWER #2 TECHNICAL REVIEW ACCEPTED — DESIGN ONLY; IMPLEMENTATION NOT AUTHORIZED`\n# TP-Cause — Project Governance & Audit Records Index (2026-11-27)

**Document Status:** CONSOLIDATION INDEX — GOVERNANCE RECORD ONLY  
**Base Commit:** `57d459f67a5759883292b0a5c2864436d5224ccd` (`docs/layer2-approved-spec-v1`)  
**Consolidation Branch:** `docs/project-records-consolidation-2026-11-27`  
**Non-Authorization Boundary:** This index and the records listed here do not pass G01 or G04 overall and do not authorize MDM construction, model fitting, CV execution, calibration fitting, conformal score fitting, SHAP computation, training, or changes to raw data, source scripts, manifests, symlinks, or Layer 1.

---

## 1. Consolidated Gate & Project Posture (2026-11-27)

| Component / Gate | Recorded Status | Notes |
| :--- | :--- | :--- |
| `Layer 1` | `LOCKED` | Immutable baseline; merged into `main` at `534177f` |
| `Layer 2` | `SPEC COMMITTED — 57d459f` | Design specification plus owner-approved methodology addendum on this consolidation branch |
| `G01 — Overall` | `UNRESOLVED` | Priority 2-A through 2-D static reviews completed for the 10 scoped scripts; inspected-script findings do not establish full gate passage |
| `G01-A` (Binary Identity) | `PASS — REPORTED AND CROSS-CHECKED` | Matched against recorded audit expectations |
| `G01-B` (Manifest Semantics) | `APPROVED — DESIGN ONLY` | Option B approved as design; no edit to `SOURCE_INVENTORY.csv` authorized |
| `G01-C` (Symlink & Path State) | `BROKEN SYMLINK CONFIRMED` | Repo-root raw ZIP is a broken symlink; root batch ZIPs are regular files; path reconciliation remains open |
| `G01-D` (Script Independence) | `FAIL — INSPECTED SCRIPTS` | CWD dependency, pinned-source digest enforcement, symlink/path safeguards, and/or output-side-effect gaps remain in inspected scripts |
| `G04 — Temporal Descriptive Re-audit` | `COMPLETED & OWNER-ACCEPTED` | Re-audited on `IYEAR` across approved splits and four expanding-window folds |
| `G04 — Overall` | `UNRESOLVED` | Descriptive re-audit accepted; overall gate is not declared passed |
| `Raw CAUSE Mapping Approval` | `OWNER-APPROVED — METHODOLOGY ADDENDUM` | Exact eight raw strings and fixed indices 0–7 recorded; implementation remains pending |
| `Mondrian Insufficient-Support Policy` | `OWNER-APPROVED — METHODOLOGY ADDENDUM` | Split-CP quantile and `UNAVAILABLE` / `LOW_SUPPORT_WARNING` / `AVAILABLE` reporting rules recorded |
| `Model Design Matrix (MDM)` | `DESIGN APPROVED — SPEC COMPLETE; PRIMARY SET A v1.0 OWNER-APPROVED / LOCKED (33 FIELDS)` | Layer 1 v4.9 identity tuple registered and verified; exact ordered 33-field Primary Set A locked by owner subject to field-specific conditions; eight E7/E8 children and two parents remain Conditional Set A; implementation/materialization remains NOT AUTHORIZED |
| `Training` | `STOPPED` | No model fitting or training authorized |
| `Empirical Validation` | `PENDING` | No empirical model validation authorized |

---

## 2. Repository-Tracked Documentation Already in the Layer 2 Specification Commit

- `docs/governance/CHANGE_RECORD_LAYER1_v4_9.md`
- `docs/governance/CHANGE_RECORD_TEMPLATE.md`
- `docs/governance/LAYER1_LOCK_RECORD_v4_9.md`
- `docs/governance/METHODOLOGY_CLARIFICATION_CV_v1_0.md`
- `docs/governance/REVIEW_AND_LAYER1_LOCK.md`
- `docs/governance/VERSIONING_AND_IMMUTABILITY.md`
- `docs/layer2/LAYER2_DESIGN_AND_AUDIT_SPEC_v1_0.md`
- `docs/layer2/MDM_DESIGN_SPEC_v1_0.md` — `DESIGN APPROVED — SPEC COMPLETE; PRIMARY SET A v1.0 OWNER-APPROVED / LOCKED (33 FIELDS); DESIGN ONLY`

## 3. Audit & Decision Records Consolidated in This Branch

- `docs/governance/OWNER_DECISION_G01_G04.md` — `DECISION PROPOSED — NO NEW EXECUTION AUTHORIZATION IMPLIED`
- `docs/governance/METHODOLOGY_DECISIONS_L2_v1_0.md` — `OWNER-APPROVED — GOVERNANCE ADDENDUM; NO MDM/TRAINING AUTHORIZATION`
- `docs/audits/G04_TEMPORAL_DESCRIPTIVE_REAUDIT.md` — `COMPLETED & OWNER-ACCEPTED`
- `docs/audits/LAYER1_V4_9_OUTPUT_IDENTITY_AND_PRIMARY_SET_A_LOCK.md` — `READ-ONLY v4.9 OUTPUT IDENTITY AUDIT; OWNER-APPROVED PRIMARY SET A v1.0 LOCK (33 FIELDS); NO EXECUTION AUTHORITY`
- `docs/audits/G01_MANIFEST_PATH_INTEGRITY_DECISION.md` — `OWNER DECISION RECORD — DESIGN ONLY`
- `docs/audits/MANIFEST_SYMLINK_PROPOSAL_DRAFT_R3.md` — `DRAFT r3 — REVIEWER-APPROVED DESIGN`
- `docs/audits/G01_AUDIT_PROGRESS_HANDOVER.md` — `FINALIZED (WITH PRIORITY 1 ADDENDUM)`
- `docs/audits/G01_PRIORITY_2A_RECONCILER_V4_9_STATIC_AUDIT.md` — `READ-ONLY STATIC AUDIT FINDINGS; RECONCILER ONLY`
- `docs/audits/ENV01_SOURCE_ARCHIVE_INTEGRITY_EVIDENCE.md` — `OWNER-PROVIDED LOCAL VERIFICATION EVIDENCE`
- `docs/audits/G01_PRIORITY_2A_V2_4_GENERATOR_STATIC_AUDIT.md` — `READ-ONLY STATIC AUDIT FINDINGS; V2.4 GENERATOR ONLY`
- `docs/audits/G01_PRIORITY_2B_V2_3_LEGACY_GENERATOR_STATIC_AUDIT.md` — `READ-ONLY STATIC AUDIT FINDINGS; LEGACY V2.3 GENERATOR`
- `docs/audits/G01_PRIORITY_2C_V4_5_V4_6_VALVE_STATIC_AUDIT.md` — `READ-ONLY STATIC AUDIT FINDINGS; V4.5, V4.6, VALVE AUDIT`
- `docs/audits/G01_PRIORITY_2D_V4_7_V4_3_V4_4_V2_2_STATIC_AUDIT.md` — `READ-ONLY STATIC AUDIT FINDINGS; V4.7, V4.3, V4.4, V2.2`
- `docs/audits/G01_PRIORITY_3_EXECUTION_CONTRACT_DRAFT.md` — `DRAFT — OWNER REVIEW REQUIRED — DESIGN ONLY`

## 4. Prior Out-of-Repository Governance Records

The following records are referenced by their recorded status only. Their full text has not been reconstructed; it will be added only if recovered verbatim from original records.

| Document | Recorded Status |
|---|---|
| `Raw Data Policy v1.0` | `OWNER-RECORDED` |
| `Restore Drill Protocol v1.0` | `RATIFIED` (`Restore Drill — Core = COMPLETED — CORE RECOVERABILITY & BINARY INTEGRITY VERIFIED`) |
| `Data Provenance Record v1.0` | `REVIEWER-ACCEPTED` |
| `Addendum v1.0` | `RATIFIED` |
| `Governance Record v1.0` | `APPROVED FOR OWNER RECORDING` (not yet owner-recorded) |

## 5. Audit Coverage Boundary

Priority 2-A through Priority 2-D static reviews are complete for the 10 script files listed in the G01 handover. Separate audit records cover the v4.9/v2.4 pair, v2.3, v4.5/v4.6/Valve Audit, and v4.7/v4.3/v4.4/v2.2.

G01-D remains `FAIL — INSPECTED SCRIPTS` because the reviewed scripts retain CWD-dependent paths, lack demonstrated pinned-source digest enforcement and explicit symlink/path safeguards, and/or have output side effects. The Priority 3 shared source-identity/path/execution contract remains a design draft and is not approved for implementation.

G01 overall remains `UNRESOLVED`. ENV-01 archive integrity is recorded as owner-provided local verification evidence, not as independent GitHub-side verification.

## 6. Excluded Artifacts (Not Tracked in Git)

Per `Raw Data Policy v1.0`, raw PHMSA archives and untracked root ZIPs (`incident_gas_transmission_gathering_jan2010_present.zip`, `tp_cause_audit_batch1.zip`, and `tp_cause_audit_batch2_ABC_v2.zip`) are explicitly excluded from Git commits.

## 7. Layer 2 Methodology Addendum (2026-11-27)

`docs/governance/METHODOLOGY_DECISIONS_L2_v1_0.md` records the owner-approved exact eight-class CAUSE mapping and fixed class indices, Train-only temporal-OOF calibration protocol, Split/Mondrian conformal quantile and support labels, RAPS/ACI restrictions, model-specific SHAP output spaces, and the standard-library-only Layer 2 I/O guard architecture.

The addendum explicitly amends the specified calibration and SHAP clauses of the parent Layer 2 specification; all other temporal and feature-governance decisions remain unchanged. It does not authorize MDM, fitting, CV execution, calibration fitting, conformal score fitting, SHAP computation, or training. G01 and G04 Overall remain UNRESOLVED.

## 8. IO Guard Contract v1.0 — Design Only

`docs/layer2/IO_GUARD_CONTRACT_v1_0.md` records the final design-only I/O boundary: generic artifact identity specifications, fail-closed path and symlink rules, same-open-file-object ZIP verification, exact in-memory member validation, and atomic no-replace output publication with an explicit `allowed_output_root`.

The contract sets defensive ZIP limits of 64 MiB maximum member size and 25.0 maximum member compression ratio. The ratio is defined using ZIP member metadata (`file_size / compress_size`); whole-archive-size divisions are not treated as member compression ratios. The exact raw PHMSA TXT member path remains unestablished in the ENV-01 evidence and must be obtained from an authoritative record before a future member-read call.

Layer 2 output directories are restricted to a local POSIX filesystem supporting the required no-replace hard-link operation; Android shared/FUSE storage is excluded. Unsupported filesystems must fail closed.

This is a documentation/design record only. It does not authorize `io_guard.py` implementation or execution, source-archive inspection, MDM materialization, preprocessing, CV, fitting, calibration, conformal fitting, SHAP, or training. G01 Overall and G04 Overall remain UNRESOLVED; Training remains STOPPED; Empirical Validation remains PENDING.
