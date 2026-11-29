# TP-Cause — Stage 6C-1 Remaining Primary Set A Evidence Resolution and Production-Readiness Assessment v1.0

**Status:** DOCUMENTATION / EVIDENCE ONLY — submitted for Reviewer #2 read-only review and Owner decision  
**Authorized base:** `676c35f7452fa72e4f8de4dd86feb2b206eb12cd`  
**Branch:** `feat/layer2-mdm-builder-v1`; `main` remains `534177f7f52895523743399eea30b40f403ad426`; no merge  
**Current registry:** `src/tp_cause/primary_set_a_validators.py`, blob `8d11b39aeaaa8bb0f11be96c7fa40ae4f87dfb3c`  
**Normative contract:** `docs/layer2/PRIMARY_SET_A_VALIDATOR_CONTRACT_v1_0.md`, blob `c71050d9d4bb252648bdc30ba987b5c9b35662eb`  
**Evidence ledger:** `docs/layer2/PRIMARY_SET_A_VALIDATOR_PROMOTION_LEDGER_v1_0.md`, blob `6fb1f312909a7b394249d9b1d716f115c4a221be`  
**Stage 5 plan:** `docs/layer2/PRIMARY_SET_A_VALIDATOR_STAGE5_PLAN_v1_0.md`, blob `2248030be674f73de793258f55a270806d700f16`

---

## 1. Purpose, scope, and evidence boundary

This assessment addresses exactly the 26 fields that remain non-ready after Stage 6B-2B: 22 Tier 1 `DESIGN_CANDIDATE` fields and four Tier 3 `BLOCKED` fields. It evaluates whether a narrowly bounded, non-temporal exact-token recognition rule could be represented by the existing single-argument `Callable[[object], bool]` interface, and identifies the external evidence or formal governance/interface decision required for blocked fields.

This is a documentary assessment, not an amendment to the Stage 6A contract, Stage 6B-2A promotion ledger, validator source, tests, or MDM builder. It does not promote any field or authorize implementation.

Evidence is limited to material already recorded in the approved project documents:

1. PHMSA F 7100.2 Rev. 9/2023 annotated form PDF (Owner-supplied; previously identity-checked as 613,271 bytes, SHA-256 `7b44a4b598da94946f414d04398665c6af29c107273b43fe3bd609b9f666a9a7`). It is a form, not a tabular export data dictionary.
2. Sampled form revisions 2011, 2014, 2020, 2022, and Rev. 9/2023, as documented in the Stage 5/6A records. These are not a complete revision census and do not establish deployment/effective dates.
3. Stage 3 aggregate-only Train serialization audit for IYEAR 2010–2017 (985 rows), restricted to the 33 Primary Set A value fields. It provides exact observed raw tokens and aggregate counts, not row-level relationships, exhaustive vocabularies, or year-by-year token applicability.
4. USPS Publication 28 Appendix B and the Owner-approved 56-code scope, applicable only to the seven already promoted Tier 2 fields.

No new authoritative PHMSA export dictionary, versioned export schema, controlled serialized example, or written PHMSA clarification was established for this assessment. No incident TXT, raw PHMSA archive, Layer 1 output, or untracked ZIP was accessed. No web-derived evidence is claimed.

**Evidence distinctions:** Train-observed serialized token, form-choice-only evidence, form structure/semantics, Owner-approved lexical/reference policy, and unresolved mapping/serialization are separate evidence classes. A form choice is not an exported token merely because it appears on a form. Train-observed tokens are not exhaustive.

## 2. Readiness baseline and Stage 6C-1 promotion criterion

The baseline remains exactly:

| Readiness | Fields |
|---|---:|
| `READY_FOR_IMPLEMENTATION` | 7 |
| `DESIGN_CANDIDATE` | 22 |
| `BLOCKED` | 4 |
| `EXCLUDED` | 0 |

The seven READY fields are unchanged: `MOP_PSIG`, `PIR_RADIUS`, `OFF_WATER_DEPTH`, `WATER_DEPTH`, `ONSHORE_STATE_ABBREVIATION`, `OFFSHORE_STATE_ABBREVIATION`, and `OFFSHORE_COUNTY_NAME`.

