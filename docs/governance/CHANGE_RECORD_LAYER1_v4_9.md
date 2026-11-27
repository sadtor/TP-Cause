# Layer 1 v4.9 — Change Record

**Status:** Authorized isolated validation run; no Layer 1 lock is granted by this record.  
**Base:** Commit `1521233f3faf97e24cadacfc0e72db4905ea72f6` on `feature/layer1-v4.8`.  
**Execution branch:** `run/tmp-v4.9-validation`.  
**Prior versions:** v2.3, v2.4, v4.7, and v4.8 remain immutable and are not edited.

## Purpose

Apply the previously reviewed Layer 1 decisions in a new, versioned v4.9 package, correct the policy metadata NaN issue, preserve the full v4.8 validator baseline, and execute an isolated validation against the same 2,071-record PHMSA snapshot.

## Versioned files

1. `04_Addendum/DF_feature_decision_addendum_v2_5_draft.csv`
   - Preserves v2.4 and carries the approved 13 row updates.
   - Keeps `ACCIDENT_PRESSURE`, `ACCIDENT_PSIG`, and `GAS_ODORIZED_IND` unchanged.
   - Excludes the two valve-type fields, `EXTRA_THICK_WALL_IND`, `PHMSA_RESTRICTION_IND`, and `EXCESSIVE_DEBRIS_IND` from Primary A/B.
   - Marks the eight E7/E8 children as `SET_A_CONDITIONAL` with `conditional_gate_reviewed_impl_constraints`.

2. `05_Scripts/other_audit_scripts/regenerate_tp_cause_layer1_batches_v2_4.py`
   - Preserves the v2.3 generator.
   - Regenerates Batch 1 only.
   - Enforces exactly 95 Part J fields, each with `pre-event_cause_gated`, `EXCLUDE`, and `resolved_exclude_target_dependent_reporting_gate`.
   - Does not regenerate Batch 2. The isolated workflow stages the byte-verified Batch 2 ZIP from the v4.8 artifact, whose recorded SHA-256 is `d998a8de5312fd5e14d56a3a331e9cd177c160dca330a039f569507c31d1cfa6`.

3. `05_Scripts/reconcile_layer1_unified_v4_9.py`
   - Uses Addendum v2.5.
   - Synchronizes the `EXTRA_THICK_WALL_IND` and `PHMSA_RESTRICTION_IND` policy decisions with Addendum v2.5.
   - Normalizes omitted policy `era_shift_flag` values to empty strings before validation and metadata comparison; `INCOMPAT_COMMOD_IND=TRUE` is preserved.
   - Adds 22 v4.9 tests without deleting or modifying any of the 34 baseline source-validator tests (P1–P14 and N1–N20). P5, P6, and P9 remain intact.
   - Updates output directory and manifest stage to v4.9.
   - Keeps `layer1_locked=false`.

4. `docs/governance/CHANGE_RECORD_LAYER1_v4_9.md`
   - Records the scope, decisions, safeguards, and validation requirements.

5. `.github/workflows/v4-9-layer1-validation.yml`
   - Isolated push-triggered workflow restricted to `run/tmp-v4.9-validation`.
   - Downloads the previously verified raw PHMSA source artifact and the immutable v4.8 baseline artifact.
   - Stages the exact v4.8 Batch 2 archive and verifies its prior SHA-256.
   - Runs the additive 135-test suite, regenerates Batch 1, executes v4.9 reconciliation, verifies output hashes, and compares v4.9 against v4.8.

## E7/E8 conditional-child semantics

The eight reviewed fields remain conditional candidates; this is not a blanket conversion of their raw values to binary features.

- E7 parent: `INTERNAL_INSPECTION_IND`; eligible parent value is `NO`.
- E8 parent: `OPERATION_COMPLICATIONS_IND`; eligible parent value is `YES`.
- Downstream-only derived states: `YES`, `UNCHECKED_OR_UNREPORTED_ELIGIBLE`, and `NOT_APPLICABLE_OUT_OF_GATE`.
- A blank or invalid parent must remain `GATE_UNKNOWN_PARENT`.
- A blank child in an eligible parent group must not be converted to `NO`.
- Unknown child values remain distinct (`CHILD_UNKNOWN_VALUE`).
- These derived states are not inserted as synthetic columns into the 621-field Layer 1 audit matrix.

## Part J decision

