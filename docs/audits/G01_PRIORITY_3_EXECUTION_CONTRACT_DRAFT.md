# TP-Cause — G01 Priority 3 Design Draft: Shared Source-Identity, Path, and Execution Contract

**Document status:** DRAFT — OWNER REVIEW REQUIRED — DESIGN ONLY  
**Date:** 2026-11-27  
**Basis:** G01 Priority 2-A through 2-D read-only static audits; Manifest & Symlink Proposal Draft r3; G01 Manifest/Path Integrity Owner Decision  
**Non-Authorization Boundary:** This document proposes a common design contract. It does not authorize source-code edits, manifest changes, symlink changes, ZIP operations, test execution, or any data/model workflow.

---

## 1. Purpose and evidence basis

Priority 2 static review covered the 10 Python files listed in the G01 handover. The recurring control gaps are:

1. Raw and supporting input paths depend on the process current working directory (CWD).
2. SHA-256 values are often computed and recorded, but pinned expected-source digest comparison is not demonstrated.
3. Explicit symlink rejection, canonical-path policy, and repository-symlink independence are not demonstrated.
4. Audit/reconciliation entrypoints write outputs; test-only flags in v4.6/v4.7/v4.9 still write test reports.
5. Several scripts use fixed output filenames or timestamped directories with `exist_ok=True`, creating overwrite/collision risk.
6. Output provenance is inconsistent: some manifests record output hashes, others only output names.

This draft translates the already recorded G01-B/G01-D design principles into one shared contract for a future versioned implementation. It does not change the status of any gate.

## 2. Design principle A — one explicit input-path contract

### A.1 Configuration source

The raw PHMSA ZIP path must be supplied by one explicit, local, out-of-Git configuration mechanism:
- environment variable; or
- a local configuration file excluded from Git.

The final mechanism and variable/key name require owner approval. A candidate environment-variable name such as `TP_CAUSE_RAW_ZIP` is illustrative only, not an approved interface.

### A.2 No implicit fallback

- No input path may be inferred from CWD.
- No fallback to a repository-root ZIP, repository symlink, script-relative guess, Downloads folder, or device-specific hardcoded path is permitted.
- Missing or conflicting configuration must stop before any data processing or output creation.
- The same configured source must resolve identically when invoked from different working directories.

### A.3 Supporting inputs

The same explicit-path principle applies to every audit ZIP, DAG, addendum, resolution CSV, and other source used by a workflow. A script must not silently mix files from the current directory with files from a different source root.

## 3. Design principle B — binary identity before processing

### B.1 Raw archive reference identity

The approved reference identity currently recorded for the raw PHMSA ZIP is:

| Attribute | Approved reference value |
|---|---|
| Filename | `incident_gas_transmission_gathering_jan2010_present.zip` |
| Bytes | `2304737` |
| SHA-256 | `68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782` |

These values describe the reference binary, not whether the file is present in Git or on a server. The existing `status` field must not be repurposed or changed as a side effect of recording reference identity.

### B.2 Fail-fast sequence

Before parsing or writing anything, a future hardened loader should:

1. Resolve the explicitly configured path using a documented path policy.
2. Confirm the final target exists, is readable, and is a regular file.
3. Confirm the configured source is not being reached through the known broken repository-root symlink.
4. Check exact filename, byte size, and SHA-256 against the approved reference identity.
5. Open the ZIP and validate archive integrity across its members.
6. Require the exact TXT member name and verify its byte size/SHA-256 against the approved TXT reference.
7. Validate the raw TSV header, named-column count, physical-position contract, and row lengths against a separately approved schema contract.
8. Halt with a specific error at the first failed check, before creating output directories or files.

The known TXT reference SHA-256 is `3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05`; its size is `6954199` bytes. These values remain evidence from the recorded source verification and should be re-confirmed against the exact approved reference record before being embedded in a future implementation.

### B.3 Supporting artifacts

The raw archive is not the only input. Each supporting artifact must have a version-bound identity record appropriate to its role. A computed hash written after reading is provenance metadata; it is not a pinned identity check unless it is compared to an approved expected value before use.

## 4. Design principle C — symlink and path policy

The implementation must distinguish:
- a configured external storage mapping that resolves to a valid regular file;
- a repository-root symlink used as an input alias;
- a broken symlink;
- a missing path;
- a directory or other non-regular target.

