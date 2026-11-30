# TP-Cause — Primary Set A Validator Promotion Ledger v1.0

**Status:** Stage 6B-2A documentation/evidence only — submitted for Reviewer #2 read-only review  
**Authorized base:** b3c7c158c2bc564f6d3b8d2fa656cb8f1396227c  
**Branch:** feat/layer2-mdm-builder-v1; main remains 534177f7f52895523743399eea30b40f403ad426; no merge  
**Normative contract:** docs/layer2/PRIMARY_SET_A_VALIDATOR_CONTRACT_v1_0.md (blob c71050d9d4bb252648bdc30ba987b5c9b35662eb)  
**Stage 5 plan:** docs/layer2/PRIMARY_SET_A_VALIDATOR_STAGE5_PLAN_v1_0.md (blob 2248030be674f73de793258f55a270806d700f16)  
**Stage 6B-1 registry/tests:** blobs 550ce5955f663a7e1d6240a7ebcd4f8f19b26d51 / 4e7d3f6984e2faac93e210d7c25d07d626fde5ca

---

## 1. Purpose and evidence boundary

This ledger records the evidence closure and promotion-readiness assessment for all 33 locked Primary Set A fields. It is documentation only; it neither amends the Stage 6A contract nor authorizes implementation, data access, or materialization.

Evidence sources already in the approved project record:

1. PHMSA F 7100.2 Rev. 9/2023, 22-page annotated form PDF (Owner-supplied; previously identity-checked at 613,271 bytes, SHA-256 7b44a4b598da94946f414d04398665c6af29c107273b43fe3bd609b9f666a9a7). This is a form, not a tabular export dictionary.
2. Sampled form revisions 2011, 2014, 2020, 2022, and Rev. 9/2023, as recorded in Stage 5/6A. These snapshots are not a complete revision census and do not establish deployment/effective dates.
3. Stage 3 aggregate-only Train serialization audit, IYEAR 2010–2017, 985 rows, restricted to the 33 Primary Set A values. It provides exact observed tokens and aggregate counts, not row-level relationships, exhaustive vocabularies, or year-by-year token applicability.
4. USPS Publication 28 Appendix B, https://pe.usps.com/text/pub28/pub28apb.htm, snapshot recorded 2026-11-29. This is a postal jurisdiction reference, not a PHMSA historical export dictionary.

No new public export schema or controlled export example was established from the approved documentary record for this pass. No incident TXT, raw PHMSA archive, Layer 1 data output, or untracked ZIP was accessed. Form choices are not automatically export tokens. Train observations are not exhaustive.

Evidence classes used: (a) Train-observed raw export token; (b) form choice only; (c) documentary form structure/semantics; (d) Owner-approved lexical/reference policy; (e) unresolved mapping/serialization. These classes must not be conflated.

## 2. Current readiness and promotion rule

| Readiness | Count | Status |
|---|---:|---|
| READY_FOR_IMPLEMENTATION | 0 | No field qualifies yet |
| DESIGN_CANDIDATE | 29 | Candidate rule, but evidence/dependency remains |
| BLOCKED | 4 | Semantic rule cannot safely be specified |
| EXCLUDED | 0 | No field excluded by Owner |

Production-ready validators remain **0/33**. Passing synthetic tests is not evidence of domain validity.

A field may be proposed for READY_FOR_IMPLEMENTATION only after its raw serialization and provenance are supported; form-only choices are separated from exported tokens; historical applicability is evidenced or explicitly bounded as a non-temporal union rule; missingness/raw-preservation behavior is unambiguous; dependencies are resolved or explicitly accepted; the implementation interface is adequate; Reviewer #2 completes read-only review; and the Owner explicitly accepts the field-specific promotion. No promotion is made by this ledger.

## 3. Workstream A — Tier 3 blockers

### 3.1 Evidence findings