### 2.1 Criterion for bounded non-temporal promotion eligibility

A remaining Tier 1 field may be proposed for a future, separately authorized bounded promotion under the existing `Callable[[object], bool]` interface only if all of the following hold:

1. At least one exact raw token is confirmed by the Stage 3 Train audit as an exported value, including literal outer double-quote characters where QUOTE_NONE preserved them.
2. The proposed callable does only exact, non-temporal recognition of the evidenced raw token(s); it does not split, trim, normalize, case-fold, repair punctuation, decode form semantics, or infer missing values.
3. No known sampled revision conflict, unresolved checkbox/blank interpretation, conditional gate, row-level relationship, or prediction-time dependency is necessary to decide the value's validity.
4. The record explicitly says the observed token set is non-exhaustive and that a non-match means **not recognized by this bounded observed-token predicate**, not proof that the source value is invalid.
5. Form-only options remain separate metadata and are never silently added to the accepted observed-token set. Their existence must be disclosed where relevant.
6. Historical applicability, reporting-year coverage, report-type behavior, and prediction-time availability remain caveats unless independently established. A value-only callable must not be described as a historical or row-context validator.

A field failing any of these conditions remains `DESIGN_CANDIDATE`. In particular, if false from a Boolean callable would be consumed as a definitive invalid-domain decision, the bounded recognizer is not safe for production use; the current registry's fail-closed export guard remains mandatory.

This criterion determines **eligibility for a future promotion proposal**, not automatic promotion. Each field still requires Reviewer #2 review and explicit Owner approval. `READY_FOR_IMPLEMENTATION` does not mean production-ready or strict-MDM-approved.

## 3. Workstream 1 — 22 Tier 1 DESIGN_CANDIDATE fields

### 3.1 Eligible for a future bounded, non-temporal promotion proposal (8 fields)

The following eight fields have confirmed Train-observed serialized tokens that can be recognized without a known conditional gate or documented sampled revision conflict. The proposed scope is strictly the observed-token recognizer described in §2.1.

| Field | Exact Train-observed raw token set | Bounded callable scope | Caveat that must remain explicit |
|---|---|---|---|
| `FEDERAL` | `YES`, `NO` | Exact recognition of these two raw strings | Aggregate Train evidence is not an exhaustive historical export dictionary; no year/report-type crosswalk. |
| `LOCATION_TYPE` | `OPERATOR-CONTROLLED PROPERTY`; `PIPELINE RIGHT-OF-WAY` | Exact recognition of the two observed strings | Historical export compatibility and complete domain remain unverified; no semantic/geographic inference. |
| `CROSSING` | `YES`, `NO` | Exact recognition of these two raw strings | Observed values do not establish exhaustive future/historical domain or blank semantics beyond the locked missingness policy. |
| `BRIDGE_TYPE` | `UNCASED` | Exact recognition of the one observed raw token | `CASED` is a form choice only, not a confirmed export token; do not claim that a non-match is invalid. |
| `WATER_TYPE` | `UNCASED` | Exact recognition of the one observed raw token | `CASED` is a form choice only, not a confirmed export token; do not claim that a non-match is invalid. |
| `PIPE_FACILITY_TYPE` | `INTERSTATE`, `INTRASTATE` | Exact recognition of these two raw strings | Historical export continuity beyond Train is not established. |
| `CLASS_LOCATION_TYPE` | `CLASS 1 LOCATION`, `CLASS 2 LOCATION`, `CLASS 3 LOCATION`, `CLASS 4 LOCATION` | Exact recognition of the four complete strings | Preserve the literal `LOCATION` suffix; no abbreviation or normalization; historical exhaustiveness unproven. |
| `PRESSURE_RESTRICTION_IND` | `NO`, `YES` | Exact recognition of these two raw strings | Historical export continuity beyond Train is unverified; do not infer missingness or causal meaning. |

**Important interpretation:** These eight are only eligible to be *proposed* for bounded non-temporal promotion. In particular, the single observed token in `BRIDGE_TYPE` and `WATER_TYPE` does not make the form-only `CASED` choice an accepted export token. A Boolean non-match must not be treated as proof of invalidity while the observed set is non-exhaustive.

### 3.2 Must remain DESIGN_CANDIDATE (14 fields)