The policy must use `lstat`/equivalent path-state evidence and a documented final resolved-path check. It must not blindly reject every operating-system storage mapping, because valid Android/Termux storage mappings may involve path indirection. It must, however, prove that processing does not depend on the known repository symlink.

Physical disposition of the repository symlink (retain, modify, or remove) remains a separate owner decision and is not part of this design draft.

## 5. Design principle D — safe output contract

- Every data-processing command must require an explicit output destination or use a documented, dedicated output root.
- Output destinations must not silently resolve to an existing tracked/raw/batch artifact.
- Existing destinations must cause a fail-closed error unless a separately approved versioned overwrite protocol applies.
- Writes should be staged in a unique temporary run directory, verified, and then atomically promoted where the platform supports it.
- Run identifiers must not rely only on second-resolution timestamps; collision detection must be explicit.
- Generated manifests should record hashes and byte sizes for every output artifact, with a clear note for any self-hash exclusion.
- Raw archives and generated batch ZIPs remain outside Git under the current data-preservation policy.

## 6. Design principle E — separate testing from data execution

A future CLI should separate at least these modes:

| Mode | Permitted behavior |
|---|---|
| Static/help inspection | No data reads and no writes |
| Unit/self-test | Tests only; no report file by default |
| Source preflight | Reads configured source identity/structure; no generated artifacts |
| Controlled generation/reconciliation | Writes only to explicit, isolated output destination after all preflight checks |

Specific requirements:
- `--self-test` must not write a report unless an explicit report destination is supplied.
- A test report path must not silently overwrite an existing file.
- Normal invocation must not automatically run data generation; generation must require an explicit action.
- A failed preflight must not create an output directory or partial artifact.
- No command in this contract authorizes MDM, model fitting, CV, calibration, conformal fitting, SHAP, or training.

## 7. Implementation strategy options for owner decision

Two implementation strategies are plausible; neither is approved by this draft:

**Option A — new hardened versioned scripts.** Preserve all historical v2.x/v4.x scripts and create new versioned implementations with the shared path/identity/output contract. This best protects historical reproducibility and the Layer 1 locked baseline.

**Option B — common importable safety module plus versioned adapters.** Create one shared path/identity/output helper and update new versioned adapters to call it. This reduces duplicated controls but introduces a shared dependency and packaging/import-path requirements that must be designed carefully.

Recommendation for owner review: prefer Option A for the first controlled implementation, then consider a shared module only after the contract has been validated independently. No existing historical script should be edited as part of this draft.

## 8. Acceptance criteria for future G01-D re-evaluation

G01-D should not be reconsidered as PASS until all applicable operational scripts demonstrate:

1. CWD-independent input resolution from explicit configuration.
2. No implicit fallback to repository symlinks or guessed paths.
3. Fail-fast source byte-size and pinned SHA-256 comparison before parsing.
4. Exact ZIP member and TXT identity checks.
5. Documented symlink/final-path handling that accepts approved external storage mappings but rejects repository-symlink dependency.
6. A no-write test/self-test mode.
7. Safe output destination, collision refusal, and no silent overwrite.
8. Output manifest hashes and reproducible source/script identity records.
9. Tests from multiple working directories and on each supported operating environment.
10. A recorded, independently reviewed acceptance report.

Passing a static design checklist alone is not sufficient; implementation evidence and separately authorized controlled verification will be required.

## 9. Decisions reserved for the owner

Before implementation, the owner must decide:
- the authoritative local configuration mechanism and exact variable/key name;
- the accepted external path/symlink behavior;
- the approved source identity registry for raw and supporting artifacts;
- the output root and overwrite policy;
- whether Option A or Option B is selected;
- which new versioned script family is implemented first;
- the scope and conditions of any controlled execution authorization.

## 10. Current governance posture

- `Layer 1 = LOCKED`
- `Layer 2 = SPEC COMMITTED`
- `G01-D = FAIL — INSPECTED SCRIPTS`
- `G01 Overall = UNRESOLVED`
- `G04 Temporal Re-audit = COMPLETED & OWNER-ACCEPTED`
- `G04 Overall = UNRESOLVED`
- `MDM = NOT AUTHORIZED`
- `Training = STOPPED`
- `Empirical Validation = PENDING`

**This draft is not an owner approval, code-change authorization, manifest-change authorization, symlink-disposition decision, or execution permit.**
