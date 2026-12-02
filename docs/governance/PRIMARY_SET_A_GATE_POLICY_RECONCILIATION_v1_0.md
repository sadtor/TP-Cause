# Primary Set A Gate Policy Reconciliation & Owner Authorization (`MDM v1.1`)

- **Document ID:** `PRIMARY_SET_A_GATE_POLICY_RECONCILIATION_v1_0`
- **Status:** `PENDING_EXPLICIT_OWNER_AUTHORIZATION`
- **Decision Track:** **Path B** — Owner Authorization for gate-aware `MDM v1.1` on Primary Set A, requiring a full Layer 2 and Layer 3 rerun on an isolated development branch.
- **Frozen Baseline Protection:** `main` and tag `v1.0-retrospective-audit` remain strictly immutable. No retroactive edits to `v1.0` artifacts, diagnostics, or published baseline outputs are permitted.
- **Date:** 2026-12-02

---

## 1. Governance Conflict & Owner Authorization Scope

Independent verification of the locked PHMSA archive, Layer 3 diagnostics artifact (`layer3_revision_diagnostics_v1.json`, Run `46451416486`, Artifact `15394815837`), Layer 1 dependency DAGs, and `MDM v1.0` governance documents established the following conflict:

1. **MDM v1.0 Authorization (`docs/governance/MDM_BUILDER_V1_AUTHORIZATION_AND_SOURCE_PROFILE.md`):**
   - Explicitly states that no field-specific `STRUCTURAL_NOT_APPLICABLE` overrides are authorized for Primary Set A in `v1.0`, prohibits `GATE_UNKNOWN_PARENT` emission for Primary Set A, and notes that Layer 1 candidate relations are **not** self-executing builder rules.
   - Verified `v1.0` diagnostics (`SHA-256: 613cc1f329b286a9f0e988f286b38b791cb536a36db9fecc6aeca1724520443d`) confirm that `layer3_baseline.py` recorded all `8,885` raw blank cells as `ELIGIBLE_BUT_BLANK` (`STRUCTURAL_NOT_APPLICABLE = 0`, `INVALID_OR_OUT_OF_DOMAIN = 0`).
2. **Layer 1 Reference DAGs (`03_DAG_and_Rules/`):**
   - Document parent-child applicability and mutual-exclusion rules (`parts_A_C_dependency_DAG_v2.csv`, `parts_D_F_dependency_DAG_v2_2.csv`) that explain `8,820` structural blanks and `59` unresolved-parent blanks across the `13` `READY` fields.

**Formal Authorization Rule:** Layer 1 DAG entries do not automatically authorize builder execution. This document serves as the formal **Owner Authorization** activating the exact Primary Set A rules in Section 2 for **`MDM v1.1`** onward, effective strictly upon explicit Project Owner sign-off (Section 8).

### Reference Artifact Ledger

| Artifact | Path / Source | Version / Ref | SHA-256 |
| :--- | :--- | :--- | :--- |
| PHMSA Raw Archive | `incident_gas_transmission_gathering_jan2010_present.zip` | Locked snapshot | `68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782` |
| Layer 3 Diagnostics (`v1.0`) | `layer3_revision_diagnostics_v1.json` (Run `46451416486` / Artifact `15394815837`) | `v1.0` | `613cc1f329b286a9f0e988f286b38b791cb536a36db9fecc6aeca1724520443d` |
| Layer 1 DAG (Parts A–C) | `03_DAG_and_Rules/parts_A_C_dependency_DAG_v2.csv` | `v2` (`34b8f56`) | `fcb7aa4942bb873712ca52801369d0665ae3f8e57569aafabec1415227fa4c75` |
| Layer 1 DAG (Parts D–F) | `03_DAG_and_Rules/parts_D_F_dependency_DAG_v2_2.csv` | `v2.2` (`34b8f56`) | `be6e8f8f1d79f95deab0df947e15d84c88135c2ae267ab38e7a8bd8bd47e435a` |

---

## 2. Authorized Gate Rules for Primary Set A (`MDM v1.1`)

Applies operationally across all `2,071` report-level records (`2010–2026`: `Train=985`, `Validation=377`, `Test_1=247`, `Test_2=374`, `Partial_2026=88`) of the locked archive. For pre-2023 records (`2010–2022`), rule execution is grounded in empirical structural consistency within the locked archive and the `Rev 9-2023` reference schema, **not** on proven historical form-instruction equivalence (see Section 4). Four `READY` fields (`MOP_PSIG`, `PIPE_FACILITY_TYPE`, `CLASS_LOCATION_TYPE`, `PRESSURE_RESTRICTION_IND`) contain zero raw blanks and carry no structural gate overrides.

