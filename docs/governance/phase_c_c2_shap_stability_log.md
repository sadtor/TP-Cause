# Phase C — Package C2 TreeSHAP feature-importance stability log

**Status: PHASE C2 CLOSED — DOCS-ONLY CLOSURE RECORDED**  
**C2-time owner authorization snapshot:** Package C2 and the C1 temperature-count erratum only. At the time this C2 record was closed, Package C3 (ACI / delayed feedback) had not yet been authorized. C3 was later separately authorized, executed, audited, Owner-accepted, and CLOSED; see `phase_c_c3_aci_delayed_feedback_log.md`. This historical C2 statement is not the current Phase C status.  
**Authorized branch:** `feat/mdm-v1.1-gate-aware-primary-set-a`  
**Required base before C2 implementation:** `301bd86f14d38f2eb0bf2b844eb2047842b065ad`  
**C1 erratum commit:** `850303c8eb88b161b07d9941d2852cfb83cc16b1`  
**C1-locked Top-2:** `["catboost", "random_forest"]`  
**Frozen main:** `34b8f5646404aa64e5d97269b6447affdd872292`  
**Frozen tag:** `v1.0-retrospective-audit` = `3f0ae550de04fb905252e8eaac692c8290d63edb`

This log records the authorized C2 protocol, final real-data execution, independent artifact verification, Reviewer 2 sign-off, and Owner acceptance. Package C2 is formally closed. Closure is documentation-only; frozen refs and all non-governance artifacts remain unchanged.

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
- Scope-limited runner commit (removes the pre-existing MC1–MC5 post-C2 stage; **artifact-generating commit**): `462f9d973e4782ce2015cd29d5ab139c666d49fa`
- Subsequent branch HEAD before this closure: `9265852d79ce9780b2f52d28f1781379d9a299ff` — docs-only child of the artifact-generating commit.
- Synthetic/contract CI run: `47305710083` — **success**; commit `942ea360c3effd8744270fbd6375569f45369296`; 256 tests passed, 452 subtests passed; compile check passed; no artifact was published.
- Final real-data B1 workflow run: `47306519556` — **success**; its active source/test syntax and full unit suite step passed (256 tests).
- Exact checkout SHA == `GITHUB_SHA`: **PASS** — final real-data run checkout matched `462f9d973e4782ce2015cd29d5ab139c666d49fa`.

### 4.2 Source and artifact provenance

| Item | Verified value |
|---|---|
| Artifact-generating commit | `462f9d973e4782ce2015cd29d5ab139c666d49fa` |
| Subsequent docs-only child before closure | `9265852d79ce9780b2f52d28f1781379d9a299ff` |
| Real-data workflow run | `47306519556` — success |
| Final artifact ID | `15827310449` |
| Final artifact ZIP SHA-256 | `8fd3f41153049338ff40f57f7f355804bc7ebe85a1d8ff0d31bccdc9124b1442` |
| Final artifact member count | 20 |
| C2 JSON | `layer3_results/layer3_c2_shap_stability_v1_4.json` |
| C2 JSON size | 670,431 bytes |
| C2 JSON SHA-256 | `d21a66adf252a23e585595b0c8e73980524f7e38e56d51a17c7317008788ac72` |
| Source v1.1 JSON SHA-256 | `4ac7b12f2903eeaa4d5b6b26f31637afe5bf7b9ef35457519e192f5d010a9668` |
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

## 5. Formal sign-off and closure

- Independent artifact audit verification: **COMPLETE — PASS**. Artifact 15827310449 was independently downloaded and checked for provenance, ZIP digest and integrity, member inventory, raw-source/diagnostics absence, preservation hashes, C2 JSON digest, explainer/output-space metadata, parity, additivity, predictor tables, fold stability, transfer diagnostics, and feature-boundary exclusions.
- Reviewer 2 sign-off: **ACCEPTED — PASS**. The independent read-only Reviewer 2 assessment accepted by the Owner found no computational, artifact-integrity, provenance, output-space, additivity, predictor-stability, feature-boundary, or scope blocker.
- Owner acceptance: **ACCEPTED**. The Owner explicitly accepted the independent audit and Reviewer 2 verdict and authorized this single-file documentation-only closure.
- `selected_top2_models`: **unchanged** — `["catboost", "random_forest"]`.
- Formal status: **PHASE C2 CLOSED**.
- Closure is limited to this governance-log update. No model artifact, training output, implementation, or frozen reference was changed.

## 6. Stop rules and deferred work

The following remain **NOT AUTHORIZED** after C2 closure:

- Package C3 (ACI and delayed-feedback evaluation).
- Mondrian modifications.
- Hyperparameter tuning or model re-selection.
- Promotion of `CROSSING` or any of the 16 `DESIGN_CANDIDATE` fields.

No Python code, tests, workflows, feature definitions, or other documents are modified by this closure. No new training, PR, merge, force-push, or history rewrite is authorized or performed.

