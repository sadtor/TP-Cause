# TP-Cause — Layer 1 v4.9 Output Identity Audit and Primary Set A Owner Decision

**Record status:** READ-ONLY IDENTITY AUDIT REGISTERED; PRIMARY SET A OWNER-APPROVED AND LOCKED — DESIGN / GOVERNANCE ONLY  
**Decision date:** 2026-11-28  
**Repository:** `sadtor/TP-Cause`  
**Consolidation branch:** `docs/project-records-consolidation-2026-11-27`  
**Layer 1 baseline:** v4.9 — formally locked; unchanged  
**Related specification:** `docs/layer2/MDM_DESIGN_SPEC_v1_0.md`  
**Related index:** `docs/governance/PROJECT_RECORDS_INDEX_2026_11_27.md`

---

## 1. Purpose and scope

This record registers the Reviewer #1 read-only audit of the authoritative Layer 1 v4.9 output identity and the project owner's explicit decision to lock the 33-field Primary Set A list. It does not modify or regenerate Layer 1 artifacts. The audit evidence below is recorded as reported by Reviewer #1 and reconciled with the existing Layer 1 v4.9 governance records; this governance record is not a new execution of the Layer 1 pipeline.

No raw data, Layer 1 source, validation artifact, manifest, symlink, or protected branch is modified by this decision.

## 2. Authoritative v4.9 artifact identity

### 2.1 Primary validation run

- GitHub Actions Run: `45978643082`
- Artifact ID: `15187903466`
- Artifact name: `tp-cause-v4-9-full-layer1-validation`
- Run commit: `4e48074fdd463fb6fe4651eb482049eeb59f6edb`
- Artifact ZIP size: 54,401 bytes
- Artifact ZIP SHA-256: `7c1984257f136f84bf641c772f6352703dd603d8c49822ca957eef5b7370a236`
- Manifest file: `manifest.json`
- Manifest SHA-256: `b857dae5b2e7e0cb57e6c9c43c8f360b03b44e0fcb5193664741f6bcae2dab97`
- Matrix file: `layer1_unified_feature_matrix_621.csv`
- Matrix size: 109,687 bytes
- Matrix SHA-256: `f8f546acd5166d678c8ba7a66f2de2fada6ebca1aa50d04f553d935fcd0a3b68`

Reviewer #1 reported that all 18 output files in this run's Manifest were independently checked against the artifact bytes by size and SHA-256, with 18/18 matches.

### 2.2 Independent follow-up run

- GitHub Actions Run: `45981924857`
- Artifact ID: `15190106341`
- Run commit: `c14ee2e3d59fd27ed387d359e932630469b6e8ec`
- Artifact ZIP SHA-256: `f0967e7862fc5d7b6834b63d99c7e5f117f8faede460d0c6bd6f242c701f7e70`
- Manifest SHA-256: `bf16eb732526aacc642e46f053626fabd8465135b52650f31435c61a41237f54`
- Matrix SHA-256: `f8f546acd5166d678c8ba7a66f2de2fada6ebca1aa50d04f553d935fcd0a3b68`

Reviewer #1 reported that all 18 outputs in the second run also matched its Manifest. The matrix and 16 other outputs were byte-identical across the two runs; the only reported content difference was the changing `run_id` in `layer1_merge_audit_report.json`. The two run-specific ZIP and Manifest digests differ as expected because the artifacts/manifests are run-specific.

### 2.3 Provenance and lock linkage

The Layer 1 v4.9 formal lock record identifies the permanent branch `feature/layer1-v4.9`, the pre-lock commit `dc2e2e986ba41c1d31ff6b56f8a83003f409ae12`, and the two validation runs above. Reviewer #1 reported matching Reconciler v4.9 Git blob identity across the execution and permanent-lock references, and a permanent lock commit `fa77d4241a8beed51adc2fe28608af1f7bcebe8f` with tag `layer1-v4.9-locked`.

