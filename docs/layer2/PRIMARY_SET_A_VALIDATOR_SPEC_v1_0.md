# TP-Cause — Primary Set A v1.0 Field Validator Specification

**Document status:** STAGE 1 DESIGN DRAFT — EVIDENCE-FIRST; NOT IMPLEMENTATION-READY  
**Review status:** Pending Reviewer #2 Stage 2 technical review  
**Repository:** `sadtor/TP-Cause`  
**Branch:** `feat/layer2-mdm-builder-v1`  
**Stage 1 base commit:** `bfb227cfa7449da3395dfd9fc831085e4a17b204`  
**Scope:** The 33 owner-locked Primary Set A fields only  
**Execution authority:** None

---

## 1. Purpose and governing constraints

This document defines an evidence-first, design-only specification for eventual nonblank-value validation of the 33 locked Primary Set A fields. It combines:

1. The attached official PHMSA annotated Data Fields PDF, identified in Section 2.
2. A sampled historical crosswalk of PHMSA F 7100.2 forms from 2011, 2014, 2020, 2022 and Rev. 9/2023.
3. The owner-approved Primary Set A membership/order and the existing Layer 1 v4.9 governance records.

This is **not** a production validator contract. The annotated PDF is a form with exported field-name overlays, not a tabular export data dictionary. It supplies form questions, field labels and form-level choices, but does not document literal TSV serialization, all accepted tokens, numeric bounds, precision, complete geographic code lists, or all historical export transformations.

### 1.1 Nonblank-only validation and blank preservation

- Validators described here apply only when the source value is nonblank.
- A blank Primary Set A value remains `ELIGIBLE_BUT_BLANK` under the locked v1.0 missingness policy unless a separately approved, field-specific structural gate proves otherwise.
- This document creates no new structural-not-applicable rule.
- Do not convert blanks to `NO`, zero, `N/A`, `Unknown`, or any other value.
- Do not infer a blank's meaning from the target, model association, or observed co-occurrence.
- Do not infer that a field is invalid merely because a value is absent from the sampled historical forms.
- Raw values must be preserved; any future normalization must be separately specified, reversible/auditable, and supported by evidence.

### 1.2 Evidence labels

| Label | Meaning |
|---|---|
| `FORM_EVIDENCE` | The annotated form supports the stated question, wording, units, or visible choice(s). This does not prove literal export serialization. |
| `EVIDENCE_REQUIRED` | Evidence is insufficient to define an implementation-ready rule. No guess or inferred token is permitted. |
| `HISTORICAL_COMPATIBILITY_UNVERIFIED` | Sampled forms show a wording, option, question-location, or presentation change; applicability to historical exported rows is not yet verified. |
| `CONTEXTUAL_MAPPING_ONLY` | A question context is visible, but the exact annotated export-column overlay is absent or ambiguous. |

### 1.3 Validator archetypes

The archetypes are design classifications, not executable schemas:

- `BINARY_YES_NO`: a form question explicitly asks Yes/No.
- `CHECKBOX_IND`: a separate checkbox/indicator field corresponding to a marked form choice.
- `SINGLE_SELECT_ENUM`: one choice from a form-level list.
- `MULTI_SELECT_ENUM`: one or more choices may be selected; serialization remains separate and unresolved.
- `NUMERIC_MEASUREMENT`: a numeric measurement with a form-stated unit or meaning.
- `STATE_CODE`: a state field; the accepted code system/list is not assumed.
- `FREE_TEXT_NONBLANK`: a named free-text field; no controlled vocabulary is assumed.

---

## 2. Source identity and evidence hierarchy

### 2.1 Official PHMSA Data Fields PDF

| Property | Registered identity |
|---|---|
| Official ZIP source URL | https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/data_statistics/pipeline/incident_gas_transmission_gathering_jan2010_present.zip |
| PDF member name | `Gas Transmission and Gathering Incident PHMSA F7100.2 Rev 9-2023 Data fields.pdf` |
| Attached filename | `phmsa_public_f7100_2_data_fields.pdf` |
| Measured size | 613,271 bytes |
| SHA-256 | `7b44a4b598da94946f414d04398665c6af29c107273b43fe3bd609b9f666a9a7` |
| Form revision | PHMSA F 7100.2, Rev. 9/2023 |
| Form approval printed | 9/26/2023 |
| PDF length | 22 pages |

