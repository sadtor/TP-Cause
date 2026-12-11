# TP-Cause

Research repository for the TP-Cause study of PHMSA Gas Transmission & Gathering incident-cause classification, temporal generalization, probability calibration, conformal prediction, and explanation stability.

## Current manuscript

**The current manuscript is Rev4 (Phase C), not Rev3.** The committed standalone LaTeX source is [`TP-Cause_manuscript_rev4_phase_c.tex`](docs/manuscript/latex/TP-Cause_manuscript_rev4_phase_c.tex). Its Git blob SHA is `356c6a2dfdfe07cca513b3890a532b70f75fd224`; SHA-256 of the source file is `c15459c07a48ea87dcd5e43846bb8f3152b98a55de7417052472a7c9db963b3f` (91,498 bytes). The Rev3 PDF retained in the repository is a historical artifact and is superseded by Rev4; do not cite or use it as the current manuscript. The Rev4 submission-package PDF is `TP-Cause_manuscript_rev4_phase_c.pdf` in the December 11, 2026 submission archive. The repository's Rev4 PDF build workflow is `.github/workflows/rev4-full-pdf.yml`.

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
- `docs/manuscript/` — manuscript source, tables, figures, and submission materials.

## Important controls

1. Do not modify raw source data, source DAGs, or previously approved artifacts in place.
2. New revisions must use new versioned filenames and be accompanied by a changelog entry and SHA-256 update.
3. Keep source evidence, derived outputs, and human decisions distinguishable.
4. Do not train models until Layer 1 is formally locked.
5. Do not treat missing files, placeholders, or unreviewed anomalies as resolved.

See `08_Documentation/methodology_and_decisions/SOURCE_INVENTORY.csv` for per-file byte counts, hashes, and availability status.
