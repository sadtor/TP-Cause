# Phase C3 — ACI with Delayed Feedback (v1.5)

**Status: PHASE C COMPLETE (C1, C2, C3 ALL CLOSED)**

## Owner authorization

- Authorized branch: `feat/mdm-v1.1-gate-aware-primary-set-a`
- Required base: `f752009be797fc0fafbe7d9dd20d8497a7ad7404`
- Scope: Package C3 only; final Phase C package.
- Owner's supplemental decision: `C3 PRE-EXECUTION CLEARANCE (TIMESTAMP JOIN & RAPS PARITY)`.
- This log is the authoritative final governance record for the owner-authorized Phase C3 closure and completion of Phase C.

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

### Execution stages at the initial authorization checkpoint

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

Historical checkpoint: final independent review and owner acceptance had not yet been recorded. This checkpoint is superseded by the final closure record below.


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

Stage 3 is cleared to proceed under the existing owner authorization. The chronology tie counts above are mandatory output metadata. At that historical stage, final independent review and sign-offs remained outstanding; this statement is superseded by the final closure record below.


## Stage 3 implementation and successful real-data execution

### Implementation boundary

Stage 3 code and tests were added only on `feat/mdm-v1.1-gate-aware-primary-set-a`. The C3 runner is `c3/aci_delayed_feedback.py`; synthetic/contract tests are in `c3_tests/test_aci_delayed_feedback.py`. The registered `.github/workflows/mdm-v1.1-gate-aware-ci.yml` now runs the C3 synthetic contracts and then the C3-only real-data step after the repository test and compile checks. The C3 real-data step downloads the immutable C2 artifact and the owner-pinned PHMSA source; it does not rerun MDM construction or the v1.2 pipeline.

The runner fits only the authorized CatBoost and Random Forest arms. It does not fit other model arms, perform tuning, invoke MC1–MC5, or alter any Layer 2 output. The timestamp join is in-memory by exact `REPORT_NUMBER`; `LOCAL_DATETIME` is not written into MDM files, encoders, predictors, model inputs, or output row records. Timestamp values are not persisted in the C3 JSON.

### Final successful GitHub Actions run

