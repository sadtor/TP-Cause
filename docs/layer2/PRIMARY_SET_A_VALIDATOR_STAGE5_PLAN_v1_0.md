# TP-Cause — Primary Set A Validator Stage 5 Plan v1.0

**Document status:** STAGE 5 — DOCUMENTATION / DESIGN ONLY; IMPLEMENTATION NOT AUTHORIZED  
**Review status:** Submitted for Reviewer #2 read-only review  
**Repository:** `sadtor/TP-Cause`  
**Branch:** `feat/layer2-mdm-builder-v1`  
**Authorized base commit:** `1a2f56b1dc059f2b63dc102d70c7a221e86da02e`  
**Locked main:** `534177f7f52895523743399eea30b40f403ad426`  
**Scope:** All 33 owner-locked Primary Set A fields  
**Production-ready validators:** **0/33**  
**Execution authority:** None

---

## 1. Purpose, scope, and evidence boundary

This plan converts the existing form, Stage 3 Train-aggregate, historical-crosswalk, and governance evidence into a field-by-field validator planning record. It defines candidate validation ideas and identifies what must be resolved before a production validator contract can be approved.

It does **not** define executable validators, exhaustive accepted domains, production code, tests, or an authorization to build a real-data MDM.

### 1.1 Permitted evidence base

This plan relies only on records already reviewed and registered in the repository:

1. PHMSA F 7100.2 Rev. 9/2023 annotated Data Fields PDF (22 pages; attached PDF identity and SHA-256 are recorded in the Stage 4 specification).
2. The sampled historical form crosswalk: 2011, 2014, 2020, 2022, and Rev. 9/2023.
3. Stage 3 Train-only aggregate serialization observations for 2010–2017 (985 rows; 33 Primary Set A fields; no row-level output).
4. Existing Layer 1 v4.9 identity/Primary Set A lock, MDM design specification, Stage 4 validator specification, and governance records.

No new incident records, raw archive members, post-2017 incident rows, Layer 1 data outputs, or untracked ZIP archives were accessed for this plan. No inference is made from unavailable row-level associations.

### 1.2 Evidence vocabulary

| Label | Meaning |
|---|---|
| `FORM_EVIDENCE` | Form question, visible choice, or unit is documented; it does not prove literal export serialization. |
| `TRAIN_OBSERVED` | Exact raw serialized value/count was reported by the aggregate-only Stage 3 audit for 2010–2017. |
| `HISTORICAL_COMPATIBILITY_UNVERIFIED` | Sampled forms show a change or later option, but exact export applicability/deployment timing is unverified. |
| `CONTEXTUAL_MAPPING_ONLY` | Question context is visible, but the exact annotated export-column mapping is absent or ambiguous. |
| `EVIDENCE_REQUIRED` | Available evidence cannot justify an exhaustive production rule. |

Train observations are descriptive, not exhaustive domains, and observed extrema are not bounds. Form choices are not automatically accepted serialized tokens.

### 1.3 Universal preservation and non-inference rules

- Preserve every raw source cell exactly as parsed under the locked tab / `cp1252` / `csv.QUOTE_NONE` profile.
- For comma-containing labels, literal outer double-quote characters are part of the observed raw token. Do not silently strip them.
- No automatic trimming, quote removal, case conversion, punctuation normalization, splitting, delimiter inference, or canonicalization.
- Blank remains `ELIGIBLE_BUT_BLANK` unless an independently approved field-specific structural gate proves otherwise. Blank is never converted to `NO`, zero, `UNKNOWN`, `N/A`, or an empty multi-select list by inference.
- No domain is inferred from target association, aggregate co-occurrence, model performance, or Validation/Test labels.
- No Train maximum/minimum is promoted to a numeric bound.
- A form option not observed in Train is not invalid on that basis.
- No candidate in this document is production-ready.

---

## 2. Candidate-rule tiers

The tiers classify the *kind of candidate check*, not the strength of evidence or permission to implement it.

### Tier 1 — Exact serialized-token / enum candidates

Candidate rule shape: compare a nonblank raw cell against a versioned set of exact serialized tokens, with raw punctuation and literal outer quotes preserved. Every candidate token must carry provenance: `TRAIN_OBSERVED`, `FORM_EVIDENCE` (form choice only; export token unconfirmed), or both.

Important restrictions:

- A Train-observed subset is not a complete allowlist.
- Form-level wording is not an exported token unless separately corroborated.
- For checkbox-indicator fields, only `YES` was observed in Train; blank is not `NO`, and no `NO` token may be added merely by analogy.
- Fields with unobserved form options remain open-domain candidates pending authoritative export evidence.
- `RAILROAD_TYPE` and `ROAD_TYPE` are Tier 3, not Tier 1, because the form explicitly allows multiple selections and serialization is unknown.

### Tier 2 — Lexical / structural-format candidates

Candidate rule shape: validate a conservative lexical or structural property without inventing domain bounds or canonical values.

- Numeric fields: ASCII-digit lexical grammar; allow a decimal point only where the Train evidence demonstrates a decimal lexical form (`MOP_PSIG`). No Train-derived numeric bounds, precision cap, sentinel, or business-range rule.
- `WATER_DEPTH`: additionally preserve the exact uppercase literal `UNKNOWN` as a distinct nonblank exception. Do not extend this exception to other fields.
- State abbreviations: require membership in an authoritative, explicitly selected two-letter postal-code reference, not merely a two-character regex. The code-system scope, source, version/date, and inclusion of territories/jurisdictions must be decided before implementation.
- `OFFSHORE_COUNTY_NAME`: candidate nonblank printable free-text check only. No county vocabulary, spelling normalization, or jurisdiction inference.

### Tier 3 — Blocked pending evidence

These items cannot receive a production domain validator from the evidence currently available:

1. `CROSSING_100_FEET`: all 985 Train cells were blank; no nonblank serialized token was observed.
2. `RAILROAD_TYPE` and `ROAD_TYPE`: form says “select all that apply”; delimiter, escaping, ordering, repeated-choice behavior, and empty-selection serialization are unknown.
3. `OFF_ACCIDENT_ORIGIN`: the B13 origin question is visible, but the exact `OFF_ACCIDENT_ORIGIN` PDF overlay-to-column mapping is absent.

For Tier 3, preserve raw values and report the field as unresolved. Do not silently pass every nonblank value as valid, reject values based on guessed rules, or split values using an assumed delimiter. A future MDM strict-mode policy must be separately owner-approved: either block materialization pending evidence or explicitly define an auditable unresolved/pass-through state that does not falsely label the value domain-valid.

---

## 3. Evidence ledger — all 33 locked fields

The field order is the exact owner-locked Primary Set A order. Stage 3 counts below are aggregate-only Train observations; no row-level relationship can be inferred.

| # | Field | Form evidence | Stage 3 Train observation (2010–2017) | Historical / temporal evidence | Limits / evidence still needed |
|---:|---|---|---|---|---|
| 1 | `COMMODITY_RELEASED_TYPE` | A6: Natural Gas, Propane Gas, Synthetic Gas, Hydrogen Gas, Landfill Gas, Other Gas. | NATURAL GAS 944; OTHER GAS 9; HYDROGEN GAS 1; LANDFILL GAS 1; blank 30. | Landfill Gas absent in sampled 2011 form and present in sampled 2014 and later forms. | Propane/Synthetic not observed in Train. Exact tokens, option availability, and historical export compatibility unverified. |
| 2 | `ON_OFF_SHORE` | B1; Rev. 9/2023 says auto-populated from A14. | ONSHORE 827; OFFSHORE 158; blank 0. | Earlier sampled form used an explicit choice; later form describes auto-population. | Single-select categorical field, not Yes/No. Historical population mechanism and row-level relation to other fields unverified. |
| 3 | `ONSHORE_STATE_ABBREVIATION` | B2 state field; form does not provide complete code list. | 827 nonblank; 42 distinct uppercase two-letter tokens; 158 blank. | No complete historical code-system crosswalk recorded. | Code-system authority, accepted states/territories, source version, and temporal applicability required. |
| 4 | `FEDERAL` | B8: Yes/No. | YES 19; NO 808; blank 158. | No specific revision change established in sampled crosswalk. | Exact export domain and historical compatibility not proven beyond Train. |
| 5 | `LOCATION_TYPE` | B9: Operator-controlled property; Pipeline right-of-way. | OPERATOR-CONTROLLED PROPERTY 376; PIPELINE RIGHT-OF-WAY 451; blank 158. | No specific revision change established in sampled crosswalk. | Form wording-to-export token identity and historical compatibility need confirmation. |
| 6 | `CROSSING` | B11: Yes/No. | YES 60; NO 767; blank 158. | No specific revision change established in sampled crosswalk. | Exact export domain and historical compatibility not proven beyond Train. |
| 7 | `BRIDGE_CROSSING_IND` | B11 checkbox. | YES 2; blank 983; no NO observed. | No historical checkbox serialization crosswalk. | Blank semantics and unchecked-vs-unreported behavior unresolved; never convert blank to NO. |
| 8 | `BRIDGE_TYPE` | B11: Cased; Uncased. | UNCASED 2; blank 983; CASED not observed. | No specific revision change established. | CASED form choice is not a Train-observed export token; combined-value behavior unknown. |
| 9 | `RAILROAD_CROSSING_IND` | B11 checkbox. | YES 1; blank 984; no NO observed. | No historical checkbox serialization crosswalk. | Blank semantics unresolved; never convert blank to NO. |
| 10 | `RAILROAD_TYPE` | B11: Cased, Uncased, Bored/drilled; “select all that apply.” | CASED 1; blank 984; no multi-selection observed. | No serialization crosswalk for multi-select. | Delimiter, escaping, order, duplicate/repeated selections, and empty-selection encoding unknown. |
| 11 | `ROAD_CROSSING_IND` | B11 checkbox. | YES 24; blank 961; no NO observed. | No historical checkbox serialization crosswalk. | Blank semantics unresolved; never convert blank to NO. |
| 12 | `ROAD_TYPE` | B11: Cased, Uncased, Bored/drilled; “select all that apply.” | CASED 7; UNCASED 12; BORED/DRILLED 5; blank 961. | No serialization crosswalk for multi-select. | Slash belongs to the observed token; it is not delimiter evidence. Multi-select encoding remains unknown. |
| 13 | `WATER_CROSSING_IND` | B11 checkbox. | YES 33; blank 952; no NO observed. | No historical checkbox serialization crosswalk. | Blank semantics unresolved; never convert blank to NO. |
| 14 | `WATER_TYPE` | B11: Cased; Uncased. | UNCASED 33; blank 952; CASED not observed. | No specific revision change established. | CASED form choice is not a Train-observed export token; historical compatibility unresolved. |
| 15 | `WATER_DEPTH` | B11: approximate depth in feet, with “OR Unknown”; no separate annotated Unknown-indicator overlay. | 27 unsigned integer strings (1–90); literal UNKNOWN 4; blank 954. | No complete historical Unknown serialization mapping. | Candidate lexical grammar only; no bounds or precision cap. Preserve exact UNKNOWN separately. |
| 16 | `WATER_SUBTYPE` | B11: shoreline/bank/marsh and three below-water categories. | Four raw token groups: `"BELOW WATER, PIPE BURIED BELOW BOTTOM (NOT IN BORED/DRILLED CROSSING)"` 14; `"BELOW WATER, PIPE IN BORED/DRILLED CROSSING"` 2; `"BELOW WATER, PIPE ON OR ABOVE BOTTOM"` 12; `SHORELINE/BANK/MARSH CROSSING` 5; blank 952. Quotes shown are literal raw characters. | Older sampled forms use Shoreline/Bank; Marsh appears in sampled 2022 and later forms. | Exact token punctuation/quotes and revision-specific export mapping need verification. |
| 17 | `CROSSING_100_FEET` | B11: Yes/No for water crossing length threshold. | blank 985/985; no nonblank token observed. | Absent in sampled 2014 form; present in sampled 2020 and later forms. | Tier 3. Form presence does not establish historical availability or exported tokens. |
| 18 | `OFF_WATER_DEPTH` | B12: approximate water depth in feet. | 157 unsigned integer strings (4–650); blank 828. | No historical numeric serialization crosswalk. | Lexical candidate only; observed extrema are not bounds; precision/sentinel rules unresolved. |
| 19 | `OFF_ACCIDENT_ORIGIN` | B13 shows In State Waters vs On the Outer Continental Shelf (OCS), but exact overlay absent. | IN STATE WATERS 23; ON THE OUTER CONTINENTAL SHELF (OCS) 135; blank 827. | No verified overlay-to-export mapping across revisions. | Tier 3. Context only; aggregate count equality with offshore rows does not prove mapping. |
| 20 | `OFFSHORE_STATE_ABBREVIATION` | B13 state field for In State Waters. | AL 1; LA 12; TX 10; 23 nonblank total. | No complete historical code-system crosswalk. | Authoritative two-letter postal-code reference and applicability scope required. |
| 21 | `OFFSHORE_COUNTY_NAME` | B13: nearest County/Parish text. | 21 nonblank cells; 14 distinct free-text strings. | No canonical naming-standard crosswalk. | Printable nonblank text candidate only; no vocabulary, normalization, or jurisdiction inference. |
| 22 | `OCS_TYPE` | B13: OCS–Alaska, Atlantic, Gulf of Mexico, Pacific in Rev. 9/2023. | OCS-GULF OF MEXICO 1; blank 984. | Later sampled form uses Gulf of America; do not backport later wording into Rev. 9/2023. | Exact revision-specific exported tokens and effective timing unverified; other choices absent in Train. |
| 23 | `OFF_AREA_ACCIDENT_TYPE` | B14: shoreline/shore approach, below-water burial/position, splash zone, riser outside splash zone, platform. | Quoted raw labels: `"BELOW WATER, PIPE BURIED OR JETTED BELOW SEABED"` 121; `"BELOW WATER, PIPE ON OR ABOVE SEABED"` 13; `"PORTION OF RISER OUTSIDE OF SPLASH ZONE, INCLUDING RISER BEND"` 3; unquoted PLATFORM 15; SPLASH ZONE OF RISER 6. | No complete historical option/export crosswalk. | Exact literal quote/punctuation behavior must be retained; form-only options not observed in Train remain unverified. |
| 24 | `PIPE_FACILITY_TYPE` | C1: Interstate; Intrastate. | INTERSTATE 681; INTRASTATE 304. | No specific revision change established. | Exact export token identity and historical compatibility beyond Train unverified. |
| 25 | `SYSTEM_PART_INVOLVED` | A14: seven system/facility categories. | Seven raw tokens: `"ABOVEGROUND STORAGE, INCLUDING ASSOCIATED EQUIPMENT AND PIPING"` 7; `"BELOWGROUND STORAGE, INCLUDING ASSOCIATED EQUIPMENT AND PIPING"` 30; `"OFFSHORE PIPELINE, INCLUDING RISER AND RISER BEND"` 143; `"OFFSHORE PLATFORM, INCLUDING PLATFORM-MOUNTED EQUIPMENT AND PIPING"` 15; `"ONSHORE PIPELINE, INCLUDING VALVE SITES"` 462; `ONSHORE COMPRESSOR STATION EQUIPMENT AND PIPING` 248; `ONSHORE REGULATOR/METERING STATION EQUIPMENT AND PIPING` 80. Quotes are literal raw characters. | Question location changed across sampled forms (older C2; later A14). | Exact export continuity and literal serialization by revision unverified. |
| 26 | `CLASS_LOCATION_TYPE` | D1: Class 1, 2, 3, 4 Location. | CLASS 1 LOCATION 792; CLASS 2 LOCATION 78; CLASS 3 LOCATION 108; CLASS 4 LOCATION 7. | No specific revision change established. | Four labels observed; exact historical compatibility beyond Train unverified. |
| 27 | `COULD_BE_HCA` | D2: Yes/No; refers to segment classification in operator Integrity Management Program at incident time. | YES 85; NO 900; blank 0. | Form meaning does not prove pre-event availability for the study estimand. | Exact export tokens and prediction-time availability need evidence; aggregate counts do not prove row-level gate relationship. |
| 28 | `DETERMINATION_METHOD` | D2a: Method 1 (Class Location); Method 2 (PIR), displayed conditionally on HCA=Yes. | METHOD1 16; METHOD2 68; blank 901. | Explanatory wording changed across sampled forms. | Aggregate counts do not establish row-wise relation to COULD_BE_HCA; no structural blank rule. |
| 29 | `PIR_RADIUS` | D3: Potential Impact Radius in feet; Rev. 9/2023 has separate NOT_FLAMMABLE_IND. | 983 unsigned integer strings (1–5097); blank 2. | Separate Not Flammable indicator presentation changed; no row-level indicator evidence in Stage 3. | Numeric lexical candidate only; no bounds/precision/sentinel. Do not create a PIR_RADIUS “Not Flammable” token. |
| 30 | `MOP_PSIG` | E2: MAOP at point/time of incident, psig. | 984 integer strings; one decimal string (one decimal place); unsigned; three literal zeroes; observed 0–5000. | Owner accepted pre-incident asset-specification assumption, not historical availability proof. | Candidate numeric lexical grammar only; no bounds, decimal precision cap, or sentinel inference. Zero is observed numeric data. |
| 31 | `PRESSURE_RESTRICTION_IND` | E4: Yes/No. | YES 20; NO 965; blank 0. | No specific revision change established. | Exact export tokens and historical compatibility beyond Train unverified. |
| 32 | `PIPELINE_FUNCTION` | E9: seven categories including Type C Gathering. | Six Train categories: OFFSHORE GATHERING 46; TRANSMISSION IN STORAGE FIELD 28; TRANSMISSION LINE OF DISTRIBUTION SYSTEM 42; TRANSMISSION SYSTEM 851; TYPE A GATHERING 13; TYPE B GATHERING 5. | Type C Gathering absent in sampled 2020 form and present in sampled 2022 and later forms. | Type C is a post-Train form extension, not invalid. Exact historical export timing/token unverified. |
| 33 | `SCADA_IN_PLACE_IND` | E10: SCADA-based system in place; Yes/No. | YES 864; NO 121; blank 0. | Question number changed; Rev. 9/2023 locates it at E10. | Exact historical export and question-behavior continuity unverified. |

