# TP-Cause — Primary Set A Validator Contract v1.0

**Status:** OWNER-APPROVED POLICY INPUTS RECORDED — DOCUMENTATION / DESIGN ONLY — SUBMITTED FOR REVIEWER #2 READ-ONLY REVIEW  
**Contract scope:** all 33 fields in the locked Primary Set A, in their existing order  
**Design baseline:** Stage 5 evidence plan v1.0 (blob `2248030be674f73de793258f55a270806d700f16`)  
**Implementation interface reviewed:** `src/tp_cause/mdm_builder.py` at base commit `db70e02170e0a087a4d2bc185e57608d45e71a69`; no source change authorized  
**Owner authorization:** direct Owner instruction in the TP-Cause project conversation, 2026-11-29  
**Branch:** `feat/layer2-mdm-builder-v1`; no merge to `main`

---

## 1. Purpose, authority, and status

This document translates the Owner's Stage 6A policy decisions and the reviewed Stage 5 evidence inventory into a field-level validator contract. It specifies intended rules, evidence dependencies, temporal limitations, synthetic acceptance cases, and implementation constraints. It is not executable code and does not authorize implementation.

Stage 5 is formally closed by the accompanying governance-index update. Its plan remains unchanged at `docs/layer2/PRIMARY_SET_A_VALIDATOR_STAGE5_PLAN_v1_0.md`, blob `2248030be674f73de793258f55a270806d700f16`. Reviewer #2's Stage 5 verdict was reported by the Owner as:

> PASS — STAGE 5 VALIDATOR EVIDENCE & IMPLEMENTATION PLAN CONFORMS TO LOCKED EVIDENCE AND GOVERNANCE BOUNDARIES.

All eight review criteria passed. No Stage 5 correction is required. The following two non-blocking observations are mandatory Stage 6A inputs and are resolved here as policy:

1. Do not infer integer-only lexical syntax for `WATER_DEPTH`, `OFF_WATER_DEPTH`, or `PIR_RADIUS` from Train observations. The Owner adopts the same unsigned ASCII integer-or-decimal grammar for all four numeric fields, including `MOP_PSIG`.
2. Use one closed readiness-state vocabulary. The four approved states are defined in Section 3; `rule_type`, `dependency`, and `evidence_status` are independent attributes, not additional states.

**Evidence boundary:** the field evidence below is inherited from the previously reviewed Stage 5 plan and its recorded PHMSA form/Train aggregate sources. No new incident rows, raw archive member, Layer 1 data outputs, or real-data MDM were accessed to prepare this contract. Form choices are not automatically treated as exported tokens. Train observations are not exhaustive allowlists.

## 2. Normative Owner policy decisions

The following decisions are normative for any later implementation proposal:

1. **Numeric lexical policy:** for `MOP_PSIG`, `PIR_RADIUS`, `OFF_WATER_DEPTH`, and `WATER_DEPTH`, accept only unsigned ASCII integer or decimal strings with at least one digit on each side of an optional decimal point. The Owner supplied the conceptual pattern `^\d+(?:\.\d+)?$`. Because Python's default `\d` also matches non-ASCII Unicode decimal digits, the implementation-equivalent ASCII pattern MUST be `^[0-9]+(?:\.[0-9]+)?$` (or an exactly equivalent ASCII-mode expression). Only `WATER_DEPTH` additionally recognizes the exact case-sensitive literal `UNKNOWN`. Reject signs, scientific notation, commas, thousands separators, and whitespace; do not strip or normalize values. No numeric bounds, precision limits, scale limits, or sentinels may be invented.
2. **Closed readiness vocabulary:** exactly `READY_FOR_IMPLEMENTATION`, `DESIGN_CANDIDATE`, `BLOCKED`, and `EXCLUDED`. No synonyms or extra readiness states are permitted. Current counts are 0 READY, 29 DESIGN_CANDIDATE, 4 BLOCKED, and 0 EXCLUDED.
3. **Versioned token domains:** preserve exact raw serialization, including literal outer double quotes emitted under `QUOTE_NONE`. Maintain provenance for each candidate token and revision. Do not invent effective dates.
4. **Missingness:** retain the existing four states: `OBSERVED_VALID`, `STRUCTURAL_NOT_APPLICABLE`, `ELIGIBLE_BUT_BLANK`, and `INVALID_OR_OUT_OF_DOMAIN`. Preserve `ELIGIBLE_BUT_BLANK`; never map checkbox blanks to `NO`; preserve `WATER_DEPTH=UNKNOWN` as a distinct nonblank literal. No new structural N/A rules are introduced.
5. **Tier 3:** `CROSSING_100_FEET`, `RAILROAD_TYPE`, `ROAD_TYPE`, and `OFF_ACCIDENT_ORIGIN` remain `BLOCKED` pending authoritative evidence. No speculative delimiter parsing or field mapping is permitted. Strict real-data MDM materialization remains blocked while any in-scope Primary Set A field is `BLOCKED`, unless a separate, explicit Owner decision authorizes a defined alternative disposition.
6. **Postal-code reference:** use USPS Publication 28, Postal Explorer, Appendix B, “Two-Letter State and Possession Abbreviations,” as the authoritative candidate reference. The approved TP-Cause jurisdiction scope is the 50 U.S. states, District of Columbia, and the five USPS-listed U.S. territories: American Samoa, Guam, Northern Mariana Islands, Puerto Rico, and U.S. Virgin Islands. Do not include the freely associated states Federated States of Micronesia, Marshall Islands, or Palau, even though USPS Appendix B lists their address abbreviations. Do not include military mail codes AA, AE, or AP. The 56-code reference is enumerated in Section 6. This is a jurisdiction-scope decision, not a claim that every code is historically valid for every incident year or geography.

