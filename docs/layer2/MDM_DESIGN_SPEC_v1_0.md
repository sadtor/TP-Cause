# TP-Cause — Model Design Matrix (MDM) Design Specification v1.0

**Document status:** DESIGN APPROVED — SPEC COMPLETE; PRIMARY SET A v1.0 OWNER-APPROVED / LOCKED (33 FIELDS) — DESIGN ONLY  
**Project:** TP-Cause  
**Target:** PHMSA Gas Transmission & Gathering Incident `CAUSE`  
**Parent specifications:** `docs/layer2/LAYER2_DESIGN_AND_AUDIT_SPEC_v1_0.md`; `docs/governance/METHODOLOGY_DECISIONS_L2_v1_0.md`  
**Layer 1 basis:** v4.9 formal lock record, dated 2026-11-27  
**Design authority:** Project owner authorization in the TP-Cause project conversation, 2026-11-27  
**Implementation status:** NOT AUTHORIZED  
**MDM materialization / preprocessing / fitting / CV / calibration / conformal fitting / SHAP / training:** NOT AUTHORIZED

---

## 1. Purpose, scope, and precedence

This document specifies the future Layer 2 Model Design Matrix (MDM) contract. It defines how approved Layer 1 feature decisions are translated into model-ready feature views, how missingness and conditional gates are represented, how model-family preprocessing is isolated within temporal folds, which candidate estimators are in scope, and which audit artifacts must exist before any model fitting is separately authorized.

This is a design document only. It does not create a feature matrix, transform source records, fit a transformer, instantiate or fit an estimator, generate predictions, execute CV, fit a probability calibrator, fit conformal scores, compute SHAP values, or train a model.

### 1.1 Precedence

1. The Layer 1 v4.9 lock record and its locked output artifacts govern feature eligibility, temporal classification, set assignment, and approved gate/anomaly decisions.
2. `METHODOLOGY_DECISIONS_L2_v1_0.md` governs the exact eight-class target mapping, class-index order, temporal OOF calibration, conformal procedures, SHAP output spaces, and I/O guard architecture.
3. The parent Layer 2 specification governs all other temporal partitions, model-family scope, feature-set intent, and evaluation boundaries.
4. This MDM specification adds implementation-facing contracts only. It must not silently revise any upstream decision.

If the locked Layer 1 output required to resolve a field-level decision is unavailable or cannot be identity-verified, the field is blocked from the primary MDM. A source CSV with a `_draft` filename is not, by itself, proof of final eligibility; the v4.9 lock record and corresponding validated output artifact must be used together.

### 1.2 Non-authorization boundary

The following remain prohibited until separately authorized by the project owner:
- implementing `src/tp_cause/io_guard.py`;
- materializing or exporting any MDM dataset;
- running any data transformation or preprocessing fit;
- running expanding-window CV or hyperparameter search;
- fitting models, probability calibrators, conformal quantiles, or ACI state;
- computing SHAP values or selecting models from empirical results;
- modifying Layer 1, raw data, source archives, manifests, symlinks, or protected branches.

---

## 2. Source, row, target, and temporal contracts

### 2.1 Source identity and record universe

The locked Layer 1 record describes the raw PHMSA snapshot as 2,071 records, 621 named columns, and 623 physical positions, with no ragged rows in the signed-off v4.9 validation evidence. These figures are acceptance expectations to be rechecked against the exact source identity at a future authorized run; they are not permission to load or transform the data now.

The canonical record key is `REPORT_NUMBER` only if the locked source contract confirms uniqueness at the analysis-record grain. If duplicate report numbers or multiple supplemental records exist, the exact row-grain resolution must follow the approved Layer 1 record-selection policy; MDM must not deduplicate by intuition.