- Workflow run: [47323344654](https://github.com/sadtor/TP-Cause/actions/runs/47323344654)
- Run conclusion: **success**
- Executed commit: `f466c7162b583f4b236717f7c8d3e938080a0593`
- Branch: `feat/mdm-v1.1-gate-aware-primary-set-a`
- Synthetic/contract tests: **8 tests passed**, including direct checks of v1.2 RAPS tie order, threshold-crossing class inclusion, and the `1e-15` comparison tolerance.
- Complete repository test suite: **PASS**
- Python compile check: **PASS**
- C2 artifact ZIP SHA-256: `8fd3f41153049338ff40f57f7f355804bc7ebe85a1d8ff0d31bccdc9124b1442`
- C2 v1.2 JSON SHA-256: `1dcefc1e897fb105bd9a095e1d2b953b2f91ea9efaa0b4697c6b7e1039f9c00c`
- Source mode: `owner_pinned_external`
- PHMSA archive SHA-256: `68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782`
- PHMSA member SHA-256: `3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05`
- Strict cp1252 decode: **PASS**
- Temporary raw archive cleanup: **SUCCESS**
- MC1–MC5: **NOT RUN**

### C3 output artifact

- Artifact: [15836625538](https://github.com/sadtor/TP-Cause/actions/runs/47323344654/artifacts/15836625538)
- Artifact name: `tp-cause-c3-aci-delayed-feedback-v1_5-47323344654`
- ZIP size: 45,569 bytes
- ZIP SHA-256 / GitHub artifact digest: `42cad9461d19c66cca6d1e0d1f1fdd9ffb02f12ee516c60ecab582d641f3c052`
- C3 JSON: `layer3_c3_aci_delayed_feedback_v1_5.json`
- C3 JSON size: 880,475 bytes
- C3 JSON SHA-256: `fb443578e332f9b52d3a079ce295e943869076125525f5c3b54404c6bb30246a`
- ZIP integrity: **PASS**
- ZIP members: C3 JSON and `run_manifest.json` only
- Raw ZIP/TXT members: **0**
- Persisted row-level timestamp values: **0**; `timestamp_values_persisted=false`

### Independent read-only artifact checks

The downloaded Artifact ZIP was independently opened and checked in the audit environment. The GitHub artifact digest matched the locally computed ZIP SHA-256. The JSON parsed successfully, and the following checks passed:

| Check | Result |
|---|---:|
| Unique ACI configurations | 320 / 320 |
| Models | CatBoost and Random Forest only |
| LAC and RAPS score arms | 2 |
| Zero-delay calendar/event-lag bitwise checks | 40 / 40 |
| Gamma=0 static parity configurations | 64; all k, q, status and prediction-set mismatch counts = 0 |
| Immediate-feedback algebraic-bound configurations | 64 / 64 passed |
| Rolling-50 full windows | 660 per configuration |
| Partial-2026 within-partition reset diagnostics | 320 / 320 |
| Cumulative and partition sample counts | 709 per configuration |
| Validation probability / Test_1 / Test_2 / Partial_2026 raw and temperature-scaled metric parity | All passed |
| Validation-Conformal 181 metric parity | All passed |
| Test_1 / Test_2 / Partial_2026 static conformal metric parity | All passed |
| Timestamp values in output JSON | 0 |

All classification metric comparisons used `rel_tol=1e-9` and `abs_tol=1e-10`. Macro-F1 and Balanced Accuracy were also checked for exact equality before and after temperature scaling.

#### Train OOF rowwise refit parity

The 513-row OOF arrays were compared rowwise in canonical float64 little-endian class order C01–C08. The observed nonzero element differences are at floating-point roundoff scale; these are not claimed as bitwise identity.

| Model | Max absolute delta | Nonzero element mismatch count | Tolerance result |
|---|---:|---:|---|
| CatBoost | `2.220446049250313e-16` | 968 | PASS |
| Random Forest | `2.220446049250313e-16` | 1,376 | PASS |

Both reference and refit probability SHA-256 fingerprints are recorded in the C3 JSON. Consistent with the addendum, these fingerprints are provenance identifiers and are not represented as a substitute for rowwise parity.

#### Chronology and timestamp handling

The real-data run independently reproduced the locked chronology contract:

- Test_1: 246 descending, 0 equal, 0 ascending adjacent comparisons.
- Test_2: 369 descending, 4 equal, 0 ascending adjacent comparisons.
- Partial_2026: 87 descending, 0 equal, 0 ascending adjacent comparisons.
- Same-timestamp counters: `same_timestamp_tie_count=4`, `records_in_same_timestamp_tie_groups=8`, `same_timestamp_tie_pair_count=4`.
- Exact join: 709 target records; unmatched=0; duplicate join keys=0; null/unparseable timestamps=0.
- Sorted stream monotonicity: **PASS**.
- Interpartition chronology: **PASS**.
- Sort key: canonical timestamp, ascending canonical `REPORT_NUMBER`, original MDM row index.
- Source timestamps are tz-naive and remain on a linear naive timeline without artificial DST conversion. The output records the UTC normalization rule for any timezone-aware source values.

The C3 JSON contains tie-group REPORT_NUMBER pairs and a sorted-stream REPORT_NUMBER sequence fingerprint, but no row-level timestamp values.

### Failed attempts and remediation record

The following failed runs were diagnostic attempts only; none is treated as a successful C3 result or as evidence for closure:

- `47321995611`: C3 runner could not import `tp_cause`; the real-data step lacked `PYTHONPATH=src:.`. The workflow environment was corrected.
- `47322158981` and subsequent pre-correction attempts: the expected v1.2 JSON hash had a one-character transcription error. The verified artifact JSON hash is `1dcefc1e...`; the code pin was corrected.
- `47322814984` and `47322887587`: static conformal metric parity exposed a partition-concatenation versus MDM-row-order probability alignment error. The runner now aligns probabilities by exact `REPORT_NUMBER`; a synthetic regression test covers interleaved partition order.
- `47323086395`: a synthetic fixture with three rows exposed a helper that hard-coded the real-data count of 709. The helper now validates against the supplied ordered-key count; the real-data caller still requires exactly 709.
- The initial standalone workflow-file attempt produced no executable jobs on this branch and was removed. The C3 steps were moved into the already registered gate-aware CI workflow, which is the workflow that produced the successful run above.

### Branch and frozen-reference verification

At the successful execution commit:

- C3 branch HEAD: `f466c7162b583f4b236717f7c8d3e938080a0593`
- Required C2 base: `f752009be797fc0fafbe7d9dd20d8497a7ad7404`
- Branch comparison: 25 commits ahead, 0 behind the required base.
- Net changed paths relative to the required base: the gate-aware CI workflow, the C3 runner, the C3 contract tests, and this governance log only.
- `main` ref remains `34b8f5646404aa64e5d97269b6447affdd872292`.
- `v1.0-retrospective-audit` remains `3f0ae550de04fb905252e8eaac692c8290d63edb`.
- No merge, force-push, or modification of the frozen refs occurred.
- The prior Layer 3 result JSON files were not modified; the C2 artifact was consumed read-only and its complete ZIP SHA-256 was verified.

## Stage 3 execution status

**Stage 3 implementation and successful real-data computation: COMPLETE.**  
**Independent artifact integrity and contract checks: PASS.**  
Historical Stage 3 checkpoint: reviewer sign-offs and owner acceptance had not yet been recorded. Superseded by the final closure record below.


## Owner-authorized surgical remediation — three audit blockers only

Owner authorization received with required base HEAD `78c53a7346f3fbad57d337fedde5a4ca23cf7596`. Scope is strictly limited to the three blockers from the independent read-only audit:

1. Persist the 39 complete Rolling-50 windows wholly within Partial_2026 for both (a) the terminal 39 windows of the continuous T=709 stream (window end indices 671–709) and (b) the independent 88-row reset diagnostic, including per-window coverage/set size and summary minima/means/maxima.
2. Add rowwise `alpha_t_mismatch_count` to all 64 gamma=0 static parity records; add explicit fail-closed `refit_parity_verified=true`; expose `provenance_probability_sha256` while retaining dtype, shape, and class-order metadata.
3. Independently hash-check all four prior JSON members extracted from locked C2 Artifact 15827310449, fail-closed on missing/mismatched content, and record all four hashes under `c2_reference`.

No changes are authorized to the model arms, model hyperparameters, temperatures, 12-predictor feature space, ACI/RAPS mathematics, 320-configuration grid, or prior result JSON files. The C2 artifact remains a read-only input. The workflow must remain C3-only, use the exact triggering `GITHUB_SHA`, verify the owner-pinned PHMSA archive/member and strict cp1252 decoding, clean up the temporary archive, and publish no raw ZIP/TXT or row-level timestamps.

**Remediation status at authorization:** implementation and clean real-data rerun had not yet occurred at that historical checkpoint. The final execution and closure evidence are recorded below.


### Remediation execution diagnostic

- Run `47326872470` used the exact remediation commit and passed repository tests, compile check, C3 synthetic contracts, C2 ZIP integrity, all four prior-JSON SHA-256 checks, owner-pinned PHMSA archive/member verification, strict cp1252 decoding, and temporary archive cleanup.
- The real-data computation reached the final aggregate refit-parity gate, which returned false because the gate helper traversed the validation/test metric-parity mapping one level too shallow. The underlying per-dataset/per-branch parity checks had already passed; no model, probability, temperature, or ACI/RAPS calculation was changed by this correction.
- The aggregate gate traversal and its synthetic fixture are corrected in the follow-up commit. The failed run produced no C3 artifact and is not accepted as a result.
- At this diagnostic checkpoint, closure had not yet been authorized; this historical state is superseded by the final closure record below.


## C3 surgical remediation — successful real-data rerun and artifact verification

### Remediation commit and execution chain

- Owner-authorized remediation base: `78c53a7346f3fbad57d337fedde5a4ca23cf7596`.
- Remediation implementation commit: `2cc37685a31c64a0c09108daf1da69434904c25f`.
- Follow-up correction commit for the aggregate refit-parity gate traversal: `337a9a1d3e348bed8ce16f075d4fcc38026f4912`.
- Successful real-data workflow run: [47327137360](https://github.com/sadtor/TP-Cause/actions/runs/47327137360).
- Executed commit: `337a9a1d3e348bed8ce16f075d4fcc38026f4912`.
- Artifact ID: `15837551928`.
- Artifact URL: [C3 remediation artifact 15837551928](https://github.com/sadtor/TP-Cause/actions/runs/47327137360/artifacts/15837551928).
- ZIP size: 249,844 bytes; ZIP SHA-256: `775ec20075b8ff79e27678ab70a3bd7b86409effc03ba18bcfd573b9c3e12976`.
- C3 JSON size: 7,164,977 bytes; JSON SHA-256: `588beb3f83699dbbb07e5f7542168df5e5df8c67582fe9e95e4112116b914d93`.

### Remediation gates

**All three authorized audit blockers are remediated and verified in the uploaded artifact:**

1. **Partial_2026 Rolling-50 dual view**
   - Every one of the 320 configurations contains 39 explicit terminal continuous-stream windows, with window-end indices 671–709 and start indices 622–660.
   - Every one of the 320 within-partition reset diagnostics contains the full 39 windows, indexed 1–39 locally (window ends 50–88).
   - Each view stores per-window coverage and mean set size, plus coverage and set-size min/mean/max summaries.
   - Total persisted window records: 12,480 continuous-stream plus 12,480 reset-diagnostic.

2. **Static parity and probability provenance**
   - All 64 gamma=0 configurations include `alpha_t_mismatch_count`; all five mismatch counters (`alpha_t`, `k_t`, `q_t`, status, prediction set) are exactly zero.
   - Explicit root and nested `refit_parity_verified=true` are present and fail-closed.
   - `refit_parity.provenance_probability_sha256` is present and equals the retained `probability_fingerprints` mapping; dtype, shape, and C01–C08 class-order metadata are preserved.
   - Train OOF refit parity remains tolerance-based, not bitwise: both models have max absolute delta `2.220446049250313e-16`; CatBoost mismatch count 968 and Random Forest mismatch count 1,376; both pass the locked `1e-10` threshold.
   - Existing ACI numerical result fields across all 320 configurations were compared against the pre-remediation Artifact 15836625538; all existing values are unchanged after excluding only the authorized additive diagnostics.

3. **Four prior JSON SHA-256 checks**
   - The C2 artifact ZIP SHA-256 was verified as `8fd3f41153049338ff40f57f7f355804bc7ebe85a1d8ff0d31bccdc9124b1442`.
   - Each of the four JSON members was independently hashed and fail-closed checked before C3 computation.
   - All four hashes are recorded under `c2_reference.prior_json_sha256` and as explicit named fields in the C3 JSON:
     - v1.1: `4ac7b12f2903eeaa4d5b6b26f31637afe5bf7b9ef35457519e192f5d010a9668`
     - v1.2: `1dcefc1e897fb105bd9a095e1d2b953b2f91ea9efaa0b4697c6b7e1039f9c00c`
     - C1 v1.3: `6b361c1cd7dc137c6b6e38001fe9306f5bf50ab087faf18cc3627f391ec6881a`
     - C2 v1.4: `d21a66adf252a23e585595b0c8e73980524f7e38e56d51a17c7317008788ac72`

### Workflow and artifact checks

- Exact checkout SHA equals `GITHUB_SHA`: PASS.
- Complete repository test suite: PASS.
- Python compile check: PASS.
- C3 synthetic/contract suite: **11 tests, PASS**.
- Locked C2 artifact integrity and four individual JSON hashes: PASS.
- PHMSA source mode: `owner_pinned_external`.
- Archive and member dual SHA-256 verification: PASS.
- Strict `cp1252` decoding: PASS.
- Temporary raw archive cleanup: `TEMP_ARCHIVE_CLEANUP=SUCCESS`.
- C3 configuration count: 320.
- Calendar-day/event-lag zero-delay bitwise checks: 40/40.
- Static parity: 64/64; all five rowwise mismatch counters zero.
- Output ZIP contains exactly the C3 JSON and `run_manifest.json`; no raw ZIP/TXT member and no MC1–MC5 output.
- JSON chronology: 709 target rows; unmatched=0; duplicate join keys=0; null/unparseable timestamps=0; tie counters 4 / 8 / 4; `timestamp_values_persisted=false`.
- Independent local download verification: ZIP integrity PASS; local ZIP SHA-256 and JSON SHA-256 match the GitHub artifact digest and workflow output respectively.
- ISO date-time pattern scan of the serialized JSON: zero row-level timestamp values.

### Scope preservation and final governance state

- Only `catboost` and `random_forest` were fitted/evaluated; temperatures remain 1.00 and 0.90.
- The 12 authorized predictors, 320-configuration grid, ACI/RAPS formulas, fixed calibration anchor, and previous result JSON files remain unchanged.
- `main` remains `34b8f5646404aa64e5d97269b6447affdd872292`.
- `v1.0-retrospective-audit` remains `3f0ae550de04fb905252e8eaac692c8290d63edb`.
- No PR, merge, force-push, or frozen-ref modification occurred.
- Run `47326872470` failed at the aggregate parity-gate helper due to one-level-shallow traversal of the validation/test metric mapping; it uploaded no artifact and is not accepted. The correction was limited to the aggregate gate traversal and its synthetic fixture. Run `47327137360` is the successful clean real-data execution.

**Remediation result: THREE AUDIT BLOCKERS CLOSED BY INDEPENDENT EVIDENCE.**  
**Reviewer 1 / Independent Delta Audit: VERIFIED (PASS — Artifact 15837551928).**  
**Reviewer 2 sign-off: APPROVED.**  
**Owner acceptance: ACCEPTED.**  
**Formal status: PHASE C3 CLOSED.**


---

## Final owner-authorized closure — Package C3 and completion of Phase C

**Closure authorization:** Owner decision received after the independent read-only delta audit (PASS, 4/4) and Reviewer 2 final approval.  
**Required base HEAD:** 6612fa0777b154a91490af22e419f08f1604b24f.  
**Authorized branch:** feat/mdm-v1.1-gate-aware-primary-set-a.  
**Permitted change:** this governance log only; one documentation-only commit.  
**Execution boundary:** no code, tests, workflows, MDM contracts, prior result JSONs, or other documents changed; no new workflow run, PR, merge, force-push, or history rewrite.

### Final provenance and artifact acceptance

The accepted execution chain is:

- Executed commit: 337a9a1d3e348bed8ce16f075d4fcc38026f4912.
- GitHub Actions run: 47327137360 — success.
- C3 artifact: 15837551928.
- Artifact ZIP SHA-256: 775ec20075b8ff79e27678ab70a3bd7b86409effc03ba18bcfd573b9c3e12976.
- C3 JSON SHA-256: 588beb3f83699dbbb07e5f7542168df5e5df8c67582fe9e95e4112116b914d93.
- Artifact contains exactly two healthy members: layer3_c3_aci_delayed_feedback_v1_5.json and run_manifest.json.
- Raw ZIP/TXT members: zero. MC1–MC5: NOT_RUN. timestamp_values_persisted: false.
- The documentation-only closure commit is a direct child of the executed commit and changes this governance log only.

The four prior JSON members from locked C2 Artifact 15827310449 were independently hash-checked and all values in c2_reference.prior_json_sha256 match:

| Prior result | SHA-256 |
|---|---|
| v1.1 | 4ac7b12f2903eeaa4d5b6b26f31637afe5bf7b9ef35457519e192f5d010a9668 |
| v1.2 | 1dcefc1e897fb105bd9a095e1d2b953b2f91ea9efaa0b4697c6b7e1039f9c00c |
| C1 v1.3 | 6b361c1cd7dc137c6b6e38001fe9306f5bf50ab087faf18cc3627f391ec6881a |
| C2 v1.4 | d21a66adf252a23e585595b0c8e73980524f7e38e56d51a17c7317008788ac72 |

Owner acceptance includes the dedicated two-member C3 artifact packaging, the four independently checked C2 prior-result hashes, and the intentional exclusion of MC1–MC5.

### Delta-audit evidence and numerical invariance

- Partial_2026 has 39 terminal continuous-stream Rolling-50 windows (t=671..709) and 39 within-partition Reset diagnostic windows for every one of 320 configurations: 12,480 persisted windows per view, 24,960 total across the two Partial_2026 views. Each view retains per-window coverage and mean set size plus min/mean/max summaries.
- The complete T=709 continuous stream retains 660 Rolling-50 windows per configuration.
- Across all 64 gamma=0 configurations, all five static parity mismatch counters (alpha_t, k_t, q_t, status, prediction_set) are zero. refit_parity_verified is true; provenance_probability_sha256 is present.
- Train OOF refit parity is tolerance-based, not bitwise: maximum absolute delta is 2.220446049250313e-16 for each model, within the 1e-10 tolerance. Macro-F1 and Balanced Accuracy invariance checks passed 16/16.
- Against prior Artifact 15836625538, all 320/320 configurations were compared: 14,400 shared computed numeric values and 1,920 Reset metrics had zero differences; zero shared numeric values were deleted. The authorized additions are diagnostic/control fields only.
- The immediate-feedback bound is named “Algebraic Cumulative Miscoverage Bound under Immediate Feedback”; it applies only at zero feedback delay and is not extended to positive delays or described as a classical exchangeable finite-sample marginal coverage guarantee.
- The 100% full-set rate and mean set size 8 observed for gamma=0.05 with 180-day delay are recorded as set-saturation warnings, not recovery of informative prediction sets.

### Partial_2026 — 39-window continuous-stream reference summary

Reference setting: gamma=0.01, delay=0; each entry summarizes the 39 terminal continuous-stream Rolling-50 windows.

| Model | Score | alpha | Coverage min / mean / max | Mean set size min / mean / max |
|---|---|---:|---|---|
| CatBoost | LAC | 0.10 | 0.82 / 0.8503 / 0.88 | 4.44 / 4.5682 / 4.74 |
| CatBoost | LAC | 0.05 | 0.90 / 0.9215 / 0.94 | 5.92 / 6.0677 / 6.16 |
| CatBoost | RAPS | 0.10 | 0.84 / 0.8697 / 0.90 | 4.74 / 4.8072 / 4.90 |
| CatBoost | RAPS | 0.05 | 0.84 / 0.8703 / 0.90 | 6.14 / 6.3579 / 6.64 |
| Random Forest | LAC | 0.10 | 0.86 / 0.8697 / 0.90 | 5.68 / 5.9528 / 6.22 |
| Random Forest | LAC | 0.05 | 0.90 / 0.9138 / 0.94 | 6.46 / 6.6221 / 6.74 |
| Random Forest | RAPS | 0.10 | 0.84 / 0.8538 / 0.88 | 5.12 / 5.2097 / 5.30 |
| Random Forest | RAPS | 0.05 | 0.92 / 0.9267 / 0.94 | 6.44 / 6.5651 / 6.70 |

Interpretation boundary: these are descriptive rolling-window results for the observed Partial_2026 stream. They do not establish nominal marginal coverage under delayed feedback. At alpha=0.10, the mean rolling coverage ranges from 0.8503 to 0.8697 across the listed arms, with mean set sizes from approximately 4.57 to 5.95. At alpha=0.05, mean coverage ranges from 0.8703 to 0.9267, with larger mean sets in the listed arms. The gamma=0.05 / 180-day saturation finding above remains an operational warning.

### Final approvals and closure state

- Reviewer 1 / Independent Delta Audit: VERIFIED (PASS — Artifact 15837551928).
- Reviewer 2 sign-off: APPROVED.
- Owner acceptance: ACCEPTED.
- Package C1: CLOSED.
- Package C2: CLOSED.
- Package C3: CLOSED.
- Locked model pair: catboost and random_forest.
- Authorized predictor set: 12 READY predictors only.

**Formal Package C3 status: PHASE C3 CLOSED.**  
**Formal Phase C status: PHASE C COMPLETE (C1, C2, C3 ALL CLOSED).**

### Immutable references and continuing restrictions

- main remains pinned at 34b8f5646404aa64e5d97269b6447affdd872292.
- v1.0-retrospective-audit remains pinned at 3f0ae550de04fb905252e8eaac692c8290d63edb.
- The feature branch closure is documentation-only; no other path is in scope.
- Mondrian corrections, hyperparameter tuning, model reselection, CROSSING promotion, promotion of the 16 DESIGN_CANDIDATE fields, and any merge to main remain NOT AUTHORIZED.
- No unresolved sign-off placeholders remain in the current governance state.
