# Phase B — B3 execution log

**Status:** **PHASE B CLOSED** — B1–B3 implementation and read-only scientific/provenance audit accepted; docs-only closure recorded  
**Owner authorization:** Explicit Phase B authorization received 2026-12-03  
**Branch:** `feat/mdm-v1.1-gate-aware-primary-set-a`  
**Branch HEAD before this log entry:** `679369ac95d4ced307d1ad184b3a1cc2c4893844`  
**Frozen `main`:** `34b8f5646404aa64e5d97269b6447affdd872292`  
**Frozen tag `v1.0-retrospective-audit`:** `3f0ae550de04fb905252e8eaac692c8290d63edb`

## 1. B1 workflow and CI evidence

The real-data workflow now:
- checks out exactly `github.sha` and asserts `git rev-parse HEAD == GITHUB_SHA`;
- logs archive cleanup outcome;
- uses immutable Node.js 24 pins: checkout v7.0.1, setup-python v7.1.0, and upload-artifact v7.0.2;
- includes its own workflow file in the narrow push path filter; and
- installs the pinned Layer 3 v1.2 CPU model stack and runs the full unit suite before source acquisition.

The associated gate-aware CI workflow also uses checkout v7.0.1 and setup-python v7.1.0 with exact checkout-SHA verification.

Earlier B1 validation run `47168635132` passed. The subsequent complete CI run `47170982353` passed on the corrected B3 code/test revision: **244 tests and 452 subtests passed**, including the exact checkout guard and Python compile check.

## 2. B3 implementation

New files:
- `src/tp_cause/layer3_model_upgrade_v1_2.py`
- `tests/test_layer3_model_upgrade_v1_2.py`
- `requirements-layer3-models.txt`

Updated integration:
- `scripts/run_mdm_v1_1_archive.py` now emits separate `layer3_model_upgrade_v1_2.json` while preserving the v1.1 model-upgrade output.
- `.github/workflows/mdm-v1.1-real-data-rerun.yml` installs the direct pinned model stack, runs tests, and includes the v1.2 result in the output artifact.

Pinned direct dependencies:
- Python 3.11.18
- NumPy 2.3.5
- SciPy 1.17.0
- scikit-learn 1.9.1
- xgboost-cpu 3.2.0 (Python import module: `xgboost`)
- LightGBM 4.7.0
- CatBoost 1.2.10

The successful v1.2 run recorded the resolved runtime versions, including pandas 3.1.2, matplotlib 3.11.2, plotly 7.2.0, graphviz 0.21, joblib 1.6.0, and threadpoolctl 3.8.0.

## 3. Successful full real-data run and artifact

**Run:** `47170555171`  
**Checked-out commit:** `f6b791bd896aa3d08bc2754c0ab531ea71f68667`  
**Run conclusion:** SUCCESS  
**Artifact:** `15758817216`  
**Artifact name:** `tp-cause-mdm-v1_1-layer3-v1_2-real-data-rerun-47170555171`  
**Artifact size:** 1,267,054 bytes  
**Downloaded artifact SHA-256:** `d9e5d100c87a839124b3be8716882e48154374c68ce65bd581666976c95dcf0c`  
**ZIP integrity:** PASS  
**Members:** 19  
**Raw ZIP included:** No

The job log verifies:
- `EXPECTED_GITHUB_SHA == ACTUAL_CHECKOUT_SHA == f6b791bd896aa3d08bc2754c0ab531ea71f68667`;
- `CHECKOUT_SHA_MATCH=PASS`;
- owner-pinned source download succeeded;
- archive: 2,304,737 bytes, SHA-256 `68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782`;
- member: 6,954,199 bytes, SHA-256 `3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05`;
- `CP1252_STRICT_DECODE=PASS`; and
- `TEMP_ARCHIVE_CLEANUP=SUCCESS`.

The artifact adds only `layer3_results/layer3_model_upgrade_v1_2.json` relative to the preceding successful MDM v1.1 artifact. The 18 shared members are present in both artifacts; 15 are byte-identical. The only three changed shared members are `mdm_io_audit.json` (run timestamps), `mdm_schema_manifest.json` (hash of the timestamped audit), and `real_data_rerun_summary.json` (run-specific output paths). The existing v1.1 model-upgrade and revision-diagnostics outputs are byte-identical. No raw archive or audit ZIP was committed or included in the artifact.

