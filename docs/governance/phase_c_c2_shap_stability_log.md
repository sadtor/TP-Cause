# Phase C — Package C2 TreeSHAP feature-importance stability log

**Status: IMPLEMENTATION AUTHORIZED — REAL-DATA EXECUTION / REVIEW PENDING**  
**Owner authorization:** Package C2 and the C1 temperature-count erratum only. Package C3 (ACI / delayed feedback) remains NOT AUTHORIZED.  
**Authorized branch:** `feat/mdm-v1.1-gate-aware-primary-set-a`  
**Required base before C2 implementation:** `301bd86f14d38f2eb0bf2b844eb2047842b065ad`  
**C1 erratum commit:** `850303c8eb88b161b07d9941d2852cfb83cc16b1`  
**C1-locked Top-2:** `["catboost", "random_forest"]`  
**Frozen main:** `34b8f5646404aa64e5d97269b6447affdd872292`  
**Frozen tag:** `v1.0-retrospective-audit` = `3f0ae550de04fb905252e8eaac692c8290d63edb`

This log records the authorized C2 protocol and implementation provenance. Final closure fields remain **PENDING** until Reviewer 1 completes the read-only artifact audit and Reviewer 2 signs off.

## 1. Locked scope

C2 runs exact TreeSHAP exclusively for the C1-locked unweighted CatBoost and Random Forest configurations. The v1.2 model configurations, encoder, seed 42, and 75 encoded feature contract are reused. Encoded children are grouped to the 12 authorized predictors by exact parent field name or `parent==category` prefix. Fold-specific encoders may contain fewer than 75 categories; they are fitted only on each fold's earlier Train years, and the 12-parent grouping is re-derived from that fold's own feature names.

Explicitly excluded from SHAP execution: XGBoost, LightGBM, Multinomial Logistic, and all legacy diagnostic arms. C2 performs no hyperparameter tuning, temperature change, model re-selection, or feature-space modification.

## 2. Parity gate and explainers

Before any SHAP values are computed, both full-Train refits must reproduce v1.2 unweighted raw metrics for Validation probability-evaluation (196), Test_1 (247), and Test_2 (374), using `rel_tol=1e-9` and `abs_tol=1e-10`. The output records per-model/per-partition parity and `refit_parity_verified=true` only after all checks pass.

- CatBoost: native `ShapValues`, exact tree-path-dependent TreeSHAP, output space `RawFormulaVal` margin.
- Random Forest: `shap.TreeExplainer`, `feature_perturbation="tree_path_dependent"`, `model_output="raw"`, with no external background dataset. The classifier output space is recorded as class probability.
- Library versions, explainer modes, output spaces, and maximum local additivity residuals are recorded in the C2 JSON.
- Every evaluated matrix must satisfy `sum_j(phi[i,j,c]) + phi0[i,c] = f_c(x_i)` for every row and class; maximum residual must not exceed `1e-5`. Any failure aborts before C2 publication.

## 3. Attribution and stability protocol

Parent-predictor SHAP values are formed by summing signed child-column attributions first, then taking absolute values. Global importance is the mean absolute parent attribution over rows and all eight classes; per-class importance is the mean absolute parent attribution within each C01–C08. The top 15 encoded features by mean absolute SHAP are retained for each full-Train model evaluation matrix. Fold-specific encoded widths are separately recorded and never misrepresented as the final 75-feature encoder.

Temporal model-refit stability uses the four Train-only expanding folds:
- Train 2010–2013 → OOF 2014 (472 / 142)
- Train 2010–2014 → OOF 2015 (614 / 149)
- Train 2010–2015 → OOF 2016 (763 / 96)
- Train 2010–2016 → OOF 2017 (859 / 126)

For each model, all six fold pairs report Spearman rho, Kendall tau, and Top-3 / Top-5 Jaccard overlap. Each predictor receives mean rank, sample rank standard deviation, and min/max rank.

Sampling stability uses 200 row-bootstrap replicates with fixed seeds (Validation: 42001; pooled Train OOF: 42002), reporting percentile 95% intervals for global importance and rank, mean bootstrap rank, and Top-3 / Top-5 frequency.

