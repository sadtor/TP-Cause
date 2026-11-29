# TP-Cause — Stage 6D-2 Tri-State Validation, Row/Source Context & Tier 3 Opaque-Preservation Design Specification v1.0

**Status:** DESIGN SPECIFICATION COMPLETE — DESIGN ONLY — SUBMITTED FOR REVIEWER #2 READ-ONLY REVIEW AND OWNER DECISION  
**Prepared:** 2026-11-29  
**Authorized branch:** feat/layer2-mdm-builder-v1  
**Authorized base:** 546a45875fb5275120c4bc0955fd6bef3c721475  
**Locked main:** 534177f7f52895523743399eea30b40f403ad426 (unchanged; no merge)  
**Consolidation rule:** all Stage 6D-2 design deliverables are consolidated in this one specification; the only companion change is governance-index Section 45.  
**Scope:** provenance-aware tri-state domain-validation design, immutable row/source context, and optional non-production Tier 3 opaque-value preservation assessment for all 33 locked Primary Set A fields.

## 1. Purpose, authority, and decision status

Stage 6D-2 translates the Stage 6D-1 proposal into one consolidated, versioned design specification. It addresses a known limitation in the current Boolean validator boundary: a value absent from a non-exhaustive observed-token set cannot safely be classified as definitively invalid. It also specifies the minimum provenance context needed for revision-aware decisions and separately assesses lossless preservation of the four blocked Tier 3 raw values.

This document is normative as a design proposal for Reviewer #2 and Owner review only. It does not amend or supersede the Stage 6A validator contract, Stage 6B implementation, Stage 6C promotion ledger, Stage 6D-1 assessment, or current source interfaces. No interface is adopted for implementation by this document.

### 1.1 Inputs and design baseline

- Locked Primary Set A: exactly 33 fields in the order reproduced in Section 7.
- Current validator registry source baseline: blob 978a89f962f4065f3d46f97cb8b08e8bc63e9297.
- Current synthetic test source baseline: blob 46d77d500482b16612a363978148ad9b1042916f.
- Current MDM builder source baseline: blob cb5235350828df26f2ba866429cb9e936156467b.
- Stage 6A contract: docs/layer2/PRIMARY_SET_A_VALIDATOR_CONTRACT_v1_0.md, blob c71050d9d4bb252648bdc30ba987b5c9b35662eb.
- Stage 6D-1 assessment: docs/layer2/PRIMARY_SET_A_STAGE6D1_EVIDENCE_AND_INTERFACE_ASSESSMENT_v1_0.md, blob dbc4215d7167481fad1adb49af3ef524e40a263e.
- Stage 6D-1 governance closure: commit 546a45875fb5275120c4bc0955fd6bef3c721475; governance-index blob 61bc829f429502dc6fa0fb0b4c271b16b85e78f0.

The source identities above identify the design baseline only. They are not claims that the source files were modified or executed in Stage 6D-2.

### 1.2 Current readiness and production posture

| Readiness | Fields | Count |
|---|---|---:|
| READY_FOR_IMPLEMENTATION | MOP_PSIG, PIR_RADIUS, OFF_WATER_DEPTH, WATER_DEPTH, ONSHORE_STATE_ABBREVIATION, OFFSHORE_STATE_ABBREVIATION, OFFSHORE_COUNTY_NAME, FEDERAL, LOCATION_TYPE, CROSSING, PIPE_FACILITY_TYPE, CLASS_LOCATION_TYPE, PRESSURE_RESTRICTION_IND | 13 |
| DESIGN_CANDIDATE | All other non-blocked fields listed in Section 7 | 16 |
| BLOCKED | CROSSING_100_FEET, RAILROAD_TYPE, ROAD_TYPE, OFF_ACCIDENT_ORIGIN | 4 |
| EXCLUDED | None | 0 |

Option A remains the active production posture: no readiness changes, no Tier 3 bypass, and no new opaque-value pathway in production. Production-ready validators remain 13/33. The current export_production_validators() guard remains fail-closed because 20 fields are not READY.

Readiness is a governance/implementation-preparation label. It is not a per-row validation outcome, does not mean that a field value has been observed as valid, and does not establish historical PHMSA applicability or prediction-time feature eligibility.

## 2. Workstream A — Tri-state domain validation and provenance contract

### 2.1 Three outcomes, with narrowly scoped meanings

For a non-missing raw value submitted to a specified rule, the proposed domain-validation outcome is exactly one of:

| Outcome | Normative meaning |
|---|---|
| VALID | The unchanged raw value satisfies an applicable, sufficiently evidenced rule for the declared validation scope and the supplied context. The result must state whether the scope is lexical, reference-membership, or a context-conditioned export domain. |
| INVALID | The unchanged raw value demonstrably violates an applicable rule whose relevant domain/grammar is sufficiently established for the supplied context. Absence from a non-exhaustive Train-observed token set is never sufficient evidence for INVALID. |
| UNRESOLVED | Evidence, domain completeness, source context, revision applicability, conditional logic, or serialization is insufficient to determine validity. Unknown tokens and missing or conflicting context normally produce this outcome rather than INVALID. |

These outcomes describe domain validation only. They are not readiness states, missingness states, model labels, or predictions.

A VALID result must be scoped honestly. For example, satisfying the Owner-approved ASCII numeric grammar establishes lexical validity under that grammar; it does not establish physical plausibility, a numeric bound, prediction-time availability, or that the field is admissible as a pre-event predictor. USPS code membership establishes membership in the selected USPS reference, not historical PHMSA applicability for every incident year. Exact Train-token recognition establishes an observed token match, not that the candidate token set is exhaustive across all revisions.

### 2.2 When INVALID is permitted

INVALID is permitted only when all of the following hold:

1. The raw value is non-missing under the existing missingness-first boundary.
2. The selected rule is approved for the field and the relevant validation scope.
3. Required context is known to the level demanded by that rule.
4. Evidence establishes that the applicable grammar or domain is closed for that scope, or the value violates an explicitly approved lexical grammar that is independent of an unresolved PHMSA token vocabulary.
5. No unresolved revision, conditional-applicability, or source-mapping dependency could explain the value.