Required preconditions for a future run:
- verify the raw archive and member SHA-256 values against the approved source identity record;
- verify the expected member name and schema;
- assert exactly 2,071 selected analysis rows and 621 named columns, or stop and require owner review if the source differs;
- assert the chosen record key is non-null and unique at the selected row grain;
- retain a row-level lineage key to reconcile every MDM row to exactly one selected source record;
- never use `REPORT_NUMBER`, row order, file order, or source identifiers as predictive features.

### 2.2 Target contract

The target is the exact raw `CAUSE` field. The only permitted mapping is the fixed eight-class map in `METHODOLOGY_DECISIONS_L2_v1_0.md`. The future MDM must reference the single authoritative `class_index_map.json`; it must not create a second independently maintained class order.

Before any future MDM materialization:
- preserve the raw target value for audit;
- distinguish null, blank, whitespace variants, and unexpected values;
- fail closed on any value outside the exact eight-string allow-list;
- map to class IDs and indices only through the approved map;
- assert the complete eight-column probability contract in downstream estimator adapters, including folds with absent training classes.

The target, target-derived labels, target explanations, and all proxies of the target are never features.

### 2.3 Temporal partitions

The MDM row manifest must carry the approved temporal partition assignment derived from `IYEAR`:

| Partition | Years | Role |
|---|---|---|
| Train | 2010–2017 | Model development and expanding-window CV |
| Validation | 2018–2020 | Out-of-time probability evaluation and conformal calibration, after all model choices are frozen |
| Test_1 | 2021–2022 | First untouched temporal generalization test |
| Test_2 | 2023–2025 | Second untouched temporal generalization test |
| Partial_2026 | 2026 | Partial-period descriptive/evaluation holdout; not a full-year equivalent |

Expected aggregate checks include Train = 985, Validation = 377, and Partial_2026 = 88 based on the accepted project records. Test_1 and Test_2 row counts must be read from the locked temporal audit and independently reconciled; they must not be guessed or inferred by subtraction in code.

The primary expanding-window CV schedule within Train remains the approved annual schedule (OOF years 2014, 2015, 2016, 2017). The secondary two-year rolling-window sensitivity schedule remains as already specified. MDM must not redefine either schedule.

---

## 3. Feature-set contract

### 3.1 Primary Set A

Primary Set A is the only feature view eligible for the primary pre-event prediction question.

A source field may enter Primary Set A only when all of the following hold:
1. the v4.9 locked feature matrix assigns it to the primary Set A / eligible state;
2. its temporal availability is approved as pre-event, not merely its form-part label;
3. it is not an identifier, administrative field, target proxy, post-event field, Part J field, free text, or otherwise excluded field;
4. its reporting-lifecycle availability is sufficiently established for the intended prediction time;
5. any structural gate and anomaly policy is resolved and represented in the locked Layer 1 evidence;
6. its schema/type and value domain can be validated without using Validation or Test labels.

The authoritative Layer 1 v4.9 output identity has been verified and registered in `docs/audits/LAYER1_V4_9_OUTPUT_IDENTITY_AND_PRIMARY_SET_A_LOCK.md`. The identity tuple is: Run `45978643082`, Artifact ID `15187903466`, Artifact ZIP SHA-256 `7c1984257f136f84bf641c772f6352703dd603d8c49822ca957eef5b7370a236`, Manifest SHA-256 `b857dae5b2e7e0cb57e6c9c43c8f360b03b44e0fcb5193664741f6bcae2dab97`, and `layer1_unified_feature_matrix_621.csv` SHA-256 `f8f546acd5166d678c8ba7a66f2de2fada6ebca1aa50d04f553d935fcd0a3b68`. The follow-up run and its artifact/Manifest identities are recorded in the same audit record. The historical matrix and Manifest are immutable; their execution-time `pending_final_lock` / `layer1_locked=false` values are not rewritten.

