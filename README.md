# TP-Cause

Research repository for the TP-Cause retrospective study of PHMSA Gas Transmission & Gathering (GTGG) incident-cause classification, temporal generalization, probability calibration, and conformal prediction.

## Repository status

**Baseline freeze: `v1.0-retrospective-audit`.**

The v1.0 retrospective-audit baseline is identified by commit `3f0ae550de04fb905252e8eaac692c8290d63edb` and tag `v1.0-retrospective-audit`, as recorded in the project governance index (Section 67). Later Phase C packages are separately governed, with their own owner authorizations, execution records, independent audits, and closure records; they do not rewrite the v1.0 baseline.

### Phase C complete · Status reviewed 2026-12-13

All three packages (C1–C3) are closed. Reviewer 2 approved C3 and the Owner accepted it. The [final closure record](docs/governance/phase_c_c3_aci_delayed_feedback_log.md) fixes the model pair at `catboost` and `random_forest` and limits the analysis to the 12 `READY` predictors. Model reselection, tuning, and expansion of the predictor set remain outside the approved scope.

C2 TreeSHAP feature-importance stability was explicitly owner-authorized, executed on real data, independently audited, accepted by Reviewer 2 and the Owner, and formally closed. C3 (ACI / delayed feedback) was separately authorized and subsequently closed. The C2 and C3 governance logs are the authoritative records of those later decisions:
- [Phase C2 TreeSHAP closure log](docs/governance/phase_c_c2_shap_stability_log.md)
- [Phase C3 / final Phase C completion log](docs/governance/phase_c_c3_aci_delayed_feedback_log.md)

**Authorization clarification:** C1's statement that C2 and C3 were not authorized, and C2's statement that C3 was not yet authorized, are historical snapshots made at those respective closure points. They were superseded by later, separate owner authorizations and closure records. C2 is already CLOSED; do not ask the Owner to re-authorize C2 or treat the historical C1 hold as current. This does not authorize any new work beyond the recorded closed packages.

**Scope and interpretation boundary:** this remains a retrospective research artifact, not a deployment-ready system and not authorized for operational use. The project does not establish prospective performance or certify that any READY field was available in the initial incident notification. The initial-notification feature-availability evidence gap remains open. The v1.0 freeze itself contains no SHAP result; the later C2 TreeSHAP result is reported only in its separately governed Phase C2 record.

The v1.0 freeze does not imply independent scientific review, peer-review acceptance, or operational authorization. Journal-formatting and literature-reference work remain separate manuscript activities.

## Repository structure

- `01_Raw_Data/` — raw PHMSA source data location and availability notes; raw source data are not redistributed in this repository.
- `02_Batch_Inputs/` — audit batch inputs and their recorded availability or regeneration requirements.
- `03_DAG_and_Rules/` — source DAGs and resolution templates.
- `04_Addendum/` — feature-decision addenda, including v2.4.
- `05_Scripts/` — Layer 1 reconciliation and audit scripts.
- `06_Official_PHMSA_References/` — official PHMSA form references and availability notes.
- `07_Previous_Outputs/` — preserved prior outputs and validation records.
- `08_Documentation/` — source archive documentation and inventory.
- `docs/governance/` — project governance, change-control policy, and the project records index.

For the authoritative project history, artifact identities, acceptance records, and freeze boundary, see `docs/governance/PROJECT_RECORDS_INDEX_2026_11_27.md`, especially Section 67.

## Data and reproducibility

The underlying PHMSA Gas Transmission & Gathering incident data are publicly available from the [PHMSA incident data portal](https://www.phmsa.dot.gov/data-and-statistics/pipeline/distribution-transmission-gathering-lng-and-liquid-accident-and-incident-data). Raw PHMSA data are not redistributed here. Reproduction is subject to obtaining the relevant source snapshot and following the locked source-identity, MDM, feature-governance, and analysis records documented in this repository.

## Change control

1. Treat the `v1.0-retrospective-audit` baseline as frozen.
2. Do not modify raw source evidence, approved artifacts, or frozen implementation files in place.
3. Any work beyond the freeze requires a separate, explicit Owner decision and must be recorded as a new, traceable revision.
4. Keep source evidence, derived outputs, computational results, and human decisions distinguishable.
5. Preserve file-level provenance and SHA-256 identities for controlled source snapshots and generated artifacts.
6. Do not interpret missing files, placeholders, unreviewed anomalies, or unavailable evidence as resolved.

