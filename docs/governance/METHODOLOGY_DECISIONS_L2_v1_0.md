# TP-Cause — Layer 2 Methodology Decisions v1.0

**Document ID:** `METHODOLOGY_DECISIONS_L2_v1_0`  
**Status:** OWNER-APPROVED — GOVERNANCE ADDENDUM  
**Parent specification:** `docs/layer2/LAYER2_DESIGN_AND_AUDIT_SPEC_v1_0.md`  
**Related evidence:** `docs/audits/G04_TEMPORAL_DESCRIPTIVE_REAUDIT.md`  
**Date:** 2026-11-27  
**Layer 1:** LOCKED — unchanged  
**MDM:** NOT AUTHORIZED  
**Training:** STOPPED  
**Empirical validation:** PENDING

---

## 1. Purpose, authority, and precedence

This document records the approved Layer 2 methodological decisions for (1) the exact raw `CAUSE` mapping and class order, (2) class weighting and probability calibration, (3) split/Mondrian/RAPS/ACI conformal procedures, (4) SHAP output spaces and stability, and (5) the shared I/O guard boundary for future Layer 2 code.

It is a governance addendum to Methodology v1.0 and the Layer 2 Design & Audit Specification v1.0. It does not modify Layer 1, raw data, source scripts, manifests, symlinks, or the approved temporal partitions.

### 1.1 Explicit precedence and amendments

To avoid conflicting instructions across documents, the following precedence applies from the date of owner approval:

1. This addendum supplies the exact eight-class raw mapping and fixed class-index contract, supplementing Section 7 of the Layer 2 Design & Audit Specification.
2. This addendum replaces the probability-calibration protocol in Sections 8.1–8.4 of the Layer 2 Design & Audit Specification. In particular, the prior OOF-only sensitivity split (fit on 2014–2015 and evaluate on 2016–2017) is superseded by the pooled temporal-OOF calibration protocol in Section 3 below. The uncalibrated model remains a reported reference branch.
3. This addendum supplements Sections 10–11 of the Layer 2 Design & Audit Specification with explicit Split CP quantile, Mondrian support labels, RAPS parameter-selection, and idealized ACI simulation rules.
4. This addendum replaces the single universal SHAP output-space statement `raw_logit_margin` in Section 12 with the model-family-specific output-space and reconstruction requirements in Section 5 below.
5. The existing temporal partitions, primary annual expanding-window CV schedule, secondary two-year rolling-window sensitivity schedule, random seed 42, feature governance, and non-authorization restrictions remain unchanged unless separately amended.

No other provision of the parent specification is silently changed.

## 2. Target mapping and fixed class-index contract

### 2.1 Exact raw mapping

The eight raw PHMSA `CAUSE` strings shall be mapped one-to-one. The raw strings are preserved exactly; no abbreviation, normalization that changes meaning, merging, dropping, or inferred remapping is permitted.

| Internal ID | Fixed index | Exact raw `CAUSE` value |
|---|---:|---|
| `C01` | 0 | `EQUIPMENT FAILURE` |
| `C02` | 1 | `CORROSION FAILURE` |
| `C03` | 2 | `MATERIAL FAILURE OF PIPE OR WELD` |
| `C04` | 3 | `EXCAVATION DAMAGE` |
| `C05` | 4 | `NATURAL FORCE DAMAGE` |
| `C06` | 5 | `INCORRECT OPERATION` |
| `C07` | 6 | `OTHER OUTSIDE FORCE DAMAGE` |
| `C08` | 7 | `OTHER INCIDENT CAUSE` |

These exact values are supported by the owner-accepted raw-value table in `G04_TEMPORAL_DESCRIPTIVE_REAUDIT.md`. This mapping decision does not imply that G04 Overall or G01 has passed.

### 2.2 Single source of truth

A version-controlled `class_index_map.json` shall be the sole authoritative mapping and ordering contract for future Layer 2 implementation. Its logical content shall be equivalent to:

```json
{
  "mapping_version": "1.0",
  "target_field": "CAUSE",
  "classes": [
    {"id": "C01", "index": 0, "raw_value": "EQUIPMENT FAILURE"},
    {"id": "C02", "index": 1, "raw_value": "CORROSION FAILURE"},
    {"id": "C03", "index": 2, "raw_value": "MATERIAL FAILURE OF PIPE OR WELD"},
    {"id": "C04", "index": 3, "raw_value": "EXCAVATION DAMAGE"},
    {"id": "C05", "index": 4, "raw_value": "NATURAL FORCE DAMAGE"},
    {"id": "C06", "index": 5, "raw_value": "INCORRECT OPERATION"},
    {"id": "C07", "index": 6, "raw_value": "OTHER OUTSIDE FORCE DAMAGE"},
    {"id": "C08", "index": 7, "raw_value": "OTHER INCIDENT CAUSE"}
  ]
}
```

