# TP-Cause — Primary Set A Stage 6C-2 Bounded Promotion Ledger v1.0

**Status:** Stage 6C-2 implementation record; synthetic-only; submitted for Owner execution and Reviewer #2 read-only source audit  
**Authorized base:** fd6fc958fdde6a4c3be4da1003e775c291c96b51  
**Branch:** feat/layer2-mdm-builder-v1; main remains 534177f7f52895523743399eea30b40f403ad426; no merge  
**Normative validator contract:** docs/layer2/PRIMARY_SET_A_VALIDATOR_CONTRACT_v1_0.md (protected blob c71050d9d4bb252648bdc30ba987b5c9b35662eb)  
**Stage 5 plan:** docs/layer2/PRIMARY_SET_A_VALIDATOR_STAGE5_PLAN_v1_0.md (protected blob 2248030be674f73de793258f55a270806d700f16)  
**Stage 6B-2A evidence ledger:** docs/layer2/PRIMARY_SET_A_VALIDATOR_PROMOTION_LEDGER_v1_0.md (protected blob 6fb1f312909a7b394249d9b1d716f115c4a221be)  
**Stage 6C-1 assessment:** docs/layer2/PRIMARY_SET_A_STAGE6C1_READINESS_ASSESSMENT_v1_0.md (protected blob 8ce67129d10caaa3f737ce311e446001a66b6b26)

---

## 1. Purpose, scope, and evidence boundary

This ledger records the six-field bounded Tier 1 promotion authorized by the Owner after Stage 6C-1 closure and Reviewer #2 concurrence. It is limited to exact recognition of raw tokens observed in the aggregate Train serialization audit (2010–2017) under the locked tab-delimited, cp1252, QUOTE_NONE parser behavior.

The implementation does not trim, case-fold, normalize Unicode, remove literal quote characters, repair punctuation, infer form-only export tokens, or apply year-/revision-specific rules. The promoted fields have a value-only callable interface; therefore their READY status means only that the bounded exact-token rule is implemented, not that the accepted set is exhaustive or historically continuous.

No new PHMSA export schema, revision-specific export mapping, controlled example, or incident-row evidence was obtained for this stage. No incident TXT, real PHMSA archive, Layer 1 data output, or untracked ZIP was accessed. The evidence basis is the existing Stage 3 aggregate-only Train audit and the previously reviewed Stage 5/6A/6B/6C-1 records.

## 2. Six promoted fields and exact raw token sets

All tokens below are literal raw serialized values. Each accepted token is classified as TRAIN_OBSERVED_EXPORT_TOKEN; source coverage is 2010–2017 aggregate observations and is explicitly non-exhaustive.

| Field | Exact accepted raw tokens | Evidence basis and limitation |
|---|---|---|
| FEDERAL | YES, NO | Stage 3 Train audit observed both exact tokens. This does not prove exhaustive values or historical export continuity. |
| LOCATION_TYPE | OPERATOR-CONTROLLED PROPERTY; PIPELINE RIGHT-OF-WAY | Stage 3 Train audit observed these two exact strings. No other form choice is promoted without export evidence. |
| CROSSING | YES, NO | Stage 3 Train audit observed both exact tokens. Do not confuse this field with checkbox indicator fields whose blank values are not NO. |
| PIPE_FACILITY_TYPE | INTERSTATE, INTRASTATE | Stage 3 Train audit observed both exact tokens. No historical completeness claim is made. |
| CLASS_LOCATION_TYPE | CLASS 1 LOCATION; CLASS 2 LOCATION; CLASS 3 LOCATION; CLASS 4 LOCATION | Stage 3 Train audit observed all four full strings, including the LOCATION suffix. No shortened or alternate representation is accepted. |
| PRESSURE_RESTRICTION_IND | YES, NO | Stage 3 Train audit observed both exact tokens. No historical completeness claim is made. |

### 2.1 Exact-match behavior

For each of the six fields, the validator accepts only the listed strings exactly as received. Synthetic tests cover every accepted token and reject case changes, leading/trailing whitespace, internal whitespace changes, punctuation changes, and non-string values. The CLASS_LOCATION_TYPE tests specifically reject a missing or altered LOCATION suffix.

