# TP-Cause — ENV-01 Source Archive Binary Integrity Evidence

**Record status:** OWNER-PROVIDED LOCAL VERIFICATION EVIDENCE — NOT A G01 PASS  
**Date:** 2026-11-27  
**Reference environment:** ENV-01 (user-reported Termux Downloads archive)  
**File:** `incident_gas_transmission_gathering_jan2010_present.zip`

---

## 1. Reported verification result

The owner supplied local Termux verification results for the reference archive in the Downloads location:

| Check | Reported result |
|---|---|
| File type / accessibility | Regular file; readable |
| File size | 2,304,737 bytes |
| ZIP SHA-256 | `68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782` |
| ZIP integrity test | Passed |
| Internal members | PDF and TXT members reported intact |

The corresponding TXT-member size and digest recorded in the audit evidence are 6,954,199 bytes and `3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05`, respectively.

## 2. Evidence classification and limitations

- This record captures owner-provided local verification output; the GitHub connector did not independently access or recompute the local Downloads file.
- The result establishes the reported integrity of the ENV-01 reference archive at the time of the local check.
- It does not establish that the repository-root ZIP entry is valid. The repository-root entry was separately reported as `SYMLINK_BROKEN`, while `01_Raw_Data/incident_gas_transmission_gathering_jan2010_present.zip` was reported `ABSENT`.
- It does not reconcile `SOURCE_INVENTORY.csv` semantics, prove script independence from CWD, or authorize copying the raw archive into Git.
- It does not verify the contents or hashes of the two untracked Batch ZIP files.

## 3. Governance boundary

The raw PHMSA archive and audit ZIPs remain excluded from Git. This evidence record contains metadata only and does not embed or publish the source archive.

- `G01-A`: binary identity evidence is reported and cross-checked against recorded values; repository/manifest reconciliation remains separate.
- `G01-C`: path and symlink state remains unresolved at the overall-gate level.
- `G01 Overall`: `UNRESOLVED`.
- `MDM`: `NOT AUTHORIZED`; `Training`: `STOPPED`.

No data archive, Batch ZIP, script, manifest, or symlink was modified or added by this record.