The attached PDF's measured size and SHA-256 match the owner-supplied identity. The PDF was inspected directly, including rendered pages. This record does not claim an independent re-download of the ZIP.

**Document limitation:** Page 22 describes `IYEAR` as “Year accident occurred, derived from accident date.” The PDF is not a full export data dictionary and does not specify exact TSV serialization conventions.

### 2.2 Evidence hierarchy and limits

1. **Column name and question association:** use the red/annotated field overlays on the Data Fields PDF where present.
2. **Form-level choices and units:** use the question text and visible form choices on the cited page.
3. **Historical wording/options:** use only the sampled 2011, 2014, 2020, 2022 and Rev. 9/2023 forms previously reviewed. This is not a complete year-by-year form-version census.
4. **Export tokens and serialization:** not established by this PDF. These remain `EVIDENCE_REQUIRED`.
5. **Layer 1 evidence:** the tracked Layer 1 v4.9 records establish locked field membership and selected project assumptions, but the existing documentary inventory found no complete production domain contract for any of the 33 fields.

### 2.3 Historical crosswalk limitations

The sampled forms show these changes, but do not by themselves establish exact portal deployment dates or the exact historical export representation:

- `COMMODITY_RELEASED_TYPE`: Landfill Gas is absent from the sampled 2011 form and present in the sampled 2014 and later forms.
- `WATER_SUBTYPE`: sampled older wording uses Shoreline/Bank; Marsh appears in sampled 2022 and later forms.
- `CROSSING_100_FEET`: absent in the sampled 2014 form and present in the sampled 2020 and later forms.
- `PIR_RADIUS`: the Not Flammable presentation differs; Rev. 9/2023 has a separate `NOT_FLAMMABLE_IND` overlay.
- `OCS_TYPE`: Rev. 9/2023 says “OCS - Gulf of Mexico”; a later form revision uses “Gulf of America.” Do not retroactively replace the Rev. 9/2023 wording.
- `PIPELINE_FUNCTION`: Type C Gathering is absent from the sampled 2020 form and present in the sampled 2022 and later forms.
- `SYSTEM_PART_INVOLVED`: question location changed across sampled forms (older C2 / later A14).
- `ON_OFF_SHORE`: earlier sampled form used an explicit choice; Rev. 9/2023 says it is auto-populated based on A14.
- `SCADA_IN_PLACE_IND`: question number changed; Rev. 9/2023 locates it at E10.
- `DETERMINATION_METHOD`: Method 1/Method 2 wording has changed in explanatory detail.

These fields are tagged `HISTORICAL_COMPATIBILITY_UNVERIFIED` in the inventory below. Other fields may still have undocumented historical export changes; absence from this list is not proof of invariance.

---

## 3. Locked Primary Set A and per-field design inventory

The order below is the exact owner-locked order in `docs/audits/LAYER1_V4_9_OUTPUT_IDENTITY_AND_PRIMARY_SET_A_LOCK.md`. The table records the form question and visible domain evidence, not literal export tokens.