The v1.2 result file SHA-256 is `2b4e8880e5fa7fd256231aaf4f62d3195e89802db286b1122f750b0c43fad5de`.

## 4. Locked design checks

- Raw authorized predictor fields: 12; `CROSSING` and all five gate parents remain outside `X`.
- Final encoded feature count: 75.
- Eight fixed classes and fixed class order retained.
- Expanding-window folds:
  - 2010–2013 → OOF 2014: train 472 / OOF 142
  - 2010–2014 → OOF 2015: train 614 / OOF 149
  - 2010–2015 → OOF 2016: train 763 / OOF 96
  - 2010–2016 → OOF 2017: train 859 / OOF 126
- Total unique Train-only OOF records: 513.
- All eight classes are present in each fold's training set.
- Temperatures are fitted from pooled Train OOF predictions using the shared 22-value grid.
- Validation remains disjoint: 196-row probability-evaluation subset and 181-row conformal-calibration subset.
- Test_1, Test_2, and Partial_2026 are excluded from fitting, preprocessing, temperature fitting, and conformal quantile selection.
- No model-family winner or hyperparameter winner is selected from OOF/Validation/Test results.

## 5. Descriptive model results

The table below reports the primary unweighted Temperature-Scaled branch. Values are descriptive evaluations; no model selection is performed.

| Model | Test_1 Log Loss | Test_1 Macro-F1 | Test_1 Balanced Accuracy | Test_2 Log Loss | Test_2 Macro-F1 | Test_2 Balanced Accuracy |
|---|---:|---:|---:|---:|---:|---:|
| Multinomial Logistic reference | 1.5752 | 0.1069 | 0.1385 | 1.6493 | 0.1205 | 0.1569 |
| Random Forest | 1.4680 | 0.2533 | 0.3000 | 1.4748 | 0.2660 | 0.3131 |
| XGBoost | 1.5085 | 0.2569 | 0.2812 | 1.4774 | 0.2927 | 0.3179 |
| LightGBM | 1.5826 | 0.2476 | 0.2678 | 1.5668 | 0.2859 | 0.2983 |
| CatBoost | 1.4516 | 0.2555 | 0.2944 | 1.4153 | 0.2973 | 0.3319 |

The new tree families materially improve aggregate metrics over the logistic reference on Test_2. On Test_1, LightGBM's Log Loss is slightly worse than the logistic reference while its Macro-F1 and Balanced Accuracy are higher. These observations do not authorize selecting a winner.

Rare-class performance remains a major limitation:
- On Test_1, C05, C07, and C08 have zero recall for XGBoost, LightGBM, and CatBoost; Random Forest also has zero recall for C06.
- On Test_2, C08 has zero recall for all four new tree models. C05/C06 remain zero for some models.
- Partial_2026 is reported separately and shows further distribution-shift/rare-class limitations.

## 6. Conformal findings

Marginal Split CP with LAC remains primary. Deterministic non-randomized RAPS (`k_reg=1`, `lambda=0.01`) is supplementary. At alpha 0.10:

| Model | Test_1 LAC coverage / mean size | Test_1 RAPS coverage / mean size | Test_2 LAC coverage / mean size | Test_2 RAPS coverage / mean size |
|---|---:|---:|---:|---:|
| Random Forest | 0.8826 / 4.283 | 0.9352 / 5.425 | 0.8770 / 4.390 | 0.9171 / 5.468 |
| XGBoost | 0.9109 / 4.785 | 0.9555 / 6.008 | 0.9091 / 5.000 | 0.9545 / 6.053 |
| LightGBM | 0.9109 / 4.972 | 0.9595 / 6.081 | 0.9251 / 5.094 | 0.9519 / 6.147 |
| CatBoost | 0.9109 / 4.364 | 0.9474 / 5.680 | 0.9011 / 4.615 | 0.9465 / 5.733 |

Observed RAPS coverage is higher for these four models but comes with larger mean prediction sets. RAPS does not resolve class-conditional support limitations and is not promoted over primary marginal LAC.

