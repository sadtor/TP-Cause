# TP-Cause Audit Finding Note — G04 Temporal Descriptive Re-audit

**Document Status:** `COMPLETED & OWNER-ACCEPTED` (Revised Audit Finding Note; read-only in-memory verification)  
**Date:** 2026-11-27  
**Baseline:** `Layer 1 = LOCKED` | `Layer 2 = SPEC COMMITTED — 57d459f`  
**Non-Authorization Boundary:** Provides descriptive evidence only. Does **not** authorize methodology changes, `α` or boundary changes, formal class-mapping changes, repository/manifest/symlink edits, `MDM`, `Model Fitting`, `CV`, `Calibration`, `Conformal Score Fitting`, `SHAP`, or `Training`.

---

## 1. Independent File Identity & Structural Verification
* **Hash Match Against Prior Audit Records:** The `SHA-256` of the inspected ZIP (`68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782`) and inner TXT member (`3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05`) match the hash values recorded in prior audit logs. Formal structural reconciliation with `SOURCE_INVENTORY.csv` remains separate (`G01 = UNRESOLVED`).
* **Verified Structural Counts:** `2,071` rows, `623` columns, `0` duplicate column names, `0` empty column names, `0` missing `CAUSE` values, `8` distinct raw `CAUSE` values; read in memory with no output/temporary files written.

---

## 2. Record & Raw `CAUSE` Distribution Across Approved `IYEAR` Splits

| Split | `IYEAR` Range | Records |
| :--- | :--- | :---: |
| `Train` | `2010–2017` | `985` |
| `Validation` | `2018–2020` | `377` |
| `Test_1` | `2021–2022` | `247` |
| `Test_2` | `2023–2025` | `374` |
| `Partial` | `2026` | `88` |
| **Total** | **`2010–2026`** | **`2,071`** |

| Raw `CAUSE` Value | `Train` (`2010–2017`) | `Validation` (`2018–2020`) | `Test_1` (`2021–2022`) | `Test_2` (`2023–2025`) | `Partial` (`2026`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `CORROSION FAILURE` | `214` | `56` | `43` | `86` | `11` |
| `EQUIPMENT FAILURE` | `291` | `151` | `109` | `130` | `26` |
| `EXCAVATION DAMAGE` | `125` | `38` | `21` | `33` | `9` |
| `INCORRECT OPERATION` | `62` | `24` | `21` | `29` | `3` |
| `MATERIAL FAILURE OF PIPE OR WELD` | `114` | `44` | `17` | `41` | `10` |
| `NATURAL FORCE DAMAGE` | `72` | `31` | `17` | `25` | `10` |
| `OTHER INCIDENT CAUSE` | `45` | `9` | `5` | `16` | `16` |
| `OTHER OUTSIDE FORCE DAMAGE` | `62` | `24` | `14` | `14` | `3` |

* Counts use raw `CAUSE` values and do not constitute formal approval of the standardized class mapping (`Raw CAUSE Mapping Approval: PENDING`).

---

## 3. Descriptive Class Presence in Expanding-Window `Train` Folds

| Fold | `Train` Years | `Train` Records | Present Classes | Minimum Class Count |
| :--- | :---: | :---: | :---: | :---: |
| `Fold 2014` | `2010–2013` | `472` | `8 / 8` | `21` |
| `Fold 2015` | `2010–2014` | `614` | `8 / 8` | `27` |
| `Fold 2016` | `2010–2015` | `763` | `8 / 8` | `38` |
| `Fold 2017` | `2010–2016` | `859` | `8 / 8` | `41` |

All eight classes are present in all four folds; the minimum frequency in each fold belongs to `OTHER INCIDENT CAUSE`. This is purely descriptive and does not imply statistical adequacy or model performance.

---

## 4. Computational Minimum in `Validation` & Mondrian Policy Separation
In `Validation` (`2018–2020`), `OTHER INCIDENT CAUSE` has `n = 9` records:

| `α` Level | Computational Minimum (Current Rule) | Status for `OTHER INCIDENT CAUSE` (`n = 9`) |
| :---: | :---: | :--- |
| `0.10` | `9` | Exactly at computational minimum |
| `0.05` | `19` | Below computational minimum |
| `0.01` | `99` | Below computational minimum (only `EQUIPMENT FAILURE` with `151` exceeds `99`) |

* **Computational Minimum vs. Statistical Adequacy:** The computational minimum indicates only whether the conformal quantile is numerically computable; it does not guarantee empirical coverage, stability, or prediction-set quality.
* **Policy Separation:** Reporting `UNAVAILABLE` under insufficient calibration support remains a conservative policy proposal (`Mondrian Insufficient-Support Policy: PENDING — METHODOLOGICAL DECISION`), independent of the data audit.

---

## 5. Gate Status Summary
* `G04 — Temporal Descriptive Re-audit`: `COMPLETED & OWNER-ACCEPTED`
* `G04 — Overall`: `UNRESOLVED`
* `Raw CAUSE Mapping Approval`: `PENDING`
* `Mondrian Insufficient-Support Policy`: `PENDING — METHODOLOGICAL DECISION`
* `G01`: `UNRESOLVED`
* `MDM`: `NOT AUTHORIZED` | `Training`: `STOPPED` | `Empirical Validation`: `PENDING`
