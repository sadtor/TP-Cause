# Phase B — B3 Layer 3 model-upgrade design and implementation controls

**Status:** OWNER-AUTHORIZED IMPLEMENTATION IN PROGRESS — DESIGN AND TEST CONTRACT RECORDED  
**Branch:** `feat/mdm-v1.1-gate-aware-primary-set-a`  
**Design basis:** Phase B owner authorization; approved `METHODOLOGY_CLARIFICATION_CV_v1_0` and `METHODOLOGY_DECISIONS_L2_v1_0`; completed B2 temporal-availability audit.

## 1. Purpose and scope

B3 implements the already approved Layer 3 annual expanding-window protocol and adds the four previously absent model families: Random Forest, XGBoost, LightGBM, and CatBoost. This design resolves the protocol questions around Train-only calibration, RAPS, and limited Mondrian support before model code is changed.

The new implementation shall be versioned as **Layer 3 Model Upgrade v1.2**. The existing `layer3_model_upgrade.py` / v1.1 implementation and its output remain a reproducible legacy reference; they are not silently overwritten.

B3 uses the existing 12 authorized predictor fields only. The B2 audit found no time-stamped pre-incident source for `PIPELINE_FUNCTION` or `SCADA_IN_PLACE_IND`; `CROSSING` remains an excluded gate parent. No B2 candidate is promoted.

## 2. Pre-implementation discrepancy audit

The current v1.1 implementation has three material differences from the owner-approved methodology:

1. It does not generate annual expanding-window OOF predictions. It fits its probability temperature on the 196-row Validation hash subset.
2. It implements LAC and deterministic APS, but not the approved supplementary RAPS method or the documented Mondrian support-status reporting.
3. Its model arms are empirical prior, unweighted multinomial logistic, class-balanced multinomial logistic, and a pure-Python class-balanced bagged-CART diagnostic. It does not implement standard Random Forest, XGBoost, LightGBM, or CatBoost.

The approved methodology instead requires Train-only pooled annual expanding-window OOF predictions for temperature fitting (expected 513 records), Validation for out-of-time probability evaluation and conformal calibration, marginal Split CP as primary, and RAPS/Mondrian as supplementary methods subject to support and preregistration rules.

## 3. Locked expanding-window schedule and data checks

The approved folds are:

| Fold | Training years | Training n | OOF year | OOF n |
|---|---|---:|---:|---:|
| 2014 | 2010–2013 | 472 | 2014 | 142 |
| 2015 | 2010–2014 | 614 | 2015 | 149 |
| 2016 | 2010–2015 | 763 | 2016 | 96 |
| 2017 | 2010–2016 | 859 | 2017 | 126 |
| **Total OOF** | | | **2014–2017** | **513** |

These counts were independently recomputed from the successful run 47168635132 artifact. Every training fold contains all eight classes. Fold-training class counts in fixed C01–C08 order are:

- Fold 2014: `[120, 113, 57, 63, 37, 25, 36, 21]`
- Fold 2015: `[160, 138, 78, 80, 50, 37, 44, 27]`
- Fold 2016: `[209, 167, 96, 101, 62, 39, 51, 38]`
- Fold 2017: `[243, 184, 104, 118, 68, 45, 56, 41]`

OOF class counts (same class order) are:

- 2014: `[40, 25, 21, 17, 13, 12, 8, 6]`
- 2015: `[49, 29, 18, 21, 12, 2, 7, 11]`
- 2016: `[34, 17, 8, 17, 6, 6, 5, 3]`
- 2017: `[48, 30, 10, 7, 4, 17, 6, 4]`

The machine implementation must verify exact report-number membership, one and only one OOF prediction for every Train record from 2014–2017, no OOF prediction for 2010–2013, strict chronology, fold-local preprocessing, and complete isolation of Validation/Test_1/Test_2/Partial_2026 from fitting, preprocessing, selection, and OOF generation.

No hyperparameter tuning, early stopping, feature selection, or model-family selection will use the outer OOF years. All model configurations below are fixed before the run. The OOF comparison is descriptive; it will not be used to select a single winner. Any later adaptive model selection requires nested temporal CV and a separate amendment.