> **Target-Cell Precedence:** Gate-state classification applies only to blank target cells. Nonblank target cells must first be evaluated under the field's domain-validation rules; valid observed values remain `OBSERVED_VALID`, while invalid or out-of-domain values remain `INVALID_OR_OUT_OF_DOMAIN`. Parent-gate uncertainty must not override the state of a nonblank target cell.

| READY Field | Relation Basis | `STRUCTURAL_NOT_APPLICABLE` Rule | `GATE_UNKNOWN_PARENT` Rule | `ELIGIBLE_BUT_BLANK` Rule | Raw Blanks | Structural N/A | Eligible Blank | Gate Unknown |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| `PIR_RADIUS` | `semantic_reference / mutual_exclusion_blank` (D–F DAG) | `PIR_RADIUS` is blank AND `NOT_FLAMMABLE_IND == "NOT FLAMMABLE"` | `PIR_RADIUS` is blank AND `NOT_FLAMMABLE_IND != "NOT FLAMMABLE"` (blank, unknown, or invalid; fail-closed) | Unreachable under D3 single-value domain: `NOT_FLAMMABLE_IND` has only one canonical nonblank value (`"NOT FLAMMABLE"`) and no canonical value affirming PIR applicability; emitting `ELIGIBLE_BUT_BLANK` requires a separate authorized applicability source | 21 | 19 | 0 | 2 |
| `OFF_WATER_DEPTH` | Hard gate (A–C DAG) | `OFF_WATER_DEPTH` is blank AND `ON_OFF_SHORE == "ONSHORE"` | `OFF_WATER_DEPTH` is blank AND `ON_OFF_SHORE` not in `{"ONSHORE", "OFFSHORE"}` | `OFF_WATER_DEPTH` is blank AND `ON_OFF_SHORE == "OFFSHORE"` | 1,842 | 1,840 | 2 | 0 |
| `WATER_DEPTH` | Chained gate (A–C DAG) | `WATER_DEPTH` is blank AND (`ON_OFF_SHORE == "OFFSHORE"` OR (`ON_OFF_SHORE == "ONSHORE"` AND `CROSSING == "NO"`)) | `WATER_DEPTH` is blank AND (`ON_OFF_SHORE` not in `{"ONSHORE", "OFFSHORE"}` OR (`ON_OFF_SHORE == "ONSHORE"` AND `CROSSING` not in `{"YES", "NO"}`) OR (`ON_OFF_SHORE == "ONSHORE"` AND `CROSSING == "YES"` AND `WATER_CROSSING_IND` is blank or non-canonical (`!= "YES"`; no canonical `"NO"` exists in Rev 9-2023))) | `WATER_DEPTH` is blank AND `ON_OFF_SHORE == "ONSHORE"` AND `CROSSING == "YES"` AND `WATER_CROSSING_IND == "YES"` | 2,012 | 1,953 | 2 | 57 |
| `ONSHORE_STATE_ABBREVIATION` | Hard gate (A–C DAG) | `ONSHORE_STATE_ABBREVIATION` is blank AND `ON_OFF_SHORE == "OFFSHORE"` | `ONSHORE_STATE_ABBREVIATION` is blank AND `ON_OFF_SHORE` not in `{"ONSHORE", "OFFSHORE"}` | `ONSHORE_STATE_ABBREVIATION` is blank AND `ON_OFF_SHORE == "ONSHORE"` | 231 | 231 | 0 | 0 |
| `OFFSHORE_STATE_ABBREVIATION` | Chained gate (A–C DAG) | `OFFSHORE_STATE_ABBREVIATION` is blank AND (`ON_OFF_SHORE == "ONSHORE"` OR (`ON_OFF_SHORE == "OFFSHORE"` AND `OFF_ACCIDENT_ORIGIN == "ON THE OUTER CONTINENTAL SHELF (OCS)"`)) | `OFFSHORE_STATE_ABBREVIATION` is blank AND (`ON_OFF_SHORE` not in `{"ONSHORE", "OFFSHORE"}` OR (`ON_OFF_SHORE == "OFFSHORE"` AND `OFF_ACCIDENT_ORIGIN` not in `{"ON THE OUTER CONTINENTAL SHELF (OCS)", "IN STATE WATERS"}`)) | `OFFSHORE_STATE_ABBREVIATION` is blank AND `ON_OFF_SHORE == "OFFSHORE"` AND `OFF_ACCIDENT_ORIGIN == "IN STATE WATERS"` | 2,042 | 2,042 | 0 | 0 |
| `OFFSHORE_COUNTY_NAME` | Chained gate (A–C DAG) | `OFFSHORE_COUNTY_NAME` is blank AND (`ON_OFF_SHORE == "ONSHORE"` OR (`ON_OFF_SHORE == "OFFSHORE"` AND `OFF_ACCIDENT_ORIGIN == "ON THE OUTER CONTINENTAL SHELF (OCS)"`)) | `OFFSHORE_COUNTY_NAME` is blank AND (`ON_OFF_SHORE` not in `{"ONSHORE", "OFFSHORE"}` OR (`ON_OFF_SHORE == "OFFSHORE"` AND `OFF_ACCIDENT_ORIGIN` not in `{"ON THE OUTER CONTINENTAL SHELF (OCS)", "IN STATE WATERS"}`)) | `OFFSHORE_COUNTY_NAME` is blank AND `ON_OFF_SHORE == "OFFSHORE"` AND `OFF_ACCIDENT_ORIGIN == "IN STATE WATERS"` | 2,044 | 2,042 | 2 | 0 |
| `FEDERAL` | Hard gate (A–C DAG) | `FEDERAL` is blank AND `ON_OFF_SHORE == "OFFSHORE"` | `FEDERAL` is blank AND `ON_OFF_SHORE` not in `{"ONSHORE", "OFFSHORE"}` | `FEDERAL` is blank AND `ON_OFF_SHORE == "ONSHORE"` | 231 | 231 | 0 | 0 |
| `LOCATION_TYPE` | Hard gate (A–C DAG) | `LOCATION_TYPE` is blank AND `ON_OFF_SHORE == "OFFSHORE"` | `LOCATION_TYPE` is blank AND `ON_OFF_SHORE` not in `{"ONSHORE", "OFFSHORE"}` | `LOCATION_TYPE` is blank AND `ON_OFF_SHORE == "ONSHORE"` | 231 | 231 | 0 | 0 |
| `CROSSING` | Hard gate (A–C DAG) | `CROSSING` is blank AND `ON_OFF_SHORE == "OFFSHORE"` | `CROSSING` is blank AND `ON_OFF_SHORE` not in `{"ONSHORE", "OFFSHORE"}` | `CROSSING` is blank AND `ON_OFF_SHORE == "ONSHORE"` | 231 | 231 | 0 | 0 |
| **Total (13 READY fields)** | — | — | — | — | **8,885** | **8,820** | **6** | **59** |