**Owner decision (2026-11-28):** the following exact ordered 33 fields are approved and locked as Primary Set A, sourced from the digest-verified v4.9 matrix:
```text
COMMODITY_RELEASED_TYPE
ON_OFF_SHORE
ONSHORE_STATE_ABBREVIATION
FEDERAL
LOCATION_TYPE
CROSSING
BRIDGE_CROSSING_IND
BRIDGE_TYPE
RAILROAD_CROSSING_IND
RAILROAD_TYPE
ROAD_CROSSING_IND
ROAD_TYPE
WATER_CROSSING_IND
WATER_TYPE
WATER_DEPTH
WATER_SUBTYPE
CROSSING_100_FEET
OFF_WATER_DEPTH
OFF_ACCIDENT_ORIGIN
OFFSHORE_STATE_ABBREVIATION
OFFSHORE_COUNTY_NAME
OCS_TYPE
OFF_AREA_ACCIDENT_TYPE
PIPE_FACILITY_TYPE
SYSTEM_PART_INVOLVED
CLASS_LOCATION_TYPE
COULD_BE_HCA
DETERMINATION_METHOD
PIR_RADIUS
MOP_PSIG
PRESSURE_RESTRICTION_IND
PIPELINE_FUNCTION
SCADA_IN_PLACE_IND
```

The owner decision supersedes the matrix's historical `decision_status=pending_final_lock` for current governance disposition; it does not alter the matrix bytes. The field-specific conditions in the audit record are binding: `PIR_RADIUS` and `MOP_PSIG` are accepted under an explicit domain assumption of pre-incident asset-specification availability, not empirical proof of historical availability; the `2010` / `20110008` inconsistency must be documented. `PIPELINE_FUNCTION` requires model-family-specific unseen-category handling and temporal drift reporting for `TYPE C GATHERING`. `COULD_BE_HCA` and `DETERMINATION_METHOD` retain typed missingness; the reported 158 populated / 1 blank for `DETERMINATION_METHOD` must reconcile, and no eligible blank may be converted to `NO`.

The exact membership is now locked. This does not waive per-field type/domain/normalization checks, fold-local preprocessing, leakage checks, or any other MDM acceptance criterion. Any discrepancy between this list and the digest-verified v4.9 matrix is a hard stop and requires a versioned owner decision.

### 3.2 Conditional Set A

Conditional Set A is a separately identified sensitivity view, not part of the Primary Set A baseline by default. It may be constructed only after field-level gates, temporal availability, and missingness semantics are confirmed by the locked Layer 1 output and this specification.

The v4.9 addendum records eight E7/E8 select-all child fields as conditional candidates:

**E7 children (parent gate: `INTERNAL_INSPECTION_IND == NO`):**
- `DIAMETER_CHANGE_IND`
- `UNSUITABLE_MAINLINE_IND`
- `TIGHT_MITERED_IND`
- `OTHER_RESTRICTIONS_IND`
- `OTHER_INSPECTION_IND`

**E8 children (parent gate: `OPERATION_COMPLICATIONS_IND == YES`):**
- `LOW_OP_PRESSURE_IND`
- `LOW_FLOW_IND`
- `OTHER_COMPLICATIONS_IND`

The parent fields `INTERNAL_INSPECTION_IND` and `OPERATION_COMPLICATIONS_IND` are themselves conditional Set A candidates and must be treated as distinct predictors, not conflated with their child fields. Other conditionally eligible fields, such as `LENGTH_SEGMENT_ISOLATED`, remain governed by their own locked field-specific constraints; they are not automatically included merely because they are conditional.

