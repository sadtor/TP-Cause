# TP-CAUSE | Submission preparation | 001
2026-12-13 (Tehran) · Owner requested ongoing preparation, review and audit. No journal submission authorized.
Repository: https://github.com/sadtor/TP-Cause · Frozen v1.0 at 3f0ae550de04fb905252e8eaac692c8290d63edb. Preserve the separate closed C1–C3 records. No model changes here.

## Reproduce the first check
Obtain the archived Gas Transmission & Gathering incident ZIP (Jan 2010 onward) from the PHMSA incident portal linked in the repository README. The live file changes. Match the inner TXT digest below before comparing. If unavailable, request the archived snapshot from the author. Do not silently substitute a newer extract.
Run from the directory containing verify_gtgg.py and the archive, with Python 3.12.16 and no third-party packages.

    python verify_gtgg.py incident_gas_transmission_gathering_jan2010_present.zip

Group IYEAR by 2010–17, 2018–20, 2021–22, 2023–25 and incomplete 2026. Compare unweighted CAUSE proportions with Train using half the sum of absolute differences. Expected stdout (label, count, TVD rounded to four places):

```
TXT SHA256 3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05
Reports 2071 classes 8
Train 985 0.0000
Validation 377 0.1166
Test_1 247 0.1679
Test_2 374 0.0794
Partial_2026 88 0.1767
```

PASS for cohort size, unique nonblank identifiers, class count, partition sizes and TVD in rev4 Phase C. This raw-file cross-check does not establish row-level agreement with C1 sidecars, reproduce model training or constitute independent peer review.
071b67c7f2be3a37001db2d8e4cd47f4ea43e8aa293b3fbb178c291303a165ba  verify_gtgg.py
68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782  incident_gas_transmission_gathering_jan2010_present.zip

## Continuation record
Next: locate C1 manifest and sidecars, compare row membership and check row identities for the 196/181 split. Map each manuscript claim to code, input digest, command, expected result and tolerance. Then check missingness, nested selection, delayed feedback and TreeSHAP. Track missing artifacts explicitly.
For each revision record parent, UTC timestamp, reason, changed files, environment, seed, commands, observed vs expected, technical and scientific findings, audit evidence, decisions and next action. Recheck fixes with fresh evidence. Keep unreviewed work pending. Distinguish AI review from external peer review.
Before readiness: reproduce in a clean environment, verify references and limitations, reconcile manuscript and supplement, confirm journal and author declarations, validate editable sources, compiled PDF, figures, tables and reviewer instructions. Do not submit.

## 002 | Calibration split cross-check, 2026-12-13
Run `python verify_split.py incident_gas_transmission_gathering_jan2010_present.zip` beside verify_gtgg.py. The first line after the TVDs is a negative control. Hashing the identifier alone gives 179/198. The canonical prefix in src/tp_cause/layer3_diagnostics.py (_salt_split, blob c12b07dbc65ce93bf8cc1fba32d6ee9af7967f1a) recovers 196/181. Counts agree. Exact membership against the archived sidecars is still pending.
Suggested Methods clarification: For each unique validation REPORT_NUMBER, compute SHA-256 over UTF-8 bytes of the literal prefix TP-Cause-L3-v1-seed-42| followed immediately by the original identifier without a newline. Assign first digest bytes 0–127 to probability calibration and 128–255 to conformal calibration.
