# TP-Cause manuscript tables v1

**Evidence basis:** GitHub Actions diagnostics Artifact `15394815837`, JSON SHA-256 `613cc1f329b286a9f0e988f286b38b791cb536a36db9fecc6aeca1724520443d`; operational availability/leakage audit `docs/layer3_feature_availability_audit.md`. All numerical results below are transcribed from the verified artifact; no values are recomputed except display formatting.

## Table 1. CAUSE class counts, proportions, and temporal prevalence drift

Counts are followed by within-partition proportions. TVD is total-variation distance; JSD is Jensen–Shannon divergence in bits. Drift is measured against Train. `Partial_2026` is a preliminary, unpooled reporting slice (n=88), not a full-year equivalent.

| CAUSE | Train (n=985) | Validation (n=377) | Test_1 (n=247) | Test_2 (n=374) | Partial_2026 (n=88) |
|---|---:|---:|---:|---:|---:|
| C01 | 291 (29.5%) | 151 (40.1%) | 109 (44.1%) | 130 (34.8%) | 26 (29.5%) |
| C02 | 214 (21.7%) | 56 (14.9%) | 43 (17.4%) | 86 (23.0%) | 11 (12.5%) |
| C03 | 114 (11.6%) | 44 (11.7%) | 17 (6.9%) | 41 (11.0%) | 10 (11.4%) |
| C04 | 125 (12.7%) | 38 (10.1%) | 21 (8.5%) | 33 (8.8%) | 9 (10.2%) |
| C05 | 72 (7.3%) | 31 (8.2%) | 17 (6.9%) | 25 (6.7%) | 10 (11.4%) |
| C06 | 62 (6.3%) | 24 (6.4%) | 21 (8.5%) | 29 (7.8%) | 3 (3.4%) |
| C07 | 62 (6.3%) | 24 (6.4%) | 14 (5.7%) | 14 (3.7%) | 3 (3.4%) |
| C08 | 45 (4.6%) | 9 (2.4%) | 5 (2.0%) | 16 (4.3%) | 16 (18.2%) |

| Partition | n | TVD vs Train | JSD vs Train (bits) |
|---|---:|---:|---:|
| Train | 985 | 0.0000 | 0.0000 |
| Validation | 377 | 0.1166 | 0.0142 |
| Test_1 | 247 | 0.1679 | 0.0246 |
| Test_2 | 374 | 0.0794 | 0.0073 |
| Partial_2026 | 88 | 0.1767 | 0.0510 |

## Table 2. Raw READY-field missingness and signed drift versus Train

Raw blank means `None` or a string whose stripped value is empty. Rates are calculated within each partition. Signed drift is partition raw blank rate minus Train raw blank rate (percentage points). Nine of 13 READY fields have non-zero raw blanks; the total is **8,885 field-level blank cells** (not 8,885 unique incident rows).

| READY field | Train blanks / rate | Validation blanks / rate | Test_1 blanks / rate | Test_2 blanks / rate | Partial_2026 blanks / rate | Δ Validation (pp) | Δ Test_1 (pp) | Δ Test_2 (pp) | Δ Partial_2026 (pp) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| MOP_PSIG | 0 / 0.0% | 0 / 0.0% | 0 / 0.0% | 0 / 0.0% | 0 / 0.0% | +0.00 | +0.00 | +0.00 | +0.00 |
| PIR_RADIUS | 2 / 0.2% | 2 / 0.5% | 10 / 4.0% | 7 / 1.9% | 0 / 0.0% | +0.33 | +3.85 | +1.67 | -0.20 |
| OFF_WATER_DEPTH | 828 / 84.1% | 355 / 94.2% | 226 / 91.5% | 347 / 92.8% | 86 / 97.7% | +10.10 | +7.44 | +8.72 | +13.67 |
| WATER_DEPTH | 954 / 96.9% | 362 / 96.0% | 245 / 99.2% | 363 / 97.1% | 88 / 100.0% | -0.83 | +2.34 | +0.21 | +3.15 |
| ONSHORE_STATE_ABBREVIATION | 158 / 16.0% | 22 / 5.8% | 22 / 8.9% | 27 / 7.2% | 2 / 2.3% | -10.21 | -7.13 | -8.82 | -13.77 |
| OFFSHORE_STATE_ABBREVIATION | 962 / 97.7% | 375 / 99.5% | 243 / 98.4% | 374 / 100.0% | 88 / 100.0% | +1.80 | +0.72 | +2.34 | +2.34 |
| OFFSHORE_COUNTY_NAME | 964 / 97.9% | 375 / 99.5% | 243 / 98.4% | 374 / 100.0% | 88 / 100.0% | +1.60 | +0.51 | +2.13 | +2.13 |
| FEDERAL | 158 / 16.0% | 22 / 5.8% | 22 / 8.9% | 27 / 7.2% | 2 / 2.3% | -10.21 | -7.13 | -8.82 | -13.77 |
| LOCATION_TYPE | 158 / 16.0% | 22 / 5.8% | 22 / 8.9% | 27 / 7.2% | 2 / 2.3% | -10.21 | -7.13 | -8.82 | -13.77 |
| CROSSING | 158 / 16.0% | 22 / 5.8% | 22 / 8.9% | 27 / 7.2% | 2 / 2.3% | -10.21 | -7.13 | -8.82 | -13.77 |
| PIPE_FACILITY_TYPE | 0 / 0.0% | 0 / 0.0% | 0 / 0.0% | 0 / 0.0% | 0 / 0.0% | +0.00 | +0.00 | +0.00 | +0.00 |
| CLASS_LOCATION_TYPE | 0 / 0.0% | 0 / 0.0% | 0 / 0.0% | 0 / 0.0% | 0 / 0.0% | +0.00 | +0.00 | +0.00 | +0.00 |
| PRESSURE_RESTRICTION_IND | 0 / 0.0% | 0 / 0.0% | 0 / 0.0% | 0 / 0.0% | 0 / 0.0% | +0.00 | +0.00 | +0.00 | +0.00 |

