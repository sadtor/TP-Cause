# TP-Cause G01 — Manifest Semantics and Path Integrity Owner Decision

**Document Status:** `OWNER DECISION RECORD — GOVERNANCE & DESIGN BASELINE (NO EXECUTION AUTHORIZATION IMPLIED)`  
**Date:** 2026-11-27  
**Baseline:** `Layer 1 = LOCKED` | `Layer 2 = SPEC COMMITTED — 57d459f` | `G04 Temporal Re-audit = COMPLETED & OWNER-ACCEPTED` | `G04 Overall = UNRESOLVED`  
**Non-Authorization Boundary:** Policy approvals in this document establish governance principles and design requirements only. No modification to `SOURCE_INVENTORY.csv`, symlinks, scripts, or repository commits is authorized without separate explicit execution authorization.

---

## 1. Sub-Gate Decisions & Technical Requirements

### `G01-B` — Manifest Column Semantics (`APPROVED — OPTION B AS DESIGN`)
* Record verified reference binary identity (`2,304,737` bytes; `SHA-256: 68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782`) in `bytes` and `sha256` even when absent from server/repository, subject to:
  1. Preserving `status = NOT_INCLUDED_ON_SERVER` unchanged;
  2. Defining `bytes` and `sha256` explicitly as reference binary identity, not server/repository presence;
  3. Documenting column semantics formally in manifest documentation;
  4. Recording reference location and verification date where schema supports it;
  5. Performing zero edits to `SOURCE_INVENTORY.csv` until separate execution authorization is granted.

### `G01-C` — Symlink & Path State (`LSTAT EVIDENCE REQUIRED`)
* Both `01_Raw_Data/incident_gas_transmission_gathering_jan2010_present.zip` and repository-root `incident_gas_transmission_gathering_jan2010_present.zip` must be classified independently using `lstat` (`ABSENT`, `REGULAR_FILE`, `SYMLINK_VALID`, `SYMLINK_BROKEN`, `OTHER`), recording symlink targets without repairing or replacing them.

### `G01-D` — Script Independence from `CWD` (`DESIGN REQUIREMENT APPROVED`)
* Input data path must be explicit and configurable via environment variable or out-of-Git local configuration; implicit `CWD` resolution and automatic fallback to repository symlinks are prohibited; missing configuration, missing/unreadable file, or binary identity mismatch must trigger explicit fail-fast halt.
* Completion of `G01-D` depends on static/design verification across operational scripts, not policy approval alone.

---

## 2. Sub-Gate Posture
* `G01-A`: `PASS — REPORTED AND CROSS-CHECKED`
* `G01-B`: `APPROVED — DESIGN ONLY (OPTION B)`
* `G01-C`: Technical state subsequently established via `lstat` (`SYMLINK_BROKEN` at repo root; `ABSENT` in `01_Raw_Data/`)
* `G01-D`: `DESIGN REQUIREMENT APPROVED` (static evidence confirms `FAIL` in inspected scripts)
* `G01 Overall`: `UNRESOLVED`