Cross-model agreement compares CatBoost and Random Forest on pooled Train OOF (513) and Validation probability-evaluation (196), reporting Spearman rho, Kendall tau, and Top-3 / Top-5 Jaccard.

Test_1 (247), Test_2 (374), and Partial_2026 (88) are strictly post-hoc transfer diagnostics. Their global and per-class rankings and Spearman correlations versus Validation are descriptive only. They are never used for fitting, tuning, model selection, or background-distribution construction.

## 4. Provenance and execution

### 4.1 Final implementation and CI

- C1 one-line erratum commit: `850303c8eb88b161b07d9941d2852cfb83cc16b1`
- Initial C2 implementation commit: `6122377f4617390161c2e968c5b6aa85f7b222a0`
- Workflow-shell and governance-markdown correction: `58a4292c1ae0d6481581925938ec6ec61036fdef`
- Missing model-prediction helper import correction: `5fc67f403e818a46680cea6a243b9babfbb79ace`
- Per-fold predictor-importance archive correction / final C2 code commit: `942ea360c3effd8744270fbd6375569f45369296`
- Scope-limited runner commit (removes the pre-existing MC1–MC5 post-C2 stage): `462f9d973e4782ce2015cd29d5ab139c666d49fa`
- Synthetic/contract CI run: `47305710083` — **success**; 256 tests passed, 452 subtests passed; compile check passed.
- Final real-data B1 workflow run: `47306519556` — **success**; its active source/test syntax and full unit suite step passed (256 tests).
- Exact checkout SHA == `GITHUB_SHA`: **PASS** — final real-data run checkout matched `462f9d973e4782ce2015cd29d5ab139c666d49fa`.

### 4.2 Source and artifact provenance

| Item | Verified value |
|---|---|
| Final artifact ID | `15827310449` |
| Final artifact ZIP SHA-256 | `8fd3f41153049338ff40f57f7f355804bc7ebe85a1d8ff0d31bccdc9124b1442` |
| Final artifact member count | 20 |
| C2 JSON | `layer3_results/layer3_c2_shap_stability_v1_4.json` |
| C2 JSON size | 670,431 bytes |
| C2 JSON SHA-256 | `d21a66adf252a23e585595b0c8e73980524f7e38e56d51a17c7317008788ac72` |
| Source v1.2 JSON SHA-256 | `1dcefc1e897fb105bd9a095e1d2b953b2f91ea9efaa0b4697c6b7e1039f9c00c` |
| Source C1 v1.3 JSON SHA-256 | `6b361c1cd7dc137c6b6e38001fe9306f5bf50ab087faf18cc3627f391ec6881a` |
| Source acquisition | **PASS — owner_pinned_external** |
| Dual archive/member SHA-256 verification | **PASS** |
| Raw archive | 2,304,737 bytes; SHA-256 `68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782` |
| Extracted source member | 6,954,199 bytes; SHA-256 `3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05` |
| Text decoding | **PASS — cp1252 / strict** |
| Temporary archive cleanup | **TEMP_ARCHIVE_CLEANUP=SUCCESS** |
| Raw source files in artifact | **Absent** — ZIP inventory contains no `.zip` or `.txt` members |
| Pre-existing MC1–MC5 diagnostics output | **Not run / not included** in the final scope-limited artifact |

The v1.1, v1.2, and C1 v1.3 JSON members were independently hashed from the final artifact and match their locked values byte-identically:

- v1.1: `4ac7b12f2903eeaa4d5b6b26f31637afe5bf7b9ef35457519e192f5d010a9668`
- v1.2: `1dcefc1e897fb105bd9a095e1d2b953b2f91ea9efaa0b4697c6b7e1039f9c00c`
- C1 v1.3: `6b361c1cd7dc137c6b6e38001fe9306f5bf50ab087faf18cc3627f391ec6881a`