**Implementation hold:** all eight E7/E8 child fields listed below and both parent fields (`INTERNAL_INSPECTION_IND`, `OPERATION_COMPLICATIONS_IND`) remain conditional and excluded from any finalized model input list until the authoritative v4.9 validated output is digest-verified and its field-level gate definitions, allowed parent values, anomaly resolutions, and temporal availability constraints are explicitly recorded. The current names and parent-child relationships are recorded as candidates from the v4.9 change record; this paragraph does not independently certify the executable gate rules. The exact candidate list, gate-rule version, source artifact identifier, and source SHA-256 must be captured in `mdm_schema_manifest.json`. Any later change to the list or rules requires a new version and digest, a documented change record, and renewed review; silent mutation is prohibited.\n\nFor every gated child, the only permitted downstream derived state vocabulary is:
- `YES`: child explicitly selected/affirmed;
- `UNCHECKED_OR_UNREPORTED_ELIGIBLE`: parent gate is valid and active, but the child is blank;
- `NOT_APPLICABLE_OUT_OF_GATE`: parent gate is valid and the child is structurally outside the applicable gate;
- `GATE_UNKNOWN_PARENT`: parent gate is blank, invalid, contradictory, or unresolved.

Never map a blank child to `NO`. Never infer `NOT_APPLICABLE` from a blank child alone. Preserve the raw parent and child values and a reason code for every derived state. Derived encodings are downstream MDM transformations only; they must not be written back into Layer 1 outputs.

A conditional feature enters an authorized sensitivity MDM only after:
- parent gate value normalization is explicitly specified;
- all known out-of-gate anomalies are reconciled to the accepted v4.9 resolution record;
- blank/invalid parent states are handled as `GATE_UNKNOWN_PARENT`;
- temporal availability and extractability before the event are supported;
- feature support by Train fold and by temporal evaluation partition is reported;
- the owner separately approves inclusion of the Conditional Set A view.

### 3.3 Set B and Set C

- Set B is incident-stage / at-event exploratory analysis only. It must not be merged into the primary pre-event Set A model. Any Set B study requires a separate estimand statement and leakage review.
- Set C is post-event, consequence, investigation, detection/response, or other post-incident information. It is excluded from all predictive feature matrices in this project unless a separately approved research question explicitly changes the prediction-time estimand.

### 3.4 Hard exclusion list

The following are excluded from Primary Set A and Conditional Set A:

1. **Target and target-derived fields:** `CAUSE`, `CAUSE_DETAILS`, `ROOT_CAUSE_CATEGORY`, `ROOT_CAUSE_TYPE`, any direct or indirect target-derived field, and any feature whose value encodes the reported cause.
2. **All Part J fields:** all 95 Part J columns, without exception.
3. **All post-event / Set C fields:** including consequences, injuries, fatalities, costs, release quantities, investigation conclusions, post-incident tests, detection/response outcomes, and post-event narrative/details.
4. **At-event / incident-stage fields:** excluded from Primary Set A even if they are complete; examples include at-event pressure/status and initial detection/identification fields assigned to Set B.
5. **Identifiers and administrative/reporting fields:** report identifiers, supplemental identifiers, operator IDs/names/contact details, report dates, report type, report receipt dates, and similar administrative metadata unless a separately approved non-predictive grouping role is explicitly defined.
6. **Free-text fields:** all narrative, details, comments, and free-text explanation fields, including any text that may contain post-event investigation or explicit cause statements.
7. **Era-shift / reporting-regime proxies:** any field excluded by the locked Layer 1 era-shift decision, including fields with no support in Train or strong form-version/reporting-lifecycle dependence.
8. **Unresolved temporal-availability fields:** including valve-type fields for which structural gating and reporting-lifecycle availability were not established in the v4.9 decision.
9. **Fields marked excluded, pending, unresolved, or conditional without the required approval:** no field may be promoted by this document or by a downstream analyst's judgment.

The prefix-based leakage rules (including the previously identified G/J/K/I families) remain in force as specified by Layer 1 and the parent Layer 2 specification. Prefix rules are a minimum guard, not a substitute for field-level review. The MDM builder must also use the locked explicit field exclusions and reject any field whose name or lineage indicates target derivation.

---

## 4. Missingness, structural gates, and invalid values

### 4.1 Missingness is a typed state, not a single NaN category

The raw source value must be preserved. Before imputation or encoding, each eligible field must be assigned a missingness state using only documented field semantics and approved gate rules.