Field-level totals: `CLASS_LOCATION_TYPE` 0; `CROSSING` 231; `FEDERAL` 231; `LOCATION_TYPE` 231; `MOP_PSIG` 0; `OFFSHORE_COUNTY_NAME` 2,044; `OFFSHORE_STATE_ABBREVIATION` 2,042; `OFF_WATER_DEPTH` 1,842; `ONSHORE_STATE_ABBREVIATION` 231; `PIPE_FACILITY_TYPE` 0; `PIR_RADIUS` 21; `PRESSURE_RESTRICTION_IND` 0; `WATER_DEPTH` 2,012.

| Partition | Max absolute rate drift (pp) | Mean absolute rate drift (pp) |
|---|---:|---:|
| Train | 0.00 | 0.00 |
| Validation | 10.21 | 4.27 |
| Test_1 | 7.44 | 3.34 |
| Test_2 | 8.82 | 3.87 |
| Partial_2026 | 13.77 | 5.89 |

## Table 3. Model and prior-correction sensitivity on temporal evaluation partitions

Values are point estimates with stratified percentile bootstrap 95% CIs from 500 replicates. The CI format is `[lower, upper]`. ECE is the ten-bin top-label expected calibration error; the artifact reports its point estimate but no bootstrap interval, shown as `NR` (not reported). Empirical-prior CIs are degenerate where expected because the classifier always predicts the most prevalent Train class. `Partial_2026` is unpooled and preliminary.

| Partition | Model arm | Accuracy [95% CI] | Balanced accuracy [95% CI] | Macro-F1 [95% CI] | Log-loss [95% CI] | Multiclass Brier [95% CI] | Top-label ECE (95% CI) |
|---|---|---:|---:|---:|---:|---:|---:|
| Test_1 | Empirical prior | 0.441 [[0.441, 0.441]] | 0.125 [[0.125, 0.125]] | 0.077 [[0.077, 0.077]] | 1.743 [[1.743, 1.743]] | 0.760 [[0.760, 0.760]] | 0.062 (NR) |
| Test_1 | Unweighted multinomial logistic | 0.498 [[0.472, 0.526]] | 0.169 [[0.152, 0.188]] | 0.142 [[0.121, 0.162]] | 1.544 [[1.498, 1.588]] | 0.657 [[0.632, 0.682]] | 0.113 (NR) |
| Test_1 | Class-balanced multinomial logistic | 0.368 [[0.312, 0.417]] | 0.300 [[0.249, 0.344]] | 0.237 [[0.193, 0.270]] | 1.802 [[1.701, 1.913]] | 0.779 [[0.745, 0.819]] | 0.103 (NR) |
| Test_1 | Balanced logistic + prior correction | 0.498 [[0.470, 0.524]] | 0.169 [[0.151, 0.187]] | 0.142 [[0.120, 0.159]] | 1.594 [[1.560, 1.627]] | 0.682 [[0.664, 0.702]] | 0.165 (NR) |
| Test_1 | Nonlinear tree ensemble | 0.150 [[0.117, 0.186]] | 0.197 [[0.145, 0.259]] | 0.121 [[0.092, 0.149]] | 2.059 [[2.033, 2.082]] | 0.869 [[0.862, 0.876]] | 0.026 (NR) |
| Test_2 | Empirical prior | 0.348 [[0.348, 0.348]] | 0.125 [[0.125, 0.125]] | 0.064 [[0.064, 0.064]] | 1.822 [[1.822, 1.822]] | 0.797 [[0.797, 0.797]] | 0.032 (NR) |
| Test_2 | Unweighted multinomial logistic | 0.401 [[0.382, 0.422]] | 0.155 [[0.144, 0.166]] | 0.114 [[0.100, 0.128]] | 1.642 [[1.610, 1.678]] | 0.705 [[0.686, 0.724]] | 0.177 (NR) |
| Test_2 | Class-balanced multinomial logistic | 0.364 [[0.324, 0.404]] | 0.312 [[0.271, 0.349]] | 0.251 [[0.221, 0.280]] | 1.819 [[1.744, 1.890]] | 0.784 [[0.757, 0.809]] | 0.119 (NR) |
| Test_2 | Balanced logistic + prior correction | 0.401 [[0.380, 0.420]] | 0.155 [[0.143, 0.165]] | 0.114 [[0.098, 0.127]] | 1.695 [[1.670, 1.724]] | 0.731 [[0.717, 0.747]] | 0.240 (NR) |
| Test_2 | Nonlinear tree ensemble | 0.142 [[0.112, 0.168]] | 0.176 [[0.138, 0.217]] | 0.104 [[0.078, 0.134]] | 2.043 [[2.027, 2.062]] | 0.865 [[0.861, 0.871]] | 0.045 (NR) |
| Partial_2026 | Empirical prior | 0.295 [[0.295, 0.295]] | 0.125 [[0.125, 0.125]] | 0.057 [[0.057, 0.057]] | 2.158 [[2.158, 2.158]] | 0.875 [[0.875, 0.875]] | 0.084 (NR) |
| Partial_2026 | Unweighted multinomial logistic | 0.307 [[0.295, 0.330]] | 0.136 [[0.125, 0.159]] | 0.077 [[0.057, 0.109]] | 2.053 [[2.000, 2.099]] | 0.831 [[0.803, 0.855]] | 0.189 (NR) |
| Partial_2026 | Class-balanced multinomial logistic | 0.307 [[0.227, 0.386]] | 0.246 [[0.183, 0.304]] | 0.199 [[0.146, 0.255]] | 1.923 [[1.799, 2.041]] | 0.823 [[0.780, 0.863]] | 0.071 (NR) |
| Partial_2026 | Balanced logistic + prior correction | 0.307 [[0.295, 0.330]] | 0.136 [[0.125, 0.159]] | 0.077 [[0.057, 0.112]] | 2.127 [[2.088, 2.167]] | 0.848 [[0.830, 0.864]] | 0.218 (NR) |
| Partial_2026 | Nonlinear tree ensemble | 0.136 [[0.085, 0.193]] | 0.195 [[0.115, 0.274]] | 0.118 [[0.066, 0.177]] | 2.054 [[2.023, 2.084]] | 0.869 [[0.861, 0.878]] | 0.032 (NR) |

