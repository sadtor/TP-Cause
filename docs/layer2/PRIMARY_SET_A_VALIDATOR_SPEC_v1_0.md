# TP-Cause — Primary Set A v1.0 Field Validator Specification

**Document status:** STAGE 4 DOCUMENTATION-ONLY REVISION — TRAIN SERIALIZATION EVIDENCE INCORPORATED; NOT IMPLEMENTATION-READY  
**Review status:** Reviewer #2 Stage 2 design review recorded as PASS; Stage 4 revision pending Reviewer #2 review  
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
- `CHECKBOX_IND`: a separate checkbox/indicator field corresponding to a marked form choice; a blank remains blank and is never assumed to mean No.
- `SINGLE_SELECT_ENUM`: one choice from a form-level list, including categorical location labels such as ONSHORE/OFFSHORE.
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
4. **Export tokens and serialization:** the PDF alone does not establish these. The owner-supplied Stage 3 Train-only aggregate audit now provides direct observations for 2010–2017 only; it does not establish exhaustive domains or post-2017 compatibility. Unobserved items remain `EVIDENCE_REQUIRED`.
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

| # | Exact column | PDF page / question | Archetype | Form-level domain evidence | Blank policy | Historical / evidence disposition | Stage 3 Train observation (2010–2017) |
|---:|---|---|---|---|---|---|---|
| 1 | `COMMODITY_RELEASED_TYPE` | p.1 / A6 | `SINGLE_SELECT_ENUM` | Natural Gas; Propane Gas; Synthetic Gas; Hydrogen Gas; Landfill Gas; Other Gas. Other Gas has a separate descriptive field. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. | `HISTORICAL_COMPATIBILITY_UNVERIFIED`; `EVIDENCE_REQUIRED` for exact tokens, case, and historical option availability. | Train: NATURAL GAS 944; OTHER GAS 9; HYDROGEN GAS 1; LANDFILL GAS 1; blank 30. Propane/Synthetic not observed. |
| 2 | `ON_OFF_SHORE` | p.4 / B1 | `SINGLE_SELECT_ENUM` | The form asks whether the origin was onshore and Rev. 9/2023 says the field is auto-populated based on A14; the Train export uses the categorical labels `ONSHORE` and `OFFSHORE`, not `YES`/`NO`. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `HISTORICAL_COMPATIBILITY_UNVERIFIED`; `EVIDENCE_REQUIRED` for export tokens and historical manual/automatic population behavior. | Train: ONSHORE 827; OFFSHORE 158; blank 0. Single-select location tokens, not Yes/No. |
| 3 | `ONSHORE_STATE_ABBREVIATION` | p.4 / B2 | `STATE_CODE` | State field in the Onshore branch. No accepted code enumeration is printed. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `EVIDENCE_REQUIRED` for code system, accepted states/territories, casing, padding and serialization. | Train: 42 distinct uppercase two-letter tokens among 827 nonblank; 158 blank. Not a complete code list. |
| 4 | `FEDERAL` | p.4 / B8 | `BINARY_YES_NO` | Whether incident was on Federal land other than OCS; Yes/No. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `EVIDENCE_REQUIRED` for exact exported Yes/No tokens and any historical differences. | Train: YES 19; NO 808; blank 158. |
| 5 | `LOCATION_TYPE` | p.4 / B9 | `SINGLE_SELECT_ENUM` | Operator-controlled property; Pipeline right-of-way. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `EVIDENCE_REQUIRED` for exact tokens, punctuation and casing. | Train: OPERATOR-CONTROLLED PROPERTY 376; PIPELINE RIGHT-OF-WAY 451; blank 158. |
| 6 | `CROSSING` | p.4 / B11 | `BINARY_YES_NO` | Whether incident occurred in a crossing; Yes/No. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `EVIDENCE_REQUIRED` for exact exported tokens. | Train: YES 60; NO 767; blank 158. |
| 7 | `BRIDGE_CROSSING_IND` | p.4 / B11 | `CHECKBOX_IND` | Bridge crossing checkbox under “If Yes, specify type.” | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `EVIDENCE_REQUIRED` for checkbox encoding, including unchecked/blank distinctions. | Train: YES 2; blank 983; no NO token observed. Blank is not inferred NO. |
| 8 | `BRIDGE_TYPE` | p.4 / B11 | `SINGLE_SELECT_ENUM` | Cased; Uncased. The form does not mark this pair “select all that apply.” | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `EVIDENCE_REQUIRED` for exact tokens and whether the export can contain combinations. | Train: UNCASED 2; blank 983. CASED form choice not observed. |
| 9 | `RAILROAD_CROSSING_IND` | p.4 / B11 | `CHECKBOX_IND` | Railroad crossing checkbox. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `EVIDENCE_REQUIRED` for checkbox encoding. | Train: YES 1; blank 984; no NO token observed. Blank is not inferred NO. |
| 10 | `RAILROAD_TYPE` | p.4 / B11 | `MULTI_SELECT_ENUM` | Cased; Uncased; Bored/drilled. The form explicitly says “select all that apply.” | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `EVIDENCE_REQUIRED` for literal choice tokens, multi-value delimiter/ordering/escaping and empty-selection behavior. | Train: CASED 1; blank 984. No multi-selection serialization observed. |
| 11 | `ROAD_CROSSING_IND` | p.4 / B11 | `CHECKBOX_IND` | Road crossing checkbox. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `EVIDENCE_REQUIRED` for checkbox encoding. | Train: YES 24; blank 961; no NO token observed. Blank is not inferred NO. |
| 12 | `ROAD_TYPE` | p.4 / B11 | `MULTI_SELECT_ENUM` | Cased; Uncased; Bored/drilled. The form explicitly says “select all that apply.” | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `EVIDENCE_REQUIRED` for literal choice tokens, multi-value delimiter/ordering/escaping and empty-selection behavior. | Train: CASED 7; UNCASED 12; BORED/DRILLED 5; blank 961. Slash is part of observed token; delimiter unproven. |
| 13 | `WATER_CROSSING_IND` | p.4 / B11 | `CHECKBOX_IND` | Water crossing checkbox. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `EVIDENCE_REQUIRED` for checkbox encoding. | Train: YES 33; blank 952; no NO token observed. Blank is not inferred NO. |
| 14 | `WATER_TYPE` | p.4 / B11 | `SINGLE_SELECT_ENUM` | Cased; Uncased. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `EVIDENCE_REQUIRED` for exact tokens and historical compatibility. | Train: UNCASED 33; blank 952. CASED form choice not observed. |
| 15 | `WATER_DEPTH` | p.4 / B11 | `NUMERIC_MEASUREMENT` | Approximate water depth at incident point, feet; form also displays an “OR Unknown” choice. No separate annotated Unknown-indicator column is shown. | `ELIGIBLE_BUT_BLANK`; do not turn blank into zero or Unknown. |  `EVIDENCE_REQUIRED` for numeric grammar, units in export, precision, bounds, Unknown serialization and any sentinel. | Train: numeric values 27 (integers, 1–90) and literal UNKNOWN 4; blank 954. Preserve UNKNOWN distinctly. |
| 16 | `WATER_SUBTYPE` | p.4 / B11 | `SINGLE_SELECT_ENUM` | Shoreline/Bank/Marsh crossing; below water in bored/drilled crossing; below water buried below bottom (not bored/drilled); below water on or above bottom. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `HISTORICAL_COMPATIBILITY_UNVERIFIED`; `EVIDENCE_REQUIRED` for exact tokens and revision-specific vocabulary. | Train: `"BELOW WATER, PIPE BURIED BELOW BOTTOM (NOT IN BORED/DRILLED CROSSING)"` 14; `"BELOW WATER, PIPE IN BORED/DRILLED CROSSING"` 2; `"BELOW WATER, PIPE ON OR ABOVE BOTTOM"` 12; `SHORELINE/BANK/MARSH CROSSING` 5; blank 952. Preserve quote characters. |
| 17 | `CROSSING_100_FEET` | p.4 / B11 | `BINARY_YES_NO` | Whether water crossing is 100 feet or more in length from high-water mark to high-water mark; Yes/No. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `HISTORICAL_COMPATIBILITY_UNVERIFIED`; `EVIDENCE_REQUIRED` for tokens and historical presence/availability. | Train: blank 985; no nonblank token observed. |
| 18 | `OFF_WATER_DEPTH` | p.4 / B12 | `NUMERIC_MEASUREMENT` | Approximate water depth at incident point, feet, in Offshore branch. | `ELIGIBLE_BUT_BLANK`; do not infer zero or N/A. |  `EVIDENCE_REQUIRED` for numeric grammar, precision, bounds, blank and sentinel conventions. | Train: 157 unsigned integers, range 4–650; blank 828. Descriptive only, not bounds. |
| 19 | `OFF_ACCIDENT_ORIGIN` | p.4 / B13 | `SINGLE_SELECT_ENUM` (provisional mapping) | B13 asks “Origin of Incident” and presents In State waters versus On the Outer Continental Shelf (OCS). **The annotated PDF does not visibly overlay the exact column name `OFF_ACCIDENT_ORIGIN` on these choices.** | `ELIGIBLE_BUT_BLANK`; validate nonblank only if mapping is independently confirmed. |  `CONTEXTUAL_MAPPING_ONLY`; `EVIDENCE_REQUIRED` to confirm exact exported-column association and literal tokens. Do not treat the contextual question association as an exact overlay. | Train: raw values 23 IN STATE WATERS and 135 ON THE OUTER CONTINENTAL SHELF (OCS); blank 827. Exact PDF overlay mapping remains unconfirmed. |
| 20 | `OFFSHORE_STATE_ABBREVIATION` | p.4 / B13 | `STATE_CODE` | State field for the In State waters branch. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `EVIDENCE_REQUIRED` for accepted code system/list, casing, padding and serialization. | Train: AL 1; LA 12; TX 10; 23 nonblank total. Not a complete code list. |
| 21 | `OFFSHORE_COUNTY_NAME` | p.4 / B13 | `FREE_TEXT_NONBLANK` | “Nearest County/Parish” text field. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `EVIDENCE_REQUIRED` for text encoding, normalization, geographic naming standard and whether any coded representation is used. Do not impose a county vocabulary. | Train: 14 distinct nonblank free-text strings (21 records); spelling/variant differences observed. No county vocabulary inferred. |
| 22 | `OCS_TYPE` | p.4 / B13 | `SINGLE_SELECT_ENUM` | OCS–Alaska; OCS–Atlantic; OCS–Gulf of Mexico; OCS–Pacific (Rev. 9/2023 wording). | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `HISTORICAL_COMPATIBILITY_UNVERIFIED`; `EVIDENCE_REQUIRED` for exact tokens and revision-specific Gulf wording. | Train: OCS-GULF OF MEXICO 1; blank 984. Other form choices and historical wording not observed. |
| 23 | `OFF_AREA_ACCIDENT_TYPE` | p.4 / B14 | `SINGLE_SELECT_ENUM` | Shoreline/Bank/Marsh crossing or shore approach; below water, pipe buried/jetted below seabed; below water, pipe on/above seabed; splash zone of riser; riser outside splash zone including bend; platform. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `EVIDENCE_REQUIRED` for exact tokens, punctuation and historical option compatibility. | Train: 121 quoted BELOW WATER, PIPE BURIED OR JETTED BELOW SEABED; 13 quoted BELOW WATER, PIPE ON OR ABOVE SEABED; 3 quoted PORTION OF RISER OUTSIDE OF SPLASH ZONE, INCLUDING RISER BEND; unquoted PLATFORM 15; SPLASH ZONE OF RISER 6. |
| 24 | `PIPE_FACILITY_TYPE` | p.5 / C1 | `SINGLE_SELECT_ENUM` | Interstate; Intrastate. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `EVIDENCE_REQUIRED` for exact tokens and casing. | Train: INTERSTATE 681; INTRASTATE 304. |
| 25 | `SYSTEM_PART_INVOLVED` | p.2 / A14 | `SINGLE_SELECT_ENUM` | Belowground Storage (including associated equipment/piping); Aboveground Storage (including associated equipment/piping); Onshore Compressor Station; Onshore Regulator/Metering Station; Onshore Pipeline (including valve sites); Offshore Platform (including platform-mounted equipment/piping); Offshore Pipeline (including riser and riser bend). | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `HISTORICAL_COMPATIBILITY_UNVERIFIED`; `EVIDENCE_REQUIRED` for exact tokens and question-location/revision behavior. | Train raw tokens/counts: `"ABOVEGROUND STORAGE, INCLUDING ASSOCIATED EQUIPMENT AND PIPING"` 7; `"BELOWGROUND STORAGE, INCLUDING ASSOCIATED EQUIPMENT AND PIPING"` 30; `"OFFSHORE PIPELINE, INCLUDING RISER AND RISER BEND"` 143; `"OFFSHORE PLATFORM, INCLUDING PLATFORM-MOUNTED EQUIPMENT AND PIPING"` 15; `"ONSHORE PIPELINE, INCLUDING VALVE SITES"` 462; `ONSHORE COMPRESSOR STATION EQUIPMENT AND PIPING` 248; `ONSHORE REGULATOR/METERING STATION EQUIPMENT AND PIPING` 80. Preserve literal quote characters. |
| 26 | `CLASS_LOCATION_TYPE` | p.7 / D1 | `SINGLE_SELECT_ENUM` | Class 1 Location; Class 2 Location; Class 3 Location; Class 4 Location. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `EVIDENCE_REQUIRED` for exact exported tokens and whether the word “Location” is retained. | Train: `CLASS 1 LOCATION` 792; `CLASS 2 LOCATION` 78; `CLASS 3 LOCATION` 108; `CLASS 4 LOCATION` 7. |
| 27 | `COULD_BE_HCA` | p.7 / D2 | `BINARY_YES_NO` | Whether incident occurred in a High Consequence Area; Yes/No. Form instructions refer to segment classification in the operator's Integrity Management Program at incident time. | `ELIGIBLE_BUT_BLANK`; do not convert blank to No. |  `EVIDENCE_REQUIRED` for tokens and exact historical semantics. Form-level meaning does not prove pre-event availability for the project's prediction-time estimand. | Train: YES 85; NO 900; blank 0. Aggregate counts do not establish row-wise relationship to DETERMINATION_METHOD. |
| 28 | `DETERMINATION_METHOD` | p.7 / D2a | `SINGLE_SELECT_ENUM` | Method 1 (Class Location); Method 2 (PIR), shown conditional on HCA = Yes. | `ELIGIBLE_BUT_BLANK`; do not infer No or structural N/A from blank. |  `HISTORICAL_COMPATIBILITY_UNVERIFIED`; `EVIDENCE_REQUIRED` for exact tokens and historical wording/conditional behavior. | Train: METHOD1 16; METHOD2 68; blank 901. Aggregate counts do not establish row-wise relationship to COULD_BE_HCA. |
| 29 | `PIR_RADIUS` | p.7 / D3 | `NUMERIC_MEASUREMENT` | Potential Impact Radius in feet. Rev. 9/2023 shows a separate `NOT_FLAMMABLE_IND` indicator beside “Not Flammable”; this is not a literal value of `PIR_RADIUS` established by the PDF. | `ELIGIBLE_BUT_BLANK`; do not convert blank to zero or Not Flammable. |  `HISTORICAL_COMPATIBILITY_UNVERIFIED`; `EVIDENCE_REQUIRED` for numeric grammar, precision, bounds, sentinel behavior and historical relationship to separate indicator. | Train: 983 unsigned integers, range 1–5097; blank 2. NOT_FLAMMABLE_IND was excluded; no row-wise relationship or sentinel meaning assessed. |
| 30 | `MOP_PSIG` | p.8 / E2 | `NUMERIC_MEASUREMENT` | Maximum Allowable Operating Pressure at point and time of incident, psig. | `ELIGIBLE_BUT_BLANK`; do not infer zero or N/A. |  `EVIDENCE_REQUIRED` for numeric grammar, precision, bounds and sentinel behavior. Owner-approved pre-incident asset-specification assumption remains an assumption, not historical availability proof. | Train: 984 integer strings and 1 decimal string (one decimal place); unsigned; 3 literal zeroes; range 0–5000. Zero is observed, not a missing sentinel. |
| 31 | `PRESSURE_RESTRICTION_IND` | p.8 / E4 | `BINARY_YES_NO` | Whether system/facility was operating under an established pressure restriction below normally allowed MAOP; No/Yes. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `EVIDENCE_REQUIRED` for exact exported tokens and historical compatibility. | Train: YES 20; NO 965; blank 0. |
| 32 | `PIPELINE_FUNCTION` | p.8 / E9 | `SINGLE_SELECT_ENUM` | Transmission System; Transmission Line of Distribution System; Type A Gathering; Type B Gathering; Type C Gathering; Transmission in Storage Field; Offshore Gathering. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `HISTORICAL_COMPATIBILITY_UNVERIFIED`; `EVIDENCE_REQUIRED` for exact tokens and revision-specific category availability. Type C is a known post-Train temporal category in project records. | Train: OFFSHORE GATHERING 46; TRANSMISSION IN STORAGE FIELD 28; TRANSMISSION LINE OF DISTRIBUTION SYSTEM 42; TRANSMISSION SYSTEM 851; TYPE A GATHERING 13; TYPE B GATHERING 5. TYPE C not observed. |
| 33 | `SCADA_IN_PLACE_IND` | p.9 / E10 | `BINARY_YES_NO` | Whether a SCADA-based system was in place on the pipeline/facility; No/Yes. | `ELIGIBLE_BUT_BLANK`; validate nonblank only. |  `HISTORICAL_COMPATIBILITY_UNVERIFIED`; `EVIDENCE_REQUIRED` for exact tokens and historical question numbering/behavior. | Train: YES 864; NO 121; blank 0. |