Frozen-reference verification at closure authorization:
- `main`: `34b8f5646404aa64e5d97269b6447affdd872292` — unchanged.
- `v1.0-retrospective-audit`: `3f0ae550de04fb905252e8eaac692c8290d63edb` — unchanged.

## 7. Reviewer 2 audited quantitative appendix

### 7.1 Explainer/output-space and cross-model comparison guard

| Model | Library/version | Explainer mode | SHAP output space | Maximum additivity residual |
|---|---|---|---|---:|
| CatBoost | CatBoost 1.2.10 | Native `ShapValues`, exact tree-path-dependent TreeSHAP | `RawFormulaVal` margin | `6.661338e-15` |
| Random Forest | SHAP 0.50.0 | `shap.TreeExplainer`, `tree_path_dependent`, `model_output="raw"` | Class probability | `4.656613e-11` |

Both models: `refit_parity_verified=true`; `additivity_passed=true`; residual threshold `1e-5`. Cross-model comparisons are strictly rank/set based (Spearman rho, Kendall tau, Top-3/Top-5 Jaccard), not raw absolute SHAP magnitudes across unlike output spaces.

### 7.2 Train OOF (513) bootstrap global importance

Mean absolute parent-predictor SHAP importance; B=200, seed 42002. Rank and importance intervals are percentile 95% bootstrap CIs.

| Predictor | CatBoost rank (CI) | CatBoost importance (CI) | RF rank (CI) | RF importance (CI) |
|---|---:|---:|---:|---:|
| LOCATION_TYPE | 1 (1–1) | 0.527226 [0.511403–0.542743] | 1 (1–1) | 0.057810 [0.056273–0.059170] |
| PIR_RADIUS | 2 (2–2) | 0.243357 [0.237255–0.248857] | 2 (2–3) | 0.017545 [0.016949–0.018037] |
| MOP_PSIG | 3 (3–3) | 0.222440 [0.214323–0.230736] | 4 (2–4) | 0.016695 [0.016081–0.017337] |
| PIPE_FACILITY_TYPE | 4 (4–4) | 0.145592 [0.139650–0.150327] | 5 (5–5) | 0.013957 [0.013479–0.014424] |
| ONSHORE_STATE_ABBREVIATION | 5 (5–5) | 0.092109 [0.084301–0.098374] | 3 (2–4) | 0.016878 [0.015861–0.017691] |
| CLASS_LOCATION_TYPE | 6 (6–6) | 0.065824 [0.060614–0.071469] | 8 (7–8) | 0.006392 [0.005906–0.006833] |
| FEDERAL | 7 (7–8) | 0.046437 [0.042525–0.050214] | 6 (6–6) | 0.011477 [0.010689–0.012275] |
| OFF_WATER_DEPTH | 8 (7–8) | 0.043440 [0.038790–0.048872] | 7 (7–8) | 0.007173 [0.006459–0.007796] |
| WATER_DEPTH | 9 (9–10) | 0.008651 [0.005814–0.011798] | 9 (9–10) | 0.000974 [0.000760–0.001193] |
| PRESSURE_RESTRICTION_IND | 10 (9–10) | 0.006022 [0.004497–0.008247] | 10 (9–10) | 0.000864 [0.000708–0.001074] |
| OFFSHORE_STATE_ABBREVIATION | 11 (11–11) | 0.002629 [0.002038–0.003557] | 11 (11–11) | 0.000600 [0.000505–0.000740] |
| OFFSHORE_COUNTY_NAME | 12 (12–12) | 0.000743 [0.000695–0.000806] | 12 (12–12) | 0.000202 [0.000177–0.000251] |

### 7.3 Validation (196) bootstrap global importance

B=200, seed 42001. Rank and importance intervals are percentile 95% bootstrap CIs.

| Predictor | CatBoost rank (CI) | CatBoost importance (CI) | RF rank (CI) | RF importance (CI) |
|---|---:|---:|---:|---:|
| LOCATION_TYPE | 1 (1–1) | 0.619037 [0.603417–0.638579] | 1 (1–1) | 0.066536 [0.065089–0.068358] |
| PIR_RADIUS | 2 (2–2) | 0.232620 [0.223624–0.241800] | 3 (3–3) | 0.016919 [0.016157–0.017627] |
| MOP_PSIG | 3 (3–4) | 0.174908 [0.164491–0.183763] | 5 (4.975–5) | 0.013509 [0.012741–0.014222] |
| PIPE_FACILITY_TYPE | 4 (3–4) | 0.166829 [0.158061–0.176364] | 4 (4–4.025) | 0.014950 [0.014096–0.015853] |
| ONSHORE_STATE_ABBREVIATION | 5 (5–5) | 0.122208 [0.109297–0.134494] | 2 (2–2) | 0.020029 [0.018643–0.021201] |
| CLASS_LOCATION_TYPE | 6 (6–6) | 0.080678 [0.069584–0.091309] | 6 (6–7) | 0.008327 [0.007200–0.009362] |
| FEDERAL | 7 (7–7) | 0.039623 [0.035944–0.043298] | 7 (6–7) | 0.008232 [0.007522–0.008951] |
| OFF_WATER_DEPTH | 8 (8–8) | 0.023021 [0.019205–0.028008] | 8 (8–8) | 0.004533 [0.003997–0.005182] |
| WATER_DEPTH | 9 (9–10) | 0.008162 [0.005261–0.013027] | 9 (9–9) | 0.000996 [0.000737–0.001356] |
| PRESSURE_RESTRICTION_IND | 10 (9–10) | 0.004061 [0.002224–0.006234] | 10 (10–10) | 0.000536 [0.000442–0.000652] |
| OFFSHORE_STATE_ABBREVIATION | 11 (11–11) | 0.001139 [0.001079–0.001188] | 11 (11–11) | 0.000254 [0.000231–0.000281] |
| OFFSHORE_COUNTY_NAME | 12 (12–12) | 0.000410 [0.000398–0.000423] | 12 (12–12) | 0.000085 [0.000077–0.000092] |

