# Phase C3 — ACI with Delayed Feedback (v1.5)

**Status: C3 NOT CLOSED — AUDIT HOLD**

## Owner authorization

- Authorized branch: `feat/mdm-v1.1-gate-aware-primary-set-a`
- Required base: `f752009be797fc0fafbe7d9dd20d8497a7ad7404`
- Scope: Package C3 only; final Phase C package.
- Owner's supplemental decision: `C3 PRE-EXECUTION CLEARANCE (TIMESTAMP JOIN & RAPS PARITY)`.
- This log records execution evidence and does not constitute Reviewer 1, Reviewer 2, Owner closure, or final C3 acceptance.

## Immutable boundaries

- `main` remains pinned at `34b8f5646404aa64e5d97269b6447affdd872292`.
- `v1.0-retrospective-audit` remains pinned at `3f0ae550de04fb905252e8eaac692c8290d63edb`.
- C1 Top-2 remains `catboost`, `random_forest`.
- C3 uses only CatBoost (T=1.00) and Random Forest (T=0.90), unweighted, with the locked v1.2 hyperparameters and 75-feature encoder over the 12 authorized predictors.
- No MC1–MC5, no tuning, no model re-selection, no temperature selection, no online refit, no Mondrian, and no feature promotion.
- v1.1, v1.2, C1 v1.3, and C2 v1.4 result JSONs must remain byte-identical to their locked SHA-256 values.
- No raw ZIP or TXT source member may be published in a workflow artifact.

## Owner-approved timestamp metadata join

The locked MDM primary table and row manifest do not contain `LOCAL_DATETIME`. The Owner explicitly authorizes a C3-only in-memory metadata join from the locked raw PHMSA archive using exact `REPORT_NUMBER` keys. This timestamp is not an MDM field, predictor, encoder input, or model input.

Required fail-closed checks:
- Exactly 709 target rows: Test_1 247, Test_2 374, Partial_2026 88.
- One-to-one join: unmatched=0; duplicate join keys=0; null/unparseable timestamps=0.
- Source label: `locked_raw_phmsa_archive:LOCAL_DATETIME via REPORT_NUMBER in-memory join`.
- Record parse format and tz-naive status in the C3 JSON.
- Do not modify or republish MDM tables with timestamp metadata.

## RAPS v1.2 parity contract

Use the reference `_raps_score` and `_raps_prediction_set` behavior from v1.2:
- `k_reg=1`; `lambda=0.01`.
- Deterministic tie ordering by the locked class-index order.
- Include the threshold-crossing class.
- Preserve the exact `score + 1e-15 >= threshold` comparison.
- Record these implementation details in the C3 JSON and this log.

## Pre-execution evidence

### Stage 1 — ref and boundary inspection

**PASS — read-only verification.** The authorized branch compared identical to the required base. Frozen `main` and the frozen tag each compared identical to their pinned SHAs. No changes were made to those refs.

### Stage 2 — B3/v1.2 recovery and timestamp-source inspection

**PASS — source/artifact identity and join feasibility.**

- Recovered v1.2 JSON SHA-256: `1dcefc1e897fb105bd9a095e1d2b953b2f91ea9efaa0b4697c6b7e1039f9c00c`.
- Recovered C2 workflow artifact: ZIP SHA-256 `8fd3f41153049338ff40f57f7f355804bc7ebe85a1d8ff0d31bccdc9124b1442`; ZIP integrity passed.
- Locked raw archive: 2,304,737 bytes; SHA-256 `68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782`.
- Locked source member: 6,954,199 bytes; SHA-256 `3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05`.
- Strict cp1252 decoding passed.
- The raw source contains 2,071 unique rows and 623 physical columns; `LOCAL_DATETIME` is source column position 11 (zero-based index) and is parsed as naive local time.
- The C2 MDM primary row sequence exactly matches the raw source `REPORT_NUMBER` sequence. The 709 target records join one-to-one; all 709 timestamps parse using `%m/%d/%Y %H:%M`; no missing timestamps were observed.
- Observed target partition counts: Test_1 247, Test_2 374, Partial_2026 88.
- Observed timestamp ranges:
  - Test_1: 2021-01-02 09:30 through 2022-12-30 01:15
  - Test_2: 2023-01-02 14:52 through 2025-12-27 16:20
  - Partial_2026: 2026-01-02 07:00 through 2026-10-03 15:55
- Inter-partition chronology is strictly increasing across the three partitions.
- Adjacent raw-order timestamp inversions (nonfatal; corrected by the required deterministic sort) were observed: Test_1 246, Test_2 369, Partial_2026 87. These counts describe adjacent inversions in original partition order, not all pairwise inversions.

### Pending execution stages

