# TP-Cause Layer 3 — Operational Feature-Availability and Leakage Audit

**Revision:** MC6 / v1.0  
**Prediction time:** **initial incident notification, before investigation**  
**Feature view:** the existing 13 READY fields only, plus their deterministic *_IS_BLANK indicators  
**Status:** operational availability is a documented hypothesis requiring operational-system evidence; it is not established merely because a value appears in a later PHMSA report.

## 1. Estimand and operational boundary

The prediction is made at the time the operator first notifies the relevant authority of an incident, before investigation, root-cause determination, or post-event engineering assessment. The model may use only facts that were already present in an operator's asset/location/operating systems or were actually communicated in the initial notification by that time.

A PHMSA incident report is generally completed or supplemented after the event. A field's presence in the PHMSA export, even when its meaning describes a pre-existing asset, does **not** prove that the value was accessible at initial notification. The project currently has no timestamped operator-system extract or initial-notification snapshot proving field-by-field availability. Accordingly, the 13-feature experiment is a retrospective proxy study under the stated availability assumptions, not yet a validated live-notification model. No claim of operational deployability is supported until the availability evidence is collected.

Temporal stages used below:

- **Pre-event asset/location attribute:** conceptually exists before the incident (for example, regulatory class, jurisdiction, or registered operating limit); actual system extractability at notification remains to be demonstrated.
- **Initial-notification field / event-location descriptor:** potentially communicated at initial notification, but must be evidenced in the original notification payload and timestamp. None of the 13 READY fields is currently certified in this category.
- **Unverified / mixed:** form value may be supplied or corrected after the event, even though its semantic referent is pre-existing.

## 2. Field-by-field availability assessment

| READY field | Temporal availability stage | Operational availability justification | Known caveats / required evidence |
|---|---|---|---|
| MOP_PSIG | Pre-event asset/operating attribute | Maximum operating pressure should exist in the operator's controlled pipeline records before an incident. | PHMSA report value is not proof of notification-time retrieval; verify asset-segment join, effective date, unit, pressure restriction and historical corrections. |
| PIR_RADIUS | Pre-event engineering/asset attribute (assumption) | Potential Impact Radius can be derived from pre-existing pipe/operating specifications under the project's approved assumption. | This is an explicit availability assumption, not empirical proof. Reconcile the documented 2010 / 20110008 inconsistency; keep NOT_FLAMMABLE_IND excluded and never encode Not Flammable as a numeric radius. |
| OFF_WATER_DEPTH | Unverified incident-location environmental attribute | A water-depth value could be known from charts/surveys before an event at a fixed offshore location. | It may instead be estimated or entered during post-event reporting. Require a dated chart/survey or notification record; blank is not zero or not-applicable. |
| WATER_DEPTH | Unverified incident-location environmental attribute | At a known water crossing, depth may be available from pre-existing survey/geospatial records. | The reported depth may be estimated after the event. Preserve literal UNKNOWN separately from blank; do not infer a value from later investigation. |
| ONSHORE_STATE_ABBREVIATION | Pre-event geographic attribute | State jurisdiction is stable and can be resolved from the incident location using an approved location source. | Verify location precision and the onshore/offshore branch logic; no complete state-code validator is currently approved. |
| OFFSHORE_STATE_ABBREVIATION | Pre-event geographic attribute | State waters/jurisdiction can be resolved from a pre-existing geospatial boundary and incident location. | It may be blank outside state waters; blank semantics must remain as recorded, not be converted to a jurisdictional inference. Verify boundary dataset/version and location accuracy. |
| OFFSHORE_COUNTY_NAME | Pre-event geographic attribute | Nearest county/parish can be derived from a fixed location and authoritative geographic boundary data. | It is a free-text name in the form; spelling/variants occur. A later geocoding operation must not be represented as notification-time knowledge without a reproducible timestamped lookup. |
| FEDERAL | Pre-event land/jurisdiction attribute | Federal-land status is conceptually determined by land ownership/jurisdiction at the incident location. | Requires a dated boundary/land-status source and sufficiently precise location; PHMSA form entry may be completed after notification. |
| LOCATION_TYPE | Pre-event property/ROW relationship; notification availability unverified | Whether the location is operator-controlled property or pipeline right-of-way can be represented in operator GIS/land records. | The form classification may be assigned after the incident. Require evidence that the same classification was retrievable at notification; do not infer from narrative. |
| CROSSING | Pre-event spatial relationship / event-location descriptor | A crossing can be represented in asset GIS and mapped against roads, rail, water, or other crossing layers. | The PHMSA field records where the incident occurred; a post-event classification can differ from an asset registry. Require a notification-time GIS join and define the crossing layer/version. |
| PIPE_FACILITY_TYPE | Pre-event regulatory/asset classification | Interstate/intrastate facility classification should be held in regulatory/asset records before an incident. | Confirm effective-dated classification at the incident date. A report-time value alone does not establish historical notification availability. |
| CLASS_LOCATION_TYPE | Pre-event regulatory/asset classification (time-varying) | Pipeline class location is an operator compliance/engineering attribute that can exist before an event. | It can change with population/development and reassessment. Require the value effective on the incident date, not a later recalculation or current value. |
| PRESSURE_RESTRICTION_IND | Pre-event operating/asset status; semantics and timing unverified | A restriction indicator may be held in operating-control records before notification. | The current evidence does not establish its exact operational definition, effective interval, or whether the PHMSA value is assigned after the event. Obtain source-field and system-history evidence before calling it available. |

