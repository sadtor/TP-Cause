# Phase C — Package C2 TreeSHAP feature-importance stability log

**Status: IMPLEMENTATION AUTHORIZED — REAL-DATA EXECUTION / REVIEW PENDING**  
**Owner authorization:** Package C2 and the C1 temperature-count erratum only. Package C3 (ACI / delayed feedback) remains NOT AUTHORIZED.  
**Authorized branch:** \`feat/mdm-v1.1-gate-aware-primary-set-a\`  
**Required base before C2 implementation:** \`301bd86f14d38f2eb0bf2b844eb2047842b065ad\`  
**C1 erratum commit:** \`850303c8eb88b161b07d9941d2852cfb83cc16b1\`  
**C1-locked Top-2:** \`["catboost", "random_forest"]\`  
**Frozen main:** \`34b8f5646404aa64e5d97269b6447affdd872292\`  
**Frozen tag:** \`v1.0-retrospective-audit\` = \`3f0ae550de04fb905252e8eaac692c8290d63edb\`

This log records the authorized C2 protocol and implementation provenance. Final closure fields remain **PENDING** until Reviewer 1 completes the read-only artifact audit and Reviewer 2 signs off.

## 1. Locked scope

C2 runs exact TreeSHAP exclusively for the C1-locked unweighted CatBoost and Random Forest configurations. The v1.2 model configurations, encoder, seed 42, and 75 encoded feature contract are reused. Encoded children are grouped to the 12 authorized predictors by exact parent field name or \`parent==category\` prefix. Fold-specific encoders may contain fewer than 75 categories; they are fitted only on each fold's earlier Train years, and the 12-parent grouping is re-derived from that fold's own feature names.

Explicitly excluded from SHAP execution: XGBoost, LightGBM, Multinomial Logistic, and all legacy diagnostic arms. C2 performs no hyperparameter tuning, temperature change, model re-selection, or feature-space modification.

## 2. Parity gate and explainers

Before any SHAP values are computed, both full-Train refits must reproduce v1.2 unweighted raw metrics for Validation probability-evaluation (196), Test_1 (247), and Test_2 (374), using \`rel_tol=1e-9\` and \`abs_tol=1e-10\`. The output records per-model/per-partition parity and \`refit_parity_verified=true\` only after all checks pass.

- CatBoost: native \`ShapValues\`, exact tree-path-dependent TreeSHAP, output space \`RawFormulaVal\` margin.
- Random Forest: \`shap.TreeExplainer\`, \`feature_perturbation="tree_path_dependent"\`, \`model_output="raw"\`, with no external background dataset. The classifier output space is recorded as class probability.
- Library versions, explainer modes, output spaces, and maximum local additivity residuals are recorded in the C2 JSON.
- Every evaluated matrix must satisfy \`sum_j(phi[i,j,c]) + phi0[i,c] = f_c(x_i)\` for every row and class; maximum residual must not exceed \`1e-5\`. Any failure aborts before C2 publication.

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

- C2 implementation commit: **PENDING**
- Exact checkout SHA == \`GITHUB_SHA\`: **PENDING**
- Synthetic/contract CI run: **PENDING**
- Real-data B1-hardened workflow run: **PENDING**
- Artifact ID and ZIP SHA-256: **PENDING**
- C2 JSON path: \`layer3_results/layer3_c2_shap_stability_v1_4.json\`
- C2 JSON SHA-256: **PENDING**
- Source v1.2 JSON SHA-256: **PENDING**
- Source C1 JSON SHA-256: **PENDING**
- Owner-pinned external source download and dual-SHA verification: **PENDING**
- \`cp1252/strict\` decode: **PENDING**
- \`TEMP_ARCHIVE_CLEANUP=SUCCESS\`: **PENDING**
- Raw ZIP/TXT absent from uploaded artifact: **PENDING**
- v1.1 / v1.2 / v1.3 byte-identical preservation: **PENDING**

## 5. Audit hold and closure

- Reviewer 1 read-only artifact audit: **PENDING**
- Reviewer 2 sign-off: **PENDING**
- Owner acceptance of final C2 disposition: **PENDING**
- Formal status: **C2 NOT CLOSED — AUDIT HOLD**

## 6. Stop rules

C2 does not authorize Package C3 (ACI / delayed feedback), Mondrian modifications, hyperparameter tuning, model re-selection, promotion of CROSSING, or promotion of any of the 16 DESIGN_CANDIDATE fields. Frozen \`main\` and \`v1.0-retrospective-audit\` must remain unchanged. No PR, merge, force-push, or history rewrite is permitted.
