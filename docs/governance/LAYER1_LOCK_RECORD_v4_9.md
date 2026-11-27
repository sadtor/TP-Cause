# TP-Cause — Layer 1 Formal Lock Record v4.9

**Governance status:** `layer1_locked=true`  
**Lock date:** 2026-11-27  
**Project owner / human signatory:** Sadegh Torfi  
**Signature mode:** Explicit human sign-off and execution authorization issued in the TP-Cause project conversation on 2026-11-27. This is a recorded human declaration, not a cryptographic signature.

## 1. Scope and immutable basis

- Permanent branch: `feature/layer1-v4.9`
- Branch commit immediately before this lock record: `dc2e2e986ba41c1d31ff6b56f8a83003f409ae12`
- v4.8 / Layer 1 baseline commit: `1521233f3faf97e24cadacfc0e72db4905ea72f6`
- The v4.9 permanent branch was created directly from the v4.8 baseline and contained exactly the four approved permanent files before this record was added.
- The three core v4.9 source files are not modified by this lock action:
  1. `04_Addendum/DF_feature_decision_addendum_v2_5_draft.csv`
  2. `05_Scripts/other_audit_scripts/regenerate_tp_cause_layer1_batches_v2_4.py`
  3. `05_Scripts/reconcile_layer1_unified_v4_9.py`

## 2. Human sign-off of technical validation evidence

The project owner confirms the recorded v4.9 validation evidence for:

| Run | Artifact ID | Artifact |
|---|---:|---|
| `45978643082` | `15187903466` | `tp-cause-v4-9-full-layer1-validation` |
| `45981924857` | `15190106341` | Follow-up v4.9 validation artifact |

The sign-off records the following results:

- Both runs passed the 135-test v4.9 suite (135/135).
- The 17 CSV output files compared between the two runs were byte-for-byte identical.
- Structural comparison of `layer1_merge_audit_report.json` found the observed difference limited to the changing `run_id`; no other structural/content difference was identified.
- The first run's 18 manifest output hashes were independently checked against the actual artifact bytes.
- The final reported reconciliation had `unresolved_items_n=0`, `blocking_errors=[]`, and zero unresolved Gate and Numeric anomalies.
- The reported raw snapshot contained 2,071 records, 621 named columns and 623 physical positions, with no ragged rows.

This sign-off concerns the recorded validation results and repeatability of the outputs. It is not a claim that every methodological decision has been independently proven scientifically, nor that every candidate DAG edge has been source-verified.

## 3. Explicit acceptance of the 11 unverified DAG candidate edges

The project owner explicitly accepts, for the purpose of this Layer 1 lock, the documented non-blocking risk represented by `dag_candidate_unverified_edges_n=11`.

The 11 edges remain in status `CANDIDATE_UNVERIFIED` and are grouped as follows:

| Group | Count | Fields / interpretation |
|---|---:|---|
| D6 / D12 | 4 | `FATAL_INJURE_CAUSE`, `FISH_AQUATIC_IMPACT_IND`, `BIRDS_IMPACT_IND`, `TERRESTRIAL_IMPACT_IND` — post-event Set C |
| F1 / F2 | 4 | `NUM_EMPLOYEES_TESTED`, `NUM_EMPLOYEES_FAILED`, `NUM_CONTRACTORS_TESTED`, `NUM_CONTRACTORS_FAILED` — post-event Set C |
| E2a / E7 / E8 | 3 | `MOP_CFR_SECTION_DETAILS`, `INTERNAL_INSPECTION_DETAILS`, `INSPECT_COMP_DETAILS` — free-text EXCLUDE |

Acceptance of this risk does **not** verify, approve, or change the status of any of these edges. All 11 remain explicitly unverified in the project records. Based on the v4.9 feature matrix, none is a child in Primary Set A/B. Exact source/PDF wording must be checked before these edges are relied upon in downstream Set C or descriptive dependency interpretations.

## 4. Authoritative governance lock state

This file is the independent governance record for the formal Layer 1 lock decision:

```yaml
layer1_version: v4.9
layer1_locked: true
lock_date: 2026-11-27
human_sign_off: true
dag_candidate_unverified_edges_n: 11
dag_candidate_unverified_edges_accepted_as_risk: true
training_status: STOPPED
```

The historical validation artifacts and their manifests are immutable evidence of the state at execution time. In particular, the historical `manifest.layer1_locked=false` values are not rewritten and remain unchanged. The machine-derived `human_review_complete=true` and `ready_for_layer1_lock=true` fields in the validation report are readiness/completeness outputs; they are not the human signature. This independent record documents the subsequent human decision.

## 5. Training and downstream boundary

- `Training` remains **STOPPED**.
- No model fitting, calibration, conformal calibration, or training-data generation is authorized by this lock.
- Entry into Layer 2 requires a separate explicit project instruction.
- The 11 unverified DAG edges must not be silently treated as verified during downstream work.

## 6. Protected branches and pending Git operations

- `feature/layer1-v4.8` must remain at `1521233f3faf97e24cadacfc0e72db4905ea72f6` and remain untouched.
- `main` must not be merged or otherwise modified as part of this lock.
- The temporary branch `run/tmp-v4.9-validation` is intentionally retained pending separate authorization after local backup verification.
- An Annotated Tag named `layer1-v4.9-locked` is intended to identify the final lock-record commit.
- A PR to `main` is authorized only after its actual diff is confirmed to contain only the four permanent v4.9 files and this lock record, with no temporary workflow or unrelated baseline/data files. The current comparison against `main` exposes additional paths, so PR creation is deferred until that scope issue is resolved.
- No merge is authorized by this record.

## 7. Approval declaration

I, Sadegh Torfi, as project owner and human reviewer, explicitly approve the recorded v4.9 technical validation evidence, accept the documented non-blocking risk of the 11 still-unverified DAG candidate edges for the Layer 1 boundary, and authorize the formal governance state `layer1_locked=true` under the safeguards stated above.

**Recorded:** 2026-11-27  
**Human signatory:** Sadegh Torfi  
**Decision:** Layer 1 v4.9 formally locked; Training remains STOPPED.