## Table 4. LAC and APS conformal prediction-set performance

The table reports each of the five model arms separately on Test_1 and Test_2 for each alpha. Marginal coverage, mean and median set size, singleton rate and empty-set rate are empirical test-set summaries. Class-conditional highlight is the minimum and maximum class coverage (with class label and support) across the eight classes; full per-class values remain in the artifact. The alpha=0.01 calibration quantile is based on n=181 and is the maximum calibration order statistic (nominal tail resolution 1/(181+1) ≈ 0.00549); it is therefore highly sensitive to individual calibration scores. No claim of distribution-free coverage under temporal shift is made.

| Partition | Model | Method | α | Marginal coverage | Mean size | Median size | Singleton rate | Empty rate | Class-conditional range (min–max; support) |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| Test_1 | Empirical prior | LAC | 0.01 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=109) – C01 100.0% (n=109) |
| Test_1 | Empirical prior | LAC | 0.05 | 98.0% | 7.000 | 7 | 0.0% | 0.0% | C08 0.0% (n=5) – C01 100.0% (n=109) |
| Test_1 | Empirical prior | LAC | 0.1 | 98.0% | 7.000 | 7 | 0.0% | 0.0% | C08 0.0% (n=5) – C01 100.0% (n=109) |
| Test_1 | Empirical prior | APS | 0.01 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=109) – C01 100.0% (n=109) |
| Test_1 | Empirical prior | APS | 0.05 | 98.0% | 7.000 | 7 | 0.0% | 0.0% | C08 0.0% (n=5) – C01 100.0% (n=109) |
| Test_1 | Empirical prior | APS | 0.1 | 92.3% | 6.000 | 6 | 0.0% | 0.0% | C07 0.0% (n=14) – C01 100.0% (n=109) |
| Test_1 | Unweighted multinomial logistic | LAC | 0.01 | 100.0% | 7.789 | 8 | 0.0% | 0.0% | C01 100.0% (n=109) – C01 100.0% (n=109) |
| Test_1 | Unweighted multinomial logistic | LAC | 0.05 | 96.0% | 6.421 | 7 | 0.0% | 0.0% | C08 40.0% (n=5) – C01 100.0% (n=109) |
| Test_1 | Unweighted multinomial logistic | LAC | 0.1 | 91.5% | 5.648 | 6 | 0.0% | 0.0% | C08 0.0% (n=5) – C01 100.0% (n=109) |
| Test_1 | Unweighted multinomial logistic | APS | 0.01 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=109) – C01 100.0% (n=109) |
| Test_1 | Unweighted multinomial logistic | APS | 0.05 | 98.8% | 7.291 | 7 | 0.0% | 0.0% | C08 40.0% (n=5) – C01 100.0% (n=109) |
| Test_1 | Unweighted multinomial logistic | APS | 0.1 | 97.6% | 6.680 | 7 | 0.0% | 0.0% | C08 0.0% (n=5) – C01 100.0% (n=109) |
| Test_1 | Class-balanced multinomial logistic | LAC | 0.01 | 100.0% | 7.968 | 8 | 0.0% | 0.0% | C01 100.0% (n=109) – C01 100.0% (n=109) |
| Test_1 | Class-balanced multinomial logistic | LAC | 0.05 | 97.2% | 7.279 | 8 | 4.9% | 0.0% | C02 90.7% (n=43) – C03 100.0% (n=17) |
| Test_1 | Class-balanced multinomial logistic | LAC | 0.1 | 93.1% | 6.680 | 7 | 7.7% | 0.0% | C02 76.7% (n=43) – C04 100.0% (n=21) |
| Test_1 | Class-balanced multinomial logistic | APS | 0.01 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=109) – C01 100.0% (n=109) |
| Test_1 | Class-balanced multinomial logistic | APS | 0.05 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=109) – C01 100.0% (n=109) |
| Test_1 | Class-balanced multinomial logistic | APS | 0.1 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=109) – C01 100.0% (n=109) |
| Test_1 | Balanced logistic + prior correction | LAC | 0.01 | 99.6% | 7.623 | 8 | 0.0% | 0.0% | C08 80.0% (n=5) – C01 100.0% (n=109) |
| Test_1 | Balanced logistic + prior correction | LAC | 0.05 | 97.2% | 6.437 | 7 | 0.0% | 0.0% | C08 0.0% (n=5) – C01 100.0% (n=109) |
| Test_1 | Balanced logistic + prior correction | LAC | 0.1 | 88.3% | 5.121 | 5 | 0.0% | 0.0% | C08 0.0% (n=5) – C01 100.0% (n=109) |
| Test_1 | Balanced logistic + prior correction | APS | 0.01 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=109) – C01 100.0% (n=109) |
| Test_1 | Balanced logistic + prior correction | APS | 0.05 | 98.4% | 7.138 | 7 | 0.0% | 0.0% | C08 20.0% (n=5) – C01 100.0% (n=109) |
| Test_1 | Balanced logistic + prior correction | APS | 0.1 | 98.0% | 6.656 | 7 | 0.0% | 0.0% | C08 0.0% (n=5) – C01 100.0% (n=109) |
| Test_1 | Nonlinear tree ensemble | LAC | 0.01 | 100.0% | 7.996 | 8 | 0.0% | 0.0% | C01 100.0% (n=109) – C01 100.0% (n=109) |
| Test_1 | Nonlinear tree ensemble | LAC | 0.05 | 96.4% | 7.559 | 8 | 0.0% | 0.0% | C03 76.5% (n=17) – C01 100.0% (n=109) |
| Test_1 | Nonlinear tree ensemble | LAC | 0.1 | 93.5% | 7.020 | 8 | 0.0% | 0.0% | C03 70.6% (n=17) – C01 100.0% (n=109) |
| Test_1 | Nonlinear tree ensemble | APS | 0.01 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=109) – C01 100.0% (n=109) |
| Test_1 | Nonlinear tree ensemble | APS | 0.05 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=109) – C01 100.0% (n=109) |
| Test_1 | Nonlinear tree ensemble | APS | 0.1 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=109) – C01 100.0% (n=109) |
| Test_2 | Empirical prior | LAC | 0.01 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=130) – C01 100.0% (n=130) |
| Test_2 | Empirical prior | LAC | 0.05 | 95.7% | 7.000 | 7 | 0.0% | 0.0% | C08 0.0% (n=16) – C01 100.0% (n=130) |
| Test_2 | Empirical prior | LAC | 0.1 | 95.7% | 7.000 | 7 | 0.0% | 0.0% | C08 0.0% (n=16) – C01 100.0% (n=130) |
| Test_2 | Empirical prior | APS | 0.01 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=130) – C01 100.0% (n=130) |
| Test_2 | Empirical prior | APS | 0.05 | 95.7% | 7.000 | 7 | 0.0% | 0.0% | C08 0.0% (n=16) – C01 100.0% (n=130) |
| Test_2 | Empirical prior | APS | 0.1 | 92.0% | 6.000 | 6 | 0.0% | 0.0% | C07 0.0% (n=14) – C01 100.0% (n=130) |
| Test_2 | Unweighted multinomial logistic | LAC | 0.01 | 98.9% | 7.786 | 8 | 0.0% | 0.0% | C08 75.0% (n=16) – C01 100.0% (n=130) |
| Test_2 | Unweighted multinomial logistic | LAC | 0.05 | 96.5% | 6.527 | 7 | 0.0% | 0.0% | C08 31.2% (n=16) – C01 100.0% (n=130) |
| Test_2 | Unweighted multinomial logistic | LAC | 0.1 | 93.3% | 5.767 | 6 | 0.0% | 0.0% | C08 12.5% (n=16) – C01 100.0% (n=130) |
| Test_2 | Unweighted multinomial logistic | APS | 0.01 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=130) – C01 100.0% (n=130) |
| Test_2 | Unweighted multinomial logistic | APS | 0.05 | 97.3% | 7.332 | 7 | 0.0% | 0.0% | C08 37.5% (n=16) – C01 100.0% (n=130) |
| Test_2 | Unweighted multinomial logistic | APS | 0.1 | 95.7% | 6.706 | 7 | 0.0% | 0.0% | C08 0.0% (n=16) – C01 100.0% (n=130) |
| Test_2 | Class-balanced multinomial logistic | LAC | 0.01 | 100.0% | 7.981 | 8 | 0.0% | 0.0% | C01 100.0% (n=130) – C01 100.0% (n=130) |
| Test_2 | Class-balanced multinomial logistic | LAC | 0.05 | 97.3% | 7.340 | 8 | 7.0% | 0.0% | C08 75.0% (n=16) – C04 100.0% (n=33) |
| Test_2 | Class-balanced multinomial logistic | LAC | 0.1 | 94.9% | 6.925 | 7 | 7.2% | 0.0% | C08 75.0% (n=16) – C04 100.0% (n=33) |
| Test_2 | Class-balanced multinomial logistic | APS | 0.01 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=130) – C01 100.0% (n=130) |
| Test_2 | Class-balanced multinomial logistic | APS | 0.05 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=130) – C01 100.0% (n=130) |
| Test_2 | Class-balanced multinomial logistic | APS | 0.1 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=130) – C01 100.0% (n=130) |
| Test_2 | Balanced logistic + prior correction | LAC | 0.01 | 98.4% | 7.714 | 8 | 0.0% | 0.0% | C08 62.5% (n=16) – C01 100.0% (n=130) |
| Test_2 | Balanced logistic + prior correction | LAC | 0.05 | 95.2% | 6.447 | 7 | 0.0% | 0.0% | C08 0.0% (n=16) – C01 100.0% (n=130) |
| Test_2 | Balanced logistic + prior correction | LAC | 0.1 | 90.1% | 5.075 | 5 | 0.0% | 0.0% | C08 0.0% (n=16) – C01 100.0% (n=130) |
| Test_2 | Balanced logistic + prior correction | APS | 0.01 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=130) – C01 100.0% (n=130) |
| Test_2 | Balanced logistic + prior correction | APS | 0.05 | 96.5% | 7.254 | 7 | 0.0% | 0.0% | C08 18.8% (n=16) – C01 100.0% (n=130) |
| Test_2 | Balanced logistic + prior correction | APS | 0.1 | 95.7% | 6.650 | 7 | 0.0% | 0.0% | C08 0.0% (n=16) – C01 100.0% (n=130) |
| Test_2 | Nonlinear tree ensemble | LAC | 0.01 | 100.0% | 7.989 | 8 | 0.0% | 0.0% | C01 100.0% (n=130) – C01 100.0% (n=130) |
| Test_2 | Nonlinear tree ensemble | LAC | 0.05 | 99.7% | 7.773 | 8 | 0.0% | 0.0% | C02 98.8% (n=86) – C01 100.0% (n=130) |
| Test_2 | Nonlinear tree ensemble | LAC | 0.1 | 95.7% | 7.131 | 8 | 0.0% | 0.0% | C02 90.7% (n=86) – C05 100.0% (n=25) |
| Test_2 | Nonlinear tree ensemble | APS | 0.01 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=130) – C01 100.0% (n=130) |
| Test_2 | Nonlinear tree ensemble | APS | 0.05 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=130) – C01 100.0% (n=130) |
| Test_2 | Nonlinear tree ensemble | APS | 0.1 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=130) – C01 100.0% (n=130) |
| Partial_2026 | Empirical prior | LAC | 0.01 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=26) – C01 100.0% (n=26) |
| Partial_2026 | Empirical prior | LAC | 0.05 | 81.8% | 7.000 | 7 | 0.0% | 0.0% | C08 0.0% (n=16) – C01 100.0% (n=26) |
| Partial_2026 | Empirical prior | LAC | 0.1 | 81.8% | 7.000 | 7 | 0.0% | 0.0% | C08 0.0% (n=16) – C01 100.0% (n=26) |
| Partial_2026 | Empirical prior | APS | 0.01 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=26) – C01 100.0% (n=26) |
| Partial_2026 | Empirical prior | APS | 0.05 | 81.8% | 7.000 | 7 | 0.0% | 0.0% | C08 0.0% (n=16) – C01 100.0% (n=26) |
| Partial_2026 | Empirical prior | APS | 0.1 | 78.4% | 6.000 | 6 | 0.0% | 0.0% | C07 0.0% (n=3) – C01 100.0% (n=26) |
| Partial_2026 | Unweighted multinomial logistic | LAC | 0.01 | 98.9% | 7.977 | 8 | 0.0% | 0.0% | C08 93.8% (n=16) – C01 100.0% (n=26) |
| Partial_2026 | Unweighted multinomial logistic | LAC | 0.05 | 87.5% | 6.773 | 7 | 0.0% | 0.0% | C08 31.2% (n=16) – C01 100.0% (n=26) |
| Partial_2026 | Unweighted multinomial logistic | LAC | 0.1 | 76.1% | 5.977 | 6 | 0.0% | 0.0% | C06 0.0% (n=3) – C01 100.0% (n=26) |
| Partial_2026 | Unweighted multinomial logistic | APS | 0.01 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=26) – C01 100.0% (n=26) |
| Partial_2026 | Unweighted multinomial logistic | APS | 0.05 | 90.9% | 7.352 | 7 | 0.0% | 0.0% | C08 50.0% (n=16) – C01 100.0% (n=26) |
| Partial_2026 | Unweighted multinomial logistic | APS | 0.1 | 81.8% | 6.864 | 7 | 0.0% | 0.0% | C08 0.0% (n=16) – C01 100.0% (n=26) |
| Partial_2026 | Class-balanced multinomial logistic | LAC | 0.01 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=26) – C01 100.0% (n=26) |
| Partial_2026 | Class-balanced multinomial logistic | LAC | 0.05 | 97.7% | 7.750 | 8 | 2.3% | 0.0% | C02 90.9% (n=11) – C01 100.0% (n=26) |
| Partial_2026 | Class-balanced multinomial logistic | LAC | 0.1 | 94.3% | 7.352 | 8 | 2.3% | 0.0% | C02 63.6% (n=11) – C01 100.0% (n=26) |
| Partial_2026 | Class-balanced multinomial logistic | APS | 0.01 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=26) – C01 100.0% (n=26) |
| Partial_2026 | Class-balanced multinomial logistic | APS | 0.05 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=26) – C01 100.0% (n=26) |
| Partial_2026 | Class-balanced multinomial logistic | APS | 0.1 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=26) – C01 100.0% (n=26) |
| Partial_2026 | Balanced logistic + prior correction | LAC | 0.01 | 96.6% | 7.795 | 8 | 0.0% | 0.0% | C08 81.2% (n=16) – C01 100.0% (n=26) |
| Partial_2026 | Balanced logistic + prior correction | LAC | 0.05 | 83.0% | 6.693 | 7 | 0.0% | 0.0% | C08 6.2% (n=16) – C01 100.0% (n=26) |
| Partial_2026 | Balanced logistic + prior correction | LAC | 0.1 | 76.1% | 5.239 | 5 | 0.0% | 0.0% | C06 0.0% (n=3) – C01 100.0% (n=26) |
| Partial_2026 | Balanced logistic + prior correction | APS | 0.01 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=26) – C01 100.0% (n=26) |
| Partial_2026 | Balanced logistic + prior correction | APS | 0.05 | 88.6% | 7.227 | 7 | 0.0% | 0.0% | C08 37.5% (n=16) – C01 100.0% (n=26) |
| Partial_2026 | Balanced logistic + prior correction | APS | 0.1 | 84.1% | 6.807 | 7 | 0.0% | 0.0% | C08 12.5% (n=16) – C01 100.0% (n=26) |
| Partial_2026 | Nonlinear tree ensemble | LAC | 0.01 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=26) – C01 100.0% (n=26) |
| Partial_2026 | Nonlinear tree ensemble | LAC | 0.05 | 97.7% | 7.591 | 8 | 0.0% | 0.0% | C03 90.0% (n=10) – C01 100.0% (n=26) |
| Partial_2026 | Nonlinear tree ensemble | LAC | 0.1 | 95.5% | 7.068 | 8 | 0.0% | 0.0% | C02 72.7% (n=11) – C01 100.0% (n=26) |
| Partial_2026 | Nonlinear tree ensemble | APS | 0.01 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=26) – C01 100.0% (n=26) |
| Partial_2026 | Nonlinear tree ensemble | APS | 0.05 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=26) – C01 100.0% (n=26) |
| Partial_2026 | Nonlinear tree ensemble | APS | 0.1 | 100.0% | 8.000 | 8 | 0.0% | 0.0% | C01 100.0% (n=26) – C01 100.0% (n=26) |

