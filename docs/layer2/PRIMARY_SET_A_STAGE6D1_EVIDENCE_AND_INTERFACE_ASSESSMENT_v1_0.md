# Stage 6D-1 — Primary Set A Evidence and Interface Assessment v1.0

**Status:** DOCUMENTATION / PUBLIC-EVIDENCE INVESTIGATION COMPLETE TO THE EXTENT OF SOURCES ACCESSIBLE WITHOUT INCIDENT-ARCHIVE ACCESS; OWNER DECISION REQUIRED  
**Prepared:** 2026-11-29  
**Branch baseline:** `feat/layer2-mdm-builder-v1`, authorized HEAD `f02bb0912d9c0e77fce3758e099159b8de1ea72a`  
**Locked main:** `534177f7f52895523743399eea30b40f403ad426` (unchanged; no merge)  
**Scope:** 16 `DESIGN_CANDIDATE` and 4 `BLOCKED` Primary Set A fields; no incident TXT, raw PHMSA ZIP, Layer 1 output, or untracked archive accessed.

## 1. Executive disposition

Stage 6D-1 examined PHMSA's publicly indexed F 7100.2 incident forms and instructions covering 2010–2025, the PHMSA incident-data landing page, and the federal data-catalog entry. The public form series provides useful **reporting-question semantics and evidence of revision changes**, but does not independently establish the exact raw serialized values in the downloadable incident export.

PHMSA's incident-data landing page states that each incident ZIP contains two files: a field/column-description file and a data file. The ZIP itself was not downloaded or opened because the Owner expressly prohibited access to the raw PHMSA archive. Consequently:

> **NO NEW PUBLIC EXPORT SCHEMA AVAILABLE** outside the prohibited incident ZIP was located in this investigation.

No separately published, versioned export schema, data dictionary, field-to-form mapping, or raw serialization specification was identified through the reviewed public PHMSA pages and indexed documents. This is a bounded search result, not proof that PHMSA has no such material internally or in a non-indexed location.

### 1.1 Readiness is unchanged

| Readiness | Count |
|---|---:|
| `READY_FOR_IMPLEMENTATION` | 13 |
| `DESIGN_CANDIDATE` | 16 |
| `BLOCKED` | 4 |
| `EXCLUDED` | 0 |

No field is promoted by this assessment. The production validator export remains fail-closed. Production-ready validators remain 13/33.

### 1.2 Main findings

1. Official F 7100.2 forms exist for multiple periods from 2010 through the current 9-2023 revision, and PHMSA identifies the portal implementation date for the 5-2022 and 9-2023 forms.
2. Form choices and conditional questions are not equivalent to confirmed export tokens or serialization.
3. Several fields have explicit historical form changes, including the addition of the 100-foot water-crossing question by the 4-2019 form series, the addition of Type C Gathering in the 3-2022 form, and the Gulf of Mexico/Gulf of America wording change between 3-2022 and 9-2023.
4. Railroad and road crossing types are explicitly multi-select on the forms. No reviewed public document specifies their export delimiter, escaping, ordering, duplicate handling, or empty-selection serialization.
5. The public 9-2023 form contains a B13 offshore origin question, but the previously reviewed annotated PDF did not contain a matching `OFF_ACCIDENT_ORIGIN` column overlay. The form-to-export mapping remains unconfirmed.
6. A validator returning only Boolean cannot represent the difference between a known invalid token and a token that is simply outside an incomplete observed set. A row-context interface also needs explicit source-form/export-schema provenance; `IYEAR` alone is not sufficient proof of the form revision used to submit or revise a report.

## 2. Evidence labels and interpretation rules

The following labels are used as evidence classifications, not as changes to the registry's closed readiness vocabulary:

- `EXPORT_SCHEMA_CONFIRMED`: an authoritative PHMSA export schema or mapping directly establishes a raw export field and its serialization. **No newly retrieved source met this standard.**
- `FORM_SEMANTICS_ONLY`: an official form or instruction establishes a question, choice, condition, or reporting instruction, but not the export serialization.
- `OBSERVED_TRAIN_ONLY`: previously recorded Stage 3 aggregate observations from 2010–2017. These remain non-exhaustive and were not re-run in this stage.
- `REVISION_DEPENDENCY_UNRESOLVED`: form choices, question structure, or implementation periods changed or may differ by reporting period; exact export applicability is not proven.
- `PHMSA_CLARIFICATION_PENDING`: an authoritative export mapping/serialization answer is still required.