The JSON artifact is a future implementation deliverable; this document does not create that file or authorize MDM construction.

### 2.3 Mandatory mapping controls

Before any future MDM or model execution:

- Compare observed raw values against the exact eight-string allow-list.
- Report null, blank, whitespace-variant, and out-of-list values separately.
- Fail closed on any unexpected value; do not silently coerce it.
- Preserve the original raw `CAUSE` value alongside the internal class ID/index.
- Assert that indices are unique and contiguous from 0 through 7.
- Reconcile every estimator's `classes_` or equivalent class metadata to this map.
- Explicitly reorder every probability matrix to columns 0–7 before storage, metrics, calibration, conformal scoring, or SHAP class attribution.
- Test that every output has the fixed eight-column contract, including folds with absent training classes.

The class map, its version, and its SHA-256 digest must be recorded with future prediction artifacts.

## 3. Class weighting and probability calibration

### 3.1 Primary probability reference

The unweighted model is the primary reference branch for probability estimation and probability-quality evaluation. Its uncalibrated probabilities must be retained as a baseline.

The class-weighted model is a separate comparison branch. It must not replace or be conflated with the unweighted primary reference.

### 3.2 Class-weight definition and interpretation

The candidate inverse-frequency class weight is:

[
w_k = \frac{N_{\mathrm{train}}}{K_{\mathrm{present}}\,n_k}
]

where (N_{\mathrm{train}}) is the number of records in the relevant model-training data, (K_{\mathrm{present}}) is the number of classes represented in that training data, and (n_k) is the training count for class (k).

Weights must be computed from the applicable training partition only. No Validation or Test class counts may be used to calculate training weights.

For an idealized weighted probabilistic optimum under the corresponding weighted loss:

[
q(k\mid x)=
\frac{w_k p(k\mid x)}
{\sum_j w_j p(j\mid x)}
]

Thus weighted model probabilities are not automatically calibrated to the original population distribution.

### 3.3 Four separately reported branches

The following branches must remain distinct in configuration, prediction artifacts, and reporting:

1. **Unweighted + Temperature Scaling:** primary calibrated probability branch, subject to the temporal-OOF protocol below.
2. **Weighted:** weighted model's uncorrected probability output, reported as a comparison.
3. **Weighted + Prior Correction:** apply the analytical inverse-weight correction below, without claiming that it guarantees calibration.
4. **Weighted + Prior Correction + Temperature Scaling:** an additional comparison branch only if separately specified and evaluated without using Validation to refit or reselect the calibrator.

The prior correction is:

[
\hat p_{\mathrm{corr}}(k\mid x)=
\frac{q(k\mid x)/w_k}
{\sum_{j=1}^{K}q(j\mid x)/w_j}
]

This correction follows from the idealized weighted-optimum relationship. It is not a guarantee for finite, misspecified, or incompletely optimized models. The same weights used for model fitting must be used for correction. The corrected output must still be evaluated for probability quality.

### 3.4 Temporal OOF generation and expected count

The primary internal CV remains the annual expanding-window schedule within Train (2010–2017):

| Fold | Training years | OOF prediction year | Expected OOF records |
|---|---|---:|---:|
| Fold 2014 | 2010–2013 | 2014 | 142 |
| Fold 2015 | 2010–2014 | 2015 | 149 |
| Fold 2016 | 2010–2015 | 2016 | 96 |
| Fold 2017 | 2010–2016 | 2017 | 126 |
| **Total** | | **2014–2017** | **513** |

The expected total is 513 (= 985 Train records minus 472 records in the initial 2010–2013 training block). It is an expected count to be verified by machine checks, not a hard-coded assumption that overrides observed fold membership.

The following four controls are mandatory:

1. **Exactly one OOF prediction per eligible record:** every Train record in 2014–2017 must receive exactly one OOF prediction; no duplicate or missing OOF record is allowed.
2. **No self-training:** the model producing a record's OOF prediction must not have used that record in fitting, preprocessing learned from data, feature selection, or hyperparameter selection.
3. **Chronology:** each fold's training years must strictly precede its OOF year and match the approved expanding-window schedule.
4. **Partition isolation:** no Validation, Test_1, Test_2, or Partial 2026 record may enter OOF generation, fitting, or selection.

The expected 513 records must be reconciled to the actual report identifiers and fold-level counts before any calibrator is fitted.

**Cross-fitting requirement:** an OOF prediction is valid for calibration only if the held-out record's label has not influenced any data-dependent step that produced its prediction. This includes preprocessing statistics, feature selection, hyperparameter selection, early stopping, and model-family selection. If hyperparameters or other choices are selected using the same four validation blocks, the calibration OOF predictions must be generated with nested/inner temporal selection confined to each outer fold's training years, or with a fully preregistered configuration that did not use the held-out block. Reusing predictions from a model whose hyperparameters were selected using that same held-out block is not permitted as leakage-free OOF calibration data.

### 3.5 Temperature Scaling protocol

Temperature Scaling is the preferred first calibration method because it estimates one positive scalar parameter (T>0) over multiclass logits and has lower flexibility than class-specific or nonparametric calibrators.

For logits (z_k):

[
p_T(k\mid x)=
\frac{\exp(z_k/T)}
{\sum_j\exp(z_j/T)}
]

For each eligible model/branch, fit its temperature using only that branch's pooled temporal OOF predictions from Train (expected (n=513)). Do not fit, tune, select, or refit the temperature using Validation, Test_1, Test_2, or Partial 2026.

Because (T>0), within a given sample the ordering of class logits and the argmax class are preserved (apart from implementation-level numerical/tie behavior). Consequently, the predicted class and ordinary argmax Accuracy are preserved. However, the ranking of a particular class's probabilities across different samples can change; classwise ROC-AUC or PR-AUC may therefore change.

Temperature Scaling must be fitted separately for model families and probability branches; one model's temperature must not be transferred to another model.

If a final base model is later fitted on all Train records (2010–2017), the OOF calibrator is transferred from fold models trained on shorter historical windows to that final model. This creates a potential score-distribution transfer issue. Validation is the prespecified out-of-time assessment of that transfer. The calibrator must not be refitted or adjusted on Validation; poor transfer must be reported and addressed only through a separately approved methodological amendment.

### 3.6 Calibration evaluation and Validation role

After the base model and calibrator are fixed using Train-only procedures, Validation (2018–2020) has two declared roles:

1. **Out-of-time probability evaluation:** evaluate uncalibrated and calibrated probabilities using multiclass Log-Loss and multiclass Brier Score. Report both the absolute values and paired differences.
2. **Conformal calibration set:** use the same fixed model/calibrator to compute the conformal nonconformity scores and calibration quantiles described in Section 4.

This dual use does not authorize adaptive selection. No model, feature, hyperparameter, weighting policy, calibration method, temperature, RAPS parameter, or decision threshold may be selected or modified in response to Validation results if Validation is also used as the conformal calibration set.

Validation probability metrics are descriptive out-of-time evaluation on the declared calibration partition; they must not be described as a second independent test set. Test_1 and Test_2 remain untouched temporal generalization evaluations.

### 3.7 Calibration alternatives and restrictions

Temperature Scaling is the preferred first method. Vector Scaling or regularized Dirichlet Calibration may be considered only as predeclared Train-OOF comparisons with explicit regularization and sufficient evidence. They must not be selected by repeatedly inspecting Validation performance.

Unregularized multiclass Isotonic Regression is not part of the default protocol because of overfitting risk under the available class support. Any future proposal requires a separate methodological justification and owner approval.

### 3.8 Calibration reporting

For each branch report:

- raw and calibrated Log-Loss;
- raw and calibrated multiclass Brier Score, with the fixed eight-class universe;
- calibration method and fitted parameters;
- OOF counts by fold and class;
- Validation support by class;
- the difference between OOF calibration-fit performance and Validation out-of-time performance;
- all absent-class or numerical limitations.

A fitted temperature's performance on the same OOF records used to estimate it is not an independent estimate of generalization. Validation is the declared out-of-time evaluation partition, but no selection may be performed on it.

## 4. Conformal prediction, Mondrian support, RAPS, and ACI

### 4.1 Method roles and data separation

