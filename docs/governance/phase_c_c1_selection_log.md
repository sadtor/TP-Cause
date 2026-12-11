# Phase C — Package C1 execution and closure log

**Status: PHASE C1 CLOSED**  
**Historical authorization snapshot:** At the time C1 closed, C2 (SHAP) and C3 (ACI / delayed feedback) had not yet been authorized. This line records the C1-time state only; it is not the current Phase C status. C2 was later separately authorized, executed, audited, Owner-accepted, and CLOSED (see `phase_c_c2_shap_stability_log.md`). C3 was also separately authorized and CLOSED; the final record states `PHASE C COMPLETE (C1, C2, C3 ALL CLOSED)` (see `phase_c_c3_aci_delayed_feedback_log.md`). Do not use this historical C1 snapshot to request renewed C2 authorization.  
**C1 owner authorization:** Phase C Package C1 docs-only closure accepted.  
**Authorized branch:** `feat/mdm-v1.1-gate-aware-primary-set-a`  
**Implementation HEAD audited:** `76e38bb65620115efeb1966f1a13e528cdfbb70e`  
**Frozen main:** `34b8f5646404aa64e5d97269b6447affdd872292`  
**Frozen tag:** `v1.0-retrospective-audit` = `3f0ae550de04fb905252e8eaac692c8290d63edb`

This entry records the successful real-data C1 execution, the accepted Reviewer 1 and Reviewer 2 audit dispositions, the owner-accepted Top-2 selection, and formal C1 closure. It does not authorize any additional modeling or implementation work.

## 1. Scope and implementation contract

C1 implements nested Train-only calibrated OOF selection for the five authorized unweighted candidates: Multinomial Logistic, Random Forest, XGBoost, LightGBM, and CatBoost.

The nested outer years are 2015, 2016, and 2017. For each outer year, the shared `tp_cause.layer3_calibration.fit_temperature` function and fixed 22-value temperature grid (0.10–4.00) are used only on earlier-year raw OOF predictions. Outer-year labels are excluded from model fitting and temperature fitting. Validation, Test_1, Test_2, and Partial_2026 are excluded from model selection and temperature fitting.

| Outer year | Outer training n | Earlier-year inner OOF years | Inner OOF n | Outer scoring n |
|---:|---:|---|---:|---:|
| 2015 | 614 | 2014 | 142 | 149 |
| 2016 | 763 | 2014–2015 | 291 | 96 |
| 2017 | 859 | 2014–2016 | 387 | 126 |
| **Total outer scoring** | — | — | — | **371** |

The 0.005 tolerance is implemented with deterministic anchored tie groups: each group is anchored at its lowest remaining Log Loss, and candidates no more than 0.005 above that anchor are resolved by Macro-F1, Balanced Accuracy, multiclass Brier, then alphabetical display name. Final temperatures are separately fitted after selection is fixed, using all 513 Train-only OOF predictions.

Top-label ECE uses ten equal-width bins on [0,1]. It is recorded before and after calibration for nested outer OOF, Validation probability-evaluation rows (196), Test_1, Test_2, and Partial_2026. Validation/test ECE is descriptive and is not used for selection.

## 2. Execution provenance and preservation

| Item | Verified value |
|---|---|
| Implementation commit / exact checkout SHA | `76e38bb65620115efeb1966f1a13e528cdfbb70e` |
| Real-data workflow run | `47296079069` — **success** |
| Artifact ID | `15820499875` |
| Artifact ZIP SHA-256 | `ffe88e999dce136774da5618c93b79555fcada8ad0a696a9833c678f77341ddc` |
| C1 JSON member | `layer3_results/layer3_c1_nested_selection_v1_3.json` |
| C1 JSON SHA-256 | `6b361c1cd7dc137c6b6e38001fe9306f5bf50ab087faf18cc3627f391ec6881a` |
| v1.2 source JSON SHA-256 | `1dcefc1e897fb105bd9a095e1d2b953b2f91ea9efaa0b4697c6b7e1039f9c00c` |
| Synthetic/contract CI run | `47296079033` — **250 tests passed; 452 subtests passed** |
| Checkout SHA == GITHUB_SHA | **PASS — exact match** |
| Source acquisition | **PASS — owner_pinned_external; dual-SHA verification** |
| Raw archive | 2,304,737 bytes; SHA-256 `68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782` |
| Extracted source member | `incident_gas_transmission_gathering_jan2010_present.txt`; 6,954,199 bytes; SHA-256 `3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05` |
| Text decoding | **PASS — cp1252 / strict** |
| Temporary archive cleanup | **TEMP_ARCHIVE_CLEANUP=SUCCESS** |
| Raw source files in artifact | **Absent** — neither raw source ZIP nor extracted PHMSA TXT member is included |