### 3.1 Specific mapping cautions

**`OFF_ACCIDENT_ORIGIN`:** B13's two visible origin choices provide contextual support for the field's intended concept, but the PDF does not show that exact overlay label adjacent to those choices. The association must remain provisional until separately verified. It is not counted as an exact overlay-confirmed mapping.

**`PIR_RADIUS` / `NOT_FLAMMABLE_IND`:** The separate indicator is outside the 33 locked fields. Do not create a `PIR_RADIUS = Not Flammable` token from the Rev. 9/2023 form. A blank Primary Set A PIR field remains blank unless separately resolved under an approved policy.

**`WATER_DEPTH`:** The form displays an Unknown choice but the PDF shows no separate annotated Unknown-indicator column. Stage 3 observed four literal `UNKNOWN` cells alongside 27 unsigned integer cells. Preserve the exact nonblank token `UNKNOWN` as a distinct explicit serialized exception; it is not blank, numeric zero, or `N/A`. The form/export relationship remains only Train-observed, not a complete historical rule.

**`RAILROAD_TYPE` and `ROAD_TYPE`:** Both are marked “select all that apply.” Train observed only `CASED` once for `RAILROAD_TYPE`; `ROAD_TYPE` values were `CASED` (7), `UNCASED` (12), and `BORED/DRILLED` (5). The slash is part of the observed token and is not evidence of a multi-value delimiter. No multi-selection serialization was observed. Do not assume comma, semicolon, pipe, whitespace, repeated tokens, or ordering.