Validation-Conformal class counts C01–C08 are `[58, 37, 19, 19, 18, 15, 11, 4]`. Mondrian support policy:
- alpha 0.10: C01–C02 AVAILABLE; C03–C07 LOW_SUPPORT_WARNING; C08 UNAVAILABLE — INSUFFICIENT CALIBRATION SUPPORT.
- alpha 0.05: C01–C04 LOW_SUPPORT_WARNING; C05–C08 UNAVAILABLE — INSUFFICIENT CALIBRATION SUPPORT.
- alpha 0.01: all eight classes UNAVAILABLE — INSUFFICIENT CALIBRATION SUPPORT.

The first successful full artifact above was produced immediately before the final exact-label correction, so its status strings use the shorter `UNAVAILABLE` text. The implementation and tests were corrected to the full protocol label. The corrected test suite passed in run `47170982353` (244 tests, 452 subtests). The corrected full real-data rerun is tracked separately below.

## 7. Corrected-revision full-pipeline rerun and reconciled provenance

Run `47170982333`, checked out at **`4d745b1c0244c93782b654f322d115dfbc4827ae`**, generated the final corrected full-pipeline artifact `15756859336` at **18:15:12Z** and completed with **SUCCESS**. This is the exact artifact-generating commit; it is not the later branch documentation HEAD.

- Artifact ID: `15756859336`
- Artifact name: `tp-cause-mdm-v1_1-layer3-v1_2-real-data-rerun-47170982333`
- Artifact size: 1,270,443 bytes
- Downloaded ZIP SHA-256: `143f2e07087687aec035f24739ef670c5731cd1c4ff20e733c83ad818dbf3114`
- ZIP integrity: PASS; 19 members; no raw ZIP member
- v1.2 JSON SHA-256: `1dcefc1e897fb105bd9a095e1d2b953b2f91ea9efaa0b4697c6b7e1039f9c00c`
- The v1.2 result's internal output hash matches the independently calculated SHA-256.
- The exact Mondrian label is now `UNAVAILABLE — INSUFFICIENT CALIBRATION SUPPORT`; the C08 alpha-0.10 record has n=4, k=5, n_min=9, and no finite threshold.

The job log verifies exact checkout identity (`EXPECTED_GITHUB_SHA == ACTUAL_CHECKOUT_SHA == 4d745b1c0244c93782b654f322d115dfbc4827ae`), owner-pinned source download, both locked source hashes, strict cp1252 decoding, and `TEMP_ARCHIVE_CLEANUP=SUCCESS`.

The corrected artifact and the prior successful artifact have identical 19-member sets. Fifteen members are byte-identical; the four changed members are the timestamped `mdm_io_audit.json`, its dependent `mdm_schema_manifest.json`, the v1.2 JSON (corrected status strings), and the run-specific summary. OOF probability predictions, fitted temperatures, OOF metrics, Validation metrics, and Test_1/Test_2/Partial_2026 classification metrics are unchanged. All numeric conformal thresholds and support counts are unchanged after removing the status-text field from the comparison. Thus the corrected rerun changes the required status representation, not model predictions or numerical results.

## 8. Scope protection

- `main` remains `34b8f5646404aa64e5d97269b6447affdd872292`.
- `v1.0-retrospective-audit` remains `3f0ae550de04fb905252e8eaac692c8290d63edb`.
- No merge, PR, force-push, or history rewrite was performed.
- No Layer 1 file, raw source archive, audit ZIP, or MDM v1.1 output logic was modified.
- B2 candidate fields remain unpromoted.
- SHAP and ACI simulation remain deferred; ACI requires a separately controlled online-style temporal protocol and verified feedback/chronology semantics.


## 9. Final read-only scientific and provenance audit — accepted

**Audit disposition:** Reviewer 2 accepted the Phase B scientific and provenance audit, with the arithmetic correction recorded below. The audit was read-only. No model, source, workflow, feature, or frozen-reference changes resulted from the audit.

### 9.1 Reconciled artifact provenance

| Run | Run time (UTC) | Checked-out / artifact-generating commit | Artifact ID | ZIP SHA-256 |
|---|---|---|---|---|
| `47170555171` | 18:11:29Z | `f6b791bd896aa3d08bc2754c0ab531ea71f68667` | `15758817216` | `d9e5d100c87a839124b3be8716882e48154374c68ce65bd581666976c95dcf0c` |
| `47170982333` | 18:15:12Z | `4d745b1c0244c93782b654f322d115dfbc4827ae` | `15756859336` | `143f2e07087687aec035f24739ef670c5731cd1c4ff20e733c83ad818dbf3114` |