A form checkbox, radio choice, field label, or page overlay must not be silently promoted to an export token. A blank form response must not be converted to `NO`, structural N/A, or any other missingness state without authoritative evidence. Literal raw strings, including quote characters in the PHMSA tab-delimited `QUOTE_NONE` source profile, remain unmodified.

## 3. Public source register

**Retrieval date for the web-opened public sources below: 2026-11-29.** All listed sources are official PHMSA pages or files hosted on PHMSA's official domain, except the federal Data.gov catalog record.

**Binary-integrity limitation:** the web research interface exposed the official PDF documents and their text/page content, but did not provide the PDF binary bytes in the execution environment. Direct binary download attempts failed. Therefore a true SHA-256 digest of each PDF could not be computed. The register records this explicitly rather than substituting a hash of extracted text or inventing a digest. The source URLs, official filenames, revision labels, page-reported sizes where available, and PHMSA page identities provide traceability. If binary SHA-256 is mandatory before evidence acceptance, the Owner can later retrieve these individual public PDFs (not the incident ZIP) and run `sha256sum`; this would be a separate verification step, not an archive access.

### 3.1 PHMSA landing and catalog pages

| ID | Public source / identity | URL | Revision / date information | SHA-256 |
|---|---|---|---|---|
| P01 | PHMSA, Distribution, Transmission & Gathering, LNG, and Liquid Accident and Incident Data | https://www.phmsa.dot.gov/data-and-statistics/pipeline/distribution-transmission-gathering-lng-and-liquid-accident-and-incident-data | Page states ZIP contains a field/column-description file plus data file; page last updated 2026-11-03 | Not computed — HTML page opened in web viewer |
| P02 | PHMSA, F 7100.2 Incident Report Form page | https://www.phmsa.dot.gov/forms/gas-transmission-gathering-and-ungs-incident-report-form-f-71002 | Lists form periods from 2010–2011 through 9-2023 and beyond; 5-2022 portal implementation 2022-05-17; 9-2023 portal implementation 2023-12-15 | Not computed — HTML page opened in web viewer |
| P03 | PHMSA, F 7100.2-1 Incident Report Instructions page | https://www.phmsa.dot.gov/forms/gas-transmission-gathering-and-ungs-incident-report-instructions-f-71002-1 | Lists corresponding historical instruction periods and 9-2023 and beyond | Not computed — HTML page opened in web viewer |
| P04 | Data.gov catalog, Gas Distribution, Gas Transmission & Gathering, LNG incidents and Hazardous Liquid Accident and Incident Data | https://catalog.data.gov/dataset/gas-distribution-gas-transmission-gathering-lng-incidents-and-hazardous-liquid-accident-an | Catalog metadata says dataset last updated 2026-09-17; points to PHMSA landing page and data.transportation.gov | Not computed — HTML page opened in web viewer |

### 3.2 Official incident form PDFs

| ID | PHMSA-hosted filename / file identity | URL | Revision / period stated by PHMSA | SHA-256 |
|---|---|---|---|---|
| F01 | `gtggincidentformphmsa-f-710022010-through-2011.pdf` | https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/docs/subdoc/3181/gtggincidentformphmsa-f-710022010-through-2011.pdf | Rev. 06-2011; PHMSA page describes 2010-01-01 through 2012-12 | Not computed — PDF bytes unavailable for local hashing |
| F02 | `gtggincidentformphmsa-f-71002revised-12-2012.pdf` | https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/docs/subdoc/3176/gtggincidentformphmsa-f-71002revised-12-2012.pdf | Rev. 12-2012; 2012-12 through 2014-10 | Not computed — PDF bytes unavailable for local hashing |
| F03 | `gtggincidentformphmsa-f-710022014-10-through-2019-04.pdf` | https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/docs/subdoc/4006/gtggincidentformphmsa-f-710022014-10-through-2019-04.pdf | Rev. 10-2014; 2014-10 through 2019-04 | Not computed — PDF bytes unavailable for local hashing |
| F04 | `GT_GG_Incident_Form_PHMSA F 7100.2_2019-04 through 2020-01_0.pdf` | https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/2021-05/GT_GG_Incident_Form_PHMSA%20F%207100.2_2019-04%20through%202020-01_0.pdf | Rev. 04-2019; 2019-04 through 2020-01 | Not computed — PDF bytes unavailable for local hashing |
| F05 | `GT_GG_Incident_Form_PHMSA F 7100 2_2020-01 thru 2022-05.pdf` | https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/2022-03/GT_GG_Incident_Form_PHMSA%20F%207100%202_2020-01%20thru%202022-05.pdf | Rev. 01-2020; 2020-01 through 2022-05 | Not computed — PDF bytes unavailable for local hashing |
| F06 | `Current_GT_GG_Incident_Form_PHMSA F 7100 2_5-2022 and Beyond.pdf` | https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/2022-03/Current_GT_GG_Incident_Form_PHMSA%20F%207100%202_5-2022%20and%20Beyond.pdf | Rev. 03-2022; PHMSA portal implementation 2022-05-17 | Not computed — PDF bytes unavailable for local hashing |
| F07 | `Current_GT_GG_UNGS_Incident_Form_PHMSA F 7100 2_9-2023 and Beyond.pdf` | https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/2026-01/Current_GT_GG_UNGS_Incident_Form_PHMSA%20F%207100%202_9-2023%20and%20Beyond.pdf | Rev. 09-2023; PHMSA portal implementation 2023-12-15; current beyond version listed on PHMSA page | Not computed — PDF bytes unavailable for local hashing |