**`ON_OFF_SHORE`:** Stage 3 observed `ONSHORE` (827) and `OFFSHORE` (158), with no blanks. Its archetype is `SINGLE_SELECT_ENUM`, not `BINARY_YES_NO`. Rev. 9/2023 says auto-populated from A14; aggregate-only output cannot establish a row-wise relationship with `OFF_ACCIDENT_ORIGIN`, nor how earlier records were generated.

**`PIPELINE_FUNCTION`:** Stage 3 observed six Train categories: `OFFSHORE GATHERING` (46), `TRANSMISSION IN STORAGE FIELD` (28), `TRANSMISSION LINE OF DISTRIBUTION SYSTEM` (42), `TRANSMISSION SYSTEM` (851), `TYPE A GATHERING` (13), and `TYPE B GATHERING` (5). `TYPE C GATHERING` was not observed in Train and remains a known later category from the sampled crosswalk/project records. The form's current category list must not imply that Train vocabulary is exhaustive.

---

## 4. Stage 3 serialization evidence and remaining checklist

The Stage 3 read-only Train serialization audit has been completed under separate direct Owner authorization. The observations below are owner-supplied aggregate JSON output, reviewed at output level by Reviewer #1 and concurred with by Reviewer #2. This section distinguishes observed Train serialization from unresolved export semantics and from any unobserved later-period vocabulary.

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

