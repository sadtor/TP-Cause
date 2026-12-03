# TP-Cause Phase A — Reviewer 1 Execution Log

**Owner authorization:** `OWNER APPROVAL — PHASE A ONLY`  
**Branch:** `feat/mdm-v1.1-gate-aware-primary-set-a`  
**Execution date:** 2026-12-03  
**Current disposition:** `PHASE A TECHNICAL EXECUTION ACCEPTED; GOVERNANCE/DOCUMENTATION CLOSURE OPEN`

## A1 — Private ZIP cleanup and residual references

**Status: PARTIAL; current-HEAD cleanup is not fully satisfied.**

- The Phase A cleanup removed the four ZIP entries previously inventoried under `data/private_source/` from the development branch at the cleanup checkpoint.
- `.gitignore` contains `data/private_source/*.zip`.
- `docs/governance/legacy_governance_exception.md` records the historical PHMSA binary provenance and frozen-reference constraints.
- No history rewrite, force-push, merge, or update to `main` or the frozen tag was authorized.
- **Historical addition and subsequent removal:** commit `c2a00ce6283c9efd06224fb548a152d986e96279` added `data/private_source/incident_gas_transmission_gathering_jan2010_present.zip`. A comparison from that commit to `07894659e231e28d7ac272bfcc4ef221deb47402` shows that this ZIP and the other three previously inventoried ZIP entries were subsequently removed. The ZIP path is absent at the verified development-branch state represented by `07894659e231e28d7ac272bfcc4ef221deb47402`; therefore, describing `c2a00ce` as a current-HEAD reintroduction was incorrect. No history rewrite is implied, and the historical commit remains in branch ancestry.
- A read-only `git grep` on `origin/feat/mdm-v1.1-gate-aware-primary-set-a` also found references to `tp_cause_audit_DF_batch3.zip` and `tp_cause_audit_batch1_unmatched18.zip` in:
  - `02_Batch_Inputs/PLACEHOLDER_BATCH_INPUTS.txt`;
  - `05_Scripts/other_audit_scripts/reconcile_layer1_unified_v4_3.py` and `reconcile_layer1_unified_v4_4.py`;
  - `05_Scripts/reconcile_layer1_unified_v4_5.py`, `v4_6.py`, and `v4_7.py`;
  - `08_Documentation/README.md` and `08_Documentation/methodology_and_decisions/SOURCE_INVENTORY.csv`.
- These are not confined to `docs/governance/legacy_governance_exception.md`. The script references encode expected ZIP input paths, not merely a governance note. Legacy scripts are not modified by this documentation-only action.

## A1 — External source workflow

**Status: OPERATIONALLY VERIFIED in the successful rerun; raw-archive repository-state issue remains separate.**

The workflow:
- reads `PHMSA_LOCKED_ARCHIVE_URL` from Actions secrets first;
- uses official PHMSA endpoints only as download fallback;
- verifies exact ZIP size/SHA-256 and exact TXT member name, size, and SHA-256;
- performs strict `cp1252` decoding;
- keeps the source in `$RUNNER_TEMP` and configures EXIT-trap cleanup;
- uploads generated MDM/Layer 3 outputs, not the raw source archive.

### Initial failed attempt and successful rerun

The first attempt of workflow run `47139062511` failed at source acquisition:
- `PHMSA_LOCKED_ARCHIVE_URL` was empty/unconfigured;
- official PHMSA fallback endpoints returned HTTP 403;
- fail-closed exit code was 22;
- no data processing or output artifact resulted.