---

## 4. Candidate rule matrix — stratified by tier

All entries below are **candidate-only**. The “candidate serialized tokens” column records observations or form choices with provenance; it is not an approved allowlist.

### 4.1 Tier 1 — exact serialized-token / enum candidates (22 fields)

| Field | Candidate raw-token evidence / form choices | Candidate check and explicit limitation |
|---|---|---|
| `COMMODITY_RELEASED_TYPE` | Train: `NATURAL GAS`, `OTHER GAS`, `HYDROGEN GAS`, `LANDFILL GAS`. Form-only: Propane Gas, Synthetic Gas. | Exact raw-token comparison candidate. Do not treat four Train tokens as exhaustive; versioned form/export mapping required. |
| `ON_OFF_SHORE` | Train: `ONSHORE`, `OFFSHORE`. | Exact categorical token candidate; not binary. Auto-population history and row-level relation remain unresolved. |
| `FEDERAL` | Train: `YES`, `NO`; form Yes/No. | Exact binary token candidate; blanks preserved. |
| `LOCATION_TYPE` | Train: `OPERATOR-CONTROLLED PROPERTY`, `PIPELINE RIGHT-OF-WAY`; form choices correspond. | Exact raw-token candidate; no punctuation/case normalization. |
| `CROSSING` | Train: `YES`, `NO`; form Yes/No. | Exact binary token candidate; blanks preserved. |
| `BRIDGE_CROSSING_IND` | Train: `YES` only; blank otherwise. | Candidate recognizes observed YES only. No NO token or unchecked semantics inferred. |
| `BRIDGE_TYPE` | Train: `UNCASED`; form-only: `CASED`, `UNCASED`. | Candidate token evidence incomplete; CASED remains form-only/unverified in export. |
| `RAILROAD_CROSSING_IND` | Train: `YES` only; blank otherwise. | Candidate recognizes observed YES only. No NO token or unchecked semantics inferred. |
| `ROAD_CROSSING_IND` | Train: `YES` only; blank otherwise. | Candidate recognizes observed YES only. No NO token or unchecked semantics inferred. |
| `WATER_CROSSING_IND` | Train: `YES` only; blank otherwise. | Candidate recognizes observed YES only. No NO token or unchecked semantics inferred. |
| `WATER_TYPE` | Train: `UNCASED`; form-only: `CASED`, `UNCASED`. | Candidate token evidence incomplete; CASED remains form-only/unverified in export. |
| `WATER_SUBTYPE` | Train exact raw tokens: `"BELOW WATER, PIPE BURIED BELOW BOTTOM (NOT IN BORED/DRILLED CROSSING)"`; `"BELOW WATER, PIPE IN BORED/DRILLED CROSSING"`; `"BELOW WATER, PIPE ON OR ABOVE BOTTOM"`; `SHORELINE/BANK/MARSH CROSSING`. | Exact byte/character-preserving raw-token comparison candidate. Literal quotes and slash are retained. Historical Shoreline/Bank vs Marsh change must be versioned. |
| `OCS_TYPE` | Train: `OCS-GULF OF MEXICO`. Rev. 9/2023 form-only: OCS–Alaska, OCS–Atlantic, OCS–Gulf of Mexico, OCS–Pacific. | Candidate token evidence incomplete. Later Gulf of America wording is a separate revision note; never silently backport. |
| `OFF_AREA_ACCIDENT_TYPE` | Train exact raw tokens: `"BELOW WATER, PIPE BURIED OR JETTED BELOW SEABED"`; `"BELOW WATER, PIPE ON OR ABOVE SEABED"`; `"PORTION OF RISER OUTSIDE OF SPLASH ZONE, INCLUDING RISER BEND"`; `PLATFORM`; `SPLASH ZONE OF RISER`. | Exact raw-token candidate; literal quote characters are significant. Form choices not observed in Train remain unverified. |
| `PIPE_FACILITY_TYPE` | Train: `INTERSTATE`, `INTRASTATE`; form choices correspond. | Exact token candidate; exact historical export continuity unverified. |
| `SYSTEM_PART_INVOLVED` | Train exact raw tokens: `"ABOVEGROUND STORAGE, INCLUDING ASSOCIATED EQUIPMENT AND PIPING"`; `"BELOWGROUND STORAGE, INCLUDING ASSOCIATED EQUIPMENT AND PIPING"`; `"OFFSHORE PIPELINE, INCLUDING RISER AND RISER BEND"`; `"OFFSHORE PLATFORM, INCLUDING PLATFORM-MOUNTED EQUIPMENT AND PIPING"`; `"ONSHORE PIPELINE, INCLUDING VALVE SITES"`; `ONSHORE COMPRESSOR STATION EQUIPMENT AND PIPING`; `ONSHORE REGULATOR/METERING STATION EQUIPMENT AND PIPING`. | Exact raw-token candidate; quotes remain literal. Question location changed across sampled revisions; historical export mapping remains open. |
| `CLASS_LOCATION_TYPE` | Train: `CLASS 1 LOCATION`, `CLASS 2 LOCATION`, `CLASS 3 LOCATION`, `CLASS 4 LOCATION`. | Exact token candidate; do not drop LOCATION or assume historical invariance. |
| `COULD_BE_HCA` | Train: `YES`, `NO`; form Yes/No. | Exact token candidate only. Incident-time form meaning does not establish pre-event availability. |
| `DETERMINATION_METHOD` | Train: `METHOD1`, `METHOD2`; form Method 1 / Method 2. | Exact raw-token candidate. No row-wise gate to COULD_BE_HCA may be inferred from aggregate counts. |
| `PRESSURE_RESTRICTION_IND` | Train: `YES`, `NO`; form Yes/No. | Exact token candidate; blanks preserved. |
| `PIPELINE_FUNCTION` | Train: `OFFSHORE GATHERING`, `TRANSMISSION IN STORAGE FIELD`, `TRANSMISSION LINE OF DISTRIBUTION SYSTEM`, `TRANSMISSION SYSTEM`, `TYPE A GATHERING`, `TYPE B GATHERING`. Form-only/post-Train: `TYPE C GATHERING`. | Versioned exact-token candidate; Type C must not be rejected because it is absent from Train. |
| `SCADA_IN_PLACE_IND` | Train: `YES`, `NO`; form Yes/No. | Exact token candidate; question numbering changed across sampled forms. |

