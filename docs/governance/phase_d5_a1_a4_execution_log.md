# Phase D5 — A0–A4 Feature Ablation Execution Log

**Disposition:** D5 execution PASS; independent artifact and numerical audit PASS within the checks listed below.  
**Execution date:** 2026-12-12  
**Repository:** `sadtor/TP-Cause` (remains public)  
**Execution branch:** `feat/phase-d5-a1-a4-ablation`  
**Workflow run:** [48993588197](https://github.com/sadtor/TP-Cause/actions/runs/48993588197)  
**Artifact:** `16624707733` — `tp-cause-phase-d5-a0-a4-48993588197`

## 1. Execution provenance and artifact integrity

- Artifact ZIP SHA-256: `9383c1523151c1c5cee72ffd2e7bd36d23612e5a5d53226146c3056c6096df00`
- Result JSON SHA-256: `88d19309cf647d6fb3c99d1f6ecc996e3e0c146a4734ba6f4c67cb330c7674a5`
- Run manifest SHA-256: `4fa10238a984b21a817b0fd26d94fa6395a1aa78d31ce123e2fa0f882fc132dc`
- Artifact contains exactly two expected files: `layer3_d5_a0_a4_feature_ablation.json` and `run_manifest.json`.
- ZIP integrity: PASS.
- Workflow source commit: `a70ad3d1f84fc1c1bb4cb8957959230741e74b16`.
- Branch head after the documentation-only protocol/log commits: `1edb35e0772f394ba307eaff308016c29c2e082e`.
- Pinned C2, C3 and accepted D1/A0 artifact hashes and manifest provenance passed in the workflow.
- Raw PHMSA archive was not downloaded; raw `REPORT_NUMBER` values and timestamps were not persisted.

## 2. Execution scope

All five arms were executed for both locked unweighted models, CatBoost and Random Forest:

| Arm | Removed predictors | Encoded features |
|---|---|---:|
| A0 | None | 75 |
| A1 | `PIR_RADIUS` | 74 |
| A2 | `OFF_WATER_DEPTH` | 74 |
| A3 | `WATER_DEPTH` | 74 |
| A4 | All three above | 72 |

Each arm/model generated 513 Train-only OOF predictions using the locked four-fold expanding-window schedule and its own temperature from the 22-point grid. Final encoders/models were fitted on Train only. Marginal conformal thresholds were fitted only on Validation-Conformal-181. Test_1, Test_2 and Partial_2026 were not used for fitting or calibration.

| Arm | CatBoost T | Random Forest T |
|---|---:|---:|
| A0 | 1.00 | 0.90 |
| A1 | 1.00 | 1.00 |
| A2 | 1.00 | 0.90 |
| A3 | 1.00 | 0.90 |
| A4 | 1.10 | 1.00 |

A0 temperatures exactly reproduce the accepted D1 values.

## 3. Independent audit

The downloaded artifact was independently inspected and recalculated outside the workflow:

- ZIP SHA-256 matched the GitHub artifact digest; ZIP integrity passed.
- The result JSON and manifest hashes matched the manifest and artifact contents.
- All 1,086 D1/A0 row keys matched the D5 row universe exactly; no duplicate or missing key.
- Partition counts matched: Validation-Probability-196 = 196; Validation-Conformal-181 = 181; Test_1 = 247; Test_2 = 374; Partial_2026 = 88.
- True labels and partition assignments matched D1/A0 for every row.
- A0 maximum absolute probability delta against accepted D1/A0 was exactly 0.0 for both models.
- All 50 arm/model/partition classification-metric blocks were independently recomputed and matched.
- All 160 conformal threshold, prediction-set, coverage, set-size, singleton and empty-set checks were independently recomputed and matched.
- All 48 paired-bootstrap comparisons (LogLoss and Brier; four ablations; two models; three evaluation periods) were independently recomputed and matched.
- Output contains no raw `REPORT_NUMBER` field or value.

## 4. Primary results — Test_2 (2023–2025)

LogLoss is the primary metric. The paired difference is arm minus A0; positive values indicate worse LogLoss after removing the feature(s). Intervals are unadjusted paired percentile-bootstrap 95% intervals (10,000 resamples, seed 42).

| Arm | CatBoost Δ LogLoss (95% CI) | Random Forest Δ LogLoss (95% CI) |
|---|---:|---:|
| A1 — omit PIR_RADIUS | +0.0293 [−0.0005, +0.0589] | +0.0253 [−0.0015, +0.0524] |
| A2 — omit OFF_WATER_DEPTH | +0.0096 [−0.0001, +0.0195] | −0.0107 [−0.0250, +0.0024] |
| A3 — omit WATER_DEPTH | +0.0124 [+0.0029, +0.0224] | +0.0014 [−0.0109, +0.0140] |
| A4 — omit all three | +0.0416 [+0.0108, +0.0717] | +0.0209 [−0.0126, +0.0541] |

Paired Brier differences on Test_2:

| Arm | CatBoost Δ Brier (95% CI) | Random Forest Δ Brier (95% CI) |
|---|---:|---:|
| A1 | +0.0076 [−0.0038, +0.0192] | +0.0142 [+0.0037, +0.0250] |
| A2 | +0.0040 [−0.0004, +0.0085] | +0.0005 [−0.0028, +0.0037] |
| A3 | +0.0052 [+0.0014, +0.0092] | +0.0011 [−0.0021, +0.0044] |
| A4 | +0.0127 [+0.0007, +0.0252] | +0.0142 [+0.0033, +0.0253] |

### Interpretation

- **PIR_RADIUS:** removal effects are temporally inconsistent. CatBoost LogLoss improves on Test_1 but worsens on Test_2; the Test_2 intervals include zero. Random Forest Test_2 LogLoss also worsens directionally, but its interval includes zero. Brier deterioration for Random Forest on Test_2 is clearer, but remains one of multiple unadjusted comparisons.
- **OFF_WATER_DEPTH:** no consistent degradation across models or periods is demonstrated by the primary metric. The observed effects are small and intervals include zero.
- **WATER_DEPTH:** removal produces a modest CatBoost Test_2 LogLoss and Brier deterioration with unadjusted intervals excluding zero; Random Forest does not show the same clear LogLoss effect. This is model-specific evidence, not proof of causal or operational relevance.
- **Combined removal (A4):** the largest Test_2 deterioration occurs for CatBoost LogLoss; Brier worsens for both models. Test_1 and Partial_2026 effects are less consistent. This suggests joint predictive information in the three fields for some model/period combinations, but not a stable benefit across all periods and models.

No ablation arm is declared a universally superior feature set. No model or feature promotion decision is made.

## 5. Test_1 and Partial_2026

All Test_1 paired LogLoss intervals include zero. All Partial_2026 paired LogLoss intervals also include zero and are wide, consistent with the smaller sample (n=88). Partial_2026 remains a separate descriptive period and is not pooled with Test_1 or Test_2.

## 6. Conformal results

At alpha 0.05, across all arms/models and Test_1, Test_2 and Partial_2026:

- RAPS empirical coverage ranges from 92.05% to 98.86%; mean set size ranges from 6.26 to 6.92 of 8 classes.
- LAC empirical coverage ranges from 87.50% to 97.17%; mean set size ranges from 4.99 to 6.08 of 8 classes.
- RAPS singleton and empty-set rates are zero in all these evaluations. LAC singleton rates are also zero except for a very small nonzero rate in one evaluation.

The sets remain broad and do not provide a high-resolution single-cause decision. Empirical marginal coverage is not class-conditional and is not a guarantee under temporal shift.

## 7. Limitations and interpretation boundaries

1. The bootstrap intervals are row-level, unadjusted for the family of comparisons, and rely on within-period row resampling. They are exploratory uncertainty summaries, not multiplicity-controlled confirmatory tests.
2. Partial_2026 has only 88 records and retains the previously documented label-quality concern; it is descriptive only.
3. The ablation study measures model dependence under the current feature encoding and median-imputation policy. It does not establish causal relevance.
4. It does not establish that any field was available at initial incident notification. Feature availability remains a separate unresolved audit question.
5. Conformal coverage is marginal, not class-conditional; broad prediction sets limit practical resolution.
6. No conclusion about operational deployment, failure probability, asset-level risk, inspection priority, or intervention effectiveness follows from these results.

## 8. Governance state

- D5 A0–A4 execution: PASS.
- Independent artifact and numerical audit: PASS within the checks in Section 3.
- A1–A4: EXECUTED.
- MC1–MC5, ACI and tuning: NOT RUN.
- Additional model families: NOT FIT.
- Manuscript: not modified by this execution.
- Repository remains public.
- `main` remains unchanged at `be9e939d8dec11e75843f1879ce7d7316222cbb6`.
- No PR or merge was created.
- D5 results are isolated to the feature-ablation branch and artifact; any manuscript integration requires a separate review and explicit instruction.