The final ZIP integrity test passed. The 20-member artifact contains the C2 JSON, prior result JSONs, MDM outputs, baseline, and run summary; neither the raw source archive nor extracted PHMSA TXT is present. The out-of-scope MC1–MC5 diagnostics stage was removed from the runner before the final run and no diagnostics JSON is present in the final artifact.

### 4.3 C2 computational result checks

- `refit_parity_verified=true` for both locked models against v1.2 raw metrics on Validation probability-evaluation (196), Test_1 (247), and Test_2 (374), using `rel_tol=1e-9`, `abs_tol=1e-10`.
- `selected_top2_models` remains `["catboost", "random_forest"]`; no model re-selection, temperature change, or hyperparameter change was performed.
- Exact TreeSHAP metadata: CatBoost native `ShapValues`, CatBoost 1.2.10, RawFormulaVal margin; Random Forest `shap.TreeExplainer`, SHAP 0.50.0, `tree_path_dependent`, `model_output=raw`, class-probability output.
- Maximum local additivity residual across all matrices: CatBoost **6.67e-15**; Random Forest **4.66e-11**. Both are below the fail-closed tolerance `1e-5`.
- Full-Train final encoder: 75 encoded features grouped into 12 authorized predictors; signed-child aggregation conservation passed.
- Expanding-window folds: 2014 (train 472 / OOF 142), 2015 (614 / 149), 2016 (763 / 96), 2017 (859 / 126). Fold-specific fit-only encoders contain 66, 72, 73, and 73 encoded columns respectively; each fold is grouped into the same 12 raw predictors, and all four per-fold predictor rankings are archived in the C2 JSON.
- Both models include all six pairwise fold comparisons, 12-predictor mean-rank / rank-SD / min–max summaries, and four per-fold global predictor rankings.
- Bootstrap: 200 fixed-seed replicates for each of Train OOF (513) and Validation probability-evaluation (196), with importance/rank percentile intervals for all 12 predictors.
- Cross-model agreement:
  - Train OOF (513): Spearman `rho=0.9580`, Kendall `tau=0.8788`, Top-3 Jaccard 0.50, Top-5 Jaccard 1.00.
  - Validation (196): Spearman `rho=0.9510`, Kendall `tau=0.8788`, Top-3 Jaccard 0.50, Top-5 Jaccard 1.00.
- Descriptive global-rank Spearman versus Validation: CatBoost 1.0000 on Test_1, Test_2, Partial_2026; Random Forest 0.9860 on each. Per-class transfer correlations and all global/per-class rankings are in the JSON.

### 4.4 Superseded attempts and workflow execution note

The following attempts are retained as audit history and are not the final C2 artifact:

- Run `47304409873`: failed before source acquisition because the initial workflow shell continuation was malformed; no C2 result was produced.
- Run `47304566822`: owner-pinned source and dual hashes, cp1252/strict, and prior JSON preservation guards passed; C2 stopped at startup because the prediction-helper import was missing. Its artifact is incomplete and superseded.
- Run `47304938003`: C2 computation passed, but read-only artifact inspection found that individual per-fold predictor rankings had not been serialized. Its artifact is superseded by final run `47305710334`.

The earlier superseded run `47305710334` executed the pre-existing MC1–MC5 revision-diagnostics stage after C2. Although that stage was unmodified and its outputs were not used for SHAP or model selection, it was outside the narrow C2 execution boundary. The final runner was therefore changed to omit that stage, and final run `47306519556` did not execute MC1–MC5 or include its output.

## 5. Audit hold and closure

- Reviewer 1 read-only artifact audit: **PENDING**
- Reviewer 2 sign-off: **PENDING**
- Owner acceptance of final C2 disposition: **PENDING**
- Formal status: **C2 NOT CLOSED — AUDIT HOLD**

## 6. Stop rules

C2 does not authorize Package C3 (ACI / delayed feedback), Mondrian modifications, hyperparameter tuning, model re-selection, promotion of CROSSING, or promotion of any of the 16 DESIGN_CANDIDATE fields. Frozen `main` and `v1.0-retrospective-audit` must remain unchanged. No PR, merge, force-push, or history rewrite is permitted.
