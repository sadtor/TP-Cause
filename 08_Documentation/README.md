# TP-Cause Layer 1 — Source Archive (2026-11-26)

This archive organizes all verified files available in the session workspace into the 8-folder audit structure prior to full Layer 1 v4.6 reconstruction.

## Archive Status
- **Layer 1 Lock Status:** UNLOCKED (`NOT_LOCKED`)
- **Model Training Status:** STOPPED
- **Raw Data Modification:** NONE (strictly raw-preserving)

## What Is Included (21 Verified Files)
- `03_DAG_and_Rules/`: `parts_A_C_dependency_DAG_v2.csv`, `parts_D_F_dependency_DAG_v2_2.csv`, and exact-schema empty resolution templates (`layer1_gate_anomaly_resolutions.csv`, `layer1_numeric_anomaly_resolutions.csv`).
- `04_Addendum/`: `tp_cause_layer1_DF_addendum_v1.zip` plus all draft iterations (`v2`, `v2_1`, `v2_2`, `v2_3`, `v2_4`).
- `05_Scripts/`: `reconcile_layer1_unified_v4_5.py`, patched `reconcile_layer1_unified_v4_6.py`, `audit_valve_type_gates_2071.py`, and legacy/batch-regeneration scripts in `other_audit_scripts/`.
- `07_Previous_Outputs/`: Complete `tp_cause_layer1_unified_v4_5_20261125T190850Z.zip`, `layer1_gate_anomaly_resolutions_v2_reviewed.csv` (71 reviewed rows), its validation JSON, and `tp_cause_v4_6_unit_test_report.json` (34/34 PASS).
- `08_Documentation/`: This `README.md`, `CHANGELOG.md`, and `SOURCE_INVENTORY.csv` with exact byte sizes and SHA-256 hashes.

## External Files Required to Complete Local Clean-Room Run
Because binary files stored in Google Drive are not directly mountable inside the Python build sandbox, place the following unmodified files from Google Drive folder `TP-Cause` into their corresponding folders before running the full v4.6 pipeline:
1. `01_Raw_Data/incident_gas_transmission_gathering_jan2010_present.zip` (from Google Drive `TP-Cause`)
2. `02_Batch_Inputs/tp_cause_audit_DF_batch3.zip` (from Google Drive `TP-Cause`)
3. `02_Batch_Inputs/tp_cause_audit_batch1_unmatched18.zip` (from Google Drive `TP-Cause`)
4. `02_Batch_Inputs/tp_cause_audit_batch1.zip` & `tp_cause_audit_batch2_ABC_v2.zip` (regenerate cleanly from `01_Raw_Data/` using `05_Scripts/other_audit_scripts/regenerate_tp_cause_layer1_batches_v2_3.py`)
5. `06_Official_PHMSA_References/PDF_files/Gas Transmission and Gathering Incident PHMSA F7100.2 Rev 9-2023 Data fields.pdf` (from Google Drive `TP-Cause`, plus any older 2010/2015/2019/2020/2022 PHMSA form PDFs from official library).