| Field | Documentary/Train evidence | Unresolved fact | Disposition |
|---|---|---|---|
| CROSSING_100_FEET | Stage 3: 985/985 Train values blank. Sampled form history: absent in 2014, present in 2020+ forms. | Exact export tokens/encoding, blank meaning, effective revision, and applicability. All-blank Train data does not prove universal blank or N/A. | BLOCKED |
| RAILROAD_TYPE | Form says “select all that apply”; Train observed CASED once. | Multi-select delimiter, escaping, order, duplicates, single/multiple selection representation, and empty selection. | BLOCKED |
| ROAD_TYPE | Form says “select all that apply”; Train observed CASED, UNCASED, BORED/DRILLED. | Multi-select serialization, delimiter/escaping, order, duplicates, and empty selection. Slash in BORED/DRILLED is part of an observed token, not delimiter evidence. | BLOCKED |
| OFF_ACCIDENT_ORIGIN | Train aggregate strings: IN STATE WATERS and ON THE OUTER CONTINENTAL SHELF (OCS). Form B13 origin choices are visible, but exact annotated overlay for this export column was absent. | Exact question-to-column mapping and revision-specific mapping. Contextual similarity or aggregate count equality is insufficient. | BLOCKED |

The existing record contains no authoritative field-level export dictionary, controlled serialized example, or versioned technical specification that resolves these facts. A form choice list alone is not adequate. Row-level observations, even if separately authorized later, would not alone establish a general multi-select grammar or historical mapping.

### 3.2 Concrete policy options for Owner decision

**Option A — retain absolute block (safest; no contract change):** keep all four fields BLOCKED; preserve raw cells; no semantic pass-through; strict MDM remains prohibited until authoritative evidence resolves all four.

**Option B — separate UNRESOLVED_TIER3 audit disposition (proposal only):** introduce a distinct field-level audit/eligibility disposition named UNRESOLVED_TIER3, subject to Reviewer #2 and Owner approval. This is **not** a fifth missingness state and must not be inserted into classify_missingness(). It would mean: raw value is preserved unchanged; no OBSERVED_VALID claim is made; no blank-to-NO or structural-N/A inference is made; semantic validation is withheld; strict MDM remains blocked. The disposition would live in a separately specified governance/audit channel, not replace the four existing missingness states.

**Decision requested:** Owner to select Option A or B. Option B requires explicit confirmation that a separate disposition can coexist with the four-state contract without weakening the strict-MDM gate. Neither option authorizes real-data access or materialization in Stage 6B-2A.

## 4. Workstream B — 29-field evidence/promotion ledger

Train tokens below are exact serialized observations from the Stage 3 aggregate-only audit. Literal outer quote characters on comma-containing values are retained under QUOTE_NONE. “Form-only” choices are not confirmed export tokens.