**Tier 1 caution:** The 22 fields above are candidate exact-token/enum fields, not 22 production validators. Several have incomplete observed vocabularies, form-only options, checkbox blank ambiguity, or historical export uncertainty. No exhaustive allowlist is approved.

### 4.2 Tier 2 — lexical / structural-format candidates (7 fields)

| Field | Candidate lexical/structural rule | Explicit non-rule / open issue |
|---|---|---|
| `ONSHORE_STATE_ABBREVIATION` | Nonblank values should be exact members of an authoritative two-letter postal-code reference selected and versioned before implementation. | Do not accept any arbitrary two uppercase characters. Decide jurisdiction scope (states, DC, territories/other codes), authority, and temporal policy. Train's 42 tokens are not the allowlist. |
| `WATER_DEPTH` | Candidate ASCII unsigned-integer lexical grammar, plus the exact literal `UNKNOWN` as a separate nonblank exception. | No numeric bounds or precision cap from Train. Do not coerce UNKNOWN to null/zero or generalize it to other fields. |
| `OFF_WATER_DEPTH` | Candidate ASCII unsigned-integer lexical grammar. | Train range 4–650 is descriptive only; no bounds, sentinel, or precision rule approved. |
| `OFFSHORE_STATE_ABBREVIATION` | Exact membership in the same or separately justified authoritative two-letter postal-code reference. | Train's AL/LA/TX observations are not exhaustive; jurisdiction scope and code authority unresolved. |
| `OFFSHORE_COUNTY_NAME` | Nonblank printable free text; preserve the original cell exactly. | No county/parish vocabulary, spelling correction, Unicode normalization, jurisdiction inference, or canonicalization. Define printable-character policy against the cp1252 decoded source contract. |
| `PIR_RADIUS` | Candidate ASCII unsigned-integer lexical grammar. | Train range 1–5097 is not a bound. Do not create a “Not Flammable” token; NOT_FLAMMABLE_IND is separate and was excluded from Stage 3. |
| `MOP_PSIG` | Candidate ASCII unsigned numeric grammar allowing integer or decimal lexical form (e.g. digits with an optional decimal point and following digits). | One Train value had one decimal place; do not impose one-decimal maximum without evidence. Train range 0–5000 is not a bound; zero is valid observed data, not a missing sentinel. Owner's pre-event asset-specification assumption is not proof of historical availability. |