All 95 Part J fields are excluded from Primary A/B because the reporting gate depends on post-event `CAUSE` and `ITEM_INVOLVED` (Pipe/Weld). Raw values remain available for descriptive or secondary analyses after label observation. Part J blanks are not converted to `NO`, and no `NOT_APPLICABLE` values derived from the target gate are introduced into the primary feature matrix.

## Test and run invariants

- Baseline validator tests: 34 unchanged.
- v4.9 additive tests: 22.
- Existing CR-01 tests: 22 unchanged.
- Existing F-01–F-08 regression/integration tests: 57 unchanged.
- Verified full suite in Run `45978643082`: 135 tests; 135 passed, 0 failed.
- Raw ZIP SHA-256 must remain `68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782`.
- Raw TXT SHA-256 must remain `3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05`.
- Raw record count: 2,071; named columns: 621; physical positions: 623; row-length anomalies: 0.
- No training, model fitting, or calibration is run in this workflow.
- The Run `45978643082` report computed `human_review_complete=true` from the reconciler's machine-checkable completeness conditions; this is a pipeline status, not a human signature or independent human attestation.
- The same report computed `ready_for_layer1_lock=true`; this is readiness evidence only and does not itself authorize or activate the lock.
- Formal human review/sign-off and explicit authorization to lock Layer 1 remain pending. `manifest.layer1_locked=false` is mandatory and was verified in the Run.
- No writes are made to `main`, `feature/layer1-v4.8`, raw data, or any prior versioned source file.

## Approval boundary

This record documents the scope of the authorized temporary validation only. It records the successful technical validation in Run `45978643082`, but does not constitute a human signature or approval to lock Layer 1. The machine-derived `human_review_complete=true` and `ready_for_layer1_lock=true` values are not substitutes for the user's formal sign-off and explicit lock authorization.


## Unresolved risks and human sign-off boundary

### DAG candidate edges — 11 remain unverified

The v4.9 report records `dag_candidate_unverified_edges_n=11`. These edges remain explicitly `CANDIDATE_UNVERIFIED`; the current validation does not claim that their exact source-form wording has been independently verified. Based on the candidate-edge inventory and the Layer 1 set assignments:

| Group | Count | Child fields | Current primary-model status |
|---|---:|---|---|
| D6 / D12 post-event impact fields | 4 | `FATAL_INJURE_CAUSE`, `FISH_AQUATIC_IMPACT_IND`, `BIRDS_IMPACT_IND`, `TERRESTRIAL_IMPACT_IND` | Set C; outside Primary A/B |
| F1 / F2 post-event drug-testing counts | 4 | `NUM_EMPLOYEES_TESTED`, `NUM_EMPLOYEES_FAILED`, `NUM_CONTRACTORS_TESTED`, `NUM_CONTRACTORS_FAILED` | Set C; outside Primary A/B; numeric consistency is checked in its separate rule layer |
| E2a / E7 / E8 free-text detail fields | 3 | `MOP_CFR_SECTION_DETAILS`, `INTERNAL_INSPECTION_DETAILS`, `INSPECT_COMP_DETAILS` | EXCLUDE; outside Primary A/B |
| **Total** | **11** | **11 candidate child fields** | **0 in Primary A/B** |

Accordingly, these 11 unverified candidate edges do not introduce a child field into Primary Set A or Set B in this v4.9 matrix. This is a scope statement, not approval of the candidate edges: exact PDF/source wording should be checked before relying on these edges for downstream Set C or descriptive dependency interpretations. The v4.9 artifact's `layer1_dag_setA_dependency_review.csv` is empty.

### Run evidence and reproducibility record

- GitHub Actions Run: `45978643082`
- Run commit: `4e48074fdd463fb6fe4651eb482049eeb59f6edb`
- Execution branch: `run/tmp-v4.9-validation`
- Artifact: `tp-cause-v4-9-full-layer1-validation` (Artifact ID `15187903466`)
- Artifact ZIP SHA-256: `7c1984257f136f84bf641c772f6352703dd603d8c49822ca957eef5b7370a236`
- `manifest.json` SHA-256: `b857dae5b2e7e0cb57e6c9c43c8f360b03b44e0fcb5193664741f6bcae2dab97`
- The 18 output files listed in the Manifest were independently SHA-256 checked against their actual artifact bytes for this run.

#### Input and staged-file SHA-256