For binary Yes/No fields `FEDERAL`, `CROSSING`, `CROSSING_100_FEET`, `COULD_BE_HCA`, `PRESSURE_RESTRICTION_IND`, and `SCADA_IN_PLACE_IND`, and checkbox indicator fields `BRIDGE_CROSSING_IND`, `RAILROAD_CROSSING_IND`, `ROAD_CROSSING_IND`, and `WATER_CROSSING_IND` (with `ON_OFF_SHORE` treated separately as a location enum):

- What exact nonblank tokens occur?
- Are binary Yes/No question columns encoded identically to checkbox indicator columns?
- Are there non-Yes/No values, such as unknown or other codes?
- Is an unchecked checkbox represented by blank, a negative token, or another value?
- Does any observed value reflect a form-version or report-type difference?

Do not infer that a blank checkbox means No.

### 4.3 Single-select categorical fields

For `ON_OFF_SHORE`, `COMMODITY_RELEASED_TYPE`, `LOCATION_TYPE`, `BRIDGE_TYPE`, `WATER_TYPE`, `WATER_SUBTYPE`, `OFF_ACCIDENT_ORIGIN` (if its mapping is confirmed), `OCS_TYPE`, `OFF_AREA_ACCIDENT_TYPE`, `PIPE_FACILITY_TYPE`, `SYSTEM_PART_INVOLVED`, `CLASS_LOCATION_TYPE`, `DETERMINATION_METHOD`, and `PIPELINE_FUNCTION`:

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