**Exact Canonical Domain Requirements:**
- `OFF_ACCIDENT_ORIGIN`: Canonical PHMSA strings are `"ON THE OUTER CONTINENTAL SHELF (OCS)"` (`202` records) and `"IN STATE WATERS"` (`29` records). Abbreviated `"OCS"` matching is forbidden.
- `NOT_FLAMMABLE_IND`: Per PHMSA Form F7100.2 Rev 9-2023 Question D3 (`PIR_RADIUS` feet or `Not Flammable`) and `parts_D_F_dependency_DAG_v2_2.csv` (row 6), the sole canonical nonblank value is `"NOT FLAMMABLE"` (`19` records; remaining `2,052` records are blank).
- `WATER_CROSSING_IND`: Per PHMSA Form F7100.2 Rev 9-2023 Question B11, crossing type is selected via an affirmative checkbox (`Water crossing`) with no independent canonical `"NO"` option. The sole canonical nonblank value affirming `WATER_DEPTH` applicability is `"YES"` (`61` records; remaining `2,010` records are blank). A blank `WATER_CROSSING_IND` does not prove the absence of a water crossing and must never be coerced to `"NO"`; both blank and any non-canonical value (including unverified `"NO"` or invalid strings) must fail-closed to `GATE_UNKNOWN_PARENT` on blank `WATER_DEPTH` when `ON_OFF_SHORE == "ONSHORE"` and `CROSSING == "YES"`.

### Partition Distribution (`ELIGIBLE_BUT_BLANK` and `GATE_UNKNOWN_PARENT`)