The Layer 1 lock record explicitly distinguishes the recorded human sign-off from a cryptographic signature. No cryptographic signature is claimed by this record. The historical Manifest value `layer1_locked=false` remains unchanged; the subsequent formal governance lock is recorded separately as `layer1_locked=true`.

**Identity gate decision:** `PASS`. The three digests above are the authoritative identity tuple for the MDM's Layer 1 v4.9 source reference. The ZIP, Manifest, and matrix digests must be retained together with Run ID, Artifact ID, artifact name, file path, and the Layer 1 lock reference in any future MDM schema manifest.

## 3. Owner decision — Primary Set A locked

The project owner explicitly approves and locks the following 33 fields as Primary Set A, extracted in this exact order from `layer1_unified_feature_matrix_621.csv` with SHA-256 `f8f546acd5166d678c8ba7a66f2de2fada6ebca1aa50d04f553d935fcd0a3b68`:

1. `COMMODITY_RELEASED_TYPE`
2. `ON_OFF_SHORE`
3. `ONSHORE_STATE_ABBREVIATION`
4. `FEDERAL`
5. `LOCATION_TYPE`
6. `CROSSING`
7. `BRIDGE_CROSSING_IND`
8. `BRIDGE_TYPE`
9. `RAILROAD_CROSSING_IND`
10. `RAILROAD_TYPE`
11. `ROAD_CROSSING_IND`
12. `ROAD_TYPE`
13. `WATER_CROSSING_IND`
14. `WATER_TYPE`
15. `WATER_DEPTH`
16. `WATER_SUBTYPE`
17. `CROSSING_100_FEET`
18. `OFF_WATER_DEPTH`
19. `OFF_ACCIDENT_ORIGIN`
20. `OFFSHORE_STATE_ABBREVIATION`
21. `OFFSHORE_COUNTY_NAME`
22. `OCS_TYPE`
23. `OFF_AREA_ACCIDENT_TYPE`
24. `PIPE_FACILITY_TYPE`
25. `SYSTEM_PART_INVOLVED`
26. `CLASS_LOCATION_TYPE`
27. `COULD_BE_HCA`
28. `DETERMINATION_METHOD`
29. `PIR_RADIUS`
30. `MOP_PSIG`
31. `PRESSURE_RESTRICTION_IND`
32. `PIPELINE_FUNCTION`
33. `SCADA_IN_PLACE_IND`

The historical `decision_status=pending_final_lock` values in the immutable execution-time matrix are retained unchanged. They describe the matrix state at pipeline execution time and are superseded for current governance disposition by this later, explicit owner decision. The source CSV, Manifest, and artifact are not rewritten.

### 3.1 Field-specific conditions

**`PIR_RADIUS` and `MOP_PSIG` — explicit domain assumption**

The owner accepts these two fields into Primary Set A on the explicit domain assumption that they represent asset specifications available before the incident. This is an assumption adopted for the study's prediction-time estimand, **not empirical proof that the historical value was in fact available in an operational asset register before every incident**. The paper and data limitations must preserve this distinction. The two blank `PIR_RADIUS` values remain `ELIGIBLE_BUT_BLANK`; they are not imputed as zero or interpreted as structural absence by this decision.

The documented year/text inconsistency referring to 2010 alongside identifier `20110008` must be recorded as a source-note correction/clarification. It must not be silently edited in the immutable Layer 1 artifact.

**`PIPELINE_FUNCTION` — unseen temporal category**

The field remains in Primary Set A. The category `TYPE C GATHERING`, first observed in 2022 and absent from Train/Validation according to the audit, must be treated as an unseen-category / temporal-shift condition. The future model adapter must document and test the behavior separately for each model family. For estimators using one-hot encoding, `handle_unknown="ignore"` may be used where supported, but this does not imply the model has learned an effect for the unseen category. Report category support and temporal drift explicitly. No Validation/Test information may be used to fit category vocabularies or preprocessing.

