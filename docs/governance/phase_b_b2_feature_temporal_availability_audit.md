# Phase B — B2 feature temporal-availability audit

**Status:** READ-ONLY AUDIT COMPLETE — NO FEATURE PROMOTIONS AUTHORIZED BY THIS RECORD  
**Branch:** `feat/mdm-v1.1-gate-aware-primary-set-a`  
**Audit basis:** MDM v1.1 real-data artifact from run `47139062511`, artifact `15749538814`  
**Artifact ZIP SHA-256:** `edd7a26d5155e815ce6867a34ea1b63f2a6db9b960e26183843c28e2b1a07532`  
**Artifact ZIP size:** 490,241 bytes  
**ZIP integrity:** PASS (`ZipFile.testzip() == None`)

## 1. Scope and controls

This audit addresses the B2 question only: whether the high-completeness `PIPELINE_FUNCTION` and `SCADA_IN_PLACE_IND` fields, and the gate-parent field `CROSSING`, have evidence of availability at a prospective pre-incident prediction time.

The audit is read-only. It does not modify the feature matrix, model code, training/evaluation splits, calibration, gate policy, MDM outputs, Layer 1, workflows other than the separately recorded B1 workflow change, `main`, or the frozen tag. No model fit or preprocessing fit was performed by the MDM builder artifact (`model_fit_performed=false`; `preprocessing_fit_performed=false`).

## 2. Artifact identity and inspected members

The downloaded artifact is the existing GitHub Actions artifact `15749538814` from run `47139062511`. Its SHA-256 matches the previously recorded reference hash exactly.

Inspected members:

- `layer2_mdm_v1_1/mdm_primary_set_a.csv` — SHA-256 `f25f1779a6d5f7034bc63c389efd94b0cfafb32fd70e3e2a96bd8bb1400d70de`
- `layer2_mdm_v1_1/mdm_feature_dictionary.csv` — SHA-256 `c49bed34b164b7edbdd07732f81a5d3678bf3724146d017262c1c17f0d4e83ed`
- `layer2_mdm_v1_1/mdm_feature_lineage.json`
- `layer2_mdm_v1_1/mdm_quality_report.json`
- `layer2_mdm_v1_1/mdm_schema_manifest.json`

The artifact contains 2,071 rows with unique `REPORT_NUMBER` values and the five locked partitions: Train 985, Validation 377, Test_1 247, Test_2 374, Partial_2026 88.

## 3. Completeness observations

The raw values in `mdm_primary_set_a.csv` show:

| Field | Nonblank | Blank | Nonblank rate | Values |
|---|---:|---:|---:|---|
| `PIPELINE_FUNCTION` | 2,071 | 0 | 100.00% | Transmission System 1,675; Type C Gathering 114; Transmission in Storage Field 96; Offshore Gathering 79; Transmission Line of Distribution System 77; Type A Gathering 23; Type B Gathering 7 |
| `SCADA_IN_PLACE_IND` | 2,071 | 0 | 100.00% | Yes 1,796; No 275 |
| `CROSSING` | 1,840 | 231 | 88.85% | No 1,722; Yes 118; 231 structurally not applicable |

The two candidate fields are nonblank in every partition:

| Partition | Rows | `PIPELINE_FUNCTION` blank | `SCADA_IN_PLACE_IND` blank |
|---|---:|---:|---:|
| Train | 985 | 0 | 0 |
| Validation | 377 | 0 | 0 |
| Test_1 | 247 | 0 | 0 |
| Test_2 | 374 | 0 | 0 |
| Partial_2026 | 88 | 0 | 0 |

This confirms high observed completeness in the extracted incident-report dataset. Completeness is not evidence of pre-incident availability.

## 4. Internal metadata findings

The MDM feature dictionary labels both candidates `PRE_EVENT`, but also records:

- `source_type=SOURCE_TYPE_NOT_INFERRED`;
- `eligibility=DESIGN_CANDIDATE`; and
- `transformed_lineage=identity_raw_value; audit-only; predictive use not authorized`.

The feature-lineage JSON independently records `predictive_eligibility=NOT_AUTHORIZED` for both fields. The schema manifest records `form_revision=NOT_INFERRED`. Therefore the `PRE_EVENT` label is an existing classification, not a demonstrated field-level provenance chain or proof that the value was available to a forecaster before an incident. The artifact does not contain an observation timestamp, source-system timestamp, or historical asset-record snapshot for either candidate.

## 5. PHMSA form semantics versus recording time

The current PHMSA Form F 7100.2 instructions state that operators must file the incident report as soon as practicable and no later than 30 days after detection (General Instructions, page 1). The instructions also describe online submission and supplemental reports that can add or correct information after the original submission (pages 2–3).

For the two candidate fields:

- **`PIPELINE_FUNCTION`:** current instructions define the function of the pipeline system (E9), including transmission, gathering, offshore gathering, and transmission-in-storage categories (page 24). This is an asset/system classification and is plausibly a stable pre-existing attribute. However, the incident-report dataset does not establish when the operator's classification was created, whether it was drawn from a pre-incident asset registry, or whether the reported value was revised after the incident.
- **`SCADA_IN_PLACE_IND`:** current instructions ask whether a SCADA-based system was in place on the pipeline or facility involved in the incident (E10), followed by questions explicitly asking whether it was operating and fully functional **at the time of the incident** (pages 24–25). This establishes incident-time semantics, not pre-incident recording provenance. The form itself is an incident report submitted after detection, and may be supplemented later.

Official source: PHMSA, *Instructions for Form PHMSA F 7100.2 (rev. 9-2023), rev. 1-2026*, https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/2026-01/Current_GT_GG_UNGS_Incident_Instructions_PHMSA%20F%207100%202_1-2026%20and%20Beyond.pdf