| Partition | Rows | `ELIGIBLE_BUT_BLANK` | `GATE_UNKNOWN_PARENT` |
| :--- | :---: | :---: | :---: |
| `Train` (2010–2017) | 985 | 5 | 29 (2 `PIR_RADIUS` + 27 `WATER_DEPTH`) |
| `Validation` (2018–2020) | 377 | 0 | 16 (`WATER_DEPTH`) |
| `Test_1` (2021–2022) | 247 | 1 | 3 (`WATER_DEPTH`) |
| `Test_2` (2023–2025) | 374 | 0 | 8 (`WATER_DEPTH`) |
| `Partial_2026` (2026) | 88 | 0 | 3 (`WATER_DEPTH`) |
| **Total** | **2,071** | **6** | **59** |

---

## 3. Disposition of Edge Cases (Fail-Closed Policy)

### 3.1 `PIR_RADIUS` — 19 Structural N/A + 2 `GATE_UNKNOWN_PARENT`
- **Rule Classification:** In `parts_D_F_dependency_DAG_v2_2.csv`, `NOT_FLAMMABLE_IND -> PIR_RADIUS` is documented as `semantic_reference / mutual_exclusion_blank` (not a `hard_gate`), with audit note `19/19; 2 unresolved blanks`.
- **19 `STRUCTURAL_NOT_APPLICABLE` Records:** `NOT_FLAMMABLE_IND == "NOT FLAMMABLE"` with `PIR_RADIUS == ""`.
- **2 `GATE_UNKNOWN_PARENT` Records (`20110008`, `20100045` — both in `Train`):** Both `NOT_FLAMMABLE_IND` and `PIR_RADIUS` are blank. Because Form F7100.2 Question D3 presents PIR as either a numeric value or `"Not Flammable"`, leaving both blank does not establish eligibility. Under the MDM fail-closed principle, both records are classified as **`GATE_UNKNOWN_PARENT`**, not `ELIGIBLE_BUT_BLANK`.

### 3.2 `WATER_DEPTH` — 1,953 Structural N/A + 57 `GATE_UNKNOWN_PARENT` + 2 `ELIGIBLE_BUT_BLANK`
- **Cross-Tab Basis (2,071 records):** `ONSHORE + CROSSING=NO` (`1,722`) + `OFFSHORE` (`231`) = `1,953` `STRUCTURAL_NOT_APPLICABLE`; `ONSHORE + CROSSING=YES + WATER_CROSSING_IND=""` = `57` `GATE_UNKNOWN_PARENT`; `ONSHORE + CROSSING=YES + WATER_CROSSING_IND=YES` (`61`, of which `2` have blank `WATER_DEPTH`) = `2` `ELIGIBLE_BUT_BLANK`.
- **Policy:** The `57` records must remain `GATE_UNKNOWN_PARENT` and must never be coerced into `STRUCTURAL_NOT_APPLICABLE` or `ELIGIBLE_BUT_BLANK`.

---

## 4. PHMSA Form Temporal Validity Scope (2010–2026 vs. Rev 9-2023)

The primary form specification bundled in the locked archive is **`PHMSA F7100.2 Rev 9-2023`**, whereas incident records span **2010 through 2026**.

- **No Implicit Historical Equivalence:** Identical column names in the flat PHMSA export do **not** prove invariant question wording, skip-logic, or checkbox defaults across historical revisions (e.g., 2010, 2012, 2014, 2019, 2023 revisions).
- **Scoped Validity:**
  - **Empirically Consistent in the Locked Archive; Historical Form Equivalence Not Yet Established:** The observed `ON_OFF_SHORE` and `OFF_ACCIDENT_ORIGIN` distributions are consistent with the proposed gate rules in the locked 2010–2026 archive. However, the available Rev 9-2023 form and the observed data distributions do not independently establish that identical skip logic and field semantics applied across all historical form revisions. Historical equivalence remains subject to revision-specific source verification.
  - **Requires Historical Form-Revision Audit Before Full Generalization Claim:** Checkbox-based gates (`WATER_CROSSING_IND` under `CROSSING=YES`, and `NOT_FLAMMABLE_IND` mutual exclusion for `PIR_RADIUS`) are verified against `Rev 9-2023` and empirical consistency in the locked archive, but any claim of exact legal/form-instruction equivalence for 2010–2022 records must be flagged as **form-revision bounded** unless historical PHMSA F7100.2 PDF instructions for earlier revisions are explicitly verified and archived.
  - **Operational Scope Distinction (2010–2022 vs. 2023–2026):** Applying Section 2 rules across all `2,071` records (`2010–2026`) is an operational archive-level policy grounded in empirical data consistency and the `Rev 9-2023` reference schema; it must be reported as empirically inferred gate alignment for `2010–2022` rather than verified historical form-instruction equivalence.

