# TP-Cause Layer 2 Design & Audit Specification v1.0
## Approved — Design and Governance Specification

**Project:** TP-Cause
**Version:** 1.0
**Status:** Approved — Design Specification
**Approval basis:** Explicit human decisions recorded in the project conversation (2026-11-27)
**Layer 1 status:** LOCKED
**Training status:** STOPPED
**Model Design Matrix:** NOT AUTHORIZED
**Model fitting:** NOT AUTHORIZED
**Cross-validation execution:** NOT AUTHORIZED
**Random seed:** 42

---

## 1. Purpose and Scope

Layer 2 defines the methodological design, audit controls, and execution prerequisites for the future predictive analysis of PHMSA Gas Transmission and Gathering Incident Data.

The target is the reported PHMSA `CAUSE` category.

The project predicts reported incident classifications. It does not perform causal inference, identify physical root causes, or establish causal relationships between input variables and incident outcomes.

SHAP explanations, where later authorized, shall be interpreted as model-attribution results and not as causal evidence.

This specification does not authorize implementation, feature-matrix construction, model fitting, cross-validation, or training.

## 2. Governance and Separation of Responsibilities

The following governance conditions are mandatory:

1. Layer 1 v4.9 remains locked and immutable.
2. Layer 2 may define implementation and audit requirements but may not silently alter Layer 1 decisions.
3. Any proposed change to Layer 1 requires a separate formal Change Request or Methodology Clarification.
4. No model fitting, including Dummy Classifier fitting, is permitted without separate explicit authorization.
5. No Model Design Matrix, feature encoding, imputation, CV execution, or performance-based feature selection is permitted under the present authorization.
6. Training remains STOPPED.

The locked Layer 1 artifact and its governance records remain authoritative for Layer 1 feature decisions.

## 3. Analytical Unit and PHMSA Report Identifier

The operational analytical unit is:

**One unique PHMSA report record identified by `REPORT_NUMBER`.**

The inspected dataset contains:

- 2,071 report records;
- 2,071 nonblank `REPORT_NUMBER` values;
- 2,071 unique `REPORT_NUMBER` values;
- no duplicate `REPORT_NUMBER` values in the inspected dataset.

No records shall be deleted, merged, or deduplicated solely because of matching operator identifiers, event timestamps, NRC references, or narrative similarity.

### 3.1 Shared-timestamp audit

Four pairs of records sharing `OPERATOR_ID` and `LOCAL_DATETIME` were examined using the available 622-column comparison and incident narratives.

The evidence supports treating all eight records as distinct PHMSA report records. Some concern different pipeline assets within a shared operational episode. The physical-event independence of every pair, however, has not been established.

Therefore:

- 2,071 is the number of report records;
- it is not a verified count of 2,071 statistically independent physical incidents;
- common-event and multi-report dependence remains an explicit audit risk;
- no merging or deletion is authorized.

### 3.2 Temporal assignment

Occurrence time, represented by `IYEAR` and cross-checked against `LOCAL_DATETIME`, is the intended basis for temporal assignment.

`REPORT_RECEIVED_DATE` shall not replace occurrence time without a separately documented methodological justification.

The relationship between supplemental reports and their underlying physical incidents remains a limitation requiring careful interpretation.

## 4. Target Definition and Leakage Prevention

The prediction target is `CAUSE`.

The target shall be kept separate from all model input features.

The following controls apply:

- `CAUSE` is the target field and must never enter the predictor matrix.
- Direct target-derived fields, root-cause descriptions, cause details, and other post-label information are excluded from primary predictors.
- Strict leakage exclusions defined in Layer 1 remain binding.
- Fields whose reporting or availability is conditional on `CAUSE`, `ITEM_INVOLVED`, or other target-dependent reporting gates shall not be used as ordinary primary predictors.
- Missingness indicators must not be used to reconstruct information that is unavailable before the relevant prediction time.