**Interpretation note.** Near-100% coverage is not evidence of useful selective prediction when the prediction sets contain nearly all eight classes. APS frequently returns all eight labels; singleton rates are often zero. `Partial_2026` results should be treated as preliminary and are not pooled with either test partition. Empirical under-coverage is visible at nominal α=.05 and α=.10 for several arms (for example, balanced-logistic prior-corrected LAC coverage is 82.95% and 76.14%, respectively; corresponding APS coverage is 88.64% and 84.09%). These are descriptive estimates from n=88, not stable guarantees.

## Table 5. Calibration and 20-salt Validation split sensitivity

Primary temperature estimates and percentile bootstrap CIs use the 196-row probability-calibration slice. The 20-salt analysis reassigns the 377 Validation rows into disjoint probability- and conformal-calibration subsets; the following summaries report mean, SD, minimum and maximum across the 20 deterministic salts.

### Table 5A. Primary fitted temperature

| Model arm | Fitted T | Bootstrap 95% CI |
|---|---:|---:|
| Empirical prior | 0.70 | [0.60, 0.90] |
| Unweighted multinomial logistic | 0.60 | [0.50, 0.70] |
| Class-balanced multinomial logistic | 0.20 | [0.15, 0.25] |
| Balanced logistic + prior correction | 0.60 | [0.50, 0.70] |
| Nonlinear tree ensemble | 0.25 | [0.15, 0.60] |

