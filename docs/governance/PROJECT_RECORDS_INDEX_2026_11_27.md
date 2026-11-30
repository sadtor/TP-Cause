# TP-Cause — Project Governance & Audit Records Index (2026-11-27)

- `docs/layer2/IO_GUARD_CONTRACT_v1_0.md` — historical design baseline; superseded for implementation behavior by `docs/layer2/IO_GUARD_CONTRACT_v1_1.md` — `OWNER-APPROVED v1.1 AMENDMENT`


**Document Status:** CONSOLIDATION INDEX — GOVERNANCE RECORD ONLY  
**Base Commit:** `57d459f67a5759883292b0a5c2864436d5224ccd` (`docs/layer2-approved-spec-v1`)  
**Consolidation Branch:** `docs/project-records-consolidation-2026-11-27`  
**Non-Authorization Boundary:** This index and the records listed here do not pass G01 or G04 overall and do not authorize MDM construction, model fitting, CV execution, calibration fitting, conformal score fitting, SHAP computation, training, or changes to raw data, source scripts, manifests, symlinks, or Layer 1.

---

## 1. Consolidated Gate & Project Posture (2026-11-27)

| Component / Gate | Recorded Status | Notes |
| :--- | :--- | :--- |
| `Layer 1` | `LOCKED` | Immutable baseline; merged into `main` at `534177f` |
| `Layer 2` | `SPEC COMMITTED — 57d459f` | Design specification plus owner-approved methodology addendum on this consolidation branch |
| `G01 — Overall` | `UNRESOLVED` | Priority 2-A through 2-D static reviews completed for the 10 scoped scripts; inspected-script findings do not establish full gate passage |
| `G01-A` (Binary Identity) | `PASS — REPORTED AND CROSS-CHECKED` | Matched against recorded audit expectations |
| `G01-B` (Manifest Semantics) | `APPROVED — DESIGN ONLY` | Option B approved as design; no edit to `SOURCE_INVENTORY.csv` authorized |
| `G01-C` (Symlink & Path State) | `BROKEN SYMLINK CONFIRMED` | Repo-root raw ZIP is a broken symlink; root batch ZIPs are regular files; path reconciliation remains open |
| `G01-D` (Script Independence) | `FAIL — INSPECTED SCRIPTS` | CWD dependency, pinned-source digest enforcement, symlink/path safeguards, and/or output-side-effect gaps remain in inspected scripts |
| `G04 — Temporal Descriptive Re-audit` | `COMPLETED & OWNER-ACCEPTED` | Re-audited on `IYEAR` across approved splits and four expanding-window folds |
| `G04 — Overall` | `UNRESOLVED` | Descriptive re-audit accepted; overall gate is not declared passed |
| `Raw CAUSE Mapping Approval` | `OWNER-APPROVED — METHODOLOGY ADDENDUM` | Exact eight raw strings and fixed indices 0–7 recorded; implementation remains pending |
| `Mondrian Insufficient-Support Policy` | `OWNER-APPROVED — METHODOLOGY ADDENDUM` | Split-CP quantile and `UNAVAILABLE` / `LOW_SUPPORT_WARNING` / `AVAILABLE` reporting rules recorded |
| `Model Design Matrix (MDM)` | `DESIGN APPROVED — SPEC COMPLETE; PRIMARY SET A v1.0 OWNER-APPROVED / LOCKED (33 FIELDS)` | Layer 1 v4.9 identity tuple registered and verified; exact ordered 33-field Primary Set A locked by owner subject to field-specific conditions; eight E7/E8 children and two parents remain Conditional Set A; implementation/materialization remains NOT AUTHORIZED |
| `Training` | `STOPPED` | No model fitting or training authorized |
| `Empirical Validation` | `PENDING` | No empirical model validation authorized |

---

## 2. Repository-Tracked Documentation Already in the Layer 2 Specification Commit

- `docs/governance/CHANGE_RECORD_LAYER1_v4_9.md`
- `docs/governance/CHANGE_RECORD_TEMPLATE.md`
- `docs/governance/LAYER1_LOCK_RECORD_v4_9.md`
- `docs/governance/METHODOLOGY_CLARIFICATION_CV_v1_0.md`
- `docs/governance/REVIEW_AND_LAYER1_LOCK.md`
- `docs/governance/VERSIONING_AND_IMMUTABILITY.md`
- `docs/layer2/LAYER2_DESIGN_AND_AUDIT_SPEC_v1_0.md`
- `docs/layer2/MDM_DESIGN_SPEC_v1_0.md` — `DESIGN APPROVED — SPEC COMPLETE; PRIMARY SET A v1.0 OWNER-APPROVED / LOCKED (33 FIELDS); DESIGN ONLY`

## 3. Audit & Decision Records Consolidated in This Branch

- `docs/governance/OWNER_DECISION_G01_G04.md` — `DECISION PROPOSED — NO NEW EXECUTION AUTHORIZATION IMPLIED`
- `docs/governance/METHODOLOGY_DECISIONS_L2_v1_0.md` — `OWNER-APPROVED — GOVERNANCE ADDENDUM; NO MDM/TRAINING AUTHORIZATION`
- `docs/audits/G04_TEMPORAL_DESCRIPTIVE_REAUDIT.md` — `COMPLETED & OWNER-ACCEPTED`
- `docs/audits/LAYER1_V4_9_OUTPUT_IDENTITY_AND_PRIMARY_SET_A_LOCK.md` — `READ-ONLY v4.9 OUTPUT IDENTITY AUDIT; OWNER-APPROVED PRIMARY SET A v1.0 LOCK (33 FIELDS); NO EXECUTION AUTHORITY`
- `docs/audits/G01_MANIFEST_PATH_INTEGRITY_DECISION.md` — `OWNER DECISION RECORD — DESIGN ONLY`
- `docs/audits/MANIFEST_SYMLINK_PROPOSAL_DRAFT_R3.md` — `DRAFT r3 — REVIEWER-APPROVED DESIGN`
- `docs/audits/G01_AUDIT_PROGRESS_HANDOVER.md` — `FINALIZED (WITH PRIORITY 1 ADDENDUM)`
- `docs/audits/G01_PRIORITY_2A_RECONCILER_V4_9_STATIC_AUDIT.md` — `READ-ONLY STATIC AUDIT FINDINGS; RECONCILER ONLY`
- `docs/audits/ENV01_SOURCE_ARCHIVE_INTEGRITY_EVIDENCE.md` — `OWNER-PROVIDED LOCAL VERIFICATION EVIDENCE`
- `docs/audits/G01_PRIORITY_2A_V2_4_GENERATOR_STATIC_AUDIT.md` — `READ-ONLY STATIC AUDIT FINDINGS; V2.4 GENERATOR ONLY`
- `docs/audits/G01_PRIORITY_2B_V2_3_LEGACY_GENERATOR_STATIC_AUDIT.md` — `READ-ONLY STATIC AUDIT FINDINGS; LEGACY V2.3 GENERATOR`
- `docs/audits/G01_PRIORITY_2C_V4_5_V4_6_VALVE_STATIC_AUDIT.md` — `READ-ONLY STATIC AUDIT FINDINGS; V4.5, V4.6, VALVE AUDIT`
- `docs/audits/G01_PRIORITY_2D_V4_7_V4_3_V4_4_V2_2_STATIC_AUDIT.md` — `READ-ONLY STATIC AUDIT FINDINGS; V4.7, V4.3, V4.4, V2.2`
- `docs/audits/G01_PRIORITY_3_EXECUTION_CONTRACT_DRAFT.md` — `DRAFT — OWNER REVIEW REQUIRED — DESIGN ONLY`

## 4. Prior Out-of-Repository Governance Records

The following records are referenced by their recorded status only. Their full text has not been reconstructed; it will be added only if recovered verbatim from original records.

| Document | Recorded Status |
|---|---|
| `Raw Data Policy v1.0` | `OWNER-RECORDED` |
| `Restore Drill Protocol v1.0` | `RATIFIED` (`Restore Drill — Core = COMPLETED — CORE RECOVERABILITY & BINARY INTEGRITY VERIFIED`) |
| `Data Provenance Record v1.0` | `REVIEWER-ACCEPTED` |
| `Addendum v1.0` | `RATIFIED` |
| `Governance Record v1.0` | `APPROVED FOR OWNER RECORDING` (not yet owner-recorded) |

## 5. Audit Coverage Boundary

Priority 2-A through Priority 2-D static reviews are complete for the 10 script files listed in the G01 handover. Separate audit records cover the v4.9/v2.4 pair, v2.3, v4.5/v4.6/Valve Audit, and v4.7/v4.3/v4.4/v2.2.

G01-D remains `FAIL — INSPECTED SCRIPTS` because the reviewed scripts retain CWD-dependent paths, lack demonstrated pinned-source digest enforcement and explicit symlink/path safeguards, and/or have output side effects. The Priority 3 shared source-identity/path/execution contract remains a design draft and is not approved for implementation.

G01 overall remains `UNRESOLVED`. ENV-01 archive integrity is recorded as owner-provided local verification evidence, not as independent GitHub-side verification.

## 6. Excluded Artifacts (Not Tracked in Git)

Per `Raw Data Policy v1.0`, raw PHMSA archives and untracked root ZIPs (`incident_gas_transmission_gathering_jan2010_present.zip`, `tp_cause_audit_batch1.zip`, and `tp_cause_audit_batch2_ABC_v2.zip`) are explicitly excluded from Git commits.

## 7. Layer 2 Methodology Addendum (2026-11-27)

`docs/governance/METHODOLOGY_DECISIONS_L2_v1_0.md` records the owner-approved exact eight-class CAUSE mapping and fixed class indices, Train-only temporal-OOF calibration protocol, Split/Mondrian conformal quantile and support labels, RAPS/ACI restrictions, model-specific SHAP output spaces, and the standard-library-only Layer 2 I/O guard architecture.

The addendum explicitly amends the specified calibration and SHAP clauses of the parent Layer 2 specification; all other temporal and feature-governance decisions remain unchanged. It does not authorize MDM, fitting, CV execution, calibration fitting, conformal score fitting, SHAP computation, or training. G01 and G04 Overall remain UNRESOLVED.

## 8. IO Guard Contract v1.0 — Design Only

`docs/layer2/IO_GUARD_CONTRACT_v1_0.md` records the final design-only I/O boundary: generic artifact identity specifications, fail-closed path and symlink rules, same-open-file-object ZIP verification, exact in-memory member validation, and atomic no-replace output publication with an explicit `allowed_output_root`.

The v1.0 baseline sets defensive ZIP limits of 64 MiB maximum member size and 25.0 maximum member compression ratio. v1.1 preserves those limits and amends no-overwrite publication to support the two documented strategies. The ratio is defined using ZIP member metadata (`file_size / compress_size`); whole-archive-size divisions are not treated as member compression ratios. The exact raw PHMSA TXT member path remains unestablished in the ENV-01 evidence and must be obtained from an authoritative record before a future member-read call.

Layer 2 output directories are restricted to a local POSIX-capable filesystem; Android shared/FUSE storage is excluded. Under v1.1, the hard-link strategy is preferred, with POSIX exclusive-create as a bounded fallback when hard links are absent or positively unsupported.

At the time this contract was committed, it was a documentation/design record only and implementation/execution were not authorized. The subsequent, separately recorded Owner Authorization in Section 9 supersedes that initial implementation hold only within its expressly limited scope. It does not pass G01 or G04 Overall; Training remains STOPPED; Empirical Validation remains PENDING.


## 9. Owner Authorization — Limited IO Guard Implementation (2026-11-28)

**Authorization source:** Direct instruction from the TP-Cause Owner in the project conversation on 2026-11-28.  
**Approved design:** `docs/layer2/IO_GUARD_CONTRACT_v1_0.md` (documentation commit `7a348db2feb782088d3c8cf372f815b462a6230c`; full contract blob SHA `4ca31a558f9aab5e8206eaa01621753c11dc65a5`).  
**Authorization type:** LIMITED IMPLEMENTATION AND SYNTHETIC-TEST EXECUTION ONLY.

### Authorized scope

1. Correct the malformed literal `\\n` at the beginning of this index and record this authorization.
2. Create isolated branch `feat/layer2-io-guard-v1` from exact commit `95d84820c2494a5dbb0d910eaf5030472cc4da07`.
3. Implement only:
   - `src/tp_cause/io_guard.py`, strictly against IO Guard Contract v1.0 and using Python standard library only;
   - `tests/test_io_guard.py`, covering T01–T30;
   - an empty `src/tp_cause/__init__.py` only if required for package imports.
4. Execute T01–T30 only on synthetic files in isolated temporary directories. Record Python/runtime and filesystem details where available.

### Explicit exclusions and continuing prohibitions

This authorization does not permit reading, modifying, or otherwise touching the raw PHMSA archive, locked Layer 1 v4.9 artifacts, production manifests, or repository symlinks. It does not authorize changes to `main`, pull-request merging, or any other files beyond the three paths expressly listed above.

MDM materialization, preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, and Training remain **NOT AUTHORIZED / STOPPED**. G01 Overall and G04 Overall remain **UNRESOLVED**. Passing synthetic IO Guard tests does not establish G01 passage or authorize analytical execution.

**Review handoff:** After implementation and synthetic tests, report commit hashes, exact changed-file inventory, test results, and implementation summary for independent Reviewer #2 review. No MDM materialization may begin on the basis of this authorization or test report alone.


## 10. IO Guard Implementation and Synthetic Acceptance Test Record (2026-11-28)

**Implementation branch:** `feat/layer2-io-guard-v1`  
**Exact base:** `95d84820c2494a5dbb0d910eaf5030472cc4da07`  
**Final implementation commit:** `c03d9554c814880a37799c2b1d12ae518582f83d` — `src/tp_cause/io_guard.py`  
**Final test-suite commit:** `0afd76c085adadf39603d33268e0de7c3073116c` — `tests/test_io_guard.py`

| File | Git blob SHA | SHA-256 |
|---|---|---|
| `src/tp_cause/io_guard.py` | `167c3728c64e0d1fabd507f289480e719a7ed45d` | `95894c262e3353593f3fa1870d27beb04d7790b39e4bced8f2155ea50ae1491e` |
| `tests/test_io_guard.py` | `dde3bedf5f5573c7cfee589957eafe111e3d511f` | `5ea41f1de7edc8d37e9e86681fe07e5cf6be4f45e032e0cf25bd68ee4f15d2e1` |

**Test result:** `30 passed / 30 total; 0 failed; 0 skipped`.  
**Execution command:** `python -m unittest discover -s /tmp/tp_cause_guard_work/tests -v`  
**Runtime:** Python `3.13.5`; Linux `x86_64`; temporary test filesystem reported as `overlay`.  
**Fixture isolation:** Every test created its own `TemporaryDirectory(prefix="tp-cause-io-guard-")`. All files and ZIPs were synthetic. No PHMSA archive, Layer 1 v4.9 artifact, production manifest, or repository symlink was read or modified. No GitHub Actions/CI run is claimed.

**Synthetic edge-case notes:** T10 used synthetic directory/FIFO/socket objects and mocked character-device metadata without opening a real device node. T20 intentionally created duplicate ZIP member names. T23 used patched synthetic ZIP central-directory metadata to exercise the 64 MiB cap without allocating a 64 MiB fixture. T24 used synthetic highly compressible content. T29 simulated a destination-creation race at the hard-link boundary. T30 simulated an unsupported hard-link primitive. These tests establish only the tested local synthetic behaviors; they do not establish G01 or G04 passage.

**Implementation summary:** Standard-library-only immutable artifact/audit records; typed fail-closed exceptions; explicit argument/environment/JSON path precedence; repository symlink-component checks and external-symlink restrictions; regular-file descriptor verification with bounded SHA-256 streaming and observable metadata rechecks; same-open-file-object ZIP identity/member validation; exact duplicate-safe member selection; ZIP member size and `file_size / compress_size` ratio limits; in-memory member reads; and atomic hard-link no-replace output publication with final-object verification. Output publication requires an explicit absolute `repository_root` so protected-path enforcement cannot silently be bypassed by omission; repository-internal destinations are rejected. The resolver returns the resolved `Path` together with its `IOAuditRecord`; ZIP member reads return bytes together with their audit record. Failure exceptions carry structured failure audit records.

**Package initialization:** No `src/tp_cause/__init__.py` was added. The test module explicitly inserts the `src` directory into `sys.path`, and the tested Python 3.13 runtime supports the package as a namespace package. No package initializer was necessary for the authorized test/import path.

**Current governance boundary:** Implementation and synthetic acceptance tests are complete on the isolated feature branch, pending independent Reviewer #2 review. `main` remains unchanged; no merge or PR merge was performed. G01 Overall and G04 Overall remain `UNRESOLVED`; MDM materialization, preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, and Training remain `NOT AUTHORIZED / STOPPED`. Reviewer #2 acceptance and any later owner decision are required before considering the next project phase.


## 11. IO Guard Contract v1.1 Amendment and Termux Portability Record (2026-11-28)

**Owner authorization:** Direct Owner approval in the project conversation on 2026-11-28 authorizes the v1.1 contract amendment, bounded implementation/test updates, and synthetic T01–T30 testing on `feat/layer2-io-guard-v1`. No merge or `main` change is authorized.

**Contract versioning:** `docs/layer2/IO_GUARD_CONTRACT_v1_0.md` is retained unchanged as the historical baseline. `docs/layer2/IO_GUARD_CONTRACT_v1_1.md` supersedes it for implementation behavior and records:
- `hard_link_no_replace`: atomic publication of an already-complete file;
- `posix_exclusive_create`: atomic no-overwrite creation, without all-or-nothing visibility to concurrent readers during the write;
- required `O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW` flags and fail-closed behavior if unavailable/unsupported;
- cleanup after secondary-strategy write/sync failure only when destination `lstat` and still-open descriptor `fstat` match by `(st_dev, st_ino)`;
- no automatic fallback on `EPERM` unless the specific error can be positively identified as unsupported hard-link operation;
- successful audit records identify the actual strategy in `IOAuditRecord.details["publication_method"]`;
- `resolve_configured_path(...)` returns `tuple[Path, IOAuditRecord]`.

**Historical Termux test run — preserved, not overwritten:** Owner-supplied Termux output from the pre-v1.1 implementation reported `Ran 30 tests`, `28 passed`, and `2 errors`. T29 errored in test setup at `real_link = os.link`; T30 errored at the implementation call to `os.link`. Both raised `AttributeError: module 'os' has no attribute 'link'`. This establishes that `os.link` was unavailable in that Termux Python environment. It does not establish why it was unavailable; SELinux or any other specific cause is not asserted. This historical result is retained alongside, and is not substituted by, later v1.1 test results.

**Implementation/test update scope:** Only `src/tp_cause/io_guard.py`, `tests/test_io_guard.py`, the new v1.1 contract, and this governance index are in scope. All tests must remain synthetic-only and use isolated temporary directories. The owner authorization does not permit touching the PHMSA archive, Layer 1 v4.9 artifacts, production manifests, repository symlinks, or `main`.

**Continuing governance boundary:** MDM materialization, preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, and Training remain `NOT AUTHORIZED / STOPPED`. G01 Overall and G04 Overall remain `UNRESOLVED`. Passing synthetic tests does not establish G01 or G04 passage or authorize empirical analysis.


## 12. IO Guard v1.1 Implementation Update and Validation Status (2026-11-28)

**Final source update commit:** `7e4a1619677abbf52d88033d7c1fabbdfc684f14`  
**Final test-suite update commit:** `073c5ea6576c4448702a29ab70cf3cbdc092d76c`  
**Contract v1.1 creation/update commits:** `22fb6f8d3eecf0e0c0242b656692220f58a94582`, `92ab365547d5cbdb0c80511e479fdd7e242622e2`  
**Governance index amendment commit:** `9ca5ea2b53bcebe509e43671910c7bf8d431fd39` (this Section 12 is a subsequent index update).

**Final Git blob identities:**
- `src/tp_cause/io_guard.py`: `7b3b87f34721a23d38cc39c3a896a9960026ed7b`
- `tests/test_io_guard.py`: `c7d17f7ef853ffec74a24ac7eb71ed1f50412ea0`
- `docs/layer2/IO_GUARD_CONTRACT_v1_1.md`: `73e13bfcb1914676f771c6c6ec601e02a5dc0f82`

**Implementation changes:** `IOAuditRecord.details` is now a structured dictionary; successful output records identify `hard_link_no_replace` or `posix_exclusive_create`. The hard-link path treats `FileExistsError` as terminal and only falls back on missing `os.link` or positively identified `ENOTSUP/EOPNOTSUPP`; `EPERM` fails closed. The secondary path requires effective `O_WRONLY`, `O_CREAT`, `O_EXCL`, and `O_NOFOLLOW`, keeps the descriptor open through write and `fsync`, and checks `(st_dev, st_ino)` before failure cleanup. Tests T29–T30 now cover both strategies, competing destination creation, missing/unsupported flags, `EPERM`, write-failure cleanup, and preservation of a replacement file.

**Linux synthetic test execution:** PENDING — no v1.1 Linux T01–T30 run is claimed in this record. The current connected GitHub interface permitted branch/file operations but did not provide an execution runner, and this environment had no network-resolvable local Git checkout. The updated suite must be run with `python3 -m unittest discover -s tests -p "test_io_guard.py" -v` on a Linux checkout before claiming implementation validation. The historical Termux 28-pass/2-error result in Section 11 remains unchanged.

**Branch protection check:** At the latest GitHub comparison, `feat/layer2-io-guard-v1` was 50 commits ahead and 0 behind `main`; the comparison base was `534177f7f52895523743399eea30b40f403ad426`. No merge or PR merge was performed. This comparison does not imply test passage.

**Continuing governance boundary:** The code and test updates are committed but validation is pending. Reviewer #2 source-level review remains required. MDM materialization, preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, and Training remain `NOT AUTHORIZED / STOPPED`; G01 Overall and G04 Overall remain `UNRESOLVED`.

## 13. IO Guard v1.1 Reviewer #2 Source-Level Review and Termux Validation (2026-11-28)

**Owner authorization:** Direct Owner instruction in the project conversation on 2026-11-28 authorizes this governance-index update on `feat/layer2-io-guard-v1` only. `main` must remain unchanged; no merge or PR merge is authorized.

**Termux v1.1 synthetic validation — PASS (Owner-supplied execution evidence):**
- Command: `python3 -m unittest discover -s tests -p "test_io_guard.py" -v`
- Result: `Ran 30 tests in 0.342s — OK`; 30 passed, 0 failed, 0 errors.
- The owner-provided terminal transcript shows fetch and fast-forward pull of `feat/layer2-io-guard-v1` from the remote branch reported as `4eaecbd` before the test run.
- T01–T30 passed on the owner's Termux environment. The v1.1 suite exercises the `posix_exclusive_create` path and associated fail-closed boundaries.
- Evidence is owner-supplied terminal output; this record does not claim independent reproduction by the governance auditor.
- The historical pre-v1.1 Termux result of 28 passed / 2 errors remains preserved in Section 11 and is not overwritten or reclassified.

**Reviewer #2 source-level review — PASS (Reviewer verdict supplied by Owner):**
Reviewer #2 reported `PASS — SOURCE-LEVEL REVIEW COMPLETE` for `src/tp_cause/io_guard.py` and `tests/test_io_guard.py` v1.1. The supplied review reports standard-library-only implementation; path-component `lstat()` symlink checks; open-descriptor/`fstat()` consistency; same-file-object ZIP verification; exact member matching; bounded in-memory decompression; member compression-ratio calculation with zero-size guard; two-tier no-overwrite publication; fail-closed `EPERM` handling; inode-identity-checked cleanup; and `publication_method` audit reporting. The review also reports T29–T30 coverage of fallback, races, unsupported flags, `EPERM`, cleanup, and replacement-file preservation.

**Three minor non-blocking Reviewer #2 notes (no v1.1 patch requested):**
1. `safe_write_output` prohibits all repository-internal destinations. Future Layer 2 / MDM outputs must therefore use an external output root outside the repository (for example, `~/tp_cause_outputs/`).
2. `ExpectedArtifactSpec.member_name` checks non-empty string but does not lexically reject leading slash or `..`; Reviewer #2 considers this non-exploitable in the current exact-match, no-extraction ZIP-read design.
3. The `except BaseException` cleanup handler in `posix_exclusive_create` wraps `KeyboardInterrupt` / `SystemExit` after cleanup; Reviewer #2 accepts this for v1.1.

**Remaining validation gate — Linux T01–T30: PENDING.**
A Linux run on a Linux filesystem is still required to exercise the native `hard_link_no_replace` (`os.link`) path without mocks. No Linux v1.1 T01–T30 pass is claimed by this entry. Until that run is recorded, IO Guard v1.1 is not fully closed.

**Governance boundary — unchanged:**
- `main` remains unchanged; no merge or PR merge is authorized or performed by this update.
- G01 Overall and G04 Overall remain `UNRESOLVED`.
- MDM materialization, preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, and Training remain **NOT AUTHORIZED / STOPPED**.
- This record logs the supplied Termux test evidence and Reviewer #2 verdict; it does not independently reproduce the tests or replace the outstanding Linux validation.


## 14. IO Guard v1.1 GitHub Actions Linux Synthetic Validation (2026-11-28)

**Owner authorization:** Direct Owner authorization in the project conversation on 2026-11-28 permitted adding and pushing the branch-scoped GitHub Actions workflow, triggering and inspecting the Linux synthetic run, and recording the verified result here. `main` must remain unchanged; no merge is authorized. All ML execution prohibitions remain in force.

**Workflow:** `.github/workflows/io-guard-synthetic-tests.yml`  
**Final workflow commit:** `f38255226c11177ea375a5349929f33639f10a26`  
**Final workflow blob SHA:** `534b65a9e217a0f1a1c631e6b672a7da9ccce05e`  
**Trigger:** `push` restricted to `feat/layer2-io-guard-v1` and the three paths `src/tp_cause/io_guard.py`, `tests/test_io_guard.py`, and the workflow file itself. No `workflow_dispatch` trigger was added.  
**Permissions:** `contents: read` only.  
**Test command:** `python3 -m unittest discover -s tests -p "test_io_guard.py" -v`.

**Initial run — successful but superseded for scope assurance:** Run `46129055614`, commit `95329173d06cb93f1aebd456c801a47330212b66`, completed with conclusion `success`; logs showed 30/30 tests passed in 0.043s on Ubuntu 26.04.1. The initial workflow used a full repository checkout. A subsequent read-only Git tree inspection established that the branch contains tracked Layer-1-related files; therefore the full checkout materialized tracked repository content beyond the narrowly authorized test scope, although the test command did not execute those files. This initial run is retained transparently but is not relied upon as the final scope-restricted validation.

**Final scope-restricted Linux run — PASS:** The workflow was amended to use `actions/checkout@v4` with `filter: blob:none`, non-cone sparse checkout limited to `src/tp_cause/io_guard.py` and `tests/test_io_guard.py`, and no other checkout paths. The amended workflow was pushed in commit `f38255226c11177ea375a5349929f33639f10a26`. GitHub Actions run ID: `46129102310`; event: `push`; branch: `feat/layer2-io-guard-v1`; run conclusion: `success`; job conclusion: `success`. The retrieved job log confirms Ubuntu `26.04.1`, all tests T01–T30 individually marked `ok`, and `Ran 30 tests in 0.039s — OK`. The executed command was exactly the test command stated above. No PHMSA archive, Layer-1 artifact, production manifest, or external secret was included in the sparse checkout scope; the run executed only the synthetic IO Guard suite.

**Validation interpretation:** Together with the owner-supplied Termux v1.1 result (30/30) and Reviewer #2 source-level PASS recorded in Section 13, the scope-restricted Ubuntu run closes the outstanding cross-environment T01–T30 synthetic test gate for IO Guard v1.1. This is a technical validation conclusion limited to the inspected source, test suite, workflow commit, and observed run logs; it does not prove all possible filesystem/race/security properties.

**Governance boundary — unchanged:**
- No merge or PR merge was performed or authorized.
- `main` was not the target of either workflow commit or the governance-index update.
- G01 Overall and G04 Overall remain `UNRESOLVED`.
- MDM materialization, preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, and Training remain **NOT AUTHORIZED / STOPPED**.
- Passing IO Guard synthetic tests does not authorize MDM materialization or any empirical/ML execution.


## 15. MDM Builder v1 — Synthetic-Only Implementation and Validation (2026-11-28)

**Owner authorization:** Direct Owner authorization in the project conversation on 2026-11-28 permits the isolated MDM Builder implementation and synthetic testing only. Real PHMSA archive access/materialization and all downstream preprocessing/ML execution remain prohibited.

**Branch lineage:** `feat/layer2-mdm-builder-v1` was already present on the remote when this authorized execution began, at `e8504a480202fd24b9fa9810b96c1f1a7c964351`. It was not recreated or reset. GitHub compare confirms the branch's merge base is exactly the Owner-specified base `70acabb49f3fdc48a020df9391e1f4c8c8d72764`, with zero commits behind that base. The final source/test/workflow commit before this index update is `c6f30f23b723c26b87b5ea26d3e33ea4a2e9dd57`. The source-profile record was then clarified in commit `2171c45adf1a1f724e7afd437f777947446f9bf4`.

**Changed files relative to the specified base (five files; no Layer-1 or raw-data changes):**
- `.github/workflows/mdm-builder-synthetic-tests.yml` — branch/path-scoped, read-only GitHub Actions workflow; `actions/checkout@v4` uses `filter: blob:none` and sparse-checkout of only the canonical class map, IO Guard, MDM Builder, and synthetic test file.
- `config/class_index_map.json` — the single version-controlled eight-class `CAUSE` mapping artifact.
- `docs/governance/MDM_BUILDER_V1_AUTHORIZATION_AND_SOURCE_PROFILE.md` — owner authorization, source-profile evidence attribution, implementation constraints, and review boundary.
- `src/tp_cause/mdm_builder.py` — synthetic-capable builder, schema/feature lock, target mapping, four-state missingness, temporal assignment, leakage controls, manifest/artifact digests, IO Guard v1.1 archive-read and output-write integration.
- `tests/test_mdm_builder.py` — isolated synthetic acceptance suite.

**Important source-profile evidence boundary:** The read-only Termux `zipfile -l` listing supplied by the Owner verifies only the root-level member name `incident_gas_transmission_gathering_jan2010_present.txt` and uncompressed size `6,954,199` bytes. Archive size `2,304,737`, archive SHA-256 `68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782`, and member SHA-256 `3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05` remain attributed to prior source-identity records, not the ZIP listing. See `MDM_BUILDER_V1_AUTHORIZATION_AND_SOURCE_PROFILE.md`.

**Implementation safeguards:**
- The locked 33-field Primary Set A is implemented; all 10 E7/E8 fields remain excluded from the primary baseline.
- Four row-level Primary Set A missingness states are implemented. `ELIGIBLE_BUT_BLANK` is preserved. No Primary Set A structural-N/A rule is assumed; attempted overrides fail closed. Nonblank values require explicit field-specific validators before they can be classified `OBSERVED_VALID`; synthetic validators do not establish production domain rules.
- The builder validates the canonical semantic SHA-256 of the single `config/class_index_map.json` mapping; it does not maintain a second class-order constant.
- Temporal split assignment and leakage exclusions are covered by synthetic tests.
- Synthetic ZIP ingestion calls IO Guard v1.1 `read_verified_zip_member`; the manifest records the observed member size, SHA-256, verification status, and timestamp. External output emission calls `safe_write_output`. No raw PHMSA ZIP or Layer 1 artifact was accessed by this execution.
- No preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training was performed.

**Final synthetic CI validation — PASS:** GitHub Actions run `46132383864`, branch `feat/layer2-mdm-builder-v1`, source/test commit `c6f30f23b723c26b87b5ea26d3e33ea4a2e9dd57`, conclusion `success`; job `140940170522`, conclusion `success`. The job log confirms sparse checkout with `filter=blob:none`, execution of `python3 -m unittest discover -s tests -p "test_mdm_builder.py" -v`, all 18 tests marked `ok`, and `Ran 18 tests in 0.016s — OK`. Run URL: https://github.com/sadtor/TP-Cause/actions/runs/46132383864.

**Review status:** Implementation and synthetic testing are complete for handoff. Reviewer #2 source-level review is **PENDING**. Synthetic CI passage is not an independent code review and does not authorize real-data use.

**Governance boundary — unchanged:**
- `main` remains at `534177f7f52895523743399eea30b40f403ad426`; compare confirms the feature branch has zero commits behind main and no merge has occurred. No PR merge is authorized or performed.
- No raw PHMSA archive or locked Layer 1 v4.9 artifact was accessed or materialized.
- Real `MDM Materialization`, `Preprocessing`, `CV`, `Calibration`, `Conformal`, `SHAP`, and `Training` remain **NOT AUTHORIZED / STOPPED**.
- G01 Overall and G04 Overall remain **UNRESOLVED**.


## 16. MDM Builder v1 — Reviewer #2 Remediation (2026-11-28)

**Owner authorization:** The Owner directly authorized one bounded remediation pass on the existing `feat/layer2-mdm-builder-v1` branch after Reviewer #2 reported `PASS (SYNTHETIC BUILDER PHASE) — BLOCKED FOR REAL-DATA MATERIALIZATION`. Scope is limited to code, synthetic tests, branch-scoped synthetic CI, and governance documentation. No raw PHMSA archive or Layer 1 v4.9 output artifact access/materialization is authorized.

**Remediation commits (sequential updates on the existing branch):**
- Builder source update: `af1ab2e8cd34f6d8784711251a608c0a74d65eae`; source blob `26f234ca9cb0c3e47227035866e14a48c878df2a`.
- Synthetic test update: `c7d7334c9be184ec39d602950304148e1c642794`; test blob `183fd5ed456af867412eb6e6e1db74ece89dffac`.
- Explicit `unittest.mock` import correction: `60e44055f7baf294d0bf032b90f0289c7bc3296a`; final test blob `f5a31d4dfa819236da6e5b6d114ce6d947e08637`.
- Authorization/source-profile record update: `e8626b8cba2de66ddd66af17f4696f33a9d5e497`; final record blob `62eeb71808404db3cf05ab2d919e5d066bb14662`.

**Technical changes:**
1. `build_from_archive` now accepts explicit delimiter and encoding arguments. Strict mode is pinned to tab-delimited, `cp1252`, `QUOTE_NONE`, matching the version-controlled Layer 1 v4.9 raw parser source. Alternate strict settings fail before archive I/O.
2. Strict mode requires callable validators for all 33 Primary Set A fields before consuming the row iterable; an all-blank field cannot bypass registration.
3. Strict partition counts are reconciled for all five partitions from the owner-accepted G04 audit: Train 985; Validation 377; Test_1 247; Test_2 374; Partial_2026 88.
4. The manifest records the Conditional Set A candidate-policy version/status, candidate parent-child relationships, Layer 1 v4.9 lock and primary/follow-up validation provenance, and parser profile. The manifest explicitly does not certify executable gate definitions.
5. Non-empty structural-N/A overrides are rejected before row iteration; output paths use `pathlib.Path`.
6. Missingness CSV serialization is documented: blank CSV cells retain the explicit `ELIGIBLE_BUT_BLANK` state; no structural-N/A inference is made.

**Synthetic test additions:** CP1252 tab-delimited ZIP ingestion; parser and provenance manifest assertions; all-blank/missing-validator strict rejection; separate Test_1 and Test_2 count-mismatch rejection; early structural-N/A rejection; strict parser-profile override rejection. The synthetic suite must be rerun in CI before validation can be claimed.

**Evidence boundaries:** The parser settings are read from the version-controlled Layer 1 v4.9 source script; temporal counts are read from `docs/audits/G04_TEMPORAL_DESCRIPTIVE_REAUDIT.md`; Layer 1 provenance values are copied from `docs/audits/LAYER1_V4_9_OUTPUT_IDENTITY_AND_PRIMARY_SET_A_LOCK.md`. This remediation did not read or re-hash raw PHMSA or Layer 1 output artifacts. It does not establish production field-domain validators.

**Validation status:** GitHub Actions for the updated source/test commits is pending inspection at the time this entry is authored. No test passage is claimed until the final run and job logs are retrieved. Owner-side Termux re-execution is not yet reported.

**Continuing governance boundary — unchanged:**
- `main` remains unchanged; no merge or PR merge was performed or authorized.
- Raw PHMSA archive and Layer 1 v4.9 output artifacts remain untouched.
- Production validators for the 33 fields remain a separate prerequisite and must be evidenced against the approved schema/Layer 1 material, never guessed.
- Real-data MDM materialization, preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, and training remain **NOT AUTHORIZED / STOPPED**.
- G01 Overall and G04 Overall remain **UNRESOLVED**.


## 17. MDM Builder v1 — Remediation CI Closure and Remaining Gates (2026-11-28)

**Final source/test state:**
- `src/tp_cause/mdm_builder.py`: final blob `586ff8461fdf984947bb4c6b149dd6e59d094494`; source update commit `f44285ecc663e274e0e29300eef665879c2f28e6`.
- `tests/test_mdm_builder.py`: final blob `01ae17ea1cd4420eb64353812ae6c7bcee42f65a`; final test update commit `c214c58aeba962dcc2757ec354bdbd6cf40257b5`.
- `docs/governance/MDM_BUILDER_V1_AUTHORIZATION_AND_SOURCE_PROFILE.md`: validation record update commit `e9984de178f8c9b45867fd60aad17ce4bd9dc19b`; final blob `62b2185c934690df7a8b1862e6551cf0e3ab50c3`.
- Four files are within the remediation scope: builder source, synthetic tests, MDM authorization/source-profile record, and this governance index. The workflow definition, class map, IO Guard, Layer 1, raw data, and `main` were not changed.

**Final Linux synthetic validation — PASS:**
- GitHub Actions run `46180098877`; URL: https://github.com/sadtor/TP-Cause/actions/runs/46180098877
- Tested commit: `c214c58aeba962dcc2757ec354bdbd6cf40257b5`; job ID `141087487899`.
- Runner: Ubuntu `26.04.1`; branch: `feat/layer2-mdm-builder-v1`.
- Sparse checkout used `filter: blob:none` and only the canonical class map, IO Guard, MDM Builder, and synthetic test file.
- Command: `python3 -m unittest discover -s tests -p "test_mdm_builder.py" -v`.
- Retrieved job log: all 23 tests individually `ok`; `Ran 23 tests in 0.591s — OK`; job and run conclusions `success`.

**Earlier failed CI attempts — disclosed, not reclassified:** Runs `46179925930`, `46179967618`, `46179984452`, and `46180095334` failed while integrating the patch. Their retrieved logs exposed the missing `Path` import, double-escaped tab/newline literals in the new TSV fixture, and a missing explicit `unittest.mock` import. The defects were corrected in subsequent commits; the final successful run validates the corrected source/test state. No failed run is represented as passing.

**Owner-side Termux status:** The prior 18/18 result predates this remediation. No post-remediation Termux result has been supplied yet; do not claim cross-environment validation for the patched Builder until that evidence is received.

**Reviewer #2 remediation disposition:** The three source-level blockers are addressed in code and covered by synthetic tests:
1. Strict archive parser uses explicit delimiter/encoding pinned to the Layer 1 v4.9 parser source: tab, `cp1252`, `QUOTE_NONE`; strict mode rejects alternate settings before archive I/O.
2. Strict mode checks callable validator registration for all 33 Primary Set A fields before row iteration, including the all-blank-column bypass case.
3. Strict mode reconciles all five locked partition counts: Train 985; Validation 377; Test_1 247; Test_2 374; Partial_2026 88.

The manifest records Conditional Set A policy identifier `LAYER1_V4_9_E7_E8_CANDIDATE_RELATIONSHIPS_ONLY`, candidate parent-child relationships with explicit non-executable status, Layer 1 v4.9 lock/primary/follow-up run and artifact provenance, and parser profile. The minor structural-N/A timing and path-joining findings are also corrected. The None/empty CSV equivalence is documented with explicit `ELIGIBLE_BUT_BLANK` state retention.

**Production validator gate remains OPEN:** Callable registration is not equivalent to correct domain validation. The 33 production field validators must still be derived and justified from the authoritative PHMSA F7100.2 schema and approved Layer 1 evidence, never guessed. No real-data materialization may proceed until that separate design/review gate is completed and separately authorized by the Owner.

**Governance boundary — unchanged:**
- `main` remains unchanged; no merge or PR merge was performed or authorized.
- No raw PHMSA archive or Layer 1 v4.9 output artifact was accessed/materialized by this remediation.
- Real-data MDM materialization, preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, and training remain **NOT AUTHORIZED / STOPPED**.
- G01 Overall and G04 Overall remain **UNRESOLVED**.


## 18. MDM Builder v1 — Final Expected/Observed Provenance Separation and Validation (2026-11-28)

**Final code/test identities after the last manifest refinement:**
- `src/tp_cause/mdm_builder.py`: blob `974ba6a53119c464576cc99c09388c41e841bac8`; update commit `aa0ebf5a6a1aaf8359bdaaf6d7577157e063a5be`.
- `tests/test_mdm_builder.py`: blob `42fd9e29116b04f9f3f5874d53c01db76b0b7a78`; update commit `0e378f7e0e5a9265d578b282096dccb6bbf1f99e`.

**Manifest distinction:** `locked_source_parsing_profile` describes the required parser contract, not an observed parser execution for row-only builds. `phmsa_source_profile` records expected PHMSA archive/member identity and provenance attribution, marked `EXPECTED_SOURCE_IDENTITY_PROFILE_NOT_RUNTIME_VERIFIED_BY_THIS_BUILD`. Archive builds separately record the actual `source_identity.parsing_profile` and IO Guard verification audit. This prevents synthetic fixture metadata from being mistaken for a verified PHMSA source. Expected archive/member digests remain attributed to prior records and were not re-hashed in this patch.

**Final post-refinement Linux synthetic validation — PASS:**
- GitHub Actions run `46180265251`; URL: https://github.com/sadtor/TP-Cause/actions/runs/46180265251
- Tested commit `0e378f7e0e5a9265d578b282096dccb6bbf1f99e`; job `141088002354`.
- Ubuntu `26.04.1`, sparse checkout with `filter: blob:none`, limited to the canonical map, IO Guard, MDM Builder, and synthetic test file.
- Command: `python3 -m unittest discover -s tests -p "test_mdm_builder.py" -v`.
- Retrieved log: all 23 tests `ok`; `Ran 23 tests in 0.369s — OK`; run/job conclusion `success`.

**Additional transient failure:** Run `46180254477` failed because T17 still asserted the pre-refinement manifest key. The test was corrected to assert `locked_source_parsing_profile` and the explicit PHMSA expected-profile status; the final run above passed. Earlier integration failures and their corrections remain documented in Sections 16–17 and the authorization/source-profile record.

**Validation boundary:** Linux synthetic acceptance is closed for the final source/test commit. Post-remediation Termux evidence remains pending. Production-domain validator definitions remain a separate unresolved prerequisite. No real-data or downstream ML execution is authorized.


## 19. MDM Builder v1 — Post-Remediation Code Gate Closure (2026-11-28)

**Owner-supplied cross-environment evidence:**
- Termux command: `python3 -m unittest discover -s tests -p "test_mdm_builder.py" -v`.
- Result: all 23 tests passed; `Ran 23 tests in 3.083s — OK`.
- The same owner-supplied terminal output included the complete `build_from_archive` / `write_build` tail and the complete T17–T22 test tail.
- Reviewer #2 issued: **`PASS — POST-REMEDIATION SOURCE-LEVEL REVIEW COMPLETE`**, confirming inspection of `mdm_builder.py`, `test_mdm_builder.py`, `class_index_map.json`, and the provenance records.
- Linux CI remains independently recorded in Section 18: run `46180265251`, 23/23 in 0.369s, tested commit `0e378f7e0e5a9265d578b282096dccb6bbf1f99e`.

**Disposition:** The MDM Builder v1 synthetic code gate is **CLOSED / PASS** across Linux CI, owner-supplied Termux execution, and Reviewer #2 post-remediation source-level review. This closure applies only to the synthetic Builder implementation and its source-level controls. It does not validate production field-domain semantics.

**Repository state at this review:** feature branch `feat/layer2-mdm-builder-v1` was at `ef49bfa067f282959a0a1d8f1eba824b5574fb1e) before this index-only update. `main` was independently read as `534177f7f52895523743399eea30b40f403ad426`. No merge or PR merge was performed or authorized. This update changes only this governance index on the feature branch.

**Continuing boundary:** Production validators for the 33 Primary Set A fields remain the only identified technical prerequisite before real-data MDM materialization. Real-data materialization and all downstream ML execution remain **NOT AUTHORIZED / STOPPED**. G01 Overall and G04 Overall remain **UNRESOLVED**.

## 20. Read-Only Inventory — Existing Layer 1 v4.9 Documentation for Primary Set A Domains (2026-11-28)

**Owner authorization and scope:** This is the authorized read-only inventory of tracked Layer 1 v4.9 audit/specification documentation. No raw PHMSA ZIP, Layer 1 validation artifact, output matrix, manifest artifact, or other Layer 1 data output was opened or materialized. No code, data, or Layer 1 file was changed. The inventory is documentary, not a substitute for checking the official PHMSA F7100.2 Rev 9-2023 Data Fields specification.

**Tracked documentation inspected:**
1. `docs/audits/LAYER1_V4_9_OUTPUT_IDENTITY_AND_PRIMARY_SET_A_LOCK.md` — blob `3f723e9967141f7a463af168bb68d50bb3724b09`.
2. `docs/governance/CHANGE_RECORD_LAYER1_v4_9.md` — blob `982fa364147fc2579235598814e1834b162b68f8`.
3. `docs/governance/LAYER1_LOCK_RECORD_v4_9.md` — blob `05c608985c23c7115ab156982b764c61a6856696`.
4. `docs/audits/G01_PRIORITY_2A_RECONCILER_V4_9_STATIC_AUDIT.md` — blob `d66d5a2ad311a1a5769bab3be00a597bbd1da232`.
5. `docs/audits/G01_PRIORITY_2A_V2_4_GENERATOR_STATIC_AUDIT.md` — the v4.9 Batch Generator v2.4 static-audit record.

The v4.9 Change Record and lock/identity record document field selection, leakage exclusions, temporal assumptions, and selected missingness/gate decisions. The static audit records explicitly state that controlled vocabularies and field semantics were not validated against the official PHMSA form. No inspected document supplies a complete per-field production type, accepted-value domain, normalization, and invalid-value contract for any of the 33 Primary Set A fields.

**Field-by-field inventory:**

| Primary Set A field | Existing tracked documentary evidence | Validator-spec disposition |
|---|---|---|
| `COMMODITY_RELEASED_TYPE` | Field membership/order only; no accepted values documented | F7100.2 evidence required |
| `ON_OFF_SHORE` | Field membership/order only; no exact code/value set documented | F7100.2 evidence required |
| `ONSHORE_STATE_ABBREVIATION` | Name indicates a state-abbreviation field; no accepted-code list or normalization rule documented | F7100.2 evidence required |
| `FEDERAL` | Field membership/order only; no accepted values documented | F7100.2 evidence required |
| `LOCATION_TYPE` | Field membership/order only; no controlled vocabulary documented | F7100.2 evidence required |
| `CROSSING` | Field membership/order only; no accepted values or type contract documented | F7100.2 evidence required |
| `BRIDGE_CROSSING_IND` | Indicator-like name only; no exact token set documented | F7100.2 evidence required |
| `BRIDGE_TYPE` | Field membership/order only; no controlled vocabulary documented | F7100.2 evidence required |
| `RAILROAD_CROSSING_IND` | Indicator-like name only; no exact token set documented | F7100.2 evidence required |
| `RAILROAD_TYPE` | Field membership/order only; no controlled vocabulary documented | F7100.2 evidence required |
| `ROAD_CROSSING_IND` | Indicator-like name only; no exact token set documented | F7100.2 evidence required |
| `ROAD_TYPE` | Field membership/order only; no controlled vocabulary documented | F7100.2 evidence required |
| `WATER_CROSSING_IND` | Indicator-like name only; no exact token set documented | F7100.2 evidence required |
| `WATER_TYPE` | Field membership/order only; no controlled vocabulary documented | F7100.2 evidence required |
| `WATER_DEPTH` | Field membership/order only; no unit, numeric format, bounds, or sentinel contract documented | F7100.2 evidence required |
| `WATER_SUBTYPE` | Field membership/order only; no controlled vocabulary documented | F7100.2 evidence required |
| `CROSSING_100_FEET` | Field membership/order only; no type or accepted values documented | F7100.2 evidence required |
| `OFF_WATER_DEPTH` | Field membership/order only; no unit, numeric format, bounds, or sentinel contract documented | F7100.2 evidence required |
| `OFF_ACCIDENT_ORIGIN` | Field membership/order only; no controlled vocabulary documented | F7100.2 evidence required |
| `OFFSHORE_STATE_ABBREVIATION` | Name indicates a state-abbreviation field; no accepted-code list or normalization rule documented | F7100.2 evidence required |
| `OFFSHORE_COUNTY_NAME` | Field membership/order only; no string/domain or blank/sentinel contract documented | F7100.2 evidence required |
| `OCS_TYPE` | Field membership/order only; no controlled vocabulary documented | F7100.2 evidence required |
| `OFF_AREA_ACCIDENT_TYPE` | Field membership/order only; no controlled vocabulary documented | F7100.2 evidence required |
| `PIPE_FACILITY_TYPE` | Field membership/order only; no controlled vocabulary documented | F7100.2 evidence required |
| `SYSTEM_PART_INVOLVED` | Field membership/order only; no controlled vocabulary documented | F7100.2 evidence required |
| `CLASS_LOCATION_TYPE` | Field membership/order only; no controlled vocabulary documented | F7100.2 evidence required |
| `COULD_BE_HCA` | One missing value is discussed in the Primary Set A lock record; it must retain its typed missingness state. No accepted nonblank values are documented | F7100.2 evidence required |
| `DETERMINATION_METHOD` | Lock record documents 158 populated / 1 eligible blank among 159 records; no accepted nonblank values are documented | F7100.2 evidence required |
| `PIR_RADIUS` | Owner accepts inclusion under an explicit pre-incident asset-specification assumption; two blanks remain eligible-but-blank. No unit, numeric format, bounds, or sentinel domain is documented | F7100.2 evidence required |
| `MOP_PSIG` | Owner accepts inclusion under an explicit pre-incident asset-specification assumption. No unit/precision/range/sentinel contract is documented in the inspected records | F7100.2 evidence required |
| `PRESSURE_RESTRICTION_IND` | Indicator-like name only; no exact token set documented | F7100.2 evidence required |
| `PIPELINE_FUNCTION` | `TYPE C GATHERING` is documented as an observed unseen temporal category first appearing in 2022; complete allowed vocabulary and normalization rules are not documented | F7100.2 evidence required |
| `SCADA_IN_PLACE_IND` | Indicator-like name only; no exact token set documented | F7100.2 evidence required |

**Inventory result:** **0/33 complete production domain contracts** are evidenced in the inspected tracked Layer 1 v4.9 documentation. Seven fields have limited documentary clues (the two state-abbreviation names, `COULD_BE_HCA`, `DETERMINATION_METHOD`, `PIR_RADIUS`, `MOP_PSIG`, and `PIPELINE_FUNCTION`), but none of those clues is sufficient to define a production validator. The other 26 fields have only locked membership/order or a field-name-level hint in the inspected documents. Field names, common industry conventions, examples, and assumptions must not be promoted into accepted-value rules.

**Important distinction:** The v4.9 Change Record documents E7/E8 parent-child candidate semantics for Conditional Set A, including eligible parent values `INTERNAL_INSPECTION_IND == NO` and `OPERATION_COMPLICATIONS_IND == YES`. Those two parent fields and the eight children are excluded from Primary Set A; those rules must not be reused as validators for the 33 primary fields. The Change Record also states that the v4.9 static review did not validate all controlled vocabularies against the authoritative form.

**Recommended next design-only step:** Obtain the official PHMSA **F7100.2 Rev 9-2023 Data Fields PDF** through an explicitly approved source path, then create `docs/layer2/PRIMARY_SET_A_VALIDATOR_SPEC_v1_0.md`. For each of the 33 fields, record exact source page/field identifier, declared type, allowed values/ranges, units, normalization, blank/sentinel semantics, invalid-value behavior, and whether Layer 1 v4.9 records an additional transformation or anomaly rule. Mark unresolved items `EVIDENCE_REQUIRED`; do not infer domains. Reviewer #2 should independently review the completed specification before any validator implementation is considered.

**Governance boundary:** This inventory did not inspect the raw PHMSA ZIP or Layer 1 output artifacts and made no changes to Layer 1. It does not authorize access to the PDF if doing so requires opening the raw archive or a Layer 1 output artifact; it does not authorize real-data MDM materialization or any preprocessing/CV/calibration/conformal/SHAP/model fitting/training. All remain **NOT AUTHORIZED / STOPPED**. G01 Overall and G04 Overall remain **UNRESOLVED**.


## 21. Primary Set A Validator Specification v1.0 — Stage 1 Evidence-First Draft (2026-11-29)

**Owner authorization and scope:** Stage 1 was directly authorized on `feat/layer2-mdm-builder-v1`, starting from HEAD `bfb227cfa7449da3395dfd9fc831085e4a17b204`. The branch was verified identical to that base before work began. The work was limited to creating a design-only evidence-first validator specification for the 33 owner-locked Primary Set A fields and recording this source/commit identity. No validator code was implemented.

**Verified public PHMSA Data Fields PDF identity:**
- Official public ZIP source URL: `https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/data_statistics/pipeline/incident_gas_transmission_gathering_jan2010_present.zip`
- PDF member name: `Gas Transmission and Gathering Incident PHMSA F7100.2 Rev 9-2023 Data fields.pdf`
- Attached file: `phmsa_public_f7100_2_data_fields.pdf`
- Size: `613271` bytes.
- SHA-256: `7b44a4b598da94946f414d04398665c6af29c107273b43fe3bd609b9f666a9a7`.
- Form: PHMSA F 7100.2, Rev. 9/2023; approval printed 9/26/2023; 22 pages.
- The attached PDF's size and SHA-256 were independently measured/checked against the owner-supplied values. The ZIP itself was not independently downloaded in this work.

**Stage 1 specification artifact:**
- Path: `docs/layer2/PRIMARY_SET_A_VALIDATOR_SPEC_v1_0.md`
- Creation commit: `365d89d992d4467888024042cfe370f5efd82bb4`
- Final blob SHA after creation: `528d29620b2e2817936686bb426cdf1ff1540a57`
- Status: **STAGE 1 DESIGN DRAFT — EVIDENCE-FIRST; NOT IMPLEMENTATION-READY; PENDING REVIEWER #2 STAGE 2 REVIEW**.
- The document records all 33 fields in the exact locked order, with archetype, PDF page/question, form-level evidence, blank policy, historical-compatibility disposition, unresolved evidence flags, and a pre-registered Stage 3 serialization-question checklist.
- It explicitly preserves `ELIGIBLE_BUT_BLANK`, limits validators to nonblank values, does not guess tokens, numeric bounds, state/county vocabularies, or multi-select delimiters, and records the Train-only Stage 3 limitation: observed Train serialization conventions do not establish exhaustive post-2017 vocabulary.
- `OFF_ACCIDENT_ORIGIN` is explicitly marked `CONTEXTUAL_MAPPING_ONLY` / `EVIDENCE_REQUIRED`: B13 shows the origin choices, but the exact annotated overlay label is not visible in the PDF.
- `PIR_RADIUS` and separate `NOT_FLAMMABLE_IND`, `WATER_DEPTH` Unknown choice without a separate overlay indicator, and multi-select `RAILROAD_TYPE` / `ROAD_TYPE` are explicitly distinguished.

**Historical crosswalk:** The specification incorporates the previously sampled 2011, 2014, 2020, 2022 and Rev. 9/2023 form comparisons. It labels known changes `HISTORICAL_COMPATIBILITY_UNVERIFIED` and does not claim a complete version census or exact portal-effective dates.

**Evidence boundary:** Only the attached public PHMSA Data Fields PDF was inspected for this Stage 1 work. No PHMSA incident TXT data, public or local, was accessed or materialized. Neither uploaded/local incident archive nor any Layer 1 v4.9 data artifact was accessed. The PDF is a form with annotated field overlays, not a tabular export data dictionary; literal TSV serialization remains unresolved.

**Repository state and verification:**
- Starting feature-branch HEAD: `bfb227cfa7449da3395dfd9fc831085e4a17b204`.
- Specification creation commit: `365d89d992d4467888024042cfe370f5efd82bb4`.
- This index update is a separate commit and follows the specification creation commit.
- `main` was compared with `534177f7f52895523743399eea30b40f403ad426` and was identical at verification.
- No merge or PR merge was performed.

**Disposition:** Stage 1 draft committed for Reviewer #2 Stage 2 review. Production-ready validators remain **0/33**. No Stage 3 data audit, validator implementation, real-data MDM materialization, preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training is authorized. All downstream ML execution remains **NOT AUTHORIZED / STOPPED**. G01 Overall and G04 Overall remain **UNRESOLVED**.

## 22. Primary Set A Validator Specification — Stage 2 Review and Proposed Stage 3 Boundary (2026-11-29)

### 22.1 Reviewer #2 Stage 2 disposition

**Owner-reported independent review result:** The Owner reports that Reviewer #2 completed the independent line-by-line Stage 2 technical review of `docs/layer2/PRIMARY_SET_A_VALIDATOR_SPEC_v1_0.md`, blob `528d29620b2e2817936686bb426cdf1ff1540a57`, associated with Stage 1 commit `1d9ed2d52becc10b7ce66b1d76773d32659bb76d), and issued:

**`PASS — STAGE 2 DESIGN REVIEW COMPLETE`**  
**Reported findings:** No Stage 1 edits required.

This index records the verdict as Owner-reported review evidence; the independent review artifact or detailed Reviewer #2 comments were not separately retrieved in this update. The Stage 2 PASS closes review of the design draft only. It does not certify production validators, authorize Stage 3 data access, or authorize implementation.

### 22.2 Stage 3 proposal — purpose and exact scope

**Status: PROPOSED FOR OWNER REVIEW — NOT AUTHORIZED / NOT EXECUTED.**

Purpose: perform a read-only, descriptive audit of observed source serialization conventions in the locked Train partition only, to answer the pre-registered questions in Section 4 of `PRIMARY_SET_A_VALIDATOR_SPEC_v1_0.md`. This is not a domain-validation exercise and must not promote observed values or extrema into exhaustive accepted domains or numeric bounds.

**Proposed row scope:**
- Filter condition: `IYEAR >= 2010 AND IYEAR <= 2017`.
- Expected selected record count: exactly **985**, matching the owner-locked Train partition count. A mismatch is a hard stop; do not broaden, repair, or silently reselect the partition.
- Include all Train rows without filtering on `CAUSE`, report outcome, narrative, report subtype, or feature value.
- Do not inspect or retain any non-Train row's field values. Non-Train rows may be traversed only to locate the Train rows, as explained in the byte-access limitation below.

**Proposed value-column scope — exactly the 33 locked Primary Set A fields:**

`COMMODITY_RELEASED_TYPE`, `ON_OFF_SHORE`, `ONSHORE_STATE_ABBREVIATION`, `FEDERAL`, `LOCATION_TYPE`, `CROSSING`, `BRIDGE_CROSSING_IND`, `BRIDGE_TYPE`, `RAILROAD_CROSSING_IND`, `RAILROAD_TYPE`, `ROAD_CROSSING_IND`, `ROAD_TYPE`, `WATER_CROSSING_IND`, `WATER_TYPE`, `WATER_DEPTH`, `WATER_SUBTYPE`, `CROSSING_100_FEET`, `OFF_WATER_DEPTH`, `OFF_ACCIDENT_ORIGIN`, `OFFSHORE_STATE_ABBREVIATION`, `OFFSHORE_COUNTY_NAME`, `OCS_TYPE`, `OFF_AREA_ACCIDENT_TYPE`, `PIPE_FACILITY_TYPE`, `SYSTEM_PART_INVOLVED`, `CLASS_LOCATION_TYPE`, `COULD_BE_HCA`, `DETERMINATION_METHOD`, `PIR_RADIUS`, `MOP_PSIG`, `PRESSURE_RESTRICTION_IND`, `PIPELINE_FUNCTION`, `SCADA_IN_PLACE_IND`.

**Required partition/parser metadata:**
- `IYEAR`: required to select the Train rows; inspect this field for every traversed record.
- `REPORT_TYPE`: proposed as audit-only stratification metadata, solely to describe whether observed serialization differs across report types within Train. It is not a feature and must not enter the MDM. If the Owner does not approve this additional metadata column, omit report-type comparisons and record that the Stage 3 checklist item concerning original versus supplemental/final reports remains unresolved.

**Explicitly excluded columns and content:**
- No `CAUSE`, `CAUSE_DETAILS`, root-cause derivatives, `NARRATIVE`, identifiers such as `REPORT_NUMBER`, timestamps/dates other than `IYEAR`, or any G/J/K/I-prefix leakage/post-event fields may be inspected as values, used for filtering, or retained.
- `NOT_FLAMMABLE_IND` is outside Primary Set A and is not included in this proposal. Consequently, the audit will not test its row-level relationship with `PIR_RADIUS`; that question remains unresolved unless separately authorized.
- No E7/E8 Conditional Set A parents or children, and no other non-Primary-Set-A feature fields, may be added.
- `OFF_ACCIDENT_ORIGIN` may be summarized as a raw source column if present, but this audit cannot cure the missing annotated overlay or independently establish its B13 semantic mapping.

### 22.3 Source, I/O, and parser controls proposed

1. Use only the official public PHMSA archive source and the exact root-level member `incident_gas_transmission_gathering_jan2010_present.txt`. Do not use either uploaded/local incident archive.
2. Use the existing IO Guard v1.1 contract and `io_guard.read_verified_zip_member` for source/archive identity, exact member selection, ZIP safety limits, same-open-file-object verification, and in-memory member reading. Do not extract the member to disk.
3. Apply the locked Layer 1 v4.9 parser profile exactly: tab delimiter (`\t`), `cp1252` decoding, and `csv.QUOTE_NONE`. Do not infer or auto-detect an alternate delimiter, encoding, quoting mode, or malformed-row repair.
4. Verify the header contains each of the 33 exact locked column names and `IYEAR`; verify `REPORT_TYPE` only if its optional audit-only use is approved. Reject duplicate/missing required headers and inconsistent row widths. Any parser/profile/schema failure is terminal.
5. Keep the audit read-only. Do not invoke `mdm_builder.build_from_archive` or `write_build`, because those are MDM Builder operations and this proposal does not authorize MDM construction or output materialization.
6. Do not write source rows, extracted member bytes, row-level records, or per-incident diagnostics to disk, Git, CI artifacts, or logs. Keep only the minimum aggregate audit results in an Owner-approved external output location, or display them for review without persisting them.

### 22.4 Critical byte-access limitation — explicit Owner decision required

The current IO Guard API `read_verified_zip_member` returns the verified member as a complete in-memory byte string. Therefore, using the required API entails reading the complete TXT member's bytes, including bytes encoding post-2017 records, before the parser can select Train rows.

A parser can restrict **semantic field-value inspection and retention** to the 985 Train records: traverse records to obtain `IYEAR`, then access only the 33 Primary Set A values (and approved `REPORT_TYPE`) for rows with `IYEAR` 2010–2017; discard other row values without logging or retaining them. However, this is not a claim that post-2017 bytes are never read or that non-Train records are never traversed/tokenized.

If the Owner's intended prohibition means that no post-2017 bytes may be read at all, this Stage 3 proposal is incompatible with the required whole-member IO Guard API and must STOP pending a separately reviewed, approved streaming design. Do not bypass IO Guard or silently reinterpret the restriction.

### 22.5 Pre-registered audit outputs and interpretation

For each of the 33 fields, report only aggregate, non-row-level evidence sufficient to answer the registered checklist:
- nonblank and blank counts, preserving the distinction between empty source cells and literal nonblank tokens;
- exact observed categorical/binary/checkbox token strings with counts, including visible whitespace/control-character distinctions in an escaped representation;
- for multi-select fields, observed raw cell patterns and candidate delimiters/ordering only where directly supported by observed cells; do not normalize or split speculatively;
- for numeric fields, observed lexical formats, decimal precision patterns, zero/negative/non-numeric token counts, and descriptive Train-only minima/maxima; do not declare permissible ranges or sentinel semantics from observation alone;
- for state fields, exact observed tokens and counts; for county/parish, aggregate text-format characteristics without declaring a complete geographic vocabulary;
- where approved, cross-tabulate aggregate token counts by `REPORT_TYPE`, without exposing incident-level rows.

Report the denominator and number of blanks for every field. Do not convert blank to `NO`, zero, `N/A`, or `Unknown`. Do not infer unchecked-checkbox semantics from blanks. Preserve `ELIGIBLE_BUT_BLANK` in any later design mapping.

The audit must record each result as one of: directly observed in Train; not observed in Train; unresolved; or blocked by source/schema ambiguity. Absence from Train is not evidence of invalidity. Observed Train categories are not an exhaustive post-2017 vocabulary. Observed numeric extrema are not valid bounds.

### 22.6 Stop conditions, deliverables, and continuing prohibitions

**Immediate stop conditions:** source/member identity or digest mismatch; unsafe ZIP/member profile; missing/duplicate locked header; parser profile mismatch; row-width inconsistency; invalid/unparseable `IYEAR`; selected Train count other than 985; unexpected duplicate or conflicting partition identity; any need to inspect excluded field values; or any request to expand beyond the approved columns/rows.

**Proposed deliverables after separate Stage 3 authorization:** a concise read-only audit record containing source identity and IO Guard audit metadata, parser profile, Train row-count reconciliation, per-field aggregate serialization observations, unresolved questions, and explicit limits. No raw row export, MDM, validator implementation, or model artifact.

**Not authorized by this proposal:** Stage 3 execution or data access; validator code or implementation; real-data MDM materialization; preprocessing/encoding/imputation; CV; model selection/fitting/training; probability calibration; conformal fitting or prediction; SHAP; access to Validation, Test_1, Test_2, or Partial_2026 field values; raw archive extraction; changes to Layer 1 or source data; CI execution; changes to `main`; merge or PR merge.

**Repository state at this update:** The feature branch was verified identical to Stage 1 final commit `1d9ed2d52becc10b7ce66b1d76773d32659bb76d` before this index-only update. `main` was independently compared with `534177f7f52895523743399eea30b40f403ad426` and was identical. This Section 22 update is limited to this governance index on `feat/layer2-mdm-builder-v1`; no merge is authorized.

**Current disposition:** Reviewer #2 Stage 2 design review is recorded as Owner-reported PASS. Stage 3 remains **PROPOSED — AWAITING SEPARATE OWNER AUTHORIZATION**. Production validators remain **0/33**. Real-data MDM and all downstream ML execution remain **NOT AUTHORIZED / STOPPED**. G01 Overall and G04 Overall remain **UNRESOLVED**.


## 23. Owner Authorization and Read-Only Stage 3 Termux Script (2026-11-29)

**Direct Owner decision:** The Owner expressly accepts whole-member byte access through io_guard.read_verified_zip_member, including complete archive/member integrity verification before parsing. The Owner also expressly accepts the csv.DictReader limitation: all row fields are parsed, while for rows whose IYEAR is outside 2010–2017, only IYEAR is semantically inspected; all other parsed values are used only for structural row-width validation and are not semantically interpreted, aggregated, logged, or retained. This distinguishes whole-member byte access, whole-row parsing, structural validation, and Train-only semantic inspection.

**Authorization scope:** Stage 3 Read-Only Train-Only Serialization Audit is authorized on feat/layer2-mdm-builder-v1, starting from exact HEAD a1b2838d05a60017d3e9f7e4b596e8c26c4f3496. The branch was verified identical to that starting commit immediately before the Stage 3 script was added. main was verified identical to 534177f7f52895523743399eea30b40f403ad426; no change to main, merge, or PR merge is authorized.

**Authorized deliverables created:**
- scripts/audits/stage3_train_serialization_audit.py
- Script creation commit: d19ccfa401776d546ee207959cbebb4a32de12bf; bounded diagnostic refinement commit: ed17add833fdeba453bb6cb403362c9bf3aa1318
- Final script Git blob SHA: a49f863a8e67846fd804ca143b90a5a6965d07fe
- Script is read-only and uses only the standard library plus the repository's existing tp_cause.io_guard and static source-profile/Primary Set A constants from tp_cause.mdm_builder. It does not invoke build_from_archive or write_build.

**Script controls and exact scope:**
1. Uses the absolute default archive path /sdcard/Download/incident_gas_transmission_gathering_jan2010_present.zip; an alternate absolute path can be supplied with --archive.
2. Calls io_guard.read_verified_zip_member with the locked PHMSA_SOURCE_PROFILE, including archive size/SHA-256 and exact member name/size/SHA-256, with the IO Guard v1.1 ZIP safety limits (64 MiB member cap; compression ratio 25.0).
3. Decodes using cp1252 and parses with csv.DictReader(delimiter="TAB", quoting=csv.QUOTE_NONE). It rejects duplicate/missing required headers and inconsistent row widths; no auto-detection, repair, extraction, or MDM Builder entry point is used.
4. Inspects IYEAR for every parsed row. For non-Train rows, it does not access or semantically inspect any other field value; parsed non-IYEAR values are used only to detect structural row-width problems and then discarded.
5. For Train rows only (IYEAR 2010–2017), inspects exactly the 33 locked Primary Set A values. It asserts exactly 985 Train rows before printing results.
6. Retains only aggregate counts/token summaries/numeric format summaries and Train-year counts. It does not retain row records, write files, emit per-row diagnostics, or print raw source rows.
7. Reports blank/nonblank denominators, exact categorical/binary/state/county token strings with counts and casing/whitespace characteristics, raw multi-select cell patterns and counts of all observed Unicode punctuation characters as candidate delimiters, without splitting cells, and numeric lexical-format/precision/sign/zero/non-numeric/descriptive-extrema summaries.
8. REPORT_TYPE, REPORT_NUMBER, CAUSE, CAUSE_DETAILS, root-cause derivatives, NARRATIVE, dates other than IYEAR, G/J/K/I leakage fields, Conditional Set A E7/E8 fields, and NOT_FLAMMABLE_IND are excluded. Consequently, the script does not perform report-type stratification, duplicate-identity checks based on REPORT_NUMBER, or any PIR_RADIUS / NOT_FLAMMABLE_IND relationship analysis. OFF_ACCIDENT_ORIGIN is summarized only as a raw column; its B13 mapping remains provisional.
9. Any archive/member identity mismatch, unsafe ZIP, parser/schema/row-width problem, invalid IYEAR, or Train count other than 985 stops the audit without printing aggregate results.

**Execution status:** Script committed and source content re-fetched to confirm its Git blob identity. No PHMSA archive was accessed by the assistant; no Stage 3 data audit was executed; no Termux result, script runtime test, synthetic test, or CI run is claimed. The Owner is to run the script locally and return its aggregate stdout for Reviewer #1 and Reviewer #2 review.

**Continuing prohibitions:** No validator implementation; no Stage 4 specification update before review of Stage 3 output; no real-data MDM materialization; no Layer 1 data artifact access; no preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training. G01 Overall and G04 Overall remain UNRESOLVED. main remains locked at 534177f7f52895523743399eea30b40f403ad426; no merge is authorized.


## 24. Stage 3 Header Contract Remediation — 623 Physical / 621 Named Columns (2026-11-29)

**Owner authorization:** The Owner directly authorized one narrowly scoped Stage 3 parser remediation pass on `feat/layer2-mdm-builder-v1`, starting from `ed8fb84226dd778801e2d5081b4d694976f6a2b7`. `main` remains locked at `534177f7f52895523743399eea30b40f403ad426`; no merge is authorized.

**Prior execution stop:** The Owner reported that the first read-only Stage 3 execution stopped with `RuntimeError: Source header contains duplicate column names`. The Owner further reported that IO Guard v1.1 archive/member identity verification and cp1252 decoding had succeeded, and zero data rows were iterated. These runtime details are recorded as Owner-supplied execution evidence, not independently reproduced here.

**Remediation:** The Stage 3 script now uses positional `csv.reader` with the locked tab delimiter, `cp1252` decoding, and `csv.QUOTE_NONE`. Its header contract follows the Layer 1 v4.9 physical/named distinction:
- Exactly 623 physical header positions.
- Exactly 621 unique nonblank named columns after `.strip()`.
- Exactly two blank/whitespace-only header positions, retained by physical index without invented names.
- Duplicate nonblank names after stripping are rejected.
- `IYEAR` and every one of the 33 locked Primary Set A names must be present in the normalized header and map to one physical position.
- Every data row must contain exactly 623 cells before field access.
- The script inspects the `IYEAR` position for partitioning; only for Train rows (2010–2017) does it index the 33 Primary Set A positions. Non-Train cells are parsed into positional rows by `csv.reader` and width-checked, but no non-`IYEAR` position is semantically inspected, aggregated, logged, or retained.
- IO Guard v1.1, exact archive/member identity checks, the 985-row Train assertion, aggregate-only stdout, and no-file-write behavior remain in place.
- JSON `parser_profile` and `semantic_inspection_boundary` metadata and the script docstring now describe positional `csv.reader` behavior. The 623/621 header counts and unnamed position indices are reported as structural metadata only.

**Changed artifacts and commits:**
- `scripts/audits/stage3_train_serialization_audit.py`: initial positional-parser commit `712d05bbc3f6793498414a59a3c094c82120c54c`; follow-up correction commit `235d526ca7d2eb60c8832ccdb6ed0b885b7f3e6d` restores the literal tab delimiter and 985-row assertion; final blob `d12e1b0598cd19df4a5c53670b92ac1df05fbef4`.
- `tests/test_stage3_train_serialization_audit.py`: creation commit `7f0c658a63d3729e99538e7d4f39e012829a01c6`; whitespace-normalized duplicate-header test commit `208ba3a40ec65b8c0daca07e3b75483c9e39f9ec`; all-required-column positional mapping assertion commit `8fef207f799937a50b2fa1f296a6b930bc9f3f8f`; final blob `0e90bb915a9de7c30de73d493ab4fce99fcfc155`.
- Test coverage includes two unnamed positions, duplicate nonblank names, duplicate `IYEAR`, duplicate Primary Set A names, duplicates revealed after whitespace stripping, whitespace-padded required names, missing required Primary Set A names, exact header width/counts, and short/long ragged rows.
- Synthetic tests only; no real PHMSA archive is used by these tests.

**Validation status:** Source-level diff inspection caught and corrected two defects in the initial positional-parser commit before any real-data rerun: the tab delimiter had been double-escaped, and the 985-row Train assertion had been dropped during parser-block replacement. Follow-up commit `235d526ca7d2eb60c8832ccdb6ed0b885b7f3e6d` corrects both. Synthetic test execution remains pending; no test result is claimed.

**Explicit exclusions and continuing status:** `src/tp_cause/mdm_builder.py` is unchanged. No real-data Stage 3 re-execution is authorized until Reviewer #2 completes source-level review of the patched Stage 3 script. No Stage 4 specification update, validator code, real-data MDM materialization, preprocessing, CV, calibration, conformal fitting, SHAP, or model training is authorized. G01 Overall and G04 Overall remain **UNRESOLVED**. `main` remains unchanged; no merge.


## 25. Stage 3 Synthetic Test Fixture Correction — Whitespace-Normalized Duplicate Header (2026-11-29)

**Owner-reported test result:** On commit `5a57c4998f4285dfb3e6208966b8cd531822d3f9`, the Owner ran:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -p "test_stage3_train_serialization_audit.py" -v
```

The Owner reports 9 tests executed: 8 passed and 1 failed. The failing test was `test_duplicate_after_header_whitespace_stripping_is_rejected`; its `assertRaisesRegex(RuntimeError, "duplicate nonblank")` assertion observed no exception. This is recorded as Owner-supplied Termux evidence, not as a test execution performed by Reviewer #1.

**Root cause:** The test fixture changed the sole `IYEAR` header from `IYEAR` to ` IYEAR `. Since the production validator strips header-name whitespace before duplicate detection, this still produces exactly one normalized `IYEAR` name and is correctly accepted. The fixture therefore tested whitespace-padded valid-name normalization, not a duplicate revealed by normalization. The production header validator's behavior was correct for the supplied fixture; no parser change was warranted.

**Authorized minimal correction:** Under the Owner's direct, narrowly scoped authorization from starting HEAD `5a57c4998f4285dfb3e6208966b8cd531822d3f9`, the test now preserves the original `IYEAR` and replaces one synthetic column name with `" IYEAR "`. After normalization, the two distinct physical header positions collide as `IYEAR`, so `validate_header()` must reject the duplicate. A short comment documents why the fixture preserves the original field.

**Changed artifact:**
- `tests/test_stage3_train_serialization_audit.py`
- Fix commit: `d786c5c6753cde2cf179b172886557a11887df53`
- New test-file blob: `11bd0d3797cf8d87046e93b168d84fba0a3c624d`
- `scripts/audits/stage3_train_serialization_audit.py` was not modified; its blob remains `d12e1b0598cd19df4a5c53670b92ac1df05fbef4`.
- `src/tp_cause/mdm_builder.py` was not modified.

**Validation status:** The corrected synthetic test suite has **not yet been rerun**. No 9/9 PASS is claimed. The Owner must rerun the same synthetic-only command on the updated branch and provide the complete result. This command does not invoke `run_audit()` and does not access the PHMSA archive. After a reported 9/9 result, Reviewer #2 must independently complete source-level review of both the Stage 3 script and its synthetic test file before any real-data Stage 3 re-execution is considered.

**Continuing stop conditions and prohibitions:** Stage 3 real-data execution remains **STOPPED / BLOCKED**. No PHMSA archive was accessed during this remediation. No change to `src/tp_cause/mdm_builder.py`; no Stage 4 update, validator implementation, real-data MDM materialization, preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training. `main` remains locked at `534177f7f52895523743399eea30b40f403ad426`; no merge is authorized.


## 26. Stage 3 Execution Closure and Stage 4 Documentation-Only Revision (2026-11-29)

**Direct Owner authorization:** The Owner accepted Reviewer #1's Stage 3 output-level audit and Reviewer #2's concurrence, and directly authorized (a) Stage 3 governance closure and (b) a documentation-only Stage 4 revision on `feat/layer2-mdm-builder-v1), starting from `c2039e9265462b9158ca260a7b4c3c3cae124c4c`. `main` was to remain at `534177f7f52895523743399eea30b40f403ad426`; no merge was authorized.

### 26.1 Stage 3 execution closure — Owner-supplied Termux evidence

The following execution identity and results are recorded from the complete JSON stdout supplied by the Owner. Reviewer #1 and Reviewer #2 independently reviewed the aggregate output; this is not a claim that either reviewer independently reran the PHMSA archive read.

- Execution status: `COMPLETED_AGGREGATE_ONLY`.
- Script commit context: `c2039e92`; Stage 3 script Git blob: `d12e1b0598cd19df4a5c53670b92ac1df05fbef4`.
- IO Guard v1.1 status: `SUCCESS`. The archive/member identity verification is reported by the IO Guard audit record in the Owner-supplied output; the displayed member SHA-256 is `3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05`, with member size `6,954,199` bytes. The output reports that the expected archive and member identities matched. Reviewer #1 did not independently access the archive.
- Parser: positional `csv.reader`, tab delimiter, `cp1252`, `csv.QUOTE_NONE`.
- Header: exactly 623 physical positions; 621 unique nonblank names after stripping; two unnamed positions at physical indices 621 and 622, preserved structurally without invented names.
- Train selection: exactly 985 records with `IYEAR` 2010–2017. Annual counts: 2010=116; 2011=128; 2012=116; 2013=112; 2014=142; 2015=149; 2016=96; 2017=126.
- Semantic scope: `IYEAR` was checked for every traversed row; only the 33 locked Primary Set A field positions were semantically inspected for Train rows. Non-Train rows were positionally parsed and width-checked, but their non-`IYEAR` values were not semantically inspected, aggregated, logged, or retained.
- Retention: aggregate counts, token summaries, and numeric lexical summaries only; no row-level records were retained or emitted. No files were written by the audit.

**Evidence attribution:** Execution metadata, counts, and digest values above are attributed to the Owner-supplied complete Termux JSON stdout. Reviewer #1 performed an output-level audit and issued “PASS with required corrections”; Reviewer #2 concurred with the Stage 3 positional parser remediation and reviewed the aggregate output. These reviews do not constitute an independent archive rerun or expand the Train-only scope.

### 26.2 Stage 4 specification revision

Under the same direct Owner authorization, only the following documentation files were in scope:
- `docs/governance/PROJECT_RECORDS_INDEX_2026_11_27.md`
- `docs/layer2/PRIMARY_SET_A_VALIDATOR_SPEC_v1_0.md`

The Stage 4 specification revision:
1. Locks preservation of raw `QUOTE_NONE` serialized cell strings, including literal outer quote characters; no silent quote stripping, splitting, trimming, or normalization.
2. Corrects `ON_OFF_SHORE` to `SINGLE_SELECT_ENUM` (`ONSHORE`, `OFFSHORE`) and the four crossing indicator columns to `CHECKBOX_IND` (`YES` or blank; blank is never inferred as `NO`).
3. Records Train observations for all 33 fields and explicitly corrects `LANDFILL GAS` as observed once.
4. Records `WATER_DEPTH` literal `UNKNOWN` as a distinct nonblank serialized exception; `MOP_PSIG` numeric zero as observed data, not a sentinel; `DETERMINATION_METHOD` tokens `METHOD1`/`METHOD2`; `OCS_TYPE` token `OCS-GULF OF MEXICO`; and `OFFSHORE_COUNTY_NAME` as unstandardized free text.
5. Preserves aggregate-only non-inference caveats for `COULD_BE_HCA`/`DETERMINATION_METHOD`, `ON_OFF_SHORE`/`OFF_ACCIDENT_ORIGIN`, the missing exact `OFF_ACCIDENT_ORIGIN` PDF overlay, and the excluded `NOT_FLAMMABLE_IND` relationship.
6. Retains `EVIDENCE_REQUIRED` and `HISTORICAL_COMPATIBILITY_UNVERIFIED` for Train-unobserved categories, `CROSSING_100_FEET`, multi-select delimiter/ordering/escaping, numeric bounds/precision/sentinels, complete state-code vocabularies, and historical/report-type compatibility.

**Stage 4 scope exclusions:** No validator code or tests; no change to `src/tp_cause/mdm_builder.py); no real-data MDM materialization; no preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training. The 623/621 positional-header remediation for `mdm_builder.py` remains a separate future authorization. G01 Overall and G04 Overall remain **UNRESOLVED**.

**Commit identities:** Initial Stage 4 specification update commit: `3faa14d31ebd75a1c8912ad65a6ff16e99390dd1`; follow-up table-structure correction commit: `cd0541f34b7ca1babc6c3902dbe1e3e10c2c7a55`; final formatting commit: `872d5aac170115d71f37a92eda1b8f73df252335`; final raw-token detail commit: `698a95753939e8b849a105c7624e55690f133612`; final specification blob: `b641457878d9aceb56b4417400abb1349bde4183`. The per-field Stage 3 observations occupy a distinct table column, separate from the historical/evidence disposition. The governance index closure update is recorded in the subsequent commit. No merge was performed; `main` remains locked at the specified SHA.


## 27. Stage 4 Conditional-Pass Corrections and Documentation Closure (2026-11-29)

**Owner-reported independent review:** The Owner reports that Reviewer #2 completed Stage 4 review of the specification at blob `b641457878d9aceb56b4417400abb1349bde4183` (commit `f0fc7ce040b18e7426a61ffc8cbc7971870d71d9`) and issued **CONDITIONAL PASS**, requiring exactly three documentation corrections. This review result is recorded as Owner-reported evidence.

**Direct Owner authorization:** The Owner directly authorized only the three specified documentation fixes in `docs/layer2/PRIMARY_SET_A_VALIDATOR_SPEC_v1_0.md` and this Stage 4 closure record, on `feat/layer2-mdm-builder-v1` from starting HEAD `f0fc7ce040b18e7426a61ffc8cbc7971870d71d9`. `main` remains locked at `534177f7f52895523743399eea30b40f403ad426`; no merge is authorized.

**Three corrections applied:**
1. Row 26, `CLASS_LOCATION_TYPE`: corrected the Stage 3 Train observation to the exact serialized tokens: `CLASS 1 LOCATION` (792), `CLASS 2 LOCATION` (78), `CLASS 3 LOCATION` (108), and `CLASS 4 LOCATION` (7).
2. Section 1.3: removed the duplicate `SINGLE_SELECT_ENUM` archetype bullet; the single remaining definition retains the categorical-location example.
3. Section 4.2: restored `CROSSING_100_FEET` to the `BINARY_YES_NO` field list. Its Stage 3 observation remains 985/985 blank; this classification does not create observed nonblank tokens or authorize a validator.

**Changed artifacts and commits:**
- `docs/layer2/PRIMARY_SET_A_VALIDATOR_SPEC_v1_0.md`: commit `5096dcb326012f167376b1172e6dc539a4b68ab0`; final blob `614ddf7e82ee7051557f53ef5ea0eecde13a29f1`.
- `docs/governance/PROJECT_RECORDS_INDEX_2026_11_27.md`: this closure record is committed separately after the specification update.
- The specification change is limited to the three authorized textual corrections. No validator code or tests were added.

**Stage 4 disposition:** The three conditions attached to Reviewer #2's reported CONDITIONAL PASS have been applied. The Owner-authorized documentation Stage 4 closure is recorded here. This entry does not claim that Reviewer #2 has performed a further post-correction review or issued a new unconditional PASS; any such confirmation must be recorded separately if provided.

**Continuing prohibitions:** No changes to `src/tp_cause/mdm_builder.py`; its 623/621 positional-header remediation remains a separate authorization gate. No validator implementation or tests, real-data MDM materialization, preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training. G01 Overall and G04 Overall remain **UNRESOLVED**. `main` remains unchanged; no merge.


## 28. MDM Builder Positional Header Remediation — 623 Physical / 621 Named Columns (2026-11-29)

**Direct Owner authorization:** The Owner directly authorized a narrowly scoped remediation of `src/tp_cause/mdm_builder.py`, focused synthetic regression tests, and this governance record on `feat/layer2-mdm-builder-v1`, starting from HEAD `83c8a7a8a8b80e07525065cfcd89b31e96c32008`. `main` remains locked at `534177f7f52895523743399eea30b40f403ad426`; no merge is authorized. The Owner accepted Reviewer #2's Stage 4 PASS before issuing this separate authorization.

### 28.1 Strict real-source parser remediation

The strict PHMSA archive path in `build_from_archive` now delegates to positional `csv.reader` parsing using the locked tab delimiter, `cp1252` decoding, and `csv.QUOTE_NONE`. The strict parser enforces:
- Exactly 623 physical header positions.
- Exactly 621 unique nonblank column names after whitespace stripping.
- Exactly two unnamed positions, retained as structural physical indices `[621, 622]`; no synthetic column names are invented.
- Duplicate nonblank names after stripping are rejected.
- Required metadata (`REPORT_NUMBER`, `IYEAR`, `CAUSE`) and all 33 locked Primary Set A fields must be present.
- Every data row must contain exactly 623 physical fields.
- Header whitespace is normalized for column identity only. Source cell strings are not stripped, quote-decoded, split, or otherwise normalized; literal outer quote characters remain part of raw cell values.
- The builder receives a mapping over the 621 named columns only; the two unnamed positions remain structural metadata and are not mapped to invented names.

The existing non-strict/synthetic archive path retains its prior `csv.DictReader` behavior. The caller-supplied `build_from_rows` interface and existing synthetic row-builder behavior remain unchanged. The source identity metadata distinguishes the selected reader and records the positional header contract for strict builds.

### 28.2 Focused synthetic regression coverage

Seven parser-contract tests (T23–T27 and T29–T30) cover:
1. 623 physical / 621 named / 2 unnamed positions, whitespace-normalized header identity, and preservation of raw quoted cell strings.
2. Duplicate header names revealed after whitespace stripping.
3. Missing required metadata/Primary Set A field.
4. Header lengths other than 623.
5. Short and long data rows other than 623 fields.
6. A 623-position header with an incorrect number of unnamed positions.
7. Enforcement of the exact unnamed physical indices 621 and 622.

An eighth mocked integration test (T28) verifies that strict `build_from_archive` selects the positional parser and records the header contract. It mocks IO Guard's verified-member return and uses a synthetic in-memory TSV; it does not read an archive. The existing synthetic non-strict archive test remains in place and explicitly checks that the legacy `csv.DictReader` path is retained.

**Reviewer #2 test command:**
```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -p "test_mdm_builder.py" -v
```

**Validation status:** Source edits and tests are committed; the test suite has not been executed by Reviewer #1 in this environment. No PASS is claimed. Reviewer #2 should inspect both changed source/test files and require the Owner's synthetic-only Termux test output before accepting the remediation.

### 28.3 Changed artifacts and current authorization boundary

- `src/tp_cause/mdm_builder.py`: positional strict parser and header-contract metadata; implementation commits `e7d7420bbba4dd29e5a8b9906f63252acef53ace`, delimiter correction `e081dbdd392f65c1ed26d0da4f84909542f56736`, and unnamed-index lock `49d2d08415a1cd5ff1c52fa368667b8cbe8342f1`; final blob `cb5235350828df26f2ba866429cb9e936156467b`.
- `tests/test_mdm_builder.py`: T23–T30 plus preservation of the non-strict parser metadata assertion; test commits `88869c206f467ae5dafb856bd948ef37ad6f4935`, `4ff5e0f5a05929b240818f6746d1b778066147b8`, `e223da2ce24601c4fc9dd75ec80cd6a551a5dfd2`, `8242d2a8f031df5919693bf418817c83b32d5425`, and `ce8e6b5c4586eb08280a0b417753ab1904d07144`; final blob `4b1ced2261ac8f237604337b52f2c5520000109b`.
- This governance index update records the bounded remediation and pending independent review.

**Explicit exclusions:** The strict builder was not executed against the real PHMSA archive. No real-data MDM dataset was materialized. No validator implementation beyond the already existing builder interfaces, preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training was performed. No Layer 1 data outputs were accessed. G01 Overall and G04 Overall remain **UNRESOLVED**. The downstream execution gates remain **NOT AUTHORIZED / STOPPED**. `main` remains unchanged; no merge.



## 29. MDM Builder Positional-Parser Closure and Stage 5 Proposal (2026-11-29)

**Direct Owner authorization:** The Owner directly authorized this documentation-only governance-index update on `feat/layer2-mdm-builder-v1`, from starting HEAD `bc6f43b80fbf3b603f0a9b78656de7777d614e9e`. The locked `main` SHA is `534177f7f52895523743399eea30b40f403ad426`; no merge is authorized.

### 29.1 Positional-header remediation closure

**Audited implementation identity:**

| Artifact | Commit context | Verified Git blob |
|---|---|---|
| `src/tp_cause/mdm_builder.py` | `bc6f43b80fbf3b603f0a9b78656de7777d614e9e` | `cb5235350828df26f2ba866429cb9e936156467b` |
| `tests/test_mdm_builder.py` | `bc6f43b80fbf3b603f0a9b78656de7777d614e9e` | `aa1b8acea8d031033ab06ea91ae93d5b46a44fbc` |

The Owner supplied Termux output reporting that the local branch was at the tested commit, the two local Git blob hashes matched the identities above, and the synthetic test command completed with **31 tests passed, zero failures, zero errors, in 3.169 seconds**. The Owner also reported that the three untracked ZIP archives remained untouched:

- `incident_gas_transmission_gathering_jan2010_present.zip`
- `tp_cause_audit_batch1.zip`
- `tp_cause_audit_batch2_ABC_v2.zip`

This is recorded as **Owner-reported local evidence**. Reviewer #1 did not independently execute the Termux test suite or inspect those local files.

**Reviewer #2 reported read-only source-audit verdict:** **PASS — positional-parser implementation conforms to the locked contract.** Reviewer #2 reported reviewing both identified blobs against all ten contract requirements: tab/`cp1252`/`QUOTE_NONE`; 623 physical header positions; 621 unique nonblank names after stripping; exactly two unnamed positions at indices 621 and 622; post-strip duplicate rejection; required metadata plus all 33 Primary Set A fields; exact 623-field row width; raw cell preservation; fail-closed behavior; and non-strict/synthetic compatibility.

**Reviewer #2's non-blocking transparency notes (reported findings):**

1. The parser structurally excludes the two unnamed trailing cell positions from row dictionaries but does not additionally assert that their cell contents are empty. Reviewer #2 found this consistent with the locked positional projection.
2. Test T28 mocks the verified-member handoff and `build_from_rows`; compatibility of the positional parser's output with the full 2,071-row strict builder handoff is therefore supported by source inspection rather than an unmocked full-size synthetic integration test.
3. Strict non-`cp1252` rejection, decode-error handling, and empty/header-only member rejection were source-verified by Reviewer #2; these edges do not each have a dedicated T23–T30 test.

These observations were reported as non-blocking; no correction was requested. The verdict is attributed to Reviewer #2 and is not represented as an independent audit performed by Reviewer #1.

**Disposition:** The positional-header remediation is recorded as **CLOSED — SYNTHETIC TESTS PASS; REVIEWER #2 SOURCE AUDIT PASS**. This closure concerns the strict parser contract only. It does not establish real-archive execution, production domain-validator readiness, or empirical validity.

### 29.2 Stage 5 proposal — production-validator evidence and implementation planning

**Status: PROPOSAL ONLY — NOT AUTHORIZED; NO STAGE 5 FILES CREATED OR EDITED.**

The recommended next bounded gate is an evidence-to-rule planning stage for all 33 locked Primary Set A fields. It should not begin by coding guessed allowlists. Its purpose should be to decide, field by field, what can eventually be validated, what evidence supports the rule, what temporal scope it covers, and what remains blocked.

**Permitted evidence base proposed for Stage 5:** the already inspected PHMSA F 7100.2 Rev. 9/2023 annotated PDF, the already sampled 2011/2014/2020/2022/Rev. 9/2023 form crosswalk, the locked Stage 3 Train-only aggregate observations for 2010–2017, and existing Layer 1/Layer 2 governance records. No new incident-data access is proposed in this stage.

#### A. Field-by-field evidence inventory across the 33 fields

| # | Primary Set A field | Form / Train evidence already recorded | Historical or post-2017 extension / unresolved evidence |
|---:|---|---|---|
| 1 | `COMMODITY_RELEASED_TYPE` | Form lists Natural Gas, Propane Gas, Synthetic Gas, Hydrogen Gas, Landfill Gas, Other Gas. Train observed NATURAL GAS, OTHER GAS, HYDROGEN GAS, LANDFILL GAS. | Propane/Synthetic not observed in Train. Landfill Gas appears in sampled 2014 and later forms but not sampled 2011; exact historical export applicability remains unverified. |
| 2 | `ON_OFF_SHORE` | Train observed ONSHORE/OFFSHORE; categorical single-select, not Yes/No. | Earlier sampled form used an explicit choice; Rev. 9/2023 describes auto-population from A14. Historical population behavior and row-level relation remain unverified. |
| 3 | `ONSHORE_STATE_ABBREVIATION` | Train observed 42 distinct uppercase two-letter values. | Complete state/territory code system and accepted vocabulary unresolved. |
| 4 | `FEDERAL` | Form Yes/No; Train observed YES/NO. | Exact export-domain and historical compatibility still require evidence. |
| 5 | `LOCATION_TYPE` | Form lists operator-controlled property and pipeline right-of-way; both corresponding uppercase Train labels observed. | Exact historical serialization beyond Train remains unverified. |
| 6 | `CROSSING` | Form Yes/No; Train observed YES/NO. | Exact export-domain and historical compatibility still require evidence. |
| 7 | `BRIDGE_CROSSING_IND` | Form checkbox; Train observed YES and blank only. | Blank must not be inferred as NO; checkbox serialization and unchecked semantics unresolved. |
| 8 | `BRIDGE_TYPE` | Form lists CASED/UNCASED; Train observed UNCASED only. | CASED not observed in Train; exact token and any combined-value behavior unresolved. |
| 9 | `RAILROAD_CROSSING_IND` | Form checkbox; Train observed YES and blank only. | Blank must not be inferred as NO; checkbox serialization unresolved. |
| 10 | `RAILROAD_TYPE` | Form lists CASED/UNCASED/BORED-DRILLED and says select all that apply; Train observed CASED once. | Multi-select delimiter, escaping, ordering, repeated-choice and empty-selection behavior unresolved. |
| 11 | `ROAD_CROSSING_IND` | Form checkbox; Train observed YES and blank only. | Blank must not be inferred as NO; checkbox serialization unresolved. |
| 12 | `ROAD_TYPE` | Form lists CASED/UNCASED/BORED-DRILLED and says select all that apply; Train observed CASED, UNCASED, and literal BORED/DRILLED. | Multi-select serialization unresolved; slash is not evidence of a delimiter. |
| 13 | `WATER_CROSSING_IND` | Form checkbox; Train observed YES and blank only. | Blank must not be inferred as NO; checkbox serialization unresolved. |
| 14 | `WATER_TYPE` | Form lists CASED/UNCASED; Train observed UNCASED only. | CASED not observed in Train; exact token and historical compatibility unresolved. |
| 15 | `WATER_DEPTH` | Form gives feet and an Unknown choice; Train observed unsigned integer strings and literal UNKNOWN. | Exact Unknown-to-export mapping, numeric grammar, precision, bounds and sentinels unresolved. Preserve UNKNOWN as a distinct nonblank observation. |
| 16 | `WATER_SUBTYPE` | Form choices and four Train raw serialized tokens recorded; literal quote characters are preserved. | Sampled older forms use Shoreline/Bank; Marsh appears in sampled 2022 and later forms. Historical token mapping remains unverified. |
| 17 | `CROSSING_100_FEET` | Form defines a Yes/No question; all 985 Train values were blank. | Absent in sampled 2014 form and present in sampled 2020 and later forms. No Train nonblank token evidence; availability and historical export behavior unresolved. |
| 18 | `OFF_WATER_DEPTH` | Form gives feet; Train observed 157 unsigned integer strings. | Numeric grammar, precision, bounds and sentinel rules unresolved; Train extrema are descriptive only. |
| 19 | `OFF_ACCIDENT_ORIGIN` | Train observed IN STATE WATERS and ON THE OUTER CONTINENTAL SHELF (OCS). | Exact overlay-to-column mapping is not shown in the annotated PDF. B13 is contextual evidence only; exact mapping remains unresolved. |
| 20 | `OFFSHORE_STATE_ABBREVIATION` | Train observed AL, LA, TX. | Only 23 nonblank Train values; complete code system/vocabulary unresolved. |
| 21 | `OFFSHORE_COUNTY_NAME` | Form labels nearest County/Parish; Train observed 14 distinct free-text strings. | Naming standard, normalization, jurisdiction disambiguation and historical representation unresolved; do not impose a vocabulary. |
| 22 | `OCS_TYPE` | Rev. 9/2023 form lists Alaska, Atlantic, Gulf of Mexico, Pacific; Train observed OCS-GULF OF MEXICO once. | Later form wording uses Gulf of America. Do not backport that later wording; version-specific exported tokens remain unresolved. |
| 23 | `OFF_AREA_ACCIDENT_TYPE` | Form categories and five Train raw serialized forms/count groups are recorded. | Exact punctuation/quote conventions and historical option compatibility require further evidence. |
| 24 | `PIPE_FACILITY_TYPE` | Form lists Interstate/Intrastate; Train observed INTERSTATE/INTRASTATE. | Exact historical serialization beyond Train remains unverified. |
| 25 | `SYSTEM_PART_INVOLVED` | Form categories and seven Train raw tokens/counts are recorded; literal quotes preserved. | Question location changed across sampled forms (older C2, later A14); historical mapping/export continuity unresolved. |
| 26 | `CLASS_LOCATION_TYPE` | Form lists Class 1–4 Location; all four exact uppercase Train labels observed. | Exact historical export representation beyond Train remains unverified. |
| 27 | `COULD_BE_HCA` | Form Yes/No; Train observed YES/NO. | Form describes incident-time context; pre-event availability for the prediction estimand is not established. Aggregate counts do not prove row-level conditional relationships. |
| 28 | `DETERMINATION_METHOD` | Form shows Method 1/Method 2; Train observed METHOD1/METHOD2. | Explanatory wording changed across sampled forms; aggregate counts do not establish row-wise relationship to COULD_BE_HCA. |
| 29 | `PIR_RADIUS` | Form defines feet; Train observed unsigned integer strings. | Rev. 9/2023 shows a separate NOT_FLAMMABLE_IND. Do not create a PIR_RADIUS “Not Flammable” token. Numeric bounds, precision, sentinels and historical indicator relationship unresolved. |
| 30 | `MOP_PSIG` | Form defines psig at incident point/time; Train observed integer and one decimal lexical form, including literal zeroes. | Numeric bounds/precision/sentinel policy unresolved. Owner-approved pre-incident asset-specification assumption is not proof of historical prediction-time availability. |
| 31 | `PRESSURE_RESTRICTION_IND` | Form Yes/No; Train observed YES/NO. | Exact historical export representation remains to be verified. |
| 32 | `PIPELINE_FUNCTION` | Form lists seven categories; Train observed six, including Type A and Type B Gathering. | Type C Gathering is absent from Train but appears in sampled 2022 and later forms; do not reject it as invalid based on Train absence. |
| 33 | `SCADA_IN_PLACE_IND` | Form Yes/No; Train observed YES/NO. | Question number changed; Rev. 9/2023 locates it at E10. Historical question/export behavior remains unverified. |

#### B. Stage 5 deliverables proposed

1. **Evidence ledger:** one row per field, with exact source reference, evidence class (`FORM_EVIDENCE`, `TRAIN_OBSERVED`, `HISTORICAL_COMPATIBILITY_UNVERIFIED`, `EVIDENCE_REQUIRED`, or `CONTEXTUAL_MAPPING_ONLY`), time coverage, and explicit limitations.
2. **Candidate rule matrix:** proposed validation archetype and candidate checks (raw-token exact match, numeric lexical grammar, state-code shape, or nonblank text checks), clearly marked as candidate-only and not executable.
3. **Readiness decision per field:** `DESIGN_CANDIDATE`, `BLOCKED_PENDING_EVIDENCE`, or `NO_DOMAIN_VALIDATOR_JUSTIFIED`. Do not promote a field to production-ready solely because Train has a finite observed token set.
4. **Historical compatibility matrix:** distinguish form choices from demonstrated exported tokens and identify which sampled revision first shows an option; do not infer exact portal deployment dates.
5. **Explicit unresolved register:** retain at minimum:
   - `CROSSING_100_FEET`: all 985 Train values blank; no nonblank serialization established.
   - `RAILROAD_TYPE` and `ROAD_TYPE`: multi-select delimiter, escaping, ordering, repeated-choice and empty-selection serialization unknown.
   - `OFF_ACCIDENT_ORIGIN`: exact PDF overlay/column mapping unconfirmed.
   - Numeric syntax, precision, bounds, sign and sentinel rules.
   - Complete state-code vocabularies and county/parish normalization.
   - Historical export/report-type compatibility and checkbox blank semantics.
6. **Fail-closed design principles:** preserve raw cells; no trimming, quote stripping, splitting, case normalization, blank-to-NO conversion, zero sentinel inference, or Train-extrema-as-bounds. Any future normalization must be separately specified, reversible and auditable.

#### C. Stage 5 scope exclusions and gates

The proposal is for evidence synthesis and implementation planning only. It does not include production validator code, validator tests, real archive access, post-2017 incident-row inspection, MDM materialization, preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training. No Stage 5 file is authorized or created by this record.

Reviewer #2 should review the proposed evidence classification and readiness criteria before the Owner authorizes any Stage 5 artifact or implementation work. G01 Overall and G04 Overall remain **UNRESOLVED**; downstream ML execution remains **NOT AUTHORIZED / STOPPED**. `main` remains locked at `534177f7f52895523743399eea30b40f403ad426`; no merge.



## 30. Stage 5 — Primary Set A Validator Evidence & Implementation Planning (2026-11-29)

**Direct Owner authorization:** The Owner directly authorized Stage 5 documentation/design work on `feat/layer2-mdm-builder-v1`, from starting HEAD `1a2f56b1dc059f2b63dc102d70c7a221e86da02e`. Locked `main` remains `534177f7f52895523743399eea30b40f403ad426`; no merge is authorized.

**Stage 5 planning artifact:** `docs/layer2/PRIMARY_SET_A_VALIDATOR_STAGE5_PLAN_v1_0.md`  
**Artifact Git blob:** `2248030be674f73de793258f55a270806d700f16`  
**Artifact creation commit:** `af871c62301e50f481580be858f5de3b59e32978`

### 30.1 Scope and evidence provenance

The Stage 5 plan covers all 33 owner-locked Primary Set A fields and is based only on previously reviewed/recorded evidence: the PHMSA F 7100.2 Rev. 9/2023 annotated PDF, sampled 2011/2014/2020/2022/Rev. 9/2023 forms, Stage 3 Train-only aggregate observations for 2010–2017, and existing Layer 1/Layer 2 governance records. No new incident-row or raw archive access was performed for this planning artifact.

The artifact contains all five authorized sections:
1. Field-by-field evidence ledger with form evidence, Stage 3 Train observations, historical crosswalk evidence, temporal coverage, and explicit limits.
2. Three-tier candidate rule matrix: Tier 1 exact serialized-token/enum candidates; Tier 2 lexical/structural-format candidates; Tier 3 blocked items.
3. Per-field readiness classification across all 33 fields.
4. Historical compatibility matrix with sampled form changes and post-2017 extensions explicitly tagged as unverified export compatibility.
5. Unresolved evidence register with leakage-safe resolution options.

### 30.2 Three-tier disposition

- **Tier 1 — 22 exact-token/enum candidates:** candidate-only raw-token checks; literal outer quote characters on comma-containing Train tokens are preserved. Train-observed subsets and form-only options are not treated as exhaustive production allowlists. Checkbox blanks are not converted to NO.
- **Tier 2 — 7 lexical/structural candidates:** candidate ASCII numeric lexical grammar without Train-derived bounds; literal `UNKNOWN` exception only for `WATER_DEPTH`; authoritative, versioned two-letter postal-code reference required for state abbreviations; printable nonblank free-text check for `OFFSHORE_COUNTY_NAME`.
- **Tier 3 — 4 blocked fields:** `CROSSING_100_FEET`; `RAILROAD_TYPE` and `ROAD_TYPE` multi-select serialization; and `OFF_ACCIDENT_ORIGIN` exact PDF overlay-to-column mapping. The plan records source-documentary/controlled-example resolution options and safe interim handling without delimiter or mapping guesses.

### 30.3 Readiness and limits

The plan classifies 29 fields as design candidates with explicit limitations and four fields as blocked pending evidence. **Production-ready validators remain 0/33.** Design-candidate status does not authorize implementation or production enforcement.

Historical form snapshots are not treated as a year-by-year census; no exact portal deployment dates, report-type-specific export behavior, or unverified post-2017 serialized tokens are asserted. Train extrema are not numeric bounds. Aggregate counts do not establish row-wise gates or field mappings.

### 30.4 Authorization boundary and review handoff

This Stage 5 pass is documentation/design only. No production validator code, Python tests, real PHMSA archive access, Layer 1 data-output access, real-data MDM materialization, preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training was performed or authorized. No changes to `src/tp_cause/mdm_builder.py` or other production source files were made.

G01 Overall and G04 Overall remain **UNRESOLVED**. Downstream ML work remains **NOT AUTHORIZED / STOPPED**. `main` remains locked at `534177f7f52895523743399eea30b40f403ad426`; no merge.

**Disposition:** STAGE 5 DOCUMENTATION / DESIGN PLAN COMPLETE — SUBMITTED FOR REVIEWER #2 READ-ONLY REVIEW. Production validator readiness remains **0/33**.



## 31. Stage 5 Formal Closure — Reviewer #2 PASS (2026-11-29)

**Direct Owner authorization:** The Owner accepted Reviewer #2's read-only Stage 5 PASS verdict and directly authorized Stage 5 governance closure as part of the bounded Stage 6A documentation-only pass. Starting feature-branch HEAD: `db70e02170e0a087a4d2bc185e57608d45e71a69`. Locked `main`: `534177f7f52895523743399eea30b40f403ad426`; no merge.

**Audited Stage 5 identity:**

| Artifact | Identity |
|---|---|
| Audited commit | `db70e02170e0a087a4d2bc185e57608d45e71a69` |
| Branch | `feat/layer2-mdm-builder-v1` |
| Stage 5 plan | `docs/layer2/PRIMARY_SET_A_VALIDATOR_STAGE5_PLAN_v1_0.md` |
| Stage 5 plan blob | `2248030be674f73de793258f55a270806d700f16` |
| Pre-closure governance-index blob | `78670462c63c5b4eb1c53be5a138eee41ebdf7a8` |

**Reviewer #2 verdict (Owner-reported):** **PASS — STAGE 5 VALIDATOR EVIDENCE & IMPLEMENTATION PLAN CONFORMS TO LOCKED EVIDENCE AND GOVERNANCE BOUNDARIES.** All eight review criteria passed: 33-field evidence ledger counts/order; 22/7/4 tier split; literal outer-quote preservation under `QUOTE_NONE`; Tier 2 rules; leakage-safe Tier 3 resolution pathways; 0/33 production-ready status; historical/post-2017 compatibility treatment; and Stage 4/governance-index consistency. No Stage 5 edits were requested.

**Two non-blocking observations retained as mandatory Stage 6A inputs:**

1. Numeric fields `WATER_DEPTH`, `OFF_WATER_DEPTH`, and `PIR_RADIUS` must not be restricted to integer-only based solely on Train observations. The Owner resolved this by adopting one unsigned ASCII integer-or-decimal lexical grammar across those three fields and `MOP_PSIG`, with no inferred bounds or precision limits.
2. Stage 5's four helpful design sub-labels were not included in its readiness legend. The Owner resolved this by adopting one closed four-state readiness vocabulary and representing `rule_type`, `dependency`, and `evidence_status` as separate attributes.

**Formal disposition:** **STAGE 5 CLOSED — REVIEWER #2 PASS ACCEPTED; NO STAGE 5 PLAN MODIFICATION.** The Stage 5 plan remains byte-for-byte unchanged at the blob above. The plan's 22 Tier 1 / 7 Tier 2 / 4 Tier 3 classification remains the evidence baseline. Production-ready validators remain **0/33**.

This closure is documentation/governance only. It does not authorize validator implementation, real archive access, real-data MDM materialization, or downstream ML. G01 Overall and G04 Overall remain **UNRESOLVED**.


## 32. Stage 6A — Primary Set A Validator Contract v1.0 (2026-11-29)

**Direct Owner authorization:** The Owner directly authorized Stage 5 governance closure and Stage 6A documentation-only validator-contract drafting on `feat/layer2-mdm-builder-v1`, from exact starting HEAD `db70e02170e0a087a4d2bc185e57608d45e71a69`. Locked `main` remains `534177f7f52895523743399eea30b40f403ad426`; no merge.

**Stage 6A artifact:** `docs/layer2/PRIMARY_SET_A_VALIDATOR_CONTRACT_v1_0.md`  
**Contract Git blob:** `c71050d9d4bb252648bdc30ba987b5c9b35662eb`  
**Stage 5 evidence-plan baseline:** `docs/layer2/PRIMARY_SET_A_VALIDATOR_STAGE5_PLAN_v1_0.md`, blob `2248030be674f73de793258f55a270806d700f16` (unchanged).

### 32.1 Owner policy decisions encoded

The contract records all seven Owner policy decisions:

1. Stage 5 closure without changing the Stage 5 plan.
2. Uniform numeric lexical grammar for `MOP_PSIG`, `PIR_RADIUS`, `OFF_WATER_DEPTH`, and `WATER_DEPTH`: unsigned ASCII digits with an optional decimal point and at least one digit on each side; exact `UNKNOWN` only for `WATER_DEPTH`; no signs, exponent, commas, separators, whitespace, bounds, or precision caps. The contract explicitly uses ASCII-equivalent `[0-9]` because Python's default `\d` is Unicode-aware.
3. Closed readiness vocabulary: `READY_FOR_IMPLEMENTATION`, `DESIGN_CANDIDATE`, `BLOCKED`, `EXCLUDED`; rule/dependency/evidence attributes are separate.
4. Versioned, evidence-backed raw-token domains; literal outer quotes retained under `QUOTE_NONE`; current value-only `Callable[[object], bool]` cannot enforce year/revision-conditioned rules. Provenance-tagged exported-token union is limited to tokens evidenced as actual export observations; form-only choices are not promoted. True temporal validation is deferred until separately authorized row-context interface design.
5. Existing four-state missingness retained; checkbox blanks are not NO; `WATER_DEPTH=UNKNOWN` remains a distinct nonblank literal; no new structural N/A rule.
6. Four Tier 3 fields remain `BLOCKED`; no speculative multi-select delimiter or `OFF_ACCIDENT_ORIGIN` mapping; strict real-data MDM remains blocked while any in-scope field is BLOCKED unless separately approved by explicit Owner decision.
7. USPS Publication 28 Appendix B selected for two-letter postal codes, scoped to 50 states + DC + five USPS-listed U.S. territories (56 codes). Freely associated states FM/MH/PW and military mail codes AA/AE/AP are excluded. The current USPS reference does not establish historical PHMSA export applicability.

### 32.2 Contract contents and review handoff

The contract covers all 33 Primary Set A fields in locked order; field-level tier/readiness/rule type/dependency/evidence status; exact raw-token observations and form-only distinctions; ASCII numeric syntax; USPS reference and jurisdiction scope; historical compatibility and provenance; missingness and structural N/A; Tier 3 blocked-field rules; synthetic acceptance-test requirements; and prohibited assumptions.

It records the existing builder behavior that whitespace-only strings are currently treated as blank before a field validator is called. Nonblank numeric strings containing whitespace fail lexical validation. Changing whitespace-only missingness behavior would require a separate policy/interface decision and is not authorized here.

**Readiness:** 29 `DESIGN_CANDIDATE`; 4 `BLOCKED`; 0 `READY_FOR_IMPLEMENTATION`; 0 `EXCLUDED`. Production-ready validators remain **0/33**.

**Authorized files only:**
- Update this governance index for Stage 5 closure and Stage 6A record.
- Create `docs/layer2/PRIMARY_SET_A_VALIDATOR_CONTRACT_v1_0.md`.

**Explicitly not authorized or performed:**
- Stage 6B validator implementation or Python test creation/execution.
- Any modification to `src/tp_cause/mdm_builder.py`;
- Any modification to `docs/layer2/PRIMARY_SET_A_VALIDATOR_STAGE5_PLAN_v1_0.md`;
- Real PHMSA archive or incident TXT access; Layer 1 data-output access; real-data MDM materialization.
- Preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training.
- Changes to `main`, pull requests, merges, untracked ZIP archives, repository symlinks, or any other files.

**Gate status:** G01 Overall and G04 Overall remain **UNRESOLVED**. Stage 6B remains **NOT AUTHORIZED**. Real-data MDM and downstream ML remain **NOT AUTHORIZED / STOPPED**. `main` remains locked at `534177f7f52895523743399eea30b40f403ad426`.

**Review handoff:** Submit the Stage 6A contract and this index update to Reviewer #2 for read-only review. Reviewer #2 acceptance does not itself authorize Stage 6B; a separate direct Owner authorization is required.


## 33. Stage 6A governance closure and Stage 6B-1 synthetic-only implementation (2026-11-29)

**Owner decision and authority:** The Owner accepted Reviewer #2's Stage 6A PASS verdict and Reviewer #1's Stage 6A closure / Stage 6B-1 versus Stage 6B-2 separation proposal. The Owner directly authorized Stage 6A governance closure and Stage 6B-1 synthetic-only implementation on `feat/layer2-mdm-builder-v1`, from starting HEAD `b0259553588cb21c0eb5bab89d15ebb9abd324af`. Locked `main` remains `534177f7f52895523743399eea30b40f403ad426`; no merge is authorized or performed.

### 33.1 Stage 6A closure

**Formal disposition:** **STAGE 6A CLOSED — REVIEWER #2 PASS ACCEPTED; ZERO CONTRACT CORRECTIONS.**

Reviewer #2's verdict was supplied and accepted by the Owner:

> PASS — STAGE 5 CLOSURE AND STAGE 6A VALIDATOR CONTRACT CONFORM TO ALL OWNER POLICY DECISIONS AND LOCKED GOVERNANCE BOUNDARIES.

The review covered the seven Owner policy decisions, Stage 5 closure, all 33 fields and their locked order, 22/7/4 tier counts, readiness 0/29/4/0, ASCII numeric grammar, the WATER_DEPTH-only UNKNOWN exception, the 56-code USPS scope, literal quote preservation, the value-only callable limitation, existing blank-classification precedence, and the strict-MDM block while Tier 3 remains BLOCKED. No contract correction was requested.

The two non-blocking Reviewer #2 observations are preserved as Stage 6B implementation inputs:

1. **OFFSHORE_COUNTY_NAME printable policy:** resolved by the Owner's explicit predicate in §33.2 below. This resolution does not authorize changing the Stage 6A contract or Stage 5 plan.
2. **Bounded Stage 6B implementation:** Stage 6B-1 is synthetic-only, and passing its tests does not promote readiness. Tier 3 remains blocked; strict-MDM validator export remains fail-closed. Stage 6B-2 promotion and MDM integration require separate evidence review and explicit future Owner authorization.

**Immutable Stage 6A artifacts:**
- `docs/layer2/PRIMARY_SET_A_VALIDATOR_CONTRACT_v1_0.md` — blob `c71050d9d4bb252648bdc30ba987b5c9b35662eb` (unchanged).
- `docs/layer2/PRIMARY_SET_A_VALIDATOR_STAGE5_PLAN_v1_0.md` — blob `2248030be674f73de793258f55a270806d700f16` (unchanged).

No edits were made to either document. Stage 5 remains closed. The Stage 6A contract remains the normative policy baseline; this Section 33 records later Owner implementation decisions without rewriting it.

### 33.2 Additional Owner policy decisions binding Stage 6B-1

1. **OFFSHORE_COUNTY_NAME:** for a `cp1252`-decoded string, the candidate predicate is exactly:

   ```python
   isinstance(value, str) and bool(value.strip()) and all(ch.isprintable() for ch in value)
   ```

   The original raw string is preserved unchanged. Ordinary spaces are permitted internally and at either boundary; no trimming or normalization is performed. Control characters, including tab, carriage return, line feed, NUL, C0 controls, and C1 control code points, are rejected. The existing `classify_missingness()` precedence remains unchanged: `None`, empty strings, and whitespace-only strings are `ELIGIBLE_BUT_BLANK` before the field validator is called.

2. **Tier 3 representation:** `CROSSING_100_FEET`, `RAILROAD_TYPE`, `ROAD_TYPE`, and `OFF_ACCIDENT_ORIGIN` each have `readiness="BLOCKED"` and `validator=None`. No Boolean-False placeholder is permitted. A strict-MDM validator-export helper must fail closed unless every one of the 33 fields is `READY_FOR_IMPLEMENTATION` and has an implemented validator.

3. **No readiness promotion in Stage 6B-1:** synthetic tests do not promote any field. Readiness remains exactly 0 `READY_FOR_IMPLEMENTATION` / 29 `DESIGN_CANDIDATE` / 4 `BLOCKED` / 0 `EXCLUDED`; production-ready validators remain **0/33**. Stage 6B-2 requires separate future evidence review and explicit Owner authorization.

### 33.3 Stage 6B-1 implementation record

**Scope:** synthetic-only validator registry and candidate functions; Python standard library only. No production integration.

**Authorized files and resulting artifacts:**

| File | Change / purpose | Git blob |
|---|---|---|
| `src/tp_cause/primary_set_a_validators.py` | New 33-field registry, candidate validators, provenance metadata, Tier 3 blocked entries, fail-closed strict-MDM export guard | `550ce5955f663a7e1d6240a7ebcd4f8f19b26d51` |
| `tests/test_primary_set_a_validators.py` | New synthetic acceptance suite, including cp1252 printable-character cases and blocked/readiness guard tests | `4e7d3f6984e2faac93e210d7c25d07d626fde5ca` |
| `docs/governance/PROJECT_RECORDS_INDEX_2026_11_27.md` | This Section 33 governance record | updated in the present commit |

Implementation details:
- Registry order is exactly the locked 33-field `PRIMARY_SET_A` order.
- Readiness, `rule_type`, `dependency`, and `evidence_status` are separate attributes; readiness is restricted to the four approved states.
- Tier 1 candidate validators compare exact raw strings and retain literal outer quote characters under `QUOTE_NONE`. Token metadata distinguishes Train-observed export tokens from form-only choices; form-only choices are not accepted by candidate validators. Train token evidence is explicitly marked aggregate and non-exhaustive; no effective dates are invented.
- Tier 2 includes the ASCII-only grammar `^[0-9]+(?:\.[0-9]+)?$` for `MOP_PSIG`, `PIR_RADIUS`, `OFF_WATER_DEPTH`, and `WATER_DEPTH`; exact uppercase `UNKNOWN` is accepted only for `WATER_DEPTH`. No numeric bounds or precision caps are imposed.
- Both state-abbreviation fields use the Owner-approved 56-code USPS Publication 28 Appendix B jurisdiction set, excluding `FM`, `MH`, `PW`, `AA`, `AE`, and `AP`. The reference URL and snapshot date are recorded in the module; no historical PHMSA applicability is claimed.
- `OFFSHORE_COUNTY_NAME` implements the exact Owner-approved printable predicate; no county vocabulary, normalization, or geographic inference is introduced.
- All four Tier 3 fields have `validator=None`. The strict-MDM export helper raises `ValidatorReadinessError` while any field is not READY or lacks a validator. It cannot export the current candidate registry to the MDM builder.
- Candidate functions are not connected to `build_from_archive()`, `build_from_rows()`, or the production missingness pipeline.

**Synthetic test coverage:** the test file covers exact locked order and readiness counts; exact raw-token matching and literal quotes; form-only token exclusion; preservation of slash/punctuation/case/spacing; numeric lexical acceptance/rejection and no bounds; WATER_DEPTH-only UNKNOWN; USPS 56-code membership and exclusions; cp1252 printable county strings and C0/C1 controls; existing blank precedence; checkbox blank semantics; Tier 3 `validator=None`; provenance metadata; and fail-closed strict-MDM export. All inputs are synthetic. No test execution is claimed in this record; Owner execution and Reviewer #2 read-only source audit are pending.

**Exact Owner Termux command (from repository root):**

```bash
PYTHONPATH=src python -m unittest discover -s tests -p 'test_primary_set_a_validators.py' -v
```

This command runs only the new synthetic acceptance test module. It does not open the PHMSA archive or execute MDM materialization.

### 33.4 Commit sequence, boundaries, and handoff

- Stage 6B-1 registry commit: `8ed5f99ac452ba27dfc9dfdcb6dc9aefa0da13bd`.
- Initial synthetic-test commit: `7fc2594a1d09e9966f9ef33830a3d38011144c94`.
- Synthetic-test coverage refinement commit: `c3c1813eebe0eca8f2bef04ce2d1c1d6a800000c`.
- Unicode-normalization fixture correction commit: `58634a42131cc4804fd16cfac17770abe8c86bd0`.
- The current governance-index update is committed separately after those implementation commits.

**Protected files verified unchanged at their authorized blobs:**
- `src/tp_cause/mdm_builder.py`: `cb5235350828df26f2ba866429cb9e936156467b`.
- Stage 6A contract: `c71050d9d4bb252648bdc30ba987b5c9b35662eb`.
- Stage 5 plan: `2248030be674f73de793258f55a270806d700f16`.

**Explicitly not performed / still prohibited:**
- No candidate-validator activation or production integration in the MDM builder.
- No real PHMSA archive, incident TXT, Layer 1 data-output, or untracked ZIP access.
- No real-data MDM materialization.
- No preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training.
- No changes to `main`, no pull request, and no merge.
- No changes to any other repository files or untracked local archives.

**Stage 6B-1 status:** source and synthetic tests are committed; Owner Termux test execution and Reviewer #2 read-only source audit remain pending. A passing synthetic suite will not alter readiness. **Stage 6B-2 is NOT AUTHORIZED.** Strict real-data MDM remains blocked by the four Tier 3 fields and the 0/33 production-ready state. G01 Overall and G04 Overall remain **UNRESOLVED**. Downstream ML remains **NOT AUTHORIZED / STOPPED**.


## 34. Stage 6B-1 Formal Closure — Reviewer #2 PASS and Owner-Reported Synthetic Verification (2026-11-29)

**Direct Owner authorization and starting state:** The Owner directly authorized this single documentation-only update on `feat/layer2-mdm-builder-v1`, from exact starting HEAD `4ef758059954c2ceb319b87990c695d58ad97164`. The branch was verified identical to that commit before this update. Locked `main` was independently checked and remains `534177f7f52895523743399eea30b40f403ad426`; no merge is authorized or performed.

### 34.1 Audited implementation identity and protected artifacts

Reviewer #2's read-only source audit was reported by the Owner against commit `4ef758059954c2ceb319b87990c695d58ad97164`. The audited source/test blobs are:

| Artifact | Git blob |
|---|---|
| `src/tp_cause/primary_set_a_validators.py` | `550ce5955f663a7e1d6240a7ebcd4f8f19b26d51` |
| `tests/test_primary_set_a_validators.py` | `4e7d3f6984e2faac93e210d7c25d07d626fde5ca` |

The following protected artifacts were confirmed by the Owner as unchanged at the audited state:

- `src/tp_cause/mdm_builder.py`: `cb5235350828df26f2ba866429cb9e936156467b`.
- Stage 6A contract `docs/layer2/PRIMARY_SET_A_VALIDATOR_CONTRACT_v1_0.md`: `c71050d9d4bb252648bdc30ba987b5c9b35662eb`.
- Stage 5 plan `docs/layer2/PRIMARY_SET_A_VALIDATOR_STAGE5_PLAN_v1_0.md`: `2248030be674f73de793258f55a270806d700f16`.

The Owner also reports that all three untracked ZIP archives remained untouched:
`incident_gas_transmission_gathering_jan2010_present.zip`,
`tp_cause_audit_batch1.zip`, and
`tp_cause_audit_batch2_ABC_v2.zip).
No archive was accessed as part of this closure.

### 34.2 Owner-reported synthetic test execution

The Owner supplied Termux output reporting:

- Exact command: `PYTHONPATH=src python -m unittest discover -s tests -p 'test_primary_set_a_validators.py' -v`.
- Result: **29 tests run; 29 passed; 0 failures; 0 errors; 0.020 seconds**.
- The initial zero-test discovery was traced to the local checkout still being at the Stage 6A baseline, before the Stage 6B-1 commits had been synchronized. After fast-forward synchronization to the audited commit, the test module was present and all 29 tests passed.

This is recorded as **Owner-reported Termux synthetic verification**, not as an execution independently performed by Reviewer #1 or by GitHub. The test suite used synthetic inputs and did not access the PHMSA archive or materialize an MDM.

### 34.3 Reviewer #2 read-only source-audit disposition

**Reviewer #2 verdict (Owner-reported):**

> PASS — STAGE 6B-1 SYNTHETIC-ONLY VALIDATOR REGISTRY & TESTS CONFORM TO STAGE 6A CONTRACT AND OWNER POLICY DECISIONS.

The Owner reports zero blocking defects. The three minor, non-blocking Reviewer #2 notes are preserved without recharacterization:

1. **Test import-path portability:** the test invocation depends on `PYTHONPATH=src`; the command is recorded explicitly. Any future change to make test discovery self-contained must be separately scoped and tested.
2. **`form_only` metadata symmetry:** Reviewer #2 noted metadata symmetry considerations for `PIPELINE_FUNCTION`, `OCS_TYPE`, and `OFF_AREA_ACCIDENT_TYPE`. This is a metadata/documentation follow-up, not a basis for promoting form-only choices into accepted exported tokens.
3. **Trailing-newline rejection:** the source's use of `.fullmatch()` was source-verified to reject a trailing newline. Reviewer #2 noted this behavior was not separately covered by a dedicated test. This remains a non-blocking test-coverage observation.

These notes do not change the reported PASS verdict, but remain visible for any future implementation/test revision. No claim is made that Reviewer #1 independently repeated Reviewer #2's source audit.

### 34.4 Formal Stage 6B-1 closure and unchanged readiness

**Formal disposition: STAGE 6B-1 CLOSED — REVIEWER #2 PASS ACCEPTED; OWNER-REPORTED SYNTHETIC TESTS 29/29 PASS.**

The registry remains synthetic-only and disconnected from production MDM construction. Stage 6B-1 does not promote readiness:

| Readiness | Field count |
|---|---:|
| `READY_FOR_IMPLEMENTATION` | 0 |
| `DESIGN_CANDIDATE` | 29 |
| `BLOCKED` | 4 |
| `EXCLUDED` | 0 |

**Production-ready validators remain 0/33.** The four Tier 3 fields remain `BLOCKED` with `validator=None`: `CROSSING_100_FEET`, `RAILROAD_TYPE`, `ROAD_TYPE`, and `OFF_ACCIDENT_ORIGIN`. The strict-MDM validator-export guard remains fail-closed. No candidate validator is activated in `mdm_builder.py`.

### 34.5 Boundaries and continuing prohibitions

This closure changes governance documentation only. No source module, test file, Stage 6A contract, Stage 5 plan, builder, or data artifact is changed by this closure. No real PHMSA archive, incident TXT, Layer 1 data output, or untracked ZIP archive was accessed. No real-data MDM was materialized. No preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training was run or authorized. No merge or change to `main` was made.

**G01 Overall and G04 Overall remain UNRESOLVED.** Real-data MDM and downstream ML remain **NOT AUTHORIZED / STOPPED**. Stage 6B-2 and any readiness promotion require a separate evidence review and explicit future Owner authorization.

**Review/decision handoff:** Stage 6B-1 is closed. The next-gate roadmap is proposed in the completion report only; this record does not authorize or initiate that gate.


## 35. Stage 6B-2A — Primary Set A Validator Promotion Ledger v1.0 (2026-11-29)

**Direct Owner authorization:** The Owner authorized a documentation/evidence-only Stage 6B-2A pass from starting HEAD `b3c7c158c2bc564f6d3b8d2fa656cb8f1396227c` on `feat/layer2-mdm-builder-v1`. Locked `main` remains `534177f7f52895523743399eea30b40f403ad426`; no merge.

**Artifact created:** `docs/layer2/PRIMARY_SET_A_VALIDATOR_PROMOTION_LEDGER_v1_0.md`. This ledger covers all 33 locked Primary Set A fields across Workstreams A (four Tier 3 blockers), B (29 candidates), and C (temporal/interface assessment).

### 35.1 Workstream A — Tier 3 evidence and policy options

The approved documentary record contains no authoritative export schema or controlled serialized example that resolves `CROSSING_100_FEET`, `RAILROAD_TYPE`, `ROAD_TYPE`, or `OFF_ACCIDENT_ORIGIN`. The ledger records the evidence boundary and exact unresolved questions for each field. It does not claim that public evidence establishes serialization or mapping.

Two concrete Owner policy options are presented for decision:
1. Retain the absolute block until authoritative evidence resolves all four fields.
2. Consider a separate audit/eligibility disposition named `UNRESOLVED_TIER3`, explicitly **not** a fifth missingness state, only after Reviewer #2 assesses compatibility with the four-state contract and the Owner expressly approves it. Under this option raw values remain unchanged, no `OBSERVED_VALID` pass-through or inferred NO/N/A is allowed, and strict MDM remains blocked.

Neither option is adopted by this documentation pass. No Tier 3 readiness changes.

### 35.2 Workstream B — 29 candidate fields

The ledger records field-by-field Train-observed export evidence, form-only distinctions, known sampled-form/revision observations, unresolved historical applicability, and promotion criteria. It explicitly preserves the distinction between observed serialized tokens and form choices, does not infer effective dates, and does not treat the 2010–2017 aggregate Train token set as exhaustive.

It also translates the three non-blocking Stage 6B-1 Reviewer #2 notes into bounded Stage 6B-2B tasks:
- Make test import/discovery portable without requiring an externally supplied `PYTHONPATH=src`.
- Complete non-accepted `form_only` metadata symmetry for `PIPELINE_FUNCTION`, `OCS_TYPE`, and `OFF_AREA_ACCIDENT_TYPE`.
- Add synthetic trailing-newline and whitespace rejection coverage for the relevant `.fullmatch()` validators.

These are proposed downstream tasks only; Stage 6B-2B is not authorized by this record.

### 35.3 Workstream C — temporal/interface assessment

The ledger assesses all 33 fields. It distinguishes candidate-only value checks, for which the current `Callable[[object], bool]` can be retained without temporal claims, from future production rules that require year/revision/report-context decisions. Where historical or prediction-time applicability must be enforced, row context (including `IYEAR` as applicable) is required; provenance metadata alone cannot make a value-only callable temporal. No signature or source change is made here.

### 35.4 Readiness and review disposition

Readiness remains exactly:
- `READY_FOR_IMPLEMENTATION`: 0
- `DESIGN_CANDIDATE`: 29
- `BLOCKED`: 4
- `EXCLUDED`: 0

Production-ready validators remain **0/33**. The ledger is submitted for Reviewer #2 read-only review and Owner decision. No field is promoted.

**Authorized files only:** create the Stage 6B-2A promotion ledger and update this governance index. No code, tests, builder, Stage 6A contract, or Stage 5 plan was modified. No real PHMSA archive/TXT, Layer 1 data output, or untracked ZIP was accessed; no real-data MDM was materialized. Preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, and training remain **NOT AUTHORIZED / STOPPED**. G01 Overall and G04 Overall remain **UNRESOLVED**.

**Stage 6B-2A status:** documentation/evidence ledger submitted for Reviewer #2 read-only review; Owner decisions on the Tier 3 alternative and any future field promotion remain pending.

## 36. Stage 6B-2A Formal Closure — Reviewer #2 PASS and Promotion Ledger v1.0 (2026-11-29)

**Direct Owner authorization and audited state:** The Owner directly authorized this single documentation-only closure update on `feat/layer2-mdm-builder-v1`, from audited HEAD `6c7e11c4d26eac041b1c6e486156c5cdd9abd162`. The audited branch state was confirmed at that commit before this update. Locked `main` remains `534177f7f52895523743399eea30b40f403ad426`; no merge is authorized or performed.

### 36.1 Audited artifact identities

| Artifact | Identity |
|---|---|
| Reviewer #2 audited commit | `6c7e11c4d26eac041b1c6e486156c5cdd9abd162` |
| Branch | `feat/layer2-mdm-builder-v1` |
| Promotion ledger | `docs/layer2/PRIMARY_SET_A_VALIDATOR_PROMOTION_LEDGER_v1_0.md` |
| Promotion-ledger blob | `6fb1f312909a7b394249d9b1d716f115c4a221be` |
| Pre-closure governance-index blob | `e76b58425aa665e746dec142b9425dfe910b18b9` |

The Owner reports that all five protected baseline files remained unchanged at the audited state:

| Protected file | Git blob |
|---|---|
| `src/tp_cause/mdm_builder.py` | `cb5235350828df26f2ba866429cb9e936156467b` |
| `docs/layer2/PRIMARY_SET_A_VALIDATOR_CONTRACT_v1_0.md` | `c71050d9d4bb252648bdc30ba987b5c9b35662eb` |
| `docs/layer2/PRIMARY_SET_A_VALIDATOR_STAGE5_PLAN_v1_0.md` | `2248030be674f73de793258f55a270806d700f16` |
| `src/tp_cause/primary_set_a_validators.py` | `550ce5955f663a7e1d6240a7ebcd4f8f19b26d51` |
| `tests/test_primary_set_a_validators.py` | `4e7d3f6984e2faac93e210d7c25d07d626fde5ca` |

The Owner also reports that all three untracked ZIP archives remained untouched. No archive access or data operation was part of this closure.

### 36.2 Reviewer #2 read-only verdict and observations

**Reviewer #2 verdict (Owner-reported):**

> PASS — STAGE 6B-2A PROMOTION LEDGER & GOVERNANCE INDEX CONFORM TO STAGE 6A CONTRACT AND GOVERNANCE BOUNDARIES.

The Owner reports zero blocking defects. The two non-blocking Reviewer #2 observations are recorded as follows:

1. **Ledger identity in the governance index:** Section 36 now records the exact promotion-ledger blob `6fb1f312909a7b394249d9b1d716f115c4a221be`, together with the audited commit and pre-closure index blob.
2. **Option B does not unblock strict MDM:** even if a future Owner decision adopts an `UNRESOLVED_TIER3` audit/eligibility sidecar, strict MDM remains blocked unless `mdm_builder.py` is separately and explicitly amended to implement that disposition. A sidecar alone does not alter the builder's four-state behavior, semantically validate Tier 3 values, or authorize MDM materialization. No such builder amendment is authorized or made here.

These are Reviewer #2's reported observations, not independent findings claimed by Reviewer #1.

### 36.3 Formal Stage 6B-2A closure and unchanged readiness

**Formal disposition: STAGE 6B-2A CLOSED — REVIEWER #2 PASS ACCEPTED; ZERO BLOCKING DEFECTS.**

The ledger remains the evidence and promotion-readiness record for all 33 Primary Set A fields. No readiness promotion is made by this closure. Counts remain exactly:

| Readiness | Field count |
|---|---:|
| `READY_FOR_IMPLEMENTATION` | 0 |
| `DESIGN_CANDIDATE` | 29 |
| `BLOCKED` | 4 |
| `EXCLUDED` | 0 |

**Production-ready validators remain 0/33.** The four Tier 3 fields remain `BLOCKED`: `CROSSING_100_FEET`, `RAILROAD_TYPE`, `ROAD_TYPE`, and `OFF_ACCIDENT_ORIGIN`. The strict-MDM validator-export guard remains fail-closed. Option A and Option B remain Owner decision alternatives; neither is adopted by this closure.

### 36.4 Boundaries and next-gate status

This update changes only this governance index. No Python source or tests, MDM builder, promotion ledger, Stage 6A contract, or Stage 5 plan is modified. No real PHMSA archive, incident TXT, Layer 1 data output, or untracked ZIP was accessed. No real-data MDM was materialized. No preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training was run or authorized. No merge or change to `main` was made.

**G01 Overall and G04 Overall remain UNRESOLVED.** Real-data MDM and downstream ML remain **NOT AUTHORIZED / STOPPED**. Stage 6B-2B field promotion and implementation require a separate direct Owner authorization after consideration of the recommendation supplied in the completion report; this Section 36 does not authorize or initiate Stage 6B-2B.



## 37. Stage 6B-2B — Bounded Validator Promotion and Synthetic Test Refinement (2026-11-29)

**Direct Owner authorization:** The Owner authorized Stage 6B-2B from feature-branch HEAD `4f4c7f40405b89164f43a87162ee37e6101b4a10`, with locked `main` unchanged at `534177f7f52895523743399eea30b40f403ad426` and no merge. The Owner accepted Tier 3 Option A and approved exactly seven bounded Tier 2 promotions plus the three Stage 6B-1 test/metadata refinements.

### 37.1 Implemented files and Git identities

| File | Change | Blob |
|---|---|---|
| `src/tp_cause/primary_set_a_validators.py` | Seven bounded Tier 2 readiness promotions and form-only metadata additions | `8d11b39aeaaa8bb0f11be96c7fa40ae4f87dfb3c` |
| `tests/test_primary_set_a_validators.py` | Repository-root import portability, readiness/form-only assertions, and lexical edge-case tests | `e540153af45a598a6925b9dd8aa81fb48c1dc318` |
| `docs/governance/PROJECT_RECORDS_INDEX_2026_11_27.md` | This Stage 6B-2B implementation record | Updated in the present documentation commit |

Implementation commits:
- Registry/source: `4f0bdfa9afb6833bc28d88d5f0f8b3e41523548c`
- Synthetic tests: `13ca71ef765cd6ddb861068400a3443bb18c05dc` (final test-file revision; follows the initial test commit `c2ad4ba2853ece4d2dd7ac23d52a16af27d732ab`)

The authorized scope contains exactly these three files. The Stage 6B-2A closure at `4f4c7f40405b89164f43a87162ee37e6101b4a10` is the parent baseline.

### 37.2 Tier 3 Option A and readiness distribution

**Owner policy selected: Tier 3 Option A — retain the absolute block.** No `UNRESOLVED_TIER3` sidecar is introduced. The following fields remain `BLOCKED` with `validator=None`: `CROSSING_100_FEET`, `RAILROAD_TYPE`, `ROAD_TYPE`, and `OFF_ACCIDENT_ORIGIN`.

Exactly seven Tier 2 fields are promoted to `READY_FOR_IMPLEMENTATION`, and only for the narrow, non-temporal predicates below:

| Field | Certified rule boundary | Continuing caveat |
|---|---|---|
| `MOP_PSIG` | ASCII unsigned integer/decimal lexical grammar | No bounds or precision; prediction-time availability remains unresolved |
| `PIR_RADIUS` | ASCII unsigned integer/decimal lexical grammar | No bounds/precision or Not-Flammable sentinel; business meaning remains unresolved |
| `OFF_WATER_DEPTH` | ASCII unsigned integer/decimal lexical grammar | No bounds or precision; business-domain interpretation remains unresolved |
| `WATER_DEPTH` | Same numeric grammar, plus exact `UNKNOWN` | No bounds/precision; historical UNKNOWN mapping remains unverified |
| `ONSHORE_STATE_ABBREVIATION` | Exact membership in the Owner-approved 56-code USPS Publication 28 reference | Historical PHMSA jurisdictional applicability is not established |
| `OFFSHORE_STATE_ABBREVIATION` | Same 56-code reference membership | Historical PHMSA jurisdictional applicability is not established |
| `OFFSHORE_COUNTY_NAME` | Owner-approved cp1252-decoded printable, nonblank string predicate | No county vocabulary, normalization, geographic inference, or historical compatibility claim |

The readiness distribution is now exactly:

| Readiness | Field count |
|---|---:|
| `READY_FOR_IMPLEMENTATION` | 7 |
| `DESIGN_CANDIDATE` | 22 |
| `BLOCKED` | 4 |
| `EXCLUDED` | 0 |

The 22 Tier 1 exact-token fields remain `DESIGN_CANDIDATE`. The module-load assertions pin the exact seven-field READY set and the four-state counts. `export_production_validators()` remains fail-closed and raises `ValidatorReadinessError` until all 33 fields are READY with validators. **This seven-field promotion is not strict-MDM authorization and does not make the registry exportable.**

### 37.3 Form-only metadata and synthetic test refinements

Non-accepted form-only metadata was added symmetrically for:
- `PIPELINE_FUNCTION`: `TYPE C GATHERING`, with sampled 2022-and-later form provenance and no export effective date.
- `OCS_TYPE`: Rev. 9/2023 OCS choices (Alaska, Atlantic, Gulf of Mexico, Pacific) and later sampled Gulf of America wording, kept distinct from the Train-observed raw token; no export effective date is inferred.
- `OFF_AREA_ACCIDENT_TYPE`: the documented B14 form-choice categories summarized in the Stage 5 evidence plan (shoreline/shore approach, below-water burial/position, splash zone, and riser outside splash zone). These metadata entries are explicitly `FORM_CHOICE_ONLY_NOT_CONFIRMED_EXPORT` and `accepted_by_candidate_validator=False`; they are not added to accepted export tokens. The already Train-observed `PLATFORM` token is not duplicated as form-only metadata.

The test module now inserts the repository's `src` directory into `sys.path` using its own file location, so root-level unittest discovery does not require an externally supplied `PYTHONPATH`. Synthetic tests assert the 7/22/4/0 readiness distribution, the exact seven-field promotion set, fail-closed production export, form-only metadata symmetry/non-acceptance, and rejection of actual trailing LF/CR and other whitespace characters by the numeric `.fullmatch()` validators.

**Exact Owner/Termux command (run from repository root):**

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -p "test_primary_set_a_validators.py" -v
```

Reviewer #1 did not execute this command. Stage 6B-2B is submitted for Owner execution in Termux and Reviewer #2 read-only source audit; no test-pass result is claimed in this record.

### 37.4 Protected baselines, integration boundary, and continuing prohibitions

The following protected files were not modified by Stage 6B-2B:
- `src/tp_cause/mdm_builder.py`: blob `cb5235350828df26f2ba866429cb9e936156467b`
- `docs/layer2/PRIMARY_SET_A_VALIDATOR_STAGE5_PLAN_v1_0.md`: blob `2248030be674f73de793258f55a270806d700f16`
- `docs/layer2/PRIMARY_SET_A_VALIDATOR_CONTRACT_v1_0.md`: blob `c71050d9d4bb252648bdc30ba987b5c9b35662eb`
- `docs/layer2/PRIMARY_SET_A_VALIDATOR_PROMOTION_LEDGER_v1_0.md`: blob `6fb1f312909a7b394249d9b1d716f115c4a221be`

No validators are activated in `build_from_archive()`; no MDM builder integration or real-data MDM materialization is performed or authorized. No real PHMSA archive, incident TXT, Layer 1 data output, or untracked ZIP archive was accessed. No merge or change to `main` was made. No preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training was run or authorized.

**G01 Overall and G04 Overall remain UNRESOLVED.** Real-data MDM and downstream ML remain **NOT AUTHORIZED / STOPPED**. Stage 6B-2B closure requires Owner-reported synthetic test execution and Reviewer #2 read-only review, followed by explicit Owner acceptance. Stage 6C/MDM integration is not authorized by this record.


## 38. Stage 6B-2B Formal Closure — Owner-Reported Termux 31/31 PASS and Reviewer #2 PASS (2026-11-29)

**Direct Owner authorization:** The Owner authorized this single documentation-only closure update on `feat/layer2-mdm-builder-v1`, from audited HEAD `ae5f11802f3dd3bea2cb305ede5eea7d6e1c5c88`. Locked `main` remains `534177f7f52895523743399eea30b40f403ad426`; no merge is authorized or performed.

### 38.1 Audited implementation and pre-closure record identities

| Artifact | Identity |
|---|---|
| Reviewer #2 audited commit | `ae5f11802f3dd3bea2cb305ede5eea7d6e1c5c88` |
| Branch | `feat/layer2-mdm-builder-v1` |
| `src/tp_cause/primary_set_a_validators.py` | `8d11b39aeaaa8bb0f11be96c7fa40ae4f87dfb3c` |
| `tests/test_primary_set_a_validators.py` | `e540153af45a598a6925b9dd8aa81fb48c1dc318` |
| Pre-closure governance-index blob | `6580968000e09044b1234ae9fbcc1f540a32e4e9` |

The Owner reports that all four protected baselines remained unchanged at the audited state:

| Protected file | Git blob |
|---|---|
| `src/tp_cause/mdm_builder.py` | `cb5235350828df26f2ba866429cb9e936156467b` |
| `docs/layer2/PRIMARY_SET_A_VALIDATOR_STAGE5_PLAN_v1_0.md` | `2248030be674f73de793258f55a270806d700f16` |
| `docs/layer2/PRIMARY_SET_A_VALIDATOR_CONTRACT_v1_0.md` | `c71050d9d4bb252648bdc30ba987b5c9b35662eb` |
| `docs/layer2/PRIMARY_SET_A_VALIDATOR_PROMOTION_LEDGER_v1_0.md` | `6fb1f312909a7b394249d9b1d716f115c4a221be` |

The Owner also reports that all three untracked ZIP archives remained untouched: `incident_gas_transmission_gathering_jan2010_present.zip`, `tp_cause_audit_batch1.zip`, and `tp_cause_audit_batch2_ABC_v2.zip`. No archive access is claimed as part of this closure.

### 38.2 Owner-reported Termux synthetic verification

The Owner supplied Termux output reporting execution from the repository root at audited commit `ae5f11802f3dd3bea2cb305ede5eea7d6e1c5c88`, without externally setting `PYTHONPATH=src`.

**Exact command:**

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -p "test_primary_set_a_validators.py" -v
```

**Owner-reported result:** **31 tests run; 31 passed; 0 failures; 0 errors; 0.023 seconds.**

The Owner reports that the four protected baseline blobs listed in §38.1 and all three untracked ZIP archives remained untouched during the test run. This is recorded as **Owner-reported Termux synthetic verification**; Reviewer #1 does not claim to have independently executed the command or inspected the Owner's Termux filesystem. The test inputs were synthetic; this result does not establish real-data validity or MDM integration readiness.

### 38.3 Reviewer #2 read-only source-audit disposition

**Reviewer #2 verdict (Owner-reported):**

> PASS — STAGE 6B-2B BOUNDED VALIDATOR PROMOTION, REFINEMENTS, AND SYNTHETIC TESTS CONFORM TO STAGE 6A/6B-2A CONTRACTS AND OWNER POLICY DECISIONS.

The Owner reports **zero blocking defects**. This is recorded as Reviewer #2's reported read-only source-audit finding. Reviewer #1 does not claim to have independently performed Reviewer #2's audit.

### 38.4 Formal Stage 6B-2B closure and preserved readiness

**Formal disposition: STAGE 6B-2B CLOSED — REVIEWER #2 PASS ACCEPTED; OWNER-REPORTED TERMUX SYNTHETIC TESTS 31/31 PASS.**

The bounded seven-field promotion remains exactly as approved in Stage 6B-2B:

| Readiness | Field count |
|---|---:|
| `READY_FOR_IMPLEMENTATION` | 7 |
| `DESIGN_CANDIDATE` | 22 |
| `BLOCKED` | 4 |
| `EXCLUDED` | 0 |

The seven READY fields are `MOP_PSIG`, `PIR_RADIUS`, `OFF_WATER_DEPTH`, `WATER_DEPTH`, `ONSHORE_STATE_ABBREVIATION`, `OFFSHORE_STATE_ABBREVIATION`, and `OFFSHORE_COUNTY_NAME`. The 22 Tier 1 exact-token fields remain `DESIGN_CANDIDATE`; all four Tier 3 fields remain `BLOCKED` under Owner-selected Option A.

**Production-ready validators remain 7/33, not 33/33.** The `export_production_validators()` guard remains fail-closed and raises `ValidatorReadinessError` until every in-scope field is READY with an implemented validator. The seven-field bounded readiness promotion does not make the registry production-exportable, does not activate validators in `mdm_builder.py`, and does not authorize strict MDM integration.

### 38.5 Boundaries and next-gate status

This closure changes only this governance index. No validator source, test file, MDM builder, Stage 5 plan, Stage 6A contract, or Stage 6B-2A promotion ledger is modified by this closure. No real PHMSA archive, incident TXT, Layer 1 data output, or untracked ZIP was accessed. No real-data MDM was materialized. No merge or change to `main` was made.

No preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training was run or authorized. **G01 Overall and G04 Overall remain UNRESOLVED.** Real-data MDM and downstream ML remain **NOT AUTHORIZED / STOPPED**. Any subsequent gate to address the 22 DESIGN_CANDIDATE and four BLOCKED fields, production integration, or real-data MDM consideration requires separate evidence review and explicit future Owner authorization.


## 39. Stage 6C-1 — Remaining Primary Set A Evidence Resolution and Production-Readiness Assessment v1.0 (2026-11-29)

**Direct Owner authorization:** The Owner authorized a documentation/evidence-only Stage 6C-1 from feature-branch HEAD `676c35f7452fa72e4f8de4dd86feb2b206eb12cd`, with locked `main` unchanged at `534177f7f52895523743399eea30b40f403ad426` and no merge. Authorized files were limited to this governance index and the new assessment artifact.

### 39.1 Artifact identity and evidence boundary

| Artifact | Identity |
|---|---|
| Authorized base | `676c35f7452fa72e4f8de4dd86feb2b206eb12cd` |
| Assessment | `docs/layer2/PRIMARY_SET_A_STAGE6C1_READINESS_ASSESSMENT_v1_0.md` |
| Assessment blob | `8ce67129d10caaa3f737ce311e446001a66b6b26` |
| Assessment creation commit | `d6f0027d291dd083dfba3f1844e3f52d89a8a087` |
| Normative Stage 6A contract blob | `c71050d9d4bb252648bdc30ba987b5c9b35662eb` |
| Stage 6B-2A promotion-ledger blob | `6fb1f312909a7b394249d9b1d716f115c4a221be` |
| Stage 5 plan blob | `2248030be674f73de793258f55a270806d700f16` |

The assessment relies only on documentary evidence already recorded in the Stage 5 plan, Stage 6A contract, Stage 6B-2A promotion ledger, Stage 3 aggregate-only Train audit, and Owner-approved policies. No new public export schema, controlled serialized example, PHMSA clarification, or incident-row evidence was obtained. No real PHMSA incident archive/TXT, Layer 1 output, or untracked ZIP was accessed.

### 39.2 Workstream 1 — 22 Tier 1 candidate-field dispositions

The assessment defines a bounded-promotion criterion for the existing value-only `Callable[[object], bool]` interface. It requires exact recognition of confirmed Train-observed raw tokens, preservation of literal QUOTE_NONE outer quotes, no temporal or row-context claim, explicit non-exhaustiveness caveats, and no interpretation of Boolean non-match as definitive invalidity.

**Eight fields are eligible to be proposed for a future bounded non-temporal promotion review:** `FEDERAL`, `LOCATION_TYPE`, `CROSSING`, `BRIDGE_TYPE`, `WATER_TYPE`, `PIPE_FACILITY_TYPE`, `CLASS_LOCATION_TYPE`, and `PRESSURE_RESTRICTION_IND`.

**Fourteen fields remain DESIGN_CANDIDATE pending evidence/interface resolution:** `COMMODITY_RELEASED_TYPE`, `ON_OFF_SHORE`, `BRIDGE_CROSSING_IND`, `RAILROAD_CROSSING_IND`, `ROAD_CROSSING_IND`, `WATER_CROSSING_IND`, `WATER_SUBTYPE`, `OCS_TYPE`, `OFF_AREA_ACCIDENT_TYPE`, `SYSTEM_PART_INVOLVED`, `COULD_BE_HCA`, `DETERMINATION_METHOD`, `PIPELINE_FUNCTION`, and `SCADA_IN_PLACE_IND`.

The field-level table records raw observed tokens, form-only distinctions, cross-revision conflicts, checkbox/gate semantics, prediction-time caveats, and the evidence required before reconsideration. The eight-field group is eligibility for a future proposal only; no field is promoted by Stage 6C-1.

### 39.3 Workstream 2 — four Tier 3 blockers

All four remain `BLOCKED`:

- `CROSSING_100_FEET`: requires an official versioned PHMSA export schema/field serialization specification establishing exact nonblank tokens, blank semantics, and revision applicability, or written PHMSA clarification/controlled official example.
- `RAILROAD_TYPE`: requires authoritative multi-select serialization documentation or controlled PHMSA examples showing single/multiple selections, delimiter, escaping, order, duplicates, empty selection, and round-trip behavior.
- `ROAD_TYPE`: requires the same evidence, explicitly proving `BORED/DRILLED` is one raw value and demonstrating multi-select serialization; no delimiter is inferred from slash/comma/other punctuation.
- `OFF_ACCIDENT_ORIGIN`: requires a corrected official annotated PDF with the exact export-column overlay, authoritative field-to-question/export mapping, or written PHMSA clarification with revision identity.

If external evidence is unavailable, any opaque/unresolved disposition requires a separate Owner governance/interface decision. A sidecar alone does not change builder semantics or unblock strict MDM.

### 39.4 Consolidated Stage 6C-2 eligibility recommendation

The assessment recommends that a future, separately authorized Stage 6C-2 consider the eight bounded non-temporal candidates for field-specific promotion proposals; retain the other 14 Tier 1 fields as candidates until dependencies are resolved; and retain all four Tier 3 fields as blocked until authoritative evidence or a separately reviewed Owner-approved interface decision exists.

This is a proposal only. The existing readiness distribution remains exactly:

| Readiness | Field count |
|---|---:|
| `READY_FOR_IMPLEMENTATION` | 7 |
| `DESIGN_CANDIDATE` | 22 |
| `BLOCKED` | 4 |
| `EXCLUDED` | 0 |

No readiness state or production code changed. The `export_production_validators()` guard remains fail-closed because 26 fields are not READY.

### 39.5 Boundaries and next-gate status

This Stage 6C-1 pass created the assessment and updated this index only. It did not modify validator source/tests, `mdm_builder.py`, Stage 5 plan, Stage 6A contract, or Stage 6B-2A promotion ledger. It did not promote any field, activate validators, access the real incident archive or untracked ZIPs, or materialize an MDM. No merge or change to `main` occurred.

Preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, and training remain **NOT AUTHORIZED / STOPPED**. **G01 Overall and G04 Overall remain UNRESOLVED.** Stage 6C-2, production integration, and real-data MDM consideration require Reviewer #2 read-only review and separate explicit Owner authorization.

**Stage 6C-1 disposition:** assessment artifact complete; submitted for Reviewer #2 read-only review and Owner decision. No Stage 6C-2 work is authorized by this record.


## 40. Stage 6C-1 Formal Closure — Reviewer #2 Read-Only PASS (2026-11-29)

**Direct Owner authorization:** The Owner authorized this single documentation-only update to this governance index on `feat/layer2-mdm-builder-v1`, from audited HEAD `4a532c31f2863543d0f6e3cd3fd7e6b32b965834`, with locked `main` unchanged at `534177f7f52895523743399eea30b40f403ad426` and no merge. No other file is in scope.

### 40.1 Audited artifact identities

| Artifact | Identity |
|---|---|
| Reviewer #2 audited commit | `4a532c31f2863543d0f6e3cd3fd7e6b32b965834` |
| Branch | `feat/layer2-mdm-builder-v1` |
| Stage 6C-1 assessment | `docs/layer2/PRIMARY_SET_A_STAGE6C1_READINESS_ASSESSMENT_v1_0.md` |
| Assessment blob | `8ce67129d10caaa3f737ce311e446001a66b6b26` |
| Pre-closure governance-index blob | `222f3243594033c24dfea5c3d53bfb3ffff53c94` |

The Owner reports that all six protected baseline files remained unchanged and all three untracked ZIP archives remained untouched at the reviewed state. Reviewer #1 records these as Owner-reported facts and does not claim independent access to the Owner's local untracked archives.

### 40.2 Reviewer #2 read-only review disposition

**Reviewer #2 verdict (Owner-reported):**

> PASS — STAGE 6C-1 READINESS ASSESSMENT & GOVERNANCE INDEX CONFORM TO STAGE 6A/6B CONTRACTS AND GOVERNANCE BOUNDARIES.

The Owner reports **zero blocking defects**. Reviewer #1 records this as Reviewer #2's reported read-only finding and does not claim to have independently performed that review.

Reviewer #2 supplied two non-blocking technical observations for Stage 6C-2 scoping:

1. **Narrow the proposed Tier 1 promotion set to six fully corroborated fields.** Hold `BRIDGE_TYPE` and `WATER_TYPE` at `DESIGN_CANDIDATE`, because their only Train-observed accepted token is `UNCASED`, while the form-only `CASED` choice currently returns `False` under the bounded candidate predicate. This is a conservative treatment of the current non-exhaustive observed-token set; do not treat a Boolean non-match as definitive invalidity.
2. **Keep the Tier 3 resolution paths distinct.** First seek external authoritative PHMSA evidence for the field definitions/serialized representations. If that evidence is unavailable or cannot resolve the issue, any alternative opaque/unresolved treatment requires a separate Owner-approved governance/interface design and, where builder behavior must change, an explicit `mdm_builder.py` amendment. A sidecar or documentation statement alone cannot unblock strict MDM.

These are Reviewer #2's reported technical observations, not independent findings or code changes by Reviewer #1.

### 40.3 Formal Stage 6C-1 closure and unchanged readiness

**Formal disposition: STAGE 6C-1 CLOSED — REVIEWER #2 PASS ACCEPTED; ZERO BLOCKING DEFECTS.**

The assessment remains the documentary disposition for all 26 fields that were non-ready at the Stage 6C-1 baseline. No field is promoted by this closure. Readiness remains exactly:

| Readiness | Field count |
|---|---:|
| `READY_FOR_IMPLEMENTATION` | 7 |
| `DESIGN_CANDIDATE` | 22 |
| `BLOCKED` | 4 |
| `EXCLUDED` | 0 |

**Production-ready validators remain 7/33.** The `export_production_validators()` guard remains fail-closed because 26 fields are not READY. The Stage 6C-1 assessment and its review do not activate validators in `mdm_builder.py`, authorize strict MDM integration, or authorize real-data MDM materialization.

### 40.4 Boundaries and next-gate status

This closure changes only this governance index. The Stage 6C-1 assessment, validator source/tests, `mdm_builder.py`, Stage 5 plan, Stage 6A contract, and Stage 6B-2A promotion ledger remain unchanged. No real PHMSA archive, incident TXT, Layer 1 data output, or untracked ZIP was accessed. No real-data MDM was materialized. No merge or change to `main` occurred.

No preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training was run or authorized. **G01 Overall and G04 Overall remain UNRESOLVED.** Real-data MDM and downstream ML remain **NOT AUTHORIZED / STOPPED**.

Stage 6C-2 is not authorized by this closure. Any field promotion, validator implementation, Tier 3 interface alternative, builder amendment, production integration, or real-data MDM consideration requires a separate explicit Owner authorization after the proposed scope has been reviewed.


## 41. Stage 6C-2 — Bounded Six-Field Tier 1 Promotion, Synthetic Tests & Promotion Ledger (2026-11-29)

**Direct Owner authorization:** The Owner accepted the Stage 6C-1 closure at fd6fc958fdde6a4c3be4da1003e775c291c96b51 and authorized Stage 6C-2 from that feature-branch HEAD, with main locked at 534177f7f52895523743399eea30b40f403ad426 and no merge. Scope was limited to the validator module, its synthetic test file, the new Stage 6C-2 promotion ledger, and this governance index.

### 41.1 Authorized field promotion and resulting readiness

Only these six Tier 1 fields were promoted to READY_FOR_IMPLEMENTATION by exact Train-observed raw-token matching:

- FEDERAL: YES, NO
- LOCATION_TYPE: OPERATOR-CONTROLLED PROPERTY; PIPELINE RIGHT-OF-WAY
- CROSSING: YES, NO
- PIPE_FACILITY_TYPE: INTERSTATE, INTRASTATE
- CLASS_LOCATION_TYPE: CLASS 1 LOCATION; CLASS 2 LOCATION; CLASS 3 LOCATION; CLASS 4 LOCATION
- PRESSURE_RESTRICTION_IND: YES, NO

The implementation does not trim, case-convert, remove quotes, normalize punctuation, or promote form-only choices. Dependency/evidence metadata retain the non-exhaustiveness and historical-continuity caveats. A non-match is not a definitive invalidity finding; no temporal applicability is claimed.

The registry readiness is exactly:

| Readiness | Field count |
|---|---:|
| READY_FOR_IMPLEMENTATION | 13 |
| DESIGN_CANDIDATE | 16 |
| BLOCKED | 4 |
| EXCLUDED | 0 |

The 16 remaining candidates include BRIDGE_TYPE and WATER_TYPE, which remain candidates because form-only CASED is not established as an export token. The four blocked fields remain CROSSING_100_FEET, RAILROAD_TYPE, ROAD_TYPE, and OFF_ACCIDENT_ORIGIN, each with validator=None.

### 41.2 Artifact identities and implementation record

| Artifact | Commit / blob identity |
|---|---|
| Authorized base | fd6fc958fdde6a4c3be4da1003e775c291c96b51 |
| Validator source commit | 403c6480a9541b62b1ee7beb297f9a4b3f84bf43 |
| src/tp_cause/primary_set_a_validators.py blob | 978a89f962f4065f3d46f97cb8b08e8bc63e9297 |
| Synthetic test commit | afa9ff7ed4974019977d0f31d4476b0f496e9c71 |
| tests/test_primary_set_a_validators.py blob | 990f1c2b09c02534c1a0af44e56315f7ff9eb62f |
| Promotion ledger commit | 7d494cebad2eac15c90f50b082a02f89228b694e |
| docs/layer2/PRIMARY_SET_A_STAGE6C2_PROMOTION_LEDGER_v1_0.md blob | ece7951ef5bed2ac1a22ec71c23ce92476f9ca8e |
| Pre-update governance-index blob | 2b41d1130c1c74b8b35eec55144b9a44a7a983ed |

The source module pins the exact 13-field READY set and asserts the 13/16/4/0 readiness counts. The production export function remains fail-closed and raises ValidatorReadinessError while any field is not READY or lacks a validator. The test module preserves repository-root unittest discovery portability without externally setting PYTHONPATH=src and adds synthetic positive/negative coverage for every accepted token across the six promoted fields, including case, leading/trailing/internal whitespace, punctuation, non-string inputs, and the complete CLASS_LOCATION_TYPE LOCATION suffix.

### 41.3 Synthetic test command — Owner execution pending

The exact command for Owner execution from the repository root in Termux is:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -p "test_primary_set_a_validators.py" -v
```

**Execution status at this commit: PENDING.** Reviewer #1 did not execute the command; no test-pass result is claimed. Owner-supplied test output and Reviewer #2's read-only source-audit result should be recorded in a subsequent governance closure.

### 41.4 Protected baselines and continuing prohibitions

The following protected files were independently fetched from the feature branch and their blobs match the Owner-specified baselines:

| Protected file | Verified blob |
|---|---|
| src/tp_cause/mdm_builder.py | cb5235350828df26f2ba866429cb9e936156467b |
| docs/layer2/PRIMARY_SET_A_VALIDATOR_STAGE5_PLAN_v1_0.md | 2248030be674f73de793258f55a270806d700f16 |
| docs/layer2/PRIMARY_SET_A_VALIDATOR_CONTRACT_v1_0.md | c71050d9d4bb252648bdc30ba987b5c9b35662eb |
| docs/layer2/PRIMARY_SET_A_VALIDATOR_PROMOTION_LEDGER_v1_0.md | 6fb1f312909a7b394249d9b1d716f115c4a221be |
| docs/layer2/PRIMARY_SET_A_STAGE6C1_READINESS_ASSESSMENT_v1_0.md | 8ce67129d10caaa3f737ce311e446001a66b6b26 |

No validators are activated in build_from_archive(); no real PHMSA archive, incident TXT, Layer 1 output, or untracked ZIP was accessed; no real-data MDM was materialized. No merge or change to main occurred. Preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, and training remain NOT AUTHORIZED / STOPPED. G01 Overall and G04 Overall remain UNRESOLVED.

Stage 6C-2 is submitted for Owner synthetic execution and Reviewer #2 read-only source audit. Its bounded READY status does not authorize production export, strict MDM integration, or downstream ML.

## 42. Stage 6C-2 Formal Closure — Six-Field Tier 1 Promotion and Reviewer #2 PASS (2026-11-29)

**Direct Owner authorization:** The Owner authorized this single documentation-only update to this governance index on `feat/layer2-mdm-builder-v1`, from feature-branch HEAD `160ef453794a9cfcaa77f94734010b1a41cbe789`, with locked `main` unchanged at `534177f7f52895523743399eea30b40f403ad426` and no merge. Only this index is modified.

### 42.1 Audited implementation and pre-closure artifact identities

| Artifact | Identity |
|---|---|
| Reviewer #2 audited commit | `160ef453794a9cfcaa77f94734010b1a41cbe789` |
| Branch | `feat/layer2-mdm-builder-v1` |
| `src/tp_cause/primary_set_a_validators.py` | `978a89f962f4065f3d46f97cb8b08e8bc63e9297` |
| `tests/test_primary_set_a_validators.py` | `46d77d500482b16612a363978148ad9b1042916f` |
| `docs/layer2/PRIMARY_SET_A_STAGE6C2_PROMOTION_LEDGER_v1_0.md` | `ece7951ef5bed2ac1a22ec71c23ce92476f9ca8e` |
| Pre-closure governance-index blob | `2bc279d6bafe3a40e7b7bbd7c3f4e292b5eeeb74` |

### 42.2 Transparent synthetic-test remediation history

The Owner reports that the first Stage 6C-2 test run at commit `2892fabe3a8f8a6de0f210e8b1e3c2737386e5a5`, using test blob `990f1c2b09c02534c1a0af44e56315f7ff9eb62f`, completed with **34/35 passing and one failure**. The sole failure was a dependency-wording assertion that expected the word “historical” in the `dependency` metadata field, although the historical-continuity caveat is recorded separately in `evidence_status`. This was a test assertion/metadata-field mismatch, not evidence of a production-validator defect.

The separately authorized remediation was a **single-file, tests-only patch** at commit `160ef453794a9cfcaa77f94734010b1a41cbe789`, replacing that assertion with checks for the actual dependency text (`2010–2017` and `PHMSA revisions`). The resulting test blob is `46d77d500482b16612a363978148ad9b1042916f`. No validator source, promotion ledger, or other implementation/contract file changed in that remediation.

**Final Owner-reported Termux verification:** At commit `160ef453794a9cfcaa77f94734010b1a41cbe789`, the Owner ran the exact command below from the repository root, without externally setting `PYTHONPATH=src`:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -p "test_primary_set_a_validators.py" -v
```

**Result reported by Owner: 35 tests run; 35 passed; 0 failures; 0 errors; 0.030 seconds.** This is recorded as Owner-reported Termux synthetic verification. Reviewer #1 did not execute the command or inspect the Owner's Termux filesystem.

The Owner additionally reports that all five protected baseline blobs remained unchanged (`cb523535`, `2248030b`, `c71050d9`, `6fb1f312`, and `8ce67129`) and all three untracked ZIP archives remained untouched: `incident_gas_transmission_gathering_jan2010_present.zip`, `tp_cause_audit_batch1.zip`, and `tp_cause_audit_batch2_ABC_v2.zip`. These are Owner-reported local-state facts; Reviewer #1 does not claim independent access to those archives.

### 42.3 Reviewer #2 read-only source-audit disposition

**Reviewer #2 verdict (Owner-reported):**

> PASS — STAGE 6C-2 SIX-FIELD TIER 1 PROMOTION, SYNTHETIC TESTS, PROMOTION LEDGER & GOVERNANCE INDEX CONFORM TO STAGE 6A/6C-1 CONTRACTS AND OWNER POLICY DECISIONS.

The Owner reports **zero blocking defects**. Reviewer #1 records this as Reviewer #2's reported read-only source-audit finding and does not claim to have independently performed Reviewer #2's audit.

Reviewer #2 supplied one non-blocking documentation note: preserve the initial `2892fabe` 34/35 result and the subsequent single-file tests-only remediation at `160ef453` leading to 35/35. This Section 42 records that sequence explicitly in §42.2; no further code or test change is implied.

### 42.4 Formal Stage 6C-2 closure and preserved readiness

**Formal disposition: STAGE 6C-2 CLOSED — REVIEWER #2 PASS ACCEPTED; ZERO BLOCKING DEFECTS; OWNER-REPORTED TERMUX SYNTHETIC TESTS 35/35 PASS.**

The registry readiness remains exactly:

| Readiness | Field count |
|---|---:|
| `READY_FOR_IMPLEMENTATION` | 13 |
| `DESIGN_CANDIDATE` | 16 |
| `BLOCKED` | 4 |
| `EXCLUDED` | 0 |

The six-field Stage 6C-2 promotion remains limited to `FEDERAL`, `LOCATION_TYPE`, `CROSSING`, `PIPE_FACILITY_TYPE`, `CLASS_LOCATION_TYPE`, and `PRESSURE_RESTRICTION_IND`, using exact Train-observed raw tokens and the recorded non-exhaustiveness/historical-continuity caveats. The other 16 fields remain DESIGN_CANDIDATE; the four Tier 3 fields remain BLOCKED.

**Production-ready validators remain 13/33.** The `export_production_validators()` function remains fail-closed because 20 fields are not READY. The Stage 6C-2 promotion and synthetic test results do not authorize production export, validator activation in `mdm_builder.py`, strict MDM integration, or real-data MDM materialization.

### 42.5 Boundaries and next-gate status

This closure changes only this governance index. The validator module, synthetic tests, Stage 6C-2 promotion ledger, `mdm_builder.py`, Stage 5 plan, Stage 6A contract, Stage 6B-2A promotion ledger, and Stage 6C-1 assessment are not modified by this closure. No real PHMSA archive, incident TXT, Layer 1 data output, or untracked ZIP was accessed. No real-data MDM was materialized. No merge or change to `main` occurred.

No preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training was run or authorized. **G01 Overall and G04 Overall remain UNRESOLVED.** Real-data MDM and downstream ML remain **NOT AUTHORIZED / STOPPED**. Any subsequent gate to address the 16 DESIGN_CANDIDATE and four BLOCKED fields, production integration, or real-data MDM consideration requires separate evidence review and explicit future Owner authorization.

**Stage 6C-2 disposition:** formally closed on the basis of the Owner-reported 35/35 synthetic test run and Reviewer #2's reported read-only PASS. Stage 6D-1 is not authorized by this closure; the proposed scope is presented separately in the Reviewer #1 completion report for Owner and Reviewer #2 review.


## 43. Stage 6D-1 — Remaining Primary Set A Evidence and Interface Assessment (2026-11-29)

**Direct Owner authorization:** The Owner accepted Stage 6C-2 closure at `f02bb0912d9c0e77fce3758e099159b8de1ea72a` (governance-index blob `9bfaf8dd4de5cc9018c9696704d7b0383fc24572`) and authorized Stage 6D-1 as documentation/public-evidence investigation only on `feat/layer2-mdm-builder-v1`, from that HEAD, with `main` locked at `534177f7f52895523743399eea30b40f403ad426` and no merge. Scope was limited to this assessment and this governance-index update.

### 43.1 Artifact identity and scope

| Artifact | Identity |
|---|---|
| Authorized base | `f02bb0912d9c0e77fce3758e099159b8de1ea72a` |
| Assessment commit | `1e10c570ae0f2afb59da4c5154e47d206b2ce106` |
| `docs/layer2/PRIMARY_SET_A_STAGE6D1_EVIDENCE_AND_INTERFACE_ASSESSMENT_v1_0.md` blob | `dbc4215d7167481fad1adb49af3ef524e40a263e` |
| Pre-Section-43 governance-index blob | `9bfaf8dd4de5cc9018c9696704d7b0383fc24572` |
| Branch | `feat/layer2-mdm-builder-v1` |

The assessment consolidates Workstreams A, B, and C for all 20 non-ready fields: 16 DESIGN_CANDIDATE and four BLOCKED. It includes a public source register, field-by-field form evidence/disposition, four blocker-specific external evidence requirements, interface/signature impacts for Options A/B/C and opaque Tier 3 preservation, a recommended Owner decision, and a draft PHMSA clarification request.

### 43.2 Public evidence investigation outcome

The Owner authorized investigation of public PHMSA export documentation, data dictionaries, historical F 7100.2 forms/instructions (2010–2025), and release information, while prohibiting access to the raw incident archive/TXT and untracked ZIPs.

Reviewer #1 opened the PHMSA incident-data landing page, the official F 7100.2 form and instructions index pages, the listed historical form PDFs and instructions PDFs spanning the 2010–2011, 12-2012, 10-2014, 04-2019, 01-2020, 03/05-2022, and 09-2023 revision periods, and the federal Data.gov catalog record. The assessment records each source's URL, PHMSA filename or page identity, revision/period information, and retrieval date (2026-11-29).

**Key finding: NO NEW PUBLIC EXPORT SCHEMA AVAILABLE** outside the incident ZIP was identified in the reviewed public material. PHMSA's landing page says the incident ZIP contains a field/column-description file and a data file. The ZIP was not downloaded, opened, or inspected because the Owner prohibited raw archive access. No new `EXPORT_SCHEMA_CONFIRMED` evidence was established for any of the 20 fields. Form material is classified as `FORM_SEMANTICS_ONLY`; earlier Train aggregates remain `OBSERVED_TRAIN_ONLY`; explicit form changes are marked `REVISION_DEPENDENCY_UNRESOLVED`; PHMSA mapping/serialization questions remain `PHMSA_CLARIFICATION_PENDING`.

**Source hash limitation:** Web-opened PDF contents and metadata were available, but the PDF binary bytes could not be retrieved into the execution environment; direct binary download attempts failed. Therefore the assessment explicitly marks SHA-256 as **not computed** for the newly opened PDFs and HTML pages. It does not substitute extracted-text hashes or invent file digests. This is a transparent traceability limitation and a possible follow-up if Owner requires binary hashes before accepting the source register as complete.

Newly established form-level examples include:
- The water-crossing 100-foot question appears in the 04-2019 and later forms reviewed, but was not found in the 12-2012 or 10-2014 forms.
- Railroad and road crossing choices are expressly multi-select; public form PDFs do not specify export delimiters, escaping, ordering, duplicate handling, or empty-selection serialization.
- The 09-2023 form changes the OCS Gulf choice from Gulf of Mexico (03-2022 form) to Gulf of America.
- The 03-2022/09-2023 forms include Type C Gathering in the pipeline-function choices, absent from the earlier 2011/2012/2014/2019/2020 versions reviewed.
- The 09-2023 form identifies B1 onshore status as auto-populated based on A14; this is a form-level dependency, not proof of export mapping.
- The 09-2023 form contains B13 Origin of Incident, but the prior annotated form review did not identify a matching `OFF_ACCIDENT_ORIGIN` overlay. Exact export mapping remains unresolved.

### 43.3 Workstream A/B disposition and readiness

No field was promoted. The four Tier 3 fields remain `BLOCKED` with `validator=None`; the 16 Tier 1 candidates remain `DESIGN_CANDIDATE`. In particular:
- `COMMODITY_RELEASED_TYPE`, `WATER_SUBTYPE`, `OCS_TYPE`, and `PIPELINE_FUNCTION` show form-vocabulary/revision changes.
- `ON_OFF_SHORE`, crossing indicators, `COULD_BE_HCA`, and `DETERMINATION_METHOD` have form-level conditional/derived dependencies that cannot be established by a value-only predicate.
- `BRIDGE_TYPE` and `WATER_TYPE` retain form-only CASED choices not established as Train-observed export tokens.
- `CROSSING_100_FEET` has a form-revision introduction question but no confirmed export mapping or serialized domain.
- `RAILROAD_TYPE` and `ROAD_TYPE` remain blocked on multi-select serialization; `OFF_ACCIDENT_ORIGIN` remains blocked on exact field-to-question mapping.

Readiness remains exactly:

| Readiness | Field count |
|---|---:|
| `READY_FOR_IMPLEMENTATION` | 13 |
| `DESIGN_CANDIDATE` | 16 |
| `BLOCKED` | 4 |
| `EXCLUDED` | 0 |

**Production-ready validators remain 13/33.** The `export_production_validators()` guard remains fail-closed because 20 fields are not READY.

### 43.4 Workstream C recommendation and interface decision status

The assessment recommends Option A as the current production posture: keep candidates and blockers unchanged. It recommends that any future design-only Stage 6D-2 evaluate a provenance-aware tri-state validator and row/source context, rather than a Boolean token union that would classify unseen values as definitively invalid. The assessment records exact proposed impacts:
- Existing `Callable[[object], bool]` cannot distinguish INVALID from UNRESOLVED.
- A provenance-aware/row-context approach would require a context-aware callable and structured validation outcome, plus context/status plumbing through `build_from_rows`, `build_from_archive`, and the builder's missingness/domain-validation boundary.
- `IYEAR` alone does not establish form/export revision; source schema/form provenance must be explicit. `REPORT_RECEIVED_DATE` must not be presumed to uniquely identify a form revision for original/supplemental/final records.
- Tier 3 opaque-value preservation would require an explicit non-strict raw-preservation policy and builder/MDM schema amendment; it is not validation and does not unblock production export.

No interface decision is adopted by this record. Any Stage 6D-2 design, validator implementation, readiness promotion, builder amendment, opaque-value path, or production integration requires separate Reviewer #2 review and explicit Owner authorization.

### 43.5 Boundaries and continuing prohibitions

Only the new Stage 6D-1 assessment and this governance index are in scope. No validator module, test, `mdm_builder.py`, Stage 5 plan, Stage 6A contract, Stage 6B-2A ledger, Stage 6C-1 assessment, or Stage 6C-2 ledger was modified. No incident TXT, raw PHMSA ZIP, Layer 1 data output, or untracked ZIP was accessed. No real-data MDM was materialized. No merge or change to `main` occurred.

No preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training was run or authorized. **G01 Overall and G04 Overall remain UNRESOLVED.** Real-data MDM and downstream ML remain **NOT AUTHORIZED / STOPPED**.


## 44. Stage 6D-1 Formal Closure and Stage 6D-2 Design-Only Proposal (2026-11-29)

**Direct Owner authorization:** The Owner authorized this single documentation-only update to this governance index on `feat/layer2-mdm-builder-v1`, from feature-branch HEAD `6dd013d33d3fe1b8217dfa4a139566526d89b51d`, with locked `main` unchanged at `534177f7f52895523743399eea30b40f403ad426` and no merge. Only this index is modified.

### 44.1 Audited Stage 6D-1 artifact identities

| Artifact | Identity |
|---|---|
| Reviewer #2 audited commit | `6dd013d33d3fe1b8217dfa4a139566526d89b51d` |
| Branch | `feat/layer2-mdm-builder-v1` |
| `docs/layer2/PRIMARY_SET_A_STAGE6D1_EVIDENCE_AND_INTERFACE_ASSESSMENT_v1_0.md` blob | `dbc4215d7167481fad1adb49af3ef524e40a263e` |
| Pre-closure `docs/governance/PROJECT_RECORDS_INDEX_2026_11_27.md` blob | `675695380e4a2ee999b8a8ef44c5676acf786c40` |

### 44.2 Reviewer #2 read-only review disposition

**Reviewer #2 verdict (Owner-reported):**

> PASS — STAGE 6D-1 EVIDENCE & INTERFACE ASSESSMENT AND GOVERNANCE INDEX CONFORM TO STAGE 6A–6C CONTRACTS AND GOVERNANCE BOUNDARIES.

The Owner reports zero blocking defects. Reviewer #1 records this as Reviewer #2's reported read-only review finding and does not claim to have independently performed Reviewer #2's audit.

Reviewer #2's three non-blocking technical observations are preserved as follows:

1. **Packaged field-description file:** Reviewer #2 noted that the ZIP's packaged field-description file had already been inspected in Stage 1 as the annotated Rev. 9-2023 PDF, rather than a tabular export dictionary. This distinction remains important: the annotated form is not an authoritative tabular export schema and does not establish all serialized field domains or export mappings.
2. **SHA-256 limitation:** Reviewer #2 accepted the transparently disclosed limitation that SHA-256 digests were not computed for the newly opened public PDF/HTML sources, because no fields were promoted in Stage 6D-1. The source-register limitation remains recorded; no digest is inferred or fabricated.
3. **Stage 6D-2 design endorsement:** Reviewer #2 endorsed a design-only Stage 6D-2 specification for a provenance-aware tri-state validation contract (`VALID` / `INVALID` / `UNRESOLVED`) and optional Tier 3 opaque-value preservation, while keeping Option A as the active production posture. This endorsement is not authorization to implement or adopt a new interface.

### 44.3 Formal Stage 6D-1 closure and unchanged production posture

**Formal disposition: STAGE 6D-1 CLOSED — REVIEWER #2 PASS ACCEPTED; ZERO BLOCKING DEFECTS.**

No field was promoted by Stage 6D-1. Option A remains the current production posture: retain all existing readiness states and do not activate, relax, or bypass the production validator guard.

| Readiness | Field count |
|---|---:|
| `READY_FOR_IMPLEMENTATION` | 13 |
| `DESIGN_CANDIDATE` | 16 |
| `BLOCKED` | 4 |
| `EXCLUDED` | 0 |

**Production-ready validators remain 13/33.** The `export_production_validators()` function remains fail-closed because 20 fields are not READY. The four Tier 3 fields remain BLOCKED. No new export schema evidence or field-level promotion was established by this closure.

### 44.4 Stage 6D-2 proposal — bounded design-only specification (not yet authorized)

The following is Reviewer #1's proposed next-stage scope for Owner decision and Reviewer #2 review. It is a proposal only. It does not amend the Stage 6A contract, change the validator interface, alter field readiness, or authorize implementation.

**Proposed objective:** Produce a versioned design specification for representing uncertainty in field-domain validation without conflating it with the existing four-state missingness model, and define the minimum provenance/context contract needed to decide whether a raw value is valid, invalid, or unresolved. Separately assess whether and how Tier 3 raw values could be preserved opaquely without treating them as validated.

#### Workstream A — Provenance-aware tri-state validation semantics

Specify a validation result with exactly three domain-validation outcomes:

- `VALID`: the non-missing raw value is accepted by an applicable, evidence-backed rule for the supplied source context.
- `INVALID`: the value is demonstrably outside an applicable, sufficiently evidenced rule/domain for that source context.
- `UNRESOLVED`: available evidence or context is insufficient to determine validity, including unknown tokens, unavailable revision mappings, or fields whose export serialization is not established.

The specification must define the result payload and error/diagnostic semantics, including how it identifies the field, raw value (without mutation), rule/version, evidence provenance, and reason code. It must state explicitly that an unknown token must not be collapsed into `INVALID` merely because it is absent from a non-exhaustive Train-observed candidate set.

Tri-state domain validation is **separate from missingness classification**. The existing four missingness states and precedence remain unchanged. Missingness is evaluated first; a structurally or semantically missing value is not passed to the domain validator as an ordinary non-missing token. In particular:

- `ELIGIBLE_BUT_BLANK` remains distinct from structural N/A and other existing missingness states.
- Checkbox blanks are not converted to `NO`.
- The exact `UNKNOWN` token on `WATER_DEPTH` retains its existing field-specific treatment and is not generalized to other fields.
- No new missingness state or implicit structural N/A may be introduced by the tri-state design.

The design must define how `UNRESOLVED` is represented downstream and prevent it from being silently coerced to either valid or invalid, or from being used to satisfy a production-readiness requirement.

#### Workstream B — Row/source context contract and interface impact

Design, but do not implement, a minimal immutable validation context. Evaluate the need for distinct fields for:

- incident/event year (`IYEAR`), where available;
- source archive/export release or schema identifier;
- applicable PHMSA form revision/period, if known;
- report type/record lifecycle context where it is genuinely needed and evidenced;
- provenance identifier linking the row to the source artifact and its field-domain rule set.

The specification must distinguish **known context**, **inferred context**, and **unknown context**. It must not infer a form/export revision from `REPORT_RECEIVED_DATE` alone, and must not assume `IYEAR` uniquely identifies a form or export schema. If multiple context dimensions are not independently available, the result must be `UNRESOLVED` rather than a guessed revision assignment.

Document candidate signatures and data-flow impacts without changing code, including:
- the current value-only `Callable[[object], bool]` validator boundary;
- a context-aware validator callable and structured result type;
- the validator registry/spec metadata needed to bind a rule to evidence and effective periods;
- context and result propagation through `build_from_rows` and `build_from_archive`;
- the boundary between missingness classification, raw-value preservation, domain validation, and production export.

Compare a minimal context-aware design with any provenance-tagged token-union alternative. Explain why a token union alone cannot distinguish an invalid value from an unseen but potentially valid value, and why context-aware tri-state semantics may be required for revision-dependent fields. No single interface is adopted by this proposal.

#### Workstream C — Optional Tier 3 opaque raw-value preservation

Assess, as a separate optional design branch, whether raw values for the four currently BLOCKED fields could be retained opaquely for audit/reconciliation without claiming they are valid or enabling strict MDM use:

- `CROSSING_100_FEET`
- `RAILROAD_TYPE`
- `ROAD_TYPE`
- `OFF_ACCIDENT_ORIGIN`

The design must distinguish raw preservation from domain validation. If considered, an opaque value must retain exact source text/serialization and provenance, and carry an explicit unresolved status; it must not be normalized, tokenized, split, or silently interpreted. The design must specify how blank/missing values remain governed by the existing four-state missingness model, how unresolved raw values are represented in any downstream schema, and how they are excluded from production-ready validator export and strict MDM eligibility.

For `RAILROAD_TYPE` and `ROAD_TYPE`, do not propose a delimiter or parsing convention without authoritative evidence. For `OFF_ACCIDENT_ORIGIN`, do not assume the form question and export field mapping are identical without an authoritative mapping. For `CROSSING_100_FEET`, do not infer export serialization or historical availability from the form question alone.

The specification must compare:
- **Option A:** retain current BLOCKED status and do not preserve these values through a new pathway;
- **Option B:** define an explicitly non-production opaque-preservation pathway with provenance and unresolved status;
- the data-integrity, privacy, auditability, schema, and downstream-use consequences of each.

Option A remains active unless and until the Owner separately approves a different policy. Even if Option B is recommended, it must not unblock any Tier 3 field or permit strict MDM export.

#### Required Stage 6D-2 deliverables and review gates

If separately authorized, Stage 6D-2 should produce documentation only:

1. A versioned tri-state validation and provenance contract, including outcome semantics, reason codes, and fail-closed behavior.
2. A versioned row/source-context design, including known/inferred/unknown provenance and explicit temporal/revision limitations.
3. A separate Tier 3 opaque-preservation policy assessment, with Option A retained as the default and any Option B clearly non-production.
4. An interface impact matrix covering validator registry, validator callable/result types, builder entry points, missingness boundary, and any downstream schema implications.
5. A field-level applicability matrix identifying which existing READY/candidate/blocked rules could eventually use tri-state semantics, without promoting any field.
6. A threat/edge-case register covering unknown tokens, mixed revisions, missing context, supplemental/final reports, blank-vs-unknown distinctions, raw serialization fidelity, and accidental coercion of `UNRESOLVED`.
7. A Reviewer #2 read-only review and explicit Owner decision before any implementation or contract adoption.

**Acceptance criteria:** the specification must preserve the present 13/16/4/0 readiness distribution, retain `export_production_validators()` fail-closed, keep Option A active, and make no claim that design documentation establishes export-domain evidence. The design must be internally consistent with the Stage 6A missingness and evidence contract and the Stage 6C promotion ledger.

### 44.5 Boundaries and continuing prohibitions

This closure modifies only `docs/governance/PROJECT_RECORDS_INDEX_2026_11_27.md`. It does not modify the Stage 6D-1 assessment, validator module, synthetic tests, `mdm_builder.py`, Stage 5 plan, Stage 6A contract, Stage 6B-2A promotion ledger, Stage 6C-1 assessment, or Stage 6C-2 promotion ledger. No field is promoted. No real PHMSA archive, incident TXT, Layer 1 data output, or untracked ZIP was accessed. No real-data MDM was materialized. No merge or change to `main` occurred.

No preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training was run or authorized. **G01 Overall and G04 Overall remain UNRESOLVED.** Real-data MDM and downstream ML remain **NOT AUTHORIZED / STOPPED**. Stage 6D-2 remains a proposal only and requires separate direct Owner authorization before any work begins.


## 45. Stage 6D-2 Tri-State Validation, Row/Source Context & Tier 3 Opaque-Preservation Design Specification (2026-11-29)

**Direct Owner authorization:** The Owner accepted the Stage 6D-1 Section 44 closure at commit 546a45875fb5275120c4bc0955fd6bef3c721475 (governance-index blob 61bc829f429502dc6fa0fb0b4c271b16b85e78f0) and directly authorized Reviewer #1 to execute Stage 6D-2 as a documentation-only two-file consolidation on feat/layer2-mdm-builder-v1, from exact HEAD 546a45875fb5275120c4bc0955fd6bef3c721475, with main locked at 534177f7f52895523743399eea30b40f403ad426 and no merge. All design deliverables are consolidated in one Stage 6D-2 specification; this index is the only companion file.

### 45.1 Stage 6D-2 artifact identity

| Artifact | Identity |
|---|---|
| Authorized base / audited prior HEAD | 546a45875fb5275120c4bc0955fd6bef3c721475 |
| Branch | feat/layer2-mdm-builder-v1 |
| docs/layer2/PRIMARY_SET_A_STAGE6D2_TRISTATE_AND_CONTEXT_SPEC_v1_0.md commit | 2e03e353fe1d6028efa2743f60520ad8b48b6c6e |
| docs/layer2/PRIMARY_SET_A_STAGE6D2_TRISTATE_AND_CONTEXT_SPEC_v1_0.md blob | a40051711cfa986cce24fbee87cdcb1762a4277d |
| Companion governance-index update | This Section 45 |
| main | Remains 534177f7f52895523743399eea30b40f403ad426; unchanged |
| Merge | None |

### 45.2 Consolidated design deliverables

The Stage 6D-2 specification consolidates the following documentation-only workstreams:

1. **Workstream A — Tri-state validation and provenance contract:** Defines exactly VALID, INVALID, and UNRESOLVED; a structured immutable result; a controlled reason-code vocabulary; and fail-closed rules. INVALID requires an applicable and sufficiently complete rule. A value absent from a non-exhaustive Train-observed candidate set is UNRESOLVED, not automatically INVALID.
2. **Missingness separation and precedence:** Retains the exact four Stage 6A states (OBSERVED_VALID, STRUCTURAL_NOT_APPLICABLE, ELIGIBLE_BUT_BLANK, INVALID_OR_OUT_OF_DOMAIN) without adding a fifth missingness state. Structural N/A and blank classification precede domain validation. Checkbox blanks remain ELIGIBLE_BUT_BLANK; exact WATER_DEPTH=UNKNOWN remains a nonblank field-specific literal. UNRESOLVED is not coerced into either OBSERVED_VALID or INVALID_OR_OUT_OF_DOMAIN; a future schema must represent validation outcome separately or stop/quarantine unresolved records.
3. **Workstream B — Immutable row/source context:** Specifies event year, export/schema identity, PHMSA form revision, report lifecycle, receipt date, source artifact, row locator, and provenance dimensions, each explicitly marked KNOWN, INFERRED, or UNKNOWN. Neither IYEAR nor REPORT_RECEIVED_DATE alone implies a form/export revision. Insufficient, inferred-only, or conflicting required context yields UNRESOLVED. Context is audit/rule-selection metadata, not a predictive feature.
4. **Workstream C — Tier 3 opaque-preservation assessment:** Separately assesses optional non-production, lossless raw-value retention for CROSSING_100_FEET, RAILROAD_TYPE, ROAD_TYPE, and OFF_ACCIDENT_ORIGIN, without parsing, splitting, normalization, or semantic validation. Option A remains the active production default. Option B is not selected or authorized; opaque preservation would not unblock strict MDM or promote any field.
5. **Interface-impact matrix:** Covers primary_set_a_validators.py, mdm_builder.py, the missingness boundary, downstream MDM schema, source parser/IO Guard provenance, and predictive feature pipeline. It proposes no interface or code change.
6. **33-field applicability matrix:** Lists all locked Primary Set A fields in order, with current readiness and evidence-limited tri-state applicability. No field is promoted.
7. **Edge-case/failure-mode register:** Covers blank and structural N/A precedence, checkbox blanks, WATER_DEPTH=UNKNOWN, numeric lexical behavior, unknown/non-exhaustive tokens, form-only choices, raw quote preservation, revision ambiguity, supplemental/final reports, conflicting provenance, Tier 3 serialization/mapping blockers, opaque-value isolation, and downstream coercion.

### 45.3 Reviewer #2 and Owner review status

**Stage 6D-2 Reviewer #2 read-only review: PENDING.** This section records completion of the authorized design artifact and requests Reviewer #2 review; it does not claim a Reviewer #2 verdict or Owner acceptance of the design. Reviewer #2 should assess the tri-state/missingness separation, context sufficiency, field applicability matrix, Option A/Option B boundary, and two-file scope.

### 45.4 Unchanged readiness and production posture

Stage 6D-2 makes no field promotion and no readiness change.

| Readiness | Field count |
|---|---:|
| READY_FOR_IMPLEMENTATION | 13 |
| DESIGN_CANDIDATE | 16 |
| BLOCKED | 4 |
| EXCLUDED | 0 |

**Production-ready validators remain 13/33.** Option A remains active. All four Tier 3 fields remain BLOCKED. The export_production_validators() guard remains fail-closed because 20 fields are not READY. Option B remains an optional design assessment only; no opaque-preservation pathway is implemented or active.

### 45.5 Two-file scope and continuing prohibitions

The Stage 6D-2 change is limited to exactly these two documentation files:
- docs/layer2/PRIMARY_SET_A_STAGE6D2_TRISTATE_AND_CONTEXT_SPEC_v1_0.md
- docs/governance/PROJECT_RECORDS_INDEX_2026_11_27.md (this Section 45)

No validator source, synthetic tests, mdm_builder.py, or earlier Stage 5/6A/6B/6C/6D-1 plan, contract, ledger, or assessment was modified. No field was promoted. No real PHMSA archive, incident TXT, Layer 1 data output, or untracked ZIP was accessed. No real-data MDM was materialized. No merge or change to main occurred.

No preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training was run or authorized. **G01 Overall and G04 Overall remain UNRESOLVED.** Real-data MDM and downstream ML remain NOT AUTHORIZED / STOPPED. Any implementation of tri-state validation, context construction, Option B opaque preservation, schema changes, or readiness promotion requires a further explicit Owner authorization after Reviewer #2 review.


## 46. Stage 6D-2 Design Specification — Formal Closure (2026-11-29)

**Owner acceptance and closure authorization:** The Owner accepted the Stage 6D-2 tri-state validation, row/source-context, and Tier 3 opaque-preservation design specification and directly authorized this single documentation-only closure update on `feat/layer2-mdm-builder-v1`, from audited HEAD `eb61aabc18d3843bcc736aa253e8d8ad33392ec7`. The Owner reported Reviewer #2 concurrence on the design boundaries. This entry records that concurrence as Owner-reported; it does not represent an independently conducted review by Reviewer #1.

### 46.1 Audited artifact identities and review limitation

| Artifact | Identity |
|---|---|
| Audited feature-branch HEAD | `eb61aabc18d3843bcc736aa253e8d8ad33392ec7` |
| Stage 6D-2 specification | `docs/layer2/PRIMARY_SET_A_STAGE6D2_TRISTATE_AND_CONTEXT_SPEC_v1_0.md` |
| Stage 6D-2 specification blob | `a40051711cfa986cce24fbee87cdcb1762a4277d` |
| Pre-closure governance-index blob | `017e2a26d2fda4fb72cb748a6cf6af0f3504fbab` |
| Branch | `feat/layer2-mdm-builder-v1` |
| `main` | `534177f7f52895523743399eea30b40f403ad426`, unchanged |
| Merge | None |

The Owner reported that full file attachments were unavailable in the review interface. Accordingly, this closure relies on the verified commit/blob identities, the previously completed scope and protected-file checks, and review of the design boundaries recorded by the Owner. It does not claim that Reviewer #1 independently inspected unavailable attachment bytes in the Owner's interface. The Owner confirmed that all nine protected baseline files remained unchanged and all three untracked ZIP archives remained untouched.

### 46.2 Reviewer #2 design-boundary concurrence

The Owner reported Reviewer #2's concurrence on these controlling boundaries:

1. The four-state missingness model remains separate from tri-state validation outcomes `VALID`, `INVALID`, and `UNRESOLVED`. Tri-state outcomes do not add a fifth missingness state or replace the existing missingness classifications.
2. PHMSA form revisions must not be guessed from `IYEAR` or `REPORT_RECEIVED_DATE` alone. Insufficient, inferred-only, or conflicting required source context must remain unresolved.
3. Option A remains the active production posture for the four Tier 3 fields; no opaque-preservation pathway is selected or authorized.
4. The readiness distribution remains exactly `13 READY_FOR_IMPLEMENTATION / 16 DESIGN_CANDIDATE / 4 BLOCKED / 0 EXCLUDED`.

These boundaries are consistent with the Stage 6D-2 specification. No field promotion or production interface adoption is implied by design closure.

### 46.3 Formal Stage 6D-2 closure and unchanged production posture

Stage 6D-2 is **CLOSED — DESIGN SPECIFICATION ACCEPTED**. The specification remains the governing design artifact for any separately authorized future implementation planning. In particular:

- The four existing missingness states and their precedence remain unchanged.
- `UNRESOLVED` remains distinct from both valid and invalid domain outcomes; it must not be silently coerced into either.
- Event year, export/schema identity, form revision, report lifecycle, receipt date, source artifact, row locator, and provenance remain distinct context dimensions with explicit knowledge status. Neither `IYEAR` nor `REPORT_RECEIVED_DATE` alone establishes a PHMSA form/export revision.
- Option A remains active. All four Tier 3 fields remain `BLOCKED`; Option B opaque preservation is not selected, implemented, or authorized.
- Readiness remains:

| Readiness | Field count |
|---|---:|
| READY_FOR_IMPLEMENTATION | 13 |
| DESIGN_CANDIDATE | 16 |
| BLOCKED | 4 |
| EXCLUDED | 0 |

**Production-ready validators remain 13/33.** The `export_production_validators()` guard remains fail-closed because 20 fields are not READY. No claim is made that the design specification supplies missing PHMSA export-domain evidence.

### 46.4 Scope and continuing prohibitions

This closure modifies only `docs/governance/PROJECT_RECORDS_INDEX_2026_11_27.md`. The Stage 6D-2 specification and all nine protected baseline files remain unchanged; no validator, test, or `mdm_builder.py` code was modified. No field was promoted. No real PHMSA archive, incident TXT, Layer 1 output, or untracked ZIP was accessed. No real-data MDM was materialized. No merge or change to `main` occurred.

No preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training was run or authorized. **G01 Overall and G04 Overall remain UNRESOLVED.** Real-data MDM and downstream ML remain **NOT AUTHORIZED / STOPPED**. Any implementation or interface adoption requires a separate direct Owner authorization.

### 46.5 Proposed next gate — Stage 6D-3A synthetic-only tri-state interface prototype (proposal only)

The recommended next bounded step is an isolated **Stage 6D-3A — Synthetic-Only Tri-State Interface Prototype**, rather than a raw-MDM or non-strict real-data pathway. This is a proposal only and is **not authorized by this closure**.

If separately authorized, the prototype should be confined to a new standalone interface module and its synthetic unit tests. It should not modify or integrate with `primary_set_a_validators.py`, `mdm_builder.py`, the current production export guard, or any existing MDM pipeline. Its acceptance scope should be limited to:

1. Immutable tri-state result representation with the exact outcomes `VALID`, `INVALID`, and `UNRESOLVED`, controlled reason codes, and rule/evidence identity.
2. Immutable source-context representation that keeps event year, export/schema identity, form revision, report lifecycle, receipt date, source artifact, row locator, and provenance distinct; unknown, inferred-only, insufficient, or conflicting required context must produce `UNRESOLVED`.
3. Synthetic examples proving that `INVALID` is returned only when an applicable and sufficiently complete rule exists; an unrecognized value against a non-exhaustive candidate domain must return `UNRESOLVED`, not `INVALID`.
4. Tests proving strict separation from the four-state missingness model, including blank and structural-N/A precedence, checkbox blanks, and the field-specific `WATER_DEPTH=UNKNOWN` case.
5. Tests proving that `UNRESOLVED` cannot be exported as `VALID` or `INVALID`, cannot pass a production-readiness guard, and cannot silently enter a predictive feature matrix.
6. No PHMSA incident data, raw archives, Layer 1 outputs, ZIPs, real-data MDM, field promotion, production integration, or model/ML execution.

The prototype should end with a Reviewer #2 read-only review and a separate Owner decision on whether the interface contract is mature enough for a later integration design. Option A remains the production default throughout. A non-strict/raw-MDM pathway should not be the next step: it would introduce builder and downstream-schema semantics before the tri-state contract has been exercised, and it would not resolve the four Tier 3 evidence blockers.

**No Stage 6D-3A work is authorized by this proposal.** A separate direct Owner authorization must specify the exact files and permitted changes before implementation begins.


## 47. Stage 6D-3A Synthetic-Only Tri-State Interface Prototype (2026-11-29)

**Direct Owner authorization:** The Owner accepted Stage 6D-2 closure at commit `9f31acfdb1bf1e15bf88c8d89a4842ccbdb04ba2` and directly authorized Stage 6D-3A on `feat/layer2-mdm-builder-v1`, from that exact base, with `main` locked at `534177f7f52895523743399eea30b40f403ad426` and no merge. The authorized scope was limited to the standalone synthetic prototype, its synthetic-only tests, and this governance-index entry.

### 47.1 Artifact and commit identities

| Artifact | Commit | Git blob |
|---|---|---|
| `src/tp_cause/tristate_validation_prototype.py` | `d06145e3e2e51f104ab3371e3bf949d4bc3259e1` | `9c9470499e47c21f2d807f9f4edf79c9c4a15b63` |
| `tests/test_tristate_validation_prototype.py` | `9d5f6ce6ad92626f6e476bc627f47ecd2c2c0769` | `bf63228df5e0a3e41feb7996cc8b94e6272a45e0` |
| Governance index, Section 47 initial update | `f8be9f42f5ff11bf1fc24dcd25fa261e03f5c5fe` | `875d246282a3b38580a09dcf1a45f9947e7910ed` |

Authorized base HEAD: `9f31acfdb1bf1e15bf88c8d89a4842ccbdb04ba2`.  
Branch: `feat/layer2-mdm-builder-v1`.  
`main`: `534177f7f52895523743399eea30b40f403ad426`, unchanged; no merge.

### 47.2 Prototype contract and implementation boundary

The new standard-library-only module is standalone and synthetic-only. It does not import, wrap, or integrate with `primary_set_a_validators.py`, `classify_missingness()`, or `mdm_builder.py`.

It defines:

- Immutable `VALID`, `INVALID`, and `UNRESOLVED` outcomes; frozen result, rule, context-datum, and source/row-context records; and a closed `ReasonCode` enum.
- Explicit rule identity/version, validation scope, evidence references, candidate-domain exhaustiveness, required context dimensions, and optional explicitly mapped form revisions.
- Context dimensions for event year, export/schema identity, form revision, report lifecycle, receipt date, source artifact, row locator, and provenance. Every dimension carries `KNOWN`, `INFERRED`, `UNKNOWN`, or explicit `CONFLICT` knowledge status.
- No derivation of form revision from `IYEAR` or `REPORT_RECEIVED_DATE`. Unknown revision, inferred-only revision, conflicting revision, and known-but-unmapped revision produce `UNRESOLVED` with controlled reason codes.
- Fail-closed handling: missing rule evidence yields `UNRESOLVED`; an unknown token outside a non-exhaustive candidate set yields `UNRESOLVED`; `INVALID` is permitted only for a complete rule after its required context is satisfied.
- Missingness-first boundary enforcement: blank raw strings are rejected from domain validation for prior handling by the existing missingness boundary. The prototype separately names the four existing missingness states but does not classify, mutate, or project tri-state results into them. `UNRESOLVED` cannot be consumed as `VALID` or `INVALID`.
- Production export and four-state projection guards that always fail closed because this prototype is not a production implementation.

The context fingerprint is a deterministic SHA-256 digest of the immutable context representation; it is an in-memory prototype identity, not a digest of a PHMSA source artifact or incident row.

### 47.3 Synthetic test coverage and execution status

The test module inserts the repository `src` directory for portable repository-root `unittest` discovery and uses synthetic fixtures only. Coverage includes:

1. All three outcome classifications and controlled reason codes.
2. Non-exhaustive candidate domains and incomplete evidence.
3. Missing, inferred, conflicting, and known-but-unmapped form revision context.
4. Explicit proof that known `IYEAR` and `REPORT_RECEIVED_DATE` do not infer form revision.
5. Frozen context, context datum, rule, result, and immutable evidence-reference behavior.
6. Raw-value preservation and blank-precedence rejection.
7. Separation of the exact four-state missingness vocabulary from tri-state outcomes.
8. Refusal to coerce `UNRESOLVED`, four-state projection guard, and always-failing production export guard.

**Owner Termux execution: PENDING.** No Python test execution or test-pass claim is made in this record.

Exact command for execution from the repository root:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -p "test_tristate_validation_prototype.py" -v
```

After the Owner supplies the test output, the exact audited source/test blobs should be submitted for Reviewer #2 read-only review. A passing synthetic suite does not establish PHMSA domain validity, source-revision applicability, production readiness, or permission to integrate the prototype.

### 47.4 Unchanged readiness and production posture

Stage 6D-3A makes no field promotion and does not alter the production validator registry.

| Readiness | Field count |
|---|---:|
| READY_FOR_IMPLEMENTATION | 13 |
| DESIGN_CANDIDATE | 16 |
| BLOCKED | 4 |
| EXCLUDED | 0 |

Option A remains the active production posture. Production-ready validators remain 13/33. The existing `export_production_validators()` in the production registry remains fail-closed. The new prototype's own export guard also always fails closed.

### 47.5 Exact scope and continuing prohibitions

The Stage 6D-3A change is limited to exactly:
- `src/tp_cause/tristate_validation_prototype.py`
- `tests/test_tristate_validation_prototype.py`
- `docs/governance/PROJECT_RECORDS_INDEX_2026_11_27.md` (this Section 47)

The following protected files remain outside scope and must remain unchanged: `src/tp_cause/primary_set_a_validators.py` (baseline blob `978a89f962f4065f3d46f97cb8b08e8bc63e9297`), `tests/test_primary_set_a_validators.py` (baseline blob `46d77d500482b16612a363978148ad9b1042916f`), and `src/tp_cause/mdm_builder.py` (baseline blob `cb5235350828df26f2ba866429cb9e936156467b`). No earlier Stage 5/6A/6B/6C/6D planning, contract, ledger, assessment, or specification document is modified. No field is promoted; no production validator integration or real-data MDM is authorized.

No real PHMSA archive, incident TXT, Layer 1 data output, or untracked ZIP was accessed. No preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training was run or authorized. No merge or change to `main` occurred. **G01 Overall and G04 Overall remain UNRESOLVED.** Real-data MDM and downstream ML remain **NOT AUTHORIZED / STOPPED**. Stage 6D-3A remains a synthetic-only prototype pending Owner execution of the tests, Reviewer #2 read-only review, and a separate Owner decision before any integration work.


### 47.6 Final source/test refinement trail

The initial source and test commits were followed by two in-scope refinements before Owner execution:

- Source refinement commit `23aab096e5698bef6f2c6fb78980f6ca8cdfdc1e` (final source blob `9787b970e6a5c65c106129870a24a1677a931b87`) makes context values immutable scalars and requires explicit authoritative `form_revision` context for `VERSIONED_TOKEN_DOMAIN` rules. Context-free observed-token recognition uses the narrower `OBSERVED_TOKEN_MATCH` scope. It also adds a guard preventing tri-state result/outcome objects from being used as predictive features.
- Test refinement commit `8a15f45172c07a60440dcbc518925db1e2b063d6` (final test blob `398691e09ccb745e36ca72574723f18a67dc5ee9`) adds tests for mutable-context rejection, versioned-rule construction requirements, and predictive-feature isolation. The final suite contains 27 test methods.

The final source/test blob identities in Section 47.1 supersede their initial creation blobs. The initial commits `d06145e3e2e51f104ab3371e3bf949d4bc3259e1` and `9d5f6ce6ad92626f6e476bc627f47ecd2c2c0769` remain in branch history as the original creation commits.

The refinements do not add a production integration path. A versioned token rule cannot be constructed without requiring authoritative form-revision context; a non-exhaustive observed-token match can be reported only at the narrower observed-token scope. Test execution remains pending.


### 47.7 Final governance-index identity and branch verification

The first Section 47 governance-index update is committed as follows:

- Governance-index commit: `f8be9f42f5ff11bf1fc24dcd25fa261e03f5c5fe`.
- Governance-index blob at that commit: `875d246282a3b38580a09dcf1a45f9947e7910ed`.
- The final source and test blobs remain `9787b970e6a5c65c106129870a24a1677a931b87` and `398691e09ccb745e36ca72574723f18a67dc5ee9`.

The final governance-index identity for this completed Stage 6D-3A work is reported in the completion message. The GitHub compare from the authorized base `9f31acfdb1bf1e15bf88c8d89a4842ccbdb04ba2` to the pre-amendment Section 47 commit `f8be9f42f5ff11bf1fc24dcd25fa261e03f5c5fe` reported exactly three changed paths: this governance index, the new prototype module, and the new synthetic test module; three commits ahead, zero behind. The branch ref was verified at that commit. The `main` ref was independently read and remained exactly `534177f7f52895523743399eea30b40f403ad426`. No merge occurred.

The protected production validator, its existing test file, and `mdm_builder.py` were fetched at the branch HEAD and their blobs matched the Owner-specified baselines. No local/untracked archive was accessed; no claim of a new local filesystem inspection is made. The Owner's Termux test run remains pending.

## 48. Stage 6D-3A Owner-Reported Termux Synthetic Test Execution (2026-11-29)

**Owner-reported runtime evidence:** The Owner reports executing the Stage 6D-3A synthetic-only test suite in Termux on `feat/layer2-mdm-builder-v1` at commit `af5519e146b5ecb84e155eab55721a04430dc98f`. The supplied terminal output reports:

- Command: `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -p "test_tristate_validation_prototype.py" -v`
- Result: `Ran 27 tests in 0.011s — OK`
- Passed: 27; failures: 0; errors: 0.

This is explicitly **Owner-reported Termux runtime evidence**. Reviewer #1 did not independently execute the test suite, and this entry does not represent an independent reproduction or CI result.

### 48.1 Source-review status and artifact identities

The final Stage 6D-3A implementation/test identities at the reported execution commit are:

| Artifact | Git blob |
|---|---|
| `src/tp_cause/tristate_validation_prototype.py` | `9787b970e6a5c65c106129870a24a1677a931b87` |
| `tests/test_tristate_validation_prototype.py` | `398691e09ccb745e36ca72574723f18a67dc5ee9` |

**Reviewer #2 read-only source audit: PENDING.** The Owner reports that file attachments remain unavailable in the review session; therefore Reviewer #2's source audit of these post-`9f31acfdb1bf1e15bf88c8d89a4842ccbdb04ba2` Stage 6D-3A source and test files has not yet been completed. The Owner-reported passing test run does not substitute for that source audit.

The pending Owner test-execution statements in Sections 47.3 and 47.7 are historical snapshots and are superseded only as to the execution status by this Section 48. The Reviewer #2 source-audit status remains pending.

### 48.2 Unchanged production readiness and governance posture

The Termux synthetic test result makes no production field promotion and does not change the production validator registry. The readiness distribution remains exactly:

| Readiness | Field count |
|---|---:|
| READY_FOR_IMPLEMENTATION | 13 |
| DESIGN_CANDIDATE | 16 |
| BLOCKED | 4 |
| EXCLUDED | 0 |

**Production-ready validators remain 13/33.** Option A remains the active production posture. The production `export_production_validators()` guard remains fail-closed because 20 fields are not READY. All four Tier 3 fields remain BLOCKED. **G01 Overall and G04 Overall remain UNRESOLVED.**

### 48.3 Scope and continuing prohibitions

This entry records only the Owner-reported synthetic test execution and the pending independent source audit. It does not authorize or perform source/test changes, field promotion, production integration, or changes to any planning, contract, ledger, assessment, or specification document. `main` remains locked at `534177f7f52895523743399eea30b40f403ad426`; no merge is authorized or performed.

No real PHMSA archive, incident TXT, Layer 1 data output, or untracked ZIP was accessed. No real-data MDM was materialized. Preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, and training remain **NOT AUTHORIZED / STOPPED**. The passing synthetic test result does not establish PHMSA domain validity, temporal correctness, production readiness, G01 passage, or G04 passage. Any next implementation or analytical phase requires the applicable independent review and separate direct Owner authorization.

## 49. Stage 6D-3A Formal Closure — Synthetic-Only Prototype and Tests (2026-11-29)

**Stage disposition: CLOSED — SYNTHETIC-ONLY PROTOTYPE AND TESTS.** This closure records the Owner-reported Termux test execution and the Owner-reported completion of Reviewer #2's read-only source audit. It does not constitute production integration, real-data validation, or promotion of any field.

### 49.1 Audited commit and artifact identities

The Owner reports that Reviewer #2 completed the read-only source audit at commit `c58fc24c14bb25762674429a82a010b9bbc993de` on `feat/layer2-mdm-builder-v1`, with the following identities:

| Artifact | Git blob |
|---|---|
| `src/tp_cause/tristate_validation_prototype.py` | `9787b970e6a5c65c106129870a24a1677a931b87` |
| `tests/test_tristate_validation_prototype.py` | `398691e09ccb745e36ca72574723f18a67dc5ee9` |
| Governance index before this Section 49 closure update | `34a1312e5d3f5d4376e1759f13fb0c9413c694e0` |

The audit was reported against the post-`9f31acfdb1bf1e15bf88c8d89a4842ccbdb04ba2` Stage 6D-3A implementation and test files. The Owner further reports that all protected baseline files were unchanged and all three untracked ZIP archives remained untouched. These are recorded as Owner-reported audit findings; Reviewer #1 did not independently access the local untracked archives.

### 49.2 Reviewer #2 read-only audit verdict

**Owner-reported Reviewer #2 verdict:**

> PASS — STAGE 6D-3A SYNTHETIC-ONLY TRI-STATE VALIDATION PROTOTYPE & TESTS CONFORM TO STAGE 6D-2 DESIGN BOUNDARIES AND OWNER GUARDRAILS

The Owner reports zero blocking defects and three minor, non-blocking observations reserved for future integration design:

1. Broaden `reject_validation_metadata_as_feature()` to also reject `ReasonCode`, `KnowledgeStatus`, `ValidationScope`, `ContextDatum`, and `SourceRowContext`.
2. When Tier 3 opaque preservation is prototyped, route `ValidationScope.OPAQUE_PRESERVATION` explicitly to `ReasonCode.FIELD_BLOCKED`.
3. Add an explicit `isinstance(context, SourceRowContext)` check and reuse `_CONTEXT_FIELDS`.

These observations are not defects requiring a Stage 6D-3A source change. They are retained as integration considerations for a separately specified and authorized future gate. No Python source, test, or builder change is made by this closure.

### 49.3 Owner-reported synthetic runtime evidence

The Owner reports that the exact Stage 6D-3A synthetic-only test suite was executed in Termux at commit `af5519e146b5ecb84e155eab55721a04430dc98f` with:

- 27 tests run; 27 passed.
- 0 failures; 0 errors.
- Runtime: 0.011 seconds.
- Terminal result: `Ran 27 tests in 0.011s — OK`.

This remains explicitly **Owner-reported runtime evidence**. Reviewer #1 did not independently execute the tests. Reviewer #2's reported read-only source audit and the Owner-reported test run are separate evidence items.

Section 48's pending Reviewer #2 source-audit status is superseded by this Section 49 report of the Owner-confirmed audit completion. Section 48 remains the historical record of the test execution and its status at that time.

### 49.4 Production readiness and fail-closed posture preserved

Stage 6D-3A closure does not promote any production field and does not change the production validator registry. The readiness distribution remains:

| Readiness | Field count |
|---|---:|
| READY_FOR_IMPLEMENTATION | 13 |
| DESIGN_CANDIDATE | 16 |
| BLOCKED | 4 |
| EXCLUDED | 0 |

**Production-ready validators remain 13/33.** Option A remains the active production posture. The production `export_production_validators()` guard remains fail-closed because 20 fields are not READY. No Tier 3 field is promoted. **G01 Overall and G04 Overall remain UNRESOLVED.**

### 49.5 Closure boundary and continuing prohibitions

This formal closure applies only to the Stage 6D-3A synthetic-only tri-state prototype and its tests against the Stage 6D-2 design boundaries. It does not establish real-PHMSA domain validity, export serialization correctness, temporal validity, production readiness, or passage of G01/G04. It does not authorize prototype modifications, production validator integration, MDM materialization, or field promotion.

No real PHMSA archive, incident TXT, Layer 1 data output, or untracked ZIP was accessed for this closure. No real-data MDM was materialized. Preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, and training remain **NOT AUTHORIZED / STOPPED**. `main` remains locked at `534177f7f52895523743399eea30b40f403ad426`; no merge is authorized or performed. Any Stage 6D-3B work requires a separate Owner decision and explicit authorization after its scope has been reviewed.


## 50. Stage 6D-3B Synthetic-Only MDM Validation Adapter and Leakage-Control Prototype (2026-11-29)

**Stage disposition: IMPLEMENTED — SYNTHETIC-ONLY PROTOTYPE; OWNER TERMUX EXECUTION AND REVIEWER #2 READ-ONLY AUDIT PENDING.** This gate was directly authorized as one bounded implementation gate, consolidating the adapter contract under the already-locked Stage 6D-2 specification. No separate spec-only gate was created.

### 50.1 Authorization and implementation commits

The Owner accepted Section 49 at base `28f3e29e1c845dc546723e3164fdd8ab779dcafd` (pre-change governance-index blob `ff3fa4f0886b697320da4a012237420cbe2d9671`) and authorized exactly four source/test files plus this governance-index entry on `feat/layer2-mdm-builder-v1`.

| Artifact | Commit |
|---|---|
| `src/tp_cause/tristate_validation_prototype.py` | `bea54cc8d0226b10bf6239fdf7ae1f8b462798c2` |
| `tests/test_tristate_validation_prototype.py` | `a2d9126234a09d15139a47d49aad6a2339cd5c1f` |
| `src/tp_cause/mdm_validation_adapter_prototype.py` | `0b8df489236d2667ad6cfaa124cd0301bd69e346` |
| `tests/test_mdm_validation_adapter_prototype.py` | `a179485dfbd9f775c40fc2acde63149797002cd5` |

The implementation source/test head before the Section 50 governance update is `a179485dfbd9f775c40fc2acde63149797002cd5`. The branch remains separate from `main`; no merge was performed.

### 50.2 Exact implementation file blobs

| Artifact | Git blob |
|---|---|
| `src/tp_cause/tristate_validation_prototype.py` | `ce846053a292a2b31e2d1211482eb8baeec161b1` |
| `tests/test_tristate_validation_prototype.py` | `061549c10ea6b461a17bbdcdef1bd4b3de640d06` |
| `src/tp_cause/mdm_validation_adapter_prototype.py` | `a6ccd758759cc8a1b20423932c2241a03f7cfacb` |
| `tests/test_mdm_validation_adapter_prototype.py` | `8ee29c457fb605a784ae1bf69b25091f9e0cc0b0` |

The four source/test commits change exactly these four authorized paths. This Section 50 update is the fifth authorized path.

### 50.3 Implemented synthetic-only boundaries

The Stage 6D-3A refinements are limited to Reviewer #2's three non-blocking observations:

1. `SourceRowContext` validates dimensions through the shared `_CONTEXT_FIELDS` set; `evaluate_domain()` explicitly rejects a non-`SourceRowContext` context by failing closed.
2. `OPAQUE_PRESERVATION` returns `UNRESOLVED / FIELD_BLOCKED` before accepted-token matching or non-exhaustive-domain fall-through.
3. `reject_validation_metadata_as_feature()` rejects `Outcome`, `ValidationResult`, `ReasonCode`, `KnowledgeStatus`, `ValidationScope`, `ContextDatum`, and `SourceRowContext`.

The new standard-library-only adapter accepts caller-supplied synthetic decoded rows, an explicit typed row context, and a field-keyed `ValidationRule` registry. It performs no file I/O, archive access, network access, production builder integration, or access to PHMSA/Layer 1 data.

The adapter emits two separate immutable outputs:

- `RawMDMValues`: a read-only mapping preserving decoded raw strings exactly, without trimming, normalization, token rewriting, or in-place mutation.
- `ValidationSidecar`: immutable per-field audit records carrying tri-state outcomes where applicable, controlled reason codes, rule identity/version, evidence references, and context fingerprint. Blank/whitespace-only cells are routed to the separate missingness boundary and deliberately carry no tri-state outcome or reason code.

Missing or wrongly typed context fails closed. Rule-required inferred, unknown, conflicting, or unmapped context remains `UNRESOLVED`. Opaque-preservation fields are explicitly `UNRESOLVED / FIELD_BLOCKED`. Predictive-feature projection uses only `RawMDMValues` and a separate explicit allowlist; reserved validation/context metadata names and metadata objects are rejected. The adapter's production-export guard always fails closed.

### 50.4 Synthetic test coverage and Owner execution

The new test module uses synthetic fixtures only and inserts the repository `src` path for portable repository-root `unittest` discovery. Coverage includes:

- Explicit typed, missing, wrongly typed, inferred, unknown, conflicting, and row-isolated context.
- Exact match, non-exhaustive-domain unresolved behavior, and opaque-preservation `FIELD_BLOCKED`.
- Missingness-first routing without tri-state coercion for blank/whitespace values.
- Exact raw-value preservation and immutable raw/sidecar outputs.
- Rule-registry typing and field-key integrity.
- Predictive feature allowlisting, metadata-key/value leakage rejection, deterministic output, and fail-closed production export.

The Stage 6D-3A suite is extended only for the three Reviewer #2 observations: wrong context type, opaque-preservation routing, and rejection of all listed validation/context metadata types.

**Owner Termux execution: PENDING. No runtime test pass is claimed.** Run from the repository root after fetching the latest feature branch:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -p "test_*prototype.py" -v
```

This discovers both Stage 6D-3A and Stage 6D-3B synthetic prototype suites. Reviewer #1 did not independently execute the tests.

### 50.5 Preserved readiness, production posture, and exclusions

No field is promoted. The readiness distribution remains:

| Readiness | Field count |
|---|---:|
| READY_FOR_IMPLEMENTATION | 13 |
| DESIGN_CANDIDATE | 16 |
| BLOCKED | 4 |
| EXCLUDED | 0 |

Option A remains active; production-ready validators remain 13/33; the production `export_production_validators()` remains fail-closed. No production MDM integration is implemented; the adapter's own production-export guard also remains fail-closed. Tier 3 fields remain blocked. **G01 Overall and G04 Overall remain UNRESOLVED.**

The protected files `src/tp_cause/mdm_builder.py`, `src/tp_cause/primary_set_a_validators.py`, and `tests/test_primary_set_a_validators.py` were verified at the Owner-specified baseline blobs before implementation and were not included in the changed paths. No earlier Stage 5/6A/6B/6C/6D planning, contract, ledger, assessment, or specification document was changed.

No real PHMSA archive, incident TXT, Layer 1 output, or untracked ZIP was accessed. No real-data MDM was materialized. No field promotion, preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training was performed or authorized. No merge to `main` occurred. Stage 6D-3B remains synthetic-only pending Owner test execution and Reviewer #2 read-only source audit.


### 50.6 Follow-up hardening before Owner test execution

A final source-level hardening pass was applied within the same five-file authorization before Owner test execution:

- Opaque-preservation rules now route to `UNRESOLVED / FIELD_BLOCKED` immediately after raw blank-precedence and rule-type checks, independently of missing or incomplete context and before evidence/context/domain matching. The adapter explicitly preserves this routing even when the row context is absent.
- The predictive-feature guard's reserved names now include all eight source-context dimensions, missingness/validation audit fields, and adapter/sidecar identifiers. It also rejects nested mapping/sequence/set values in a candidate feature matrix rather than allowing opaque containers to bypass scalar metadata checks.
- Added synthetic tests for opaque blocking with absent context, context-dimension feature-key rejection, and nested feature-value rejection.

These follow-up edits supersede the corresponding earlier Stage 6D-3B source/test blobs in Sections 50.1–50.2. The latest source/test commits and blobs are recorded in the Owner-facing completion report. No additional file path was changed. Owner Termux execution and Reviewer #2 audit remain pending.


### 50.7 Final refinement commit and superseding blob identities

The final hardening changes were committed within the same five-path authorization:

| Final refinement | Commit |
|---|---|
| Opaque-preservation precedence in `tristate_validation_prototype.py` | `fd0f5c49a333c62dba9385c91af5005ab9de70c2` |
| Expanded context/validation metadata and nested-value leakage guards in `mdm_validation_adapter_prototype.py` | `d820e051a61bd8ea317d6f51381ab8026d6a527a` |
| Additional synthetic tests for context-independent opaque blocking and metadata leakage | `f5c649349386681ad88a505d692e89868694e9ac` |

These final blobs supersede the earlier Stage 6D-3B blob values listed in Section 50.2:

| Artifact | Final Git blob |
|---|---|
| `src/tp_cause/tristate_validation_prototype.py` | `0fbe5dece2bff979fe396d38788f69956b3252dd` |
| `tests/test_tristate_validation_prototype.py` | `061549c10ea6b461a17bbdcdef1bd4b3de640d06` |
| `src/tp_cause/mdm_validation_adapter_prototype.py` | `894d95127daf9704d8d5f0a5386f5eea74010f60` |
| `tests/test_mdm_validation_adapter_prototype.py` | `ce4cd1c769e1c39b2e59fc2d687b35c3bfe5888b` |

The governance-index blob for this final Section 50.7 update is reported with the final commit identity in the Owner-facing completion record. The five authorized paths remain the only changed paths. Owner Termux execution and Reviewer #2 read-only source audit remain pending.


## 51. Stage 6D-3B Formal Closure — Synthetic-Only MDM Validation Adapter (2026-11-29)

**Stage disposition: CLOSED — SYNTHETIC-ONLY ADAPTER PROTOTYPE AND TESTS.** This closure records Owner-reported Termux runtime evidence and the Owner-reported completion of Reviewer #2's read-only source audit. It does not establish production integration, real-PHMSA domain validity, field promotion, or passage of G01/G04.

### 51.1 Audited commit and final artifact identities

The audited implementation commit is `bf17c53af6c5063a66425b6dfbe6d5bf68166ed4` on `feat/layer2-mdm-builder-v1`. The Owner reports that Reviewer #2 audited the following exact source/test blobs and the pre-closure governance-index blob:

| Artifact | Git blob |
|---|---|
| `src/tp_cause/tristate_validation_prototype.py` | `0fbe5dece2bff979fe396d38788f69956b3252dd` |
| `tests/test_tristate_validation_prototype.py` | `061549c10ea6b461a17bbdcdef1bd4b3de640d06` |
| `src/tp_cause/mdm_validation_adapter_prototype.py` | `894d95127daf9704d8d5f0a5386f5eea74010f60` |
| `tests/test_mdm_validation_adapter_prototype.py` | `ce4cd1c769e1c39b2e59fc2d687b35c3bfe5888b` |
| Governance index before Section 51 | `424fb9091be33275081567a1df648924d96cb534` |

The Owner reports that all protected baseline files were unchanged and all three untracked ZIP archives remained untouched. These are recorded as Owner-reported audit findings; this closure does not claim independent local inspection of those untracked archives.

### 51.2 Owner-reported Termux synthetic runtime evidence

The Owner confirms executing the combined Stage 6D-3A and Stage 6D-3B synthetic-only suites in Termux at commit `bf17c53af6c5063a66425b6dfbe6d5bf68166ed4`:

- Stage 6D-3A: 30/30 passed.
- Stage 6D-3B: 23/23 passed.
- Combined: 53 tests; 53 passed; 0 failures; 0 errors.
- Runtime: 0.029 seconds.
- Terminal result: `Ran 53 tests in 0.029s — OK`.

Exact command:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -p "test_*prototype.py" -v
```

This is explicitly **Owner-reported Termux runtime evidence**. Reviewer #1 did not independently execute the test suite. The passing synthetic tests do not establish real-data correctness or production readiness.

### 51.3 Reviewer #2 read-only source audit

The Owner reports that Reviewer #2 completed a read-only source audit of all four source/test files and this governance record's pre-closure identity at the audited commit, issuing the following verdict:

> PASS — STAGE 6D-3B SYNTHETIC-ONLY MDM VALIDATION ADAPTER & PROTOTYPE REFINEMENTS CONFORM TO STAGE 6D-2/6D-3A BOUNDARIES AND OWNER GUARDRAILS

The reported audit found **zero blocking defects** and recorded two minor, non-blocking hardening observations for a future integration gate:

1. In `evaluate_domain()`, validate `isinstance(context, SourceRowContext)` before the `not rule.evidence_refs` early return, and reuse `_CONTEXT_FIELDS` in `ValidationRule.__post_init__`.
2. Extend `guard_predictive_feature_matrix()` to reject adapter-layer objects including `RawMDMValues`, `FieldValidationAudit`, `ValidationSidecar`, `MDMValidationAdapterResult`, and `ValidationRule`.

These observations are retained as explicit future integration requirements, not as blocking defects in the audited synthetic-only gate. No source or test change is made by this closure.

### 51.4 Preserved production readiness and governance posture

Stage 6D-3B closure does not promote any production field and does not change the production validator registry. The readiness distribution remains:

| Readiness | Field count |
|---|---:|
| READY_FOR_IMPLEMENTATION | 13 |
| DESIGN_CANDIDATE | 16 |
| BLOCKED | 4 |
| EXCLUDED | 0 |

Option A remains the active production posture. Production-ready validators remain 13/33. The production `export_production_validators()` remains fail-closed. No Tier 3 field is promoted. **G01 Overall and G04 Overall remain UNRESOLVED.**

### 51.5 Closure boundary and continuing prohibitions

This closure applies only to the Stage 6D-3B synthetic-only MDM validation adapter and its prototype refinements/tests. It does not integrate the adapter into `mdm_builder.py`, materialize a real-data MDM, establish PHMSA export serialization or temporal validity, pass G01/G04, or authorize field promotion.

No real PHMSA archive, incident TXT, Layer 1 data output, or untracked ZIP was accessed for this closure. No real-data MDM was materialized. Preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, and training remain **NOT AUTHORIZED / STOPPED**. `main` remains locked at `534177f7f52895523743399eea30b40f403ad426`; no merge occurred.

---

## 52. Proposed Stage 6D-4 — Synthetic Builder Integration and Evidence-Gated Real-Data Authorization Path (PROPOSAL ONLY)

**Status: PROPOSED — NOT AUTHORIZED; NO IMPLEMENTATION OR DATA ACCESS.** This proposal is submitted for Owner decision and Reviewer #2 review. It does not modify any code or authorize real-data MDM materialization.

### 52.1 Objective and bounded gate

Stage 6D-4 should be one bounded **synthetic-only builder-integration gate**. Its objective is to integrate the Stage 6D-3A tri-state contract and Stage 6D-3B immutable validation sidecar architecture at the `mdm_builder.py` boundary, while keeping raw values, four-state missingness, validation metadata, and predictive features strictly separate.

The gate should include the two Reviewer #2 hardening observations from Section 51.3 before or as part of the integration:
- Move the explicit `SourceRowContext` type check ahead of the evidence-reference early return in `evaluate_domain()`, and reuse `_CONTEXT_FIELDS` in `ValidationRule.__post_init__`.
- Extend the feature-matrix guard to reject all named adapter-layer objects, including nested occurrences, without weakening the existing metadata-name/value checks.

### 52.2 Proposed implementation scope — synthetic inputs only

Subject to separate direct Owner authorization, the proposed file scope is limited to:

1. `src/tp_cause/mdm_builder.py`: a narrowly scoped optional integration seam that accepts an explicitly supplied adapter/context/rule registry and keeps existing builder behavior unchanged when the seam is not invoked. No implicit context inference, normalization, archive I/O, or production activation.
2. `src/tp_cause/tristate_validation_prototype.py`: only the two Reviewer #2 hardening corrections described above.
3. `src/tp_cause/mdm_validation_adapter_prototype.py`: only the adapter-object leakage-guard extension and any strictly necessary integration interface.
4. Existing builder tests, preferably `tests/test_mdm_builder.py` if that is the repository's actual canonical builder test module; otherwise the exact existing builder test path must be confirmed before authorization. Add synthetic-only integration tests.
5. The two prototype test modules and governance index, only to the extent required to test and record this gate.

No new production validator is promoted. `primary_set_a_validators.py`, its existing tests, Layer 1, raw data, and earlier locked planning/contract/ledger/specification documents remain outside scope unless a separately reviewed change is explicitly authorized.

### 52.3 Required integration invariants and acceptance tests

The integration must demonstrate, with synthetic fixtures only:

- Existing `mdm_builder` public behavior and `build_from_rows()` compatibility remain unchanged when the optional integration seam is unused.
- Raw MDM values remain byte-for-byte/string-for-string unchanged; no trimming, case folding, token rewriting, or in-place mutation.
- Four-state missingness is resolved at its existing boundary before tri-state validation; blank/whitespace values never become VALID/INVALID/UNRESOLVED outcomes.
- Every validation attempt is bound to an explicit typed row context; missing, wrong-type, inferred, unknown, or conflicting context fails closed. Event year or receipt date alone never infers a form revision.
- Sidecars remain immutable and separate from raw MDM output and predictive feature matrices.
- Validation outcomes, reason codes, evidence/context metadata, adapter-layer objects, and nested metadata cannot enter predictive features.
- Opaque-preservation rules remain `UNRESOLVED / FIELD_BLOCKED`.
- Context cannot bleed across rows; output is deterministic for identical inputs.
- The builder integration performs no filesystem, ZIP, network, or PHMSA access in the synthetic test path.
- Production export remains fail-closed, and no integration path silently changes the active Option A production posture.

Acceptance requires repository-root `unittest` discovery, Owner-run Termux results, and a Reviewer #2 read-only audit of the exact final commit and blobs. Any failed invariant blocks closure.

### 52.4 Explicit non-goals and stop conditions

Stage 6D-4, if authorized, must **not**:
- Read or inspect the real PHMSA archive, incident TXT, Layer 1 outputs, or any untracked ZIP.
- Materialize or export a real-data MDM.
- Promote any field or change the 13/16/4/0 readiness distribution.
- Enable production validator export or relax any fail-closed guard.
- Run preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training.
- Merge to `main`.

A synthetic builder integration passing tests is not evidence that G01 or G04 has passed and is not sufficient authorization for real-data materialization.

### 52.5 Separate evidence path for G01/G04 and real-data MDM authorization

The path from this synthetic integration to real-data work must be a sequence of separately reviewed and explicitly authorized gates, not an automatic consequence of Stage 6D-4:

1. **G01 evidence closure:** independently reconcile source/archive identity, manifests, paths/symlinks, source-script independence, pinned source digests, and output-side-effect controls against the actual authoritative artifacts. Record exact hashes, file/path evidence, reproducible commands, and unresolved exceptions. G01 Overall remains UNRESOLVED until its complete acceptance criteria are independently satisfied and Owner-accepted.
2. **G04 evidence closure:** independently verify temporal descriptive evidence against the authoritative dataset and reporting lifecycle, including date semantics, split boundaries, temporal coverage, and the known limitations of receipt-date/form-revision inference. Record reproducible evidence and limitations. G04 Overall remains UNRESOLVED until its full acceptance criteria are independently satisfied and Owner-accepted.
3. **Real-data MDM authorization review:** only after G01/G04 evidence is complete, submit a separate MDM materialization plan specifying the exact source artifact identity and member, allowed read path, schema/parser contract, row-count and column-count invariants, missingness and tri-state handling, audit outputs, output destination, atomicity/no-overwrite controls, and abort/rollback conditions. Reviewer #2 must audit the plan and the Owner must issue a new explicit authorization naming the exact operation and scope.
4. **Controlled real-data materialization gate:** if separately authorized, execute only the approved MDM materialization operation, preserve raw input immutability, produce a verifiable audit trail, and stop before preprocessing or model analysis. Any subsequent analytical operation requires its own applicable authorization.

No step in this sequence is implied by Stage 6D-4 approval. **G01 Overall and G04 Overall remain UNRESOLVED unless and until their separate evidence gates are passed and formally accepted.**

### 52.6 Owner decision required

Stage 6D-4 is a proposal only. Before implementation, the Owner should decide whether to approve, revise, or reject the bounded synthetic builder-integration scope, and Reviewer #2 should review the exact proposed file list and acceptance criteria. A separate direct Owner authorization must identify the branch, base commit, permitted paths, exclusions, and test/commit requirements. Until then, `mdm_builder.py` and all other source/test files remain unchanged, and real-data access/materialization remains NOT AUTHORIZED.


## 53. Stage 6D-4 — Synthetic Builder Integration and Hardening (Implementation Record; Runtime Pending)

**Disposition: IMPLEMENTATION COMMITTED; OWNER TERMUX REGRESSION EXECUTION AND REVIEWER #2 READ-ONLY AUDIT PENDING.** This section records the bounded synthetic-only Stage 6D-4 implementation on `feat/layer2-mdm-builder-v1`. No real PHMSA data or untracked archive was accessed. The implementation does not promote fields, authorize real-data MDM materialization, or resolve G01/G04.

### 53.1 Base, branch, and commit sequence

Owner-authorized base: `20de20533089d165a425c4bc7b38dff6c32c6201`. The implementation was committed as the following seven commits, in order:

| Scope | Commit |
|---|---|
| Tri-state context-ordering hardening | `6e7ae2d29e1be56bd97ede042e3d4e74e5ea0783` |
| Tri-state targeted tests | `bd491aac77de7b2e70732773c397acb99a96e067` |
| Adapter-layer feature-object guard | `15d56abce4f2ead017c55b422f2b6ed579364bb4` |
| Adapter targeted tests | `ebb53ad49feea22dd623ef66ad44bb868de65f09` |
| Opt-in MDM builder integration seam | `0d02a59e934a0ff1e3862781704f713ac0d5f233` |
| Dedicated builder integration test file | `582265867459aa77948b34d7f383b87038e22975` |
| Expanded synthetic end-to-end builder integration test | `a35ef2e4d28e448eff75b5a45befa2505af890ae` |

Final implementation HEAD before this governance update: `a35ef2e4d28e448eff75b5a45befa2505af890ae`.

### 53.2 Final seven-file scope and blob identities

The final implementation changes exactly the seven Owner-authorized paths:

| Authorized path | Final Git blob |
|---|---|
| `src/tp_cause/tristate_validation_prototype.py` | `f1e07d45736a8c15cca7ed76c7f7163140c9314a` |
| `tests/test_tristate_validation_prototype.py` | `4d59ec1e6c39d74132fbbf6fe11a9a7d45933823` |
| `src/tp_cause/mdm_validation_adapter_prototype.py` | `f1fd8d37aa56260c679dab2a7781a607199a0c86` |
| `tests/test_mdm_validation_adapter_prototype.py` | `5d2b5964bb8f8efa28427cc6cf3caa34b00c9b2f` |
| `src/tp_cause/mdm_builder.py` | `060fa6ba2bb4db1d2d32eb1399ee5939ee1cc5` |
| `tests/test_mdm_builder_tristate_integration.py` | `797f54e9938813dfa8992a2d946a399d8b2d86b8` |
| Governance index before Section 53 | `4b4eb96a4c3de916be37c1e711a82d768194d3fb` |

The dedicated integration test module is new. The existing `tests/test_mdm_builder.py`, `src/tp_cause/primary_set_a_validators.py`, and `tests/test_primary_set_a_validators.py` were not changed. No earlier Stage 5/6A/6B/6C/6D planning, contract, ledger, assessment, or specification document was changed.

### 53.3 Implemented integration and hardening boundaries

The tri-state prototype now validates a non-None context as `SourceRowContext` before the missing-evidence early return. `ValidationRule.__post_init__` reuses the shared `_CONTEXT_FIELDS` registry. Targeted tests cover wrong-type context combined with absent evidence and rejection of an unknown context dimension.

The adapter feature-matrix guard now explicitly rejects `RawMDMValues`, `FieldValidationAudit`, `ValidationSidecar`, `MDMValidationAdapterResult`, and `ValidationRule` as feature values. Targeted synthetic tests cover all five object types.

The legacy `build_from_rows()` function, its signature, and its result type were left unchanged. Integration is strictly opt-in through the separate `build_from_rows_with_validation_adapter()` wrapper, which:
- Requires an explicit per-row context sequence with exactly one entry per materialized row; no context is inferred or carried across rows.
- Delegates the ordinary build to the unchanged `build_from_rows()` implementation.
- Produces a separate immutable adapter result for each row; validation sidecars are not inserted into MDM artifacts.
- Relies on the adapter's missingness-first behavior, exact raw-string preservation, typed-context fail-closed behavior, and opaque-preservation `UNRESOLVED / FIELD_BLOCKED` routing.
- Performs no filesystem, ZIP, network, or PHMSA access in its synthetic in-memory path.
- Does not alter the production validator registry or production export guard.

The dedicated integration test module covers legacy API signature isolation, opt-in delegation, raw-value/sidecar separation, blank-value missingness precedence, absent/wrong/inferred/conflicting context, opaque blocking, row-context isolation, row-context cardinality checks, feature-matrix leakage rejection, production-export fail-closed behavior, and a synthetic builder execution that checks four-state missingness and asserts no file-open operation occurs.

### 53.4 Owner Termux test command — execution pending

**No Stage 6D-4 runtime pass is claimed in this record.** The following repository-root command is the required Owner Termux regression command. It discovers and runs the complete existing test suite, including both Stage 6D-3 prototype suites, the existing MDM builder regression tests, and the new Stage 6D-4 integration tests:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -v
```

A focused Stage 6D-4 command, if needed for diagnosis, is:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -p "test_mdm_builder_tristate_integration.py" -v
```

Owner execution output and Reviewer #2's read-only audit must be recorded against the exact final commit and all seven final blobs before formal Stage 6D-4 closure.

### 53.5 Preserved readiness posture and exclusions

No field is promoted. The readiness distribution remains:

| Readiness | Field count |
|---|---:|
| READY_FOR_IMPLEMENTATION | 13 |
| DESIGN_CANDIDATE | 16 |
| BLOCKED | 4 |
| EXCLUDED | 0 |

Option A remains active; production-ready validators remain 13/33; production `export_production_validators()` remains fail-closed. No production MDM export is enabled. **G01 Overall and G04 Overall remain UNRESOLVED.**

No real PHMSA archive, incident TXT, Layer 1 output, or untracked ZIP was accessed. No real-data MDM was materialized. No field promotion, preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training was performed. No merge to `main` occurred; `main` remains locked at `534177f7f52895523743399eea30b40f403ad426`.

### 53.6 Required next actions

1. Owner runs the complete Termux regression command in Section 53.4 and supplies the full output.
2. Reviewer #2 performs a read-only audit of the exact final Stage 6D-4 commit and all seven final blobs, including backward compatibility of the unchanged legacy builder API and the strict opt-in boundary.
3. Any test failure or blocking audit finding requires a separately scoped Owner authorization before further source/test changes.
4. Stage 6D-4 closure requires Owner acceptance of both runtime and audit evidence. Passing Stage 6D-4 does not resolve G01/G04 and does not authorize real-data MDM materialization.

## 54. Stage 6D-4 Formal Closure — Synthetic Builder Integration and Hardening (2026-11-30)

**Disposition: CLOSED — SYNTHETIC-ONLY BUILDER INTEGRATION AND HARDENING.** This closure records Owner-reported full-suite Termux runtime evidence and the Owner-reported completion of Reviewer #2's read-only source audit. It does not establish real-PHMSA domain validity, field promotion, G01/G04 passage, or authorization for real-data MDM materialization.

### 54.1 Audited commit and final artifact identities

The exact audited implementation and governance commit is `d64947519b5f4110579175aa64bc4c4697441168` on `feat/layer2-mdm-builder-v1`. The Owner reports that Reviewer #2 audited all six final source/test blobs below and the pre-closure Section 53 governance-index blob:

| Artifact | Final Git blob |
|---|---|
| `src/tp_cause/tristate_validation_prototype.py` | `f1e07d45736a8c15cca7ed76c7f7163140c9314a` |
| `tests/test_tristate_validation_prototype.py` | `4d59ec1e6c39d74132fbbf6fe11a9a7d45933823` |
| `src/tp_cause/mdm_validation_adapter_prototype.py` | `f1fd8d37aa56260c679dab2a7781a607199a0c86` |
| `tests/test_mdm_validation_adapter_prototype.py` | `5d2b5964bb8f8efa28427cc6cf3caa34b00c9b2f` |
| `src/tp_cause/mdm_builder.py` | `060fa6ba2bb4db1d2d32eb139a99ee5939ee1cc5` |
| `tests/test_mdm_builder_tristate_integration.py` | `797f54e9938813dfa8992a2d946a399d8b2d86b8` |
| Governance index before Section 54 | `d15923cbc975b592ec4ee3a22857a47e4547e6fc` |

Reviewer #2's reported scope also included confirmation that `src/tp_cause/primary_set_a_validators.py` (blob prefix `978a89f9`) and `tests/test_primary_set_a_validators.py` (blob prefix `46d77d50`) were unchanged, and that all three untracked ZIP archives remained untouched. These are recorded as Owner-reported audit findings; this closure does not claim independent local inspection of those archives.

### 54.2 Owner-reported full repository-root Termux regression

The Owner confirms executing the full repository-root regression suite on the exact audited commit:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -v
```

Reported terminal result:

- `Ran 177 tests in 3.467s`
- `OK`
- 177/177 passed; 0 failures; 0 errors.

This is explicitly **Owner-reported Termux runtime evidence**. Reviewer #1 did not independently execute the suite. The reported pass establishes the outcome of that supplied test run; it is not evidence of real-data execution or production readiness.

### 54.3 Reviewer #2 read-only source audit

The Owner reports that Reviewer #2 completed a read-only source audit of the exact six source/test blobs and the Section 53 governance-index blob at the audited commit, issuing:

> PASS — STAGE 6D-4 SYNTHETIC BUILDER INTEGRATION & HARDENING CONFORMS TO ALL OWNER GUARDRAILS AND ACCEPTANCE INVARIANTS

The reported audit found **zero blocking defects** and recorded two minor, non-blocking hygiene notes for a future cleanup:

1. Remove the redundant `isinstance(context, SourceRowContext)` check inside the `if context is not None:` block of `evaluate_domain()`.
2. Remove the no-op `for context in row_contexts:` loop in `build_from_rows_with_validation_adapter()`.

These are non-blocking observations, not conditions that reopen or invalidate the synthetic-only Stage 6D-4 gate. No source or test change is made by this closure.

### 54.4 Preserved production readiness and governance posture

No production field is promoted. The readiness distribution remains:

| Readiness | Field count |
|---|---:|
| READY_FOR_IMPLEMENTATION | 13 |
| DESIGN_CANDIDATE | 16 |
| BLOCKED | 4 |
| EXCLUDED | 0 |

Option A remains the active production posture; production-ready validators remain 13/33; `export_production_validators()` remains fail-closed. **G01 Overall and G04 Overall remain UNRESOLVED.**

### 54.5 Closure boundary and continuing prohibitions

This closure applies only to the Stage 6D-4 synthetic builder integration and hardening. It does not establish real-PHMSA field-domain validity, temporal validity, or export serialization; it does not pass G01/G04 or authorize real-data MDM materialization.

No real PHMSA archive, incident TXT, Layer 1 data output, or untracked ZIP was accessed for this documentation closure. No real-data MDM was materialized. No field promotion, preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training was performed. No merge to `main` occurred; `main` remains locked at `534177f7f52895523743399eea30b40f403ad426`.

## 55. G01 Path/Manifest Evidence Checkpoint and Ten-Script G01-D Static Review (2026-11-30)

**Disposition: EVIDENCE-COLLECTION CHECKPOINT ONLY — G01 REMAINS UNRESOLVED.** This section records the bounded metadata-only path/manifest evidence collection and Reviewer #1's read-only static source review. It does not close G01, pass G01-D, authorize operational-script execution, authorize archive inspection, or authorize real-data MDM materialization.

### 55.1 Scope, revision, and evidence boundary

- Repository: `sadtor/TP-Cause`.
- Reviewed branch and base: `feat/layer2-mdm-builder-v1`, exact base commit `0bd44dfadfffe57572bbf12b3cfa7e5a47d59626`.
- The feature branch was independently compared with the specified base before this update and was identical (zero commits ahead/behind; zero changed files).
- `main` remains locked at `534177f7f52895523743399eea30b40f403ad426`; this update does not merge or modify `main`.
- Path/manifest evidence is Owner-reported Termux metadata-only output. Reviewer #1 did not access the local Termux filesystem.
- Static source evidence is Reviewer #1's read-only inspection of the ten committed Python source files at the exact base revision listed above. No script was imported or executed; no test, operational entrypoint, or generator was run.
- No ZIP archive was opened, hashed, extracted, read, or modified during this checkpoint. The three untracked root ZIPs are recorded as Owner-reported untouched and remain outside the scope of this commit.

### 55.2 Reconciled path and manifest findings

**Source inventory — PASS (committed/working-copy byte-integrity and declared-state reconciliation only).** The Owner-reported check established that `SOURCE_INVENTORY.csv` working bytes match its committed blob (`a974c2e16af8f01ffee88b1f5f14e06cbbb64272`; SHA-256 `522fa2915fb83bd453c013c562cffe5eee2e0fe2efcc2a2904a17fca5b1f6818`). The inventory declares the raw PHMSA ZIP as `NOT_INCLUDED_ON_SERVER` and the two batch ZIPs as `REGENERATE_FROM_RAW`. This PASS does not mean those archives are present at their expected repository paths or that their contents were verified.

**Baseline import manifest — PASS (committed/working-copy byte-integrity and tracked-baseline reconciliation only).** The Owner-reported check established that `BASELINE_IMPORT_MANIFEST.csv` working bytes match its committed blob (`8682d5095ffc98b1958553d59daf7c8d3fe8d927`; SHA-256 `7f12bd402bb51a9f227164d3cf6cfeb4c7bd6cf7560601bc96e4e5f8072df93c`). Its declared byte counts and hashes are consistent with the overlapping source-inventory entries. This PASS does not validate any external archive.

**Tracked placeholders — confirmed by Owner-reported directory-entry and Git-index inspection.**
- `01_Raw_Data/PLACEHOLDER_RAW_DATA.txt` is the only entry in `01_Raw_Data`; tracked blob `87cf457b02c602031f9e3a51fcd6de25b176f370`.
- `02_Batch_Inputs/PLACEHOLDER_BATCH_INPUTS.txt` is the only entry in `02_Batch_Inputs`; tracked blob `ae880c4d238eb4569840e906876dc92004a447ea`.

**Expected archive paths — absent.**
- `data/` and `data/raw/` are absent; therefore the configured `data/raw/incident_gas_transmission_gathering_jan2010_present.zip` path is absent.
- The root `incident_gas_transmission_gathering_jan2010_present.zip` entry is a symbolic link to `01_Raw_Data/incident_gas_transmission_gathering_jan2010_present.zip`; the target is unavailable (broken symlink).
- The expected `02_Batch_Inputs/tp_cause_audit_batch1.zip` and `02_Batch_Inputs/tp_cause_audit_batch2_ABC_v2.zip` paths are absent. The expected directories contain only their tracked placeholders.

**Untracked root ZIPs — identity unresolved and preserved.** The Owner-reported metadata audit found regular files `tp_cause_audit_batch1.zip` (7,480 bytes) and `tp_cause_audit_batch2_ABC_v2.zip` (7,466 bytes) at repository root, not in `02_Batch_Inputs`. Their hashes, members, provenance, and equivalence to expected batch inputs remain unverified. The raw ZIP broken symlink, root batch ZIPs, and other untracked ZIP archives were not opened or modified. Their presence does not satisfy the missing expected-path entries.

**G01-D remains FAIL / NOT DEMONSTRATED for the inspected operational scripts.** The ten-script review below independently confirms material path, source-integrity, symlink, output-safety, and self-test/entrypoint deficiencies. The manifest PASS results do not mitigate these script deficiencies.

### 55.3 Ten-script static source review — G01-D safeguard matrix

Legend: **FAIL** = safeguard absent or contradicted by inspected source; **PARTIAL** = a limited mechanism exists but does not satisfy the full safeguard; **N/A** = no dedicated no-write self-test exists. All source line references below refer to the exact base commit `0bd44dfadfffe57572bbf12b3cfa7e5a47d59626`. The review is static only.

| Script (Git blob) | C1 CWD-independent paths | C2 pinned SHA before parse | C3 symlink/canonical-path guards | C4 collision/overwrite protection | C5 no-write self-test | C6 static/help separation | Proposed disposition |
|---|---|---|---|---|---|---|---|
| `audit_valve_type_gates_2071.py` (`363ec2137856bea5deea9957a48573a3756a25ce`) | FAIL | FAIL | FAIL | FAIL | N/A | FAIL | **REMEDIATION_REQUIRED** |
| `other_audit_scripts/reconcile_layer1_unified_v4_3.py` (`830148ce5721526d79b89d27c18cf66d13575e01`) | FAIL | FAIL | FAIL | FAIL | N/A | FAIL | **REMEDIATION_REQUIRED** |
| `other_audit_scripts/reconcile_layer1_unified_v4_4.py` (`fdfb64b9c40cb7cdccd658644077a14b938b9d8f`) | FAIL | FAIL | FAIL | FAIL | N/A | FAIL | **REMEDIATION_REQUIRED** |
| `other_audit_scripts/regenerate_tp_cause_layer1_batches_v2_2.py` (`7aff43c9b22dc0d0e1f284c43c7f2fdfe15bcb82`) | FAIL | FAIL | FAIL | FAIL — direct ZIP overwrite | N/A | FAIL | **QUARANTINE_OR_RETIRE_LEGACY** |
| `other_audit_scripts/regenerate_tp_cause_layer1_batches_v2_3.py` (`f7b4a015e65df0dfaa5107bf914d451f399119b4`) | FAIL | FAIL | FAIL | FAIL — direct ZIP overwrite | N/A | FAIL | **QUARANTINE_OR_RETIRE_LEGACY** |
| `other_audit_scripts/regenerate_tp_cause_layer1_batches_v2_4.py` (`9ee78f52f75214d51f85f2d4daf61c9c38a487a9`) | FAIL | FAIL | FAIL | FAIL — direct ZIP overwrite | N/A | FAIL | **QUARANTINE_OR_RETIRE_LEGACY** |
| `reconcile_layer1_unified_v4_5.py` (`8c68a4e19422a53f59fdfe7796991a8a43c859a8`) | FAIL | FAIL | FAIL | FAIL | N/A | FAIL | **REMEDIATION_REQUIRED** |
| `reconcile_layer1_unified_v4_6.py` (`2ca73aaef8705c1aa57eb498c00a79a1b89d75b4`) | FAIL | FAIL | FAIL | FAIL | FAIL — self-test writes report | PARTIAL | **REMEDIATION_REQUIRED** |
| `reconcile_layer1_unified_v4_7.py` (`684987e1f1d871c4040803556a6cb94c82a4303d`) | FAIL | FAIL | FAIL | FAIL | FAIL — self-test writes report | PARTIAL | **REMEDIATION_REQUIRED** |
| `reconcile_layer1_unified_v4_9.py` (`ce09d8c841539f4a2860d6e43e2aa2e654eb8af2`) | FAIL | FAIL | FAIL | FAIL | FAIL — self-test writes report | PARTIAL | **REMEDIATION_REQUIRED** |

#### 55.3.1 Cross-script findings and source anchors

1. **C1 — CWD-independent path resolution: FAIL in all ten.** The raw archive, audit inputs, resolution files, and/or outputs are configured as relative `Path("...")` values or relative output names, rather than being resolved from a stable project/configuration root. Examples: valve audit `RAW_ZIP` at line 39; v4.3/v4.4/v4.5/v4.6/v4.7/v4.9 `RAW_SOURCE`, `AUDIT_SOURCES`, `DAG_SOURCES`, and `OUT_DIR` around lines 54–153 (v4.9 begins at line 55); batch generators' `RAW_ZIP` at line 34 and fixed output paths at lines 341/594 (v2.4: 350/603).

2. **C2 — pinned source SHA-256 verification before parsing: FAIL in all ten.** The scripts contain SHA-256 helpers, but the inspected uses compute and record observed input/member hashes; no independently pinned expected source digest and fail-closed equality check was found before source parsing. In v4.3, for example, `validate_source_exists()` records `container_sha256`/`member_sha256` at lines 456–480, while parsing occurs in `read_csv_source()` and `load_raw_dataframes_strict()` at lines 483–499. The other reconciliation versions follow the same observed-hash/manifest pattern. The valve audit computes the member digest after reading it (lines 73–82) and records the ZIP digest later (line 232); this is provenance recording, not pre-parse pinned verification. The batch generators likewise expose hash helpers but no pinned digest comparison.

3. **C3 — symlink and canonical-path handling: FAIL in all ten.** Source existence checks use `.exists()`; no explicit `lstat`/`is_symlink`, canonical allowed-root check, or symlink-target policy is implemented in the inspected source. Calls to `.resolve()` in error messages do not establish safe input resolution. In v4.6/v4.7/v4.9, `Path(__file__).resolve()` is used for script identity/manifest metadata, not to anchor or validate input paths.

4. **C4 — output collision/overwrite protection: FAIL in all ten.** The valve audit creates a timestamp-named directory with `mkdir(..., exist_ok=True)` (line 112; naming at 227–229), allowing reuse on collision. Reconciliation versions similarly create timestamp-named output directories with `exist_ok=True` and write fixed filenames into them (e.g. v4.3 lines 821–822 and output writes through 1267; v4.5 lines 911–912; v4.6 line 1075; v4.7 line 1191; v4.9 line 1851). The v4.6/v4.7/v4.9 self-test report path is also user-selectable/default-relative and written without an exclusive-create guard. Most critically, all three legacy batch generators open ZIP output with `zipfile.ZipFile(zip_path, "w", ...)` at line 242 and write directly to the fixed root paths `tp_cause_audit_batch1.zip` and `tp_cause_audit_batch2_ABC_v2.zip` (v2.2/v2.3 lines 341/594; v2.4 lines 350/603). This can truncate/replace existing ZIPs, including untracked root files; these generators must remain unexecuted and quarantined pending a separately approved replacement or retirement decision.

5. **C5 — no-write self-test behavior: FAIL or N/A in all ten.** The valve audit, v4.3–v4.5 reconciliation scripts, and v2.2–v2.4 generators have no dedicated no-write self-test entrypoint; their executable `__main__` paths call data-processing/generation functions. v4.6/v4.7/v4.9 provide `--self-test`, but the CLI unconditionally writes the test report to `Path(args.test_report)` before deciding whether to call `main()` (v4.6 lines 1747–1759; v4.7 lines 1975–1988; v4.9 lines 3083–3096). Thus their self-test modes avoid the main data-processing path but are not no-write.

6. **C6 — separation of static/help operations from data-processing entrypoints: FAIL in seven; PARTIAL in v4.6/v4.7/v4.9.** The valve audit, v4.3/v4.4/v4.5, and all three batch generators have no dedicated CLI help/static-only/self-test mode; direct execution invokes the operational `main()`. The three later reconciliation scripts use `argparse`, expose `--self-test`, and skip `main()` when that flag is set; standard `--help` is therefore available. However, the self-test still writes a report and does not provide a no-write static preflight. This is partial separation, not compliance.

#### 55.3.2 Per-script notes

- **Valve gate audit:** Relative raw ZIP path at line 39; ZIP/member is opened and read in `load_raw_strict()` (lines 73–82); output directory uses timestamp naming and `exist_ok=True` (lines 112, 226–229); multiple CSV/JSON outputs are written (lines 205–222); direct `__main__` calls `main()` (241–242).
- **v4.3/v4.4/v4.5 reconciliation:** Relative raw/audit/DAG/resolution paths and timestamped output directory are configured near the top (v4.3 lines 54–142; v4.4 lines 54–149; v4.5 lines 54–153). The source validation records observed hashes without pinned comparison; operational `main()` creates output directories and writes audit artifacts/manifests. No dedicated CLI self-test or static-only mode is present.
- **v2.2/v2.3/v2.4 batch generators:** Relative raw source path at line 34; `ZipFile(..., "w")` at line 242; direct writes to the two root ZIP filenames (v2.2/v2.3 lines 341/594; v2.4 lines 350/603); direct executable `main()` at the file end. Proposed quarantine/retirement is a safety disposition, not an instruction to delete or modify these files.
- **v4.6/v4.7/v4.9 reconciliation:** Relative source and output configuration persists; output creation uses `exist_ok=True`; self-test CLI writes its report before the `if not args.self_test: main()` branch. `Path(__file__).resolve()` is only used to identify the script in the manifest.

### 55.4 Proposed dispositions — Reviewer #2 and Owner decision required

- **REMEDIATION_REQUIRED:** `audit_valve_type_gates_2071.py`, reconciliation v4.3, v4.4, v4.5, v4.6, v4.7, and v4.9. A future remediation proposal should specify a stable project-root/configuration contract, pinned source identities verified before parsing, explicit symlink/canonical-root policy, exclusive/collision-safe output handling, no-write self-test/preflight, and a clean separation between help/static checks and operational processing.
- **QUARANTINE_OR_RETIRE_LEGACY:** batch regeneration v2.2, v2.3, and v2.4. Their direct `ZipFile(..., "w")` writes to fixed root ZIP names are a concrete overwrite hazard. Do not execute them. Any replacement should be a separately versioned and separately authorized implementation with immutable input checks and collision-safe outputs.
- These are proposed technical dispositions only. No script was changed, renamed, moved, deleted, or executed. Reviewer #2 review and Owner acceptance are pending.

### 55.5 Preserved project posture and explicit non-authorization

The following posture is unchanged:
- **13 READY_FOR_IMPLEMENTATION / 16 DESIGN_CANDIDATE / 4 BLOCKED / 0 EXCLUDED**.
- **Option A remains active.**
- `export_production_validators()` remains fail-closed.
- **G01 Overall = UNRESOLVED; G04 Overall = UNRESOLVED.**
- No production field promotion is made by this review.
- No real-data MDM materialization, operational script execution, archive inspection, preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training is authorized.
- No merge to `main`; `main` remains at `534177f7f52895523743399eea30b40f403ad426`.
- The three untracked root ZIPs remain untouched per Owner-reported evidence.

**Closure boundary:** Section 55 is a governance record of evidence and proposed dispositions. It is not G01 closure, not G01-D remediation, not Reviewer #2 approval, and not authorization for any excluded action.

## 56. Owner-Adopted G01-D Option 1 — Legacy Script Quarantine and Authorized Read/Build Boundary (2026-11-30)

**Owner disposition: OPTION 1 ADOPTED.** The Owner accepts Section 55 and formally classifies all ten legacy operational scripts under `05_Scripts/` as `QUARANTINE_OR_RETIRE_LEGACY`: frozen archival artifacts, prohibited from operational execution. Zero legacy-script remediation is planned. This is a governance prohibition; no files are moved, renamed, deleted, permission-modified, or otherwise changed by this section.

### 56.1 Ten frozen archival scripts

The following ten tracked scripts are frozen and non-operational:

1. `05_Scripts/audit_valve_type_gates_2071.py`
2. `05_Scripts/other_audit_scripts/reconcile_layer1_unified_v4_3.py`
3. `05_Scripts/other_audit_scripts/reconcile_layer1_unified_v4_4.py`
4. `05_Scripts/other_audit_scripts/regenerate_tp_cause_layer1_batches_v2_2.py`
5. `05_Scripts/other_audit_scripts/regenerate_tp_cause_layer1_batches_v2_3.py`
6. `05_Scripts/other_audit_scripts/regenerate_tp_cause_layer1_batches_v2_4.py`
7. `05_Scripts/reconcile_layer1_unified_v4_5.py`
8. `05_Scripts/reconcile_layer1_unified_v4_6.py`
9. `05_Scripts/reconcile_layer1_unified_v4_7.py`
10. `05_Scripts/reconcile_layer1_unified_v4_9.py`

**Execution rule:** No person, workflow, automation, test harness, or agent may invoke these scripts as operational tools. They are retained only as historical/archival source artifacts. No remediation, revival, or operational exception is authorized under this disposition. Any future change to this policy requires a new, explicit Owner decision.

### 56.2 Sole authorized operational read/build boundary — not yet executable

For any future real-data read/build workflow, the sole designated operational pathway is:

- `src/tp_cause/io_guard.py` — controlled input/read boundary.
- `src/tp_cause/mdm_builder.py` — MDM build boundary.

These two modules supersede the ten legacy scripts as the only designated operational read/build pathway. This designation is architectural and prospective; it is **not** permission to execute either module now. Execution, real-data access, and real-data MDM materialization remain prohibited until G01 and G04 are formally closed and the Owner grants separate, explicit authorization for the specific action and scope. Existing fail-closed behavior, evidence gates, and all other restrictions remain in force.

### 56.3 Preserved project posture and governance constraints

The Owner's Option 1 decision does not change the following:

- **13 READY_FOR_IMPLEMENTATION / 16 DESIGN_CANDIDATE / 4 BLOCKED / 0 EXCLUDED**.
- **Option A remains active.**
- `export_production_validators()` remains fail-closed.
- **G01 Overall = CLOSED FOR LAYER 2 SCOPE; G04 Overall = PENDING REVIEWER #2 AUDIT AND OWNER SIGN-OFF.**
- No production field promotion is implied.
- No legacy-script execution, MDM materialization, preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training is authorized. The sole raw-archive action recorded below is the completed, bounded in-memory read-only G04 verification; it does not authorize further raw-data processing.
- No merge to `main`; `main` remains at `534177f7f52895523743399eea30b40f403ad426`.
- No script, Python module, test, placeholder, directory, or archive is modified by this governance-only disposition.

**Closure boundary:** Option 1 is the Owner's adopted G01-D disposition for the ten legacy scripts. It does not by itself close G01 or G04, prove raw archive identity, satisfy the PHMSA source-profile reconciliation, or authorize the designated read/build modules to run.


### 56.4 G01 Overall Closure — Layer 2 Scope Only (2026-11-30)

**Owner disposition: G01 CLOSED FOR LAYER 2 SCOPE.** This closure is deliberately scoped to the designated src/tp_cause/io_guard.py + src/tp_cause/mdm_builder.py read/build boundary and the Owner's explicit dispositions in this project record. It is not a claim that the legacy Layer 1 filesystem artifacts have been repaired.

| G01 component | Evidence / Owner disposition | Layer 2 status |
|---|---|---|
| G01-A — Raw archive identity | Reviewer #1 independently verified the uploaded raw ZIP and its TXT member against the locked PHMSA_SOURCE_PROFILE; archive/member byte sizes and SHA-256 values match exactly. ZIP integrity test returned no bad member. | **PASS — VERIFIED** |
| G01-B — Manifest semantics | Existing Owner-approved manifest design disposition remains in force; no manifest or inventory file was changed by this update. | **APPROVED — DESIGN ONLY** |
| G01-C — Path / legacy batch artifacts | Owner declares the broken root symlink and two untracked root batch ZIPs to be out-of-scope legacy Layer 1 artifacts unused by mdm_builder.py. They are not to be requested, hashed, repaired, moved, or used. Future real-data execution must pass a verified canonical non-symlink raw ZIP path directly to io_guard.py. | **CLOSED BY OWNER SCOPE DISPOSITION** |
| G01-D — Legacy scripts | All ten scripts listed in §56.1 are formally frozen as QUARANTINE_OR_RETIRE_LEGACY; operational execution is prohibited and zero remediation is planned. | **CLOSED BY OWNER OPTION 1** |

**G01 Overall: CLOSED FOR LAYER 2 SCOPE.** The broken symlink remains broken and the legacy batch ZIPs remain untouched; neither is represented as technically repaired or verified. The closure means only that these legacy Layer 1 artifacts are outside the authorized Layer 2 pathway. The sole designated read/build boundary remains io_guard.py and mdm_builder.py. This governance closure does not itself authorize their execution or real-data MDM materialization.

### 56.5 G04 Read-Only Temporal Verification — Reviewer #1 (2026-11-30)

**Status: READ-ONLY DESCRIPTIVE VERIFICATION COMPLETED; G04 OVERALL PENDING REVIEWER #2 AUDIT AND OWNER SIGN-OFF.**

Reviewer #1 parsed the exact TXT member directly from the already-uploaded raw PHMSA ZIP in memory, using the locked Layer 1 v4.9 parser settings: encoding cp1252, delimiter tab (\t), and csv.QUOTE_NONE. The archive and member were streamed for SHA-256 verification. No files were extracted or written; no MDM was materialized; no project script/module/test was executed.

#### Source identity and physical structure

| Check | Expected / reference | Observed | Result |
|---|---:|---:|---|
| Raw ZIP size | 2,304,737 bytes | 2,304,737 bytes | **PASS** |
| Raw ZIP SHA-256 | 68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782 | Exact match | **PASS** |
| TXT member | incident_gas_transmission_gathering_jan2010_present.txt | Exact member | **PASS** |
| TXT member size | 6,954,199 bytes | 6,954,199 bytes | **PASS** |
| TXT member SHA-256 | 3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05 | Exact match | **PASS** |
| ZIP integrity | No corrupt member | testzip() returned None | **PASS** |
| Physical header width | 623 positions | 623 | **PASS** |
| Named header fields | 621 | 621 | **PASS** |
| Unnamed trailing positions | Indices 621–622 | Exactly indices 621 and 622 | **PASS** |
| Data row count | 2,071 | 2,071 | **PASS** |
| Physical row widths | 623 for every row | 2,071 rows at width 623; no ragged rows | **PASS** |
| Unique REPORT_NUMBER | Descriptive check | 2,071 unique; 0 blank | **PASS** |

#### Exact IYEAR distribution

| IYEAR | Records |
|---:|---:|
| 2010 | 116 |
| 2011 | 128 |
| 2012 | 116 |
| 2013 | 112 |
| 2014 | 142 |
| 2015 | 149 |
| 2016 | 96 |
| 2017 | 126 |
| 2018 | 117 |
| 2019 | 129 |
| 2020 | 131 |
| 2021 | 111 |
| 2022 | 136 |
| 2023 | 112 |
| 2024 | 128 |
| 2025 | 134 |
| 2026 | 88 |
| **Total** | **2,071** |

#### Temporal partition reconciliation

| Partition | Locked year range | Expected | Observed | Difference | Result |
|---|---|---:|---:|---:|---|
| Train | 2010–2017 | 985 | 985 | 0 | **PASS** |
| Validation | 2018–2020 | 377 | 377 | 0 | **PASS** |
| Test_1 | 2021–2022 | 247 | 247 | 0 | **PASS** |
| Test_2 | 2023–2025 | 374 | 374 | 0 | **PASS** |
| Partial_2026 | 2026 | 88 | 88 | 0 | **PASS** |
| **Total** | 2010–2026 | **2,071** | **2,071** | **0** | **PASS** |

#### Exact eight-class CAUSE counts against config/class_index_map.json

| Class ID | Fixed index | Exact raw CAUSE value | Observed records |
|---|---:|---|---:|
| C01 | 0 | EQUIPMENT FAILURE | 707 |
| C02 | 1 | CORROSION FAILURE | 410 |
| C03 | 2 | MATERIAL FAILURE OF PIPE OR WELD | 226 |
| C04 | 3 | EXCAVATION DAMAGE | 226 |
| C05 | 4 | NATURAL FORCE DAMAGE | 155 |
| C06 | 5 | INCORRECT OPERATION | 139 |
| C07 | 6 | OTHER OUTSIDE FORCE DAMAGE | 117 |
| C08 | 7 | OTHER INCIDENT CAUSE | 91 |
| **Total** | | **8 exact mapped classes** | **2,071** |

All 2,071 target values map to the eight configured raw strings; no additional or blank CAUSE category was observed.

#### REPORT_TYPE descriptive counts

| REPORT_TYPE | Records |
|---|---:|
| ORIGINAL | 62 |
| ORIGINAL FINAL | 367 |
| SUPPLEMENTAL | 51 |
| SUPPLEMENTAL FINAL | 1,591 |
| **Total** | **2,071** |

#### REPORT_RECEIVED_DATE descriptive summary

| Measure | Observed |
|---|---:|
| Blank values | 0 |
| Distinct date values | 1,586 |
| Earliest date | 2010-03-10 |
| Latest date | 2026-10-30 |
| Dates with 1 record | 1,207 |
| Dates with 2 records | 295 |
| Dates with 3 records | 67 |
| Dates with 4 records | 12 |
| Dates with 5 records | 5 |
| **Records represented** | **2,071** |

| Calendar year of REPORT_RECEIVED_DATE | Records |
|---:|---:|
| 2010 | 106 |
| 2011 | 121 |
| 2012 | 117 |
| 2013 | 113 |
| 2014 | 143 |
| 2015 | 150 |
| 2016 | 97 |
| 2017 | 120 |
| 2018 | 125 |
| 2019 | 132 |
| 2020 | 129 |
| 2021 | 114 |
| 2022 | 129 |
| 2023 | 111 |
| 2024 | 133 |
| 2025 | 136 |
| 2026 | 95 |
| **Total** | **2,071** |

**Interpretation boundary:** IYEAR is used here only for the locked temporal partitions. REPORT_RECEIVED_DATE is summarized only as a received-date field. Neither IYEAR nor REPORT_RECEIVED_DATE establishes PHMSA form revision, form version, or the effective revision applicable to an incident/report. No form-revision inference is made from these fields.

#### G04 closure boundary

This verification establishes source identity, parse structure, row uniqueness, exact year/partition counts, target-class counts, and descriptive report-type/received-date distributions for this snapshot. It does not establish form-revision history, temporal label maturity, absence of all possible leakage, or model performance. G04 Overall remains **PENDING REVIEWER #2 AUDIT AND EXPLICIT OWNER SIGN-OFF**. No preprocessing, MDM materialization, CV, calibration, conformal fitting, SHAP, model fitting, or training was performed or authorized by this verification.

### 56.6 Preserved Layer 2 implementation posture

The following remains unchanged:

- **13 READY_FOR_IMPLEMENTATION / 16 DESIGN_CANDIDATE / 4 BLOCKED / 0 EXCLUDED**.
- **Option A remains active.**
- export_production_validators() remains fail-closed.
- No production field promotion is made by this update.
- The designated io_guard.py and mdm_builder.py boundary is the only future operational read/build path; execution still requires the separate authorization and conditions stated in §56.2.
- Training remains **STOPPED**; empirical model validation remains **PENDING**.
- No merge to main; main remains at 534177f7f52895523743399eea30b40f403ad426.
- This update changes only this governance index. No Python code, tests, scripts, manifests, raw data, symlinks, or batch archives are modified.


## 57. G04 Closure and Proposed Real-Data MDM Materialization Plan (2026-11-30)

**Owner acceptance:** The Owner accepts Section 56 at `c508eb95891e358412cc3b57ff47ef8f9855a507` and confirms Reviewer #2's read-only **PASS** on the G04 temporal descriptive evidence. The accepted evidence includes exact reconciliation of all 2,071 rows across the five temporal partitions, all eight configured CAUSE classes, REPORT_TYPE and REPORT_RECEIVED_DATE summaries, reporting-lag/supplemental-report findings, and confirmation that forbidden exact fields remain excluded. Neither IYEAR nor REPORT_RECEIVED_DATE is used to infer PHMSA form revision.

**Formal gate disposition:**
- **G01 Overall: CLOSED FOR LAYER 2 SCOPE** (per §56.4).
- **G04 Overall: CLOSED** — Reviewer #2 read-only PASS confirmed by the Owner.
- This closure is descriptive/source-governance closure only. It does not establish form-revision history, temporal label maturity beyond the accepted reporting-lag findings, model validity, or permission to materialize an MDM.

### 57.1 Preserved validator and feature-governance posture

The following remains binding and unchanged:

- **13 READY_FOR_IMPLEMENTATION / 16 DESIGN_CANDIDATE / 4 BLOCKED / 0 EXCLUDED**; production-ready validators remain 13/33.
- **Option A remains active.** The four BLOCKED Tier 3 fields are not promoted and no Option B opaque-preservation feature pathway is selected.
- `export_production_validators()` remains fail-closed.
- No field readiness promotion, validation-rule promotion, or predictive-feature eligibility expansion is made by this section.
- The ten legacy scripts remain quarantined under §56.1.
- The only designated future read/build boundary remains `io_guard.py` and `mdm_builder.py`.
- No real-data MDM is materialized by this section. The following is a proposal only and requires a separate Owner authorization before any execution.

### 57.2 Concrete Real-Data MDM Materialization Plan — PROPOSAL ONLY

#### A. Resolve the 33-field validator contract without silent promotion

**Current implementation blocker, independently identified by Reviewer #1:** `build_from_rows(..., strict_source_profile=True)` requires a callable Boolean validator for **all 33** Primary Set A fields. It calls the four-state `classify_missingness` for every field; a nonblank value with no validator raises `MissingnessError`. The current `primary_set_a_validators.py` explicitly describes itself as synthetic-only and does not integrate with the real-data builder. Its `export_production_validators()` deliberately fails closed while 20 fields are not READY. The Stage 6D-3A/3B tri-state and adapter modules are also explicitly synthetic-only; they are not a production substitute. Therefore, the current strict builder cannot safely execute a 13-ready-plus-20-unresolved policy as-is.

**Required separately authorized production-interface amendment (no code change is authorized by §57):**

1. Expose and wire only the 13 READY field predicates into a production MDM validation boundary, with their current evidence caveats preserved. The exact READY fields are:
   `MOP_PSIG`, `PIR_RADIUS`, `OFF_WATER_DEPTH`, `WATER_DEPTH`, `ONSHORE_STATE_ABBREVIATION`, `OFFSHORE_STATE_ABBREVIATION`, `OFFSHORE_COUNTY_NAME`, `FEDERAL`, `LOCATION_TYPE`, `CROSSING`, `PIPE_FACILITY_TYPE`, `CLASS_LOCATION_TYPE`, and `PRESSURE_RESTRICTION_IND`.
2. Keep the 16 DESIGN_CANDIDATE fields raw and unpromoted:
   `COMMODITY_RELEASED_TYPE`, `ON_OFF_SHORE`, `BRIDGE_CROSSING_IND`, `BRIDGE_TYPE`, `RAILROAD_CROSSING_IND`, `ROAD_CROSSING_IND`, `WATER_CROSSING_IND`, `WATER_SUBTYPE`, `OCS_TYPE`, `OFF_AREA_ACCIDENT_TYPE`, `SYSTEM_PART_INVOLVED`, `COULD_BE_HCA`, `DETERMINATION_METHOD`, `SCADA_IN_PLACE_IND`, `WATER_TYPE`, and `PIPELINE_FUNCTION`. For nonblank values, record tri-state `UNRESOLVED` with field-specific reason/evidence references in a separate validation sidecar; do not label them VALID or INVALID merely because a value is or is not in an incomplete candidate token set.
3. Keep the four BLOCKED fields — `RAILROAD_TYPE`, `ROAD_TYPE`, `CROSSING_100_FEET`, and `OFF_ACCIDENT_ORIGIN` — raw for source/audit traceability only, excluded from predictive feature projection, with nonblank sidecar status `UNRESOLVED / FIELD_BLOCKED`. This is not Option B and does not authorize an opaque-preservation feature path.
4. Keep missingness and validation as separate dimensions. Blank/whitespace values take missingness-first precedence and remain `ELIGIBLE_BUT_BLANK` unless a separately approved field-specific rule establishes structural N/A. No such Primary Set A structural-N/A rule is currently registered; the current builder rejects nonempty `structural_na_by_key` overrides. Do not invent a fifth missingness state, convert blanks to NO, or infer structural N/A. For nonblank candidate/blocked values, use the separate tri-state sidecar; `UNRESOLVED` must never be coerced into VALID/INVALID or into the four-state missingness vocabulary.
5. The production sidecar must carry at least `REPORT_NUMBER`, field name, unchanged raw value or a source-row reference, readiness state, tri-state outcome, controlled reason code, rule ID/version, evidence references, and explicit context fingerprint/reference where applicable. Context dimensions (including form revision and report lifecycle) remain separate; unknown/inferred/conflicting context stays unresolved. Do not infer form revision from IYEAR or REPORT_RECEIVED_DATE.
6. Amend the strict builder contract so it accepts the 13 READY validators plus a separately typed unresolved-field policy/sidecar for the 20 non-ready fields. Preserve all 33 raw Primary Set A values in the audit/raw MDM, but mark only the 13 READY fields as validator-ready; no predictive feature view may silently include the other 20. Do not weaken the 2,071-row, 621-named-column, positional-header, source identity, target-map, or partition checks. Do not repurpose the synthetic-only adapter/prototype as production code.
7. Keep `export_production_validators()` fail-closed. Any production bridge for the 13 READY validators must be a distinct, reviewed interface and must not make the 20 non-ready fields exportable. The exact code/test/specification change requires a separate, explicit Owner authorization and Reviewer #2 review before real-data execution.

**No-go until A is implemented and independently reviewed:** passing 13 validators to the current `build_from_archive` will still fail in strict mode because it requires 33 callable validators. Passing permissive placeholder validators, using an always-true predicate, setting `strict_source_profile=False`, or importing the synthetic-only adapter as a production workaround is prohibited.

#### B. Exact input identity and canonical Termux path

The locked `PHMSA_SOURCE_PROFILE` identity is:

```python
archive_spec = io_guard.ExpectedArtifactSpec(
    artifact_name="phmsa_raw_gtgg_2010_present",
    expected_size_bytes=2304737,
    expected_sha256="68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782",
    expected_kind="zip",
    member_name="incident_gas_transmission_gathering_jan2010_present.txt",
    member_size_bytes=6954199,
    member_sha256="3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05",
    max_member_size_bytes=64 * 1024 * 1024,
    max_compression_ratio=25.0,
)
```

The proposed canonical app-private Termux input location is:

```text
$HOME/TP-Cause-Input/incident_gas_transmission_gathering_jan2010_present.zip
```

Before a future call, require an absolute, existing, readable regular file; verify that the supplied path is already canonical (`realpath -e` equals the supplied path); inspect every path component with `lstat` and reject any symlink; reject any path inside the Git repository; and confirm the resolved target is on a local POSIX-capable app-private filesystem. Do not use Android shared storage/FUSE (including `/sdcard` or `/storage/emulated/0`), the broken repository symlink, or a filename search/fallback. The actual Termux home expansion must be recorded at execution time; the path above is the proposed fixed relative location, not a claim that the file is currently present there.

Use the explicit absolute repository root (the canonical Termux checkout path) only as the protected-path boundary argument. Load the version-controlled `config/class_index_map.json` and require its canonical semantic digest check in `mdm_builder.validate_class_index_map`; do not copy class-map values into a hand-maintained alternate mapping.

#### C. Exact external POSIX output directory and publication controls

Use this fixed app-private output location for the first approved run:

```text
$HOME/TP-Cause-MDM-Output/PHMSA_GTGG_2010_present_2071_v1
```

Resolve and record its absolute canonical path at execution time. Its parent may be created with mode 0700, but the run directory itself must be created with exclusive `mkdir` and must not already exist. The output root must be outside the Git repository, on a local POSIX-capable filesystem, non-symlinked, and pre-existing/empty before `mdm_builder.write_build` is called. Do not use shared/FUSE storage.

After the separately approved production-interface change in §57.2A, the intended call sequence is: resolve and audit the explicit raw input path; call `build_from_archive(archive_path, archive_spec=archive_spec, repository_root=repo_root, class_index_map=class_index_map, strict_source_profile=True, ...approved 13-validator + 20-field sidecar policy...)`; then call `write_build(result, output_root=output_root, repository_root=repo_root)`. The ellipsis denotes the future, separately reviewed interface amendment described in §57.2A; it is **not** a currently supported keyword or executable call signature.

IO Guard publication must use `safe_write_output` for every artifact, with `allowed_output_root=output_root` and explicit `repository_root=repo_root`. No overwrite is allowed. Prefer `hard_link_no_replace`; use `posix_exclusive_create` only when hard-link support is positively identified as absent/unsupported under the v1.1 contract. `EPERM`, permission errors, destination-exists errors, unsupported required flags, or ambiguous filesystem behavior are terminal failures; do not fall back by weakening flags or writing directly.

Publication is atomic **per file**, not a whole-directory transaction: `write_build` publishes files sequentially. The builder inserts `mdm_schema_manifest.json` last; its successful publication is the completion marker only after every preceding artifact has been written and verified. If any write fails, treat the run directory as incomplete, never resume/reuse it, and do not consume any partial artifacts. Preserve failure audit records and require a new, empty run directory for any separately authorized retry. Capture the returned IOAuditRecords in a separate run audit record (for example `mdm_io_audit.json`) using the same no-overwrite IO Guard boundary.

#### D. Expected MDM artifacts and invariants

The current builder's nine deterministic output artifacts are:

| Artifact | Expected data shape / invariant |
|---|---|
| `mdm_primary_set_a.csv` | 2,071 data rows; 39 columns (6 row/target metadata + 33 raw Primary Set A fields); unchanged raw feature strings |
| `mdm_row_manifest.csv` | 2,071 data rows; 7 columns; unique REPORT_NUMBER; exact IYEAR/PARTITION and target lineage |
| `mdm_missingness.csv` | 68,343 field-row records (2,071 × 33); 4 columns; missingness-first states, with no invented structural N/A |
| `mdm_feature_dictionary.csv` | 33 field records; 8 columns; readiness/eligibility must be represented accurately by the separately approved production-interface amendment (current builder's generic all-locked label is insufficient for the 13/16/4 production posture) |
| `mdm_exclusion_audit.csv` | 621 named source-field records; 2 columns; target/admin/post-event/prefix and non-selected fields excluded from the predictive view |
| `mdm_gate_audit.csv` | 10 conditional-field records (8 E7/E8 children + 2 parents); 5 columns; candidate-only, excluded from Primary Set A predictors |
| `mdm_quality_report.json` | 2,071 rows; exact target and temporal partition counts; missingness and category diagnostics; no learned preprocessing/model fitting |
| `mdm_feature_lineage.json` | 33 Primary Set A raw identity lineages; no learned transformation |
| `mdm_schema_manifest.json` | Source archive/member identity, parse profile, 621-column schema digest, locked feature/conditional sets, class-map identity, partition definitions, artifact hashes, IO policy and limitations; published last |

The separate validation sidecar required by §57.2A must cover all 33 fields without changing the four-state missingness vocabulary: 13 READY fields receive their approved Boolean validator outcome; 16 candidates receive nonblank `UNRESOLVED` records; four blocked fields receive nonblank `UNRESOLVED / FIELD_BLOCKED` records; blank values are routed to missingness precedence and are not given a tri-state outcome. It must not be used as a predictive feature table. The sidecar and `mdm_io_audit.json` are additional, explicitly versioned audit outputs and must be included in the future artifact manifest/hash inventory.

#### E. Mandatory pre-publication invariants and abort conditions

Abort before publication if any of the following occurs:

- Raw ZIP/member size, SHA-256, exact member name, ZIP integrity, or compression/size limit differs from the locked profile.
- Source header is not exactly 623 physical positions with 621 unique named columns and unnamed positions exactly 621–622; any data row is not 623 physical fields.
- Named schema is not exactly 621 unique fields; required metadata/Primary Set A field is absent; duplicate field names occur.
- Row count differs from 2,071; REPORT_NUMBER is blank or duplicated; any row is ragged.
- IYEAR cannot be parsed canonically or partition counts differ from Train 985, Validation 377, Test_1 247, Test_2 374, Partial_2026 88.
- CAUSE is blank, unexpected, or does not map exactly to the eight locked class strings/indices; class-map canonical digest fails.
- Any attempt is made to infer form revision from IYEAR/REPORT_RECEIVED_DATE, promote a candidate/blocked field, collapse UNRESOLVED, infer structural N/A without approved evidence, or place validation metadata/blocked fields into a predictive feature view.
- The 13-ready/20-unresolved production interface is not implemented and Reviewer #2-audited; do not bypass the present strict 33-validator requirement.
- Input/output path is noncanonical, symlinked, inside the repository, non-regular, shared/FUSE-backed, or otherwise fails IO Guard.
- Output directory exists, is nonempty, cannot be created exclusively, or any artifact destination already exists.
- Any IO Guard verification/publication operation fails, required atomicity flags are unavailable, or a partial artifact set is observed.

**Current disposition:** proposal only. This Section 57 commit authorizes no raw archive read, `build_from_archive` execution, MDM materialization, or output creation. It authorizes no code/test/specification changes. A future Owner authorization must separately approve the §57.2A production-interface amendment and, after Reviewer #2 audit, the specific real-data build run. Preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, and training remain STOPPED / NOT AUTHORIZED.

### 57.3 Preserved project posture

- **13 READY_FOR_IMPLEMENTATION / 16 DESIGN_CANDIDATE / 4 BLOCKED / 0 EXCLUDED**.
- **Option A remains active.**
- `export_production_validators()` remains fail-closed.
- G01 Overall = **CLOSED FOR LAYER 2 SCOPE**.
- G04 Overall = **CLOSED**.
- Training remains **STOPPED**; empirical model validation remains **PENDING**.
- `main` remains `534177f7f52895523743399eea30b40f403ad426`; no merge is made.
- This Section 57 update changes only this governance index. No Python source, tests, scripts, manifests, raw data, symlinks, batch archives, or output artifacts are modified or created.



## 58. Stage 6D-5 — Option A 13-READY / 20-UNRESOLVED Production Interface (2026-11-30)

**Owner authorization:** The Owner directly authorized Stage 6D-5 on \`feat/layer2-mdm-builder-v1\` from Section 57 commit \`08c582fc683834eb6f33316e907216edad72017d\`. The implementation is limited to the four files listed below. \`main\` remains \`534177f7f52895523743399eea30b40f403ad426\`; no merge is performed.

### 58.1 Stage 6D-5 commits and file identities

The four authorized files were committed sequentially on the feature branch (each commit is a fast-forward child of the previous commit):

| Deliverable | Commit | File blob |
|---|---|---|
| \`src/tp_cause/primary_set_a_validators.py\` | \`07347de65c492d55245885286d455c80576f58e3\` | \`8dd73e9b9a1d15cc0c38232f9c239afda5fc5d41\` |
| \`src/tp_cause/mdm_builder.py\` | \`2f0f0edb2ba396d696f73b042762ce7cc157a4da\` | \`1d1e026bc589123ff3ca8b17e8247b70db2ac79d\` |
| \`tests/test_option_a_production_interface.py\` | \`11ebff5cd20883d4c508584ff0839ac77cbe7ded\` | \`ce11b3118057371418d4e6549a5b0c810ca6ff1d\` |
| \`docs/governance/PROJECT_RECORDS_INDEX_2026_11_27.md\` | Section 58 is this governance-index update, committed after the three implementation/test commits | Its exact blob is the blob ID of this file at the Section 58 commit; Git object IDs are not self-referentially embedded in their own blob. |

Section 58 commit parent: \`11ebff5cd20883d4c508584ff0839ac77cbe7ded\`. Section 57 base: \`08c582fc683834eb6f33316e907216edad72017d\`.

### 58.2 Implemented interface and preserved boundaries

- \`export_option_a_ready_validators()\` exposes an immutable mapping containing exactly the 13 \`READY_FOR_IMPLEMENTATION\` validators.
- Frozen sets declare exactly 16 \`DESIGN_CANDIDATE\` and 4 \`BLOCKED\` fields. Import-time checks enforce a disjoint 13 + 16 + 4 = 33 partition of Primary Set A and verify registry readiness; no silent promotion is permitted.
- \`export_production_validators()\` remains fail-closed and does not export a partial or full 33-field validator mapping.
- \`build_option_a_from_rows()\` is a dedicated strict row interface. It cannot disable strict mode and checks the locked source identity, 623 physical / 621 named / 2 unnamed trailing header positions (621–622), 2,071 rows, all five exact temporal partition counts, and all eight canonical CAUSE classes.
- \`build_option_a_from_archive()\` verifies the exact PHMSA ZIP/member using IO Guard v1.1 and the locked positional parser before invoking the Option A builder.
- All 33 raw Primary Set A values are preserved in \`mdm_primary_set_a.csv\`. The 13 READY fields alone receive the unchanged four-state validator-based missingness classification. Blank candidate/blocked cells are routed to \`ELIGIBLE_BUT_BLANK\`; nonblank candidate cells are \`UNRESOLVED\`; nonblank blocked cells are \`UNRESOLVED / FIELD_BLOCKED\` in the separate \`mdm_validation_sidecar.csv\`. No candidate/blocked field is marked valid/invalid or authorized as a predictive feature.
- \`write_option_a_build()\` publishes through IO Guard v1.1 only, rejects nonempty/reused output roots, writes a separate \`mdm_io_audit.json\`, and publishes \`mdm_schema_manifest.json\` last as the completion marker.
- The legacy \`build_from_rows()\`, \`build_from_archive()\`, and \`write_build()\` function bodies and default behavior were not modified. The builder change adds a separate Option A path and its required import.

### 58.3 Synthetic validation and execution boundary

The dedicated test module \`tests/test_option_a_production_interface.py\` uses generated synthetic rows and a generated synthetic ZIP only. It includes tests for the exact 13/16/4 partition, immutable 13-validator export, fail-closed legacy export, strict-profile rejection, source positional-header checks, all eight synthetic CAUSE classes, candidate/blocked unresolved routing, raw-value preservation, manifest-last IO Guard publication, and legacy builder entry points.

**Exact Owner Termux full-regression command:**

\`\`\`sh
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -v
\`\`\`

**Owner Termux execution: PENDING; no runtime test pass is claimed by this commit. Reviewer #2 audit: PENDING.** This is an implementation commit only. No test execution or test pass is asserted.

### 58.4 Preserved restrictions and status

- Readiness remains **13 READY_FOR_IMPLEMENTATION / 16 DESIGN_CANDIDATE / 4 BLOCKED / 0 EXCLUDED**; no field promotion.
- \`export_production_validators()\` remains fail-closed.
- No real PHMSA archive access, MDM materialization, or output-directory creation has occurred.
- No preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, or training.
- G01 remains **CLOSED FOR LAYER 2 SCOPE**; G04 remains **CLOSED**.
- \`main\` remains \`534177f7f52895523743399eea30b40f403ad426\`; no merge.
- Runtime execution and Reviewer #2 audit remain pending.



### 58.5 Source-profile hardening and final file identities

A follow-up read-only contract review identified two strict-profile details that were made explicit before closing the implementation record:

- The row-level strict interface now requires the exact locked parser identity (tab delimiter, cp1252, QUOTE_NONE), explicit ZIP identity, and positional header contract.
- The archive interface now requires the exact IO Guard v1.1 member-size ceiling (64 MiB) and compression-ratio ceiling (25.0), in addition to the locked archive/member names, sizes, and SHA-256 values.
- Synthetic fixtures explicitly carry the locked parser metadata. The tests include rejection of a mismatched archive compression-ratio limit before any archive path is opened.

Final current blobs at the Section 58 governance update are:

| File | Final blob |
|---|---|
| \`src/tp_cause/primary_set_a_validators.py\` | \`8dd73e9b9a1d15cc0c38232f9c239afda5fc5d41\` |
| \`src/tp_cause/mdm_builder.py\` | \`a4aaf6c15f1c82a4e1fb680c9ba71b747255cde7\` |
| \`tests/test_option_a_production_interface.py\` | \`8906dacf92a7a17dd407dc488aa45d296046c812\` |

The exact governance-index blob is reported with the final commit record; it cannot be embedded into its own blob without creating a self-reference.

**Execution status remains unchanged:** Owner Termux execution **PENDING**; no runtime test pass claimed. Reviewer #2 audit **PENDING**.



## 59. Stage 6D-5 Formal Closure and Real-Data Option A MDM Materialization (2026-11-30)

**Scope and provenance.** This section records Owner-confirmed execution and Reviewer #2 outcomes. The Termux test output, real-data execution details, and independent Reviewer #2 PASS statements below are Owner-reported evidence; this documentation commit does not independently rerun Termux or re-read the external MDM output directory. No raw archive or materialized output is added to Git.

### 59.1 Stage 6D-5 regression and independent source audit

**Implementation commit:** `06f925a498e1b97b305d4cd77de19ffc2b13827f` on `feat/layer2-mdm-builder-v1`.

The Owner reports that the full repository-root command

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -v
```

completed in Termux with **188/188 PASS, 0 failures, 0 errors, 12.407 seconds**, including all 11 tests in `tests/test_option_a_production_interface.py`.

The Owner further reports Reviewer #2 issued **PASS** after a read-only source audit of all four Stage 6D-5 files at the implementation commit:

| File | Audited blob |
|---|---|
| `src/tp_cause/primary_set_a_validators.py` | `8dd73e9b9a1d15cc0c38232f9c239afda5fc5d41` |
| `src/tp_cause/mdm_builder.py` | `a4aaf6c15f1c82a4e1fb680c9ba71b747255cde7` |
| `tests/test_option_a_production_interface.py` | `8906dacf92a7a17dd407dc488aa45d296046c812` |
| `docs/governance/PROJECT_RECORDS_INDEX_2026_11_27.md` (Section 58) | `5050d8f1164764cfac2e202d08b599785e32ddc4` |

The Owner also identifies `tests/test_primary_set_a_validators.py` as unchanged at blob `46d77d500482b16612a363978148ad9b1042916f`.

**Stage 6D-5 disposition: CLOSED — Owner-reported full regression PASS and Reviewer #2 read-only source-audit PASS.**

### 59.2 Real-data Option A MDM materialization

Following G01 closure, G04 closure, and Stage 6D-5 PASS, the Owner reports direct execution of `build_option_a_from_archive()` followed by `write_option_a_build()` in Termux at implementation commit `06f925a498e1b97b305d4cd77de19ffc2b13827f`. Reviewer #2 is reported to have verified the completed output.

**Canonical paths reported by Owner:**

- Input: `/data/data/com.termux/files/home/TP-Cause-Input/incident_gas_transmission_gathering_jan2010_present.zip` — verified against the locked `PHMSA_SOURCE_PROFILE`.
- Output root: `/data/data/com.termux/files/home/TP-Cause-MDM-Output/PHMSA_GTGG_2010_present_2071_v1`.

**Verified shape and invariants reported by Owner:**

- 2,071 rows; 621 named source columns.
- 41,420 validation-sidecar rows (= 2,071 × 20 non-READY fields).
- All five temporal partitions reconcile exactly: Train 985; Validation 377; Test_1 247; Test_2 374; Partial_2026 88.
- All eight locked `CAUSE` class counts reconcile exactly.
- `manifest_last_completion_marker: True`; `mdm_schema_manifest.json` was published last.

**IO Guard artifact inventory reported by Owner and verified by Reviewer #2:**

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| `mdm_primary_set_a.csv` | 511,599 | `f25f1779a6d5f7034bc63c389efd94b0cfafb32fd70e3e2a96bd8bb1400d70de` |
| `mdm_row_manifest.csv` | 159,838 | `8d0dae98f788accde71532e7404379b8dbf54188d75226ade9fe88d9d78d6162` |
| `mdm_missingness.csv` | 2,563,778 | `ffb3225e758ca1ee2cb128d61c4262135a5b25a9df4d2d101ed8137a9061c64e` |
| `mdm_validation_sidecar.csv` | 5,975,459 | `9fbab4533928345c540b3f080578e646cd1243ad7ffbed5266087b2fcc74b59b` |
| `mdm_feature_dictionary.csv` | 8,887 | `f972bd894ead1efac1c72068b3f8e4fd0ed09f05f348c37246185444e85ae06c` |
| `mdm_exclusion_audit.csv` | 32,536 | `712806715eb46cc3f5ed5853c320eef0b7b5d36a0bdd211eaea4681b846861ec` |
| `mdm_gate_audit.csv` | 1,224 | `a352cc91af5d41776ed3f17e7200658eb89d6be96db4d8cc1611d3ca8a44cc82` |
| `mdm_quality_report.json` | 6,611 | `04c3261ff21e1f0582512788ea1b30e66a3f2df9c79df6bb70bb5b899ced5699` |
| `mdm_feature_lineage.json` | 6,896 | `ddc8d4cea2a6c50e6ba1694d7fc58074238a27b7e2c75ce1bb1b04eb78b461e5` |
| `mdm_io_audit.json` | 3,519 | `a6dbf5495f6e88f6f975d986c1924ee1b9eeae865ca6dff49270532e7ad5a0ad` |
| `mdm_schema_manifest.json` | 7,404 | `e8dd6feeeb8e20839696d065db23ff8977debe947bbd9392332d13f1690303c0` |

**Real-data materialization disposition: COMPLETED — Owner-reported execution and Reviewer #2 output verification.** These 11 artifacts remain external to the Git repository; this record stores their sizes and SHA-256 identities only.

### 59.3 Preserved governance and execution boundaries

- Readiness remains **13 READY_FOR_IMPLEMENTATION / 16 DESIGN_CANDIDATE / 4 BLOCKED / 0 EXCLUDED**; no field promotion is recorded.
- **Option A remains active.** `export_production_validators()` remains fail-closed.
- G01 remains **CLOSED FOR LAYER 2 SCOPE**; G04 remains **CLOSED**.
- Stage 6D-5 is **CLOSED**; real-data Option A MDM materialization is **COMPLETED**.
- No preprocessing, CV, calibration fitting, conformal fitting, SHAP, model fitting, or training is performed or authorized by this Section 59 record. Training remains **STOPPED**; empirical model validation remains **PENDING**.
- `main` remains `534177f7f52895523743399eea30b40f403ad426`. This Section 59 change is documentation-only on `feat/layer2-mdm-builder-v1`; no merge is performed.
- Only this governance index is changed by the Section 59 commit. No source code, tests, scripts, manifests, raw data, symlinks, or external MDM artifacts are modified.



## 60. Layer 2 Option A Closure and Layer 3 Baseline Modeling Scope Lock (2026-11-30)

### 60.1 Layer 2 Option A real-data MDM closure

The Owner accepts Section 59 at commit `131631c63f28015758856bc59b22f28f8a08b8aa` (governance-index blob `6603b377b35496f3b998d2d84cfde9bc3143eb40`) and confirms Reviewer #2's verification of the completed real-data Option A MDM:

- 2,071 rows and 621 named source columns.
- 41,420 validation-sidecar rows (= 2,071 × 20 non-READY fields).
- Zero `INVALID_OR_OUT_OF_DOMAIN` cells across the 13 READY fields.

**Disposition: Layer 2 Option A real-data MDM materialization is formally CLOSED.** The materialized output directory remains immutable for this stage and is not to be modified, rebuilt, or used as a destination by Layer 3 work.

### 60.2 Layer 3 Baseline Modeling scope lock

The Owner authorizes opening **Layer 3 Baseline Modeling** with the predictive input scope restricted to the exact 13 fields classified `READY` in the locked Layer 2 readiness registry, together with explicit `*_IS_BLANK` indicators for those fields.

The following restrictions are mandatory:

- No promotion or use of any `DESIGN_CANDIDATE` or `BLOCKED` field.
- No conditional E7/E8 fields, forbidden fields, leakage fields, or other excluded fields.
- No `REPORT_TYPE` or `REPORT_RECEIVED_DATE` inference of form revision or reporting-form version.
- No use of validation-sidecar fields, validation outcomes, audit metadata, or other non-predictive metadata as model features.
- The Layer 2 materialized output directory is read-only and must not be touched or modified by Layer 3 implementation.

**Locked temporal data roles and counts:**

| Partition | Years | Rows | Authorized role |
|---|---:|---:|---|
| Train | 2010–2017 | 985 | Baseline model fitting |
| Validation | 2018–2020 | 377 | Tuning and probability calibration |
| Test_1 | 2021–2022 | 247 | Frozen eight-class evaluation metrics and evaluation of split-conformal prediction sets |
| Test_2 | 2023–2025 | 374 | Frozen eight-class evaluation metrics and evaluation of split-conformal prediction sets |
| Partial_2026 | 2026 | 88 | Tracked separately; not pooled into the above evaluation partitions |

The target remains the locked eight-class `CAUSE` outcome. Test_1 and Test_2 are evaluation partitions: they must not be used to fit model parameters, tune hyperparameters, fit probability calibrators, or estimate conformal quantiles.

**Conformal-calibration separation safeguard.** This scope lock identifies Test_1 and Test_2 as evaluation partitions for split-conformal prediction sets but does not yet designate the independent conformal calibration sample or its exact construction. That calibration allocation, including its separation from model fitting, tuning, and probability calibration, must be specified and approved before implementation. Do not silently reuse Test_1 or Test_2 to estimate conformal thresholds, and do not assume that the Validation role alone resolves the separate conformal-calibration requirement.

### 60.3 Implementation status and governance boundaries

- Layer 3 Baseline Modeling is **OPEN — SCOPE LOCKED; IMPLEMENTATION NOT YET AUTHORIZED**.
- Layer 3 baseline code, tests, and executable workflows remain **PENDING** a separate, explicit implementation authorization.
- This Section 60 authorization is governance-only. It does not authorize code changes, test execution, data transformation, feature engineering beyond the explicitly scoped blank indicators, model fitting, hyperparameter search, probability calibration execution, conformal calibration, SHAP, or any other empirical computation.
- Layer 2 readiness remains **13 READY_FOR_IMPLEMENTATION / 16 DESIGN_CANDIDATE / 4 BLOCKED / 0 EXCLUDED**. No field promotion occurs.
- Option A remains the active Layer 2 interface; `export_production_validators()` remains fail-closed.
- `main` remains `534177f7f52895523743399eea30b40f403ad426`. This Section 60 update is limited to this governance index on `feat/layer2-mdm-builder-v1`; no merge is performed.


## 61. Layer 3 Baseline Implementation (2026-11-30)

### 61.1 Owner authorization and implementation scope

The Owner accepts Section 60 at commit `210e5d4471ffc6a229dd28f30f120c15010b581e` (governance-index blob `0c08c2f32f0af655500749aea1cbe229e8d0ea13`) and directly authorizes Layer 3 Baseline implementation on `feat/layer2-mdm-builder-v1`, from that HEAD, with `main` unchanged at `534177f7f52895523743399eea30b40f403ad426`.

Implementation is limited to the Layer 3 baseline module, its synthetic-only tests, and this governance update. No Layer 2 builder, validator, IO Guard, configuration, or test file is modified. The existing external Layer 2 output directory remains read-only and is not used as a destination. No field promotion, form-revision inference, or merge to `main` occurs.

### 61.2 Locked baseline implementation

The new `src/tp_cause/layer3_baseline.py` is a standard-library-only implementation. It consumes only:

- `mdm_primary_set_a.csv`
- `mdm_row_manifest.csv`
- `mdm_missingness.csv`
- the canonical `config/class_index_map.json`

The primary artifact is schema-checked against the exact locked 33-column Layer 2 Primary Set A contract. Only the exact 13 READY fields are copied into modeling records; the 16 DESIGN_CANDIDATE and 4 BLOCKED columns are never used as predictors. The 10 CONDITIONAL_SET_A fields, FORBIDDEN_EXACT/post-event fields, form/report metadata, validation sidecar, audit metadata, and other non-predictive metadata are excluded. The 13 explicit `*_IS_BLANK` indicators are generated from the exact raw values and reconciled against the corresponding READY rows in `mdm_missingness.csv`. A post-implementation scope review removed an additional `WATER_DEPTH_IS_UNKNOWN` indicator because it was outside the locked 13-fields-plus-blank-indicators scope. The literal `UNKNOWN` value in `WATER_DEPTH` is median-imputed using Train statistics and does not create a separate predictor.

The loader verifies canonical class-map identity, row-key uniqueness, primary/manifest agreement, raw target/class-index consistency, READY missingness reconciliation, year-to-partition consistency, and the locked partition counts (985 / 377 / 247 / 374 / 88). It fails closed on schema or temporal disagreement.

Two deterministic baselines are implemented:

1. Jeffreys-smoothed empirical class prior (0.5 per class).
2. Regularized multinomial logistic regression implemented in pure Python, with Train-only numeric imputation/scaling and categorical vocabularies, explicit blank indicators, fixed 100-epoch full-batch gradient descent, learning rate 0.035 with deterministic decay, and L2 penalty 0.001.

No optional scientific package is required or assumed. No hyperparameter search, SHAP, cross-validation, or feature selection is performed in this implementation.

### 61.3 Calibration and evaluation separation

The model and all preprocessing state are fitted on Train only. Validation is deterministically divided into disjoint roles using SHA-256 of `TP-Cause-L3-v1-seed-42|REPORT_NUMBER`, with digest byte 0 below 128 assigned to probability calibration and byte 0 at least 128 assigned to conformal calibration. The split is independent of the target labels.

- Probability calibration: fixed-grid temperature scaling, selected by negative log loss using only the probability-calibration Validation subset.
- Conformal calibration: global marginal split-conformal prediction sets using nonconformity score `1 - p_true` and the finite-sample `ceil((n+1)(1-alpha))` quantile, estimated only on the disjoint conformal-calibration Validation subset. Mondrian/class-conditional and RAPS variants are not part of this baseline implementation.
- Alpha levels: 0.01, 0.05, and 0.10.
- Test_1 and Test_2: evaluation only, after model, preprocessing, temperature scalers, and conformal thresholds are frozen. They are never used for fitting, calibration, or threshold estimation.
- Partial_2026: evaluated and reported separately; never pooled into Train, Validation, Test_1, Test_2, or either calibration subset.

**Coverage limitation:** the finite-sample split-conformal marginal coverage statement relies on exchangeability between the conformal-calibration observations and the future observations being covered. Temporal distribution shift between 2018–2020 and Test_1/Test_2/Partial_2026 can violate that assumption. Reported coverage on those later partitions is empirical evaluation, not a distribution-free guarantee under arbitrary temporal drift. This baseline does not claim class-conditional coverage.

The result includes calibration membership identifiers, sample counts, frozen partition metrics (accuracy, macro-F1, balanced accuracy, log loss, per-class precision/recall/F1, confusion matrix), and conformal coverage/set-size summaries. A result writer rejects destinations inside the Layer 2 input directory.

### 61.4 Synthetic regression coverage and execution status

`tests/test_layer3_baseline.py` adds nine synthetic-only tests covering the five temporal partitions and exact locked counts, strict 13-READY feature isolation despite non-READY columns being present in the raw Layer 2 artifact, primary/manifest temporal mismatch rejection, deterministic and disjoint Validation roles, finite-sample conformal quantiles, deterministic metric/conformal output, and protection of the immutable Layer 2 output directory.

**Real-data execution command (repository root; output must be outside the Layer 2 input directory):**

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B -m tp_cause.layer3_baseline \
  --input-dir "$HOME/TP-Cause-MDM-Output/PHMSA_GTGG_2010_present_2071_v1" \
  --output "$HOME/TP-Cause-L3-Output/layer3_baseline_v1.json"
```

**Exact full Termux regression command (repository root):**

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -v
```

**Execution and audit status:** Owner Termux execution: **PENDING**. Reviewer #2 read-only source audit: **PENDING**. No Termux regression PASS is claimed. No real-data Layer 3 run or empirical performance metrics have yet been generated or claimed; those remain pending Owner execution and review.

### 61.5 Commit sequence and final file identities

Layer 3 implementation commits, in order:

1. `fe638e81dc006292856ec57924dd9c49cae70d13` — initial standard-library baseline module.
2. `d27d510d349cbf1f45c1a2bdf89b624fa45fff1b` — exact Layer 2 primary schema and sparse logistic updates.
3. `ac62becdc4a57c9783b5fda2131ffb831b0ee986` — optimizer-loop correction.
4. `a219b10e7731adbca791bd6780f1f8f953d35669` — synthetic Layer 3 test suite.
5. `4d811a75ed5d57d5dd2fea5488a1d1f7fa69e938` — candidate/blocked feature isolation tests.
6. `b1b46b7a90208a879084c77cb713b6b2068f7ffc` — calibration membership audit fields.
7. `f4d8d244d08faed64022a60da39e3626ea1a97f9` — exact partition-count and calibration-separation tests.
8. `3f8018c1b7aa93f1f325fd01d128e53f1b2cd8f5` — Train-class guard and Layer 2 output write protection.
9. `4d9f76a475582b0fab79efd72d7e88b31ad36a30` — output-destination protection test.
10. `02edf571d13831b15b7763746d2df506f18c3a3e` — deterministic split tied to declared seed.
11. `c089f091207fbca8ac7246ae5f162fa090f4bcfe` — canonical class-map identity enforcement.
12. `0b4eef3a8f337f11ead873bddb08241e0a04b7f1` — initial Section 61 governance record.
13. `53599edf59c402f9c109d024016cee238eec62f2` — Section 61 Markdown formatting correction.
14. `5275e4be0e5756af065f92f4d003f8244af766b0` — class-map JSON type-check hardening.
15. `d4227b8217bcaa12957cb2cea712daf49a036be3` — refresh Section 61 implementation identities after hardening.
16. `215781c0c80ea80696030155cc2076b8664dc050` — guarded command-line baseline runner.
17. `5d935745cdf57141564321c3378ace967f1c1d76` — record CLI execution and conformal coverage limitations.
18. `40ae3a2028ac57cf64de5f28d80c561f20e21a39` — remove the out-of-scope `WATER_DEPTH_IS_UNKNOWN` predictor.
19. `cb213b6f84e1a2c214ef4b4786643cd3fb1e8ea2` — add a regression assertion for the exact blank-indicator scope.

Final implementation blobs before this governance-index update:

| File | Blob |
|---|---|
| `src/tp_cause/layer3_baseline.py` | `897272f450e72c9ba046301b314e6c265e1a722c` |
| `tests/test_layer3_baseline.py` | `85d23aa8abaef425ce436283864798d8de1726f9` |

This Section 61 change is governance-only. It does not modify any Layer 2 source/test/configuration file or external MDM artifact. `main` remains `534177f7f52895523743399eea30b40f403ad426`; no merge is performed.


## 62. Layer 3 Model Upgrade v1.1 — 13 READY Fields Only (2026-11-30)

### 62.1 Owner authorization and preserved boundaries

The Owner accepts the real-data Layer 3 Baseline v1.0 execution artifact layer3_baseline_v1.json and directly authorizes **Layer 3 Model Upgrade v1.1 (13 READY Fields Only)** on feat/layer2-mdm-builder-v1, with main unchanged at 534177f7f52895523743399eea30b40f403ad426 and no merge.

The v1.0 baseline module, tests, and result artifact remain unchanged. Upgrade implementation is isolated in the new src/tp_cause/layer3_model_upgrade.py module and tests/test_layer3_model_upgrade.py. No Layer 2 module, validator, IO Guard, configuration, test, or materialized artifact is modified. The external $HOME/TP-Cause-MDM-Output/ tree remains read-only.

### 62.2 Strict feature and temporal split lock

The upgrade consumes the same approved Layer 2 artifacts and loader contract as Layer 3 Baseline v1.0. Predictors remain restricted to exactly these 13 READY fields and their explicit *_IS_BLANK indicators:

- MOP_PSIG
- PIR_RADIUS
- OFF_WATER_DEPTH
- WATER_DEPTH
- ONSHORE_STATE_ABBREVIATION
- OFFSHORE_STATE_ABBREVIATION
- OFFSHORE_COUNTY_NAME
- FEDERAL
- LOCATION_TYPE
- CROSSING
- PIPE_FACILITY_TYPE
- CLASS_LOCATION_TYPE
- PRESSURE_RESTRICTION_IND

Categorical values absent from the Train-fitted vocabulary use the existing __UNSEEN_OR_BLANK__ fallback; blankness remains represented by the explicit blank indicator. The WATER_DEPTH == "UNKNOWN" handling remains unchanged from v1.0: Train-median imputation, without an additional unknown indicator.

No DESIGN_CANDIDATE, BLOCKED, CONDITIONAL, forbidden, post-event, validation-sidecar, audit, report/form metadata, or form-revision inference is admitted into predictors.

The exact partition contract remains:

| Partition | Rows | Role |
|---|---:|---|
| Train | 985 | Model fitting and all learned preprocessing |
| Validation | 377 | Existing deterministic SHA-256 split |
| Probability-calibration slice | 196 | Temperature scaling only |
| Conformal-calibration slice | 181 | LAC and APS quantile estimation only |
| Test_1 | 247 | Frozen evaluation only |
| Test_2 | 374 | Frozen evaluation only |
| Partial_2026 | 88 | Separate, unpooled evaluation only |

The existing _validation_split() function and seed 42 are reused without changing the SHA-256 key or split rule. The upgrade fails closed unless the real-data allocation is exactly 196/181. Test_1, Test_2, and Partial_2026 are not used for fitting, model selection, temperature scaling, or conformal quantile estimation.

### 62.3 Model arms

Four model arms are evaluated:

1. empirical_prior — unchanged v1.0 reference.
2. multinomial_logistic — unchanged unweighted v1.0 SGD reference.
3. class_balanced_multinomial_logistic — deterministic multinomial SGD using inverse Train class-frequency sample weights, normalized to mean weight one. The SGD objective, learning-rate schedule, L2 penalty, and 100 epochs otherwise follow the v1.0 logistic trainer. Its temperature is selected on the 196-row probability-calibration slice using the existing fixed-grid NLL procedure.
4. nonlinear_tree_ensemble — deterministic pure-Python bagged CART ensemble. It uses 31 trees, maximum depth 5, minimum leaf size 12, square-root feature subsampling at each node, seeded bootstrap sampling (seed 42), inverse Train class-frequency weighting in split impurity and leaf probabilities, and no optional package dependency.

The tree ensemble is implemented entirely with the Python standard library. No scikit-learn, NumPy, SciPy, or compiled wheel is required. Hyperparameters are fixed in this version; the 196-row probability-calibration slice selects temperature scaling, not an unrestricted hyperparameter search.

The two original v1.0 arms remain reference arms and are not replaced or rewritten.

### 62.4 LAC and APS conformal prediction

Both conformal methods are calculated independently for every model:

- **LAC:** nonconformity score 1 - p_true, preserving the v1.0 method.
- **APS:** non-randomized cumulative sorted-probability nonconformity through the true class. Probabilities are sorted descending; exact ties are resolved by ascending locked class index. Prediction sets include the class that first reaches or crosses the calibrated cumulative-probability threshold.

Both methods use the disjoint 181-row conformal-calibration slice and the finite-sample quantile ceil((n+1)*(1-alpha)) at alpha values 0.01, 0.05, and 0.10. Infinite quantiles are represented explicitly in the JSON summaries and yield full prediction sets.

Each model/partition reports log loss, accuracy, balanced accuracy, macro-F1, per-class support/precision/recall/F1, confusion matrix, and for both LAC and APS: empirical coverage, mean set size, singleton rate, empty rate, and threshold metadata. Partial_2026 remains a separate evaluation partition. Temporal exchangeability limitations remain: later-period empirical coverage is not represented as a distribution-free guarantee under temporal shift.

### 62.5 Output protection

The upgrade CLI writes only to the new output:

$HOME/TP-Cause-L3-Output/layer3_model_upgrade_v1.json

write_upgrade_result() uses exclusive file creation and refuses to overwrite an existing destination. It also rejects any destination inside the immutable Layer 2 input directory. The v1.0 output layer3_baseline_v1.json is neither read as a modeling input nor overwritten.

The combined Termux command below runs both Layer 3 test modules, executes the upgrade, and copies the new JSON to $HOME/storage/downloads/. It preserves unrelated untracked files by checking tracked changes only. It also refuses to overwrite an existing Downloads copy.

**Single combined Termux command (run from the Termux shell):**

################
\`\`\`sh
echo "###############" &&
cd "$HOME/TP-Cause" &&
test "$(git branch --show-current)" = "feat/layer2-mdm-builder-v1" &&
git fetch origin &&
{ git diff --quiet && git diff --cached --quiet || { printf 'STOP: tracked local changes detected; nothing merged\n' >&2; exit 1; }; } &&
git merge --ff-only origin/feat/layer2-mdm-builder-v1 &&
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -p 'test_layer3_*.py' -v &&
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -B -m tp_cause.layer3_model_upgrade \
  --input-dir "$HOME/TP-Cause-MDM-Output/PHMSA_GTGG_2010_present_2071_v1" \
  --output "$HOME/TP-Cause-L3-Output/layer3_model_upgrade_v1.json" &&
mkdir -p "$HOME/storage/downloads" &&
test ! -e "$HOME/storage/downloads/layer3_model_upgrade_v1.json" &&
cp "$HOME/TP-Cause-L3-Output/layer3_model_upgrade_v1.json" \
   "$HOME/storage/downloads/layer3_model_upgrade_v1.json" &&
sha256sum "$HOME/TP-Cause-L3-Output/layer3_model_upgrade_v1.json" \
          "$HOME/storage/downloads/layer3_model_upgrade_v1.json" >&2
\`\`\`

The command intentionally stops on any failed guard, test, model execution, existing Downloads destination, or copy operation. The echo marker is the first command. Existing untracked ZIP files are not staged, deleted, moved, or overwritten.

### 62.6 Commit trail and final file identities

Implementation and test commits:

1. fccf4750fbe1244874527b09ef4a87b540e10066 — add the v1.1 upgrade module and initial targeted tests.
2. cc38a87297c152ed2561c1b6d1683c82678a78d2 — strengthen APS and Validation split tests.
3. f6efe52fa196201cbcfcb63b0c8d7bd34bad1ef2 — make synthetic Validation split test independent of real PHMSA report-number hash outcomes.
4. 3c218ffd17a1c81dc2f0e59d31080b55eba268b0 — assert the categorical __UNSEEN_OR_BLANK__ fallback.

Final implementation blobs:

| File | Blob |
|---|---|
| src/tp_cause/layer3_model_upgrade.py | c211cd344a3e7e2858bba25703bd11fe0dcdeef8 |
| tests/test_layer3_model_upgrade.py | c545b3d930a06839a603152bea6899a018f9580a |

**Execution status:** GitHub source and commit state are recorded; Termux regression and real-data v1.1 execution remain **PENDING Owner execution**. No test PASS or v1.1 empirical performance result is claimed by this governance record.

main remains 534177f7f52895523743399eea30b40f403ad426; no merge is performed. No Layer 2 file or external Layer 2 MDM artifact is changed.


## 63. Layer 3 Reviewer Major-Revision Pass — MC1–MC6 Implemented; MC7 Descoped (2026-11-30)

**Direct Owner authorization:** The Owner authorized one consolidated Layer 3 revision pass on `feat/layer2-mdm-builder-v1`, with `main` unchanged at `534177f7f52895523743399eea30b40f403ad426`, no merge, and no changes to Layer 2 modules. This Section records that narrow authorization and supersedes only the earlier blanket Layer 3 execution hold for the explicitly described Layer 3 revision/diagnostic run. It does not authorize Layer 2 source changes, Layer 1 changes, changes to `main`, merging, SHAP, or broader model-development activity.

### 63.1 Governance reconciliation — historical “training stopped” statements

Earlier Sections correctly recorded that the Layer 1/Layer 2 design and governance gates did not themselves authorize empirical training. Those historical statements remain accurate for the scope and date at which they were made. Subsequent direct Owner instructions separately authorized the existing Layer 3 baseline/model-upgrade and prior-correction empirical work. The present Owner instruction now authorizes the MC1–MC6 revision pass and its controlled GitHub Actions execution on the feature branch.

Accordingly, the current status is:

- Layer 1 v4.9 remains locked and unchanged.
- Layer 2 specifications, builder, IO Guard, and MDM modules remain unchanged by this revision.
- The already-approved Layer 2 materialization contract is used only through the existing, locked builder workflow to supply the read-only Layer 3 input; no Layer 2 implementation is amended here.
- Layer 3 empirical model fitting/calibration/evaluation is **OWNER-AUTHORIZED WITHIN THE EXISTING LOCKED 13-READY-FIELD / TRAIN-ONLY / DISJOINT-VALIDATION / FROZEN-TEST BOUNDARIES** for this revision.
- This is not a blanket authorization for new feature engineering, CV redesign, hyperparameter search, SHAP, or deployment. Test_1 and Test_2 remain evaluation-only; Partial_2026 remains a separate preliminary slice.
- The phrase “training remains stopped” in earlier records must not be read as prohibiting the later, explicitly authorized Layer 3 runs. Conversely, this Section does not retroactively rewrite the historical records or declare G01/G04 passed.

### 63.2 MC1–MC5 — diagnostics implementation

The revision adds `src/tp_cause/layer3_diagnostics.py` and a CLI runner. The module reuses the exact `READY_FIELDS` constant and existing Train-fitted encoder/model implementations. It does not alter the feature list or the Layer 2 input.

The diagnostic contract includes:

1. All eight class counts and proportions for Train, Validation, Test_1, Test_2, and Partial_2026.
2. Deterministic 500-replicate, fixed-seed, class-stratified percentile bootstrap 95% intervals for accuracy, balanced accuracy, macro-F1, log-loss, and multiclass Brier score on each evaluation partition and model arm; per-class precision/recall/F1 and 8×8 confusion matrices are retained.
3. Class-prevalence drift against Train using total-variation distance and Jensen–Shannon divergence; per-READY-field blank-rate deltas and maximum/mean absolute missingness drift.
4. Side-by-side empirical-prior, unweighted multinomial logistic, class-balanced logistic, balanced-logistic prior-corrected, and nonlinear tree-ensemble arms. The prior-corrected arm is a sensitivity analysis, not a selected universal winner.
5. LAC and APS at alpha 0.01/0.05/0.10, with marginal and class-conditional empirical coverage, set-size histograms for 0–8, mean/median size, singleton and empty rates. The alpha=0.01 quantile uses the maximum order statistic for n=181 and is explicitly flagged as tail-resolution-sensitive.
6. Multiclass Brier score, top-label ECE with ten reliability bins, 500-resample bootstrap intervals for each fitted temperature on the 196-row probability-calibration slice, and twenty fixed SHA-256 Validation split salts. Split sensitivity reports temperature, conformal-quantile, Test_1/Test_2 coverage, and mean-set-size distributions.

The primary allocation remains exactly Train=985; Validation=377 split into probability calibration=196 and conformal calibration=181; Test_1=247; Test_2=374; Partial_2026=88. The 2026 slice is unpooled and tagged `PRELIMINARY_REPORTING_SLICE`. No test row is used to fit a model, temperature, or conformal quantile.

### 63.3 MC6 — operational feature availability and leakage audit

Created `docs/layer3_feature_availability_audit.md`. The operational prediction time is defined as **initial incident notification, before investigation**. The audit maps all 13 READY fields, blank indicators, and `__UNSEEN_OR_BLANK__` handling, and records the known caveats.

Crucial limitation: the semantic fact that a field describes a pre-existing asset/location does not prove that the value was accessible at initial notification. No timestamped operator-system extract or original-notification snapshot is currently evidenced. Therefore the 13-feature analysis remains a retrospective proxy study under pre-event availability assumptions; it is not represented as a validated live-notification model. The candidate-only (16), blocked (4), and conditional (10) groups, plus target-derived, Set B, Set C/post-event, identifier/administrative, narrative/free-text, era-shift, unresolved-temporal, and prefix-based leakage exclusions remain excluded. The known E7/E8 eight-child/two-parent conditional group is explicitly listed and not promoted.

### 63.4 MC7 — SHAP/explanation-stability descoped from v1

**MC7 is explicitly DESCOPED from TP-Cause manuscript v1.** No SHAP values, feature-attribution plots, SHAP stability scores, or explanation-stability claims are part of this revision. All such claims are removed from the v1 manuscript scope and are recorded as **future work only**, requiring a separately authorized and independently reviewed study. No SHAP computation is authorized by this Section.

### 63.5 Files, commits, and blob identities

All changes below were committed on `feat/layer2-mdm-builder-v1` only. The commits form one sequential revision pass; no commit targets `main`.

| Commit | Scope |
|---|---|
| `78d75ce869f3c62b88a687698101df1bb1d5f1dd` | Initial MC1–MC5 diagnostics module |
| `d4ce6219d75c50efaa3d4744767e967168e1da73` | GitHub Actions diagnostics runner |
| `a04cebdf910216d172295f263d9d966bed24538e` | Targeted diagnostics unit tests |
| `325a874f0ad784a1edd1c56d8c82a8e5fcb81ce0` | Workflow integration and diagnostics artifact upload |
| `fc4f9f461f1d0cd3a801eee2aa472163816e2b61` | MC6 feature-availability/leakage audit |
| `4d4b0bdba8287054b4c1346b3691782a8a5e6839` | Bootstrap stratification, explicit Partial_2026 role tag, and diagnostics refinement |

Final file identities after the last source refinement:

| File | Final Git blob SHA |
|---|---|
| `src/tp_cause/layer3_diagnostics.py` | `6f0999450e575e18036b4a6a4dedf94dd1c602d1` |
| `scripts/run_layer3_revision_diagnostics.py` | `48dc9aa1ac5572005212f70adc05154713c972bb` |
| `tests/test_layer3_diagnostics.py` | `e8380e59788e14778af092ce9b58f0d6bbf0e698` |
| `docs/layer3_feature_availability_audit.md` | `40e288f9d3e633932fac57fcdaef32e0ed0948c8` |
| `.github/workflows/layer3-prior-correction.yml` | `a3257bc445344a48c31c04d6e64cc16771571df1` |

Targeted test updates are isolated in `tests/test_layer3_diagnostics.py`: metric/per-class/confusion output, deterministic bootstrap intervals, zero-drift identity, ten-bin reliability summaries, conformal class-conditional coverage and 0–8 histograms, and no-overwrite publication. The existing `tests/test_layer3_baseline.py` and the Layer 3 baseline implementation were not changed in this revision.

### 63.6 GitHub verification and remaining evidence boundary

The existing feature-branch GitHub Actions workflow was extended to run the Layer 3 diagnostics after the locked PHMSA source identity check and the existing MDM build/prior-correction step. It runs the full `test_layer3*.py` discovery pattern and uploads `layer3_revision_diagnostics_v1.json` as a separate artifact. The output path is external to the Layer 2 directory and uses the IO Guard no-overwrite publication contract.

**Verification status at the time this governance section was authored:** source files and workflow were committed and fetched back from the target branch with the blob identities above. The real-data JSON and final CI result are not yet certified by this Section; they must be recorded only after the GitHub Actions run, job logs, and artifact are fetched and inspected. A green synthetic unit-test result must not be substituted for a completed real-data diagnostics run.

### 63.7 Protected boundaries

- `main` remains `534177f7f52895523743399eea30b40f403ad426`; no merge or PR merge was performed.
- No Layer 2 source module was changed.
- No Layer 1 source, lock, raw source archive, or Layer 1 artifact was modified.
- No feature outside the exact 13 READY fields and their blank indicators entered the model.
- No test partition was used for fitting, calibration, or conformal quantiles.
- MC7/SHAP remains descoped; no explanation-stability claims may appear in v1.


## 64. Layer 3 Revision Diagnostics v1 — GitHub Real-Data Execution and Verification Closure (2026-11-30)

**Final revision code commit tested:** `5b5f009b286e72f5dc2bcf3b8338c67efd7ec58e` on `feat/layer2-mdm-builder-v1`.  
**Final GitHub Actions run:** [46449626336](https://github.com/sadtor/TP-Cause/actions/runs/46449626336) — **COMPLETED / SUCCESS**.  
**Job:** `evaluate`, ID `141956511178`.  
**Artifact:** `layer3_revision_diagnostics_v1`, ID `15392062991`, ZIP size 38,116 bytes, SHA-256 `cc52b517bf531b7e7487e1e8dc6beb79e1453780a09300f0e01aea89d074a9a0`.

### 64.1 Final post-refinement commits

The final refinements after Section 63 were:

| Commit | Scope |
|---|---|
| `a7d155f532e0a672ad6073ec15a6e5ebd1794f68` | Explicitly report temperature-grid boundary hits and bootstrap boundary fractions |
| `329b64987053ee17b8c485af5f093e6573ceb5c5` | Clarify that stable asset/location meaning does not prove notification-time availability |
| `37f1717ad5244e6ea99c9a7c06bc290b2cbf60cd` | Include Train itself in the class-prevalence drift table (identity distance = 0) |
| `5b5f009b286e72f5dc2bcf3b8338c67efd7ec58e` | Add tests for temperature bootstrap CI metadata and deterministic disjoint SHA-256 split behavior |
| `97b50e87f1b16541b52ee3876e7eaca621294daf` | Initial Section 63 governance reconciliation and MC7 descope record |
| `c226ee971339d377b63df2f02b348f07be4b2693` | Section 64 GitHub real-data verification closure (superseded by this index-only follow-up) |

The full implementation history remains recorded in Section 63.5. Final identities after these refinements:

| File | Final Git blob SHA |
|---|---|
| `src/tp_cause/layer3_diagnostics.py` | `04e19d15012eb3361026c9779bdb1027f4021dc8` |
| `scripts/run_layer3_revision_diagnostics.py` | `48dc9aa1ac5572005212f70adc05154713c972bb` |
| `tests/test_layer3_diagnostics.py` | `80cb7a4d18b47ea2a3597746c2d9d571438c086c` |
| `docs/layer3_feature_availability_audit.md` | `823a994f05ae50af5574cba52851a7385bc96be7` |
| `.github/workflows/layer3-prior-correction.yml` | `a3257bc445344a48c31c04d6e64cc16771571df1` |

### 64.2 GitHub CI and real-data verification

All workflow steps completed successfully on the final tested code commit:

| Suite / step | Result |
|---|---:|
| Layer 3 test discovery, including the eight revision-diagnostics tests | 25 passed |
| MDM Builder tests | 47 passed |
| Legacy ZIP publication safety | 2 passed |
| IO Guard acceptance tests | 34 passed |
| Layer 1 atomic output publication tests | 5 passed |
| Operational script syntax checks | PASS |
| Locked PHMSA source identity staging | PASS |
| Existing real-data prior-correction comparison | PASS |
| MC1–MC5 real-data diagnostics execution | PASS |
| Diagnostics JSON artifact upload | PASS |
| Prior-correction JSON artifact upload | PASS |

**Total targeted/synthetic tests: 113 passed.** The source archive used by the run was independently hashed inside the GitHub runner: 2,304,737 bytes; SHA-256 `68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782`. The locked MDM build and diagnostics both confirmed Train 985, Validation 377, Test_1 247, Test_2 374, and Partial_2026 88.

### 64.3 Diagnostics JSON identity and contents

The uploaded artifact contains exactly `layer3_revision_diagnostics_v1.json`:

- JSON size: **642,000 bytes**.
- JSON SHA-256: `6dfe36faaa1773e0a39acd0cbb324543681c91fb7b7ce691cf22fca32b07e4ed`.
- Artifact ZIP: 38,116 bytes; SHA-256 `cc52b517bf531b7e7487e1e8dc6beb79e1453780a09300f0e01aea89d074a9a0`.
- Artifact page: [GitHub Actions artifact 15392062991](https://github.com/sadtor/TP-Cause/actions/runs/46449626336/artifacts/15392062991).
- Internal JSON status: `DIAGNOSTICS_PENDING_SCIENTIFIC_REVIEW` — the computation completed; scientific interpretation and manuscript acceptance remain review tasks.

The final JSON was downloaded from the GitHub artifact, ZIP integrity checked, parsed, and independently re-hashed. It contains all five partition class-count/proportion tables; the five model arms; per-class metrics and confusion matrices; all requested bootstrap intervals; class-prevalence and missingness drift; LAC/APS class-conditional coverage and set-size histograms; temperature/reliability diagnostics; and all 20 SHA-256 split-sensitivity replicates plus summaries.

### 64.4 Empirical diagnostic highlights — not a model-acceptance decision

- Class-prevalence total-variation distance / Jensen–Shannon divergence versus Train: Validation `0.1166 / 0.0142`; Test_1 `0.1679 / 0.0246`; Test_2 `0.0794 / 0.0073`; Partial_2026 `0.1767 / 0.0510`. Train identity is `0 / 0`.
- The observed blank rate for each of the 13 READY fields was zero in each of the five partitions under the validated raw-blank definition; therefore all reported max/mean missingness-rate deltas versus Train are zero. This is the observed MDM extract result, not evidence that the upstream PHMSA form or a future notification system can never have missing values.
- At alpha 0.01 with 181 conformal-calibration rows, the finite-sample quantile uses order statistic `k=181` of 181 — the maximum observed calibration score. The result is finite but highly sensitive to individual scores.
- The class-balanced logistic temperature estimate is `T=0.5`, the lower endpoint of the fixed candidate grid, in all 500 bootstrap resamples. The nonlinear ensemble also hits the lower endpoint in 96.2% of its temperature bootstrap resamples. These are explicitly flagged as grid-boundary effects, not interpreted as unconstrained temperature precision.
- At alpha 0.05, balanced-logistic APS returns all eight classes on Test_1 and Test_2 (mean set size 8.0); LAC mean set sizes are approximately 7.55 and 7.63. Other model arms also produce large prediction sets. The output does not support a claim of useful selective prediction.
- On Test_1/Test_2, inverse-class-weight prior correction increases accuracy relative to the uncorrected balanced arm but materially reduces macro-F1 and balanced accuracy. The unweighted logistic arm attains the same rounded accuracy as the corrected arm on both tests while showing lower log-loss and Brier score. No universal model winner is selected.
- Partial_2026 remains a separate preliminary-reporting slice, not pooled with Test_1/Test_2 and not treated as a full-year equivalent.

These results reinforce the cautious Reviewer #2 disposition: temporal generalization and operational utility remain weak; large conformal sets and calibration/temperature sensitivity must be reported honestly. This is a diagnostics completion record, not evidence of deployment readiness or acceptance of the model.

### 64.5 Protected-boundary verification

The following blobs were compared between the revision base commit `3878d57d7bb22f938579887b2a3b4e68bac8c5a4` and the final tested feature branch; each pair is identical:

| Protected file | Base and final blob SHA |
|---|---|
| `src/tp_cause/layer3_baseline.py` | `207b277977f79715d8a37e47d424468488e9ba7e` |
| `src/tp_cause/mdm_builder.py` | `a4aaf6c15f1c82a4e1fb680c9ba71b747255cde7` |
| `src/tp_cause/io_guard.py` | `173558cfe108e7f04929d514aec40db2b381fed9` |

- `main` remains `534177f7f52895523743399eea30b40f403ad426`.
- Final revision code was tested at feature-branch commit `5b5f009b286e72f5dc2bcf3b8338c67efd7ec58e`; this governance update is documentation-only.
- No merge, pull-request merge, Layer 1 change, Layer 2 module change, or SHAP computation was performed.
- MC7 remains descoped from manuscript v1 and future work only.
- The initial-notification feature-availability evidence gap remains open; the 13 READY fields are not yet certified as operationally available at notification.


## 65. MC2 Raw-Missingness and MC5 Temperature-Grid Correction (2026-11-30)

**Owner-authorized scope:** targeted Layer 3 correction on `feat/layer2-mdm-builder-v1` only. No Layer 2 edits, no merge, and no change to `main`.

### 65.1 Correction to Section 64.4

The prior Section 64.4 statement that all 13 READY fields had zero raw blanks is withdrawn and superseded. That conclusion was incorrect and must not be used in the manuscript or any review response. The corrected implementation recounts raw blank cells directly from `mdm_primary_set_a.csv` using the definition `value is None or str(value).strip() == ""`, reconciles each raw value against `mdm_missingness.csv`, and verifies the blank state against the sidecar.

The Owner's text said "8 of 13" fields, but the nine named fields and counts in the same instruction are internally inconsistent with that number. The real-data run confirms **9 of 13 READY fields** have non-zero raw blank counts; the remaining four have zero. The implementation therefore validates all 13 totals rather than encoding the incorrect "8" count.

### 65.2 Verified raw blank totals

The final run reproduced the following raw blank totals exactly across the five partitions:

| READY field | Raw blank total |
|---|---:|
| PIR_RADIUS | 21 |
| CROSSING | 231 |
| FEDERAL | 231 |
| LOCATION_TYPE | 231 |
| ONSHORE_STATE_ABBREVIATION | 231 |
| OFF_WATER_DEPTH | 1,842 |
| WATER_DEPTH | 2,012 |
| OFFSHORE_STATE_ABBREVIATION | 2,042 |
| OFFSHORE_COUNTY_NAME | 2,044 |
| MOP_PSIG | 0 |
| PIPE_FACILITY_TYPE | 0 |
| CLASS_LOCATION_TYPE | 0 |
| PRESSURE_RESTRICTION_IND | 0 |
| **Total across all 13 fields** | **8,885** |

The per-partition raw blank counts (field order: `PIR_RADIUS / CROSSING / FEDERAL / LOCATION_TYPE / ONSHORE_STATE_ABBREVIATION / OFF_WATER_DEPTH / WATER_DEPTH / OFFSHORE_STATE_ABBREVIATION / OFFSHORE_COUNTY_NAME`) are:

| Partition | Counts in stated field order |
|---|---|
| Train (n=985) | 2 / 158 / 158 / 158 / 158 / 828 / 954 / 962 / 964 |
| Validation (n=377) | 2 / 22 / 22 / 22 / 22 / 355 / 362 / 375 / 375 |
| Test_1 (n=247) | 10 / 22 / 22 / 22 / 22 / 226 / 245 / 243 / 243 |
| Test_2 (n=374) | 7 / 27 / 27 / 27 / 27 / 347 / 363 / 374 / 374 |
| Partial_2026 (n=88) | 0 / 2 / 2 / 2 / 2 / 86 / 88 / 88 / 88 |

All four other READY fields had zero raw blanks in every partition. The output also preserves the per-partition ELIGIBLE_BUT_BLANK and STRUCTURAL_NOT_APPLICABLE sidecar counts; their sum reconciles exactly to the raw blank counts for each READY field and partition.

### 65.3 Corrected missingness-rate drift versus Train

The JSON now reports each field's raw blank rate and signed delta versus Train, plus maximum and mean absolute deltas over all 13 fields:

| Partition | Maximum absolute rate delta | Mean absolute rate delta |
|---|---:|---:|
| Train | 0.000000 | 0.000000 |
| Validation | 0.102051 | 0.042684 |
| Test_1 | 0.074371 | 0.033372 |
| Test_2 | 0.088214 | 0.038728 |
| Partial_2026 | 0.137679 | 0.058889 |

The very high offshore blank rates are genuine properties of this MDM extract, not zero missingness. Partial_2026 remains a preliminary, unpooled reporting slice.

### 65.4 MC5 temperature-grid widening

The diagnostics now fit all primary and 20-salt sensitivity temperatures on the expanded deterministic candidate grid:

`0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.25, 1.50, 1.75, 2.00, 2.50, 3.00, 4.00`.

All original candidate points were retained. Temperature fitting was updated in the diagnostics' primary calibration, bootstrap, and 20-salt split-sensitivity paths. Remaining lower/upper grid boundary hits and bootstrap boundary fractions continue to be explicitly reported.

Final primary temperature estimates and percentile bootstrap 95% intervals:

| Model arm | Temperature | Bootstrap 95% interval | Lower/upper boundary hit |
|---|---:|---:|---|
| empirical_prior | 0.70 | [0.60, 0.90] | No / No |
| multinomial_logistic | 0.60 | [0.50, 0.70] | No / No |
| class_balanced_multinomial_logistic | 0.20 | [0.15, 0.25] | No / No |
| balanced_logistic_prior_corrected | 0.60 | [0.50, 0.70] | No / No |
| nonlinear_tree_ensemble | 0.25 | [0.15, 0.60] | No / No |

This removes the previous artificial 0.50 lower-grid clipping for the balanced logistic and nonlinear ensemble arms. It does not imply that temperature scaling is otherwise adequate or that a model has been accepted.

### 65.5 Patch commits, file blobs, and tests

Patch commits on `feat/layer2-mdm-builder-v1`:

| Commit | Change |
|---|---|
| `0896371891bb2134d8cf26fe7c593046d1ba699f` | Begin raw-blank audit and expanded temperature-grid change |
| `666fd04514da5e70d04646f00b0f53ab9b1e3402` | Add raw primary/sidecar reconciliation and expanded temperature fitter |
| `ff38422783226cd92654c8175eb4ed7ec651e5a2` | Include raw missingness audit in JSON |
| `c376fafb0518bdc6da4e03029e42515f644bbabc` | Add raw-blank and temperature-grid regression tests |
| `ac1ffa66365c46bf19cdd51922414985cb186076` | Correct whitespace test fixture |
| `46dd1cd30074a335b20156194f815d4f20e58bc8` | Use an actual tab character in whitespace-only regression fixture; final tested code commit |

Final Git blob identities:

| File | Blob SHA |
|---|---|
| `src/tp_cause/layer3_diagnostics.py` | `abb374a3303d359daa456f3c8ac2e66fc6bd0f32` |
| `tests/test_layer3_diagnostics.py` | `6c0ce5908940856c3e4b2d410e1b92f7c4c9c851` |
| `.github/workflows/layer3-prior-correction.yml` | `a3257bc445344a48c31c04d6e64cc16771571df1` (unchanged) |

The regression test confirms that empty strings, ordinary whitespace, and tab-only strings count as raw blanks. A separate lock test verifies the 13-field expected totals, including the nine non-zero fields.

### 65.6 GitHub Actions and artifact verification

Final tested commit: `46dd1cd30074a335b20156194f815d4f20e58bc8`.  
GitHub Actions run: [46451416486](https://github.com/sadtor/TP-Cause/actions/runs/46451416486) — **COMPLETED / SUCCESS**.

| Suite | Tests |
|---|---:|
| Layer 3 | 27 passed |
| MDM Builder | 47 passed |
| ZIP publication safety | 2 passed |
| IO Guard | 34 passed |
| Layer 1 atomic publication | 5 passed |
| **Total** | **115 passed** |

All workflow steps passed, including locked PHMSA source identity, real-data prior-correction comparison, MC1–MC5 diagnostics execution, and both artifact uploads.

New diagnostics artifact:
- Artifact name: `layer3_revision_diagnostics_v1`
- Artifact ID: `15394815837`
- ZIP size: 40,451 bytes
- ZIP SHA-256: `3e77fcaee88d76606921dafc4f594eafc0fe378c1155fa92ded49365feec51a7`
- JSON size: 662,275 bytes
- JSON SHA-256: `613cc1f329b286a9f0e988f286b38b791cb536a36db9fecc6aeca1724520443d`
- [GitHub Actions artifact](https://github.com/sadtor/TP-Cause/actions/runs/46451416486/artifacts/15394815837)

The ZIP integrity test passed, the JSON parsed successfully, and the JSON SHA-256 was independently recomputed after download. The raw missingness totals, partition rates/deltas, and expanded-grid temperature results above were extracted from this verified JSON.

### 65.7 Protected boundaries and current state

- Feature branch final tested code commit: `46dd1cd30074a335b20156194f815d4f20e58bc8`.
- `main` remains `534177f7f52895523743399eea30b40f403ad426`.
- `src/tp_cause/mdm_builder.py` remained byte-identical to the authorized revision base blob `a4aaf6c15f1c82a4e1fb680c9ba71b747255cde7`.
- `src/tp_cause/io_guard.py` remained byte-identical to the authorized revision base blob `173558cfe108e7f04929d514aec40db2b381fed9`.
- `src/tp_cause/layer3_baseline.py` remained byte-identical to the authorized revision base blob `207b277977f79715d8a37e47d424468488e9ba7e`.
- No Layer 2 module, Layer 1 source, lock, or artifact was modified. No merge was performed.
- MC7 remains descoped; no SHAP analysis was run.
- The initial-notification feature-availability evidence gap remains open.

This correction supersedes the zero-missingness statement in Section 64.4. The earlier JSON artifact from Run 46449626336 must not be used for MC2 missingness-rate or missingness-drift reporting. Use only the corrected JSON from Run 46451416486.


## 66. Publication Figures and Full Manuscript v1 (2026-11-30)

**Owner authorization:** Option 2 — deterministic publication figures and a full manuscript draft on feat/layer2-mdm-builder-v1. This work is documentation/reproducibility-only. No Layer 1 or Layer 2 module edits, no edit to src/tp_cause/layer3_baseline.py, no merge, and no movement of main.

### 66.1 Accepted evidence and figure-generation contract

The only numerical input to the publication figure generator is the accepted Layer 3 diagnostics JSON from Artifact 15394815837. The generator checks the complete JSON byte stream against SHA-256:

613cc1f329b286a9f0e988f286b38b791cb536a36db9fecc6aeca1724520443d

It fails closed on a digest mismatch and validates the expected partition/model arms, 500 bootstrap replicates, the disjoint Validation sizes (196 probability-calibration / 181 conformal-calibration), nine non-zero READY raw-missingness fields, and 8,885 field-level blank cells. Figures use Matplotlib's non-interactive Agg backend and are saved at 300 DPI. Figure 1b visualizes signed raw missingness-rate drift versus Train (percentage points), not raw rates. Figure 3 reports ECE point estimates only; no ECE confidence interval is fabricated. Figure 4 includes LAC/APS coverage–set-size points, nominal coverage reference lines, the n=181 alpha=.01 maximum-order-statistic limitation, and the preliminary Partial_2026 under-coverage note.

### 66.2 GitHub Actions verification

Final workflow run: [46460560355 — COMPLETED / SUCCESS](https://github.com/sadtor/TP-Cause/actions/runs/46460560355).

Verified steps:
- pinned Matplotlib/NumPy/Pillow dependency installation;
- two unit tests passed (test_deterministic_render and test_digest_fail_closed);
- exact download of Artifact 15394815837;
- independent SHA-256 verification of the diagnostics JSON before parsing;
- generation of all four PNG figures;
- PNG file-set, pixel-width, and 300-DPI metadata checks;
- upload of the publication-figure artifact;
- commit and push of the four verified PNGs to the authorized feature branch.

Three earlier figure workflow attempts were retained as failed audit events and are not represented as successful: run 46459554397 exposed JSON key ordering assumptions; run 46459915637 exposed the artifact's named bootstrap-interval schema; run 46460214644 exposed an incomplete synthetic missingness-drift fixture. The corresponding fixes are included in the final tested code and the final run above passed every step.

Publication figure artifact:
- Name: tp-cause-publication-figures-v1
- Artifact ID: 15399625027
- ZIP size: 1,615,933 bytes
- ZIP SHA-256: 8d02da583df2db21fc7c8c1846c40201a79ea525ce48a230d2843f2e03109093
- [GitHub Actions figure artifact](https://github.com/sadtor/TP-Cause/actions/runs/46460560355/artifacts/15399625027)

The downloaded artifact ZIP was independently opened and all four PNGs were verified. Each image has 300-DPI metadata (reported by PNG as 299.9994 due to metadata quantization) and dimensions exceeding the workflow's 2,500-pixel width threshold.

| Figure | PNG size (bytes) | PNG SHA-256 | Dimensions |
|---|---:|---|---:|
| fig1_temporal_drift.png | 471,265 | ebde331e18a7fd1a8e34d638a7b6ad103ab2d2c53bbf69f1e46dbd5cb88b5e8f | 4434 × 1815 |
| fig2_model_prior_sensitivity.png | 467,456 | f80a9c544474f4828ca25ed53b38703b646e062edc9351c05a1b6d061796f3c4 | 5070 × 3270 |
| fig3_reliability_calibration.png | 683,598 | fbd6b27e9379dba1e7238d9b6aa6d61a3480a84d60b247ccfc5800887b282 | 4170 × 2977 |
| fig4_conformal_coverage_efficiency.png | 286,785 | b17ed92c1cf9b346a8767a98de12a62f2bb4c3d8d0aeeda284e2f434bb85029a | 4757 × 1668 |

### 66.3 Manuscript and implementation identities

The full retrospective manuscript draft is docs/manuscript/manuscript_v1.md. It includes a structured abstract, Introduction, Data/Provenance/Operational Availability Boundary, Methodology, Empirical Results, Discussion/Limitations/Future Work, and Reproducibility/Governance Statement. It references Tables 1–6 in manuscript_tables_v1.md and the four embedded publication figures. It explicitly disclaims operational deployment readiness, states that none of the 13 READY fields is empirically certified as available in the initial notification, marks top-label ECE intervals unavailable, and retains the MC7 SHAP/explanation-stability descope.

| Item | Commit identity |
|---|---|
| Figure pipeline initial commit | 6138f06d46c386ded88514689174f70698ab2168 |
| Partition-key validation correction | 29c9c291a4d6c21db4de666efa2ffef4b594f919 |
| Final renderer / signed drift / bootstrap schema correction | 5bdfa4138947f2fc28b1de96319a73778662b63e |
| Full manuscript commit | 01ea06ee818ddda6d1364c63bbf279b7604e5d12 |
| Synthetic test fixture correction | ae8288b1e18f7e0c9815c2fe806549624a84201b |
| Workflow commit enabling post-verification PNG commit | f941b8cbf0ac0910975027df49c98cbad1a8a8f0 |
| Verified PNG commit | 8e395606ab57744d05c709c4b9e66df985819dc3 |

Final Git blob identities:

| File | Git blob SHA |
|---|---|
| scripts/generate_manuscript_figures.py | 17e7f4ae3dbcf445b50ae86186dbc6ffc1753470 |
| tests/test_manuscript_figures.py | 390e9bc514476e3990b685b11ce0443c76aa2b92 |
| .github/workflows/manuscript-figures.yml | 783a8e62ef26ed54adf612536f9bbfcd2222b11b |
| docs/manuscript/manuscript_v1.md | e550230ec88e7d28a81bef13f4b5592ec0d7d27a |
| docs/manuscript/figures/fig1_temporal_drift.png | 06e12b77fed7d624fd177c4dcb29223b4bcf030a |
| docs/manuscript/figures/fig2_model_prior_sensitivity.png | 3b146d8da403aa005dea9a7c27c1d83d323e06d9 |
| docs/manuscript/figures/fig3_reliability_calibration.png | 47c2fd2a7a0d0d1f7da3a858fca083a1416041d8 |
| docs/manuscript/figures/fig4_conformal_coverage_efficiency.png | 8fb5370daa8856738c65327572e7ee05006b030b |

### 66.4 Protected-boundary verification and Owner decision

The final PNG commit is 8e395606ab57744d05c709c4b9e66df985819dc3; this Section 66 governance update is an index-only follow-up. At the PNG commit:
- main remains exactly 534177f7f52895523743399eea30b40f403ad426.
- src/tp_cause/mdm_builder.py blob remains a4aaf6c15f1c82a4e1fb680c9ba71b747255cde7.
- src/tp_cause/io_guard.py blob remains 173558cfe108e7f04929d514aec40db2b381fed9.
- src/tp_cause/layer3_baseline.py blob remains 207b277977f79715d8a37e47d424468488e9ba7e.
- No Layer 1/2 modules, data, model code, or layer3_baseline.py were modified by this manuscript/figure scope.
- No merge was performed.
- MC7 remains descoped; no SHAP computation or explanation-stability claim is included.
- The initial-notification field-availability evidence gap remains open.

The branch now contains the complete manuscript draft, deterministic figure generator and test, the workflow, and the four verified publication PNGs. **Branch status: ready for the Owner's final main merge decision only.** This statement is a readiness marker, not merge authorization or a claim of operational deployment readiness.


---

## 67. Owner-authorized final merge and project freeze — v1.0 retrospective audit

**Decision and merge record (2026-11-30)**

The Owner formally accepted Option 2 and Governance Section 66 and authorized the final merge of `feat/layer2-mdm-builder-v1` into `main`.

- Authorized feature-branch HEAD: `25bcb247378cb35a86c7c66ed5183d513c033ec7`.
- Verified pre-merge `main` base: `534177f7f52895523743399eea30b40f403ad426`.
- Pull request: [#2 — Merge TP-Cause v1.0 retrospective audit and publication package](https://github.com/sadtor/TP-Cause/pull/2).
- Merge method: GitHub merge commit (two-parent merge; no squash or rebase).
- **Final merge commit:** `6b9c914b3e49410a4ab353c8a086bb6203678fcb`.
- The merge commit has parents `534177f7f52895523743399eea30b40f403ad426` (pre-merge `main`) and `25bcb247378cb35a86c7c66ed5183d513c033ec7` (authorized feature-branch HEAD).
- Immediately after the merge, `main` HEAD was `6b9c914b3e49410a4ab353c8a086bb6203678fcb`. This Section 67 entry is committed afterward on `main`; its commit becomes the subsequent `main` HEAD.

**Protected implementation and artifact identity checks**

Before merging, the three protected feature-branch file blob identities were independently fetched and matched the previously recorded values exactly:

| Protected file | Verified Git blob SHA |
|---|---|
| `src/tp_cause/mdm_builder.py` | `a4aaf6c15f1c82a4e1fb680c9ba71b747255cde7` |
| `src/tp_cause/io_guard.py` | `173558cfe108e7f04929d514aec40db2b381fed9` |
| `src/tp_cause/layer3_baseline.py` | `207b277977f79715d8a37e47d424468488e9ba7e` |

The accepted diagnostics artifact remains Artifact ID `15394815837`, JSON SHA-256 `613cc1f329b286a9f0e988f286b38b791cb536a36db9fecc6aeca1724520443d`. The accepted publication-figure artifact remains Artifact ID `15399625027`, ZIP SHA-256 `8d02da583df2db21fc7c8c1846c40201a79ea525ce48a230d2843f2e03109093`. The four publication PNGs were merged as the exact previously verified files; their individual hashes and dimensions are recorded in Section 66. The merge did not regenerate or replace these accepted artifacts.

**Project freeze and interpretation boundary**

- Project freeze label: **`v1.0-retrospective-audit`**.
- Status: **retrospective audit and research manuscript package only; not deployment-ready and not authorized for operational use**.
- The merge records the accepted v1.0 research and audit state; it does not certify operational suitability, prospective performance, or initial-notification feature availability.
- The initial-notification availability evidence gap remains open. None of the 13 READY fields is empirically certified as available at initial notification by this project record.
- **MC7 / SHAP / explanation-stability work is deferred** to future work; no MC7 result or SHAP stability claim is part of this freeze.
- **Journal formatting and the literature-reference pass are deferred** to future work. The manuscript remains a complete v1 draft, not a journal-submission-ready package.
- Section 66's statement that no merge had been performed and that the branch awaited the Owner's decision is a historically accurate pre-authorization status; this Section 67 supersedes that status following the Owner's explicit authorization and completed merge.

This entry records the final merge and freezes the project at `v1.0-retrospective-audit`. Any work beyond this scope requires a separate Owner decision and must not be inferred from this merge.