## 3. Closed readiness vocabulary and field status model

### 3.1 Readiness states

| State | Normative meaning |
|---|---|
| `READY_FOR_IMPLEMENTATION` | Rule, evidence, dependencies, raw-value behavior, and acceptance criteria are sufficiently specified for a separately authorized implementation pass. This does not itself authorize implementation. |
| `DESIGN_CANDIDATE` | A candidate rule can be described, but evidence completeness, historical compatibility, reference provenance, prediction-time availability, or another dependency remains open. |
| `BLOCKED` | A required authoritative mapping or serialization fact is unresolved; semantic validation cannot safely be specified. |
| `EXCLUDED` | Field is formally outside the approved validator scope by explicit Owner decision. No Primary Set A field is currently EXCLUDED. |

The only valid readiness values are those four strings. The Stage 5 sub-labels (for example, “REFERENCE REQUIRED,” “LEXICAL ONLY,” “STRUCTURAL ONLY,” and “VERSIONED DOMAIN”) are retired as readiness labels. Their information is represented by separate attributes.

### 3.2 Required independent attributes

Every field entry in an implementation registry MUST keep these attributes separate:

- `readiness`: one of the four states above;
- `rule_type`: e.g. `EXACT_RAW_TOKEN`, `SINGLE_SELECT_TOKEN`, `CHECKBOX_YES_ONLY`, `ASCII_UNSIGNED_DECIMAL`, `USPS_JURISDICTION_REFERENCE`, `PRINTABLE_NONBLANK_TEXT`, or `BLOCKED_OPAQUE`;
- `dependency`: named documentary, reference, row-context, or serialization dependency; use an explicit empty/none value only when none exists;
- `evidence_status`: e.g. `TRAIN_RAW_TOKEN_OBSERVED`, `FORM_CHOICE_ONLY`, `HISTORICAL_COMPATIBILITY_UNVERIFIED`, `REFERENCE_SELECTED_NOT_TEMPORALLY_CROSSED`, `CONTEXTUAL_MAPPING_ONLY`, or `AUTHORITATIVE_SERIALIZATION_REQUIRED`.

These examples are evidence/rule descriptors, not readiness states. A descriptor must never be used as a fifth readiness value.

### 3.3 Current readiness distribution

| Readiness | Count | Fields |
|---|---:|---|
| `READY_FOR_IMPLEMENTATION` | 0 | None |
| `DESIGN_CANDIDATE` | 29 | All Tier 1 and Tier 2 fields listed in Section 5 |
| `BLOCKED` | 4 | `CROSSING_100_FEET`, `RAILROAD_TYPE`, `ROAD_TYPE`, `OFF_ACCIDENT_ORIGIN` |
| `EXCLUDED` | 0 | None |

These are design statuses, not production validator completion counts. Production-ready validators remain **0/33**.

## 4. Serialization, missingness, and interface contract

### 4.1 Raw source preservation

The locked source profile is tab-delimited, `cp1252`, and `csv.QUOTE_NONE`. For the strict positional source parser, literal quote characters are ordinary cell characters. Validators MUST compare the decoded raw cell string exactly:

- no trimming;
- no quote stripping or quote decoding;
- no case folding;
- no Unicode normalization;
- no punctuation replacement;
- no splitting of multi-value-looking text;
- no coercion of numeric strings to numeric objects before lexical validation;
- no silent repair or canonicalization.

Header identity normalization is separate from cell-value handling and does not authorize cell normalization.

### 4.2 Four-state missingness

The existing MDM builder defines these states:

- `OBSERVED_VALID`
- `STRUCTURAL_NOT_APPLICABLE`
- `ELIGIBLE_BUT_BLANK`
- `INVALID_OR_OUT_OF_DOMAIN`

A blank is handled before a field validator. Structural N/A requires explicit approved evidence and the existing explicit structural-NA mechanism; this contract adds no field-specific structural N/A mapping. A nonblank value with no approved validator cannot be declared `OBSERVED_VALID`.