For the final artifact, the v1.2 JSON SHA-256 is `1dcefc1e897fb105bd9a095e1d2b953b2f91ea9efaa0b4697c6b7e1039f9c00c`. Both downloaded ZIPs passed integrity testing and contained 19 members; neither contained the raw source ZIP.

GitHub artifact IDs are non-monotonic relative to creation time in this pair: the later artifact (Run `47170982333`, 18:15:12Z) has the numerically lower ID `15756859336`, while the earlier artifact (Run `47170555171`, 18:11:29Z) has ID `15758817216`. Artifact ID order must therefore not be used as a proxy for run chronology.

Commit `0bb5f45fdf6654a7dc63e03c49be55c52eb5ef49` is a subsequent documentation HEAD, three documentation-only commits after the artifact-generating commit. It did **not** generate Artifact `15756859336`. The artifact/run/commit association is Run `47170982333` → commit `4d745b1c0244c93782b654f322d115dfbc4827ae` → Artifact `15756859336`.

The two v1.2 JSON files were compared. Their 3,120 differences are confined to the Mondrian status text correction; after excluding the status fields, there are zero other JSON differences. The numeric/model outputs were unchanged.

### 9.2 Train-only OOF metrics (513 unique records)

Four expanding-window folds generated 513 Train-only OOF records. The following table reports the primary branch used for each model; the two weighted legacy arms are explicitly identified and must not be interpreted as unweighted raw results.

| Model arm | OOF branch | Log Loss | Macro-F1 | Balanced Accuracy |
|---|---|---:|---:|---:|
| CatBoost | unweighted_raw | 1.474616 | 0.295722 | 0.334614 |
| Random Forest | unweighted_raw | 1.481342 | 0.292158 | 0.332355 |
| XGBoost | unweighted_raw | 1.548543 | 0.322290 | 0.340918 |
| Multinomial Logistic | unweighted_raw | 1.780366 | 0.169238 | 0.199664 |
| Class-balanced Logistic | weighted_prior_corrected | 1.788659 | 0.103581 | 0.146155 |
| Legacy bagged CART | weighted_prior_corrected | 1.847586 | 0.105239 | 0.148855 |
| Empirical Prior | unweighted_raw | 1.873985 | 0.062500 | 0.125000 |
| LightGBM | unweighted_raw | 1.883459 | 0.308925 | 0.312620 |

These are descriptive OOF results, not a basis for selecting a winning model or top-two pair. No hyperparameter tuning or adaptive model-family selection was performed on these OOF labels. The raw pre-temperature scores are out-of-fold for the fixed model configurations, but calibrated OOF comparisons that use the same pooled labels to fit temperature and score models can contain selection optimism. A nested Train-only temperature-fitting/scoring protocol is deferred to Phase C.

### 9.3 OOF temperature fitting and Validation transfer

All four legacy arms were recalibrated using Train-OOF temperature fitting in v1.2. The Multinomial Logistic value of `T=0.50` coincides numerically with its prior v1.1 temperature; it is nevertheless an OOF-derived v1.2 fit. Temperatures are selected from the shared 22-value grid `[0.10, 4.00]`; none of the fitted temperatures equals either grid boundary. The v1.2 JSON does not contain an ECE metric.

| Model arm | v1.2 OOF temperature T | Validation Log Loss before | Validation Log Loss after |
|---|---:|---:|---:|
| Multinomial Logistic | 0.50 | 1.668514 | 1.533085 |
| Empirical Prior | 0.90 | 1.764788 | 1.753658 |
| Class-balanced Logistic | 0.80 | 1.676653 | 1.638909 |
| Legacy bagged CART | 0.90 | 1.751907 | 1.739164 |
| Random Forest | 0.90 | 1.387055 | 1.375972 |
| XGBoost | 1.25 | 1.449115 | 1.452528 |
| LightGBM | 2.00 | 1.786903 | 1.560574 |
| CatBoost | 1.00 | 1.357860 | 1.357860 |

OOF-to-Validation transfer improved or preserved Log Loss for seven of eight arms; XGBoost worsened by approximately 0.0034. The temperature transfer is descriptive and retains the documented risk that the calibrator fitted on pooled OOF predictions is transferred to a final model fitted on all Train records.