- Stage 3 — implement timestamp normalization, probability refit parity, canonical probability fingerprints, and chronology guards.
- Stage 4 — implement all 320 ACI configurations, synthetic contract tests, and CI.
- Stage 5 — execute the B1-hardened owner-pinned real-data GitHub Actions workflow; verify exact checkout SHA, dual source hashes, strict cp1252, successful cleanup, and artifact exclusion of raw ZIP/TXT files.
- Stage 6 — independently inspect the C3 artifact and stop without closure.

## Required C3 design

- Output: `layer3_results/layer3_c3_aci_delayed_feedback_v1_5.json`.
- Continuous stream: Test_1 247 → Test_2 374 → Partial_2026 88; T=709; no reset at partition boundaries.
- Deterministic order: canonical timestamp, ascending canonical REPORT_NUMBER, original MDM row index.
- Fixed calibration anchor: Validation-Conformal n=181; no updates to the calibration pool.
- Primary score: LAC, `1-p_y`. Supplementary score: v1.2 RAPS, `k_reg=1`, `lambda=0.01`.
- Alphas: 0.10 and 0.05. Gammas: 0, 0.005, 0.01, 0.02, 0.05. Delays: calendar days 0/30/90/180 and event lag 0/5/15/30.
- Configuration count: 320 (2 models × 2 score types × 2 alphas × 5 gammas × 8 delay settings).
- Required metrics: cumulative and partition-sliced coverage, mean set size, singleton/empty/full rates, alpha trajectory min/mean/max/final, and Rolling-50 full windows only. Partial_2026 must have both continuous-stream and within-partition views.
- Gamma=0 must be checked rowwise against static split-conformal behavior: k, q, and exact prediction sets; final metrics must be compared with v1.2.
- Calendar-day delay 0 and event-lag delay 0 must be bitwise identical.
- Time metadata must record the source column, timezone status, UTC conversion rule for aware timestamps, and naive-local linear-timeline rule without DST adjustment.
- Chronology metadata must include original-order adjacent inversion counts, sorted-stream monotonicity, and inter-partition chronology. Missing/invalid timestamps, failed sorted monotonicity, or inter-partition chronology violations are fatal.
- The bound named exactly **Algebraic Cumulative Miscoverage Bound under Immediate Feedback** is reported only for immediate feedback and must not be described as a classical exchangeable finite-sample marginal coverage guarantee.

## Sign-off

Reviewer 1: **PENDING**  
Reviewer 2: **PENDING**  
Owner acceptance: **PENDING**  
Formal status: **C3 NOT CLOSED — AUDIT HOLD**


## Reviewer 2 clearance and raw chronology clarification

Reviewer 2 has verified the pre-execution log and the 709/709 in-memory timestamp join and cleared progression to Stage 3. The owner authorization remains in force; no additional authorization is required.

### Adjacent raw-order chronology

The previously reported inversion counts are adjacent comparisons in original source/MDM row order, defined strictly as `timestamp[i+1] < timestamp[i]`:

| Partition | Rows | Adjacent pairs | Descending adjacent pairs | Equal adjacent timestamps | Ascending adjacent pairs |
|---|---:|---:|---:|---:|---:|
| Test_1 | 247 | 246 | 246 (100.0%) | 0 | 0 |
| Test_2 | 374 | 373 | 369 (98.9%) | 4 | 0 |
| Partial_2026 | 88 | 87 | 87 (100.0%) | 0 | 0 |

Thus Test_1 and Partial_2026 are strictly descending in original row order. Test_2 has 369 descending adjacent pairs and four equal-minute adjacent pairs; it has no ascending adjacent pair. The four equal-minute pairs occur at:
- 2025-08-02 15:30 — REPORT_NUMBER 20250092 / 20250093
- 2025-04-20 08:56 — REPORT_NUMBER 20250055 / 20250054
- 2025-03-05 23:39 — REPORT_NUMBER 20250032 / 20250031
- 2024-04-20 15:30 — REPORT_NUMBER 20240057 / 20240058

### Same-minute timestamp ties

The C3 JSON chronology block must report:
- `same_timestamp_tie_count = 4`: number of distinct timestamp groups containing more than one target record across all 709 records.
- `records_in_same_timestamp_tie_groups = 8`: number of records participating in those groups.
- `same_timestamp_tie_pair_count = 4`: sum of pairwise ties within each group, `sum(n_g * (n_g - 1) / 2)`.

These definitions avoid conflating tied groups, tied records, and tied pairs. The deterministic secondary ordering is ascending canonical `REPORT_NUMBER`, followed by original MDM row index. The final stream sort remains (canonical timestamp, canonical REPORT_NUMBER, original MDM row index).

### Stage 3 authorization

Stage 3 is cleared to proceed under the existing owner authorization. The chronology tie counts above are mandatory output metadata. The final C3 status remains **C3 NOT CLOSED — AUDIT HOLD** pending independent read-only audit and required sign-offs.