| # | Field | Evidence provenance and distinction | Historical/dependency issue; promotion criterion |
|---:|---|---|---|
| 1 | COMMODITY_RELEASED_TYPE | Train: NATURAL GAS, OTHER GAS, HYDROGEN GAS, LANDFILL GAS. Propane/Synthetic are form-only. | Landfill absent sampled 2011, present 2014+ forms; no export effective dates. Remain DESIGN_CANDIDATE pending versioned export evidence. |
| 2 | ON_OFF_SHORE | Train: ONSHORE, OFFSHORE. | Earlier explicit choice vs Rev.9/2023 auto-population from A14; no derivation inferred. Remain candidate. |
| 3 | ONSHORE_STATE_ABBREVIATION | USPS 56-code reference selected; Train had 42 distinct uppercase two-letter values. | USPS is not PHMSA historical applicability. Remain candidate pending acceptance of bounded reference scope/limitation. |
| 4 | FEDERAL | Train: YES, NO; form Yes/No. | Historical export continuity beyond Train unknown. Remain candidate pending crosswalk or Owner-approved bounded union rule. |
| 5 | LOCATION_TYPE | Train: OPERATOR-CONTROLLED PROPERTY; PIPELINE RIGHT-OF-WAY. | Form/export identity and historical compatibility not fully established. Remain candidate. |
| 6 | CROSSING | Train: YES, NO; form Yes/No. | Historical export continuity beyond Train unknown. Remain candidate. |
| 7 | BRIDGE_CROSSING_IND | Train nonblank token YES only. | Checkbox blank semantics unresolved; blank is not NO. Remain candidate pending authoritative checkbox export semantics. |
| 8 | BRIDGE_TYPE | Train: UNCASED; CASED is form-only. | CASED not confirmed export token. Remain candidate pending serialized evidence. |
| 9 | RAILROAD_CROSSING_IND | Train nonblank token YES only. | Blank is not NO; checkbox export semantics unresolved. Remain candidate. |
| 10 | ROAD_CROSSING_IND | Train nonblank token YES only. | Blank is not NO; checkbox export semantics unresolved. Remain candidate. |
| 11 | WATER_CROSSING_IND | Train nonblank token YES only. | Blank is not NO; checkbox export semantics unresolved. Remain candidate. |
| 12 | WATER_TYPE | Train: UNCASED; CASED is form-only. | CASED not confirmed export token. Remain candidate pending serialized evidence. |
| 13 | WATER_DEPTH | Train numeric strings and literal UNKNOWN; Owner-approved ASCII numeric grammar and UNKNOWN exception only here. | No bounds/precision; historical UNKNOWN mapping and physical domain unresolved. Remain candidate. |
| 14 | WATER_SUBTYPE | Train: three literal-quoted comma labels and SHORELINE/BANK/MARSH CROSSING. | Marsh appears in sampled 2022+ forms; no effective date. Remain candidate pending historical export crosswalk. |
| 15 | OFF_WATER_DEPTH | Train unsigned numeric strings; Owner-approved ASCII integer/decimal grammar. | Train extrema descriptive only; units/domain/precision unresolved. Remain candidate. |
| 16 | OFFSHORE_STATE_ABBREVIATION | USPS 56-code reference; Train observed AL, LA, TX. | Reference does not establish historical PHMSA applicability. Remain candidate. |
| 17 | OFFSHORE_COUNTY_NAME | Train 21 nonblank values / 14 strings; free text. Owner predicate: isinstance(value,str) and bool(value.strip()) and all(ch.isprintable() for ch in value). | No county vocabulary, normalization, or geographic inference. Predicate is specified, but historical text compatibility remains unverified. Remain candidate. |
| 18 | OCS_TYPE | Train: OCS-GULF OF MEXICO. Later “Gulf of America” is form wording only. | No export effective date or proof later form choice is serialized. Remain candidate. |
| 19 | OFF_AREA_ACCIDENT_TYPE | Train: three literal-quoted comma labels, PLATFORM, SPLASH ZONE OF RISER. | Form-only options and historical export compatibility unresolved. Remain candidate. |
| 20 | PIPE_FACILITY_TYPE | Train: INTERSTATE, INTRASTATE. | Historical export continuity beyond Train unknown. Remain candidate. |
| 21 | SYSTEM_PART_INVOLVED | Train: five literal-quoted comma labels and two unquoted labels. | Question moved from older C2 to later A14; export continuity unverified. Remain candidate. |
| 22 | CLASS_LOCATION_TYPE | Train: CLASS 1 LOCATION through CLASS 4 LOCATION. | Preserve exact phrase; historical continuity beyond Train unknown. Remain candidate. |
| 23 | COULD_BE_HCA | Train: YES, NO; form describes incident-time condition. | Incident-time semantics do not prove pre-event availability. Remain candidate; prediction-time evidence required before use as pre-event feature. |
| 24 | DETERMINATION_METHOD | Train: METHOD1, METHOD2. | Form wording changed; aggregate counts do not prove row-level relation to COULD_BE_HCA. Remain candidate. |
| 25 | PIR_RADIUS | Train numeric strings; Owner-approved ASCII numeric grammar. NOT_FLAMMABLE_IND is separate/out of set. | No bounds/precision; no Not-Flammable sentinel; business semantics unresolved. Remain candidate. |
| 26 | MOP_PSIG | Train numeric strings including zero; Owner-approved ASCII numeric grammar. | No bounds/precision; asset-specification assumption does not prove prediction-time availability. Remain candidate. |
| 27 | PRESSURE_RESTRICTION_IND | Train: YES, NO. | Historical export continuity beyond Train unknown. Remain candidate. |
| 28 | PIPELINE_FUNCTION | Train: OFFSHORE GATHERING; TRANSMISSION IN STORAGE FIELD; TRANSMISSION LINE OF DISTRIBUTION SYSTEM; TRANSMISSION SYSTEM; TYPE A GATHERING; TYPE B GATHERING. TYPE C appears in sampled 2022+ forms only. | No Type C export effective date; do not reject solely due Train absence or accept solely from form. Remain candidate. |
| 29 | SCADA_IN_PLACE_IND | Train: YES, NO. | Question number changed; historical export continuity and prediction-time availability unresolved. Remain candidate. |

The table is grouped by candidate set for readability; authoritative field order is unchanged and remains the exact 33-field order in the Stage 6A contract/registry. Tier 3 fields are separately itemized in Workstream A.

### 4.1 Promotion evidence checklist

