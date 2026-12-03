# Phase B — B3 execution log

**Status:** MODEL UPGRADE IMPLEMENTED AND FULL-PIPELINE VALIDATED  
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

## 7. Corrected-revision full-pipeline rerun

Run `47170982333`, checked out at `4d745b1c0244c93782b654f322d115dfbc4827ae`, completed with **SUCCESS**.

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