If any condition fails, return UNRESOLVED. A candidate list assembled from 2010–2017 aggregate observations is explicitly non-exhaustive and cannot support INVALID merely because a token is absent.

### 2.3 Proposed immutable result structure

The following is a conceptual contract, not executable code or an adopted API:

| Attribute | Required meaning |
|---|---|
| outcome | Exactly VALID, INVALID, or UNRESOLVED. |
| field_name | Exact locked Primary Set A field identifier. |
| raw_value | Exact decoded source cell string, unchanged; no trimming, quote stripping, splitting, case-folding, or normalization. If policy requires redaction in a diagnostic view, retain a separate lossless source reference rather than silently mutating the authoritative value. |
| validation_scope | Explicit scope such as LEXICAL_ONLY, REFERENCE_MEMBERSHIP, VERSIONED_TOKEN_DOMAIN, CONDITIONAL_APPLICABILITY, or OPAQUE_PRESERVATION. |
| rule_id and rule_version | Stable identifier and immutable version of the rule actually evaluated. |
| context_reference | Identifier/fingerprint for the immutable context snapshot used; absent only when the rule is explicitly context-independent. |
| evidence_references | One or more source/evidence identifiers supporting the rule and its applicability. |
| reason_code | One controlled reason code from Section 2.4. |
| diagnostic | Optional concise explanation; must not replace the machine-readable reason code or alter raw data. |

The result should be immutable. It must not include a silently normalized/canonicalized value. A result is auditable only if the rule version and evidence references can be resolved to a versioned registry/contract record.

### 2.4 Proposed reason-code vocabulary

The reason-code list is a closed design proposal for review. It is not a readiness vocabulary.

| Reason code | Outcome | Use |
|---|---|---|
| RULE_MATCH_LEXICAL | VALID | Raw value matches an approved lexical grammar exactly. |
| RULE_MATCH_REFERENCE | VALID | Raw value matches the cited reference within the stated scope. |
| RULE_MATCH_VERSIONED_TOKEN | VALID | Raw token is supported for the known source/revision context. |
| RULE_VIOLATION_LEXICAL | INVALID | Raw value violates an approved, context-independent lexical grammar. |
| RULE_VIOLATION_CLOSED_DOMAIN | INVALID | Raw value is outside a demonstrably closed, applicable domain. |
| CONTEXT_MISSING | UNRESOLVED | A required context dimension is unknown or absent. |
| CONTEXT_INFERRED_NOT_AUTHORIZED | UNRESOLVED | Context is only inferred and the rule requires authoritative context. |
| CONTEXT_CONFLICT | UNRESOLVED | Source metadata or provenance dimensions conflict. |
| REVISION_NOT_MAPPED | UNRESOLVED | No authoritative mapping from source/export/form revision to the rule is available. |
| DOMAIN_NON_EXHAUSTIVE | UNRESOLVED | Candidate domain is known to be incomplete or only observational. |
| TOKEN_NOT_IN_CANDIDATE_EVIDENCE | UNRESOLVED | Token is not in the currently documented candidate evidence; absence is not proof of invalidity. |
| FORM_CHOICE_NOT_EXPORT_CONFIRMED | UNRESOLVED | A form option exists but is not confirmed as an exported raw token. |
| CONDITIONAL_APPLICABILITY_UNKNOWN | UNRESOLVED | A conditional or derived field dependency cannot be evaluated from supported context. |
| SERIALIZATION_UNSPECIFIED | UNRESOLVED | Multi-select or other raw serialization is not authoritative. |
| FIELD_MAPPING_UNCONFIRMED | UNRESOLVED | Exact form-question-to-export-column mapping is not established. |
| FIELD_BLOCKED | UNRESOLVED | Field remains BLOCKED under current governance. |
| EVIDENCE_CONFLICT | UNRESOLVED | Sources disagree and the conflict is not authoritatively resolved. |
| RULE_NOT_APPLICABLE_OR_UNKNOWN | UNRESOLVED | Applicability cannot be established; do not convert this to structural N/A. |

Implementations must not add ad hoc reason strings. Any later change to this vocabulary requires versioned contract review.

### 2.5 Missingness precedence and separation

The Stage 6A four-state model remains exactly:

- OBSERVED_VALID
- STRUCTURAL_NOT_APPLICABLE
- ELIGIBLE_BUT_BLANK
- INVALID_OR_OUT_OF_DOMAIN

No fifth missingness state is introduced. No existing state is renamed or redefined by this specification.

The required processing order is:

1. Apply only already-authorized structural-not-applicable evidence using the existing explicit mechanism.
2. Apply the existing blank rule: None, empty string, and whitespace-only strings are classified as ELIGIBLE_BUT_BLANK under the current builder behavior.
3. Do not send values classified as STRUCTURAL_NOT_APPLICABLE or ELIGIBLE_BUT_BLANK to domain validation. No tri-state domain result is produced for these values; domain validation is not run.
4. For a non-missing value, run the applicable domain rule and produce exactly one of VALID, INVALID, or UNRESOLVED.

For compatibility, VALID may project to the existing OBSERVED_VALID state and INVALID may project to INVALID_OR_OUT_OF_DOMAIN. UNRESOLVED must not be projected to either state. In particular, it must not be coerced to INVALID_OR_OUT_OF_DOMAIN merely to satisfy the existing four-state output field, and must not be coerced to OBSERVED_VALID.

Therefore, a future implementation that persists UNRESOLVED must carry validation outcome as a separate status dimension and define an explicit representation for the absence of a final four-state projection while unresolved. The absence of that projection is not a fifth missingness state. Until a separately authorized downstream schema can represent this safely, strict MDM construction must stop or quarantine the affected record/field; it must not silently serialize a false four-state assignment.

The following Stage 6A requirements remain unchanged:

- ELIGIBLE_BUT_BLANK remains distinct from structural N/A and other existing states.
- Checkbox blanks are not converted to NO.
- Exact WATER_DEPTH=UNKNOWN is a nonblank field-specific literal, not blank, null, zero, structural N/A, or a generic sentinel.
- WATER_DEPTH=UNKNOWN may satisfy the lexical exception only; it does not mean the physical depth is known.
- Whitespace-only strings retain current blank precedence; nonblank strings containing whitespace are not trimmed before lexical validation.
- No new structural N/A condition may be inferred from another field, report type, or missing token.

### 2.6 Field-specific examples and safeguards

- An unobserved commodity token is UNRESOLVED unless authoritative, context-applicable evidence establishes a closed domain and proves the token invalid.
- CASED in BRIDGE_TYPE or WATER_TYPE is a form-only choice under the current evidence and therefore UNRESOLVED as an export-domain decision; it is not automatically VALID or INVALID.
- TYPE C GATHERING in PIPELINE_FUNCTION is present in later sampled forms but is not a Train-observed export token. Do not reject it solely because Train did not contain it.
- OCS-GULF OF MEXICO is a Train-observed token; later Gulf of America form wording is not automatically an exported token or an effective-date mapping.
- A checkbox raw token YES can match the observed candidate rule. A blank is classified first as ELIGIBLE_BUT_BLANK. An unobserved NO token for a checkbox field is not inferred from a blank; if encountered without authoritative evidence, it is UNRESOLVED rather than silently accepted or rejected.
- The four numeric fields retain the exact Owner-approved ASCII grammar: ^[0-9]+(?:\.[0-9]+)?$. Only WATER_DEPTH additionally recognizes exact uppercase UNKNOWN. No bounds, precision limits, scale limits, or numeric sentinels are invented.
- Literal outer quote characters retained by the QUOTE_NONE source profile remain part of raw tokens for comma-containing fields. Quote-stripped strings do not silently match.

## 3. Workstream B — Immutable row/source-context specification

### 3.1 Design objective

A field-domain rule may depend on the source export schema, PHMSA form revision, event period, report lifecycle, or other documentary applicability. The current value-only validator cannot see those dimensions. A context object must therefore be immutable, explicit, provenance-linked, and separate from model features.

The context is descriptive audit metadata. It must never be silently added to the predictive feature matrix. In particular, REPORT_TYPE, REPORT_RECEIVED_DATE, archive identifiers, row locators, form revision, and provenance identifiers are not Primary Set A predictors and must not be used to manufacture target or feature information.

### 3.2 Proposed context dimensions

| Dimension | Proposed content | Authority/limitation |
|---|---|---|
| event_year | IYEAR as an integer/string exactly parsed under the source profile, with source-column provenance. | Event year is not a form/export revision identifier. If absent, malformed, or ambiguous, mark UNKNOWN. |
| export_schema | Explicit export schema/release identifier and version, if published or supplied by authoritative source metadata. | Do not derive it from IYEAR or a filename guess. |
| form_revision | Exact PHMSA F 7100.2 revision/effective period only where an authoritative mapping ties the row/report to that revision. | A sampled form PDF or portal deployment date alone does not establish the revision used for a particular exported row. |
| report_lifecycle | REPORT_TYPE and original/supplemental/final lifecycle metadata only where the source contract establishes its meaning. | Context only; not a predictor and not a revision proxy. |
| report_received_date | REPORT_RECEIVED_DATE as raw source metadata, with parsing status and provenance. | Must not alone identify the form revision. It may reflect initial receipt timing for supplemental/final records. |
| source_artifact | Archive/member identity, exact member path, archive/member digests where independently established, parser profile/version, delimiter, encoding, and source release label. | Values must come from verified source identity records; do not invent missing hashes or release labels. |
| row_locator | Stable source-row ordinal and/or source-record key needed to reproduce the row within the exact source artifact. | A locator is audit metadata only. REPORT_NUMBER must not be used as a model feature. |
| provenance | Immutable identifier linking source artifact, row locator, field, raw value location, rule/evidence set, and context snapshot. | Provenance must support reproducibility without altering raw source cells. |

### 3.3 Known, inferred, and unknown context

Each context dimension must carry both a value (which may be absent) and an explicit knowledge status:

| Knowledge status | Meaning | Permitted use |
|---|---|---|
| KNOWN | Directly supplied by an authoritative source field, versioned source manifest, official export metadata, or documented mapping. | May satisfy a rule's context requirement if the cited evidence is applicable. |
| INFERRED | Derived from indirect evidence or a documented inference. The inference method and supporting evidence must be recorded. | Must not satisfy a rule requiring authoritative revision identity unless that rule explicitly permits the exact inference method. Default domain result is UNRESOLVED where inference is insufficient. |
| UNKNOWN | Not available, conflicting, malformed, or not reliably attributable. | Cannot satisfy a required context dimension. Result is UNRESOLVED if the rule needs it. |

An inferred value is not upgraded to KNOWN by repetition, convenience, or model judgment. A context dimension with conflicting evidence is UNKNOWN/CONFLICT for rule selection, with the conflict preserved in diagnostics.

### 3.4 Proposed immutable context envelope

Conceptual shape only; no Python class or API is implemented or authorized here:

| Component | Required attributes |
|---|---|
| Context identity | context_id; context_schema_version; deterministic context fingerprint. |
| Event context | event_year value and knowledge status; source column and parsing provenance. |
| Export context | export_schema_id/revision value and knowledge status; source/evidence reference. |
| Form context | form_revision and effective-period mapping value and knowledge status; authoritative evidence reference. |
| Report context | report_type/lifecycle value and knowledge status; source-column provenance; explicit indication when unavailable. |
| Receipt context | raw REPORT_RECEIVED_DATE, parsed value if valid, parse status, and source provenance; never used alone as revision resolver. |
| Artifact context | archive/member identifiers, exact member name, verified digest references if available, parser profile/version, delimiter and encoding. |
| Row context | stable row ordinal/source locator and source-column identity map. |
| Provenance context | provenance_id, evidence-set version, rule-registry version, and lineage references. |