## 5. Stage 3 Train-only audit: completed scope and hard limits

The completed Stage 3 audit was limited to read-only inspection of the Train partition, `IYEAR` 2010–2017, for the 33 locked Primary Set A fields. It reported aggregate-only summaries and did not retain row-level records.

**The Stage 3 Train-only audit establishes observed serialization conventions in the inspected Train records only. It does not establish an exhaustive vocabulary for post-2017 data, Validation, Test_1, Test_2, Partial_2026, later PHMSA forms, or all historical report types.**

In particular:

- A category not observed in Train is not thereby invalid.
- A value observed in Train is not automatically a valid value for every later form revision.
- Train extrema are descriptive and must not be treated as valid numeric bounds.
- No post-2017 rows may be inspected to complete or validate the Stage 3 token inventory.
- No target-informed selection or filtering is permitted.
- Any ambiguity not resolvable within the authorized Train-only scope remains `EVIDENCE_REQUIRED` or `HISTORICAL_COMPATIBILITY_UNVERIFIED`.

The completed Stage 3 audit did not materialize an MDM, fit preprocessing, perform CV, calibration, conformal fitting, SHAP, model fitting, or training. Each such activity continues to require separate authorization.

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

**Stage 4 conclusion:** Stage 3 has supplied serialization observations for the 985 Train records, but this does not create implementation-ready production domains. Production-ready validators remain **0/33**. Remaining `EVIDENCE_REQUIRED` / `HISTORICAL_COMPATIBILITY_UNVERIFIED` items include: `CROSSING_100_FEET` (all 985 Train cells blank); `RAILROAD_TYPE` and `ROAD_TYPE` multi-select delimiter/ordering/escaping; form categories not observed in Train (including CASED for `BRIDGE_TYPE`/`WATER_TYPE`, PROPANE GAS and SYNTHETIC GAS, OCS categories other than Gulf of Mexico, Type C Gathering, and other listed choices); permissible numeric bounds/precision/sentinel rules for all measurement fields; complete state-code vocabularies; historical version applicability; and the exact `OFF_ACCIDENT_ORIGIN` column-to-question mapping. No observed Train maximum/minimum is promoted to a validation bound.