Illustrative lexical patterns are conceptual only, not implementation instructions. If later adopted, they must be specified against the actual parser's Unicode/code-point behavior, must reject non-ASCII digit lookalikes if ASCII is the approved grammar, and must preserve the raw value unchanged. No range, precision, or sentinel policy is approved here.

### 4.3 Tier 3 — blocked fields and resolution options (4 fields)

| Field(s) | Why blocked | Leakage-safe resolution options | Safe interim disposition |
|---|---|---|---|
| `CROSSING_100_FEET` | Train is 985/985 blank; no nonblank serialization observed. Sampled 2014 form lacks the field; sampled 2020 and later forms show it. | (1) Obtain an authoritative PHMSA export data dictionary/schema or official field-level serialization documentation; (2) obtain versioned form/export mapping documentation identifying when the field entered the export and exact serialized Yes/No tokens; (3) if evidence remains unavailable, submit a separate Owner decision on whether the field can remain explicitly unresolved/pass-through or must block strict MDM acceptance. | Preserve blanks as `ELIGIBLE_BUT_BLANK`; do not infer structural N/A or invent tokens. Any nonblank remains domain-unresolved until evidence and Owner decision. |
| `RAILROAD_TYPE` | Form explicitly says select all that apply; Train has only one CASED value and no multi-selection example. | (1) Obtain authoritative PHMSA schema/export documentation describing serialization; (2) request official synthetic/example records or controlled examples from PHMSA that demonstrate multiple selections, escaping, ordering, and no-selection behavior; (3) document delimiter, quoting, duplicate handling, and round-trip semantics before proposing a parser; (4) if unavailable, request Owner decision to block strict validation or retain opaque raw values with an explicit unresolved status. | Preserve raw cell as opaque text. Do not split, trim, normalize, or infer delimiter. A slash in ROAD_TYPE is not evidence for this field. |
| `ROAD_TYPE` | Form explicitly says select all that apply; Train has CASED, UNCASED, and BORED/DRILLED but no verified multi-selection encoding. | Same authoritative schema / controlled synthetic-example route as RAILROAD_TYPE; examples must demonstrate actual multi-selection and escaping. Verify that the slash in BORED/DRILLED is part of the single raw token before considering any delimiter. | Preserve raw cell as opaque text. Do not treat slash, comma, semicolon, pipe, or whitespace as a delimiter without authoritative evidence. |
| `OFF_ACCIDENT_ORIGIN` | B13 context and Train values exist, but exact annotated overlay-to-column mapping is absent. Aggregate counts do not prove a row-wise mapping. | (1) Obtain corrected official PHMSA annotated Data Fields PDF showing the exact `OFF_ACCIDENT_ORIGIN` overlay; (2) obtain authoritative field-to-question/export mapping documentation; (3) obtain written PHMSA clarification if documentation remains ambiguous; (4) record exact revision and evidence before considering a domain candidate. | Retain `CONTEXTUAL_MAPPING_ONLY`; do not infer from ON_OFF_SHORE counts, labels, or aggregate equality. No production domain validator. |