The artifact ZIP integrity and member inventory were checked. The v1.1 result JSON was preserved byte-identically (SHA-256 `4ac7b12f2903eeaa4d5b6b26f31637afe5bf7b9ef35457519e192f5d010a9668`), and the v1.2 result JSON was preserved byte-identically (SHA-256 `1dcefc1e897fb105bd9a095e1d2b953b2f91ea9efaa0b4697c6b7e1039f9c00c`). C1 is a separate v1.3 JSON sidecar; no prior result JSON was rewritten.

The implementation and execution retain the locked feature contract: 12 raw predictor fields / 75 encoded features; `CROSSING`, all five gate parents, and all 16 `DESIGN_CANDIDATE` fields remain excluded/locked. Empirical Prior, class-balanced Logistic, and legacy bagged CART are diagnostic references only and are excluded from the five-candidate Top-2 ranking.

## 3. Nested calibrated OOF ranking and selection

Primary ranking metric: aggregate nested calibrated outer OOF Log Loss over 371 rows from outer years 2015–2017. Secondary metrics are reported for context.

| Rank | Candidate | Nested calibrated Log Loss | Macro-F1 | Balanced Accuracy | Multiclass Brier |
|---:|---|---:|---:|---:|---:|
| 1 | CatBoost | 1.424302 | 0.306052 | 0.343101 | 0.632333 |
| 2 | Random Forest | 1.437403 | 0.306951 | 0.344400 | 0.632934 |
| 3 | XGBoost | 1.468219 | **0.335989** | **0.353989** | 0.650324 |
| 4 | LightGBM | 1.533171 | 0.332205 | 0.334453 | 0.674606 |
| 5 | Multinomial Logistic | 1.654982 | 0.171781 | 0.194138 | 0.720828 |

The 0.005 tie-breaker was **not triggered**: the CatBoost–Random Forest Log Loss difference is approximately 0.013101. XGBoost led the five candidates on Nested OOF Macro-F1 (0.3360) and Balanced Accuracy (0.3540), but did not lead on the pre-registered primary proper-scoring metric, Log Loss. The ranking and selection therefore follow the pre-registered primary metric, not the secondary-metric leaders.

**Owner-accepted locked selection:**

`selected_top2_models = ["catboost", "random_forest"]`

This is the leakage-free nested Train-only Top-2 pair selected under the pre-registered rule and locked for downstream Phase C packages, subject to the separate authorization boundaries in Section 8.

## 4. Temperature audit

### 4.1 Per-year inner temperatures

| Candidate | Outer 2015 | Outer 2016 | Outer 2017 |
|---|---:|---:|---:|
| Multinomial Logistic | 0.70 | 0.60 | 0.50 |
| Random Forest | 1.00 | 1.00 | 0.90 |
| XGBoost | 1.50 | 1.25 | 1.25 |
| LightGBM | 2.50 | 2.00 | 2.00 |
| CatBoost | 1.10 | 1.10 | 1.00 |

### 4.2 Final Train-OOF temperatures

| Candidate | Final Train-OOF temperature |
|---|---:|
| Multinomial Logistic | 0.50 |
| Random Forest | 0.90 |
| XGBoost | 1.25 |
| LightGBM | 2.00 |
| CatBoost | 1.00 |

All five final Train-OOF temperatures match the v1.2 final temperatures exactly (numerical difference = 0 for each model). The 15 outer-year temperatures plus five final Train-OOF temperatures (20 fitted temperatures total; 40 boundary flags, all `false`) carry explicit lower/upper grid-boundary flags.

## 5. Top-label ECE audit

Each cell reports **pre-calibration → post-calibration ECE**. All records use ten equal-width bins on [0,1].