## 4. Feature and preprocessing contract

- Retain the exact 12 `MODEL_FEATURE_FIELDS` from the current locked baseline.
- Keep all five gate-parent fields out of `X`; in particular, no `CROSSING` feature or one-hot derivative is permitted.
- Keep the fixed eight-class map and class order from `config/class_index_map.json`.
- Fit the numeric/categorical encoder separately on each fold's training years. Refit once on all 985 Train rows for the final model.
- No Validation/Test data may influence category vocabularies, numeric means/scales/medians, sample weights, model fit, or temperature.
- Unknown fold categories follow the existing locked encoder behavior and must be counted/reported per fold; do not introduce retired blank/unseen indicators.
- Record the 75-column encoded feature list (or actual validated count) and its hash for each fold and the final Train fit.

## 5. Model families and fixed configurations

Retain the four existing v1.1 arms as reference/diagnostic comparators. Add these four model families using the same fold-local encoded matrix and fixed eight-class target order:

| Model | Fixed CPU configuration | Weighted comparison |
|---|---|---|
| Random Forest | 300 trees; bootstrap; `max_features="sqrt"`; `min_samples_leaf=2`; `random_state=42`; `n_jobs=1` | Same estimator with fold-local inverse-frequency `sample_weight` |
| XGBoost | `multi:softprob`; 8 classes; 300 trees; depth 3; learning rate 0.05; subsample 0.8; column sample 0.8; L2 1; histogram tree method; seed 42; one thread | Same estimator with fold-local inverse-frequency `sample_weight` |
| LightGBM | multiclass, 8 classes; 300 trees; 15 leaves; learning rate 0.05; subsample 0.8; feature fraction 0.8; minimum child samples 15; L2 1; deterministic CPU/column-wise mode; seed 42; one thread | Same estimator with fold-local inverse-frequency `sample_weight` |
| CatBoost | MultiClass; 300 iterations; depth 5; learning rate 0.05; L2 leaf regularization 3; seed 42; one thread; no file-writing side effects | Same estimator with fold-local inverse-frequency `sample_weight` |

These are preregistered reference configurations, not tuned optima. No early stopping or evaluation-set-driven iteration selection is allowed. All model outputs must be aligned to the fixed eight-class order; missing class columns must be handled under the locked zero-probability rule and reported.

For weighted branches, compute `w_k = N_train / (K_present * n_k)` from that fold's training records only. Apply the same fold-specific weights for analytical prior correction. For final Train fits, recompute weights from all 985 Train records. Do not use Validation or Test frequencies.

## 6. Probability branches and calibration

For each model family retain distinct outputs:

1. unweighted raw probability;
2. unweighted + Temperature Scaling (primary unweighted calibrated branch);
3. weighted raw probability;
4. weighted + analytical prior correction;
5. weighted + prior correction + Temperature Scaling.

The applicable subset of branches will be produced for each family; the existing empirical prior and legacy reference arms remain separately labeled. Prior correction is an analytical comparison, not a guarantee of calibration.

Fit one temperature per declared model/branch using only its pooled Train OOF predictions (expected n=513), using the shared fixed 22-value temperature grid and existing deterministic tie rule. The 196-row Validation hash subset is an **out-of-time probability-evaluation subset**, not a calibrator-fit subset. The disjoint 181-row Validation hash subset is the conformal-calibration subset. Validation cannot select or alter models, features, weights, hyperparameters, calibrators, temperatures, or conformal parameters.

The final model is refit on all Train rows after fold OOF generation. The OOF-to-full-Train score-distribution transfer risk must be stated and assessed descriptively on Validation; Validation must not be used to refit the calibrator.

## 7. Evaluation metrics

Report per fold and pooled OOF metrics, then separately report Validation probability-evaluation, Test_1, Test_2, and Partial_2026 results:

- **Primary:** multiclass Log Loss, with the fixed eight-class universe and `1e-15` clipping only at metric evaluation.
- **Secondary:** Macro-F1 and Balanced Accuracy, macro-averaged over all eight locked classes.
- **Additional probability diagnostic:** multiclass Brier score defined explicitly as the mean over rows of the sum of squared errors across the eight class probabilities.