---


## 7. Stage 4 — Train serialization findings and normalization policy

### 7.1 Raw serialized-token policy

The Stage 3 parser used the locked `csv.QUOTE_NONE` profile. Accordingly, the observed literal outer double-quote characters in comma-containing enum cells are part of the raw serialized cell values. **The validator specification locks preservation of raw serialized tokens: no automatic or silent quote stripping, punctuation normalization, case conversion, trimming, or splitting is permitted.** Any future normalization must be separately designed, reversible, provenance-preserving, and explicitly authorized. The raw source cell remains the auditable source value.

Observed quoted examples include `"BELOW WATER, PIPE BURIED OR JETTED BELOW SEABED"`, `"BELOW WATER, PIPE ON OR ABOVE SEABED"`, `"PORTION OF RISER OUTSIDE OF SPLASH ZONE, INCLUDING RISER BEND"`, and multiple `SYSTEM_PART_INVOLVED` values. Their outer quote characters are retained in the Stage 3 raw tokens; they must not be silently removed.

### 7.2 Corrected archetypes and observed checkbox behavior

- `ON_OFF_SHORE` is `SINGLE_SELECT_ENUM`, with Train tokens `ONSHORE` (827) and `OFFSHORE` (158), not a Yes/No variable.
- `BRIDGE_CROSSING_IND`, `RAILROAD_CROSSING_IND`, `ROAD_CROSSING_IND`, and `WATER_CROSSING_IND` are `CHECKBOX_IND`. Train observed only `YES` plus blank cells: respectively 2/983, 1/984, 24/961, and 33/952. No `NO` token was observed in these four fields. A blank is not to be converted to `NO`.
- Other binary Yes/No fields retain their `BINARY_YES_NO` archetype where the form asks Yes/No and Train observed both tokens or where the inventory describes that question.

