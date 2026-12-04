# Phase C — Package C1 execution log

**Status:** IMPLEMENTATION COMMIT CREATED — REAL-DATA WORKFLOW RESULT PENDING  
**Owner authorization:** Phase C Package C1 only; C2 (SHAP) and C3 (ACI / delayed feedback) remain NOT AUTHORIZED  
**Authorized branch:** `feat/mdm-v1.1-gate-aware-primary-set-a`  
**Required base:** `4421ccbe6df3e7dc790cb57e739eb38fe59bd866`  
**Frozen main:** `34b8f5646404aa64e5d97269b6447affdd872292`  
**Frozen tag:** `v1.0-retrospective-audit` = `3f0ae550de04fb905252e8eaac692c8290d63edb`

## 1. Scope and implementation contract

C1 implements nested Train-only calibrated OOF selection for the five authorized unweighted candidates:
Multinomial Logistic, Random Forest, XGBoost, LightGBM, and CatBoost.

The nested outer years are 2015, 2016, and 2017. For each outer year, the shared
`tp_cause.layer3_calibration.fit_temperature` function and the existing 22-point
temperature grid are used only on earlier-year raw OOF predictions. The outer-year
labels are excluded from that fit. Expected inner counts are 142, 291, and 387;
outer scoring counts are 149, 96, and 126 (371 total).

The complete ranking uses aggregate nested calibrated outer OOF Log Loss. The
0.005 tolerance is implemented with deterministic anchored tie groups: each group
is anchored at its lowest remaining Log Loss, and candidates no more than 0.005
above that anchor are resolved by Macro-F1, Balanced Accuracy, multiclass Brier,
then alphabetical display name. This avoids non-transitive pairwise tolerance
comparisons.

Final temperatures are separately fitted after top-two selection is fixed, using
all 513 Train-only OOF predictions. Explicit lower/upper grid-boundary flags are
recorded for every outer-year and final temperature.

Top-label ECE uses ten equal-width bins on [0,1], with bin counts, bin accuracy,
and mean bin confidence. ECE is recorded before and after calibration for nested
Outer OOF 2015–2017, Validation probability-evaluation (196), Test_1, Test_2, and
Partial_2026. Validation/test ECE is descriptive and is not used for selection.

## 2. Preservation and isolation

- v1.0, v1.1, and v1.2 result files are not rewritten.
- C1 output is a separate `layer3_c1_nested_selection_v1_3.json` sidecar.
- The 12 raw predictor fields and 75 encoded feature space remain unchanged.
- `CROSSING`, all five gate parents, and all 16 DESIGN_CANDIDATE fields remain excluded/locked.
- Empirical Prior, Class-balanced Logistic, and Legacy bagged CART are diagnostic references only and are excluded from Top-2 ranking.
- No hyperparameter search, SHAP, ACI, delayed-feedback simulation, Mondrian change, PR, merge, or frozen-ref update is included.

## 3. Reproducibility check

Because v1.2 stores row-level Train OOF probabilities but only summary metrics for
Validation and test partitions, C1 deterministically refits the existing final
five model configurations on the same Train rows and locked encoder to recover
row-level probabilities for ECE. It verifies that the refit reproduces the v1.2
raw Log Loss, Macro-F1, Balanced Accuracy, and multiclass Brier values before
computing ECE.

## 4. Execution provenance

| Item | Value |
|---|---|
| Implementation commit | PENDING |
| Workflow run ID | PENDING |
| Artifact ID | PENDING |
| Artifact ZIP SHA-256 | PENDING |
| C1 JSON SHA-256 | PENDING |
| v1.2 source JSON SHA-256 | PENDING |
| Checkout SHA == GITHUB_SHA | PENDING |
| Owner-pinned external source download | PENDING |
| Archive and member SHA-256 | PENDING |
| cp1252 strict decode | PENDING |
| TEMP_ARCHIVE_CLEANUP | PENDING |
| Raw archive absent from artifact | PENDING |

## 5. Test and result tables

Synthetic test suite: PENDING GitHub Actions result.

Top-2 ranking: PENDING real-data artifact.

Outer-year temperature table: PENDING real-data artifact.

ECE tables and ten-bin summaries: PENDING real-data artifact.

No scientific result or selected model is asserted by this implementation log before
the corresponding successful real-data artifact has been inspected.

## 6. Authorization boundary

This log covers Package C1 only. C2 and C3 remain unauthorized. No further work
beyond C1 validation and its read-only audit is authorized by this entry.