Literal quote preservation under QUOTE_NONE remains a general registry contract; none of these six accepted tokens contains an outer serialized quote. No transformations are performed to make a non-match pass.

### 2.2 Non-exhaustiveness and non-invalidity caveat

The Stage 3 observations are limited to Train years 2010–2017 and aggregate counts. They are not an authoritative exhaustive PHMSA value domain, do not establish the absence of other values, and do not establish continuity across form or export revisions. A validator returning False means only “not one of the currently accepted observed raw tokens”; it must not be interpreted as proof that the source value is invalid. No temporal applicability is inferred.

## 3. Readiness retained for all other fields

The resulting registry readiness distribution is:

| Readiness | Field count |
|---|---:|
| READY_FOR_IMPLEMENTATION | 13 |
| DESIGN_CANDIDATE | 16 |
| BLOCKED | 4 |
| EXCLUDED | 0 |

The 13 READY fields are exactly the seven previously approved Tier 2 lexical/reference fields plus the six fields in §2.

The remaining 16 DESIGN_CANDIDATE fields are exactly:

- COMMODITY_RELEASED_TYPE
- ON_OFF_SHORE
- BRIDGE_CROSSING_IND
- BRIDGE_TYPE
- RAILROAD_CROSSING_IND
- ROAD_CROSSING_IND
- WATER_CROSSING_IND
- WATER_TYPE
- WATER_SUBTYPE
- OCS_TYPE
- OFF_AREA_ACCIDENT_TYPE
- SYSTEM_PART_INVOLVED
- COULD_BE_HCA
- DETERMINATION_METHOD
- PIPELINE_FUNCTION
- SCADA_IN_PLACE_IND

In particular, BRIDGE_TYPE and WATER_TYPE remain DESIGN_CANDIDATE: only UNCASED was observed in Train, while CASED is form-only evidence and is not promoted or asserted invalid.

The four BLOCKED fields remain exactly:

- CROSSING_100_FEET
- RAILROAD_TYPE
- ROAD_TYPE
- OFF_ACCIDENT_ORIGIN

They retain validator=None; no Boolean-false stubs or guessed serialization rules are introduced. Their authoritative evidence requirements remain those in the Stage 6C-1 assessment. External PHMSA evidence must be pursued first; any alternative unresolved-value/interface treatment requires a separate Owner-approved governance/interface design and, if builder semantics change, a separately authorized mdm_builder.py amendment.

## 4. Production-export and integration boundary

Although 13 fields are READY, 20 of 33 remain non-READY. The module-load assertions pin the exact 13-field READY set and the 13/16/4/0 distribution. export_production_validators() must continue raising ValidatorReadinessError until every one of the 33 fields is READY and has a validator.

This ledger does not authorize strict-MDM validator export, activation in build_from_archive(), changes to mdm_builder.py, or real-data MDM materialization. The validator registry remains a synthetic-tested, bounded implementation artifact; no production dataset has been validated.

## 5. Synthetic verification command — execution pending

The Owner is to run the following command from the repository root in Termux after syncing this commit:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -p "test_primary_set_a_validators.py" -v
```

**Execution status at commit time: PENDING — not run by Reviewer #1.** No test-pass claim is made in this ledger. Owner-supplied execution results and Reviewer #2's read-only source-audit result should be recorded in a subsequent governance closure after review.

## 6. Continuing exclusions and governance posture

- No changes to src/tp_cause/mdm_builder.py, the Stage 5 plan, Stage 6A validator contract, Stage 6B-2A promotion ledger, or Stage 6C-1 readiness assessment are included in this stage.
- No real PHMSA archive, incident TXT, Layer 1 output, or untracked ZIP is accessed; no real-data MDM is materialized.
- No validator is activated in build_from_archive(); no strict MDM integration is performed.
- Preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, and training remain NOT AUTHORIZED / STOPPED.
- G01 Overall and G04 Overall remain UNRESOLVED.
- The four Tier 3 fields remain blocked. Any future evidence resolution, interface amendment, further field promotion, production integration, or MDM materialization requires separate evidence review and explicit Owner authorization.