For the four checkbox fields (`BRIDGE_CROSSING_IND`, `RAILROAD_CROSSING_IND`, `ROAD_CROSSING_IND`, `WATER_CROSSING_IND`), the only Train-observed nonblank token is `YES`. Blank remains `ELIGIBLE_BUT_BLANK`; it is never converted to `NO`. No `NO` token is authorized for these checkbox fields by the current evidence.

For `WATER_DEPTH`, exact `UNKNOWN` is a distinct, nonblank lexical exception. It is not null, blank, zero, a general sentinel, or transferable to another numeric field.

**Whitespace boundary:** numeric lexical validation does not trim. A value containing digits plus leading/trailing/internal whitespace fails the numeric grammar. The current `classify_missingness` implementation tests `value.strip() == ""` before invoking a validator; consequently, a whitespace-only string is currently classified as `ELIGIBLE_BUT_BLANK`, not passed to the numeric validator. Stage 6A records this existing interface behavior rather than silently changing it. If the Owner intends whitespace-only cells to become `INVALID_OR_OUT_OF_DOMAIN`, that requires a separate policy/interface decision and is outside this authorization.

### 4.3 Numeric grammar

For each of `MOP_PSIG`, `PIR_RADIUS`, `OFF_WATER_DEPTH`, and `WATER_DEPTH`:

- canonical ASCII grammar: `^[0-9]+(?:\.[0-9]+)?$`;
- examples accepted lexically: `0`, `0007`, `12.5`, `000.025`;
- examples rejected: `+1`, `-1`, `.5`, `5.`, `1e3`, `1E3`, `1,000`, `1 000`, ` 12`, `12 `, `١٢`, `１２`;
- no numeric conversion is required to perform this lexical check;
- no lower/upper numeric bound, precision cap, scale, unit conversion, sentinel, or plausibility check is specified here;
- literal zero is not a missing sentinel.

Only `WATER_DEPTH` additionally accepts exact uppercase `UNKNOWN`. Lowercase or mixed-case variants are not accepted by this exception.

### 4.4 Current callable signature and versioned token domains

The current builder accepts field validators as `Mapping[str, Callable[[object], bool]]`. The callable receives only one value. It does not receive `IYEAR`, report type, form revision, row metadata, or a provenance object. Therefore it cannot perform a true year-/revision-conditioned token decision.

The contract distinguishes two layers:

1. **Provenance registry (required design):** store each candidate raw token with its exact raw spelling, field, evidence class, source document/observation, source revision where known, observed time coverage, and whether it is an exported observation or form-only choice. Do not discard provenance when forming a candidate domain.
2. **Value-only callable (current interface):** if a later implementation is separately authorized, its simple membership check may use only the union of raw serialized tokens supported as actual export observations by evidence. It MUST NOT silently promote form-only choices into exported tokens. The union is a conservative value-recognition set, not a claim that every token was valid in every year. Where cross-revision applicability is unknown, record `HISTORICAL_COMPATIBILITY_UNVERIFIED`; do not claim temporal validation.

If authoritative evidence later establishes revision-specific applicability and the desired rule must reject a token outside its effective period, the current `Callable[[object], bool]` signature is insufficient. That behavior MUST be deferred until a separately authorized interface design supplies row context (for example, a field/value/year or row-aware validation context). Do not close over guessed dates or infer dates from sparse form snapshots. No signature change is authorized in Stage 6A.

## 5. Field-by-field contract — all 33 Primary Set A fields

Field order below is the locked `PRIMARY_SET_A` order. “Candidate raw tokens” lists exact Train-observed export strings only; form-only choices are explicitly distinguished and are not automatically allowlisted. All raw strings remain case- and punctuation-sensitive.