Minimum state taxonomy:
- `OBSERVED_VALID`: a value is present and passes its declared type/domain checks;
- `STRUCTURAL_NOT_APPLICABLE`: a documented, valid gate proves the field is not applicable;
- `ELIGIBLE_BUT_BLANK`: the field is applicable, but no value is reported;
- `GATE_UNKNOWN_PARENT`: applicability cannot be determined because the parent gate is missing, invalid, or unresolved;
- `INVALID_OR_OUT_OF_DOMAIN`: a nonblank value fails the declared domain/type rule;
- `NOT_IN_SOURCE_SCHEMA`: the field is absent from the source schema, which is a schema failure rather than ordinary row-level missingness.

No generic imputer may collapse these states before the gate-aware representation is constructed.

### 4.2 Gate-aware encoding rules

For a categorical gated child, encode the approved state vocabulary as explicit categories, subject to train-fold-only encoder fitting. For a numerical gated child, preserve the raw numeric value and carry separate gate/missingness indicators; do not use a numeric sentinel that can be mistaken for a real measurement.

The gate state must be derived from the approved parent-child rule, not inferred from correlations or observed co-occurrence alone. A child blank is `STRUCTURAL_NOT_APPLICABLE` only when the parent gate explicitly establishes that state. If the parent is blank or invalid, use `GATE_UNKNOWN_PARENT`.

For non-gated fields, a blank remains `ELIGIBLE_BUT_BLANK` unless an independently approved field-specific rule proves another interpretation. Do not label every NaN as `NOT_APPLICABLE`.

### 4.3 No target-informed missingness decisions

Missingness semantics, gate rules, category mappings, and invalid-value handling must be determined from the source schema, Layer 1 decisions, and training-partition data-quality checks—not from associations with `CAUSE`, Validation labels, or Test labels. If a data-quality rule requires target labels to define feature eligibility, it is prohibited.

---

## 5. Fold-isolated preprocessing architecture

### 5.1 General rule

Every learned preprocessing component must be fitted strictly on the training portion of the relevant temporal fold. For the primary expanding-window OOF procedure, this means `fit` only on that outer fold's historical `Train_fold` rows (and, where nested/inner temporal selection is used, only on the inner-training rows for that inner split). The corresponding outer OOF year, inner validation block, project `Validation` (2018–2020), `Test_1`, `Test_2`, and `Partial_2026` may only be transformed using components already fitted on the applicable training rows; none may be used to fit or refit a transformer, imputer, scaler, encoder, category grouper, feature selector, or other learned preprocessing component. The final model's preprocessing may be fitted on the full approved Train partition only after model design and hyperparameters are frozen, and never on project Validation or Test data.

This applies to:
- imputation statistics;
- scaling parameters;
- category vocabularies and rare-category grouping;
- feature selection or variance filters;
- text/vectorization components, if ever separately authorized;
- learned missingness encoders;
- any data-dependent transformation.

The same isolation applies to hyperparameter selection, early stopping, feature selection, and model-family selection as specified by the temporal OOF cross-fitting rules in the methodology addendum.

No transformer may be fitted on the full 2,071-row dataset before splitting. No preprocessing statistics may be computed using Validation, Test_1, Test_2, or Partial_2026.

### 5.2 Logistic Regression

Proposed pipeline, subject to package/version pinning and future empirical verification:

- Numeric: gate-aware state construction first; then `SimpleImputer(strategy="median", add_indicator=True)` for eligible ordinary numeric missingness; `StandardScaler` fitted on the fold training rows.
- Categorical: explicit missing/gate states; `OneHotEncoder(handle_unknown="ignore")`; rare-category grouping via a preregistered `min_frequency` or a value selected only inside the permitted Train-fold procedure.
- Estimator: regularized multiclass `LogisticRegression` with L2 penalty and an explicitly documented solver/multiclass configuration.

The imputer must not convert structural absence into an ordinary median-imputed value. Gate-aware states must be represented before ordinary imputation.

### 5.3 Random Forest

