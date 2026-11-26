# TP-Cause

Research repository for the TP-Cause study of PHMSA Gas Transmission & Gathering incident-cause classification, temporal generalization, probability calibration, conformal prediction, and explanation stability.

## Repository status

This is the **baseline import candidate** assembled from the source archive dated 2026-11-26. It is not a Layer 1 lock and does not authorize model training. Empirical validation and human review remain pending.

## Structure

- `01_Raw_Data/` — raw PHMSA data. Raw data is intentionally not included in this import; see its placeholder.
- `02_Batch_Inputs/` — audit batch inputs; missing items and regeneration requirements are recorded in the source inventory.
- `03_DAG_and_Rules/` — source DAGs and resolution templates.
- `04_Addendum/` — DF feature decision addenda, including v2.4.
- `05_Scripts/` — Layer 1 reconciliation and audit scripts.
- `06_Official_PHMSA_References/` — official form references; the Rev 9-2023 PDF is not included.
- `07_Previous_Outputs/` — preserved prior outputs and validation records.
- `08_Documentation/` — source archive documentation and inventory.
- `docs/governance/` — repository change-control policy.

## Important controls

1. Do not modify raw source data, source DAGs, or previously approved artifacts in place.
2. New revisions must use new versioned filenames and be accompanied by a changelog entry and SHA-256 update.
3. Keep source evidence, derived outputs, and human decisions distinguishable.
4. Do not train models until Layer 1 is formally locked.
5. Do not treat missing files, placeholders, or unreviewed anomalies as resolved.

See `08_Documentation/methodology_and_decisions/SOURCE_INVENTORY.csv` for per-file byte counts, hashes, and availability status.