The context is immutable after construction. Any correction creates a new context version/fingerprint and preserves the prior record. A validator must not mutate the context or fill unknown dimensions through hidden heuristics.

### 3.5 Explicit temporal/revision constraints

1. IYEAR identifies event year only. It does not by itself identify a PHMSA form revision, export schema, or portal implementation period.
2. REPORT_RECEIVED_DATE is a receipt-related field, not a unique revision key. It must not be used alone to assign a form revision.
3. REPORT_TYPE or a supplemental/final designation does not by itself establish the revision of the form originally used, the revision used for a later submission, or the export schema used to serialize the record.
4. Form publication and portal implementation dates do not automatically prove which revision generated each historical row.
5. A row may require distinct event-time, initial-report, supplemental/final, and export-release dimensions. If the required relationship is not documented, mark the relevant dimension UNKNOWN.
6. A field's form-level presence or wording does not prove that the identically named export column was populated, serialized in the same way, or available as a predictor at the chosen prediction time.
7. Do not backfill an effective period from sparse sampled forms. Do not use a model to infer source revision.
8. When a rule is revision-dependent and the revision cannot be authoritatively resolved, return UNRESOLVED.

### 3.6 Candidate validator interface and data flow

Current source boundary (descriptive, unchanged):

- FieldValidatorSpec.validator: Callable[[object], bool] | None.
- classify_missingness(value, structural_not_applicable, validator) currently returns one of the four Stage 6A states and applies structural-N/A and blank precedence before the Boolean validator.
- build_from_rows accepts source rows, source columns, class-index mapping, source identity, optional structural-NA mapping, validators, reference categories, and strict-source-profile setting.
- build_from_archive accepts archive path/specification, repository root, class-index mapping, delimiter/encoding, validators, reference categories, and strict-source-profile setting.

Proposed future conceptual flow:

1. Parse raw source cell without normalization and construct immutable source/row context from explicitly available metadata.
2. Apply the unchanged four-state missingness precedence: approved structural N/A first, then None/empty/whitespace-only blank.
3. If missingness resolves to STRUCTURAL_NOT_APPLICABLE or ELIGIBLE_BUT_BLANK, do not invoke a domain validator.
4. For non-missing values, select a versioned field rule using field identity and context. If rule applicability or required context is unresolved, produce UNRESOLVED.
5. Invoke a context-aware validator and receive a structured tri-state result.
6. Persist raw value, missingness state (where legitimately assigned), validation outcome, rule version, context reference, and evidence references as separate fields.
7. Apply a strict downstream gate: unresolved validation, blocked field, absent required context, or absent schema representation must not be coerced into a production-valid value.

Candidate signature alternatives for discussion, not adoption:

| Alternative | Concept | Assessment |
|---|---|---|
| A. Metadata-only token union with Boolean callable | Keep Callable[[object], bool] and attach provenance metadata to tokens. | Cannot pass row context; unknown token becomes False and the current builder maps False to INVALID_OR_OUT_OF_DOMAIN. Unsafe as a definitive validator for non-exhaustive domains. |
| B. Context-aware tri-state callable | Callable[[raw_value, immutable_context], ValidationResult]. | Expresses VALID/INVALID/UNRESOLVED and revision dependencies; requires coordinated registry, builder, result-schema, and tests amendment. Preferred design direction if later evidence and authorization support it. |
| C. Pre-resolved rule handle plus tri-state callable | Resolve a versioned rule from context before calling a narrower value validator; return a structured result with the resolved rule/context references. | May separate rule selection from raw lexical evaluation, but still requires explicit context resolution and tri-state result propagation. More components; compare in any implementation RFC. |

No signature, class, data structure, or builder behavior is adopted by Stage 6D-2. A later implementation proposal must choose one design, specify exact backward-compatibility behavior, and obtain separate Owner authorization.

### 3.7 Context must not become a predictive feature

The context envelope exists to select and audit validation rules, not to improve predictive performance. It must be stored outside the model feature matrix and excluded from feature selection, imputation, model fitting, SHAP, and target construction unless a future, separate methodology decision explicitly changes the feature-governance contract. No row/source context field may be smuggled into Primary Set A or used as a reporting-regime proxy.

## 4. Workstream C — Tier 3 opaque raw-value preservation assessment

### 4.1 Fields and unresolved evidence

| Field | Current blocker | Opaque preservation can do | Opaque preservation cannot do |
|---|---|---|---|
| CROSSING_100_FEET | Exact export mapping, serialized token/blank behavior, and historical applicability are not established; Train observations were all blank. | Retain exact nonblank raw cell and source provenance for later reconciliation. | Establish export mapping, Yes/No semantics, conditional applicability, or effective period. |
| RAILROAD_TYPE | Form is multi-select; delimiter, escaping, ordering, duplicates, and empty-selection serialization are unknown. | Retain exact raw serialized string without parsing. | Split choices, identify combinations, validate a token list, or infer empty selection. |
| ROAD_TYPE | Same multi-select serialization gap; BORED/DRILLED slash is not delimiter evidence. | Retain exact raw serialized string without parsing. | Treat slash/comma/semicolon/pipe/space as a delimiter or infer component choices. |
| OFF_ACCIDENT_ORIGIN | Exact annotated overlay and form-question-to-export-column mapping are unconfirmed. | Retain a raw value associated with its physical source column and provenance if the column identity is independently verified. | Assert that the column represents B13, map form choices to export tokens, or infer semantic meaning from aggregate counts. |

Opaque preservation is a storage policy, not a validator, parser, field-mapping decision, feature-readiness promotion, or evidence substitute.

### 4.2 Option A — Keep current production posture (active)