LightGBM ranked eighth on raw OOF Log Loss (1.883459, slightly worse than the Empirical Prior at 1.873985) but second on OOF Macro-F1 (0.308925). Its fitted temperature was 2.00, and its Validation Log Loss decreased from 1.786903 to 1.560574. This divergence is consistent with a probability-calibration weakness despite useful class-ranking/discrimination signal; it is not proof of a single causal mechanism and does not justify model selection.

### 9.4 Per-class recall for the four tree models

Class order is fixed as C01–C08. Values are recall proportions; the class supports for each partition are stated above each table.

**Test_1 supports:** C01–C08 = `[109, 43, 17, 21, 17, 21, 14, 5]`.

| Model | C01 | C02 | C03 | C04 | C05 | C06 | C07 | C08 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Random Forest | 0.8440 | 0.4884 | 0.3529 | 0.7143 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| XGBoost | 0.7890 | 0.4884 | 0.3529 | 0.5714 | 0.0000 | 0.0476 | 0.0000 | 0.0000 |
| LightGBM | 0.7156 | 0.4186 | 0.2941 | 0.6667 | 0.0000 | 0.0476 | 0.0000 | 0.0000 |
| CatBoost | 0.8349 | 0.5116 | 0.2941 | 0.6667 | 0.0000 | 0.0476 | 0.0000 | 0.0000 |

**Test_2 supports:** C01–C08 = `[130, 86, 41, 33, 25, 29, 14, 16]`.

| Model | C01 | C02 | C03 | C04 | C05 | C06 | C07 | C08 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Random Forest | 0.8846 | 0.4651 | 0.6098 | 0.5455 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| XGBoost | 0.8385 | 0.4767 | 0.5122 | 0.5758 | 0.0000 | 0.0690 | 0.0714 | 0.0000 |
| LightGBM | 0.8077 | 0.5465 | 0.3902 | 0.4242 | 0.0400 | 0.0345 | 0.1429 | 0.0000 |
| CatBoost | 0.8846 | 0.6047 | 0.6098 | 0.4848 | 0.0000 | 0.0000 | 0.0714 | 0.0000 |

**Partial_2026 supports:** C01–C08 = `[26, 11, 10, 9, 10, 3, 3, 16]`.

| Model | C01 | C02 | C03 | C04 | C05 | C06 | C07 | C08 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Random Forest | 0.8846 | 0.2727 | 0.7000 | 0.4444 | 0.1000 | 0.0000 | 0.0000 | 0.0000 |
| XGBoost | 0.8462 | 0.3636 | 0.5000 | 0.4444 | 0.1000 | 0.0000 | 0.3333 | 0.0625 |
| LightGBM | 0.6923 | 0.4545 | 0.6000 | 0.6667 | 0.0000 | 0.0000 | 0.3333 | 0.0000 |
| CatBoost | 0.8846 | 0.3636 | 0.5000 | 0.4444 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |

C08 (`OTHER INCIDENT CAUSE`) support is 5/247 (2.0%) in Test_1, 16/374 (4.3%) in Test_2, and 16/88 (18.2%) in Partial_2026. All four tree models have zero C08 recall in Test_2; in Partial_2026 their C08 recall ranges from 0 to 0.0625. This pronounced prevalence change coincides with reduced marginal conformal coverage in Partial_2026. It is an empirical distribution-shift signal and a motivation for a separately authorized temporal/ACI study, not proof by itself that C08 prevalence is the sole cause of undercoverage or a formal test of exchangeability.

### 9.5 Full marginal Split Conformal results

Each cell below is **empirical coverage / mean prediction-set size / singleton rate**. The first six model arms use `unweighted_temperature_scaled`; Class-balanced Logistic and Legacy bagged CART use `weighted_prior_corrected_temperature_scaled`. LAC is the primary marginal Split CP method; deterministic non-randomized RAPS (`k_reg=1`, `lambda=0.01`) is supplementary. Values are reported for all eight arms, all three evaluation partitions, and all requested alpha levels.

**Test_1**