### 7.4 Cross-model agreement and Top-k reconciliation

| Partition | Spearman rho | Kendall tau | Top-3 Jaccard | Top-5 Jaccard |
|---|---:|---:|---:|---:|
| Train OOF (513) | 0.95804198 | 0.87878788 | 0.50 | 1.00 |
| Validation (196) | 0.95104895 | 0.87878788 | 0.50 | 1.00 |

Shared Top-5 set in both partitions: `LOCATION_TYPE`, `PIR_RADIUS`, `MOP_PSIG`, `PIPE_FACILITY_TYPE`, `ONSHORE_STATE_ABBREVIATION`. Exact Top-3 swap: CatBoost includes `MOP_PSIG`, while Random Forest includes `ONSHORE_STATE_ABBREVIATION`; `LOCATION_TYPE` and `PIR_RADIUS` are shared.

### 7.5 Four-fold temporal stability and per-predictor ranks

Fit-only encoder widths by expanding fold: 2014 = 66, 2015 = 72, 2016 = 73, 2017 = 73; all fold-specific encoded children aggregate to the same 12 raw predictors.

| Model | Metric | Min | Mean | Max |
|---|---|---:|---:|---:|
| CatBoost | Spearman rho | 0.965035 | 0.984848 | 1.000000 |
| CatBoost | Kendall tau | 0.878788 | 0.939394 | 1.000000 |
| CatBoost | Top-3 Jaccard | 1.000000 | 1.000000 | 1.000000 |
| CatBoost | Top-5 Jaccard | 1.000000 | 1.000000 | 1.000000 |
| Random Forest | Spearman rho | 0.951049 | 0.972028 | 0.993007 |
| Random Forest | Kendall tau | 0.848485 | 0.909091 | 0.969697 |
| Random Forest | Top-3 Jaccard | 0.500000 | 0.750000 | 1.000000 |
| Random Forest | Top-5 Jaccard | 0.666667 | 0.833333 | 1.000000 |

| Predictor | CatBoost fold rank min–max | RF fold rank min–max |
|---|---:|---:|
| LOCATION_TYPE | 1–1 | 1–1 |
| PIR_RADIUS | 2–3 | 2–3 |
| MOP_PSIG | 2–3 | 2–4 |
| PIPE_FACILITY_TYPE | 4–4 | 5–6 |
| ONSHORE_STATE_ABBREVIATION | 5–5 | 3–4 |
| CLASS_LOCATION_TYPE | 6–7 | 7–8 |
| FEDERAL | 6–8 | 5–6 |
| OFF_WATER_DEPTH | 7–8 | 7–8 |
| WATER_DEPTH | 9–10 | 9–11 |
| PRESSURE_RESTRICTION_IND | 9–10 | 9–10 |
| OFFSHORE_STATE_ABBREVIATION | 11–11 | 10–11 |
| OFFSHORE_COUNTY_NAME | 12–12 | 12–12 |

### 7.6 Out-of-time transfer and feature boundary

| Model | Test_1 (247) rho vs Validation | Test_2 (374) | Partial_2026 (88) |
|---|---:|---:|---:|
| CatBoost | 1.000000 | 1.000000 | 1.000000 |
| Random Forest | 0.986014 | 0.986014 | 0.986014 |

CatBoost's lowest Partial_2026 per-class rho is C08 = 0.916084 (C02 = 0.979021; other six classes >= 0.993007). Random Forest's lowest is C01 = 0.930070 (other seven >= 0.979021); its global Partial_2026 ranking has swaps PIR_RADIUS / PIPE_FACILITY_TYPE and CLASS_LOCATION_TYPE / FEDERAL versus Validation. These are descriptive transfer diagnostics only.

Top-15 encoded features in both full-Train evaluation matrices and all fold summaries contain zero `CROSSING`, gate-parent/gate-context, or `DESIGN_CANDIDATE` entries. C2's explained feature contract remains the 12 authorized predictors.