- Keep all four fields BLOCKED with validator=None.
- Do not introduce a new opaque pathway in the production builder or MDM schema.
- Preserve current strict export guard behavior; 20 fields remain not READY.
- Do not interpret nonblank values as valid or invalid where the serialization/mapping is unresolved.
- Keep the strict real-data MDM gate closed.

Option A has the smallest interface and semantic risk. It does not preserve new opaque data for downstream research, but it avoids silently changing the meaning or schema of the locked MDM.

### 4.3 Option B — Optional, non-production opaque preservation (assessed, not selected)

If separately approved later, Option B would be a distinct non-strict research/audit pathway. Minimum design controls:

1. Preserve exact decoded raw cell text and, where needed for byte-level reconstruction, a source-artifact/member/row/column locator sufficient to retrieve the original bytes. Do not claim a decoded string is byte-identical to source bytes unless encoding and decoding are losslessly verified.
2. Retain the physical source column identity and source schema context. For OFF_ACCIDENT_ORIGIN, do not attach a semantic B13 label unless the mapping is authoritative.
3. Attach field name, context/provenance reference, preservation-policy version, and explicit validation outcome UNRESOLVED with reason FIELD_BLOCKED or SERIALIZATION_UNSPECIFIED/FIELD_MAPPING_UNCONFIRMED.
4. Do not trim, normalize, case-fold, unquote, tokenize, split, sort, deduplicate, parse, or reinterpret the raw content.
5. Apply the existing missingness precedence before preservation. None, empty, whitespace-only, and already-authorized structural N/A remain governed by the existing four-state rules; no opaque record is created for a value classified as blank or structural N/A.
6. Do not use an opaque value as a validated predictor, train/test feature, model input, target, or basis for feature eligibility.
7. Keep opaque storage separate from the strict 33-field MDM output unless a separately approved schema version explicitly defines the envelope and downstream exclusion rules.
8. Preserve source access controls, retention limits, audit lineage, and data-minimization requirements. Opaque storage must not become an uncontrolled duplicate of the source archive.
9. Any future read/write pathway requires explicit Owner authorization, synthetic tests for exact preservation and failure behavior, independent review, and a separate production/non-production boundary.

Option B would preserve evidence for later reconciliation but increases schema complexity, storage duplication, lineage obligations, and the risk that downstream code mistakes opaque data for validated values. It resolves none of the four blockers and must not change readiness or strict export behavior.

### 4.4 Option A versus Option B decision matrix

| Dimension | Option A — active default | Option B — optional future non-production path |
|---|---|---|
| Field readiness | Four fields remain BLOCKED. | Four fields remain BLOCKED. |
| Semantic validation | None for blocked fields. | None; outcome remains UNRESOLVED. |
| Raw retention | No new retention path. | Exact raw string plus source locator/provenance, if separately authorized. |
| Parsing | None. | Explicitly prohibited. |
| Strict MDM | Remains blocked by readiness/export guard. | Remains blocked; opaque values cannot satisfy strict MDM requirements. |
| Schema/API impact | None. | New non-strict envelope or sidecar schema and builder pathway would be required. |
| Auditability | Existing source and audit records only. | Improved row/field traceability if lineage is complete. |
| Data integrity risk | Lowest change risk; no new copy. | Risk of truncation, normalization, encoding ambiguity, duplicate copies, or accidental coercion must be controlled. |
| Downstream risk | No new pathway to misuse. | Higher risk unless strict isolation and explicit exclusion are enforced. |
| Governance | Current policy; active. | Requires separate Owner decision and implementation authorization. |

**Recommendation:** retain Option A as the only active production posture. Keep Option B documented as an optional research/audit design branch only. Do not implement, activate, or infer Owner approval of Option B from this assessment.

## 5. Interface-impact matrix

All entries below are design impacts only. No source interface or behavior is changed.

| Component | Current contract | Potential Stage 6D-2 design impact | Stage 6D-2 disposition |
|---|---|---|---|
| primary_set_a_validators.py | Boolean Callable[[object], bool] or None; FieldValidatorSpec stores readiness, rule metadata, token evidence. | Add versioned rule applicability metadata, context requirements, structured tri-state result, reason codes, and immutable context-aware invocation. | No code change; no readiness promotion. |
| mdm_builder.py | classify_missingness applies structural N/A/blank precedence and Boolean validation; build_from_rows/build_from_archive accept validators but no immutable revision context. | Separate missingness pass from domain validation; pass immutable context; preserve raw values and structured result; stop/quarantine unresolved values if schema cannot represent them. | No code or signature change. |
| Missingness boundary | Four states: OBSERVED_VALID, STRUCTURAL_NOT_APPLICABLE, ELIGIBLE_BUT_BLANK, INVALID_OR_OUT_OF_DOMAIN. | Keep four-state vocabulary unchanged; add separate validation outcome for non-missing values; do not project UNRESOLVED into existing states. | No fifth missingness state; no current behavior change. |
| MDM/downstream schema | Current design does not establish a separate tri-state status dimension. | Would need validation_outcome, reason_code, rule_version, context/provenance references, and a safe unresolved representation; possibly a nullable/not-assigned legacy state during unresolved status. | No schema amendment; strict path remains blocked. |
| Source parser/IO Guard | Strict source parser preserves raw decoded cell strings under locked parser profile and IO Guard. | Context builder may reference verified artifact/member/parser identity; opaque preservation may require exact source locator/byte-retrieval policy. | No parser/IO Guard change or archive access. |
| Feature pipeline | Locked feature governance excludes identifiers, report metadata, post-event fields, and leakage proxies. | Context fields must remain validation metadata and be excluded from predictors unless separately approved. | No feature changes or ML execution. |

### 5.1 Required downstream invariant

For every non-missing field value, downstream handling must be able to distinguish:

- VALID under a stated rule and scope;
- INVALID under a stated, applicable, sufficiently complete rule;
- UNRESOLVED because the available evidence/context cannot decide.

No downstream component may collapse UNRESOLVED into VALID, INVALID, a missingness state, a structural N/A, a default category, or a model-ready value. If the current schema cannot carry that distinction, strict processing must stop or use a separately authorized quarantine representation.