**Temporal conclusion:** both fields describe attributes that may have existed before the incident, but the values available in this archive are incident-report responses recorded after the event. The current evidence does not prove that the exact values were captured in a source system before the incident or were available at the proposed prediction cut-off. The distinction is:
1. **state reference time:** the field may describe the system as it existed at the incident; and
2. **record/availability time:** the PHMSA report is submitted after incident detection, and the archive does not expose a timestamp proving pre-incident availability.

Accordingly, neither candidate is approved for prospective predictive use on completeness alone.

## 6. CROSSING and explicit feature allowlist

The MDM quality report explicitly lists `CROSSING` among `gate_parent_fields_excluded_from_predictors`. The feature dictionary gives it `GATE_PARENT_METADATA_ONLY_NOT_PREDICTIVE`; the feature-lineage record says `predictive_eligibility=NOT_AUTHORIZED`. Its 231 blanks are classified as `STRUCTURAL_NOT_APPLICABLE`, not ordinary missing values.

The current PHMSA instructions frame the corresponding crossing item as an incident-specific question (“Did Incident occur in a crossing?”; B11, page 16). Thus the PHMSA report field is not itself proof of a pre-incident feature snapshot.

**Decision:** do not return the existing report-derived `CROSSING` column to `X` merely by adding its name to an allowlist. An allowlist is a governance control, not temporal provenance. Reconsideration would require (a) an independently sourced, pre-incident pipeline/GIS asset attribute or a defensible timestamped snapshot; (b) documented point-in-time availability and join rules; (c) explicit owner approval of the gate-parent policy exception; and (d) tests proving that incident-derived or post-incident information cannot enter the feature.

A separately derived pre-incident geospatial crossing attribute could be evaluated as a new candidate. It must not be silently treated as identical to the current report-derived `CROSSING` field.

## 7. B2 disposition and next evidence required

| Field | Completeness result | Temporal/provenance result | Disposition |
|---|---|---|---|
| `PIPELINE_FUNCTION` | 100% nonblank | System classification; pre-incident source and as-of timestamp not established | Remain `DESIGN_CANDIDATE`; no promotion |
| `SCADA_IN_PLACE_IND` | 100% nonblank | Explicitly refers to incident-time status, but PHMSA report is post-event; pre-incident record not established | Remain `DESIGN_CANDIDATE`; no promotion |
| `CROSSING` | 88.85% nonblank; remaining 11.15% structurally not applicable | Incident-specific report field; gate parent explicitly excluded from predictors | Keep excluded from `X`; no allowlist-only override |

Before any of these fields can be promoted, obtain a versioned, time-stamped pre-incident source (for example, an operator asset registry/configuration history or SCADA inventory history) and document:
- the source system and record identifier;
- effective-from/effective-to timestamps and the prediction cut-off rule;
- the join key and handling of asset changes;
- evidence that the record predates the incident and is not populated from the incident report;
- historical coverage by year and partition; and
- a leakage audit with explicit fail-closed tests.

The next scientifically defensible step is therefore a provenance acquisition and point-in-time join feasibility study, not model training on the currently complete incident-report columns.

## 8. Separate B1 workflow-hardening record

B1 was implemented separately on this development branch:

- `5065281abe272556fed5a1d0eead147064e4d7a6` — checkout SHA pinning, runtime action upgrades, checkout identity assertion, and archive cleanup logging.
- `a3dc3dd5df3b8869fae981e5fbe2305986ab67c2` — adds the workflow file to its own narrow push path filter so this workflow change triggers validation.

The real-data workflow now pins checkout to `github.sha`, checks `git rev-parse HEAD` against `GITHUB_SHA`, logs archive cleanup status, and uses immutable Node.js 24 action pins:
- `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1` (v7.0.1);
- `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` (v7.1.0); and
- `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9` (v7.0.2).

GitHub Actions run `47168635132` completed with **SUCCESS** (job `144475595608`). The run head SHA was `a3dc3dd5df3b8869fae981e5fbe2305986ab67c2`. The job log confirms:
- `EXPECTED_GITHUB_SHA` and `ACTUAL_CHECKOUT_SHA` both equal `a3dc3dd5df3b8869fae981e5fbe2305986ab67c2`;
- `CHECKOUT_SHA_MATCH=PASS`;
- the owner-pinned source download succeeded;
- archive size/hash matched `2304737` bytes / `68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782`;
- member size/hash matched `6954199` bytes / `3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05`;
- `CP1252_STRICT_DECODE=PASS`; and
- `TEMP_ARCHIVE_CLEANUP=SUCCESS`.

The run produced artifact `15757163762`, `tp-cause-mdm-v1_1-real-data-rerun-47168635132`, 490,239 bytes, SHA-256 `895b0c3c445d9147383f22cf6381aede8bf780ea9a94c7fa6decf0068a4cd32d`; the downloaded ZIP passed integrity testing. Compared with artifact `15749538814` from the prior successful run, the member set is identical (18/18) and 15/18 members are byte-identical. The only three changed members are `mdm_io_audit.json` (new run timestamps), `mdm_schema_manifest.json` (the hash of that timestamped audit), and `real_data_rerun_summary.json` (run-specific temporary output paths). The feature dictionary, primary set, validation sidecar, model results, and revision diagnostics are byte-identical across the two artifacts.

## 9. Scope protection

At the time this audit was committed, the development branch was advanced only by the B1 workflow commits and this documentation record. The frozen `main` reference remains `34b8f5646404aa64e5d97269b6447affdd872292`; the frozen `v1.0-retrospective-audit` tag remains `3f0ae550de04fb905252e8eaac692c8290d63edb`. No merge, pull request, force-push, Layer 1 edit, model retraining, or feature promotion is performed by this B2 audit.