### 3.3 Official incident instruction PDFs

| ID | PHMSA-hosted filename / file identity | URL | Revision / period stated by PHMSA | SHA-256 |
|---|---|---|---|---|
| I01 | `gtggincidentinstructionsphmsa-f-710022010-through-2011.pdf` | https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/docs/subdoc/3201/gtggincidentinstructionsphmsa-f-710022010-through-2011.pdf | Rev. 06-2011; 2010–2012 period | Not computed — PDF bytes unavailable for local hashing |
| I02 | `gtggincidentinstructionsphmsa-f-71002revised-12-2012.pdf` | https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/docs/subdoc/3196/gtggincidentinstructionsphmsa-f-71002revised-12-2012.pdf | Rev. 12-2012; 2012-12 through 2014-10 | Not computed — PDF bytes unavailable for local hashing |
| I03 | `gtggincidentinstructionsphmsa-f-710022014-10-through-2019-04.pdf` | https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/docs/subdoc/3966/gtggincidentinstructionsphmsa-f-710022014-10-through-2019-04.pdf | 2014-10 through 2019-04 | Not computed — PDF bytes unavailable for local hashing |
| I04 | `GT_GG_Incident_Instructions_PHMSA F 7100.2_2019-04 through 2020-01_0.pdf` | https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/2021-05/GT_GG_Incident_Instructions_PHMSA%20F%207100.2_2019-04%20through%202020-01_0.pdf | 2019-04 through 2020-01 | Not computed — PDF bytes unavailable for local hashing |
| I05 | `GT_GG_Incident_Instructions_PHMSA F 7100 2_2020-01 thru 2022-05.pdf` | https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/2022-03/GT_GG_Incident_Instructions_PHMSA%20F%207100%202_2020-01%20thru%202022-05.pdf | 2020-01 through 2022-05 | Not computed — PDF bytes unavailable for local hashing |
| I06 | `Current_GT_GG_Incident_Instructions_PHMSA F 7100 2_5-2022 and Beyond Editorial.pdf` | https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/2022-05/Current_GT_GG_Incident_Instructions_PHMSA%20F%207100%202_5-2022%20and%20Beyond%20Editorial.pdf | Rev. 05-2022 and beyond; portal implementation 2022-05-17 | Not computed — PDF bytes unavailable for local hashing |
| I07 | `Current_GT_GG_UNGS_Incident_Instructions_PHMSA F 7100 2_9-2023 and Beyond.pdf` | https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/2023-12/Current_GT_GG_UNGS_Incident_Instructions_PHMSA%20F%207100%202_9-2023%20and%20Beyond.pdf | Rev. 09-2023 and beyond | Not computed — PDF bytes unavailable for local hashing |

**Coverage limitation:** the PHMSA form page supplies a 2010–2011 file described as covering 2010 through 2012, followed by a 12-2012 revision. The investigation reviewed the publicly listed series and the PDFs returned by the official page. It did not infer that a portal implementation date equals an incident-year boundary or a data-export schema version.

## 4. Workstream A — 16 DESIGN_CANDIDATE fields

The field notes below distinguish form evidence from export evidence. Unless stated otherwise, the field has `FORM_SEMANTICS_ONLY` and historical Train observations remain `OBSERVED_TRAIN_ONLY`; no new `EXPORT_SCHEMA_CONFIRMED` finding is made.

