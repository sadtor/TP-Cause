# TP-Cause Layer 3 — Missingness Representation v1.2

**Document type:** design specification; documentation only  
**Status:** DRAFT — NOT AUTHORIZED FOR MODEL IMPLEMENTATION  
**Baseline:** MDM v1.1 real-data rerun, commit `c2a00ce6283c9efd06224fb548a152d986e96279`  
**Source run:** GitHub Actions run [46989915455](https://github.com/sadtor/TP-Cause/actions/runs/46989915455)  
**Scope:** representation of missing, structurally inapplicable, gate-unknown, and unseen values in the Layer 3 feature pipeline

## 1. Purpose and decision boundary

The Layer 3 Missingness audit identified a material difference between the existing feature-availability narrative and the encoder that actually generated the v1.1 artifact. This specification records the observed implementation contract and defines controlled, non-authorized experiments for any future change.

This document does **not** authorize:
- changing the 12-predictor feature allowlist or the 13-field READY audit list;
- adding missingness-state indicators, blank flags, sentinel flags, or Gate-parent proxies to model inputs;
- changing imputation, category vocabulary, calibration, conformal procedures, partitions, or evaluation metrics;
- rerunning or selecting models using Test_1 or Test_2;
- modifying Layer 1, Layer 2, MDM v1.1 outputs, `main`, or frozen tags.

Any implementation requires a separate explicit owner authorization after review of this specification and the Gate-leakage analysis.

## 2. Verified v1.1 implementation contract

At baseline commit `c2a00ce6283c9efd06224fb548a152d986e96279`:

1. `READY_FIELDS` contains 13 fields.
2. `MODEL_FEATURE_FIELDS` excludes the Gate-parent fields and contains 12 predictors. In particular, `CROSSING` remains a READY/MDM field but is excluded from the model feature matrix.
3. The 12 predictors are:
   - Numeric (4): `MOP_PSIG`, `PIR_RADIUS`, `OFF_WATER_DEPTH`, `WATER_DEPTH`.
   - Categorical (8): `ONSHORE_STATE_ABBREVIATION`, `OFFSHORE_STATE_ABBREVIATION`, `OFFSHORE_COUNTY_NAME`, `FEDERAL`, `LOCATION_TYPE`, `PIPE_FACILITY_TYPE`, `CLASS_LOCATION_TYPE`, `PRESSURE_RESTRICTION_IND`.
4. The verified model-upgrade artifact reports 75 encoded dimensions: 4 numeric dimensions plus 71 Train-derived categorical one-hot dimensions.
5. The encoder emits neither `*_IS_BLANK` features nor a `__UNSEEN_OR_BLANK__` category.
6. Model records retain raw feature cell values only. The loader validates the MDM missingness sidecar and Gate-parent context, but the five MDM states are not passed into the model as separate predictors.
7. Encoder statistics and category vocabularies are fitted on Train only.

The tests in `tests/test_layer3_model_upgrade.py` explicitly assert the 13 READY / 12 predictor distinction, exclusion of `CROSSING`, and absence of blank/unseen features. This is the current tested contract, not evidence that it is the only scientifically appropriate representation.

## 3. Five-state MDM sidecar: verified real-data counts

The following counts are from the verified real-data v1.1 artifact and cover the 12 model predictors only: 2,071 rows × 12 fields = 24,852 cells.

| MDM state | Cells | Share |
|---|---:|---:|
| OBSERVED_VALID | 16,198 | 65.178% |
| STRUCTURAL_NOT_APPLICABLE | 8,589 | 34.561% |
| GATE_UNKNOWN_PARENT | 59 | 0.237% |
| ELIGIBLE_BUT_BLANK | 6 | 0.024% |
| INVALID_OR_OUT_OF_DOMAIN | 0 | 0.000% |
| **Total** | **24,852** | **100.000%** |

Field-level state counts:

| Field | OBSERVED_VALID | STRUCTURAL_NOT_APPLICABLE | GATE_UNKNOWN_PARENT | ELIGIBLE_BUT_BLANK | INVALID_OR_OUT_OF_DOMAIN |
|---|---:|---:|---:|---:|---:|
| MOP_PSIG | 2,071 | 0 | 0 | 0 | 0 |
| PIR_RADIUS | 2,050 | 19 | 2 | 0 | 0 |
| OFF_WATER_DEPTH | 229 | 1,840 | 0 | 2 | 0 |
| WATER_DEPTH | 59 | 1,953 | 57 | 2 | 0 |
| ONSHORE_STATE_ABBREVIATION | 1,840 | 231 | 0 | 0 | 0 |
| OFFSHORE_STATE_ABBREVIATION | 29 | 2,042 | 0 | 0 | 0 |
| OFFSHORE_COUNTY_NAME | 27 | 2,042 | 0 | 2 | 0 |
| FEDERAL | 1,840 | 231 | 0 | 0 | 0 |
| LOCATION_TYPE | 1,840 | 231 | 0 | 0 | 0 |
| PIPE_FACILITY_TYPE | 2,071 | 0 | 0 | 0 | 0 |
| CLASS_LOCATION_TYPE | 2,071 | 0 | 0 | 0 | 0 |
| PRESSURE_RESTRICTION_IND | 2,071 | 0 | 0 | 0 | 0 |

These are MDM sidecar classifications, not model feature dimensions. In particular, a structurally inapplicable or gate-unknown blank is not equivalent to an eligible-but-blank value, even though the current encoder may map several of these states to the same numerical representation.

## 4. Current collapse points in the encoder

### 4.1 Numeric fields

The current numeric parser and encoder behave as follows:

- A raw blank is converted to `None`.
- The exact literal `UNKNOWN` in `WATER_DEPTH` is also converted to `None`.
- Both are imputed using the Train-only median for that numeric field.
- No separate indicator records whether the original cell was blank, the literal sentinel, structurally inapplicable, gate-unknown, or eligible-but-blank.

In the verified source artifact, `WATER_DEPTH` contains 14 nonblank literal `UNKNOWN` values (Train 4; Validation 5; Test_1 1; Test_2 4; Partial_2026 0). The MDM target-cell precedence classifies these nonblank raw values as `OBSERVED_VALID`, while the Layer 3 numeric parser maps them to the same imputation path as a blank. Therefore “MDM OBSERVED_VALID” must not be interpreted as “successfully parsed numeric observation” for this sentinel.

Observed raw-blank totals in the same artifact:
- `PIR_RADIUS`: 21 = 19 structural + 2 gate-unknown.
- `OFF_WATER_DEPTH`: 1,842 = 1,840 structural + 2 eligible-but-blank.
- `WATER_DEPTH`: 2,012 = 1,953 structural + 57 gate-unknown + 2 eligible-but-blank.

### 4.2 Categorical fields

Categorical vocabularies are learned from nonblank Train values only. During encoding, a raw value activates a one-hot dimension only if it is both nonblank and present in the Train vocabulary.

Consequently:
- raw blank values produce an all-zero block for that field;
- nonblank values not present in the Train vocabulary also produce an all-zero block;
- the current feature vector does not distinguish these cases.

The all-zero block is an encoder behavior, not a semantic category and not evidence that blank and unseen values have the same meaning.

### 4.3 Documentation discrepancy

The existing `docs/layer3_feature_availability_audit.md` describes deterministic `*_IS_BLANK` indicators and a `__UNSEEN_OR_BLANK__` category, including a claim that the indicator distinguishes blank from nonblank unseen categories. That description does not match the v1.1 implementation and tests described above.

Until a separately reviewed correction is accepted, the code and generated artifact define the actual v1.1 execution behavior. The older narrative must not be cited as proof that those features were present in the run.

## 5. Gate-leakage constraint — mandatory

The MDM states are produced by rules that inspect Gate-parent context. The current Gate-parent set is:

- `ON_OFF_SHORE`
- `OFF_ACCIDENT_ORIGIN`
- `CROSSING`
- `WATER_CROSSING_IND`
- `NOT_FLAMMABLE_IND`

These fields are excluded from the current model feature vector under the approved policy. The fact that a missingness state was computed from them does not make that state safe to use as a predictor.

**Prohibition:** do not add `STRUCTURAL_NOT_APPLICABLE`, `GATE_UNKNOWN_PARENT`, or any other Gate-derived state/flag as a model feature unless a separate owner-approved allowlist explicitly authorizes that exact representation and its information source.

A raw-blank indicator can also act as a proxy for Gate-parent context when blankness is structurally determined by a Gate. Therefore, a generic “add blank indicators for all fields” change is not acceptable without field-by-field provenance and leakage review.

For each proposed indicator, the design review must document:
1. the exact source cell(s) used to compute it;
2. whether the source is a Gate parent or a deterministic descendant of a Gate parent;
3. whether its value is available at the intended prediction time;
4. whether the same signal can reveal structural eligibility, offshore/onshore status, water-crossing status, or Not-Flammable status;
5. the precise allowlist decision and owner authorization.

## 6. Controlled experiment plan — proposed, not authorized

The following arms are a design menu, not permission to run or select models.

| Arm | Proposed contrast | Mandatory guard |
|---|---|---|
| E0 | Reproduce the current v1.1 encoder exactly | Reference only; preserve current 12 predictors and 75 dimensions on the same input artifact |
| E1 | Distinguish categorical raw blank from nonblank Train-unseen values | No Gate-parent field or Gate-derived state may be introduced; fit vocabulary on Train only |
| E2 | Distinguish `WATER_DEPTH=UNKNOWN` from raw blank | Preserve exact raw token provenance; do not convert sentinel to a numeric value or infer a replacement |
| E3 | Evaluate raw-blank indicators for individually reviewed fields | Field-by-field Gate-proxy and prediction-time availability review before inclusion |
| E4 | Evaluate MDM five-state indicators | Prohibited by default; requires explicit owner authorization for each state/field and a demonstrated no-Gate-leakage design |

No experiment may combine E1–E4 into one opaque change. Each arm must have a written hypothesis, a fixed feature contract, a deterministic encoder, and a predeclared comparison against E0. Any future experiment must be separately versioned and reproducible.

## 7. Required split, fitting, and evaluation safeguards

Unless a future owner-approved protocol explicitly supersedes them:

- Fit all imputation statistics, numeric scaling, categorical vocabularies, and any learned missingness representation on Train only (2010–2017, n=985).
- Preserve the locked Validation allocation (2018–2020, n=377) into the disjoint probability-calibration (n=196) and conformal-calibration (n=181) subsets.
- Keep Test_1 (2021–2022, n=247) and Test_2 (2023–2025, n=374) evaluation-only. Do not select, tune, or authorize feature changes based on either Test partition.
- Keep Partial_2026 (n=88) separate and unpooled; report it as a distinct partial-year diagnostic.
- Use the locked seed (42), class map, temporal partitions, and current primary metric hierarchy unless separately authorized.
- Refit probability calibration and conformal thresholds for every approved new encoder/model arm using the designated Validation subsets; do not reuse calibration parameters from another feature representation.
- Report overall and per-field missingness representation, encoded dimensions, unseen-category counts, sentinel counts, and partition-specific diagnostics without using evaluation partitions to fit any preprocessing state.

## 8. Required tests before any implementation can be accepted

A future implementation must add synthetic tests that demonstrate at least:

1. deterministic feature names, feature order, and encoded vectors across repeated runs;
2. exact distinction (where authorized) between raw blank, nonblank unseen category, and known category;
3. exact handling of `WATER_DEPTH=UNKNOWN`, raw blank, and valid numeric values;
4. preservation of all five MDM states in diagnostics even if only an approved subset is represented in model inputs;
5. no direct Gate-parent feature and no unauthorized Gate-derived proxy in the model feature matrix;
6. rejection of unknown state labels, invalid sentinel spellings, and inconsistent sidecar/raw values;
7. Train-only fitting of all preprocessing and representation parameters;
8. unchanged row identities, temporal partition counts, class map, and Validation disjointness;
9. stable feature dimension and a machine-readable feature-contract manifest;
10. artifact hashes and summary fields that permit independent verification of the exact encoder used.

The tests must fail closed if a prohibited Gate-parent field or unapproved state-derived feature enters the predictor matrix.

## 9. Acceptance criteria and next authorization gate

This specification is ready for owner review only. Before implementation:
- reconcile the feature-availability audit narrative with the actual v1.1 code/artifact;
- review the 14 `WATER_DEPTH=UNKNOWN` values and their MDM-versus-parser semantics;
- decide whether E1 and E2 merit separate controlled experiments;
- perform field-by-field Gate-proxy analysis for E3;
- keep E4 blocked unless exact state/field authorizations are recorded;
- approve a separate implementation scope, branch, tests, and artifact naming/versioning.

**Current disposition:** retain the v1.1 encoder as the reproducible reference. No missingness representation change is approved by this document. No model-performance improvement is claimed or implied.