| Field | Train-observed raw token evidence | Reason a value-only bounded promotion is not currently justified | Evidence/decision needed before reconsideration |
|---|---|---|---|
| `COMMODITY_RELEASED_TYPE` | `NATURAL GAS`, `OTHER GAS`, `HYDROGEN GAS`, `LANDFILL GAS` | Landfill form availability differs across sampled revisions; Propane/Synthetic are form-only; historical export applicability is unresolved. | Versioned PHMSA export domain and effective applicability; form-only choices must be distinguished from actual serialized tokens. |
| `ON_OFF_SHORE` | `ONSHORE`, `OFFSHORE` | Earlier forms use an explicit choice while Rev. 9/2023 documents auto-population from A14. A value-only predicate cannot establish the generation mechanism or row-level derivation. | Authoritative revision-specific export mapping and, if the derivation is to be validated, a separately approved row-context interface. |
| `BRIDGE_CROSSING_IND` | `YES` only; remaining Train rows blank | Checkbox blank/unchecked/unreported/not-applicable semantics are unresolved. Blank must not be mapped to NO. | Authoritative export semantics or controlled official examples establishing checked, unchecked, blank, and N/A representation. |
| `RAILROAD_CROSSING_IND` | `YES` only; remaining Train rows blank | Same unresolved checkbox semantics; blank is not NO. | Same authoritative checkbox evidence requirement. |
| `ROAD_CROSSING_IND` | `YES` only; remaining Train rows blank | Same unresolved checkbox semantics; blank is not NO. | Same authoritative checkbox evidence requirement. |
| `WATER_CROSSING_IND` | `YES` only; remaining Train rows blank | Same unresolved checkbox semantics; blank is not NO. | Same authoritative checkbox evidence requirement. |
| `WATER_SUBTYPE` | Three literal-quoted comma-containing labels and `SHORELINE/BANK/MARSH CROSSING` | Marsh appears in sampled 2022+ forms; no effective date or export crosswalk. Literal quotes are part of the observed raw values. | Versioned export-token crosswalk with exact revision applicability; retain literal quote characters. |
| `OCS_TYPE` | `OCS-GULF OF MEXICO` | Sampled forms differ between Gulf of Mexico and later Gulf of America wording; other form choices are not confirmed export tokens. | Authoritative versioned export mapping/effective dates; do not backport or substitute form wording. |
| `OFF_AREA_ACCIDENT_TYPE` | Three literal-quoted comma labels, `PLATFORM`, `SPLASH ZONE OF RISER` | Form-choice categories and export-token mapping are not fully established; exact labels and revision applicability cannot be inferred from form summaries. | Authoritative field-specific export dictionary or controlled official serialized examples with revision identity. |
| `SYSTEM_PART_INVOLVED` | Five literal-quoted comma labels and two unquoted labels | Form question moved from older C2 to later A14; continuity of field mapping/export semantics is not established. | Authoritative historical field-to-question/export crosswalk. If row-context or report-revision conditions are required, a value-only callable is insufficient. |
| `COULD_BE_HCA` | `YES`, `NO` | Form describes an incident-time condition; this does not establish pre-event availability. Prediction-time admissibility is a separate temporal question. | Independent evidence of when the value is known relative to the prediction time; row-context/interface decision if temporal eligibility is enforced. |
| `DETERMINATION_METHOD` | `METHOD1`, `METHOD2` | Form wording changes and row-wise relationship to `COULD_BE_HCA` are unresolved. Aggregate counts do not establish a gate or dependency. | Versioned definition and authoritative gate/relationship specification; row-context interface if conditional applicability is required. |
| `PIPELINE_FUNCTION` | Six observed tokens: `OFFSHORE GATHERING`, `TRANSMISSION IN STORAGE FIELD`, `TRANSMISSION LINE OF DISTRIBUTION SYSTEM`, `TRANSMISSION SYSTEM`, `TYPE A GATHERING`, `TYPE B GATHERING` | `TYPE C GATHERING` appears in sampled 2022+ forms but is not a Train-observed export token; no export effective date is known. | Authoritative versioned export dictionary/effective date for Type C and other revisions; a temporal rule requires row context. |
| `SCADA_IN_PLACE_IND` | `YES`, `NO` | Question numbering changed; historical field continuity and prediction-time availability are not established. | Authoritative historical field-to-question/export mapping and independent evidence of availability at the intended prediction time. |