The primary prediction task is classification of the reported `CAUSE`, not prediction of an independently verified physical failure mechanism.

## 5. Feature Governance and Model Input Controls

The Layer 1 v4.9 feature inventory and its decisions remain authoritative.

### 5.1 Set A Candidate fields

The 33 Set A Candidate fields have `primary_model_eligibility=ELIGIBLE` but retain `decision_status=pending_final_lock` in the relevant inventory.

They shall not be admitted into the primary allowed-feature set merely because the eligibility field says `ELIGIBLE`.

Their inclusion requires the applicable final adjudication and positive allow-list authorization.

### 5.2 Set A Conditional fields

The 16 Set A Conditional fields require their specified controls.

These include:

- five spatial fields;
- `LENGTH_SEGMENT_ISOLATED`;
- two E7/E8 parent indicators;
- eight E7/E8 child indicators.

Spatial fields require explicit treatment of geographic generalization and leakage risk.

Gate-dependent fields require correct parent-child logic and must not be treated as universally observed values.

### 5.3 Set B Candidate fields

The 32 Set B Candidate fields retain their resolved Layer 1 statuses.

Their use as sensitivity-only inputs is a Layer 2 policy and must not be represented as a verbatim Layer 1 rule.

The four `resolved_set_b_as_found` fields and 28 `resolved_set_b_c3_missingness_gate` fields must retain their respective availability and reporting-gate semantics.

### 5.4 Set B Exploratory fields

The 15 Set B Exploratory fields remain exploratory.

They shall not enter the primary feature set.

At-event failure-mode fields and other at-event fields must be reported separately from pre-event predictors.

### 5.5 Positive and negative feature gates

Before any future model construction, the implementation must verify both:

- Positive allow-list: every model input belongs to the authorized feature set.
- Negative exclusion: no forbidden, target-derived, post-event, or otherwise prohibited field enters the model input.

Formally:

`F_model_input ⊆ F_allowed`

and

`F_model_input ∩ F_forbidden = ∅`

The target remains a separate object:

`F_target = {CAUSE}`

A passing negative check alone is insufficient; positive authorization must also pass.

### 5.6 Gate-dependent child variables

The E7/E8 child variables must preserve their three-state semantics:

- `YES`;
- `UNCHECKED_OR_UNREPORTED_ELIGIBLE`;
- `NOT_APPLICABLE_OUT_OF_GATE`.

An unknown or invalid parent state must not be converted into a negative child value.

`GATE_UNKNOWN_PARENT` shall be retained as an explicit audit state where applicable.

A blank child value must never be automatically converted into `NO`.

## 6. Temporal Evaluation Design

### 6.1 Main temporal partitions

The locked temporal partition design is:

| Partition | Years | Intended role |
|---|---:|---|
| Train | 2010–2017 | Model development and internal temporal CV |
| Validation | 2018–2020 | Reserved calibration/evaluation role as specified below |
| Test_1 | 2021–2022 | First temporal generalization test |
| Test_2 | 2023–2025 | Later temporal generalization test |
| Partial | 2026 | Partial-period monitoring and descriptive reporting |

The role of each partition must be preserved. Test periods shall not be used for model selection or tuning.

### 6.2 Primary Internal CV

The primary internal CV design is annual expanding-window evaluation within Train:

| Fold | Training period | Validation year |
|---|---|---|
| 1 | 2010–2013 | 2014 |
| 2 | 2010–2014 | 2015 |
| 3 | 2010–2015 | 2016 |
| 4 | 2010–2016 | 2017 |

Each validation block is one year.

The proposed embargo is zero years (`Embargo = 0`), subject to the data-dependency and incident-linkage limitations documented in this specification.

This schedule is the primary proposed schedule for internal temporal model comparison and OOF prediction generation.

### 6.3 Two-year rolling-window sensitivity analysis

The governance clarification assigns `rolling_window_years=2` to a secondary sensitivity analysis.

