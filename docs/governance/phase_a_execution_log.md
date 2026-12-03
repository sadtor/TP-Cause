# TP-Cause Phase A — Reviewer 1 Execution Log

**Owner authorization:** `OWNER APPROVAL — PHASE A ONLY`  
**Branch:** `feat/mdm-v1.1-gate-aware-primary-set-a`  
**Execution date:** 2026-12-03  
**Current disposition:** `PHASE A PARTIALLY EXECUTED — A3 BLOCKED ON EXTERNAL SOURCE CONFIGURATION`

## A1 — Private ZIP cleanup

**Status: PASS for development-branch HEAD cleanup and governance documentation.**

- All four ZIP files found under `data/private_source/` at the starting commit were removed from the development branch HEAD.
- `.gitignore` now contains `data/private_source/*.zip`.
- `docs/governance/legacy_governance_exception.md` records the historic PHMSA binary provenance, the frozen references, and the development-branch cleanup.
- A recursive Git tree inspection of the current branch HEAD returned zero entries under `data/private_source/`.
- No history rewrite, force-push, merge, or PR to `main` was performed.

The historical PHMSA archive remains in frozen history/refs as required by the governance exception.

## A1 — External source workflow

**Status: IMPLEMENTED; OPERATIONAL SOURCE ACQUISITION NOT VERIFIED.**

The workflow now:
- reads `PHMSA_LOCKED_ARCHIVE_URL` from Actions secrets first;
- uses the official PHMSA endpoints only as download fallback;
- verifies exact ZIP size/SHA-256 and exact TXT member name, size, and SHA-256;
- performs strict `cp1252` decoding;
- keeps the source in `$RUNNER_TEMP` and removes it with an EXIT trap;
- uploads only the generated MDM/Layer 3 output directory, never the source archive.

### Real-data Workflow attempt

- Workflow run: `47139062511`
- Triggering commit: `107098ea7cbee7d85adf00d5e6a337c5a6e0131e`
- Result: `FAILURE` at source acquisition, before archive validation or data processing.
- GitHub Actions log showed `PHMSA_LOCKED_ARCHIVE_URL` was empty/unconfigured.
- Both official PHMSA fallback endpoints returned HTTP 403.
- The fail-closed stop occurred with exit code 22.
- Workflow artifacts: none.

This is the expected fail-closed behavior. It does not demonstrate a defect in the archive validator; it demonstrates that no permitted source endpoint was available to the runner.

**Owner action required:** configure the repository Actions secret `PHMSA_LOCKED_ARCHIVE_URL` with an owner-controlled, stable external URL serving the exact locked ZIP bytes. Do not send the secret value in chat. After configuration, rerun failed job `47139062511` or dispatch the workflow manually.

## A2 — Shared Temperature Scaling

**Status: PASS — CI verified.**

- Added `src/tp_cause/layer3_calibration.py`.
- Exact 22-value candidate grid is centralized in that module.
- Baseline, Model Upgrade, and Revision Diagnostics now delegate to the shared implementation.
- Tie-breaking is deterministic: the first/lower grid value is retained when losses differ by no more than `1e-14`.
- Revision Diagnostics continues to report lower/upper grid boundary hits and bootstrap boundary fractions.
- Added `tests/test_layer3_calibration.py`, checking exact equality of selected `T`, Log Loss, APS scores, and APS conformal quantile for identical inputs.

### CI evidence

- Workflow run: `47138646954`
- Result: `success`
- Test result: `237 passed, 448 subtests passed`
- Python source/test compile check: `PASS`

Two earlier CI attempts failed during test collection because the first implementation introduced a circular import. That issue was corrected; the successful run above validates the corrected implementation. Earlier failures are retained in Actions history.

## A3 — Confirmatory real-data rerun

**Status: BLOCKED — NOT COMPLETE.**

No MDM v1.1 build or Layer 3 model fitting occurred in run `47139062511`, because source acquisition failed before the pipeline began. No real-data output hashes were produced.

The runner summary now records source acquisition mode and the shared calibration contract, including the full candidate grid and tie-breaking policy. Those fields still require a successful real-data run to be verified in an artifact.

## Model and feature boundary

- No new Random Forest, XGBoost, LightGBM, or CatBoost implementation was added.
- No DESIGN_CANDIDATE field was added to the feature matrix.
- The real-data rerun did not reach any model fitting stage.
- The existing v1.1 runner includes its pre-existing `nonlinear_tree_ensemble` (bagged CART) arm in Model Upgrade and Revision Diagnostics. It was not executed in the failed run. This is not a new model addition, but its inclusion in a future successful A3 rerun should be understood as part of the existing v1.1 pipeline.
- Marginal Split Conformal remains the existing method; no Mondrian implementation was added or run.

## Frozen-reference verification

At final verification:
- `main` remained `34b8f5646404aa64e5d97269b6447affdd872292`.
- `v1.0-retrospective-audit` remained `3f0ae550de04fb905252e8eaac692c8290d63edb`.
- No PR or merge to `main` was created.
- The development branch HEAD was `107098ea7cbee7d85adf00d5e6a337c5a6e0131e` before this execution-log record.

## Overall disposition

`A1 DEVELOPMENT-HEAD CLEANUP: PASS`  
`A1 SOURCE WORKFLOW: IMPLEMENTED / OPERATIONAL SOURCE BLOCKED`  
`A2 CALIBRATION AND CI: PASS`  
`A3 REAL-DATA RERUN: NOT VERIFIED — OWNER SOURCE SECRET REQUIRED`  
`A4 MODEL/FEATURE RESTRICTIONS: NO NEW MODEL OR FEATURE CHANGES`  
`A5 FROZEN REFERENCES: PASS`

**Phase A is not closed.** Closure requires a successful exact-identity source acquisition, MDM v1.1/Layer 3 rerun, artifact hash report, and final independent review.