Proposed pipeline:

- Numeric: gate-aware state construction; median imputation with missingness indicators for ordinary missing values.
- Categorical: explicit gate/missing states followed by one-hot encoding with a declared unknown-category policy.
- Estimator: `RandomForestClassifier`.

Do not assume native NaN support across scikit-learn versions. The selected scikit-learn version must be pinned and its estimator behavior tested before implementation.

### 5.4 XGBoost, LightGBM, and CatBoost

Native missing-value handling is estimator- and version-specific; it is not a blanket guarantee for all feature types.

- **XGBoost:** numeric NaNs may use the estimator's documented default missing-value direction. Categorical handling must use the exact supported categorical interface/version and explicit category typing; otherwise use a controlled encoding fitted on the fold training data.
- **LightGBM:** numeric missing values may use native handling under documented settings. Categorical columns require stable fold-local category encoding and must respect LightGBM's categorical value constraints. Do not pass arbitrary string categories without a validated adapter.
- **CatBoost:** numeric missing-value behavior may be native; categorical missing values require a supported categorical representation (for example, an explicit string sentinel) rather than assuming floating NaN is accepted as an ordinary categorical value.

For all three:
- pin library versions and categorical/missing-value settings;
- validate behavior on a small synthetic contract test before any project data run;
- do not impose ordinal integer codes on nominal categories unless the estimator explicitly treats them as categorical;
- preserve a mapping from transformed columns back to original source fields;
- fit any learned category mapping on the fold training partition only.

### 5.5 Pipeline and adapter separation

A common conceptual interface is required, but the project must not force all model families through an identical transformer if that would change their intended missing-value or categorical semantics.

Each adapter must expose:
- input schema and source-feature lineage;
- fold-local fit/transform boundary;
- transformed feature names and source-field mapping;
- category and missing-value policy;
- estimator class order;
- probability output aligned to the fixed eight-class map;
- software/library versions and deterministic settings.

The model-family adapters must be independently tested for identical row identity and target alignment, not identical transformed matrix shape.

---

## 6. Candidate model basket and selection

### 6.1 Candidate estimators

The design-stage candidate basket is:

1. `DummyClassifier(strategy="prior")` — mandatory prior-probability baseline;
2. `LogisticRegression` — regularized linear baseline;
3. `RandomForestClassifier` — bagging / nonlinear tree baseline;
4. `XGBoost`;
5. `LightGBM`;
6. `CatBoost`.

The five substantive model families already specified by Layer 2 remain in scope. This document does not pre-emptively remove any of them based on runtime, convenience, or observed results. The three boosting implementations are separate candidates, not an ensemble by default. No ensemble is authorized by this specification.

### 6.2 Primary and secondary selection metrics

For model-family and hyperparameter comparisons conducted within the approved Train-only temporal expanding-window procedure:

- **Primary selection metric:** multiclass Log Loss, using the fixed eight-class universe and verified probability-column order.
- **Secondary probability metric:** multiclass Brier Score, computed with a documented fixed-class convention.
- **Supporting classification metrics:** Macro-F1 and Balanced Accuracy.
- Report per-fold results and dispersion; do not report only a pooled mean.
- Accuracy alone is insufficient for model selection under class imbalance.

The final metric hierarchy must remain consistent with the calibration protocol in `METHODOLOGY_DECISIONS_L2_v1_0.md`. Any change in the primary selection metric requires a methodological amendment before examining Validation/Test results.

### 6.3 Model choice for SHAP

The maximum of two models for SHAP analysis remains governed by the methodology addendum. Selection must use Train-only CV evidence and the preregistered criteria, led by Log Loss and supported by Macro-F1 where specified. Validation and Test results must not be used to choose which models receive SHAP analysis.

### 6.4 Search and tuning boundaries