**Tier 3 governance rule:** resolution evidence must be source-documentary or supplied through an explicitly authorized, controlled example path. It must not depend on target labels, model outcomes, row-level correlations, or leakage-prone post-event fields. No incident-row inspection is authorized by this plan.

---

## 5. Per-field readiness classification

Readiness describes the current design/evidence state. It is not a code-completion status.

- `DESIGN_CANDIDATE — INCOMPLETE DOMAIN`: a candidate token/lexical check can be described, but evidence is not exhaustive or historical export compatibility remains open.
- `BLOCKED_PENDING_EVIDENCE`: a production domain rule cannot responsibly be specified from current evidence.
- `PRODUCTION_READY`: reserved for a future state after an approved validator contract, implementation, independent review, and required tests. **No field currently qualifies.**

| # | Field | Tier | Current readiness | Principal reason |
|---:|---|---|---|---|
| 1 | `COMMODITY_RELEASED_TYPE` | 1 | DESIGN_CANDIDATE — INCOMPLETE DOMAIN | Propane/Synthetic absent from Train; historical option availability unverified. |
| 2 | `ON_OFF_SHORE` | 1 | DESIGN_CANDIDATE — INCOMPLETE DOMAIN | Two observed categories; historical manual/automatic population behavior unverified. |
| 3 | `ONSHORE_STATE_ABBREVIATION` | 2 | DESIGN_CANDIDATE — REFERENCE REQUIRED | Complete authoritative postal-code source and jurisdiction scope not selected. |
| 4 | `FEDERAL` | 1 | DESIGN_CANDIDATE — INCOMPLETE DOMAIN | Train YES/NO observed; historical export compatibility not established. |
| 5 | `LOCATION_TYPE` | 1 | DESIGN_CANDIDATE — INCOMPLETE DOMAIN | Two observed labels; exact historical serialization not established. |
| 6 | `CROSSING` | 1 | DESIGN_CANDIDATE — INCOMPLETE DOMAIN | Train YES/NO observed; historical export compatibility not established. |
| 7 | `BRIDGE_CROSSING_IND` | 1 | DESIGN_CANDIDATE — INCOMPLETE DOMAIN | YES-only plus blanks; blank/unchecked semantics unresolved. |
| 8 | `BRIDGE_TYPE` | 1 | DESIGN_CANDIDATE — INCOMPLETE DOMAIN | CASED form choice not observed in Train. |
| 9 | `RAILROAD_CROSSING_IND` | 1 | DESIGN_CANDIDATE — INCOMPLETE DOMAIN | YES-only plus blanks; blank/unchecked semantics unresolved. |
| 10 | `RAILROAD_TYPE` | 3 | BLOCKED_PENDING_EVIDENCE | Multi-select serialization unknown. |
| 11 | `ROAD_CROSSING_IND` | 1 | DESIGN_CANDIDATE — INCOMPLETE DOMAIN | YES-only plus blanks; blank/unchecked semantics unresolved. |
| 12 | `ROAD_TYPE` | 3 | BLOCKED_PENDING_EVIDENCE | Multi-select serialization unknown. |
| 13 | `WATER_CROSSING_IND` | 1 | DESIGN_CANDIDATE — INCOMPLETE DOMAIN | YES-only plus blanks; blank/unchecked semantics unresolved. |
| 14 | `WATER_TYPE` | 1 | DESIGN_CANDIDATE — INCOMPLETE DOMAIN | CASED form choice not observed in Train. |
| 15 | `WATER_DEPTH` | 2 | DESIGN_CANDIDATE — LEXICAL ONLY | Numeric bounds/precision unknown; UNKNOWN encoding only Train-observed. |
| 16 | `WATER_SUBTYPE` | 1 | DESIGN_CANDIDATE — INCOMPLETE DOMAIN | Exact raw tokens observed; historical Shoreline/Bank/Marsh variation unresolved. |
| 17 | `CROSSING_100_FEET` | 3 | BLOCKED_PENDING_EVIDENCE | 985/985 Train blanks; no nonblank serialization. |
| 18 | `OFF_WATER_DEPTH` | 2 | DESIGN_CANDIDATE — LEXICAL ONLY | Numeric bounds, precision, and sentinel rules unknown. |
| 19 | `OFF_ACCIDENT_ORIGIN` | 3 | BLOCKED_PENDING_EVIDENCE | Exact PDF overlay-to-column mapping absent. |
| 20 | `OFFSHORE_STATE_ABBREVIATION` | 2 | DESIGN_CANDIDATE — REFERENCE REQUIRED | Complete authoritative postal-code source and jurisdiction scope not selected. |
| 21 | `OFFSHORE_COUNTY_NAME` | 2 | DESIGN_CANDIDATE — STRUCTURAL ONLY | Printable nonblank text candidate; no naming standard or normalization. |
| 22 | `OCS_TYPE` | 1 | DESIGN_CANDIDATE — INCOMPLETE DOMAIN | Only Gulf of Mexico observed; other form choices and later Gulf wording need revision mapping. |
| 23 | `OFF_AREA_ACCIDENT_TYPE` | 1 | DESIGN_CANDIDATE — INCOMPLETE DOMAIN | Observed exact raw tokens; remaining form choices and historical compatibility unverified. |
| 24 | `PIPE_FACILITY_TYPE` | 1 | DESIGN_CANDIDATE — INCOMPLETE DOMAIN | Two observed categories; historical export compatibility not established. |
| 25 | `SYSTEM_PART_INVOLVED` | 1 | DESIGN_CANDIDATE — INCOMPLETE DOMAIN | Exact raw tokens observed; question location/revision continuity unresolved. |
| 26 | `CLASS_LOCATION_TYPE` | 1 | DESIGN_CANDIDATE — INCOMPLETE DOMAIN | Four observed labels; historical export compatibility not established. |
| 27 | `COULD_BE_HCA` | 1 | DESIGN_CANDIDATE — INCOMPLETE DOMAIN | Incident-time context; pre-event availability not established. |
| 28 | `DETERMINATION_METHOD` | 1 | DESIGN_CANDIDATE — INCOMPLETE DOMAIN | Wording changed; row-wise relationship to COULD_BE_HCA not established. |
| 29 | `PIR_RADIUS` | 2 | DESIGN_CANDIDATE — LEXICAL ONLY | Numeric bounds/precision/sentinel and separate indicator relationship unresolved. |
| 30 | `MOP_PSIG` | 2 | DESIGN_CANDIDATE — LEXICAL ONLY | Numeric bounds/precision unresolved; pre-event availability is an assumption. |
| 31 | `PRESSURE_RESTRICTION_IND` | 1 | DESIGN_CANDIDATE — INCOMPLETE DOMAIN | Train YES/NO observed; historical export compatibility not established. |
| 32 | `PIPELINE_FUNCTION` | 1 | DESIGN_CANDIDATE — VERSIONED DOMAIN | Type C Gathering is post-Train; historical option timing/export mapping unresolved. |
| 33 | `SCADA_IN_PLACE_IND` | 1 | DESIGN_CANDIDATE — INCOMPLETE DOMAIN | Question numbering changed; historical behavior/export continuity unresolved. |