- **Marginal Split Conformal Prediction:** primary conformal baseline.
- **Mondrian Conformal Prediction:** class-conditional supplementary analysis.
- **RAPS:** supplementary regularized set-size analysis.
- **ACI:** separate online-style temporal simulation with idealized feedback.

The base model, feature pipeline, probability branch, and probability calibrator must be fixed before Validation conformal scores are computed. Validation is the conformal calibration set (D_{cal}); Test_1 and Test_2 are evaluation sets only.

Probability calibration and conformal calibration are distinct operations. The former estimates a probability transformation using Train OOF predictions; the latter estimates a nonconformity quantile using Validation.

### 4.2 Split Conformal quantile

For (n) calibration scores (s_1,\ldots,s_n), sorted in ascending order, use:

[
k=\left\lceil(n+1)(1-\alpha)\right\rceil
]

and:

[
\hat q =
\begin{cases}
s_{(k)}, & k\le n,\\
+\infty, & k>n.
\end{cases}
]

The finite-quantile condition is:

[
k\le n
\iff
n\ge \left\lceil\frac{1}{\alpha}\right\rceil-1.
]

Thus the minimum counts for a finite split-conformal quantile are:

| Alpha | (n_{min}(\alpha)) |
|---:|---:|
| 0.10 | 9 |
| 0.05 | 19 |
| 0.01 | 99 |

This is a computability floor, not a guarantee of stable empirical coverage, narrow uncertainty, or useful prediction-set size.

The implementation must use the stated order-statistic convention directly. It must not rely on an undocumented library default quantile interpolation rule.

### 4.3 Mondrian class-wise support labels

For each class, (n) is the number of correctly labeled examples of that class in the conformal calibration set, and:

[
r_{tail}=n+1-k.
]

Apply the following mutually exclusive reporting policy:

| Status | Exact condition | Required label |
|---|---|---|
| Quantile non-finite / below computational floor | (k>n), equivalently (n<n_{min}(\alpha)) | `UNAVAILABLE — INSUFFICIENT CALIBRATION SUPPORT` |
| Minimum floor met but support is fragile | (n\ge n_{min}(\alpha)) and ((r_{tail}\le2\;\text{or}\;n<30)) | `LOW_SUPPORT_WARNING` |
| Support passes the project's reporting floor | (n\ge30) and (r_{tail}\ge3) | `AVAILABLE` |

`LOW_SUPPORT_WARNING` is a conservative project reporting label, not a new conformal guarantee or a formal confidence interval. Even `AVAILABLE` does not imply that class-conditional coverage has been empirically validated or that exchangeability necessarily holds.

For Validation's accepted G04 counts, `OTHER INCIDENT CAUSE` has (n=9). At alpha 0.10, (k=9) and (r_{tail}=1), so its status is `LOW_SUPPORT_WARNING`; at alpha 0.05 and 0.01, its status is `UNAVAILABLE`. The G04 table reports that at alpha 0.01, seven of eight classes are below the finite-quantile floor; at alpha 0.05, only `OTHER INCIDENT CAUSE` is below it. These are counts from the owner-accepted G04 record, not a new raw-data recount.

### 4.4 RAPS parameter selection

Before RAPS evaluation, preregister and record:

- nonconformity score definition;
- (k_{reg});
- (lambda);
- tie-breaking convention;
- class ordering;
- quantile convention;
- absent-class behavior.

RAPS parameters must either be fixed from an external, cited protocol before inspecting project evaluation results or selected using Train-only temporal OOF evidence. They must not be selected or tuned using Validation, Test_1, Test_2, or Partial 2026.

RAPS does not eliminate the need for adequate conformal calibration support and does not repair insufficient Mondrian class counts.

### 4.5 ACI: idealized immediate-feedback simulation

ACI is not part of the static Split CP procedure. Any ACI analysis under this project must be labeled:

**Idealized immediate-feedback chronological simulation — not an operational real-time PHMSA deployment.**

The simulation must specify in advance:

- the verified chronological field and its meaning;
- prediction order and tie handling for equal timestamps;
- fixed learning/update rate (gamma);
- initial state;
- when each true label is revealed to the simulation;
- update order after prediction;
- missing and out-of-order labels;
- state transfer between temporal evaluation blocks;
- treatment of Partial 2026.

Do not assume that a column named `IDATE` exists or has the required meaning. The exact field name and semantics must be verified against the raw schema before implementation. Event chronology and report/label availability chronology are not interchangeable.