### 7.3 Additional exact Train observations

- `DETERMINATION_METHOD`: `METHOD1` 16, `METHOD2` 68, blank 901. These are observed raw tokens; aggregate counts do not establish a row-wise conditional relationship with `COULD_BE_HCA`.
- `OCS_TYPE`: `OCS-GULF OF MEXICO` 1, blank 984. No other OCS category was observed in Train. Do not infer that other form categories are invalid.
- `OFFSHORE_COUNTY_NAME`: 21 nonblank cells and 14 distinct strings; retain as unstandardized free text. Observed spelling variants do not establish a canonical county/parish vocabulary.
- `MOP_PSIG`: 985 nonblank numeric strings; 984 integer lexical forms, one one-decimal-place form; three literal numeric zeroes; observed range 0–5000. Zero is an observed numeric value, not a missing sentinel. Range and precision are descriptive only.
- `WATER_DEPTH`: 27 unsigned integer strings (observed range 1–90), four literal `UNKNOWN` strings, and 954 blanks. Preserve `UNKNOWN` as a distinct nonblank serialized exception, not blank, zero, or `N/A`.
- `PIR_RADIUS`: 983 unsigned integer strings (observed range 1–5097) and two blanks. `NOT_FLAMMABLE_IND` was excluded from Stage 3, so no row-level relationship or sentinel interpretation was assessed.
- `OFF_WATER_DEPTH`: 157 unsigned integer strings (observed range 4–650) and 828 blanks. These extrema are not bounds.
- `CROSSING_100_FEET`: all 985 Train values were blank. No nonblank serialization was observed.
- `RAILROAD_TYPE`: one `CASED` value and 984 blanks; no multi-select encoding was observed.
- `ROAD_TYPE`: `CASED` 7, `UNCASED` 12, `BORED/DRILLED` 5, and 961 blanks. The slash occurs in the literal `BORED/DRILLED` token; it is not evidence of a delimiter. No multi-select encoding was observed.
- `BRIDGE_TYPE` and `WATER_TYPE`: only `UNCASED` was observed (2 and 33 respectively); the form's CASED option was not observed in Train.
- `COMMODITY_RELEASED_TYPE`: `NATURAL GAS` 944, `OTHER GAS` 9, `HYDROGEN GAS` 1, `LANDFILL GAS` 1, blank 30. The single `LANDFILL GAS` value is observed; `PROPANE GAS` and `SYNTHETIC GAS` were not observed.
- `PIPELINE_FUNCTION`: six observed categories; `TYPE C GATHERING` was not observed in Train.
- All nonblank strings in the 29 non-numeric fields were uppercase, with no observed leading/trailing whitespace, repeated whitespace, or control characters. This is a Train-only descriptive property, not a universal normalization mandate.