As an explicit new operational definition for this sensitivity analysis, this means a two-year moving training window with one-year evaluation blocks:

| Fold | Rolling training period | Evaluation year |
|---|---|---|
| 1 | 2012–2013 | 2014 |
| 2 | 2013–2014 | 2015 |
| 3 | 2014–2015 | 2016 |
| 4 | 2015–2016 | 2017 |

This schedule is a sensitivity experiment only. It does not replace the primary expanding-window schedule.

If the two-year windows lack one or more target classes, the absent-class controls in Section 7 apply. Such folds must not be silently omitted or presented as fully comparable without qualification.

The rolling-window experiment is intended to examine sensitivity to older-data retention and possible temporal distribution shift. It is not a basis for changing the primary temporal partitions.

### 6.4 Governance clarification

The decision above formally resolves the recorded ambiguity between `Expanding-window` and `rolling_window_years=2` for Layer 2:

- annual expanding-window CV is primary;
- two-year rolling-window CV is sensitivity analysis.

The clarification shall be preserved in a separate governance record:

`METHODOLOGY_CLARIFICATION_CV_v1_0.md`

This record documents the interpretation and does not modify the locked Layer 1 artifact.

## 7. Fixed Eight-Class Target Universe and Absent-Class Handling

The intended target universe is the following eight PHMSA `CAUSE` categories:

1. Corrosion Failure
2. Equipment Failure
3. Excavation Damage
4. Incorrect Operation
5. Material Failure of Pipe or Weld
6. Natural Force Damage
7. Other Incident Cause
8. Other Outside Force Damage

The exact mapping from raw `CAUSE` values to these categories must be verified against official coding definitions and observed raw target values before any future execution.

No target category may be silently merged, dropped, or redefined.

### 7.1 Fixed output structure

All model outputs must use a fixed class order and an `N × 8` probability matrix.

The mapping from estimator-specific class order to the fixed project class order must be explicit and auditable.

### 7.2 Absent training classes

If class `c` has no observations in a training fold:

`n(c, train) = 0`

the fold/model must be flagged:

`ABSENT_TRAIN_CLASS`

The corresponding output column shall be mapped consistently with zero probability (`0`) for that unsupported class.

This zero represents the absence of model support in that fold. It is not evidence that the true probability of the class is zero.

No arbitrary epsilon shall be inserted and represented as an estimated probability.

### 7.3 Metric calculation

- The model-output probability for any class absent in training shall remain exactly `0` in all saved prediction arrays.
- Numerical clipping is permitted strictly inside the `Log-Loss` metric function using the TP-Cause project-specific fixed threshold (`eps = 1e-15`): each probability entry `p_{ik}` is clipped to `[eps, 1 - eps]` and each row is renormalized by dividing by `Σ_k clip(p_{ik}, eps, 1 - eps)` before evaluating `-log(p_{i, y_i})`.
- Clipped or row-renormalized probabilities are transient metric-internal values and shall never overwrite or be reported as model-generated probabilities.
- Multiclass `Brier Score` shall be computed directly from the unclipped model-output probabilities (preserving exact `0` entries for absent training classes), never from clipped probabilities.
- The fixed eight-class label universe must be passed explicitly to multiclass metric calculations wherever supported.
- If a class occurs in an evaluation block but is absent from the corresponding training fold, the resulting performance limitation must remain visible in the reported metrics. The absent-class flag, class support counts, and affected fold must be reported.

## 8. Probability Calibration

### 8.1 Primary reference

The uncalibrated model output is the primary reference:

`T = 1.0`

This decision preserves the independence of the Validation period, which is reserved for the conformal calibration role.

No probability calibrator shall be selected or tuned using Validation if Validation is being used for conformal calibration.

### 8.2 Temperature Scaling sensitivity analysis

Temperature Scaling is designated as a calibration sensitivity analysis, not as the primary model output.