| # | Exact column | PDF page / question | Archetype | Form-level domain evidence | Blank policy | Historical / evidence disposition |
|---:|---|---|---|---|---|---|
| 1 | `COMMODITY_RELEASED_TYPE` | p.1 / A6 | `SINGLE_SELECT_ENUM` | Natural Gas; Propane Gas; Synthetic Gas; Hydrogen Gas; Landfill Gas; Other Gas. Other Gas has a separate descriptive field. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `HISTORICAL_COMPATIBILITY_UNVERIFIED`; `EVIDENCE_REQUIRED` for exact tokens, case, and historical option availability. |
| 2 | `ON_OFF_SHORE` | p.4 / B1 | `BINARY_YES_NO` | “Was the origin of the Incident onshore?” Yes/No; Rev. 9/2023 says auto-populated based on A14. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `HISTORICAL_COMPATIBILITY_UNVERIFIED`; `EVIDENCE_REQUIRED` for export tokens and historical manual/automatic population behavior. |
| 3 | `ONSHORE_STATE_ABBREVIATION` | p.4 / B2 | `STATE_CODE` | State field in the Onshore branch. No accepted code enumeration is printed. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `EVIDENCE_REQUIRED` for code system, accepted states/territories, casing, padding and serialization. |
| 4 | `FEDERAL` | p.4 / B8 | `BINARY_YES_NO` | Whether incident was on Federal land other than OCS; Yes/No. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `EVIDENCE_REQUIRED` for exact exported Yes/No tokens and any historical differences. |
| 5 | `LOCATION_TYPE` | p.4 / B9 | `SINGLE_SELECT_ENUM` | Operator-controlled property; Pipeline right-of-way. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `EVIDENCE_REQUIRED` for exact tokens, punctuation and casing. |
| 6 | `CROSSING` | p.4 / B11 | `BINARY_YES_NO` | Whether incident occurred in a crossing; Yes/No. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `EVIDENCE_REQUIRED` for exact exported tokens. |
| 7 | `BRIDGE_CROSSING_IND` | p.4 / B11 | `CHECKBOX_IND` | Bridge crossing checkbox under “If Yes, specify type.” | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `EVIDENCE_REQUIRED` for checkbox encoding, including unchecked/blank distinctions. |
| 8 | `BRIDGE_TYPE` | p.4 / B11 | `SINGLE_SELECT_ENUM` | Cased; Uncased. The form does not mark this pair “select all that apply.” | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `EVIDENCE_REQUIRED` for exact tokens and whether the export can contain combinations. |
| 9 | `RAILROAD_CROSSING_IND` | p.4 / B11 | `CHECKBOX_IND` | Railroad crossing checkbox. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `EVIDENCE_REQUIRED` for checkbox encoding. |
| 10 | `RAILROAD_TYPE` | p.4 / B11 | `MULTI_SELECT_ENUM` | Cased; Uncased; Bored/drilled. The form explicitly says “select all that apply.” | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `EVIDENCE_REQUIRED` for literal choice tokens, multi-value delimiter/ordering/escaping and empty-selection behavior. |
| 11 | `ROAD_CROSSING_IND` | p.4 / B11 | `CHECKBOX_IND` | Road crossing checkbox. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `EVIDENCE_REQUIRED` for checkbox encoding. |
| 12 | `ROAD_TYPE` | p.4 / B11 | `MULTI_SELECT_ENUM` | Cased; Uncased; Bored/drilled. The form explicitly says “select all that apply.” | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `EVIDENCE_REQUIRED` for literal choice tokens, multi-value delimiter/ordering/escaping and empty-selection behavior. |
| 13 | `WATER_CROSSING_IND` | p.4 / B11 | `CHECKBOX_IND` | Water crossing checkbox. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `EVIDENCE_REQUIRED` for checkbox encoding. |
| 14 | `WATER_TYPE` | p.4 / B11 | `SINGLE_SELECT_ENUM` | Cased; Uncased. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `EVIDENCE_REQUIRED` for exact tokens and historical compatibility. |
| 15 | `WATER_DEPTH` | p.4 / B11 | `NUMERIC_MEASUREMENT` | Approximate water depth at incident point, feet; form also displays an “OR Unknown” choice. No separate annotated Unknown-indicator column is shown. | `ELIGIBLE_BUT_BLANK`; do not turn blank into zero or Unknown. | `EVIDENCE_REQUIRED` for numeric grammar, units in export, precision, bounds, Unknown serialization and any sentinel. |
| 16 | `WATER_SUBTYPE` | p.4 / B11 | `SINGLE_SELECT_ENUM` | Shoreline/Bank/Marsh crossing; below water in bored/drilled crossing; below water buried below bottom (not bored/drilled); below water on or above bottom. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `HISTORICAL_COMPATIBILITY_UNVERIFIED`; `EVIDENCE_REQUIRED` for exact tokens and revision-specific vocabulary. |
| 17 | `CROSSING_100_FEET` | p.4 / B11 | `BINARY_YES_NO` | Whether water crossing is 100 feet or more in length from high-water mark to high-water mark; Yes/No. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `HISTORICAL_COMPATIBILITY_UNVERIFIED`; `EVIDENCE_REQUIRED` for tokens and historical presence/availability. |
| 18 | `OFF_WATER_DEPTH` | p.4 / B12 | `NUMERIC_MEASUREMENT` | Approximate water depth at incident point, feet, in Offshore branch. | `ELIGIBLE_BUT_BLANK`; do not infer zero or N/A. | `EVIDENCE_REQUIRED` for numeric grammar, precision, bounds, blank and sentinel conventions. |
| 19 | `OFF_ACCIDENT_ORIGIN` | p.4 / B13 | `SINGLE_SELECT_ENUM` (provisional mapping) | B13 asks “Origin of Incident” and presents In State waters versus On the Outer Continental Shelf (OCS). **The annotated PDF does not visibly overlay the exact column name `OFF_ACCIDENT_ORIGIN` on these choices.** | `ELIGIBLE_BUT_BLANK`; validate nonblank only if mapping is independently confirmed. | `CONTEXTUAL_MAPPING_ONLY`; `EVIDENCE_REQUIRED` to confirm exact exported-column association and literal tokens. Do not treat the contextual question association as an exact overlay. |
| 20 | `OFFSHORE_STATE_ABBREVIATION` | p.4 / B13 | `STATE_CODE` | State field for the In State waters branch. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `EVIDENCE_REQUIRED` for accepted code system/list, casing, padding and serialization. |
| 21 | `OFFSHORE_COUNTY_NAME` | p.4 / B13 | `FREE_TEXT_NONBLANK` | “Nearest County/Parish” text field. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `EVIDENCE_REQUIRED` for text encoding, normalization, geographic naming standard and whether any coded representation is used. Do not impose a county vocabulary. |
| 22 | `OCS_TYPE` | p.4 / B13 | `SINGLE_SELECT_ENUM` | OCS–Alaska; OCS–Atlantic; OCS–Gulf of Mexico; OCS–Pacific (Rev. 9/2023 wording). | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `HISTORICAL_COMPATIBILITY_UNVERIFIED`; `EVIDENCE_REQUIRED` for exact tokens and revision-specific Gulf wording. |
| 23 | `OFF_AREA_ACCIDENT_TYPE` | p.4 / B14 | `SINGLE_SELECT_ENUM` | Shoreline/Bank/Marsh crossing or shore approach; below water, pipe buried/jetted below seabed; below water, pipe on/above seabed; splash zone of riser; riser outside splash zone including bend; platform. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `EVIDENCE_REQUIRED` for exact tokens, punctuation and historical option compatibility. |
| 24 | `PIPE_FACILITY_TYPE` | p.5 / C1 | `SINGLE_SELECT_ENUM` | Interstate; Intrastate. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `EVIDENCE_REQUIRED` for exact tokens and casing. |
| 25 | `SYSTEM_PART_INVOLVED` | p.2 / A14 | `SINGLE_SELECT_ENUM` | Belowground Storage (including associated equipment/piping); Aboveground Storage (including associated equipment/piping); Onshore Compressor Station; Onshore Regulator/Metering Station; Onshore Pipeline (including valve sites); Offshore Platform (including platform-mounted equipment/piping); Offshore Pipeline (including riser and riser bend). | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `HISTORICAL_COMPATIBILITY_UNVERIFIED`; `EVIDENCE_REQUIRED` for exact tokens and question-location/revision behavior. |
| 26 | `CLASS_LOCATION_TYPE` | p.7 / D1 | `SINGLE_SELECT_ENUM` | Class 1 Location; Class 2 Location; Class 3 Location; Class 4 Location. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `EVIDENCE_REQUIRED` for exact exported tokens and whether the word “Location” is retained. |
| 27 | `COULD_BE_HCA` | p.7 / D2 | `BINARY_YES_NO` | Whether incident occurred in a High Consequence Area; Yes/No. Form instructions refer to segment classification in the operator's Integrity Management Program at incident time. | `ELIGIBLE_BUT_BLANK`; do not convert blank to No. | `EVIDENCE_REQUIRED` for tokens and exact historical semantics. Form-level meaning does not prove pre-event availability for the project's prediction-time estimand. |
| 28 | `DETERMINATION_METHOD` | p.7 / D2a | `SINGLE_SELECT_ENUM` | Method 1 (Class Location); Method 2 (PIR), shown conditional on HCA = Yes. | `ELIGIBLE_BUT_BLANK`; do not infer No or structural N/A from blank. | `HISTORICAL_COMPATIBILITY_UNVERIFIED`; `EVIDENCE_REQUIRED` for exact tokens and historical wording/conditional behavior. |
| 29 | `PIR_RADIUS` | p.7 / D3 | `NUMERIC_MEASUREMENT` | Potential Impact Radius in feet. Rev. 9/2023 shows a separate `NOT_FLAMMABLE_IND` indicator beside “Not Flammable”; this is not a literal value of `PIR_RADIUS` established by the PDF. | `ELIGIBLE_BUT_BLANK`; do not convert blank to zero or Not Flammable. | `HISTORICAL_COMPATIBILITY_UNVERIFIED`; `EVIDENCE_REQUIRED` for numeric grammar, precision, bounds, sentinel behavior and historical relationship to separate indicator. |
| 30 | `MOP_PSIG` | p.8 / E2 | `NUMERIC_MEASUREMENT` | Maximum Allowable Operating Pressure at point and time of incident, psig. | `ELIGIBLE_BUT_BLANK`; do not infer zero or N/A. | `EVIDENCE_REQUIRED` for numeric grammar, precision, bounds and sentinel behavior. Owner-approved pre-incident asset-specification assumption remains an assumption, not historical availability proof. |
| 31 | `PRESSURE_RESTRICTION_IND` | p.8 / E4 | `BINARY_YES_NO` | Whether system/facility was operating under an established pressure restriction below normally allowed MAOP; No/Yes. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `EVIDENCE_REQUIRED` for exact exported tokens and historical compatibility. |
| 32 | `PIPELINE_FUNCTION` | p.8 / E9 | `SINGLE_SELECT_ENUM` | Transmission System; Transmission Line of Distribution System; Type A Gathering; Type B Gathering; Type C Gathering; Transmission in Storage Field; Offshore Gathering. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `HISTORICAL_COMPATIBILITY_UNVERIFIED`; `EVIDENCE_REQUIRED` for exact tokens and revision-specific category availability. Type C is a known post-Train temporal category in project records. |
| 33 | `SCADA_IN_PLACE_IND` | p.9 / E10 | `BINARY_YES_NO` | Whether a SCADA-based system was in place on the pipeline/facility; No/Yes. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `HISTORICAL_COMPATIBILITY_UNVERIFIED`; `EVIDENCE_REQUIRED` for exact tokens and historical question numbering/behavior. |