| Model | α | LAC: coverage / size / singleton | RAPS: coverage / size / singleton |
|---|---:|---:|---:|
| Multinomial Logistic | 0.10 | 88.66% / 5.972 / 0.00% | 97.17% / 6.652 / 0.00% |
| Multinomial Logistic | 0.05 | 92.71% / 6.433 / 0.00% | 98.38% / 7.150 / 0.00% |
| Multinomial Logistic | 0.01 | 100.00% / 7.919 / 0.00% | 100.00% / 8.000 / 0.00% |
| Empirical Prior | 0.10 | 97.98% / 7.000 / 0.00% | 92.31% / 6.000 / 0.00% |
| Empirical Prior | 0.05 | 97.98% / 7.000 / 0.00% | 97.98% / 7.000 / 0.00% |
| Empirical Prior | 0.01 | 100.00% / 8.000 / 0.00% | 100.00% / 8.000 / 0.00% |
| Class-balanced Logistic | 0.10 | 88.66% / 5.202 / 0.00% | 97.17% / 6.623 / 0.00% |
| Class-balanced Logistic | 0.05 | 95.14% / 6.202 / 0.00% | 97.98% / 7.166 / 0.00% |
| Class-balanced Logistic | 0.01 | 99.60% / 7.648 / 0.00% | 100.00% / 8.000 / 0.00% |
| Legacy bagged CART | 0.10 | 90.69% / 5.652 / 0.00% | 94.33% / 6.397 / 0.00% |
| Legacy bagged CART | 0.05 | 95.95% / 6.717 / 0.00% | 97.98% / 7.126 / 0.00% |
| Legacy bagged CART | 0.01 | 100.00% / 7.931 / 0.00% | 100.00% / 8.000 / 0.00% |
| Random Forest | 0.10 | 88.26% / 4.283 / 0.40% | 93.52% / 5.425 / 0.00% |
| Random Forest | 0.05 | 95.14% / 5.721 / 0.00% | 97.57% / 6.684 / 0.00% |
| Random Forest | 0.01 | 100.00% / 7.522 / 0.00% | 100.00% / 8.000 / 0.00% |
| XGBoost | 0.10 | 91.09% / 4.785 / 0.00% | 95.55% / 6.008 / 0.00% |
| XGBoost | 0.05 | 93.93% / 5.437 / 0.00% | 98.38% / 7.227 / 0.00% |
| XGBoost | 0.01 | 99.60% / 7.709 / 0.00% | 100.00% / 8.000 / 0.00% |
| LightGBM | 0.10 | 91.09% / 4.972 / 0.00% | 95.95% / 6.081 / 0.00% |
| LightGBM | 0.05 | 95.14% / 6.077 / 0.00% | 99.60% / 7.437 / 0.00% |
| LightGBM | 0.01 | 99.60% / 7.895 / 0.00% | 100.00% / 8.000 / 0.00% |
| CatBoost | 0.10 | 91.09% / 4.364 / 0.00% | 94.74% / 5.680 / 0.00% |
| CatBoost | 0.05 | 93.12% / 4.988 / 0.00% | 97.57% / 6.555 / 0.00% |
| CatBoost | 0.01 | 100.00% / 7.575 / 0.00% | 100.00% / 8.000 / 0.00% |

**Test_2**