**`COULD_BE_HCA` and `DETERMINATION_METHOD` — missingness**

Use the approved typed missingness taxonomy. The one blank `DETERMINATION_METHOD` value among 159 eligible records is `ELIGIBLE_BUT_BLANK`, not `NO`. Preserve the reported count of 158 populated / 1 blank for audit reconciliation. Any blank in `COULD_BE_HCA` must likewise retain its actual typed state; this decision does not permit blanket conversion of blanks to negative values.

## 4. Conditional Set A — E7/E8 remains outside the baseline

The following eight child fields and two parent fields remain in Conditional Set A and are excluded from the locked 33-field Primary Set A baseline:

**E7 children — parent `INTERNAL_INSPECTION_IND == NO`:**
- `DIAMETER_CHANGE_IND`
- `UNSUITABLE_MAINLINE_IND`
- `TIGHT_MITERED_IND`
- `OTHER_RESTRICTIONS_IND`
- `OTHER_INSPECTION_IND`

**E8 children — parent `OPERATION_COMPLICATIONS_IND == YES`:**
- `LOW_OP_PRESSURE_IND`
- `LOW_FLOW_IND`
- `OTHER_COMPLICATIONS_IND`

**Conditional parent fields:**
- `INTERNAL_INSPECTION_IND`
- `OPERATION_COMPLICATIONS_IND`

Any future sensitivity analysis using these fields requires separate owner authorization and, at minimum, runtime parent-scope checks, the approved four-state missingness/gate semantics, reconciliation against v4.9 anomaly resolutions, and explicit reporting of the unavailable historical form-version provenance. This record does not authorize that sensitivity analysis.

## 5. Remaining MDM design and evidence controls

The Primary Set A membership decision is closed. It does not waive the following implementation controls:

- Per-field type, valid-domain, normalization, and invalid-value contracts must be specified and validated before any authorized MDM build.
- Fold-local preprocessing and model-specific unseen-category behavior must follow the approved MDM and methodology specifications.
- `PIR_RADIUS` and `MOP_PSIG` must be disclosed as assumption-based pre-event asset attributes, not empirically verified historical availability.
- `PIPELINE_FUNCTION` support and drift must be reported by temporal partition and model family.
- Missingness counts and state assignments must reconcile without converting eligible blanks to `NO`.
- Any discrepancy between the locked field list in this record and the digest-verified v4.9 matrix is a hard stop and requires a versioned owner decision.

## 6. Non-authorization boundary

This decision and the identity audit do **not** authorize:

- implementing `src/tp_cause/io_guard.py`;
- MDM materialization or export;
- loading/transforming the raw PHMSA data for MDM construction;
- preprocessing execution or fitting any transformer;
- expanding-window CV, hyperparameter search, or model fitting;
- probability calibration fitting;
- conformal score/quantile fitting or ACI execution;
- SHAP computation or empirical model selection;
- training or empirical validation;
- changes to Layer 1, raw data, source archives, manifests, symlinks, or protected branches;
- any merge to `main`.

G01 Overall and G04 Overall remain `UNRESOLVED`. Training remains `STOPPED`. Empirical validation remains `PENDING`.

## 7. Approval declaration

The project owner approves the Layer 1 v4.9 identity tuple in Section 2 as the authoritative MDM source identity and explicitly locks the 33 ordered fields in Section 3 as Primary Set A, subject to the field-specific assumptions and controls recorded here. The owner confirms that the ten E7/E8 fields in Section 4 remain Conditional Set A and outside the primary baseline.

**Decision:** Primary Set A v1.0 — OWNER-APPROVED / LOCKED (33 fields)  
**Execution authority:** NONE beyond this governance decision  
**Next eligible work item:** design-only specification of the `io_guard.py` contract, subject to separate review; implementation remains unauthorized.