### 7.4 Aggregate-only non-inference safeguards

Stage 3 emitted no row-level records. Therefore:
- The aggregate counts `COULD_BE_HCA` YES=85 and `DETERMINATION_METHOD` nonblank=84 do not prove which rows are associated or establish a conditional structural gate.
- The matching aggregate denominator of 158 for `ON_OFF_SHORE` OFFSHORE and `OFF_ACCIDENT_ORIGIN` nonblank does not prove row-wise equality or mapping.
- The PDF B13 question context is visible, but the exact annotated `OFF_ACCIDENT_ORIGIN` overlay is absent. Its association remains `CONTEXTUAL_MAPPING_ONLY` / `EVIDENCE_REQUIRED`.
- The Stage 3 audit excluded `NOT_FLAMMABLE_IND`; it cannot establish a row-wise relationship with `PIR_RADIUS`.
- No report-type stratification was performed; no claim about Original/Supplemental/Final report-specific serialization is made.
- The 985 Train rows do not establish a complete vocabulary, bounds, or compatibility for Validation, Test_1, Test_2, Partial_2026, later forms, or the full historical archive.

### 7.5 Evidence tags retained

The following remain explicitly unresolved and must retain `EVIDENCE_REQUIRED` and, where applicable, `HISTORICAL_COMPATIBILITY_UNVERIFIED`:
1. `CROSSING_100_FEET`: 985/985 blank.
2. `RAILROAD_TYPE` and `ROAD_TYPE`: no observed multi-selection; delimiter, ordering, escaping, repeated-choice behavior, and empty-selection semantics unknown.
3. Unobserved form categories, including but not limited to `BRIDGE_TYPE=CASED`, `WATER_TYPE=CASED`, `PROPANE GAS`, `SYNTHETIC GAS`, non-Gulf `OCS_TYPE` categories, and `TYPE C GATHERING`; absence in Train is not invalidity.
4. Numeric permissible bounds, precision policy, sign rules, sentinels, and cross-field validation remain undefined. Train minima/maxima are descriptive only.
5. Complete accepted state-code vocabularies and code-system provenance remain undefined.
6. Historical form/export compatibility, portal deployment timing, and any report-type-specific differences remain unverified.
7. Exact exported-column mapping for `OFF_ACCIDENT_ORIGIN` remains unresolved.
8. The semantics of blanks for checkbox fields remain unresolved; do not impute unchecked as No.

## 8. Governance and authorization boundary

This document is design-only.

- No validator code is implemented or authorized.
- No incident TXT data has been accessed or materialized for this Stage 1 work.
- No Layer 1 v4.9 data artifacts have been accessed or materialized.
- The uploaded PHMSA PDF is the only PHMSA source artifact inspected for this Stage 1 work.
- No changes to the raw archive, Layer 1, source scripts, manifests, symlinks, or protected branch are authorized.
- `main` must remain at `534177f7f52895523743399eea30b40f403ad426`; this document must not be merged.
- Real-data MDM materialization, preprocessing, CV, calibration, conformal fitting, SHAP, model fitting and training remain **NOT AUTHORIZED / STOPPED**.
- G01 Overall and G04 Overall remain **UNRESOLVED**.
- Reviewer #2 Stage 2 review is recorded as PASS (Owner-reported). The Stage 3 read-only Train serialization audit was separately authorized and completed; its output was reviewed by Reviewer #1 and Reviewer #2.
- This Stage 4 revision is documentation-only and is submitted for Reviewer #2 Stage 4 review. Reviewer #2 approval, if granted, approves design only; it does not authorize validator code, MDM materialization, or downstream analysis.

**Stage 4 disposition:** DOCUMENTATION-ONLY REVISION COMPLETE — PENDING REVIEWER #2 STAGE 4 REVIEW. Validator implementation remains unauthorized.