| Input / staged file | SHA-256 |
|---|---|
| Raw PHMSA ZIP | `68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782` |
| Raw PHMSA TXT | `3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05` |
| Batch 1 generated ZIP | `4142f030d3b1ee9cebc46e47f27c6e6c9cefe6b85440ee614cdefccaf4386e7f` |
| Immutable Batch 2 ZIP | `d998a8de5312fd5e14d56a3a331e9cd177c160dca330a039f569507c31d1cfa6` |
| Addendum v2.5 CSV | `e30581aaacae7f8a5ada2914b66d42775f2a95b8f130824f0748e14653951c4f` |
| Parts D–F dependency DAG v2.2 | `be6e8f8f1d79f95deab0df947e15d84c88135c2ae267ab38e7a8bd8bd47e435a` |
| Gate anomaly resolutions | `133d2d7daa07f255b805a3d4be0bedfb1a90c3a615c0537db3385169623d9f4a` |
| Numeric anomaly resolutions | `172650dd5ea969bd7d32cacbda4c91612f2f21ba3d828cef97cefa27a86d7dac` |
| Reconciler v4.9 source SHA-256 | `a1db153781a4409dc678130e6037033ba52c77eee495c619a45458248f7797c0` |

#### Manifest output SHA-256

| Output file | SHA-256 |
|---|---|
| `layer1_audit_fields_not_in_raw.csv` | `3be3ff4f3d24080aa15980cec12f6fc09f7398e234db7ef1ca17f7689035a71e` |
| `layer1_dag_candidate_edges.csv` | `48376548f3e4d024e108a45e6a613423fcb06a1cd1400f69a3f9ef494aac5f76` |
| `layer1_dag_cycle_edges.csv` | `d21f457880ba6d691d7858420fa60c90178126d6810e640c38037b79a2de136c` |
| `layer1_dag_eligible_blank_summary.csv` | `a1c4c52daf5bd0fc7764cc217b89a1b2b07bc05b4f8d199d3a195fca67911440` |
| `layer1_dag_record_gate_anomalies.csv` | `b894921f2ab87f7ebf9c02851e483564805a7821fcc860c566dde42e73390f15` |
| `layer1_dag_semantic_references.csv` | `d6d19dce87db2168d658c084a6c0a7ea497da21d6957dbc9c1d780ee00132aea` |
| `layer1_dag_semantic_rule_anomalies.csv` | `01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b` |
| `layer1_dag_setA_dependency_review.csv` | `01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b` |
| `layer1_gate_anomaly_stale_resolutions.csv` | `01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b` |
| `layer1_merge_audit_report.json` | `67bacba3e4d45750a27c90c505cbedbea7332e466e8a6d9a70359d4ec8e1d9a3` |
| `layer1_metadata_differences.csv` | `563f73d11e484348375f2c215b3106e2b557c06d341a83994efd633d5b08fc14` |
| `layer1_numeric_anomaly_stale_resolutions.csv` | `01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b` |
| `layer1_numeric_validation_anomalies.csv` | `01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b` |
| `layer1_raw_fields_not_in_audit.csv` | `3be3ff4f3d24080aa15980cec12f6fc09f7398e234db7ef1ca17f7689035a71e` |
| `layer1_raw_row_length_anomalies.csv` | `01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b` |
| `layer1_source_conflicts.csv` | `01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b` |
| `layer1_unified_feature_matrix_621.csv` | `f8f546acd5166d678c8ba7a66f2de2fada6ebca1aa50d04f553d935fcd0a3b68` |
| `layer1_unresolved_items.csv` | `0b46b614c3e83e2bb679addc73cd741ad21c5c719ad7f89a424d6be10525966e` |

These hashes are the evidence for Run `45978643082`; they are not asserted to be the hashes of a later rerun. The post-documentation rerun must compare all 18 output hashes against this baseline before reproducibility can be claimed.

### Temporary workflow and proposed PR scope

The file `.github/workflows/v4-9-layer1-validation.yml` is a temporary branch-validation workflow only. It must not be included in the permanent PR or copied to `main` or `feature/layer1-v4.8`.

The proposed permanent PR scope is exactly these four files:
1. `04_Addendum/DF_feature_decision_addendum_v2_5_draft.csv`
2. `05_Scripts/other_audit_scripts/regenerate_tp_cause_layer1_batches_v2_4.py`
3. `05_Scripts/reconcile_layer1_unified_v4_9.py`
4. `docs/governance/CHANGE_RECORD_LAYER1_v4_9.md`

No PR, merge, Layer 1 lock, or training authorization is granted by this change record.