| Model | α | LAC: coverage / size / singleton | RAPS: coverage / size / singleton |
|---|---:|---:|---:|
| Multinomial Logistic | 0.10 | 92.51% / 5.992 / 0.00% | 95.99% / 6.719 / 0.00% |
| Multinomial Logistic | 0.05 | 95.45% / 6.489 / 0.00% | 97.59% / 7.166 / 0.00% |
| Multinomial Logistic | 0.01 | 100.00% / 7.963 / 0.00% | 100.00% / 8.000 / 0.00% |
| Empirical Prior | 0.10 | 95.72% / 7.000 / 0.00% | 91.98% / 6.000 / 0.00% |
| Empirical Prior | 0.05 | 95.72% / 7.000 / 0.00% | 95.72% / 7.000 / 0.00% |
| Empirical Prior | 0.01 | 100.00% / 8.000 / 0.00% | 100.00% / 8.000 / 0.00% |
| Class-balanced Logistic | 0.10 | 89.04% / 5.110 / 0.00% | 95.45% / 6.634 / 0.00% |
| Class-balanced Logistic | 0.05 | 93.85% / 6.171 / 0.00% | 96.26% / 7.286 / 0.00% |
| Class-balanced Logistic | 0.01 | 99.47% / 7.701 / 0.00% | 100.00% / 8.000 / 0.00% |
| Legacy bagged CART | 0.10 | 89.57% / 5.604 / 0.00% | 93.32% / 6.393 / 0.00% |
| Legacy bagged CART | 0.05 | 94.39% / 6.701 / 0.00% | 96.26% / 7.128 / 0.00% |
| Legacy bagged CART | 0.01 | 98.93% / 7.917 / 0.00% | 100.00% / 8.000 / 0.00% |
| Random Forest | 0.10 | 87.70% / 4.390 / 0.00% | 91.71% / 5.468 / 0.00% |
| Random Forest | 0.05 | 93.32% / 5.717 / 0.00% | 97.06% / 6.725 / 0.00% |
| Random Forest | 0.01 | 100.00% / 7.602 / 0.00% | 100.00% / 8.000 / 0.00% |
| XGBoost | 0.10 | 90.91% / 5.000 / 0.00% | 95.45% / 6.053 / 0.00% |
| XGBoost | 0.05 | 93.58% / 5.495 / 0.00% | 98.66% / 7.235 / 0.00% |
| XGBoost | 0.01 | 100.00% / 7.765 / 0.00% | 100.00% / 8.000 / 0.00% |
| LightGBM | 0.10 | 92.51% / 5.094 / 0.27% | 95.19% / 6.147 / 0.00% |
| LightGBM | 0.05 | 95.45% / 6.179 / 0.00% | 98.66% / 7.393 / 0.00% |
| LightGBM | 0.01 | 99.73% / 7.869 / 0.00% | 100.00% / 8.000 / 0.00% |
| CatBoost | 0.10 | 90.11% / 4.615 / 0.00% | 94.65% / 5.733 / 0.00% |
| CatBoost | 0.05 | 92.25% / 5.115 / 0.00% | 95.72% / 6.527 / 0.00% |
| CatBoost | 0.01 | 99.47% / 7.556 / 0.00% | 100.00% / 8.000 / 0.00% |

**Partial_2026**

| Model | α | LAC: coverage / size / singleton | RAPS: coverage / size / singleton |
|---|---:|---:|---:|
| Multinomial Logistic | 0.10 | 81.82% / 5.898 / 0.00% | 86.36% / 6.784 / 0.00% |
| Multinomial Logistic | 0.05 | 87.50% / 6.591 / 0.00% | 89.77% / 7.102 / 0.00% |
| Multinomial Logistic | 0.01 | 100.00% / 8.000 / 0.00% | 100.00% / 8.000 / 0.00% |
| Empirical Prior | 0.10 | 81.82% / 7.000 / 0.00% | 78.41% / 6.000 / 0.00% |
| Empirical Prior | 0.05 | 81.82% / 7.000 / 0.00% | 81.82% / 7.000 / 0.00% |
| Empirical Prior | 0.01 | 100.00% / 8.000 / 0.00% | 100.00% / 8.000 / 0.00% |
| Class-balanced Logistic | 0.10 | 76.14% / 5.227 / 0.00% | 84.09% / 6.773 / 0.00% |
| Class-balanced Logistic | 0.05 | 80.68% / 6.273 / 0.00% | 88.64% / 7.250 / 0.00% |
| Class-balanced Logistic | 0.01 | 95.45% / 7.761 / 0.00% | 100.00% / 8.000 / 0.00% |
| Legacy bagged CART | 0.10 | 78.41% / 5.659 / 0.00% | 78.41% / 6.398 / 0.00% |
| Legacy bagged CART | 0.05 | 79.55% / 6.705 / 0.00% | 85.23% / 7.114 / 0.00% |
| Legacy bagged CART | 0.01 | 98.86% / 7.989 / 0.00% | 100.00% / 8.000 / 0.00% |
| Random Forest | 0.10 | 80.68% / 4.386 / 0.00% | 89.77% / 5.568 / 0.00% |
| Random Forest | 0.05 | 89.77% / 5.875 / 0.00% | 96.59% / 6.784 / 0.00% |
| Random Forest | 0.01 | 100.00% / 7.727 / 0.00% | 100.00% / 8.000 / 0.00% |
| XGBoost | 0.10 | 84.09% / 5.000 / 0.00% | 90.91% / 6.136 / 0.00% |
| XGBoost | 0.05 | 87.50% / 5.648 / 0.00% | 97.73% / 7.216 / 0.00% |
| XGBoost | 0.01 | 100.00% / 7.818 / 0.00% | 100.00% / 8.000 / 0.00% |
| LightGBM | 0.10 | 82.95% / 5.011 / 1.14% | 90.91% / 6.227 / 0.00% |
| LightGBM | 0.05 | 92.05% / 6.261 / 0.00% | 98.86% / 7.364 / 0.00% |
| LightGBM | 0.01 | 100.00% / 7.966 / 0.00% | 100.00% / 8.000 / 0.00% |
| CatBoost | 0.10 | 87.50% / 4.670 / 0.00% | 89.77% / 5.784 / 0.00% |
| CatBoost | 0.05 | 88.64% / 5.182 / 0.00% | 92.05% / 6.625 / 0.00% |
| CatBoost | 0.01 | 100.00% / 7.614 / 0.00% | 100.00% / 8.000 / 0.00% |