| Field | Newly confirmed form-level evidence | Remaining gap / disposition |
|---|---|---|
| `COMMODITY_RELEASED_TYPE` | The 2011 form's gas-released question lists Natural Gas, Propane Gas, Synthetic Gas, Hydrogen Gas, and Other Gas with a name field. The 9-2023 form additionally lists Landfill Gas. | Revision-sensitive choice set; no raw export token mapping or serialization. Keep DESIGN_CANDIDATE; `FORM_SEMANTICS_ONLY`, `REVISION_DEPENDENCY_UNRESOLVED`, `PHMSA_CLARIFICATION_PENDING`. |
| `ON_OFF_SHORE` | The 2011 form asks whether incident origin was onshore. The 9-2023 form says B1 is auto-populated based on A14 (part of system involved). | The field may be derived from another answer in later form revisions; exact exported token and historical derivation are unconfirmed. Keep candidate; row/form-context dependency likely. |
| `BRIDGE_CROSSING_IND` | Forms ask a general crossing question (Yes/No), then list Bridge as one crossing type. | No independent bridge-specific form question or export mapping establishes how a bridge checkbox is serialized or blanked. Keep candidate; conditional relationship to the general crossing answer unresolved. |
| `RAILROAD_CROSSING_IND` | Forms list Railroad as a crossing type under the general crossing question. | Same gate/blank issue; exact export representation not established. Keep candidate. |
| `ROAD_CROSSING_IND` | Forms list Road as a crossing type under the general crossing question. | Same gate/blank issue; exact export representation not established. Keep candidate. |
| `WATER_CROSSING_IND` | Forms list Water as a crossing type under the general crossing question. | Same gate/blank issue; exact export representation not established. Keep candidate. |
| `WATER_SUBTYPE` | The form provides a single-choice water-crossing subtype list. The older 2011 form says “Shoreline/Bank crossing”; later forms say “Shoreline/Bank/Marsh crossing”; below-water options are also listed. | Wording/revision changes; no export token map. Preserve exact historical raw strings; do not normalize labels or infer export encoding. Keep candidate. |
| `OCS_TYPE` | The 3-2022 form lists OCS–Alaska, OCS–Atlantic, OCS–Gulf of Mexico, and OCS–Pacific. The 9-2023 form changes the Gulf choice to OCS–Gulf of America. | Direct form revision conflict; no export mapping or historical crosswalk. Keep candidate with `REVISION_DEPENDENCY_UNRESOLVED`. |
| `OFF_AREA_ACCIDENT_TYPE` | B14 is a single-choice offshore area question with shoreline/shore approach, below-water seabed conditions, splash zone, riser, and platform choices. | Form labels do not establish serialized values, quoting, or column mapping. Keep candidate; form semantics only. |
| `SYSTEM_PART_INVOLVED` | A14 is explicitly “select only one” and lists storage, onshore compressor/regulator-metering station, onshore pipeline, offshore platform, and offshore pipeline options. | The form labels are not confirmed as the exact exported tokens; later revisions/wording and quote-preserving serialization remain unverified. Keep candidate. |
| `COULD_BE_HCA` | D2 asks whether the incident occurred in an HCA (No/Yes). The Yes path requires D2a method selection. | Gate dependency and time-of-incident semantics; form alone does not establish row-level export mapping or blank rules. Keep candidate. |
| `DETERMINATION_METHOD` | D2a is conditionally completed when D2 is Yes. The 9-2023 form describes Method 1 (Class Location) and Method 2 (PIR). | Conditional availability depends on HCA response and form revision. A value-only predicate cannot validate the row-level gate. Keep candidate. |
| `PIPELINE_FUNCTION` | The 2011 form lists Transmission System, Transmission Line of Distribution System, Type A Gathering, Type B Gathering, and Storage Gathering. The 2014 form includes Offshore Gathering; the 2020 form uses Transmission in Storage Field and Offshore Gathering; the 3-2022/9-2023 forms add Type C Gathering. | Clear historical vocabulary changes; Train 2010–2017 does not cover later Type C. Need versioned export mapping and explicit temporal applicability. Keep candidate. |
| `SCADA_IN_PLACE_IND` | The 2011 form asks whether a SCADA-based system was in place (No/Yes); the 9-2023 form retains E10 No/Yes and conditional follow-up questions. | Form-level Yes/No does not prove exact export encoding or blank behavior across revisions; no evidence that follow-up fields should gate this indicator. Keep candidate. |
| `BRIDGE_TYPE` | Bridge crossing has a Cased/Uncased choice on the reviewed forms. | Stage 3 Train observed only UNCASED; CASED is form-only and not confirmed as an exported token. Boolean non-match is not proof of invalidity. Keep candidate. |
| `WATER_TYPE` | Water crossing has a Cased/Uncased choice on the reviewed forms. | Stage 3 Train observed only UNCASED; CASED is form-only and not confirmed as an exported token. Keep candidate. |

### 4.1 Workstream A disposition