The proposed temporal OOF generalization check is:

1. Generate raw OOF logits from the primary internal temporal folds.
2. Fit an intermediate temperature parameter using OOF predictions from 2014–2015.
3. Evaluate the unchanged parameter on OOF predictions from 2016–2017.
4. Compare calibrated and uncalibrated predictions using multiclass Log-Loss and multiclass Brier Score.

The proposed acceptance conditions for this sensitivity check are:

- `ΔLog-Loss < 0`
- `ΔBrier ≤ 0`

where:

`ΔMetric = Metric_calibrated − Metric_uncalibrated`

The multiclass Brier Score is defined as:

`Brier = (1/N) × Σᵢ Σₖ (pᵢₖ − yᵢₖ)²`

The averaging convention is micro-averaged over records, with equal record weighting and summation over the fixed eight-class universe.

### 8.3 Interpretation and limitations

Passing the temporal OOF check indicates that the fitted temperature showed the specified improvement on the later OOF period.

It does not establish that the same temperature transfers reliably to a final model trained on the complete 2010–2017 Train period.

If a temperature is subsequently fitted on all OOF predictions from 2014–2017 for sensitivity reporting, the resulting in-sample calibration fit must not be described as an independent performance evaluation.

No transfer guarantee or primary-model status is assigned to that temperature.

The uncalibrated output (`T = 1.0`) remains the primary reference.

### 8.4 Absent classes and calibration

Temperature Scaling shall not be treated as valid for a fold where the required finite logits or class support conditions are not met.

Any such limitation must be flagged and reported. The sensitivity check must not conceal absent-class limitations through arbitrary probability insertion.

## 9. Model Families

The predeclared candidate model families are:

- Logistic Regression;
- Random Forest;
- XGBoost;
- LightGBM;
- CatBoost.

The inclusion of a model family in this design specification does not authorize fitting or hyperparameter search.

Class weighting remains subject to the locked methodological decision and its calibration implications.

Any change in weighting strategy requires documented consistency with the governing methodology or a formal change record.

## 10. Conformal Prediction and Selective Classification

The planned conformal methods are:

- Split Conformal Prediction;
- Mondrian Conformal Prediction;
- RAPS;
- selective classification.

The nominal alpha levels are:

- 0.01;
- 0.05;
- 0.10.

The primary alpha level is 0.05.

### 10.1 Mondrian minimum-count rule

The recorded minimum-count rule is:

`ceil(1/alpha) − 1`

This gives:

| Alpha | Minimum count |
|---:|---:|
| 0.10 | 9 |
| 0.05 | 19 |
| 0.01 | 99 |

These values are computability floors, not guarantees of statistical stability or adequate coverage precision.

Class-specific support and uncertainty must be reported.

### 10.2 Calibration separation

Probability calibration and conformal calibration are distinct procedures.

The base model and its probability-output policy must be fixed before conformal scores are calculated.

Conformal calibration data must not be used to tune the base model, select features, choose hyperparameters, or select a probability calibrator.

Validation (2018–2020) remains reserved for its declared conformal calibration role.

### 10.3 RAPS preregistration

Before any RAPS execution, the following must be fixed and documented:

- nonconformity score definition;
- regularization parameter `lambda`;
- `k_reg`;
- class ordering;
- tie handling;
- quantile convention;
- absent-class behavior.

These settings must not be selected using Test_1 or Test_2.

## 11. Adaptive Conformal Inference

ACI is a separate continuous online experiment and must not be conflated with static split conformal prediction.

Before implementation, its protocol must define:

- prediction issuance time;
- label arrival time;
- delayed feedback;
- missing labels;
- out-of-order labels;
- update order;
- state initialization;
- state transfer between Test_1 and Test_2;
- treatment of partial 2026 observations.

Delayed-label feedback is a material limitation. An update must not occur before the corresponding label becomes available.

Static conformal and online ACI results must be reported separately.