## 6. Field applicability matrix — all 33 Primary Set A fields

This matrix is a design applicability map, not a field promotion. Readiness values remain those in the current registry. “Potential VALID basis” describes the narrowest rule evidence currently available; it does not claim complete PHMSA historical applicability. For non-exhaustive token candidates, an unmatched value remains UNRESOLVED unless a closed, applicable domain is later established.

| # | Field | Current readiness | Potential VALID basis / scope | Principal UNRESOLVED trigger |
|---:|---|---|---|---|
| 1 | COMMODITY_RELEASED_TYPE | DESIGN_CANDIDATE | Exact Train-observed raw token match only, with literal serialization preserved. | Non-exhaustive domain; form-only Propane/Synthetic; revision applicability. |
| 2 | ON_OFF_SHORE | DESIGN_CANDIDATE | Exact observed ONSHORE/OFFSHORE token recognition only. | Explicit-choice versus later auto-population mechanism; source/form revision. |
| 3 | ONSHORE_STATE_ABBREVIATION | READY_FOR_IMPLEMENTATION | Exact membership in the Owner-selected 56-code USPS jurisdiction reference. | Historical PHMSA geographic applicability or context-dependent restriction. |
| 4 | FEDERAL | READY_FOR_IMPLEMENTATION | Exact observed YES/NO token recognition. | Train domain is non-exhaustive; historical continuity and context not established. |
| 5 | LOCATION_TYPE | READY_FOR_IMPLEMENTATION | Exact observed raw-token recognition. | Train domain is non-exhaustive; historical continuity not established. |
| 6 | CROSSING | READY_FOR_IMPLEMENTATION | Exact observed YES/NO token recognition. | Train domain is non-exhaustive; historical continuity not established. |
| 7 | BRIDGE_CROSSING_IND | DESIGN_CANDIDATE | Exact observed YES token recognition; blank is handled before validation. | Checkbox semantics and any unseen nonblank token; blank is never NO. |
| 8 | BRIDGE_TYPE | DESIGN_CANDIDATE | Exact observed UNCASED token recognition. | CASED is form-only; export confirmation and historical applicability absent. |
| 9 | RAILROAD_CROSSING_IND | DESIGN_CANDIDATE | Exact observed YES token recognition; blank is handled before validation. | Checkbox semantics and any unseen nonblank token; blank is never NO. |
| 10 | RAILROAD_TYPE | BLOCKED | No semantic VALID basis; Option B could preserve raw text as opaque/UNRESOLVED only. | Multi-select serialization, escaping, ordering, duplicates, empty selection. |
| 11 | ROAD_CROSSING_IND | DESIGN_CANDIDATE | Exact observed YES token recognition; blank is handled before validation. | Checkbox semantics and any unseen nonblank token; blank is never NO. |
| 12 | ROAD_TYPE | BLOCKED | No semantic VALID basis; Option B could preserve raw text as opaque/UNRESOLVED only. | Multi-select serialization; slash is not delimiter evidence. |
| 13 | WATER_CROSSING_IND | DESIGN_CANDIDATE | Exact observed YES token recognition; blank is handled before validation. | Checkbox semantics and any unseen nonblank token; blank is never NO. |
| 14 | WATER_TYPE | DESIGN_CANDIDATE | Exact observed UNCASED token recognition. | CASED is form-only; export confirmation and historical applicability absent. |
| 15 | WATER_DEPTH | READY_FOR_IMPLEMENTATION | ASCII unsigned integer/decimal grammar; exact UNKNOWN exception only for this field. | Historical UNKNOWN mapping and any separate business/physical interpretation. |
| 16 | WATER_SUBTYPE | DESIGN_CANDIDATE | Exact Train-observed raw token match, retaining literal outer quotes. | Historical vocabulary/revision applicability; form choices are not export proof. |
| 17 | CROSSING_100_FEET | BLOCKED | No semantic VALID basis; Option B could preserve raw text as opaque/UNRESOLVED only. | Export mapping, serialization, conditional blank behavior, effective period. |
| 18 | OFF_WATER_DEPTH | READY_FOR_IMPLEMENTATION | ASCII unsigned integer/decimal lexical grammar only. | Business domain, physical plausibility, and prediction-time/feature eligibility. |
| 19 | OFF_ACCIDENT_ORIGIN | BLOCKED | No semantic VALID basis; opaque preservation only if physical column identity is independently established and separately authorized. | Form-question-to-export-column mapping and historical tokens. |
| 20 | OFFSHORE_STATE_ABBREVIATION | READY_FOR_IMPLEMENTATION | Exact membership in the Owner-selected 56-code USPS jurisdiction reference. | Historical PHMSA offshore/geographic applicability. |
| 21 | OFFSHORE_COUNTY_NAME | READY_FOR_IMPLEMENTATION | Owner-approved cp1252-decoded nonblank printable-text predicate; preserve raw value. | Historical text compatibility and semantic/geographic interpretation. |
| 22 | OCS_TYPE | DESIGN_CANDIDATE | Exact observed OCS-GULF OF MEXICO token recognition. | Gulf of America wording is later form evidence, not export token/effective-date proof. |
| 23 | OFF_AREA_ACCIDENT_TYPE | DESIGN_CANDIDATE | Exact Train-observed raw-token match with literal quotes retained. | Form-only options, revision applicability, and domain completeness. |
| 24 | PIPE_FACILITY_TYPE | READY_FOR_IMPLEMENTATION | Exact observed INTERSTATE/INTRASTATE token recognition. | Train domain non-exhaustive; historical continuity. |
| 25 | SYSTEM_PART_INVOLVED | DESIGN_CANDIDATE | Exact Train-observed raw-token match with literal quotes retained. | Question relocation and historical export continuity. |
| 26 | CLASS_LOCATION_TYPE | READY_FOR_IMPLEMENTATION | Exact observed CLASS 1/2/3/4 LOCATION token recognition. | Train domain non-exhaustive; historical continuity. |
| 27 | COULD_BE_HCA | DESIGN_CANDIDATE | Exact observed YES/NO token recognition only. | Incident-time versus prediction-time availability and row-level conditions. |
| 28 | DETERMINATION_METHOD | DESIGN_CANDIDATE | Exact observed METHOD1/METHOD2 token recognition only. | Historical wording and row-wise relationship to COULD_BE_HCA. |
| 29 | PIR_RADIUS | READY_FOR_IMPLEMENTATION | ASCII unsigned integer/decimal lexical grammar only. | Business bounds/precision are unspecified; Not-Flammable is not a token. |
| 30 | MOP_PSIG | READY_FOR_IMPLEMENTATION | ASCII unsigned integer/decimal lexical grammar only; zero is not a missing sentinel. | Prediction-time availability is not established by lexical validity. |
| 31 | PRESSURE_RESTRICTION_IND | READY_FOR_IMPLEMENTATION | Exact observed YES/NO token recognition. | Train domain non-exhaustive; historical continuity. |
| 32 | PIPELINE_FUNCTION | DESIGN_CANDIDATE | Exact Train-observed raw-token recognition. | TYPE C GATHERING is later form-only evidence; export token/effective period unresolved. |
| 33 | SCADA_IN_PLACE_IND | DESIGN_CANDIDATE | Exact observed YES/NO token recognition only. | Question-number and historical export continuity. |