### Table 5B. Twenty-salt temperature and conformal-quantile sensitivity

Each cell is mean ± SD [min, max]. Quantiles are calibration-score thresholds; they are not coverage estimates.

| Model arm | T | LAC q .01 | LAC q .05 | LAC q .10 | APS q .01 | APS q .05 | APS q .10 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Empirical prior | 0.830 ± 0.071 [0.700, 0.900] | 0.964 ± 0.005 [0.960, 0.973] | 0.948 ± 0.005 [0.943, 0.958] | 0.948 ± 0.005 [0.943, 0.958] | 1.000 ± 0.000 [1.000, 1.000] | 0.964 ± 0.005 [0.960, 0.973] | 0.929 ± 0.030 [0.903, 0.973] |
| Unweighted multinomial logistic | 0.690 ± 0.054 [0.600, 0.800] | 0.974 ± 0.006 [0.961, 0.983] | 0.960 ± 0.006 [0.951, 0.973] | 0.952 ± 0.006 [0.941, 0.965] | 1.000 ± 0.000 [1.000, 1.000] | 0.969 ± 0.007 [0.957, 0.981] | 0.930 ± 0.013 [0.907, 0.955] |
| Class-balanced multinomial logistic | 0.247 ± 0.040 [0.200, 0.350] | 0.987 ± 0.012 [0.951, 0.998] | 0.963 ± 0.014 [0.926, 0.981] | 0.938 ± 0.014 [0.904, 0.965] | 1.000 ± 0.000 [1.000, 1.000] | 1.000 ± 0.000 [1.000, 1.000] | 0.975 ± 0.033 [0.883, 1.000] |
| Balanced logistic + prior correction | 0.710 ± 0.062 [0.600, 0.800] | 0.975 ± 0.005 [0.966, 0.983] | 0.962 ± 0.008 [0.949, 0.976] | 0.951 ± 0.006 [0.940, 0.964] | 1.000 ± 0.000 [1.000, 1.000] | 0.973 ± 0.007 [0.958, 0.983] | 0.938 ± 0.011 [0.921, 0.958] |
| Nonlinear tree ensemble | 0.270 ± 0.073 [0.150, 0.450] | 0.923 ± 0.012 [0.897, 0.949] | 0.911 ± 0.010 [0.893, 0.935] | 0.901 ± 0.008 [0.888, 0.925] | 1.000 ± 0.000 [1.000, 1.000] | 1.000 ± 0.000 [1.000, 1.000] | 0.929 ± 0.033 [0.888, 1.000] |