- **T1 exact-token fields:** exact export token evidence, raw quote preservation, form-only exclusion, source/revision provenance, and explicit choice between a bounded non-temporal union and a temporally conditioned domain.
- **Checkbox fields:** exported checked/unchecked representation and blank semantics; never infer NO.
- **Numeric fields:** Owner-approved lexical syntax exists; units, bounds, precision, historical meaning, and prediction-time availability are separate evidence questions.
- **USPS fields:** reference and 56-code scope are specified; historical PHMSA applicability is not established.
- **Free text:** exact Owner predicate exists; retain cp1252 decoded string unchanged; no county/geographic validation.
- **All fields:** no effective dates inferred from sampled forms; no Train aggregate set called exhaustive.

### 4.2 Stage 6B-2B tasks for the three Reviewer #2 notes

1. **PYTHONPATH=src portability:** make the test module establish the repository src import path itself (or use another standard-library-only repository-supported arrangement); add/run a documented repository-root invocation without setting PYTHONPATH. Avoid production package-layout changes unless separately required and authorized.
2. **form_only metadata symmetry:** add explicit non-accepted form-only metadata for PIPELINE_FUNCTION, OCS_TYPE, and OFF_AREA_ACCIDENT_TYPE. Type C Gathering and later OCS wording must remain unaccepted as export tokens solely on form evidence. Reconcile the complete documented form-choice inventory before implementation.
3. **Trailing-newline fullmatch tests:** add synthetic tests proving trailing LF and other whitespace are rejected by validators under the locked lexical contract. Source review indicates fullmatch is used; this is coverage completion, not an assertion that the current code accepts trailing newline.

These are Stage 6B-2B scope requirements, not retrospective defects in the Stage 6B-1 PASS. They require a separate Owner authorization.

## 5. Workstream C — Temporal/interface assessment

The current Callable[[object], bool] interface receives only a value. It cannot inspect IYEAR, report type, form revision, or row metadata. Provenance metadata documents limitations but does not make the callable temporal.

A value-only callable is acceptable for a candidate lexical check or explicitly non-temporal exact-token recognition. It must not be described as historical validation. If a production rule must vary by year/revision/report context, Stage 6B-2B must design a row-context interface before implementing that rule. Do not invent effective dates or use closures around guessed dates.

| Field | Value-only candidate function? | Row-context requirement for temporal production rule |
|---|---|---|
| COMMODITY_RELEASED_TYPE | Yes, candidate only | Required if option applicability is revision-conditioned (Landfill; form-only Propane/Synthetic). |
| ON_OFF_SHORE | Yes, candidate only | Required if explicit-choice vs auto-population behavior is enforced. |
| ONSHORE_STATE_ABBREVIATION | Yes, reference check only | Required if historical jurisdiction/geographic applicability is enforced. |
| FEDERAL | Yes | Conditional; only if revision-specific domain is established. |
| LOCATION_TYPE | Yes | Conditional; if export mapping varies by revision. |
| CROSSING | Yes | Conditional; if revision-specific domain emerges. |
| BRIDGE_CROSSING_IND | Yes, YES-only candidate | Required if checkbox/export behavior varies by revision or row context. |
| BRIDGE_TYPE | Yes, candidate only | Required if CASED becomes a revision-conditioned export token. |
| RAILROAD_CROSSING_IND | Yes, YES-only candidate | Required if checkbox/export behavior varies by revision or row context. |
| RAILROAD_TYPE | No; blocked | Not assessable until serialization is resolved; then assess temporal applicability. |
| ROAD_CROSSING_IND | Yes, YES-only candidate | Required if checkbox/export behavior varies by revision or row context. |
| ROAD_TYPE | No; blocked | Not assessable until serialization is resolved; then assess temporal applicability. |
| WATER_CROSSING_IND | Yes, YES-only candidate | Required if checkbox/export behavior varies by revision or row context. |
| WATER_TYPE | Yes, candidate only | Required if CASED becomes a revision-conditioned export token. |
| WATER_DEPTH | Yes, lexical + exact UNKNOWN candidate | Conditional; required if UNKNOWN mapping or field meaning varies by revision. |
| WATER_SUBTYPE | Yes, candidate only | Required for Marsh or other revision-specific applicability. |
| CROSSING_100_FEET | No; blocked | Not assessable until field/export semantics are resolved. |
| OFF_WATER_DEPTH | Yes, lexical candidate | Conditional; required if units/meaning vary by revision. |
| OFF_ACCIDENT_ORIGIN | No; blocked | Not assessable until mapping is resolved. |
| OFFSHORE_STATE_ABBREVIATION | Yes, reference check only | Required if historical jurisdiction/geographic applicability is enforced. |
| OFFSHORE_COUNTY_NAME | Yes, printable-text candidate | Not needed for printability alone; required for any historical schema/encoding or geography-dependent rule. |
| OCS_TYPE | Yes, candidate only | Required if Gulf wording is enforced by revision. |
| OFF_AREA_ACCIDENT_TYPE | Yes, candidate only | Required if form choices/exported tokens vary by revision. |
| PIPE_FACILITY_TYPE | Yes | Conditional; if revision-specific domain emerges. |
| SYSTEM_PART_INVOLVED | Yes, candidate only | Required if question relocation changes exported domain. |
| CLASS_LOCATION_TYPE | Yes | Conditional; if revision-specific domain emerges. |
| COULD_BE_HCA | Yes, candidate only | Required for prediction-time availability/incident-date context. |
| DETERMINATION_METHOD | Yes, candidate only | Required if definition/applicability depends on revision or COULD_BE_HCA. |
| PIR_RADIUS | Yes, lexical candidate | Required if prediction-time availability or historical meaning is enforced. |
| MOP_PSIG | Yes, lexical candidate | Required if prediction-time availability or historical meaning is enforced. |
| PRESSURE_RESTRICTION_IND | Yes | Conditional; if revision-specific domain emerges. |
| PIPELINE_FUNCTION | Yes, candidate only | Required if Type C/other category applicability is revision-conditioned. |
| SCADA_IN_PLACE_IND | Yes, candidate only | Required if question relocation/export continuity or availability is enforced. |