### 6.1 Interpretation constraints for the matrix

- No field changes readiness in this specification. Counts remain 13 READY / 16 DESIGN_CANDIDATE / 4 BLOCKED / 0 EXCLUDED.
- READY_FOR_IMPLEMENTATION means a bounded validator rule is sufficiently specified for a separately authorized implementation. It does not mean the value is valid, the rule is historically applicable, or the field is approved for prediction-time use.
- A matching observed token may be recognized under a narrowly stated evidence scope. It must not be treated as a closed domain across all years/revisions.
- For a non-exhaustive candidate domain, an unmatched token is UNRESOLVED, not INVALID.
- Form-only choices remain distinct from exported raw tokens.
- The four BLOCKED fields remain UNRESOLVED for semantic validation. Opaque retention, if later approved, does not change this.
- Domain validity, feature eligibility, prediction-time availability, causal interpretation, and model suitability are separate decisions.

## 7. Edge-case and failure-mode register

| ID | Scenario | Required behavior | Prohibited behavior |
|---|---|---|---|
| E01 | None, empty string, or whitespace-only cell | Apply existing missingness precedence; classify as ELIGIBLE_BUT_BLANK; do not call domain validator. | Return VALID/INVALID or invent a token. |
| E02 | Explicitly approved structural N/A | Preserve STRUCTURAL_NOT_APPLICABLE under existing explicit mapping; do not call domain validator. | Infer N/A from blank, another field, or report type. |
| E03 | Checkbox field is blank | ELIGIBLE_BUT_BLANK. | Convert to NO or false. |
| E04 | WATER_DEPTH exact UNKNOWN | Treat as nonblank; lexical exception only; if applicable rule accepts it, VALID within that narrow scope. | Treat as null, zero, generic missing, or valid numeric depth. |
| E05 | UNKNOWN appears in another numeric field | Apply that field's numeric grammar; outcome INVALID only for the explicit lexical grammar, not as a generic sentinel. | Transfer WATER_DEPTH exception to another field. |
| E06 | Nonblank numeric value contains spaces, sign, exponent, comma, or non-ASCII digits | Apply exact ASCII grammar without trimming; INVALID under that approved lexical rule. | Normalize, coerce, strip, or silently repair. |
| E07 | Numeric value is syntactically valid but physically extreme | VALID only for lexical scope; business/physical plausibility remains outside the rule and may be UNRESOLVED. | Invent bounds from Train extrema. |
| E08 | Token absent from non-exhaustive Train candidate set | UNRESOLVED with DOMAIN_NON_EXHAUSTIVE or TOKEN_NOT_IN_CANDIDATE_EVIDENCE. | INVALID solely because it was not observed. |
| E09 | Form-only choice appears in raw data | UNRESOLVED with FORM_CHOICE_NOT_EXPORT_CONFIRMED unless independent export evidence resolves it. | Treat form choice as an export token. |
| E10 | Literal outer quotes occur in a QUOTE_NONE token | Preserve and compare exact raw decoded string, including quote characters. | Strip quotes or normalize punctuation. |
| E11 | IYEAR known but form/export revision unknown | Context remains insufficient for revision-dependent rule; UNRESOLVED. | Infer revision from event year. |
| E12 | REPORT_RECEIVED_DATE known | Retain as receipt metadata; use only if an authoritative rule explicitly supports it as one context dimension. | Treat it alone as unique form/export revision. |
| E13 | Original/supplemental/final record has ambiguous lifecycle provenance | Mark lifecycle/revision context unknown or conflicting; UNRESOLVED where required. | Assume supplemental/final date equals original form revision. |
| E14 | Export schema identifier absent | Context dimension UNKNOWN; revision-dependent rule returns UNRESOLVED. | Guess from filename, download date, or current portal version. |
| E15 | Two provenance sources disagree | Preserve both references and mark context/evidence conflict; UNRESOLVED. | Silently choose one source or overwrite prior context. |
| E16 | Form revision is inferred from sampled form dates | Mark INFERRED; do not use where authoritative context is required. | Upgrade inference to KNOWN. |
| E17 | CROSSING_100_FEET nonblank value appears | FIELD_BLOCKED / UNRESOLVED; optional opaque preservation only under separately approved Option B. | Assume Yes/No export mapping or historical applicability. |
| E18 | RAILROAD_TYPE or ROAD_TYPE contains commas, slash, semicolon, pipe, or spaces | Preserve exact raw string only if Option B is separately approved; UNRESOLVED. | Guess a delimiter or split components. |
| E19 | OFF_ACCIDENT_ORIGIN raw value resembles B13 form choice | FIELD_MAPPING_UNCONFIRMED / UNRESOLVED. | Assert mapping from lexical similarity or aggregate counts. |
| E20 | Opaque field is blank or whitespace-only | Apply existing missingness first; do not create an opaque record for blank. | Store blank as an empty multi-select set. |
| E21 | Opaque value reaches predictive feature pipeline | Reject/quarantine; it is not a validated predictor. | Treat preservation as readiness or feature approval. |
| E22 | UNRESOLVED reaches legacy four-state serializer | Stop or quarantine until a separately approved representation exists. | Coerce to OBSERVED_VALID, INVALID_OR_OUT_OF_DOMAIN, or STRUCTURAL_NOT_APPLICABLE. |
| E23 | Downstream code assumes every nonblank value is VALID | Enforce explicit tri-state gate and schema contract; fail closed. | Drop validation outcome or default missing outcome to VALID. |
| E24 | Context fields appear in model matrix | Exclude them under current feature governance. | Use report lifecycle, receipt date, revision, archive hash, or row locator as predictors/proxies. |
| E25 | Context correction is needed after validation | Create a new immutable context version/fingerprint and re-evaluate; retain lineage. | Mutate historical context in place. |
| E26 | Field readiness is READY_FOR_IMPLEMENTATION | Treat it only as permission to propose a separately authorized bounded implementation. | Equate readiness with all-row validity or production MDM approval. |
| E27 | Field readiness is DESIGN_CANDIDATE or BLOCKED | Keep unresolved cases explicit; do not relax production gate. | Count design candidates as implemented validators. |
| E28 | Validation rule or evidence changes | Issue a new rule/evidence-set version and retain old result provenance. | Overwrite rule version or reinterpret old results silently. |
| E29 | Source parser cannot establish exact raw representation | Fail closed or retain a locator to authoritative source bytes under an approved policy. | Claim lossless preservation from an unverified decode/re-encode cycle. |
| E30 | Required context is inferred, missing, or malformed | UNRESOLVED with explicit reason. | Substitute a guessed default or silently omit context requirement. |