### Table 5C. Twenty-salt test coverage and mean set-size sensitivity

Each cell is mean ± SD [min, max] across the 20 salts. Entries are coverage / mean set size.

| Model arm | Test partition | Method | α=.01 coverage / size | α=.05 coverage / size | α=.10 coverage / size |
|---|---|---|---:|---:|---:|
| Empirical prior | Test_1 | LAC | 1.000 ± 0.000 [1.000, 1.000] / 8.000 ± 0.000 [8.000, 8.000] | 0.980 ± 0.000 [0.980, 0.980] / 7.000 ± 0.000 [7.000, 7.000] | 0.980 ± 0.000 [0.980, 0.980] / 7.000 ± 0.000 [7.000, 7.000] |
| Empirical prior | Test_1 | APS | 1.000 ± 0.000 [1.000, 1.000] / 8.000 ± 0.000 [8.000, 8.000] | 0.980 ± 0.000 [0.980, 0.980] / 7.000 ± 0.000 [7.000, 7.000] | 0.943 ± 0.027 [0.923, 0.980] / 6.350 ± 0.477 [6.000, 7.000] |
| Empirical prior | Test_2 | LAC | 1.000 ± 0.000 [1.000, 1.000] / 8.000 ± 0.000 [8.000, 8.000] | 0.957 ± 0.000 [0.957, 0.957] / 7.000 ± 0.000 [7.000, 7.000] | 0.957 ± 0.000 [0.957, 0.957] / 7.000 ± 0.000 [7.000, 7.000] |
| Empirical prior | Test_2 | APS | 1.000 ± 0.000 [1.000, 1.000] / 8.000 ± 0.000 [8.000, 8.000] | 0.957 ± 0.000 [0.957, 0.957] / 7.000 ± 0.000 [7.000, 7.000] | 0.933 ± 0.018 [0.920, 0.957] / 6.350 ± 0.477 [6.000, 7.000] |
| Unweighted multinomial logistic | Test_1 | LAC | 0.999 ± 0.004 [0.984, 1.000] / 7.707 ± 0.201 [7.065, 7.834] | 0.953 ± 0.015 [0.919, 0.976] / 6.181 ± 0.275 [5.696, 6.713] | 0.881 ± 0.025 [0.846, 0.915] / 5.197 ± 0.289 [4.721, 5.672] |
| Unweighted multinomial logistic | Test_1 | APS | 1.000 ± 0.000 [1.000, 1.000] / 8.000 ± 0.000 [8.000, 8.000] | 0.994 ± 0.005 [0.988, 1.000] / 7.514 ± 0.258 [7.061, 7.935] | 0.966 ± 0.006 [0.951, 0.976] / 6.516 ± 0.152 [6.174, 6.769] |
| Unweighted multinomial logistic | Test_2 | LAC | 0.988 ± 0.004 [0.979, 0.989] / 7.732 ± 0.182 [7.142, 7.853] | 0.955 ± 0.009 [0.936, 0.971] / 6.241 ± 0.263 [5.810, 6.778] | 0.895 ± 0.026 [0.848, 0.933] / 5.225 ± 0.351 [4.676, 5.781] |
| Unweighted multinomial logistic | Test_2 | APS | 1.000 ± 0.000 [1.000, 1.000] / 8.000 ± 0.000 [8.000, 8.000] | 0.980 ± 0.008 [0.963, 1.000] / 7.554 ± 0.256 [7.061, 7.925] | 0.954 ± 0.003 [0.947, 0.957] / 6.542 ± 0.149 [6.198, 6.791] |
| Class-balanced multinomial logistic | Test_1 | LAC | 0.998 ± 0.005 [0.980, 1.000] / 7.845 ± 0.124 [7.498, 7.968] | 0.959 ± 0.015 [0.923, 0.972] / 7.059 ± 0.247 [6.429, 7.320] | 0.894 ± 0.019 [0.838, 0.935] / 6.078 ± 0.288 [5.211, 6.721] |
| Class-balanced multinomial logistic | Test_1 | APS | 1.000 ± 0.000 [1.000, 1.000] / 8.000 ± 0.000 [8.000, 8.000] | 1.000 ± 0.000 [1.000, 1.000] / 8.000 ± 0.000 [8.000, 8.000] | 0.985 ± 0.025 [0.927, 1.000] / 7.664 ± 0.438 [6.688, 8.000] |
| Class-balanced multinomial logistic | Test_2 | LAC | 0.999 ± 0.003 [0.987, 1.000] / 7.857 ± 0.126 [7.559, 7.981] | 0.962 ± 0.015 [0.925, 0.981] / 7.196 ± 0.199 [6.626, 7.366] | 0.905 ± 0.020 [0.853, 0.949] / 6.306 ± 0.295 [5.460, 6.981] |
| Class-balanced multinomial logistic | Test_2 | APS | 1.000 ± 0.000 [1.000, 1.000] / 8.000 ± 0.000 [8.000, 8.000] | 1.000 ± 0.000 [1.000, 1.000] / 8.000 ± 0.000 [8.000, 8.000] | 0.981 ± 0.034 [0.888, 1.000] / 7.705 ± 0.409 [6.738, 8.000] |
| Balanced logistic + prior correction | Test_1 | LAC | 0.992 ± 0.004 [0.984, 0.996] / 7.518 ± 0.170 [7.138, 7.644] | 0.956 ± 0.012 [0.939, 0.976] / 6.169 ± 0.300 [5.729, 6.676] | 0.900 ± 0.015 [0.870, 0.923] / 5.236 ± 0.154 [4.960, 5.538] |
| Balanced logistic + prior correction | Test_1 | APS | 1.000 ± 0.000 [1.000, 1.000] / 8.000 ± 0.000 [8.000, 8.000] | 0.991 ± 0.005 [0.980, 0.996] / 7.557 ± 0.248 [6.955, 7.846] | 0.975 ± 0.004 [0.968, 0.980] / 6.602 ± 0.120 [6.251, 6.753] |
| Balanced logistic + prior correction | Test_2 | LAC | 0.982 ± 0.006 [0.968, 0.984] / 7.596 ± 0.147 [7.275, 7.714] | 0.946 ± 0.008 [0.933, 0.957] / 6.201 ± 0.328 [5.695, 6.773] | 0.904 ± 0.014 [0.880, 0.930] / 5.179 ± 0.166 [4.893, 5.505] |
| Balanced logistic + prior correction | Test_2 | APS | 1.000 ± 0.000 [1.000, 1.000] / 8.000 ± 0.000 [8.000, 8.000] | 0.980 ± 0.009 [0.957, 0.989] / 7.634 ± 0.257 [6.955, 7.893] | 0.956 ± 0.002 [0.947, 0.957] / 6.629 ± 0.117 [6.289, 6.762] |
| Nonlinear tree ensemble | Test_1 | LAC | 0.997 ± 0.007 [0.972, 1.000] / 7.956 ± 0.061 [7.733, 7.996] | 0.964 ± 0.004 [0.951, 0.972] / 7.544 ± 0.123 [7.340, 7.781] | 0.914 ± 0.019 [0.891, 0.947] / 6.775 ± 0.228 [6.555, 7.312] |
| Nonlinear tree ensemble | Test_1 | APS | 1.000 ± 0.000 [1.000, 1.000] / 8.000 ± 0.000 [8.000, 8.000] | 1.000 ± 0.000 [1.000, 1.000] / 8.000 ± 0.000 [8.000, 8.000] | 0.987 ± 0.017 [0.931, 1.000] / 7.831 ± 0.210 [7.166, 8.000] |
| Nonlinear tree ensemble | Test_2 | LAC | 1.000 ± 0.001 [0.997, 1.000] / 7.968 ± 0.028 [7.872, 7.992] | 0.995 ± 0.004 [0.979, 0.997] / 7.758 ± 0.084 [7.578, 7.904] | 0.929 ± 0.020 [0.912, 0.973] / 6.901 ± 0.235 [6.698, 7.548] |
| Nonlinear tree ensemble | Test_2 | APS | 1.000 ± 0.000 [1.000, 1.000] / 8.000 ± 0.000 [8.000, 8.000] | 1.000 ± 0.000 [1.000, 1.000] / 8.000 ± 0.000 [8.000, 8.000] | 0.993 ± 0.015 [0.944, 1.000] / 7.876 ± 0.210 [7.171, 8.000] |