- **No new export schema is confirmed for any of the 16 fields.**
- The form documents improve understanding of reporting semantics and revision changes, but cannot alone justify new accepted-token lists.
- Fields with conditional/gated reporting (`ON_OFF_SHORE`, crossing indicators, `COULD_BE_HCA`, `DETERMINATION_METHOD`) should not be treated as simple context-free enum fields until PHMSA confirms export behavior.
- `PIPELINE_FUNCTION`, `COMMODITY_RELEASED_TYPE`, `WATER_SUBTYPE`, and `OCS_TYPE` have demonstrated form-version changes and need temporal provenance or a deliberately conservative non-temporal policy.
- `BRIDGE_TYPE` and `WATER_TYPE` remain candidates; do not promote CASED merely because it appears on the form.
- All existing exact-token and missingness behavior remains unchanged.

## 5. Workstream B — Four BLOCKED Tier 3 fields

| Field | Public form evidence newly checked | Why it remains BLOCKED | Exact evidence needed |
|---|---|---|---|
| `CROSSING_100_FEET` | The question “Is this water crossing 100 feet or more in length from high water mark to high water mark?” appears in the 4-2019, 1-2020, 3-2022, and 9-2023 forms. It was not found in the 12-2012 or 10-2014 form PDFs. | Form-level Yes/No and an apparent revision introduction do not establish the export column name, raw tokens, blank behavior, or applicable export/report revision. Stage 3 Train values were all blank, which is not evidence that the field is invalid or absent from later reporting. | Versioned PHMSA export dictionary or written PHMSA clarification: exact column mapping, token serialization, blank/conditional semantics, effective period, and whether a value is expected only for water crossings. |
| `RAILROAD_TYPE` | Railroad crossing offers Cased, Uncased, and Bored/drilled and is explicitly “select all that apply.” | Multi-select serialization is unspecified. A simple exact-token validator cannot safely parse combinations. | PHMSA export definition of delimiter, escaping, ordering, duplicate handling, empty selection, and whether “Bored/drilled” is one atomic choice. |
| `ROAD_TYPE` | Road crossing offers Cased, Uncased, and Bored/drilled and is explicitly “select all that apply.” | Same unresolved multi-select representation. A slash in a displayed choice is not evidence of a serialization delimiter. | Same complete serialization specification; specifically confirm whether BORED/DRILLED is one atomic option and how combinations are encoded. |
| `OFF_ACCIDENT_ORIGIN` | B13 “Origin of Incident” is visible in the reviewed forms. The 9-2023 form lists In State waters and OCS regions, including Gulf of America. | The earlier annotated F 7100.2 PDF reviewed for the project did not contain a matching `OFF_ACCIDENT_ORIGIN` column overlay. The exact column-to-question mapping and serialized values remain unproven. | Corrected official annotated form with the exact overlay, official export dictionary mapping, or written PHMSA field-to-question/export clarification, including revision applicability and tokens. |

### 5.1 Blocker resolution paths

For each blocked field, pursue in this order:

1. Search for a separately published official export dictionary/schema or a PHMSA technical note.
2. If not publicly available, request a written answer from PHMSA Pipeline Data/Statistics or the Office of Pipeline Safety. The Data.gov catalog identifies the PHMSA Data Team contact as `PHMSAPHPDataandStatistics@dot.gov`; the PHMSA incident page also lists `phmsa.pipelinesafety@dot.gov`.
3. If PHMSA cannot provide a definitive export answer, keep the field BLOCKED and present a separate Owner governance/interface decision. Do not silently substitute a guessed encoding.

The four blocked fields must remain `BLOCKED` with `validator=None` until the evidence or a separately approved alternative contract resolves their treatment.

## 6. Workstream C — Governance and interface decision paper

### 6.1 Current interfaces and constraints

The reviewed validator module defines:

```python
FieldValidatorSpec.validator: Callable[[object], bool] | None
```

The reviewed MDM builder currently exposes:

```python
classify_missingness(
    value: object,
    *,
    structural_not_applicable: bool = False,
    validator: Callable[[object], bool] | None = None,
) -> str

build_from_rows(
    rows,
    *,
    source_columns,
    class_index_map,
    source_identity,
    structural_na_by_key=None,
    validators=None,
    reference_categories=None,
    strict_source_profile=False,
)

build_from_archive(
    archive_path,
    *,
    archive_spec,
    repository_root,
    class_index_map,
    delimiter=...,
    encoding=...,
    validators=None,
    reference_categories=None,
    strict_source_profile=True,
)
```