The idealized simulation may reveal each label immediately after its prediction solely to study the algorithm under that assumption. It must not be represented as reproducing PHMSA's actual report-finalization or label-arrival process. Delayed feedback and preliminary/supplemental reporting remain limitations.

Any ACI guarantee must be stated with its assumptions; no unconditional coverage guarantee under arbitrary temporal drift is claimed.

## 5. SHAP output spaces and stability

### 5.1 Model-specific output space

A single universal SHAP output space is not imposed across all model families. The selected explainer and output must match the fitted estimator, library version, and documented model semantics.

| Model family | Preferred explainer/output | Required validation |
|---|---|---|
| Logistic Regression | `shap.LinearExplainer`; class log-odds / decision margin | For each class, verify `expected_value + sum(SHAP)` reconstructs the matching `decision_function` output within a declared numerical tolerance |
| XGBoost | `shap.TreeExplainer`, `model_output="raw"`, `feature_perturbation="tree_path_dependent"` where supported | Verify raw-margin reconstruction and class-axis ordering |
| LightGBM | `shap.TreeExplainer`, `model_output="raw"`, `feature_perturbation="tree_path_dependent"` where supported | Verify raw-margin reconstruction and class-axis ordering |
| CatBoost | `shap.TreeExplainer` only where supported by the exact installed versions/settings; native raw output | Verify `expected_value + sum(SHAP)` against CatBoost raw prediction for each class; do not assume compatibility or exactness without the test |
| Random Forest | `shap.TreeExplainer` in the estimator's documented probability output where supported | Verify reconstruction against the corresponding class probability; document output dimensions and class order |

For tree explainers, `tree_path_dependent` may use path statistics stored in the trees and can avoid a separately sampled interventional background dataset. It is not a blanket guarantee of compatibility or exactness for every model/library version.

If an interventional explainer or background dataset is used, the background must be sampled exclusively from the Train portion available to that same fold/model. Validation and Test records must never be used as background data.

### 5.2 Reconstruction and API compatibility tests

Before accepting SHAP outputs, record the installed versions of Python, SHAP, scikit-learn, XGBoost, LightGBM, and CatBoost.

For representative rows and every class, verify:

[
f_k(x)\approx E[f_k(X)]+\sum_j\phi_{j,k}(x)
]

where (f_k) is the exact output space being explained. The tolerance, output space, class order, explainer configuration, and any failed reconstruction must be recorded.

SHAP output shape must be inspected at runtime. Do not hard-code the assumption that multiclass SHAP always returns exactly ((n_{samples},n_{features},8)); supported versions may return different containers or axis layouts. Normalize the returned structure explicitly and test it against the fixed class map.

Raw SHAP magnitudes from different output spaces must not be compared directly.

### 5.3 Global and per-class importance

For a normalized SHAP tensor (phi_{i,j,k}), define global importance:

[
I_j=\frac{1}{K}\sum_{k=1}^{K}
\operatorname{mean}_i\left(|\phi_{i,j,k}|\right)
]

and per-class importance:

[
I_{j,k}=\operatorname{mean}_i\left(|\phi_{i,j,k}|\right).
]

Calculate feature ranks separately for global and per-class importance. Compare ranks across eligible folds/time blocks within the same model and same output space using Spearman rank correlation and Kendall rank correlation. Top-k overlap may be reported as a supplementary measure.

Do not compare raw importance magnitudes across different model families or incompatible output spaces. Correlated predictors and model-specific attribution behavior must be discussed.

### 5.4 SHAP model selection and data restrictions

The existing maximum of two SHAP models remains in force. Select them only using the predeclared Train-period CV criteria. Validation and Test_1/Test_2 must not be used to select which models receive SHAP analysis.

SHAP describes model attribution, not causal effects or physical root causes.

## 6. Priority 3 architecture decision for future Layer 2 code

### 6.1 Layer 1 remains frozen

Historical Layer 1 scripts remain unchanged and out of scope for Layer 2 development. No new Layer 1 version (for example, v4.10 or v2.5) is to be created merely to harden historical scripts.

This is a scope and architecture decision only. It does not change the recorded G01 or G01-D status, certify historical scripts, or authorize re-execution of Layer 1.

### 6.2 Shared standard-library I/O guard

Future Layer 2 code shall use a small shared module at the proposed path:

`src/tp_cause/io_guard.py`

The module is limited to shared source identity, path, archive, and safe I/O controls. It shall use only Python standard-library modules, including:

- `pathlib`;
- `hashlib`;
- `os`;
- `stat`;
- `zipfile`.

It shall not depend on `pandas`, `numpy`, scikit-learn, or any ML/data-science package.

The module's responsibilities may include CWD-independent path resolution, pinned source size/digest checks, ZIP/member identity checks, explicit symlink policy, input/output path safety, and separation of test and data-execution modes. It shall not contain feature engineering, model logic, calibration, conformal, or SHAP code.

This approves the architecture direction only. It does not create the module, implement it, run tests, modify manifests/symlinks, or authorize MDM.

## 7. G04 descriptive evidence and Partial 2026

The owner-accepted `G04_TEMPORAL_DESCRIPTIVE_REAUDIT.md` records 2,071 report records, 623 columns, eight distinct raw `CAUSE` values, and the approved temporal split counts.

The Validation class counts are:

| Raw `CAUSE` value | Validation count |
|---|---:|
| `EQUIPMENT FAILURE` | 151 |
| `CORROSION FAILURE` | 56 |
| `MATERIAL FAILURE OF PIPE OR WELD` | 44 |
| `EXCAVATION DAMAGE` | 38 |
| `NATURAL FORCE DAMAGE` | 31 |
| `INCORRECT OPERATION` | 24 |
| `OTHER OUTSIDE FORCE DAMAGE` | 24 |
| `OTHER INCIDENT CAUSE` | 9 |

The `OTHER INCIDENT CAUSE` share in Partial 2026 is (16/88=18.18\%\), approximately 18.2%.

These values are taken from the owner-accepted G04 table; this addendum does not claim a new recount of the raw archive. The cause of the Partial 2026 increase is not established.

A separate descriptive-only investigation may examine `REPORT_TYPE`, report composition, occurrence time, and report receipt/availability timing. The hypothesis that preliminary reports explain the increase remains unverified until supported by that analysis. This investigation does not authorize model fitting or changes to target labels.

## 8. Status, non-authorization, and change control

### 8.1 Recorded decisions

| Item | Status |
|---|---|
| Exact eight-class raw mapping and fixed index order | OWNER-APPROVED |
| Unweighted primary probability reference | OWNER-APPROVED |
| Weighted comparison branches and prior correction | OWNER-APPROVED |
| Train-only pooled temporal OOF calibration protocol | OWNER-APPROVED |
| Validation as out-of-time probability evaluation and conformal calibration set | OWNER-APPROVED, with no adaptive selection |
| Split CP quantile convention | OWNER-APPROVED |
| Mondrian `UNAVAILABLE` / `LOW_SUPPORT_WARNING` / `AVAILABLE` reporting policy | OWNER-APPROVED |
| RAPS preregistration and Train-only parameter selection | OWNER-APPROVED |
| Idealized immediate-feedback ACI simulation | OWNER-APPROVED as supplementary design only |
| Model-specific SHAP output spaces and reconstruction tests | OWNER-APPROVED |
| Shared standard-library `io_guard.py` architecture for Layer 2 | OWNER-APPROVED as design only |
| G01 Overall | UNRESOLVED |
| G04 Overall | UNRESOLVED |
| MDM | NOT AUTHORIZED |
| Model fitting / CV execution | NOT AUTHORIZED |
| Calibration fitting / conformal score fitting | NOT AUTHORIZED |
| SHAP computation | NOT AUTHORIZED |
| Training | STOPPED |
| Empirical validation | PENDING |

### 8.2 Explicit non-authorization

Approval and registration of this document do not authorize:

- construction of the Model Design Matrix;
- creation or modification of model-ready data;
- feature encoding or imputation;
- model fitting, including Dummy Classifier;
- hyperparameter optimization or CV execution;
- fitting a probability calibrator;
- computing conformal calibration scores or quantiles;
- SHAP computation;
- changes to raw PHMSA data, Layer 1 scripts, manifests, symlinks, or source archives;
- any merge to `main`.

Each activity requires a separate explicit owner authorization after the relevant design and gate requirements are satisfied.

### 8.3 Change control

Any future change to the decisions in this document must be proposed as a versioned amendment with:

- the exact affected section(s);
- rationale and supporting evidence;
- impact on leakage, temporal validity, probability interpretation, and conformal claims;
- Reviewer #1 and Reviewer #2 assessments;
- explicit owner approval.

No implementation may infer authorization from this document beyond the design decisions expressly recorded here.