The four checkbox fields are intentionally retained as candidates, not promoted: a YES-only observed-token recognizer cannot resolve the semantics of blank or unchecked values. The locked four-state missingness behavior remains unchanged.

## 4. Workstream 2 — four Tier 3 BLOCKED fields

The current approved record does not contain authoritative field-level export serialization or mapping evidence sufficient to define validators. The following are the exact external evidence requirements. Local incident TXT inspection, inferred delimiters, and row-level correlation are not acceptable substitutes.

| Field | Current evidence and unresolved issue | Exact authoritative evidence required | Interim disposition |
|---|---|---|---|
| `CROSSING_100_FEET` | 985/985 Train values blank; sampled 2014 form lacks the field while sampled 2020+ forms show it. Exact export token(s), blank meaning, introduction/effective revision, and applicability are unknown. | An official PHMSA versioned export data dictionary/schema or field-level serialization specification identifying the exported column, exact nonblank serialized values, blank/unchecked/N/A behavior, and applicable schema/form revision(s). If no public specification exists, written PHMSA clarification or an official controlled synthetic/example export with revision identity is required. | Remain `BLOCKED`; do not infer universal blank, structural N/A, NO, or a guessed enum from the all-blank Train result. |
| `RAILROAD_TYPE` | Form says select all that apply; Train has only one `CASED` observation. No multiple-selection serialization example exists. | Official PHMSA export schema/serialization specification or PHMSA-supplied controlled synthetic/example payloads demonstrating single and multiple selections, delimiter, escaping/quoting, ordering, duplicate behavior, empty selection, and round-trip interpretation. | Remain `BLOCKED`; preserve raw cell as opaque text. Do not split or normalize. |
| `ROAD_TYPE` | Form says select all that apply; Train has `CASED`, `UNCASED`, and `BORED/DRILLED`. The slash is part of an observed token, not delimiter evidence. | Same authoritative multi-select specification or controlled PHMSA examples as for `RAILROAD_TYPE`, explicitly demonstrating how `BORED/DRILLED` is represented as one value, plus multiple selections, delimiter, escaping, ordering, duplicates, and empty selection. | Remain `BLOCKED`; preserve raw cell as opaque text. Do not split on slash, comma, semicolon, pipe, or whitespace by inference. |
| `OFF_ACCIDENT_ORIGIN` | Train values include `IN STATE WATERS` and `ON THE OUTER CONTINENTAL SHELF (OCS)`. The B13 form context exists, but the exact annotated overlay for this export column is absent. | Corrected official PHMSA annotated Data Fields PDF showing the exact `OFF_ACCIDENT_ORIGIN` column overlay, or an authoritative field-to-question/export mapping document identifying the exact question, column, and revision. If the official materials remain ambiguous, written PHMSA clarification with document/revision identity is required. | Remain `BLOCKED`; no mapping inferred from labels, ON/OFF shore counts, or aggregate equality. |

### 4.1 Formal Owner governance/interface decision if external evidence is unavailable

If PHMSA does not provide the required evidence, the Owner must choose explicitly between continuing the absolute block and authorizing a separately designed unresolved/opaque disposition. Such a decision must define:

- Whether raw values can be retained without a semantic-validity assertion.
- How unresolved values are represented without changing the existing four missingness states.
- Whether downstream consumers can distinguish unresolved from accepted values.
- How the strict-MDM gate is enforced.

A governance sidecar or unresolved label alone does not alter `mdm_builder.py` behavior or unblock strict MDM. Any alternative requires a separately reviewed interface/contract design and explicit Owner authorization. Until then all four fields remain `BLOCKED`.

## 5. Consolidated Stage 6C-2 promotion eligibility

This table is a recommendation for a future Stage 6C-2 scope, not an authorization or readiness update.