The same GitHub Actions run ID was subsequently re-run (rerun attempt; not a new run ID) and succeeded:
- Run: `47139062511` — [GitHub Actions run](https://github.com/sadtor/TP-Cause/actions/runs/47139062511)
- Final rerun status: `success`
- Artifact: `tp-cause-mdm-v1_1-real-data-rerun-47139062511`
- Artifact ID: `15749538814`
- Artifact size: `479 KB`
- Artifact SHA-256: `edd7a26d5155e815ce6867a34ea1b63f2a6db9b960e26183843c28e2b1a07532`
- Source mode: `owner_pinned_external`; `OWNER_PINNED_SOURCE_DOWNLOAD=SUCCESS`
- Verified archive: 2,304,737 bytes; SHA-256 `68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782`
- Verified member: `incident_gas_transmission_gathering_jan2010_present.txt`; 6,954,199 bytes; SHA-256 `3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05`
- Strict `cp1252` decoding: PASS
- The artifact inspection found 18 files and no raw source ZIP in the artifact.

### Workflow commit identity limitation

The run header identified triggering commit `107098ea7cbee7d85adf00d5e6a337c5a6e0131e`, while the job log's actual checkout reported `5bb247efcdb5b753eca3ce2e29c6b318988a5dd6`. The workflow checked out the branch ref rather than pinning the triggering SHA. Therefore the triggering SHA and actual executed checkout SHA are not interchangeable. This discrepancy is recorded; no workflow change is made in this documentation-only step.

### Temporary-file cleanup observability

The workflow configures the source archive under `$RUNNER_TEMP` and an EXIT trap to remove it. The artifact does not contain the raw ZIP. Post-job runner filesystem deletion was not independently observable from the retained evidence; this log records the configured cleanup mechanism, not direct post-job filesystem proof.

## A2 — Shared Temperature Scaling

**Status: PASS — CI and shared implementation verified.**

- Added `src/tp_cause/layer3_calibration.py`.
- Exact 22-value candidate grid is centralized in that module.
- Baseline, Model Upgrade, and Revision Diagnostics delegate to the shared implementation.
- Tie-breaking is deterministic: the first/lower grid value is retained when losses differ by no more than `1e-14`.
- Revision Diagnostics reports lower/upper grid boundary hits and bootstrap boundary fractions.
- Added `tests/test_layer3_calibration.py`, checking selected `T`, Log Loss, APS scores, and APS conformal quantile for identical inputs.

### CI evidence

- Workflow run: `47138646954`
- Result: `success`
- Test result: `237 passed, 448 subtests passed`
- Python source/test compile check: PASS

Two earlier CI attempts failed during test collection because the first implementation introduced a circular import. That issue was corrected; the successful run above validates the corrected implementation. Earlier failures remain in Actions history.

## A3 — Confirmatory real-data rerun

**Status: TECHNICAL EXECUTION PASS; independent closure review remains.**

The successful rerun processed 2,071 unique/nonblank `REPORT_NUMBER` records with the approved temporal partitions:
- Train: 2010–2017, n=985
- Validation: 2018–2020, n=377
- Test_1: 2021–2022, n=247
- Test_2: 2023–2025, n=374
- Partial_2026: n=88, reported separately

Validation calibration split: 196 probability-calibration records and 181 conformal-calibration records. Test_1 and Test_2 remained evaluation-only.

The artifact's MDM schema manifest records 13 READY fields, 12 model feature fields, five gate-parent fields, 16 DESIGN_CANDIDATE fields unresolved, and four BLOCKED fields unresolved. `CROSSING` is excluded from X because it serves as gate-parent metadata. No DESIGN_CANDIDATE or BLOCKED field was promoted.

The observed blank counts are non-zero for multiple READY fields; the earlier all-zero blank-rate statement is not valid and must not be reused. The artifact reports, among others, 2,044 blanks for `OFFSHORE_COUNTY_NAME`, 2,042 for `OFFSHORE_STATE_ABBREVIATION`, 2,012 for `WATER_DEPTH`, 1,842 for `OFF_WATER_DEPTH`, and 21 for `PIR_RADIUS`.

### Shared calibration results

The shared temperature grid contains 22 values from 0.10 to 4.00. The selected temperatures reported in the artifact are:
- Multinomial Logistic: 0.50
- Empirical Prior: 0.70
- Class-balanced Logistic: 0.15
- Balanced Prior-corrected: 0.60
- Nonlinear Tree Ensemble: 0.40

The different selected values for Multinomial Logistic and Class-balanced Logistic belong to different model arms; they are not a same-model inconsistency. Revision Diagnostics reported no lower- or upper-grid boundary hit for these five model arms. Baseline v1.1 does not expose a separate APS/conformal section; APS parity is therefore not asserted for that baseline artifact.

### Model and feature boundary

- No new Random Forest, XGBoost, LightGBM, or CatBoost implementation was added.
- No DESIGN_CANDIDATE field was added to the feature matrix.
- The existing `nonlinear_tree_ensemble` is the pre-existing legacy diagnostic bagged-CART arm; it is not represented as a newly introduced model family or selected model upgrade.
- Marginal Split Conformal remains the existing method; no Mondrian implementation was added.
- Test_1 and Test_2 remained evaluation-only; Partial_2026 was reported separately.

### v1.0 / v1.1 descriptive comparison

Values below are reported in the order: accuracy / Brier score / ECE / Log Loss / APS size. They are descriptive comparisons, not causal estimates.

**Test_1**

| Model | v1.0 | v1.1 |
|---|---|---|
| Multinomial Logistic | 0.4980 / 0.1692 / 0.1419 / 1.5444 / 7.2915 | 0.4453 / 0.1385 / 0.1069 / 1.5752 / 7.3927 |
| Balanced Prior-corrected | 0.4980 / 0.1692 / 0.1416 / 1.5936 / 7.1377 | 0.4372 / 0.1239 / 0.0761 / 1.6488 / 7.2834 |
| Class-balanced Logistic | 0.3684 / 0.2995 / 0.2367 / 1.8017 / 8.0000 | 0.3806 / 0.2951 / 0.2392 / 1.8560 / 8.0000 |
| Empirical Prior | 0.4413 / 0.1250 / 0.0765 / 1.7426 / 7.0000 | 0.4413 / 0.1250 / 0.0765 / 1.7426 / 7.0000 |
| Nonlinear Tree | 0.1498 / 0.1965 / 0.1209 / 2.0589 / 8.0000 | 0.1660 / 0.1976 / 0.1025 / 2.0598 / 8.0000 |

**Test_2**

| Model | v1.0 | v1.1 |
|---|---|---|
| Multinomial Logistic | 0.4011 / 0.1546 / 0.1141 / 1.6421 / 7.3316 | 0.4011 / 0.1569 / 0.1205 / 1.6493 / 7.4144 |
| Balanced Prior-corrected | 0.4011 / 0.1546 / 0.1141 / 1.6951 / 7.2540 | 0.3476 / 0.1255 / 0.0671 / 1.7319 / 7.3930 |
| Class-balanced Logistic | 0.3636 / 0.3117 / 0.2511 / 1.8188 / 8.0000 | 0.3743 / 0.3018 / 0.2575 / 1.7903 / 8.0000 |
| Empirical Prior | 0.3476 / 0.1250 / 0.0645 / 1.8225 / 7.0000 | 0.3476 / 0.1250 / 0.0645 / 1.8225 / 7.0000 |
| Nonlinear Tree | 0.1417 / 0.1755 / 0.1043 / 2.0432 / 8.0000 | 0.2139 / 0.2148 / 0.1328 / 2.0508 / 8.0000 |

## Frozen-reference verification

The protected references remain governance-controlled:
- `main`: `34b8f5646404aa64e5d97269b6447affdd872292`
- `v1.0-retrospective-audit`: `3f0ae550de04fb905252e8eaac692c8290d63edb`

No PR, merge, force-push, or history rewrite is part of this action. The successful run's triggering/checkout SHA discrepancy is documented above.

## Overall disposition

`A1 PRIVATE ZIP CLEANUP: CURRENT-HEAD BINARY REMOVAL VERIFIED; HISTORICAL SCRIPT/DOC REFERENCES REMAIN`  
`A1 EXTERNAL SOURCE WORKFLOW: OPERATIONALLY VERIFIED BY SUCCESSFUL RERUN`  
`A2 SHARED CALIBRATION AND CI: PASS`  
`A3 REAL-DATA MDM/LAYER 3 RERUN: TECHNICAL EXECUTION PASS; REVIEW EVIDENCE RECORDED`  
`A4 MODEL/FEATURE RESTRICTIONS: NO PROHIBITED NEW MODEL OR FEATURE PROMOTION IDENTIFIED`  
`A5 FROZEN REFERENCES: NO CHANGE CLAIMED; PROTECTED SHA VALUES RECORDED`

**Phase A remains open.** Technical execution is accepted, and the raw ZIP entries added at `c2a00ce` are absent from the later verified branch state. Closure is not claimed because legacy ZIP references remain outside the exception document, the workflow checkout-SHA discrepancy requires disposition, and final independent governance review is pending.