---

## 5. Feature Matrix Isolation Policy (Preventing Implicit Gate Leakage)

> **Mandatory Isolation Rule:** Gate-parent fields and gate-derived applicability states are metadata for MDM validation unless separately authorized as predictive features. They must not enter the model feature matrix implicitly through blank-state or applicability indicators.

**Implementation Consequence for Layer 2 & Layer 3 (`v1.1`):**
1. The Layer 2 MDM sidecar computes and stores all five mutually exclusive states (`OBSERVED_VALID`, `ELIGIBLE_BUT_BLANK`, `STRUCTURAL_NOT_APPLICABLE`, `GATE_UNKNOWN_PARENT`, `INVALID_OR_OUT_OF_DOMAIN`) for audit, diagnostics, and Table 2 / Figure 1b reporting.
2. In Layer 3 feature encoding (`layer3_baseline.py`), monolithic `*_IS_BLANK` and `__UNSEEN_OR_BLANK__` indicators that conflate structural N/A with missingness **must be retired**.
3. `STRUCTURAL_NOT_APPLICABLE` and `GATE_UNKNOWN_PARENT` indicators **must NOT** be added as predictive model features unless a separate, explicit feature-authorization document approves them (along with any gate-parent variables such as `ON_OFF_SHORE` or `WATER_CROSSING_IND`).

---

## 6. Mandatory `v1.1` Rerun Scope

No `v1.0` model metrics, calibration parameters, or conformal quantiles may be reused under `MDM v1.1`. Layer 2 and Layer 3 reruns **must not begin** until explicit Project Owner sign-off is recorded in Section 8. Once authorized, the following stages must be executed end-to-end on an isolated `v1.1` branch:

1. **Layer 2 MDM Sidecar Builder (`v1.1`):** Emit gate-aware sidecar states per Section 2.
2. **Layer 3 Encoding:** Apply Section 5 feature-matrix isolation policy.
3. **Model Fit, Calibration & Conformal Quantiles:** Re-fit all baseline models, re-run temperature/prior calibration, and recompute APS conformal quantiles strictly on `Train`/calibration partitions.
4. **Evaluation & Diagnostics:** Generate `layer3_revision_diagnostics_v1_1.json` (adding `GATE_UNKNOWN_PARENT` to `sidecar_state_counts_by_partition`).
5. **Manuscript Synchronization (`REV3` Clean Source):** Update Abstract, Methods, Section 4.1, Table 2, Figure 1b, Discussion, and Conclusion to distinguish `raw blank rate` from `eligible-missingness rate`, `structural N/A`, and `gate unknown`.

---

## 7. Acceptance Tests & Regression Guards

### 7.1 General MDM Semantic & Policy Tests (Archive-Agnostic)
1. **Mutual Exclusivity & Conservation:** For every field $j$ and partition $t$,
   $$\text{OBSERVED\_VALID} + \text{ELIGIBLE\_BUT\_BLANK} + \text{STRUCTURAL\_NOT\_APPLICABLE} + \text{GATE\_UNKNOWN\_PARENT} + \text{INVALID\_OR\_OUT\_OF\_DOMAIN} = N_t$$