| Proposed Stage 6C-2 disposition | Count | Fields |
|---|---:|---|
| Eligible to submit bounded non-temporal promotion proposals | 8 | `FEDERAL`, `LOCATION_TYPE`, `CROSSING`, `BRIDGE_TYPE`, `WATER_TYPE`, `PIPE_FACILITY_TYPE`, `CLASS_LOCATION_TYPE`, `PRESSURE_RESTRICTION_IND` |
| Retain `DESIGN_CANDIDATE`; resolve evidence/interface dependencies first | 14 | `COMMODITY_RELEASED_TYPE`, `ON_OFF_SHORE`, `BRIDGE_CROSSING_IND`, `RAILROAD_CROSSING_IND`, `ROAD_CROSSING_IND`, `WATER_CROSSING_IND`, `WATER_SUBTYPE`, `OCS_TYPE`, `OFF_AREA_ACCIDENT_TYPE`, `SYSTEM_PART_INVOLVED`, `COULD_BE_HCA`, `DETERMINATION_METHOD`, `PIPELINE_FUNCTION`, `SCADA_IN_PLACE_IND` |
| Retain `BLOCKED`; require authoritative evidence or separate Owner-approved governance/interface design | 4 | `CROSSING_100_FEET`, `RAILROAD_TYPE`, `ROAD_TYPE`, `OFF_ACCIDENT_ORIGIN` |

No field is promoted by this assessment. The current counts remain **7 READY / 22 DESIGN_CANDIDATE / 4 BLOCKED / 0 EXCLUDED**. The eight-field eligibility recommendation does not change the registry or make any validator production-ready.

## 6. Cross-cutting residual uncertainties

1. **Train coverage:** the 2010–2017 aggregate observations are not exhaustive and do not establish annual, report-type, or later-year token applicability.
2. **Form/export distinction:** sampled form choices do not establish export tokens. Form revisions do not establish portal deployment dates or export effective dates.
3. **Boolean interface semantics:** a single-argument Boolean callable can recognize an observed token but cannot express “unknown/not in observed subset” separately from “invalid.” Any future consumer must not interpret a false result as a definitive invalid-domain finding while the accepted set is explicitly non-exhaustive.
4. **Temporal validation:** a value-only callable cannot inspect `IYEAR`, report type, form revision, event date, or prediction time. If a rule depends on any of these, a separately specified row-context interface is required before implementation. Do not infer effective dates or create closures around guessed dates.
5. **Checkboxes:** blank remains `ELIGIBLE_BUT_BLANK`; it is not NO. The four checkbox indicator fields remain candidates until unchecked/blank serialization is evidenced.
6. **Literal raw preservation:** exact QUOTE_NONE outer quote characters remain part of the serialized token. No quote stripping, splitting, trimming, Unicode normalization, case folding, or punctuation repair is permitted.
7. **Prediction-time availability:** incident-time form semantics do not establish pre-event availability. In particular, `COULD_BE_HCA`, `SCADA_IN_PLACE_IND`, and the documented MOP/PIR caveats must not be converted into unsupported pre-event claims.
8. **Tier 3 multi-select and mapping:** no delimiter, escaping, field mapping, or blank semantics may be inferred from a form layout or a single observed value.

## 7. Explicit exclusions and governance boundary

This assessment is documentation/evidence only. It does not:

- Promote any field or alter the readiness registry.
- Modify `src/tp_cause/primary_set_a_validators.py`, its tests, `src/tp_cause/mdm_builder.py`, Stage 5 plan, Stage 6A contract, or Stage 6B-2A promotion ledger.
- Activate validators in `build_from_archive()` or authorize a production validator export.
- Access the real PHMSA archive or incident TXT, Layer 1 data outputs, or any untracked ZIP archive.
- Materialize a real-data MDM or inspect row-level incident data.
- Authorize preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training.
- Change `main`, create a merge, or authorize a subsequent implementation stage.

The four-state missingness contract remains unchanged. The production export guard remains fail-closed because 26 fields are not READY. **G01 Overall and G04 Overall remain UNRESOLVED.** Real-data MDM and downstream ML remain **NOT AUTHORIZED / STOPPED**.

**Stage 6C-1 disposition:** evidence/readiness assessment complete as a proposal for Reviewer #2 read-only review and Owner decision. Any Stage 6C-2 implementation, field promotion, builder integration, or real-data MDM consideration requires separate explicit Owner authorization.