**Readiness count:** 29 design candidates with explicit limitations; 4 Tier 3 fields blocked (counting ROAD_TYPE and RAILROAD_TYPE separately); **0/33 production-ready validators**. “Design candidate” does not mean safe to enforce in production.

---

## 6. Historical compatibility matrix

This matrix records only the sampled form evidence. It does not assert portal deployment dates, export-token identity, or complete annual coverage.

| Field(s) | Sampled revision evidence | Planning consequence |
|---|---|---|
| `COMMODITY_RELEASED_TYPE` | Landfill Gas absent in sampled 2011; present in sampled 2014 and later forms. | Preserve as a versioned option; exact export availability by incident year unverified. |
| `WATER_SUBTYPE` | Older sampled forms use Shoreline/Bank; Marsh appears in sampled 2022 and later forms. | Do not force one timeless vocabulary or rewrite historical raw tokens. |
| `CROSSING_100_FEET` | Absent in sampled 2014; present in sampled 2020 and later forms. | Train all-blank observation is not proof of invalidity or universal absence. |
| `PIR_RADIUS` | “Not Flammable” presentation differs; Rev. 9/2023 shows separate `NOT_FLAMMABLE_IND`. | Do not invent a PIR_RADIUS token; separate indicator was outside Stage 3 scope. |
| `OCS_TYPE` | Rev. 9/2023 says Gulf of Mexico; later sampled form says Gulf of America. | Keep revision-specific wording distinct; no retroactive substitution. |
| `PIPELINE_FUNCTION` | Type C Gathering absent in sampled 2020; present in sampled 2022 and later forms. | Treat Type C as a post-Train temporal extension, not invalid. |
| `SYSTEM_PART_INVOLVED` | Question location changed (older C2; later A14). | Verify field mapping/export continuity; observed raw tokens remain unchanged. |
| `ON_OFF_SHORE` | Earlier sampled form used explicit choice; Rev. 9/2023 says auto-populated from A14. | Do not infer row-level relationship or historical generation behavior from aggregate counts. |
| `SCADA_IN_PLACE_IND` | Question number changed; Rev. 9/2023 locates at E10. | Verify historical field continuity; no assumption of invariant question behavior. |
| `DETERMINATION_METHOD` | Method 1/Method 2 explanatory detail changed. | Preserve raw METHOD1/METHOD2 observations; do not infer gate semantics from counts. |

**Crosswalk coverage warning:** The sample consists of five form snapshots (2011, 2014, 2020, 2022, Rev. 9/2023), not a year-by-year census. No exact portal deployment dates, export schema versions, or report-type-specific serialization conclusions are asserted. Fields not listed above may still have undocumented historical changes.

---

## 7. Unresolved evidence register and safe resolution protocol