**Arithmetic correction — CatBoost, Test_2, LAC:** at `α=0.01`, empirical coverage is **99.47%**, which is **0.47 percentage points above** nominal 99.00%. At `α=0.05`, empirical coverage is **92.25%**, which is **2.75 percentage points below** nominal 95.00%. At `α=0.10`, the reported LAC coverage/mean set size is 90.11% / 4.615; RAPS is 94.65% / 5.733.

Prediction sets are generally large at the strictest alpha (often approaching all eight classes), and singleton rates are almost always zero. High empirical coverage at `α=0.01` therefore often corresponds to weakly discriminative, near-full prediction sets. Partial_2026 coverage is lower across model arms; the C08 prevalence and recall pattern above coincides with this deterioration. These are descriptive finite-sample results, not a guarantee of future coverage under temporal distribution shift.

## 10. Scientific interpretation and limitations

1. The raw OOF metrics are out-of-fold for each fixed model configuration. Using the same pooled OOF labels to fit temperatures and then compare calibrated OOF scores can create optimism if those calibrated scores are used for adaptive selection. No model-family winner is selected in Phase B.
2. LightGBM's raw OOF Log Loss and Macro-F1 diverge, and its larger fitted temperature improves Validation Log Loss. This supports describing calibration weakness alongside a potentially useful ranking signal, not declaring it the best or second-best model.
3. The Partial_2026 increase in C08 prevalence (18.2%, versus 2.0% and 4.3% in Test_1 and Test_2) coincides with weak C08 recall and reduced marginal coverage. The audit records this as a distribution-shift warning and motivation for future sequential evaluation; it does not claim that marginal class prevalence alone proves the exchangeability failure mechanism.
4. Marginal Split CP and RAPS results do not establish class-conditional coverage. Mondrian remains unavailable where calibration support is insufficient.
5. The v1.2 JSON contains no ECE values. No ECE conclusion is inferred from Log Loss, Brier, or other reported metrics.

## 11. Formal Phase B closure

**PHASE B CLOSED.**

The Phase B B1–B3 technical implementation, full-pipeline validation, reconciled artifact provenance, and read-only scientific audit are accepted for this docs-only closure. This closure does **not** select a winning model or a top-two model pair. No model promotion decision is made.

### Frozen references and scope

- `main` remains `34b8f5646404aa64e5d97269b6447affdd872292`.
- `v1.0-retrospective-audit` remains `3f0ae550de04fb905252e8eaac692c8290d63edb`.
- The authorized branch is `feat/mdm-v1.1-gate-aware-primary-set-a`.
- This closure is limited to this execution-log document. No Python code, tests, workflows, feature definitions, or other documents are modified.
- No new training or model run, PR, merge, force-push, or history rewrite is part of this closure.

### Phase C — explicitly deferred and not authorized

The following work remains deferred and requires separate owner authorization:

- Nested Train-only calibrated OOF protocol for leakage-resistant top-two model selection.
- ECE instrumentation.
- SHAP feature-importance stability, only after a separately authorized model-selection decision.
- ACI and delayed-feedback evaluation under a controlled temporal protocol.
- Any Mondrian method or support-policy modification.
- Promotion of any of the 16 `DESIGN_CANDIDATE` fields or `CROSSING`.

**Authorization boundary:** Phase B docs-only closure is authorized and recorded. **Phase C is NOT AUTHORIZED.**