## Table 6 (Supplementary). Operational feature availability and leakage boundary

Prediction time is defined as initial incident notification, before investigation. The feature-availability audit states that no timestamped operator-system extract or original-notification snapshot currently proves field-by-field availability. Thus, these are pre-event/operational availability hypotheses, not certified initial-notification inputs.

| READY field | Audit classification | Key limitation / evidence needed |
|---|---|---|
| `MOP_PSIG` | Pre-event asset/operating attribute | Verify effective-dated segment join, units, pressure restriction and historical corrections. |
| `PIR_RADIUS` | Pre-event engineering/asset attribute (assumption) | Explicit assumption; resolve documented 2010 / 20110008 inconsistency; NOT_FLAMMABLE_IND excluded. |
| `OFF_WATER_DEPTH` | Unverified environmental attribute | Require dated chart/survey or notification record; may be entered after event. |
| `WATER_DEPTH` | Unverified environmental attribute | May be estimated post-event; preserve literal UNKNOWN separately from blank. |
| `ONSHORE_STATE_ABBREVIATION` | Pre-event geographic attribute | Verify location precision and onshore/offshore logic; validator not fully approved. |
| `OFFSHORE_STATE_ABBREVIATION` | Pre-event geographic attribute | Verify dated jurisdiction boundary and blank semantics. |
| `OFFSHORE_COUNTY_NAME` | Pre-event geographic attribute | Free-text variants; timestamp any geospatial lookup. |
| `FEDERAL` | Pre-event land/jurisdiction attribute | Require dated land-status source and sufficiently precise location. |
| `LOCATION_TYPE` | Pre-event property/ROW relationship; availability unverified | Require evidence same classification was retrievable at notification. |
| `CROSSING` | Pre-event spatial relationship / event-location descriptor | Require notification-time GIS join and documented crossing-layer version. |
| `PIPE_FACILITY_TYPE` | Pre-event regulatory/asset classification | Confirm classification effective on incident date. |
| `CLASS_LOCATION_TYPE` | Pre-event regulatory/asset classification (time-varying) | Use incident-date value, not later reassessment/current value. |
| `PRESSURE_RESTRICTION_IND` | Pre-event operating status; semantics/timing unverified | Obtain source-field definition and effective interval; may be assigned post-event. |