| # | Field | Tier / readiness | rule_type | Candidate raw-token evidence / lexical rule | dependency and evidence_status |
|---:|---|---|---|---|---|
| 1 | `COMMODITY_RELEASED_TYPE` | T1 / `DESIGN_CANDIDATE` | `VERSIONED_EXACT_RAW_TOKEN` | Train: `NATURAL GAS`, `OTHER GAS`, `HYDROGEN GAS`, `LANDFILL GAS`. Form-only options include Propane Gas and Synthetic Gas; do not treat these as exported tokens without export evidence. | Historical option/export compatibility; landfill gas absent in sampled 2011 and present in sampled 2014+ forms. `TRAIN_RAW_TOKEN_OBSERVED`; `HISTORICAL_COMPATIBILITY_UNVERIFIED`. |
| 2 | `ON_OFF_SHORE` | T1 / `DESIGN_CANDIDATE` | `SINGLE_SELECT_TOKEN` | Train: `ONSHORE`, `OFFSHORE`. This is categorical, not a Yes/No field. | Earlier form used an explicit choice; Rev. 9/2023 describes auto-population from A14. No row-level derivation or temporal mechanism may be inferred. `TRAIN_RAW_TOKEN_OBSERVED`; `HISTORICAL_COMPATIBILITY_UNVERIFIED`. |
| 3 | `ONSHORE_STATE_ABBREVIATION` | T2 / `DESIGN_CANDIDATE` | `USPS_JURISDICTION_REFERENCE` | Exact membership in the 56-code reference in Section 6; uppercase only. No arbitrary two-character allowlist. | USPS Appendix B source and jurisdiction scope selected; historical geographic applicability remains unproven. `REFERENCE_SELECTED_NOT_TEMPORALLY_CROSSED`. |
| 4 | `FEDERAL` | T1 / `DESIGN_CANDIDATE` | `EXACT_RAW_TOKEN` | Train: `YES`, `NO`; form Yes/No. | Historical export compatibility beyond Train not established. `TRAIN_RAW_TOKEN_OBSERVED`; `HISTORICAL_COMPATIBILITY_UNVERIFIED`. |
| 5 | `LOCATION_TYPE` | T1 / `DESIGN_CANDIDATE` | `EXACT_RAW_TOKEN` | `OPERATOR-CONTROLLED PROPERTY`; `PIPELINE RIGHT-OF-WAY`. | Form-to-export exact token identity and historical compatibility require evidence. `TRAIN_RAW_TOKEN_OBSERVED`; `HISTORICAL_COMPATIBILITY_UNVERIFIED`. |
| 6 | `CROSSING` | T1 / `DESIGN_CANDIDATE` | `EXACT_RAW_TOKEN` | Train: `YES`, `NO`; form Yes/No. | Historical export compatibility beyond Train not established. `TRAIN_RAW_TOKEN_OBSERVED`; `HISTORICAL_COMPATIBILITY_UNVERIFIED`. |
| 7 | `BRIDGE_CROSSING_IND` | T1 / `DESIGN_CANDIDATE` | `CHECKBOX_YES_ONLY` | Nonblank Train token: `YES` only. | Blank remains `ELIGIBLE_BUT_BLANK`; no NO or unchecked meaning inferred. `TRAIN_RAW_TOKEN_OBSERVED`; `CHECKBOX_SEMANTICS_UNRESOLVED`. |
| 8 | `BRIDGE_TYPE` | T1 / `DESIGN_CANDIDATE` | `VERSIONED_EXACT_RAW_TOKEN` | Train: `UNCASED`. Form-only choice: `CASED`; not an observed export token. | Exact CASED export token and historical compatibility unresolved. `TRAIN_RAW_TOKEN_OBSERVED`; `FORM_CHOICE_ONLY`. |
| 9 | `RAILROAD_CROSSING_IND` | T1 / `DESIGN_CANDIDATE` | `CHECKBOX_YES_ONLY` | Nonblank Train token: `YES` only. | Blank remains `ELIGIBLE_BUT_BLANK`; never map to NO. `TRAIN_RAW_TOKEN_OBSERVED`; `CHECKBOX_SEMANTICS_UNRESOLVED`. |
| 10 | `RAILROAD_TYPE` | T3 / `BLOCKED` | `BLOCKED_OPAQUE_MULTI_SELECT` | No semantic token validator or delimiter parser. Preserve raw nonblank value exactly as opaque text. | Form says select all that apply; delimiter, escaping, ordering, duplicates, and empty selection are unknown. `AUTHORITATIVE_SERIALIZATION_REQUIRED`. |
| 11 | `ROAD_CROSSING_IND` | T1 / `DESIGN_CANDIDATE` | `CHECKBOX_YES_ONLY` | Nonblank Train token: `YES` only. | Blank remains `ELIGIBLE_BUT_BLANK`; never map to NO. `TRAIN_RAW_TOKEN_OBSERVED`; `CHECKBOX_SEMANTICS_UNRESOLVED`. |
| 12 | `ROAD_TYPE` | T3 / `BLOCKED` | `BLOCKED_OPAQUE_MULTI_SELECT` | No semantic token validator or delimiter parser. Preserve raw nonblank value exactly as opaque text. | Form says select all that apply; slash in `BORED/DRILLED` is part of the observed token, not delimiter evidence. `AUTHORITATIVE_SERIALIZATION_REQUIRED`. |
| 13 | `WATER_CROSSING_IND` | T1 / `DESIGN_CANDIDATE` | `CHECKBOX_YES_ONLY` | Nonblank Train token: `YES` only. | Blank remains `ELIGIBLE_BUT_BLANK`; never map to NO. `TRAIN_RAW_TOKEN_OBSERVED`; `CHECKBOX_SEMANTICS_UNRESOLVED`. |
| 14 | `WATER_TYPE` | T1 / `DESIGN_CANDIDATE` | `VERSIONED_EXACT_RAW_TOKEN` | Train: `UNCASED`. Form-only choice: `CASED`; not an observed export token. | Exact CASED export token and historical compatibility unresolved. `TRAIN_RAW_TOKEN_OBSERVED`; `FORM_CHOICE_ONLY`. |
| 15 | `WATER_DEPTH` | T2 / `DESIGN_CANDIDATE` | `ASCII_UNSIGNED_INTEGER_OR_DECIMAL_PLUS_UNKNOWN` | `^[0-9]+(?:\.[0-9]+)?$` OR exact literal `UNKNOWN`. | No bounds/precision. UNKNOWN remains distinct nonblank exception. `LEXICAL_RULE_OWNER_APPROVED`; `HISTORICAL_UNKNOWN_MAPPING_UNVERIFIED`. |
| 16 | `WATER_SUBTYPE` | T1 / `DESIGN_CANDIDATE` | `VERSIONED_EXACT_RAW_TOKEN` | Exact Train raw tokens: `"BELOW WATER, PIPE BURIED BELOW BOTTOM (NOT IN BORED/DRILLED CROSSING)"`; `"BELOW WATER, PIPE IN BORED/DRILLED CROSSING"`; `"BELOW WATER, PIPE ON OR ABOVE BOTTOM"`; `SHORELINE/BANK/MARSH CROSSING`. Outer quote characters in the first three are literal data. | Older sampled forms use Shoreline/Bank; Marsh appears in sampled 2022+. No exact deployment/export dates. `TRAIN_RAW_TOKEN_OBSERVED`; `HISTORICAL_COMPATIBILITY_UNVERIFIED`. |
| 17 | `CROSSING_100_FEET` | T3 / `BLOCKED` | `BLOCKED_UNRESOLVED_DOMAIN` | No nonblank Train token observed (985/985 blank); do not infer Yes/No validator. | Obtain authoritative export schema/serialization and historical applicability. Strict MDM blocked. `AUTHORITATIVE_SERIALIZATION_REQUIRED`. |
| 18 | `OFF_WATER_DEPTH` | T2 / `DESIGN_CANDIDATE` | `ASCII_UNSIGNED_INTEGER_OR_DECIMAL` | `^[0-9]+(?:\.[0-9]+)?$`. | No bounds/precision; Train range is descriptive only. `LEXICAL_RULE_OWNER_APPROVED`; `BUSINESS_DOMAIN_UNRESOLVED`. |
| 19 | `OFF_ACCIDENT_ORIGIN` | T3 / `BLOCKED` | `BLOCKED_UNRESOLVED_MAPPING` | No semantic token validator. Do not map B13 values to this column based on contextual form evidence or aggregate equality. | Exact annotated PDF overlay/field-to-export mapping required. `CONTEXTUAL_MAPPING_ONLY`; `AUTHORITATIVE_MAPPING_REQUIRED`. |
| 20 | `OFFSHORE_STATE_ABBREVIATION` | T2 / `DESIGN_CANDIDATE` | `USPS_JURISDICTION_REFERENCE` | Exact membership in the same 56-code reference in Section 6; uppercase only. | USPS Appendix B source and jurisdiction scope selected; historical geographic applicability remains unproven. `REFERENCE_SELECTED_NOT_TEMPORALLY_CROSSED`. |
| 21 | `OFFSHORE_COUNTY_NAME` | T2 / `DESIGN_CANDIDATE` | `PRINTABLE_NONBLANK_TEXT` | Candidate structural rule: nonblank printable text in the source-decoded string; preserve original value exactly. No county vocabulary or canonicalization. | Define precise printable-character predicate against cp1252 decoded source before implementation; no geographic inference. `STRUCTURAL_RULE_CANDIDATE`; `TEXT_POLICY_DETAIL_REQUIRED`. |
| 22 | `OCS_TYPE` | T1 / `DESIGN_CANDIDATE` | `VERSIONED_EXACT_RAW_TOKEN` | Train: `OCS-GULF OF MEXICO` only. Rev. 9/2023 form choices are documentary choices, not verified export tokens. Later “Gulf of America” wording is a separate sampled revision and must not be backported. | Exact raw export tokens and revision timing unresolved. `TRAIN_RAW_TOKEN_OBSERVED`; `HISTORICAL_COMPATIBILITY_UNVERIFIED`. |
| 23 | `OFF_AREA_ACCIDENT_TYPE` | T1 / `DESIGN_CANDIDATE` | `VERSIONED_EXACT_RAW_TOKEN` | Train: `"BELOW WATER, PIPE BURIED OR JETTED BELOW SEABED"`; `"BELOW WATER, PIPE ON OR ABOVE SEABED"`; `"PORTION OF RISER OUTSIDE OF SPLASH ZONE, INCLUDING RISER BEND"`; `PLATFORM`; `SPLASH ZONE OF RISER`. Literal outer quotes are part of the first three raw tokens. | Form-only options and historical export compatibility unverified. `TRAIN_RAW_TOKEN_OBSERVED`; `HISTORICAL_COMPATIBILITY_UNVERIFIED`. |
| 24 | `PIPE_FACILITY_TYPE` | T1 / `DESIGN_CANDIDATE` | `EXACT_RAW_TOKEN` | `INTERSTATE`; `INTRASTATE`. | Historical export continuity beyond Train not established. `TRAIN_RAW_TOKEN_OBSERVED`; `HISTORICAL_COMPATIBILITY_UNVERIFIED`. |
| 25 | `SYSTEM_PART_INVOLVED` | T1 / `DESIGN_CANDIDATE` | `VERSIONED_EXACT_RAW_TOKEN` | Train exact tokens: `"ABOVEGROUND STORAGE, INCLUDING ASSOCIATED EQUIPMENT AND PIPING"`; `"BELOWGROUND STORAGE, INCLUDING ASSOCIATED EQUIPMENT AND PIPING"`; `"OFFSHORE PIPELINE, INCLUDING RISER AND RISER BEND"`; `"OFFSHORE PLATFORM, INCLUDING PLATFORM-MOUNTED EQUIPMENT AND PIPING"`; `"ONSHORE PIPELINE, INCLUDING VALVE SITES"`; `ONSHORE COMPRESSOR STATION EQUIPMENT AND PIPING`; `ONSHORE REGULATOR/METERING STATION EQUIPMENT AND PIPING`. First five retain literal outer quotes. | Question location changed (older C2; later A14); export continuity by revision unverified. `TRAIN_RAW_TOKEN_OBSERVED`; `HISTORICAL_COMPATIBILITY_UNVERIFIED`. |
| 26 | `CLASS_LOCATION_TYPE` | T1 / `DESIGN_CANDIDATE` | `EXACT_RAW_TOKEN` | `CLASS 1 LOCATION`; `CLASS 2 LOCATION`; `CLASS 3 LOCATION`; `CLASS 4 LOCATION`. Retain the word LOCATION. | Historical export compatibility beyond Train not established. `TRAIN_RAW_TOKEN_OBSERVED`; `HISTORICAL_COMPATIBILITY_UNVERIFIED`. |
| 27 | `COULD_BE_HCA` | T1 / `DESIGN_CANDIDATE` | `EXACT_RAW_TOKEN` | `YES`; `NO`. | Incident-time meaning does not prove pre-event availability. Do not infer row-level gates from aggregate counts. `TRAIN_RAW_TOKEN_OBSERVED`; `PREDICTION_TIME_AVAILABILITY_UNRESOLVED`. |
| 28 | `DETERMINATION_METHOD` | T1 / `DESIGN_CANDIDATE` | `EXACT_RAW_TOKEN` | `METHOD1`; `METHOD2`. | Form wording changed; aggregate counts do not prove row-level relation to `COULD_BE_HCA`. No structural blank rule. `TRAIN_RAW_TOKEN_OBSERVED`; `HISTORICAL_COMPATIBILITY_UNVERIFIED`. |
| 29 | `PIR_RADIUS` | T2 / `DESIGN_CANDIDATE` | `ASCII_UNSIGNED_INTEGER_OR_DECIMAL` | `^[0-9]+(?:\.[0-9]+)?$`. | No bounds/precision; do not create “Not Flammable” token; separate `NOT_FLAMMABLE_IND` remains outside Primary Set A. `LEXICAL_RULE_OWNER_APPROVED`; `BUSINESS_DOMAIN_UNRESOLVED`. |
| 30 | `MOP_PSIG` | T2 / `DESIGN_CANDIDATE` | `ASCII_UNSIGNED_INTEGER_OR_DECIMAL` | `^[0-9]+(?:\.[0-9]+)?$`. | No bounds/precision; zero is valid observed data. Pre-event asset-specification assumption is not historical availability proof. `LEXICAL_RULE_OWNER_APPROVED`; `PREDICTION_TIME_AVAILABILITY_UNRESOLVED`. |
| 31 | `PRESSURE_RESTRICTION_IND` | T1 / `DESIGN_CANDIDATE` | `EXACT_RAW_TOKEN` | `YES`; `NO`. | Historical export compatibility beyond Train not established. `TRAIN_RAW_TOKEN_OBSERVED`; `HISTORICAL_COMPATIBILITY_UNVERIFIED`. |
| 32 | `PIPELINE_FUNCTION` | T1 / `DESIGN_CANDIDATE` | `VERSIONED_EXACT_RAW_TOKEN` | Train: `OFFSHORE GATHERING`, `TRANSMISSION IN STORAGE FIELD`, `TRANSMISSION LINE OF DISTRIBUTION SYSTEM`, `TRANSMISSION SYSTEM`, `TYPE A GATHERING`, `TYPE B GATHERING`. `TYPE C GATHERING` appears in sampled 2022+ forms but is not a Train-observed export token. | No exact effective dates or exported Type C timing. Do not reject Type C solely due to Train absence; do not accept it as export token without export evidence. `TRAIN_RAW_TOKEN_OBSERVED`; `POST_TRAIN_FORM_EXTENSION`. |
| 33 | `SCADA_IN_PLACE_IND` | T1 / `DESIGN_CANDIDATE` | `EXACT_RAW_TOKEN` | `YES`; `NO`. | Question number changed; historical field/export continuity unverified. `TRAIN_RAW_TOKEN_OBSERVED`; `HISTORICAL_COMPATIBILITY_UNVERIFIED`. |