| ID | Blocker | Current evidence gap | Leakage-safe resolution path | Decision required if evidence unavailable |
|---|---|---|---|---|
| U01 | `CROSSING_100_FEET` | 985/985 Train blanks; historical sampled form evolution. | Official PHMSA export schema/data dictionary, versioned field documentation, or official serialization example that identifies nonblank tokens and applicability. No incident-row mining. | Owner chooses explicit unresolved/pass-through handling or blocks strict MDM acceptance; no guessed enum. |
| U02 | `RAILROAD_TYPE` | Multi-select form, one Train value, no encoded combinations. | Official serialization documentation or controlled PHMSA synthetic/example payloads demonstrating delimiter, escaping, order, duplicates, and empty selection. | Keep opaque raw; block semantic validation until an Owner-approved policy. |
| U03 | `ROAD_TYPE` | Multi-select form; slash-containing single observed token; no encoded combinations. | Same as U02; examples must prove single-token slash handling and actual multi-select round-trip. | Keep opaque raw; never split on slash/comma/semicolon/pipe/space by guess. |
| U04 | `OFF_ACCIDENT_ORIGIN` | Exact annotated overlay absent. | Corrected official annotated PDF, authoritative field-to-question mapping, or written PHMSA clarification with revision identity. | Keep `CONTEXTUAL_MAPPING_ONLY`; no domain validator. |
| U05 | Numeric domains | Numeric lexical observations but no authoritative bounds/precision/sentinel policy. | Official field dictionary/specification for each numeric field; keep lexical grammar separate from business range. | No numeric range enforcement; preserve raw and report unresolved semantics. |
| U06 | State code system | 42 onshore tokens, 3 offshore tokens; no complete authoritative reference. | Select an authoritative postal-code dataset with explicit jurisdiction scope, version/date, and provenance; compare without normalizing source. | No arbitrary two-character allowlist. |
| U07 | County/parish text | Free-text variants, no canonical naming source. | Decide whether only printable nonblank structural checks are justified; any later reference normalization requires separate documented mapping and raw preservation. | No vocabulary or correction. |
| U08 | Checkbox blanks | Four checkbox fields show YES plus blank only. | Official export semantics or controlled examples clarifying unchecked, not-applicable, and unreported states. | Preserve blank as `ELIGIBLE_BUT_BLANK`; never map to NO. |
| U09 | Unobserved form choices | CASED Bridge/Water; Propane/Synthetic Gas; non-Gulf OCS choices; Type C; other form options. | Authoritative versioned export schema and revision-specific option documentation. | Do not reject solely because absent from Train. |
| U10 | Historical export/report-type compatibility | Sampled form snapshots do not establish deployment dates or Original/Supplemental/Final export behavior. | Official historical schema/version notes or versioned export documentation; no report-type inference from current aggregate-only audit. | Mark compatibility unknown; do not silently apply current vocabulary to all years. |
| U11 | Prediction-time availability | Incident-time form fields such as COULD_BE_HCA and incident-time MOP; owner assumptions for MOP/PIR. | Independent source documentation describing when values are recorded/maintained; no target or post-event field inference. | Preserve explicit study limitation; do not claim empirical pre-event availability. |

### 7.1 General resolution protocol

1. Identify the exact question, exported column, revision, and evidence source.
2. Prefer official field-level schema/export documentation over form-only visual inference.
3. Record document revision, publication/effective date if explicitly stated, retrieval identity, and exact passage/field mapping.
4. Distinguish form choice, serialized token, historical availability, and prediction-time availability as separate claims.
5. Keep all raw values unchanged; store any future mapping as a separately versioned and auditable derivative.
6. If evidence conflicts or remains incomplete, retain `EVIDENCE_REQUIRED` and request an Owner decision. Do not infer from `CAUSE`, post-event fields, correlations, or model outcomes.
7. Reviewer #2 should assess the evidence and proposed rule before any validator contract is approved.

---

## 8. Proposed downstream implementation gate (not authorized)

A future validator implementation proposal should not begin until:

- Reviewer #2 accepts this Stage 5 evidence classification and identifies any omissions or misclassifications.
- The Owner approves a separate implementation scope and the exact per-field validator contract.
- Each proposed validator has a provenance-backed rule, blank policy, raw-preservation behavior, error classification, and field-specific test cases.
- Tier 3 handling is explicitly decided; no unresolved field is silently represented as domain-valid.
- Historical version behavior is either supported by evidence or explicitly reported as unresolved.
- Candidate lexical checks are separated from domain/business constraints.
- Synthetic tests cover raw quote preservation, exact token matching, ASCII lexical grammar, UNKNOWN exception scope, authoritative code-list versioning, printable free text, and fail-closed unresolved fields.
- No real archive or MDM execution occurs unless separately and explicitly authorized.

A future Owner decision may authorize a bounded validator implementation pass; this document does not.

---

## 9. Governance and non-authorization boundary

This is a documentation/design artifact only.

**Authorized in this Stage 5 pass:**
- Create this planning document.
- Record its identity and status in `docs/governance/PROJECT_RECORDS_INDEX_2026_11_27.md`.

**Not authorized and not performed:**
- Production validator implementation.
- Changes to `src/tp_cause/mdm_builder.py` or any other production source.
- Adding, modifying, or executing Python tests.
- Accessing the real PHMSA incident archive, including its TXT member.
- Accessing Layer 1 data outputs or untracked ZIP archives.
- Real-data MDM materialization.
- Preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training.
- Changes to `main`, pull requests, or merges.

G01 Overall and G04 Overall remain **UNRESOLVED**. Downstream ML work remains **NOT AUTHORIZED / STOPPED**. `main` remains locked at `534177f7f52895523743399eea30b40f403ad426`.

**Stage 5 disposition:** DOCUMENTATION / DESIGN PLAN COMPLETE — SUBMITTED FOR REVIEWER #2 REVIEW. Production validator readiness remains **0/33**.