**Conclusion:** retain the value-only interface only for narrowly defined candidate lexical checks and non-temporal token recognition. A production temporal rule requires row context. Tier 3 remains blocked independently of interface choice.

## 6. Cross-cutting safeguards

- Preserve raw strings exactly; literal QUOTE_NONE outer quotes are data.
- No trimming, quote stripping, Unicode normalization, case folding, punctuation repair, splitting, or numeric coercion.
- Preserve the existing four missingness states; checkbox blanks are not NO; WATER_DEPTH UNKNOWN is nonblank and field-specific.
- No new structural N/A is inferred.
- OFFSHORE_COUNTY_NAME predicate remains exactly as Owner-approved in Section 33; no change is proposed.
- Do not use REPORT_TYPE, target/target derivatives, narrative, post-event fields, model outputs, or aggregate coincidences to manufacture token applicability.
- No effective dates inferred from sampled forms; Train aggregates are not exhaustive.
- No Tier 3 permissive pass-through, Boolean validator, delimiter guess, or form-to-column guess.
- Strict real-data MDM remains blocked while any in-scope field remains BLOCKED; production-ready validators remain 0/33.

## 7. Reviewer #2 review and Stage 6B-2A exit criteria

Reviewer #2 is requested to assess: (1) Workstream A evidence and compatibility of the proposed UNRESOLVED_TIER3 sidecar with the four-state contract; (2) all 29 field-level provenance distinctions and promotion criteria; (3) completeness/conservatism of the temporal interface assessment; (4) exact bounded translation of the three Stage 6B-1 notes into Stage 6B-2B tasks; and (5) whether synthetic success is kept separate from domain evidence.

Stage 6B-2A closes only after Reviewer #2 read-only verdict, resolution of blocking findings, and explicit Owner acceptance. Stage 6B-2B requires a separate direct Owner authorization specifying exact files, field promotions, interface, tests, and exclusions.

## 8. Authorization boundary

Authorized: create this ledger and update the governance index only.

Not authorized or performed: edits to primary_set_a_validators.py, its tests, mdm_builder.py, the Stage 6A contract, or Stage 5 plan; any code readiness promotion; real PHMSA archive/TXT, Layer 1 data-output, or untracked ZIP access; real-data MDM materialization; preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training; changes to main, merge, manifests, symlinks, or other files.

G01 Overall and G04 Overall remain **UNRESOLVED**. Production-ready validators remain **0/33**. Real-data MDM and downstream ML remain **NOT AUTHORIZED / STOPPED**.

**Stage 6B-2A disposition:** documentary ledger prepared; submitted for Reviewer #2 read-only review. Owner decisions on the Tier 3 alternative and any later promotion remain pending.