- Hyperparameter search is limited to Train and the approved temporal CV schedule.
- Any nested/inner temporal selection required to preserve truly cross-fitted OOF predictions must be confined to each outer fold's training years.
- Validation is not a tuning set.
- Test_1, Test_2, and Partial_2026 are never used for tuning, feature selection, model selection, calibration selection, or threshold selection.
- Early stopping must use a temporally valid inner partition contained within the outer training years; the outer OOF year cannot drive early stopping.
- Search spaces, budgets, random seeds, package versions, and selection rules must be preregistered and recorded. The exact versions of Python and every relevant library (at minimum scikit-learn, XGBoost, LightGBM, CatBoost, and SHAP when used), plus platform/runtime metadata and estimator/preprocessor configuration, must be recorded in the MDM execution manifest and associated with each generated artifact by version and digest. Version changes create a distinct execution environment and require compatibility tests; results from different environments must not be silently pooled or treated as directly reproducible.

---

## 7. MDM artifacts and acceptance gates

The following are required deliverables of a future separately authorized MDM build. Listing them does not create or authorize them.

| Artifact | Required content |
|---|---|
| `mdm_schema_manifest.json` | source identity, source schema digest, Layer 1 lock/version and output digest, selected row grain, feature-set IDs, ordered field lists, types, gate/missingness policy versions, target-map reference, temporal partition rules, software versions |
| `mdm_row_manifest.csv` | one row per selected source record; source row key, `IYEAR`, partition, target validity status, feature-view eligibility; no predictive use of identifiers |
| `mdm_feature_dictionary.csv` | one row per feature; raw source field, Layer 1 assignment/status, temporal class, type, domain, gate parent/child relation, missingness state policy, exclusion/eligibility rationale, transformed lineage |
| `mdm_exclusion_audit.csv` | every source column and explicit reason for inclusion/exclusion/deferment; explicit check for Part J, target relatives, post-event, Set B, identifiers, free text, era-shift, unresolved fields |
| `mdm_gate_audit.csv` | parent-child rules, raw values, anomaly resolution references, derived-state counts, unknown-parent counts, out-of-gate populated values, and row-level reconciliation |
| `mdm_quality_report.json` | row/column counts, duplicate/missing key checks, target-value audit, partition reconciliation, schema checks, type/domain violations, missingness taxonomy counts, feature constants, rare/unseen categories, leakage checks |
| `mdm_feature_lineage.json` | exact mapping from each model input to raw source field(s) and any deterministic gate-aware derived representation |
| `class_index_map.json` | the single authoritative class map required by the methodology addendum; MDM manifest records its version and digest rather than defining a competing order |

### 7.1 Mandatory acceptance checks

A future MDM build cannot be accepted unless all checks below pass or are explicitly resolved by the owner:

1. **Source identity:** raw archive/member digest matches the approved source identity record.
2. **Row universe:** exactly 2,071 selected rows at the approved grain, unless a documented source change is owner-approved.
3. **Schema:** expected 621 named columns and exact required fields; schema drift fails closed.
4. **Row lineage:** every MDM row maps to exactly one source row; no silent drop, duplication, or reorder without a manifest mapping.
5. **Temporal partitions:** `IYEAR` assignment reconciles to the approved year ranges and accepted partition counts; no row crosses partitions.
6. **Target:** exact eight raw target strings only; all indices match the single class map.
7. **Feature membership:** every feature has an explicit locked Layer 1 eligibility decision; no unresolved or excluded field enters a primary view.
8. **Leakage:** zero target-derived, Part J, post-event, Set B, identifier, or prohibited free-text columns in Primary Set A.
9. **Gate semantics:** no child blank is converted to NO; no structural N/A is assigned without an approved parent-gate condition; all unknown parent cases remain explicit.
10. **Missingness:** raw values and state counts reconcile; no blanket imputation precedes missingness classification.
11. **Fold isolation:** preprocessing specifications are executable as fold-local pipelines; no global fit or full-data statistic is used.
12. **Constants and support:** constant features and sparse/unseen categories are reported per training fold. A requirement of “zero constant columns” is not imposed as an artificial success criterion; any constant feature must be documented and handled by a deterministic fold-local rule.
13. **Reproducibility:** configuration, package versions, deterministic seeds, ordered fields, and artifact digests are recorded.
14. **No side effects:** no source file, raw archive, Layer 1 artifact, manifest, symlink, or protected branch is modified.