The current missingness classifier checks explicit structural N/A first, then blank (`None` or whitespace-only string) as `ELIGIBLE_BUT_BLANK`, then requires a validator for nonblank values; a Boolean false becomes `INVALID_OR_OUT_OF_DOMAIN`. It has no representation for “not known to be valid because the allowed domain is incomplete.” This distinction is critical: a non-exhaustive observed-token set must not turn every unseen value into a proven invalid value.

The existing four-state missingness model must remain intact. Missingness classification and domain-validation outcome should be separate dimensions. In particular:
- whitespace-only values retain the existing `ELIGIBLE_BUT_BLANK` precedence;
- no new structural N/A is inferred;
- a blank checkbox is not automatically NO;
- `WATER_DEPTH=UNKNOWN` remains a nonblank field-specific token, not a missingness state;
- raw source strings remain unchanged.

### 6.2 Option A — Keep candidates and blockers unchanged

**Contract impact**
- `primary_set_a_validators.py`: no signature or registry changes; keep `Callable[[object], bool]`, current readiness, and Tier 3 `validator=None`.
- `mdm_builder.py`: no signature or behavior changes.
- Four-state missingness: unchanged.

**Field disposition**
- Resolves none of the 16 candidates or four blockers.
- Preserves 13 READY / 16 DESIGN_CANDIDATE / 4 BLOCKED / 0 EXCLUDED.
- Production export remains fail-closed.

**Assessment:** Lowest risk and appropriate default while export evidence is absent. It does not solve the evidence gap, but prevents unsupported acceptance/rejection.

### 6.3 Option B — Provenance-tagged token union

This option has two materially different forms and must not blur them.

**B1: Metadata-only provenance, existing Boolean signature**
- Registry token metadata records raw token, source class, source document/revision, observed coverage, and whether the candidate rule accepts it.
- A candidate validator may compare exact raw strings against an explicitly approved union of tokens.
- Signature remains `Callable[[object], bool]`; `build_from_rows`, `build_from_archive`, and `classify_missingness` signatures need not change.
- However, provenance is not passed to the callable. It cannot enforce report-year/form-revision conditions.
- Any value outside the union returns False and is classified by the current builder as `INVALID_OR_OUT_OF_DOMAIN`, even when the union is known to be incomplete. This is not safe for a production domain validator unless the Owner explicitly accepts that limitation.

**B2: Provenance-aware, three-outcome validation**
- Introduce an explicit context object and tri-state result rather than treating an incomplete union as a closed domain. For example:

```python
@dataclass(frozen=True)
class ValidationContext:
    source_schema_id: str | None
    form_revision: str | None
    export_schema_revision: str | None
    incident_year: int | None

class ValidationOutcome(Enum):
    VALID = "VALID"
    INVALID = "INVALID"
    UNRESOLVED = "UNRESOLVED"

Validator = Callable[[object, ValidationContext], ValidationOutcome]
```

- Registry validator signature changes from `Callable[[object], bool]` to `Callable[[object, ValidationContext], ValidationOutcome]`.
- `classify_missingness` must not convert `UNRESOLVED` into `INVALID_OR_OUT_OF_DOMAIN`. Either add a separate validation-status output to the MDM row/schema or return a structured pair `(missingness_state, validation_outcome)`; do not add a fifth missingness state.
- `build_from_rows` and `build_from_archive` must supply the context and preserve the raw value. This requires an explicit builder contract amendment and tests, not merely metadata changes.

**Field disposition**
- B1 can support a bounded candidate rule only where the Owner consciously accepts a non-exhaustive union as a screening rule, not as a definitive validity domain. It does not resolve temporal applicability, conditional gates, or the four Tier 3 multi-select/mapping blockers.
- B2 can preserve unresolved outcomes, but it does not create missing PHMSA evidence. It may make a subset of the 16 candidates representable without false invalidity; each field still needs its own evidence-based policy. The four Tier 3 fields remain blocked until their raw representation/mapping is understood or opaque preservation is separately authorized.

**Assessment:** Do not use B1 as a production validator for non-exhaustive token domains. B2 is safer but is an interface/schema change and should be treated as a separate Stage 6D-2 design/authorization.

### 6.4 Option C — Row-context IYEAR/revision-aware validation

**Proposed validator contract**

```python
@dataclass(frozen=True)
class ValidationContext:
    incident_year: int | None
    report_received_date: date | None
    form_revision: str | None
    export_schema_revision: str | None
    source_schema_id: str | None

Validator = Callable[[object, ValidationContext], ValidationOutcome]
```

Use a structured outcome such as `VALID`, `INVALID`, and `UNRESOLVED`. If a field can be inapplicable under a documented condition, represent that applicability separately; do not overload missingness or use a false Boolean to mean “not applicable.”