Include per-class support, precision, recall, F1, confusion matrices, and numerical/absent-class diagnostics. Report all model families; do not select a winner from Validation/Test or adapt the protocol to observed evaluation metrics. Partial_2026 remains separate and unpooled.

## 8. Conformal protocol decision

### 8.1 Primary method

Marginal Split Conformal Prediction remains primary, using the existing LAC nonconformity score `1 - p_true`, the exact finite-sample order-statistic quantile `ceil((n+1)*(1-alpha))`, and the 181-row Validation-Conformal subset. Test_1 and Test_2 are evaluation-only.

### 8.2 RAPS supplementary method

Add deterministic, non-randomized RAPS as a supplementary set-efficiency analysis, not as a replacement for marginal Split CP. Preregister:

- `k_reg = 1`;
- `lambda = 0.01`;
- descending probability order with ties resolved by ascending locked class index;
- score: cumulative probability through the true class plus `lambda * max(0, rank - k_reg)`;
- prediction set: include classes in that order through the first rank whose regularized cumulative score reaches the Validation-Conformal quantile.

This fixed setting follows the standard `k_reg=1`, `lambda=0.01` reference configuration and is not tuned on Validation or Test. The deterministic non-randomized implementation is to be labeled as such; no exact randomized-APS/RAPS claim is made. Keep APS v1.1 output as a legacy comparator only.

Reference: Angelopoulos, Bates, Malik & Jordan (2021), *Uncertainty Sets for Image Classifiers using Conformal Prediction*, ICLR 2021, https://arxiv.org/abs/2009.14193. A practical reference implementation also documents `k_reg=1`, `lambda=0.01`: https://cran.r-project.org/package=predictset

### 8.3 Mondrian support and practical alternative

The exact Validation-Conformal class counts (C01–C08) are `[58, 37, 19, 19, 18, 15, 11, 4]`. Apply the already approved finite-quantile and reporting rules without merging classes:

| Alpha | C01 | C02 | C03 | C04 | C05 | C06 | C07 | C08 |
|---:|---|---|---|---|---|---|---|---|
| 0.10 | AVAILABLE | AVAILABLE | LOW_SUPPORT_WARNING | LOW_SUPPORT_WARNING | LOW_SUPPORT_WARNING | LOW_SUPPORT_WARNING | LOW_SUPPORT_WARNING | UNAVAILABLE — INSUFFICIENT CALIBRATION SUPPORT |
| 0.05 | LOW_SUPPORT_WARNING | LOW_SUPPORT_WARNING | LOW_SUPPORT_WARNING | LOW_SUPPORT_WARNING | UNAVAILABLE — INSUFFICIENT CALIBRATION SUPPORT | UNAVAILABLE — INSUFFICIENT CALIBRATION SUPPORT | UNAVAILABLE — INSUFFICIENT CALIBRATION SUPPORT | UNAVAILABLE — INSUFFICIENT CALIBRATION SUPPORT |
| 0.01 | UNAVAILABLE — INSUFFICIENT CALIBRATION SUPPORT | UNAVAILABLE — INSUFFICIENT CALIBRATION SUPPORT | UNAVAILABLE — INSUFFICIENT CALIBRATION SUPPORT | UNAVAILABLE — INSUFFICIENT CALIBRATION SUPPORT | UNAVAILABLE — INSUFFICIENT CALIBRATION SUPPORT | UNAVAILABLE — INSUFFICIENT CALIBRATION SUPPORT | UNAVAILABLE — INSUFFICIENT CALIBRATION SUPPORT | UNAVAILABLE — INSUFFICIENT CALIBRATION SUPPORT |

No class-merging, arbitrary superclass grouping, or pooled fallback may be described as Mondrian/class-conditional coverage. The practical reporting alternative is: retain marginal Split CP as the only primary coverage claim; report RAPS as a supplementary efficiency analysis; publish per-class support and observed coverage descriptively; and label unsupported Mondrian thresholds exactly as above. RAPS does not repair class-conditional support or guarantee class-conditional coverage.

## 9. Dependency and execution controls

The new model module will use exact direct dependency pins under Python 3.11:

- `scikit-learn==1.9.1`
- `xgboost-cpu==3.2.0` (imports the `xgboost` Python module; CPU-only wheel)
- `lightgbm==4.7.0`
- `catboost==1.2.10`

The CI workflow must install these dependencies explicitly, record the resolved runtime versions (including NumPy/SciPy), run the relevant unit tests, and run CPU-only with one thread per model/library. Model artifacts must record the fixed configuration, package versions, seed, feature-list hashes, fold membership, class weights, OOF report-number membership, temperatures, conformal quantiles, and output hashes.


### Dependency preflight correction

The first B3 CI preflight (`47170062312`) stopped at dependency installation because `xgboost==3.4.2` is not published as a compatible Python 3.11 distribution; no tests, source fetch, model fit, or artifact publication ran in that attempt. The latest XGBoost PyPI release line requires Python 3.12, so the project retains the existing Python 3.11 runner and pins the published CPU-only `xgboost-cpu==3.2.0` distribution instead. PyPI metadata confirms Python >=3.10 and Linux x86-64 CPU wheels for that package. The code imports the shared `xgboost` module, while the runtime manifest records the distribution as `xgboost-cpu`.

Sources: https://pypi.org/project/xgboost-cpu/3.2.0/ and https://pypi.org/project/xgboost/3.4.1/


### CI validation and metadata-name correction

The synthetic/contract CI run `47170300393` passed: **244 tests and 452 subtests passed**, followed by the Python compile check. The same complete suite passed again on the current code/test revision in run `47170982353` (244 tests, 452 subtests), including the exact approved Mondrian unavailable-status label and the checkout SHA assertion.

The real-data workflow's dependency installation also completed successfully with the pinned packages, but run `47170300494` stopped in the version-reporting step because the workflow queried the distribution name `xgboost` while the CPU-only wheel is registered as `xgboost-cpu`. No source archive was fetched and no model was fitted in that attempt. The v1.2 module's runtime manifest and workflow package-version list were corrected to query `xgboost-cpu`. Run `47170409650` was an already-triggered run from the immediately preceding workflow revision and repeated the same metadata-name failure.

The first run after the Mondrian label change, `47170954671`, stopped at the unit-test gate because it checked out the preceding test file revision, whose assertion still expected the short label `UNAVAILABLE`. The test assertion was corrected to the full protocol label; run `47170982353` passed on the corrected revision. Real-data run `47170982333` is the current full-pipeline validation for that corrected code revision; its final status and artifact are recorded in the execution log.

## 10. Required tests and fail-closed conditions

The v1.2 tests must verify:

- exact fold membership/counts and chronology;
- exact 513 OOF IDs, uniqueness, no 2010–2013 OOF rows;
- fold-local encoder fitting and no access to Validation/Test during fitting;
- exactly 12 authorized source feature fields and no gate-parent leakage;
- all eight output columns in fixed class order;
- fold-local class weights and prior correction;
- deterministic fixed-seed predictions under one-thread settings;
- temperature fitting uses OOF only, not Validation;
- 196/181 Validation role split is disjoint and complete;
- conformal thresholds use only the 181-row conformal subset;
- RAPS tie, score, threshold-crossing, and prediction-set invariants;
- Mondrian support statuses match the exact table above;
- Test_1/Test_2/Partial_2026 never enter fitting, preprocessing, calibration, or quantile selection;
- safe output publication outside the immutable Layer 2 directory and no overwrite.

Any missing dependency, changed fold count, missing/duplicate OOF ID, feature-set drift, class-order mismatch, or validation/test leakage must stop the run.

## 11. Scope boundaries

This B3 design does not authorize or implement:
- new feature promotion or any change to the B2 decision;
- changes to Layer 1, `main`, the frozen tag, raw data, or MDM v1.1 outputs;
- SHAP selection/computation or ACI simulation (deferred to a separate stage);
- adaptive model selection using Validation/Test;
- claims of causal effects, prospective deployment readiness, or guaranteed class-conditional coverage.

The v1.1 artifacts remain unchanged as the historical comparison baseline. The new v1.2 outputs are separate and must carry their own run identity and SHA-256 manifest.