| Candidate | Nested OOF (371) | Validation (196) | Test_1 (247) | Test_2 (374) | Partial_2026 (88) |
|---|---:|---:|---:|---:|---:|
| Multinomial Logistic | 0.193544 → 0.100865 | 0.244093 → 0.200277 | 0.168349 → 0.120198 | 0.189617 → 0.134521 | 0.211810 → 0.185568 |
| Random Forest | 0.060325 → 0.058135 | 0.128395 → 0.093918 | 0.092451 → 0.066300 | 0.060582 → 0.025923 | 0.121417 → 0.152011 |
| XGBoost | 0.073183 → 0.084028 | 0.055287 → 0.106171 | 0.063601 → 0.079523 | 0.051640 → 0.099996 | 0.125764 → 0.105335 |
| LightGBM | 0.221831 → 0.079445 | 0.183846 → 0.091570 | 0.222944 → 0.070337 | 0.202200 → 0.082060 | 0.280483 → 0.071214 |
| CatBoost | 0.044631 → 0.064783 | 0.103713 → 0.103713 | 0.059081 → 0.059081 | 0.039656 → 0.039656 | 0.114969 → 0.114969 |

Integrity checks: all 50 pre/post ECE records contain ten bins, and each set of bin counts sums to its partition n. ECE recomputed independently from the stored bin summaries matches the stored ECE; maximum absolute difference is approximately **2.8 × 10⁻¹⁷**. Validation ECE uses the 196 probability-evaluation rows, not all 377 Validation rows. Test_1, Test_2, and Partial_2026 ECE are descriptive only and were not used for model selection. No ECE for diagnostic-reference models is claimed.

## 6. Refit parity and accepted audit dispositions

### 6.1 Refit parity qualification

The C1 refit check compares raw Log Loss, Macro-F1, Balanced Accuracy, and multiclass Brier against v1.2 on Validation (196), Test_1 (247), and Test_2 (374), using `math.isclose(rel_tol=1e-9, abs_tol=1e-10)`. The checks passed within those tolerances; this is tolerance-based parity, not a claim of bitwise identity. Exact floating-point metric deltas were not retained. Final temperature parity is exact (difference = 0 across all five models).

**Owner-accepted disposition:** tolerance-based raw refit parity together with exact final-temperature parity is accepted as sufficient for this reporting-only ECE addition. No rerun is required. This acceptance does not upgrade the parity claim to bitwise identity.

### 6.2 Existing MC1–MC5 diagnostics execution

The real-data B1 workflow also executed the unmodified, pre-existing MC1–MC5 Layer 3 revision-diagnostics stage after C1. That stage was not changed and its outputs were not used for C1 Top-2 selection.

**Owner-accepted disposition:** this execution is classified as compliant preservation verification only; it is not a C1 selection input and does not expand the authorized C1 scope.

## 7. Audit and closure disposition

Reviewer 1's read-only audit of real-data Run `47296079069` and Reviewer 2's verdict are accepted by the Owner. The provenance, nested Train-only design, candidate ranking, temperature fitting, boundary flags, ECE bin integrity, source isolation, and prior JSON preservation are recorded above.

The two audit qualifications are resolved by the Owner's explicit dispositions in Section 6:
1. Refit parity within the stated tolerances plus exact final-temperature parity is accepted for reporting-only ECE; no rerun is required.
2. The unmodified MC1–MC5 execution is accepted as compliant preservation verification and was unused in C1 selection.

**Formal status: PHASE C1 CLOSED.**  
**Locked Top-2:** `selected_top2_models = ["catboost", "random_forest"]`.

## 8. C1-time authorization boundary and stop rules (historical snapshot)

The following statements record the authorization boundary at the time C1 was closed. They were subsequently superseded for C2 and C3 by separate owner authorizations and final closure records. They remain valid as historical evidence of what C1 itself authorized, but they must not be interpreted as the current Phase C status.

At C1 closure, this closure authorized no implementation beyond the single documentation-only update to this file. The following packages were then deferred and **NOT YET AUTHORIZED**:

- **Package C2:** SHAP feature-importance stability.
- **Package C3:** ACI and delayed-feedback evaluation.
- Mondrian modifications.
- Hyperparameter tuning.
- Promotion of `CROSSING` or any of the 16 `DESIGN_CANDIDATE` fields.

No Python code, tests, workflows, feature definitions, or other documents are modified by this closure. No new training is run; no PR is opened; no merge or history rewrite is performed. Frozen `main` and `v1.0-retrospective-audit` remain unchanged. Any subsequent Phase C package requires a separate explicit Owner authorization.