**Disposition:** the 13 fields remain the same approved experimental feature list. This audit does not certify that any field was actually present in the initial notification. Several fields have stable asset/location referents, but none is automatically notification-available; the operational extraction proof remains an open evidence item.

## 3. Missingness and categorical fallback behavior

For every READY field, the existing FIELD_IS_BLANK indicator is a deterministic function of the corresponding raw value being blank in the modeling extract. It is not a new independent observation.

- Numeric READY fields: a blank value is imputed using the Train-only median, standardized using Train-only mean/scale, and accompanied by its explicit *_IS_BLANK indicator. The literal UNKNOWN token in WATER_DEPTH is handled as a missing numeric value by the current encoder, while the blank indicator remains false for that nonblank token. This distinction must be preserved and explicitly described in the manuscript.
- Categorical READY fields: the vocabulary is learned from Train only. A value absent from that vocabulary and a blank value map to __UNSEEN_OR_BLANK__; the separate *_IS_BLANK indicator distinguishes blank from nonblank unseen categories. The fallback is a model-encoding bucket, not evidence that the value was known at notification and not a semantic imputation.
- No Validation, Test_1, Test_2, or Partial_2026 data may fit the encoder, imputation statistics, category vocabulary, or scaling.
- If the live notification system cannot supply a field, its blank indicator can only be used if the absence is observable at that exact prediction time. A later PHMSA blank is not a substitute for notification-time missingness.

## 4. Leakage exclusion confirmation

The Layer 3 implementation continues to read feature cell values from the exact 13 READY fields only. Other columns present in the 33-field Primary Set A artifact are schema-checked but are not copied into model records. The following Layer 1 decision classes remain excluded from every Layer 3 feature vector:

| Layer 1 decision class | Recorded count | Layer 3 disposition |
|---|---:|---|
| Candidate-only fields | 16 | Excluded; candidate status is not authorization for primary prediction. |
| Blocked fields | 4 | Excluded; blocked status is a hard prohibition. |
| Conditional fields | 10 | Excluded from the 13-field primary view until their separate gate/availability conditions and authorization are satisfied. |
| Forbidden / post-event / target-derived / administrative / identifier / free-text fields | As defined by the locked Layer 1 and Layer 2 hard-exclusion rules | Excluded without exception from this pre-investigation feature view. |

The documented conditional E7/E8 group consists of eight children (DIAMETER_CHANGE_IND, UNSUITABLE_MAINLINE_IND, TIGHT_MITERED_IND, OTHER_RESTRICTIONS_IND, OTHER_INSPECTION_IND, LOW_OP_PRESSURE_IND, LOW_FLOW_IND, OTHER_COMPLICATIONS_IND) and their two parent indicators (INTERNAL_INSPECTION_IND, OPERATION_COMPLICATIONS_IND). They remain out of the model. LENGTH_SEGMENT_ISOLATED is also documented as a separate conditional candidate and remains excluded; it is not silently promoted into READY.

The hard-exclusion contract also covers:
- CAUSE, CAUSE_DETAILS, ROOT_CAUSE_CATEGORY, ROOT_CAUSE_TYPE, and all target-derived proxies;
- all Part J fields (95 columns);
- all post-event Set C outcomes, consequences, injury/fatality/cost/release fields, investigation conclusions, post-incident tests, and response/detection outcomes;
- incident-stage Set B fields, including at-event pressure/status and initial detection/identification fields;
- report identifiers, supplemental identifiers, operator identifiers/contact details, report type, report dates and receipt dates;
- narratives, comments, free-text details, and any cause-bearing text;
- era-shift, unresolved-temporal, valve-type, and other fields excluded or pending under the locked Layer 1 decision;
- all prefix-based leakage families and explicit field-level exclusions specified upstream.

No candidate, blocked, conditional, forbidden, or post-event field is introduced by this revision. The diagnostics module imports the same READY_FIELDS contract from Layer 3 baseline; it does not redefine or widen the feature set.

## 5. Evidence required before an operational claim

1. Obtain a timestamped initial-notification payload or contemporaneous operator-system snapshot for a representative sample of incidents.
2. For each of the 13 fields, establish source system, asset/location join key, effective-time semantics, first-available timestamp, revision history, and missingness at notification.
3. Confirm that no value is sourced from investigation, final/supplemental report completion, post-event engineering, or retrospective correction.
4. Re-run the same temporal evaluation using only values demonstrably available at initial notification; report unavailable-at-notification rates separately from PHMSA form missingness.
5. Until these steps pass, describe results as retrospective temporal classification using fields selected under pre-event availability assumptions, not as a validated initial-notification decision-support system.
