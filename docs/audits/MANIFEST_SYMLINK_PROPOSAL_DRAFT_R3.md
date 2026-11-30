# TP-Cause — Governance Proposal (DRAFT r3 — REVIEWER-APPROVED DESIGN): Structured `sha256` & `bytes` (Option 1) and Operational Symlink Independence (Option A) under G01

**Document Status:** `DRAFT r3 — REVIEWER-APPROVED DESIGN` (No Execution Authorization Implied)  
**Baseline Governance Reference:** `Layer 1 = LOCKED` | `Layer 2 Spec Commit = 57d459f67a5759883292b0a5c2864436d5224ccd` (`docs/layer2-approved-spec-v1`) | `Addendum v1.0 = RATIFIED` | `Governance Record v1.0 = APPROVED FOR OWNER RECORDING` | `Raw Data Policy v1.0 = OWNER-RECORDED` | `Restore Drill Protocol v1.0 = RATIFIED` | `Restore Drill — Core = COMPLETED — CORE RECOVERABILITY & BINARY INTEGRITY VERIFIED` | `Data Provenance Record v1.0 = REVIEWER-ACCEPTED`  
**Non-Authorization Boundary:** Design and governance review only. Does **not** authorize modifying `SOURCE_INVENTORY.csv`, fixing or removing any repository symlink, altering repository files/commits, constructing `MDM`, or initiating `Training`.

---

## 1. Axis 1 — Structured `sha256` & `bytes` Recording in Manifest (`SOURCE_INVENTORY.csv` — Option 1)
* **Objective:** Align with Section A.4 of `Raw Data Policy v1.0` so the verified reference checksum (`68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782`) and byte size (`2,304,737`) for `incident_gas_transmission_gathering_jan2010_present.zip` can be evaluated for structured recording in dedicated `sha256` and `bytes` columns rather than free-text `notes` alone.
* **Column Semantics & Non-Conflation Rule:**
  * `bytes` and `sha256` describe the binary identity of the verified reference archive even when absent from the server/repository.
  * `status` indicates file presence/state in the reported environment; `NOT_INCLUDED_ON_SERVER` remains unchanged.
  * Must be reconciled against the formal column contract of `SOURCE_INVENTORY.csv` prior to any authorized edit.
* **Version Binding & History Rule:** Bind `sha256` to exact filename/version, preserve prior history without silent overwrite, and execute only under separate explicit authorization.

---

## 2. Axis 2 — Operational Symlink Independence, Configurable Path Resolution & Symlink Disposition (Option A)
* **Objective:** Align with Section A.1 and `ENV-05` of `Raw Data Policy v1.0` so workflows do not depend on any repository symlink or silent fallback.
* **Configurable Path & Explicit Halt Rule:**
  * Do **not** hardcode device-specific Termux paths (`~/storage/downloads/...`) inside Git-versioned scripts.
  * Supply the path via an environment variable or local out-of-Git configuration file.
  * Halt immediately with an explicit error if unset or missing—with **no** dependency on or fallback to the repository symlink or a guessed path.
* **Operational Verification Criteria:**
  1. Read target path from an explicit environment variable or out-of-Git local configuration (preserving normal Android/Termux storage mappings such as `~/storage/downloads`);
  2. Fail explicitly on missing/invalid configuration or absent target, with **no** dependency on or fallback to the repository symlink or guessed path;
  3. Verify that the configured target exists, is readable, and is a regular file (evaluated on the final resolved path in execution tests so valid Android/Termux mappings are not rejected, while confirming it does not resolve through the repository symlink), and that expected filename (`incident_gas_transmission_gathering_jan2010_present.zip`), byte size (`2,304,737`), and `SHA-256` (`68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782`) match the approved reference identity before processing.
* **Separation from Physical Symlink Disposition:** Decoupling workflows, deciding symlink disposition (retain/modify/remove), and executing physical symlink changes are three independent decisions.

---

## 3. Acceptance Scope under G01
`G01` remains unresolved pending: (1) formal `SOURCE_INVENTORY.csv` contract reconciliation and any authorized structured update; (2) operational workflow independence meeting the verification criteria; (3) explicit approved disposition for repository symlinks; and (4) separate recording of protective-controls observations and evidence limitations.