### 3.1 Specific mapping cautions

**`OFF_ACCIDENT_ORIGIN`:** B13's two visible origin choices provide contextual support for the field's intended concept, but the PDF does not show that exact overlay label adjacent to those choices. The association must remain provisional until separately verified. It is not counted as an exact overlay-confirmed mapping.

**`PIR_RADIUS` / `NOT_FLAMMABLE_IND`:** The separate indicator is outside the 33 locked fields. Do not create a `PIR_RADIUS = Not Flammable` token from the Rev. 9/2023 form. A blank Primary Set A PIR field remains blank unless separately resolved under an approved policy.

**`WATER_DEPTH`:** The form displays an Unknown choice but the PDF shows no separate annotated Unknown-indicator column. Its exported representation is unresolved.

**`RAILROAD_TYPE` and `ROAD_TYPE`:** Both are marked “select all that apply.” Their multi-select export representation is unknown. Do not assume comma, semicolon, pipe, whitespace, repeated tokens, or ordering.

**`ON_OFF_SHORE`:** Rev. 9/2023 says auto-populated from A14. This does not establish how earlier records were generated or whether historical export values are always populated.

**`PIPELINE_FUNCTION`:** The owner-locked Layer 1 record identifies `TYPE C GATHERING` as a category first observed in 2022 and absent from Train/Validation in the accepted audit. This is a known temporal unseen-category issue. The form's current category list must not be used to imply that the Train-only vocabulary is exhaustive.