2. **Per-Field Gate Semantics & Target-Cell Precedence Guard:** Enforce Target-Cell Precedence first: nonblank valid cells (e.g., valid numeric `PIR_RADIUS` when `NOT_FLAMMABLE_IND` is blank) must remain `OBSERVED_VALID`, and nonblank out-of-domain cells must remain `INVALID_OR_OUT_OF_DOMAIN`. For blank target cells only, validate each field strictly against its own authorized gate (e.g., blank `ONSHORE_STATE_ABBREVIATION` triggers `STRUCTURAL_NOT_APPLICABLE` on `ON_OFF_SHORE == "OFFSHORE"`; blank `OFF_WATER_DEPTH` on `ON_OFF_SHORE == "ONSHORE"`; blank `PIR_RADIUS` triggers `GATE_UNKNOWN_PARENT` when `NOT_FLAMMABLE_IND` is unknown, blank, or invalid; blank `WATER_DEPTH` triggers `GATE_UNKNOWN_PARENT` when `ONSHORE + CROSSING=YES + WATER_CROSSING_IND=""`). Do **not** assert blanket `STRUCTURAL_NOT_APPLICABLE > 0` for ungated fields.
3. **Rule Mutual Exclusivity, Exhaustiveness, Anomaly Separation & Canonical Domain Guard:** Test synthetic parent combinations (including blank/invalid upstream parents such as `ON_OFF_SHORE=""` or `ONSHORE + CROSSING=""` on chained gates `WATER_DEPTH`, `OFFSHORE_STATE_ABBREVIATION`, and `OFFSHORE_COUNTY_NAME`, and contradictory cross-parent combinations such as `OFFSHORE + CROSSING="YES"`, `OFFSHORE + CROSSING="NO"`, `OFFSHORE + WATER_CROSSING_IND="YES"`, `ONSHORE + CROSSING="NO" + WATER_CROSSING_IND="YES"`, and `ONSHORE + nonblank OFF_ACCIDENT_ORIGIN`) to guarantee that every blank target cell matches **exactly one** of `{STRUCTURAL_NOT_APPLICABLE, GATE_UNKNOWN_PARENT, ELIGIBLE_BUT_BLANK}` with zero overlap. Maintain two distinct audit ledgers without conflating them: (a) `gate_consistency_anomaly` for contradictory cross-parent combinations (including `OFFSHORE` with nonblank `CROSSING`), so `STRUCTURAL_NOT_APPLICABLE` classification never masks DAG contradictions; and (b) `non_canonical_parent_value` for out-of-domain parent strings (e.g., abbreviated `OFF_ACCIDENT_ORIGIN="OCS"` or non-canonical `WATER_CROSSING_IND="NO"`), which resolve blank dependent target cells to `GATE_UNKNOWN_PARENT` and are logged separately from cross-parent contradictions. Verify that blank `WATER_CROSSING_IND` is never coerced to `"NO"` / `STRUCTURAL_NOT_APPLICABLE` (and is not misclassified as a non-canonical value), and verify that blank `PIR_RADIUS` with any `NOT_FLAMMABLE_IND != "NOT FLAMMABLE"` resolves to `GATE_UNKNOWN_PARENT`.
4. **Feature-Matrix Isolation Guard:** Assert that gate-parent columns and gate-derived states (`STRUCTURAL_NOT_APPLICABLE`, `GATE_UNKNOWN_PARENT`) do not appear in the Layer 3 predictive feature matrix unless explicitly allowlisted by a separate feature authorization.
5. **Baseline Immutability Guard:** Assert zero modifications to `main` and tag `v1.0-retrospective-audit`.

### 7.2 Locked-Archive Fixture Tests (Specific to SHA-256 `68ac2e28...`)
Run exclusively against the locked PHMSA archive fixture:
1. **Global Totals (13 READY fields):** `raw_blanks == 8,885`, `STRUCTURAL_NOT_APPLICABLE == 8,820`, `ELIGIBLE_BUT_BLANK == 6`, `GATE_UNKNOWN_PARENT == 59`, `INVALID_OR_OUT_OF_DOMAIN == 0`.
2. **Per-Field Fixture Counts:** `PIR_RADIUS` (`19` N/A, `0` eligible, `2` unknown); `WATER_DEPTH` (`1,953` N/A, `2` eligible, `57` unknown); `OFF_WATER_DEPTH` (`1,840` N/A, `2` eligible, `0` unknown); `OFFSHORE_COUNTY_NAME` (`2,042` N/A, `2` eligible, `0` unknown).
3. **Per-Partition Fixture Counts:**
   - `ELIGIBLE_BUT_BLANK`: `Train=5`, `Validation=0`, `Test_1=1`, `Test_2=0`, `Partial_2026=0` (`Total=6`).
   - `GATE_UNKNOWN_PARENT`: `Train=29`, `Validation=16`, `Test_1=3`, `Test_2=8`, `Partial_2026=3` (`Total=59`).

---

## 8. Owner Authorization Sign-Off

- **Project Owner:** Sadegh Torfi (`storfi@gmail.com`)
- **Authorization Decision:** `[ ] APPROVED FOR MDM v1.1` / `[ ] REJECTED`
- **Approval Date (UTC):** `YYYY-MM-DD`