### 5.1 Tier counts and blocked-field rule

- Tier 1: 22 fields.
- Tier 2: 7 fields.
- Tier 3: 4 fields.
- Total: 33 fields.
- Readiness: 29 `DESIGN_CANDIDATE`, 4 `BLOCKED`, 0 `READY_FOR_IMPLEMENTATION`, 0 `EXCLUDED`.

The four Tier 3 fields remain blocked. The current Stage 5 evidence does not justify silently treating them as valid, passing them through as semantically validated, or assigning invented tokens. Since strict MDM materialization requires the locked 33-field feature set, strict real-data MDM materialization MUST NOT proceed while any of these fields remains BLOCKED unless the Owner issues a separate explicit decision defining a safe alternative and its consequences. This Stage 6A document does not supply that exception.

## 6. USPS two-letter postal-code reference (U06)

**Authority:** United States Postal Service, Publication 28, Postal Addressing Standards, Postal Explorer, Appendix B, “Two-Letter State and Possession Abbreviations”:  
https://pe.usps.com/text/pub28/pub28apb.htm

**Supplementary USPS scope/history page:**  
https://about.usps.com/who/profile/history/state-abbreviations.htm

The Appendix B table is broader than U.S. jurisdiction: it also lists freely associated states. TP-Cause adopts only the following 56 entries for both `ONSHORE_STATE_ABBREVIATION` and `OFFSHORE_STATE_ABBREVIATION`:

- **50 states:** `AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY`
- **District of Columbia:** `DC`
- **Five USPS-listed U.S. territories:** `AS` (American Samoa), `GU` (Guam), `MP` (Northern Mariana Islands), `PR` (Puerto Rico), `VI` (U.S. Virgin Islands).

Reference checked on 2026-11-29; the USPS page does not establish a PHMSA export effective date. The reference contains 56 distinct uppercase two-letter codes. It explicitly excludes `FM` (Federated States of Micronesia), `MH` (Marshall Islands), and `PW` (Palau), which USPS Appendix B lists as freely associated states, not U.S. territories. It also excludes military mail codes `AA`, `AE`, and `AP`, geographic directional abbreviations, and non-US jurisdictions.

**Temporal/geographic limitation:** USPS Appendix B is an addressing reference, not a PHMSA field-specific historical export dictionary. Its current listing does not establish that every listed jurisdiction code is valid for every PHMSA incident year, offshore/onshore context, or export revision. No effective dates are inferred. If a later validator needs year- or geography-conditioned code acceptance, it must use authoritative temporal/geographic evidence and row context; the current value-only callable cannot enforce that condition.

## 7. Historical compatibility and provenance rules

1. Preserve exact raw tokens as serialized. Outer double quotes remain literal where the source parser's `QUOTE_NONE` profile returns them.
2. Keep form choices, observed export tokens, and inferred/contextual mappings as separate evidence classes.
3. A form choice is not an exported token unless an authoritative export mapping or actual approved export observation supports that identity.
4. Store source document identity/revision and exact evidence for each token. Store incident-year coverage only when directly evidenced.
5. The sampled forms (2011, 2014, 2020, 2022, Rev. 9/2023) are not a year-by-year census. No portal deployment dates or report-type-specific export compatibility may be invented.
6. Known revision observations remain separate: Landfill Gas appears after the sampled 2011 form; Water Subtype Marsh appears in sampled 2022+ forms; `CROSSING_100_FEET` is absent in sampled 2014 and present in sampled 2020+ forms; OCS wording changes from Gulf of Mexico to Gulf of America in later sampled forms; Type C Gathering appears in sampled 2022+ forms. None of these observations alone establishes exact exported-token effective dates.
7. Do not backport later wording, silently canonicalize historical values, or reject a token merely because it was absent from Train.
8. No `REPORT_TYPE`, post-event field, target, target derivative, narrative, or model outcome may be used to manufacture token applicability.