---

## 4. Pre-registered Stage 3 serialization-question checklist

This checklist is registered before any Stage 3 data inspection. It defines questions to answer, not expected answers. No Stage 3 audit is authorized by this document.

### 4.1 General export representation — all 33 fields

1. What is the exact serialized representation of each form-level choice, including spelling, capitalization, punctuation, whitespace, and Unicode characters?
2. Are categorical values exported as labels, abbreviations, numeric codes, or another representation?
3. Are Yes/No values consistently encoded, and are checkbox indicators encoded differently from radio/select Yes/No questions?
4. Are empty cells truly empty in the TSV, or are any literal strings used for unknown, unavailable, or not applicable?
5. Are leading/trailing spaces possible or systematically trimmed?
6. Is there any quoting, escaping, or embedded delimiter convention relevant to field values?
7. Do historical exports use a different serialization convention from the current form?
8. Are any form choices absent from the export because of conditional logic, auto-population, or data transformation?
9. Can the field be populated in a supplemental/final report differently from an original report? If the audit scope cannot establish this, record the limitation rather than broadening the scope.
10. Which conclusions are directly observed in Train and which remain unsupported beyond Train?

### 4.2 Binary and checkbox fields

For `ON_OFF_SHORE`, `FEDERAL`, `CROSSING`, `BRIDGE_CROSSING_IND`, `RAILROAD_CROSSING_IND`, `ROAD_CROSSING_IND`, `WATER_CROSSING_IND`, `CROSSING_100_FEET`, `COULD_BE_HCA`, `PRESSURE_RESTRICTION_IND`, and `SCADA_IN_PLACE_IND`:

- What exact nonblank tokens occur?
- Are binary Yes/No question columns encoded identically to checkbox indicator columns?
- Are there non-Yes/No values, such as unknown or other codes?
- Is an unchecked checkbox represented by blank, a negative token, or another value?
- Does any observed value reflect a form-version or report-type difference?

Do not infer that a blank checkbox means No.

### 4.3 Single-select categorical fields

For `COMMODITY_RELEASED_TYPE`, `LOCATION_TYPE`, `BRIDGE_TYPE`, `WATER_TYPE`, `WATER_SUBTYPE`, `OFF_ACCIDENT_ORIGIN` (if its mapping is confirmed), `OCS_TYPE`, `OFF_AREA_ACCIDENT_TYPE`, `PIPE_FACILITY_TYPE`, `SYSTEM_PART_INVOLVED`, `CLASS_LOCATION_TYPE`, `DETERMINATION_METHOD`, and `PIPELINE_FUNCTION`:

- What exact serialized tokens occur for each form-level choice?
- Are any values combined, abbreviated, or normalized?
- Are historical variants observable in the Train window?
- Does any field contain a token not explained by the sampled form crosswalk?
- For `OFF_ACCIDENT_ORIGIN`, can the exact source-column association be verified without using the target or post-Train data?

### 4.4 Multi-select fields

For `RAILROAD_TYPE` and `ROAD_TYPE`:

- How are multiple selected choices represented in one exported cell?
- What delimiter, escaping, and ordering convention is used, if any?
- Can the same choice be repeated?
- How is a single selected value represented compared with multiple selections?
- How are no selections and missing responses represented?
- Are the values emitted as labels or codes?

No delimiter or ordering convention may be assumed before evidence is observed.

### 4.5 Numeric fields

For `WATER_DEPTH`, `OFF_WATER_DEPTH`, `PIR_RADIUS`, and `MOP_PSIG`:

- What numeric grammar is used (integer, decimal, sign, decimal separator, exponent, leading zeros)?
- What precision/scale is observed? Does the export preserve decimal trailing zeros?
- Are units implicit in the field name/form or included in the cell?
- Are thousands separators or other locale-specific formatting present?
- What representations, if any, are used for Unknown, unavailable, not applicable, or other nonnumeric states?
- Are numeric zero and blank distinguishable?
- Are negative values present, and if so, are they valid, sentinel-like, or anomalous? Do not decide from observation alone.
- What are the actual observed minima/maxima in Train? Report as descriptive observations only; do not promote them to permissible bounds.
- Does the field's meaning or serialization differ across form/report revisions?

Specific safeguards:

- `WATER_DEPTH`: determine how the form's Unknown choice is represented; no separate Unknown overlay is shown.
- `OFF_WATER_DEPTH`: determine whether blank has any special meaning; do not infer a sentinel.
- `PIR_RADIUS`: investigate its relationship to the separate `NOT_FLAMMABLE_IND` only if that column is available within the expressly authorized scope; do not add it to Primary Set A.
- `MOP_PSIG`: preserve the distinction between the form's incident-time wording and the project's owner-approved pre-incident asset-specification assumption.

### 4.6 Geographic fields

For `ONSHORE_STATE_ABBREVIATION` and `OFFSHORE_STATE_ABBREVIATION`:

- What exact state/territory tokens are observed?
- Are abbreviations upper- or lower-case?
- Are leading/trailing spaces or padding present?
- Does the export use postal abbreviations, another code system, or a numeric code?
- Are historical variants present?

For `OFFSHORE_COUNTY_NAME`:

- Is the cell free text, a normalized county/parish label, a code, or a mixed representation?
- What punctuation, suffix, abbreviation, and whitespace patterns occur?
- Are duplicate names across jurisdictions disambiguated?
- Are any non-name codes or sentinel values observed?

Observed Train values are not an authoritative complete geographic vocabulary.

---

## 5. Stage 3 Train-only audit: permitted interpretation and hard limits

Any future Stage 3 audit, if separately and explicitly authorized, is limited to read-only inspection of the Train partition, `IYEAR` 2010–2017, for the pre-registered serialization questions in Section 4.

**The Stage 3 Train-only audit establishes observed serialization conventions in the inspected Train records only. It does not establish an exhaustive vocabulary for post-2017 data, Validation, Test_1, Test_2, Partial_2026, later PHMSA forms, or all historical report types.**

In particular:

- A category not observed in Train is not thereby invalid.
- A value observed in Train is not automatically a valid value for every later form revision.
- Train extrema are descriptive and must not be treated as valid numeric bounds.
- No post-2017 rows may be inspected to complete or validate the Stage 3 token inventory.
- No target-informed selection or filtering is permitted.
- Any ambiguity not resolvable within the authorized Train-only scope remains `EVIDENCE_REQUIRED` or `HISTORICAL_COMPATIBILITY_UNVERIFIED`.

The Stage 3 audit must not materialize an MDM, fit preprocessing, perform CV, calibration, conformal fitting, SHAP, model fitting, or training. Any such activity would require separate authorization.

---

## 6. Current unresolved production-contract items

The Stage 1 evidence inventory does not define implementation-ready accepted domains for any field. In particular:

1. Exact serialized tokens, casing and whitespace rules for all fields remain `EVIDENCE_REQUIRED`.
2. Binary Yes/No tokens and checkbox indicator encoding remain `EVIDENCE_REQUIRED`.
3. Multi-select serialization for `RAILROAD_TYPE` and `ROAD_TYPE` remains `EVIDENCE_REQUIRED`.
4. Numeric syntax, precision, bounds and sentinel rules for the four numeric fields remain `EVIDENCE_REQUIRED`.
5. State code system and accepted values remain `EVIDENCE_REQUIRED`.
6. County/parish representation and normalization remain `EVIDENCE_REQUIRED`.
7. Exact overlay-to-column mapping for `OFF_ACCIDENT_ORIGIN` remains `CONTEXTUAL_MAPPING_ONLY` and `EVIDENCE_REQUIRED`.
8. Historical form/version applicability and export behavior remain unverified where tagged.
9. No form-level choice list is to be treated as a proven exhaustive historical export vocabulary.
10. No rule may be promoted to production solely because it is conventional in the pipeline industry or appears in a small sample.

**Stage 1 conclusion:** 33/33 locked fields have a design inventory entry and a form-question reference/context. Exact exported tokens and production domain contracts are not established. Production-ready validators: **0/33**.

---

## 7. Governance and authorization boundary

This document is design-only.

- No validator code is implemented or authorized.
- No incident TXT data has been accessed or materialized for this Stage 1 work.
- No Layer 1 v4.9 data artifacts have been accessed or materialized.
- The uploaded PHMSA PDF is the only PHMSA source artifact inspected for this Stage 1 work.
- No changes to the raw archive, Layer 1, source scripts, manifests, symlinks, or protected branch are authorized.
- `main` must remain at `534177f7f52895523743399eea30b40f403ad426`; this document must not be merged.
- Real-data MDM materialization, preprocessing, CV, calibration, conformal fitting, SHAP, model fitting and training remain **NOT AUTHORIZED / STOPPED**.
- G01 Overall and G04 Overall remain **UNRESOLVED**.
- Reviewer #2 Stage 2 review is requested on this design draft. Reviewer #2 approval, if granted, approves design only and does not authorize Stage 3 data access or implementation.

**Stage 1 disposition:** DRAFT CREATED FOR INDEPENDENT REVIEW — NO EXECUTION AUTHORITY.