**Exact interface impact**
- `primary_set_a_validators.py`: `FieldValidatorSpec.validator` changes to the context-aware callable type; add explicit metadata for required context dimensions and a versioned mapping from source schema/form revision to allowed raw tokens.
- `mdm_builder.py`: `build_from_rows` and `build_from_archive` must construct/pass context. The current `validators` mapping type changes. `classify_missingness` must either accept context and return structured validation status or be split into missingness classification followed by domain validation.
- `assign_partition(IYEAR)` can remain responsible only for temporal partition assignment; it must not be treated as a PHMSA form-revision resolver.
- `REPORT_RECEIVED_DATE` cannot be assumed to uniquely identify the form revision used for the initial, supplemental, or final report. The Owner's prior data observation says this date can reflect the initial 30-day receipt even on supplemental/final records. A form/export revision therefore requires explicit source provenance or an authoritative PHMSA mapping.
- Keep the existing four-state missingness classification unchanged as a separate stage.

**Fields potentially addressable**
- Potentially useful for `COMMODITY_RELEASED_TYPE`, `WATER_SUBTYPE`, `OCS_TYPE`, `PIPELINE_FUNCTION`, `ON_OFF_SHORE`, `COULD_BE_HCA`, and `DETERMINATION_METHOD`, where revision or conditional logic is relevant.
- Could represent the later introduction of `CROSSING_100_FEET`, but does not by itself establish the export field mapping or raw serialization.
- Does not resolve railroad/road multi-select parsing or `OFF_ACCIDENT_ORIGIN` mapping without authoritative evidence.
- `BRIDGE_TYPE` and `WATER_TYPE` still need a decision on whether CASED is an export token and how absence is represented.

**Assessment:** Technically expressive, but `IYEAR` alone is not enough. This option requires an explicit, source-backed form/export context. It is not a justified implementation until PHMSA revision applicability is documented and Owner authorizes the interface/builder amendment.

### 6.5 Tier 3 opaque-value preservation

**Concept**
- Preserve the exact raw nonblank source value in a designated unresolved/raw field without parsing, trimming, splitting, or normalizing it.
- Keep a separate validation status such as `UNRESOLVED`; never label it valid or invalid.
- Keep missingness classification separate and unchanged. Blank values continue through the existing four-state rules; raw nonblank strings remain nonblank.
- Do not interpret empty or absent values as a multi-select empty set without evidence.
- Do not infer structural N/A from a blank or from another field's value.

**Exact interface impact**
- `primary_set_a_validators.py`: Tier 3 entries remain `BLOCKED` and `validator=None`; optionally define a separate explicit `OpaqueRawValuePolicy`/metadata contract, not a Boolean validator and not a readiness promotion.
- `mdm_builder.py`: would need a separately authorized non-strict ingestion/preservation mode or a structured field-value envelope containing raw value, missingness state, and validation status. Current strict `classify_missingness` rejects nonblank values when validator is None, so passthrough requires an explicit contract change. The `build_from_rows`/`build_from_archive` APIs and serialized MDM schema would need an approved extension.
- The production export guard must remain fail-closed. Opaque preservation is not validation and cannot silently qualify a field as READY.

**Field disposition**
- Could preserve raw values for `RAILROAD_TYPE` and `ROAD_TYPE` without attempting to parse the unknown multi-select grammar.
- Could preserve `OFF_ACCIDENT_ORIGIN` values while the field-to-question mapping remains unknown.
- Could preserve `CROSSING_100_FEET` values while its export mapping and revision coverage remain unresolved.
- It resolves none of the semantic or serialization questions. All four fields remain BLOCKED unless Owner explicitly approves a separately governed opaque-data path; even then they are not validated production predictors.

**Assessment:** Useful as a lossless research-data preservation design, but not a route to strict MDM readiness. It needs a builder/schema amendment and separate authorization.

### 6.6 Comparative decision matrix

| Option | Validator signature | Builder signature/behavior | Four-state missingness | What it resolves | What remains unresolved |
|---|---|---|---|---|---|
| A — Keep as-is | No change | No change | Unchanged | Nothing new; preserves fail-closed controls | All 20 fields |
| B1 — Boolean token union | No change | No signature change | Unchanged, but unseen token becomes INVALID | Narrow exact-token candidate checks only | Incomplete-domain false negatives; temporal/gate rules; Tier 3 |
| B2 — Provenance + tri-state | Context-aware callable | Context/status plumbing required | Kept separate; add validation status dimension | Represents VALID/INVALID/UNRESOLVED without conflation | Does not supply missing PHMSA mappings; Tier 3 needs further evidence/policy |
| C — Row-context | Context-aware callable | Pass source/form/export context from row/source profile | Kept separate; add validation status dimension | Revision and conditional rules where authoritative mapping exists | Context provenance itself; multi-select serialization; missing field mapping |
| Tier 3 opaque preservation | No validator for blocked fields; separate policy | Explicit passthrough mode and MDM schema/API amendment | Unchanged; raw and status are separate | Lossless retention of unknown raw strings | Does not validate or unblock strict MDM |