## 8. Proposed acceptance criteria and review checklist

Reviewer #2 should assess the specification against the following criteria:

1. Exactly three domain outcomes are defined: VALID, INVALID, UNRESOLVED.
2. INVALID requires an applicable and sufficiently complete rule; non-exhaustive observed-token absence yields UNRESOLVED.
3. The four Stage 6A states remain unchanged and no fifth missingness state is introduced.
4. Missingness is evaluated first; blanks and structural N/A do not receive domain-validation outcomes.
5. UNRESOLVED is never coerced into a legacy four-state label or model-ready value.
6. WATER_DEPTH=UNKNOWN and checkbox blanks retain their exact prior treatment.
7. Context dimensions distinguish KNOWN, INFERRED, UNKNOWN and carry provenance.
8. Neither IYEAR nor REPORT_RECEIVED_DATE alone implies form revision.
9. Report lifecycle and export schema identity are not guessed.
10. Context is immutable, versioned, auditable, and excluded from predictive features.
11. The interface-impact matrix covers validator registry, MDM builder, missingness boundary, downstream schema, parser/provenance, and feature pipeline.
12. The field applicability matrix includes all 33 fields and makes no readiness promotion.
13. Tier 3 opaque preservation is separated from validation and strict MDM; Option A remains active.
14. No delimiter, field mapping, token, or effective date is invented.
15. The edge-case register covers missingness, unknown tokens, revision ambiguity, report lifecycle, raw fidelity, opaque handling, and downstream coercion.
16. The document remains consistent with the Stage 6A contract and Stage 6D-1 assessment.

## 9. Decision requests and future authorization boundary

### 9.1 Decisions requested from Reviewer #2 and Owner

1. Accept or request changes to the three-outcome semantics and the rule that UNRESOLVED cannot be projected into the existing four-state output.
2. Select a preferred future context-aware interface architecture (Alternative B or C in Section 3.6), or retain Option A until further evidence exists.
3. Confirm whether Option B opaque preservation should remain merely documented or be considered for a separately authorized non-production implementation.
4. Confirm the proposed reason-code vocabulary and context knowledge statuses.
5. Confirm that all 33 field applicability descriptions accurately preserve the current evidence and readiness boundaries.

### 9.2 Not authorized by Stage 6D-2

This specification authorizes no code, tests, archive access, data materialization, or analytical execution. In particular, it does not authorize:

- edits to primary_set_a_validators.py, tests/test_primary_set_a_validators.py, or mdm_builder.py;
- edits to Stage 5, Stage 6A, Stage 6B, Stage 6C, or Stage 6D-1 documents;
- any field promotion or readiness change;
- implementation of tri-state validation, context construction, or opaque preservation;
- access to the real PHMSA archive, incident TXT, Layer 1 data outputs, or any untracked ZIP archive;
- real-data MDM materialization;
- preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training;
- a merge, PR merge, or change to main.

G01 Overall and G04 Overall remain UNRESOLVED. Real-data MDM and downstream ML remain NOT AUTHORIZED / STOPPED.

## 10. Final Stage 6D-2 design disposition

Stage 6D-2 delivers one consolidated design specification plus one governance-index closure/recording update. No third file is part of this stage.

The proposed architecture distinguishes missingness from domain validation, defines tri-state outcomes and evidence requirements, specifies immutable row/source context, assesses optional Tier 3 opaque preservation, maps interface impacts, inventories all 33 fields, and records failure modes. It intentionally leaves interface selection and Option B adoption for Reviewer #2 and Owner decision.

**Unchanged governance posture:** 13 READY_FOR_IMPLEMENTATION / 16 DESIGN_CANDIDATE / 4 BLOCKED / 0 EXCLUDED; Option A active; production-ready validators 13/33; export_production_validators() fail-closed; G01 Overall and G04 Overall UNRESOLVED.