## 12. SHAP Explainability and Stability

SHAP analysis is limited to a maximum of two models.

Model selection for SHAP must be based only on Train-period CV evidence and the predeclared selection criteria.

Validation, Test_1, and Test_2 shall not be used to select which models receive SHAP analysis.

The primary SHAP explanation space is:

`raw_logit_margin`

The background dataset selection must be reproducible using random seed 42 and documented.

Stability assessment should include:

- mean absolute SHAP feature ranking;
- Spearman rank correlation;
- Top-k Jaccard similarity;
- class-specific attribution analysis.

Raw SHAP magnitudes must not be compared naively across different model families.

Correlated predictors and model-specific attribution behavior must be acknowledged.

SHAP results are model explanations, not causal effects.

## 13. Audit Gates and Execution Preconditions

All pre-execution checks must be completed before any future training authorization is requested.

### G01 — Data integrity and analytical unit

Verify report-record identity, uniqueness, row counts, source provenance, and temporal fields.

Do not infer physical-event independence from unique report identifiers.

### G02 — Feature authorization and leakage

Verify both positive allow-list and negative forbidden-feature exclusion.

The target must remain separate from model inputs.

Gate-dependent variables must follow their parent-child rules.

### G03 — Temporal integrity

Verify the occurrence-year assignment, temporal partition boundaries, fold chronology, and any known cross-record dependencies.

Do not use report receipt date as a substitute for event occurrence year without documented justification.

### G04 — Target universe

Verify the raw target values against the eight-class mapping.

Report class frequencies and absent-class conditions without fitting models.

### G05 — Model and calibration protocol

Verify model-family definitions, class-weighting policy, probability-output conventions, and the separation of probability calibration from conformal calibration.

No model-fitting smoke test, including Dummy Classifier, is permitted before explicit authorization.

### G06 — Conformal protocol

Verify alpha levels, Mondrian minimum-count rules, calibration-data isolation, and RAPS preregistration requirements.

### G07 — Online ACI protocol

Verify delayed-feedback and state-update rules before any online experiment.

### G08 — Explainability protocol

Verify SHAP model-selection restrictions, explanation space, background selection, and stability metrics.

### G09 — Reproducibility

Preserve random seed 42 and record software versions, configuration, data provenance, and artifact hashes for any future authorized execution.

A gate must not be reported as passed unless its required evidence exists.

## 14. Reporting and Interpretation

All future results must distinguish:

- report-record counts from physical-incident counts;
- model performance from causal explanation;
- probability calibration from conformal calibration;
- static conformal prediction from online ACI;
- primary analysis from sensitivity analysis;
- observed evidence from unresolved assumptions.

Test_1 and Test_2 are temporal generalization periods and must not be used for model selection.

Partial 2026 observations must be clearly identified as incomplete.

Uncertainty, class imbalance, absent-class limitations, reporting-gate effects, and potential multi-report dependence must be disclosed.

## 15. Explicit Non-Authorization

Approval of this design specification does not authorize:

- construction of a Model Design Matrix;
- creation of a model-ready feature matrix;
- encoding or imputation;
- model fitting, including Dummy Classifier;
- hyperparameter optimization;
- cross-validation execution;
- probability calibrator fitting;
- conformal score fitting;
- SHAP computation;
- performance-based feature selection;
- modification of Layer 1;
- any further repository changes or commits beyond the explicitly authorized registration of these two governance documents on the dedicated Layer 2 documentation branch;

Each such activity requires separate explicit authorization.

## 16. Final Governance Status

`Layer 1 = LOCKED`

`Layer 2 Design Specification = APPROVED`

`Model Design Matrix = NOT AUTHORIZED`

`Model Fitting = NOT AUTHORIZED`

`CV Execution = NOT AUTHORIZED`

`Training = STOPPED`

The methodology is approved at the design and governance level only. Empirical validation remains pending.