### 7.2 Fail-closed conditions

Stop and request owner review if:
- source identity or locked Layer 1 output cannot be verified;
- a field's Layer 1 eligibility or temporal availability is ambiguous;
- a target value is outside the approved map;
- row identity, row count, or partition assignment fails reconciliation;
- a conditional gate has unresolved parent state or unreviewed anomaly;
- an unexpected column enters the feature view;
- a transformer would need to fit outside the applicable training fold;
- the library version does not support the declared missing/categorical behavior;
- any acceptance check is bypassed or downgraded without an explicit decision record.

---

## 8. Required design decisions still open before implementation

This document deliberately leaves the following items as implementation blockers rather than inventing answers:

1. The precise raw-value normalization and valid-domain rules for each of the 33 locked Primary Set A fields.
2. The per-field numeric/categorical type contract, including date/time and spatial fields if any are approved.
3. The exact Conditional Set A sensitivity-analysis estimand and any future owner decision to include its fields.
4. Pinned versions and verified compatibility settings for scikit-learn, XGBoost, LightGBM, CatBoost, and SHAP.
5. The exact model hyperparameter search spaces and nested temporal selection design required to preserve valid OOF predictions.
6. The implementation contract for handling absent classes in a training fold while preserving the fixed eight-class probability output.

These are not invitations to infer missing information. They are explicit prerequisites for a future implementation authorization.

---

## 9. Review checklist for Reviewer #2

Reviewer #2 is requested to assess, without executing code:

- consistency with Layer 1 v4.9 lock and the exact v4.9 feature matrix;
- correctness of Primary vs Conditional Set A separation and the eight E7/E8 child fields;
- validity of the missingness/gate state machine;
- leakage exclusions and prediction-time estimand;
- correctness of fold-local preprocessing for all model families;
- compatibility caveats for native missing and categorical handling;
- alignment of candidate models and selection metrics with the approved Layer 2 methodology;
- completeness and testability of MDM artifacts and fail-closed acceptance gates;
- any remaining statistical, software, or governance blockers.

Reviewer approval of this document would approve the design only. It would not authorize `io_guard.py`, MDM materialization, preprocessing execution, CV, calibration, conformal fitting, SHAP, or model training.

---

## 10. Governance status

**Current status:** DESIGN APPROVED — SPEC COMPLETE; PRIMARY SET A v1.0 OWNER-APPROVED / LOCKED (33 FIELDS) — DESIGN ONLY.

- Layer 1 v4.9 remains locked and unchanged.
- Layer 2 methodology addendum remains owner-approved.
- G01 Overall and G04 Overall remain unresolved as recorded in the governance index.
- MDM design is owner-approved as SPEC COMPLETE. The authoritative Layer 1 v4.9 output identity tuple is registered in `docs/audits/LAYER1_V4_9_OUTPUT_IDENTITY_AND_PRIMARY_SET_A_LOCK.md`, and the 33-field Primary Set A v1.0 list is owner-approved and locked subject to its recorded field-specific conditions.
- The eight E7/E8 child fields and two parent fields remain in Conditional Set A and excluded from the 33-field Primary Set A baseline; any future sensitivity use requires separate owner authorization and the recorded gate, missingness, anomaly, temporal-availability, and form-version-provenance controls.
- This owner decision approves the documented design only; it does not authorize `io_guard.py`, MDM materialization, preprocessing execution, CV, calibration, conformal fitting, SHAP, or model training.
- `io_guard.py` implementation is not authorized.
- Training remains STOPPED.
- Empirical validation remains PENDING.

**No execution authority is conferred by this document.**