## 8. Required synthetic acceptance tests for a future Stage 6B proposal

These are contract requirements only. No test code is authorized or created in Stage 6A.

### 8.1 Exact raw-token and serialization tests

- Exact matching distinguishes uppercase/lowercase, punctuation, slash, spaces, and quote characters.
- For comma-containing `WATER_SUBTYPE`, `OFF_AREA_ACCIDENT_TYPE`, and `SYSTEM_PART_INVOLVED` examples, the literal outer quote characters are required; quote-stripped values must not silently match.
- No trimming, splitting, case normalization, Unicode normalization, or punctuation normalization occurs.
- Form-only options are not automatically accepted as exported tokens.
- Train-observed token sets are explicitly marked incomplete where Stage 5 says so.

### 8.2 Numeric lexical tests

For all four numeric fields, test acceptance of `0`, leading-zero integers, and decimals with digits on both sides of the decimal point. Test rejection of signs, `.5`, `5.`, exponent notation, commas, thousands separators, whitespace around or inside a nonblank value, Unicode decimal digits, and full-width digits. Confirm no numeric bounds or precision caps are enforced. Confirm literal zero remains valid.

For `WATER_DEPTH`, accept exact `UNKNOWN` as a distinct nonblank exception; reject `unknown`, `Unknown`, and `UNKNOWN` in the other three numeric fields.