## 7. Recommended Owner decision before Stage 6D-2

**Recommendation: adopt Option A as the current production posture; authorize a design-only Stage 6D-2 interface specification for B2/C plus an optional opaque Tier 3 preservation design. Do not promote additional fields yet.**

More specifically:

1. Keep all 16 candidates and four blockers at their current readiness.
2. Ask PHMSA Data Team / Pipeline Data and Statistics for the separate field/column-description file or an independently published export dictionary, plus revision history and exact serialization answers. Do not download the incident ZIP under the current restriction.
3. Send a concise four-field clarification request for `CROSSING_100_FEET`, `RAILROAD_TYPE`, `ROAD_TYPE`, and `OFF_ACCIDENT_ORIGIN`, with explicit questions listed in §5.
4. For the 16 candidates, request the export field mapping and reporting-revision history, prioritizing the fields with explicit form changes and conditional dependencies.
5. If PHMSA cannot provide complete mappings, choose B2/C only after defining source schema provenance. Do not assume `IYEAR` is the form revision. A tri-state result is required to distinguish unknown from invalid.
6. Consider opaque preservation for the four Tier 3 fields only as a separate, non-strict, lossless research-data pathway. Keep them BLOCKED and keep production export fail-closed.
7. Require a separate Owner authorization for any validator implementation, readiness promotion, builder amendment, or MDM integration.

## 8. Proposed PHMSA clarification request

**To:** PHMSAPHPDataandStatistics@dot.gov (Data.gov catalog-listed PHMSA Data Team contact); optionally copy phmsa.pipelinesafety@dot.gov.

**Subject:** Request for Gas Transmission & Gathering incident export data dictionary, field mappings, and historical serialization specifications (2010–present)

Request the following public technical documentation for the Gas Transmission & Gathering Incident Data export:

1. The field/column-description file currently packaged with the January 2010–present incident data ZIP, provided separately if possible so the incident data archive need not be accessed.
2. Versioned export schemas/data dictionaries and change logs covering 2010–present, including column names, data types, allowed values, and effective dates.
3. Exact mapping from F 7100.2 question identifiers to export column names, including B11/B13/B14, A6, A14, D2/D2a, E9, and E10.
4. `CROSSING_100_FEET`: export column name, serialization, blank/conditional semantics, and first effective reporting/form revision.
5. `RAILROAD_TYPE` and `ROAD_TYPE`: multi-select delimiter, escaping, ordering, duplicate handling, empty selection, and confirmation that BORED/DRILLED is one atomic choice.
6. `OFF_ACCIDENT_ORIGIN`: authoritative mapping of B13 to the exact export column and all historical token values.
7. Historical value/label changes for commodity released, on/offshore, water subtype, OCS type, offshore area type, system part, HCA determination method, pipeline function, and SCADA presence.
8. Whether the same export schema is used for original, supplemental, and final report records, and how source form revision can be identified for a row.
9. Whether any field is populated automatically or derived from another answer, and how that is represented in the export.

Ask PHMSA to identify any answer that is only a form-level instruction and not a guarantee of export serialization.

## 9. Stage 6D-1 conclusion and authorization boundary

**Disposition:** Public form/instruction evidence was expanded; no new public export schema was confirmed outside the prohibited ZIP. The investigation provides a field-specific evidence map and concrete interface decision choices, but does not justify additional field promotion.

- Readiness remains 13 READY / 16 DESIGN_CANDIDATE / 4 BLOCKED / 0 EXCLUDED.
- Production validator export remains fail-closed.
- No validator, test, builder, contract, plan, or promotion-ledger file was modified.
- No raw PHMSA incident archive, incident TXT, Layer 1 output, or untracked ZIP was accessed.
- No real-data MDM was materialized.
- No preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training was run or authorized.
- No merge or change to `main` occurred.
- **G01 Overall and G04 Overall remain UNRESOLVED.**
- Real-data MDM and downstream ML remain **NOT AUTHORIZED / STOPPED**.

Stage 6D-2, any validator promotion, row-context interface implementation, opaque Tier 3 preservation, builder amendment, and production integration all require separate Reviewer #2 read-only review and explicit Owner authorization.
