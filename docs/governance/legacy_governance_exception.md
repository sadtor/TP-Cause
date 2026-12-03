# Legacy Governance Exception — Historical Private ZIP Blobs

**Status:** Approved Phase A cleanup record  
**Scope:** Development branch `feat/mdm-v1.1-gate-aware-primary-set-a`  
**Created under:** Owner approval `OWNER APPROVAL — PHASE A ONLY`

## Purpose

The PHMSA source archive was historically committed under `data/private_source/`. A provenance audit established that the same PHMSA archive content is present in the frozen `main` ref and the frozen `v1.0-retrospective-audit` tag. Removing those historical objects would require rewriting protected history, which is expressly prohibited.

This exception documents that historical condition. It does **not** authorize new binary commits or publication of raw archives.

## Historical PHMSA archive identity

- Expected archive size: `2,304,737` bytes
- Archive SHA-256: `68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782`
- ZIP member: `incident_gas_transmission_gathering_jan2010_present.txt`
- Member size: `6,954,199` bytes
- Member SHA-256: `3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05`
- Git blob SHA-1 recorded for the duplicate PHMSA ZIP paths: `93fcd368e041892c7e2d14c89e12c0b49a21ac70`

## Protected references — do not rewrite

- `main`: `34b8f5646404aa64e5d97269b6447affdd872292`
- `v1.0-retrospective-audit`: `3f0ae550de04fb905252e8eaac692c8290d63edb`
- Historical introduction commit: `51aec0f717f9776ae9db002d67d2642f841d3665`

The Phase A cleanup removes private-source ZIPs from the development branch HEAD only. Historical objects remain reachable through existing commits and frozen refs. No force-push, history rewrite, merge, or update to either protected ref is permitted.

## Development-branch cleanup

The following private-source ZIP entries were present in the development branch inventory at the start of Phase A and are removed from its current HEAD:

| Path | Size (bytes) | Git blob SHA-1 |
|---|---:|---|
| `data/private_source/incident_gas_transmission_gathering_jan2010_present.zip` | 2,304,737 | `93fcd368e041892c7e2d14c89e12c0b49a21ac70` |
| `data/private_source/incident_gas_transmission_gathering_jan2010_present (2).zip` | 2,304,737 | `93fcd368e041892c7e2d14c89e12c0b49a21ac70` |
| `data/private_source/tp_cause_audit_DF_batch3.zip` | 45,246 | `8721c69120a2609866a10d41c07d168d803bd213` |
| `data/private_source/tp_cause_audit_batch1_unmatched18.zip` | 2,079 | `19c1245f65d2752338b91cb76bf78ecb1a30eb20` |

The audit ZIPs are listed by repository path, size, and Git blob identity only; their internal contents and cryptographic archive digests are not asserted by this record.

## Future workflow source policy

The real-data workflow must:
1. Prefer the owner-managed, externally pinned `PHMSA_LOCKED_ARCHIVE_URL` GitHub Actions secret.
2. Use official PHMSA live endpoints only as a download fallback when the pinned endpoint is unavailable; any downloaded bytes must still pass the exact locked archive and member size/SHA-256 checks.
3. Fail closed on any identity mismatch and strictly decode the verified member using `cp1252`.
4. Keep the temporary archive under `$RUNNER_TEMP` and remove it after the job's processing step.
5. Never read a repository-staged raw archive or upload raw archives in workflow artifacts/logs.

The `.gitignore` rule `data/private_source/*.zip` prevents future ZIP additions in this directory from being tracked by default. Existing tracked ZIPs must be explicitly removed from the development branch index.

## Limitations

This exception does not claim that the frozen refs are free of historical private binary objects. It records that the project deliberately preserves those immutable refs while preventing continued distribution from the active development branch.

## Owner-approved Phase A scope exception — frozen Layer 1 ZIP dependencies

**Decision:** Accepted for Phase A closure on 2026-12-03.  
**Disposition:** Historical/frozen Layer 1 dependencies are explicitly out of scope for Phase A cleanup. This exception does not authorize edits to Layer 1 files.

The Owner accepts the Reviewer 2 recommendation that the following residual ZIP references remain as historical, frozen Layer 1 material and are not Phase A blockers:

- `05_Scripts/other_audit_scripts/reconcile_layer1_unified_v4_3.py` and `v4_4.py`;
- `05_Scripts/reconcile_layer1_unified_v4_5.py`, `v4_6.py`, and `v4_7.py`;
- `02_Batch_Inputs/PLACEHOLDER_BATCH_INPUTS.txt`;
- `08_Documentation/README.md`;
- `08_Documentation/methodology_and_decisions/SOURCE_INVENTORY.csv`.

These files retain historical input paths and instructions for the legacy Layer 1 reconciliation / clean-room workflow. They are not to be edited, deleted, or refactored under Phase A. This is a scope exception, not a claim that the historical scripts can execute without their documented ZIP inputs.

For Phase A scope purposes, these identified legacy ZIP references are excluded from the active MDM v1.1 / Layer 2–3 execution path. The successful real-data MDM v1.1 rerun and its verified output artifact remain the evidence for the active execution. This exception does not waive the separate requirement to verify the identity and integrity of any raw PHMSA source used by an active workflow; it only scopes out the listed legacy Layer 1 batch/audit ZIP dependencies.

### A5 preservation and future authorization boundary

- No changes are authorized to `05_Scripts/`, `02_Batch_Inputs/`, or `08_Documentation/` legacy Layer 1 files under Phase A.
- No changes are authorized to Layer 1 code, workflows, `main`, or the frozen tag.
- The exception does not authorize adding any ZIP binary to the development branch or publishing raw archives in artifacts.
- Any future cleanup, migration, or retirement of these legacy dependencies requires separate owner authorization in a later phase.

### Workflow SHA identity note

For run `47139062511`, the retained evidence is recorded by source and certainty, not collapsed into a single inferred SHA pair:

1. Earlier audit notes recorded `107098ea7cbee7d85adf00d5e6a337c5a6e0131e` as a triggering SHA and `5bb247efcdb5b753eca3ce2e29c6b318988a5dd6` as a checkout SHA. The latest-attempt log retrieved in the subsequent audit did not reproduce that pair; it is retained only as an earlier, unconfirmed observation.
2. The latest-attempt job log shows branch-ref checkout input `refs/heads/feat/mdm-v1.1-gate-aware-primary-set-a` and displays `b8a594ea514ff44cadb5342986c68b1eac6e22ed` in the job header. The latter was not independently resolved as the final checked-out commit, and the log did not provide a `git rev-parse HEAD` confirmation.
3. Accordingly, no assertion is made that the successful run checked out the wrong branch or the wrong commit. The precise resolved checkout SHA remains unverified from retained evidence. Pinning `${{ github.sha }}` and logging `git rev-parse HEAD` are deferred to a separately authorized later phase; no workflow edit is part of Phase A closure.