Leakage exclusion summary from the audit: 16 candidate-only fields, 4 blocked fields and 10 conditional fields remain excluded from the 13-field primary view. The E7/E8 group (eight children plus two parent indicators) remains conditional; `LENGTH_SEGMENT_ISOLATED` also remains excluded. Hard exclusions include `CAUSE`, `CAUSE_DETAILS`, `ROOT_CAUSE_CATEGORY`, `ROOT_CAUSE_TYPE`, Part J, Set B incident-stage variables, Set C/post-event outcomes, identifiers/administrative/report-date fields, narratives/free text, and prefix-/field-level target-derived proxies. The 99-dimensional feature matrix comprises the 13 READY fields and deterministic blank indicators plus the existing encoded representation; it does not authorize any additional source field.

Operational gate: obtain timestamped original-notification payloads or contemporaneous operator-system snapshots; establish source system, join key, effective time, first-available timestamp, revision history and notification-time missingness for each field; then repeat temporal evaluation using only demonstrably available values. Until then, do not claim operational deployment readiness.

## Reproducibility and interpretation notes

- Artifact ID: `15394815837`; JSON SHA-256: `613cc1f329b286a9f0e988f286b38b791cb536a36db9fecc6aeca1724520443d`.
- Artifact status: `DIAGNOSTICS_PENDING_SCIENTIFIC_REVIEW`; successful computation is not model acceptance.
- Train-only fit; disjoint Validation probability-calibration (n=196) and conformal-calibration (n=181); Test_1 and Test_2 are frozen evaluations; Partial_2026 is unpooled and preliminary.
- Top-label ECE is reported from ten reliability bins; bootstrap uncertainty for ECE is not included in this artifact.
- MC7/SHAP is descoped from manuscript v1 and future work only (Governance Section 65).