Also test the existing missingness precedence: `None`, empty string, and whitespace-only strings are currently blank under the builder's `classify_missingness` behavior; nonblank strings containing whitespace reach and fail lexical validation. Do not alter that behavior in Stage 6B without a separate Owner decision.

### 8.3 Postal-code tests

- Accept each of the 56 listed codes.
- Reject lowercase values, arbitrary two-letter pairs, `FM`, `MH`, `PW`, `AA`, `AE`, and `AP`.
- Preserve source strings; do not uppercase or trim.
- Record the USPS reference URL, retrieval/snapshot date, code list, jurisdiction scope, and the limitation that historical PHMSA applicability is not established.

### 8.4 Missingness and blocked-field tests

- Checkbox blanks remain `ELIGIBLE_BUT_BLANK`, never `NO`.
- `WATER_DEPTH=UNKNOWN` remains nonblank and distinct from blank and zero.
- No structural N/A is assigned without an already approved explicit rule.
- Every Tier 3 field remains blocked for semantic validation.
- Strict MDM gate fails closed while any in-scope field remains `BLOCKED`, unless a separate Owner authorization defines a specific alternative.

### 8.5 Version/provenance and interface tests

- Provenance metadata is retained for every candidate token.
- Form-only tokens are distinguishable from observed export tokens.
- A value-only `Callable[[object], bool]` cannot claim year-specific validation.
- If revision-conditioned validation is ever introduced, it requires explicit row context and a separately authorized interface change.
- No guessed effective date or year-specific allowlist is introduced.

## 9. Prohibited assumptions and implementation constraints

The following are prohibited in any later implementation unless a separate Owner decision and supporting evidence explicitly supersede them:

- treating Train token observations as exhaustive allowlists;
- treating form choices as proven exported values;
- inferring effective dates from sparse form snapshots;
- assuming current USPS membership establishes historical PHMSA validity;
- including FM/MH/PW or military codes in the U.S. jurisdiction reference;
- using Python's default Unicode-aware `\d` while claiming ASCII-only syntax;
- numeric bounds or precision inferred from Train extrema;
- trimming, quote stripping, decoding literal quote characters, case-folding, splitting, or canonicalizing raw values;
- mapping checkbox blanks to NO;
- converting `WATER_DEPTH=UNKNOWN` to blank, null, zero, or a generic missing sentinel;
- inventing structural N/A rules;
- interpreting slash, comma, semicolon, pipe, or whitespace as a multi-select delimiter without authoritative serialization evidence;
- inferring `OFF_ACCIDENT_ORIGIN` from B13 context or aggregate equality;
- inferring row-wise relationships from aggregate counts;
- claiming prediction-time availability from incident-time form meaning or Owner assumptions alone;
- claiming a blocked field is semantically validated by opaque pass-through;
- real archive access, real-data MDM materialization, or downstream ML execution under this documentation-only authorization.

## 10. Governance, review, and authorization boundary

**Authorized work in Stage 6A:**
- create this documentation-only validator contract;
- record Stage 5 closure and Stage 6A artifact identity/status in `docs/governance/PROJECT_RECORDS_INDEX_2026_11_27.md`;
- submit the two-file documentation change for Reviewer #2 read-only review.

**Not authorized and not performed:**
- Stage 6B validator implementation;
- Python test creation or execution;
- any modification to `src/tp_cause/mdm_builder.py`;
- any modification to `docs/layer2/PRIMARY_SET_A_VALIDATOR_STAGE5_PLAN_v1_0.md`;
- real PHMSA archive or incident TXT access;
- Layer 1 data-output access;
- real-data MDM materialization;
- preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training;
- changes to `main`,  pull requests, or merges;
- changes to untracked ZIP archives, repository symlinks, or other files.

**Gate status:** G01 Overall = **UNRESOLVED**; G04 Overall = **UNRESOLVED**. Production validators = **0/33**. Stage 6B = **NOT AUTHORIZED**. Real-data MDM and downstream ML remain **NOT AUTHORIZED / STOPPED**. `main` remains locked at `534177f7f52895523743399eea30b40f403ad426`; no merge.

**Review handoff:** Reviewer #2 is requested to perform a read-only review of this contract and the governance-index update. A Reviewer #2 PASS does not authorize Stage 6B; a separate direct Owner authorization is required.
