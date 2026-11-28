# TP-Cause — IO Guard Contract v1.1

**Document status:** OWNER-APPROVED v1.1 AMENDMENT — LIMITED IMPLEMENTATION AND SYNTHETIC TEST AUTHORIZATION RECORDED  
**Version:** 1.1
**Supersedes:** v1.0 for implementation behavior; v1.0 remains preserved as the historical design baseline  
**Date:** 2026-11-28  
**Scope:** Future standard-library-only file/path/ZIP/output boundary for Layer 2  
**Implementation status:** OWNER-AUTHORIZED — BOUNDED IO GUARD v1.1 SCOPE ONLY  
**Execution status:** OWNER-AUTHORIZED — SYNTHETIC T01–T30 ONLY

---

## 1. Purpose and governing boundary

This contract specifies a narrow, auditable I/O boundary for a future Layer 2 implementation. Its responsibility is limited to resolving configured paths, verifying file identity, reading one explicitly named ZIP member into memory, and publishing outputs safely.

It contains no feature engineering, schema interpretation, target mapping, ML preprocessing, model logic, calibration, conformal prediction, SHAP, or training behavior. It must not become a general-purpose data-processing framework.

This v1.1 document records the Owner-approved publication amendment and the bounded implementation/test authorization. It authorizes only the IO Guard implementation and T01–T30 synthetic tests on isolated synthetic fixtures. It does not authorize source/archive inspection, MDM materialization, preprocessing, CV, fitting, calibration, conformal fitting, SHAP, or training.

### 1.1 Precedence

1. Layer 1 v4.9 lock and its immutable output identities govern source identity and feature decisions.
2. Approved Layer 2 methodology and MDM specifications govern downstream analytical semantics.
3. This contract governs only the future I/O boundary.
4. Any conflict must fail closed and be referred to the project owner; this contract cannot silently amend an upstream decision.

### 1.2 Design principles

- Exact identity, not filename trust.
- Explicit configuration, not path guessing or current-working-directory dependence.
- Fail closed on ambiguity, mismatch, unsupported filesystem behavior, or incomplete evidence.
- No extraction of source ZIP members to disk.
- No overwrite by default.
- Auditable metadata without recording source contents or secrets.
- Standard library only for the future implementation.

---

## 2. Minimal API surface

The future module is limited to these four public operations:

```python
resolve_configured_path(...)
verify_file_identity(...)
read_verified_zip_member(...)
safe_write_output(...)
```

It may define the following immutable data records and exception types. No additional public helper is permitted without a documented contract amendment.

### 2.1 ExpectedArtifactSpec

A single generic specification is used for both the raw PHMSA archive and validated Layer 1 v4.9 artifacts/members.

Required fields:

- `artifact_name: str`
- `expected_size_bytes: int`
- `expected_sha256: str`
- `expected_kind: Literal["file", "zip"]`

Optional ZIP-member fields:

- `member_name: str | None`
- `member_size_bytes: int | None`
- `member_sha256: str | None`
- `max_member_size_bytes: int = 64 * 1024 * 1024`
- `max_compression_ratio: float = 25.0`

Validation rules:

- SHA-256 values must be exactly 64 hexadecimal characters and normalized to lowercase.
- Sizes must be positive integers; booleans are not accepted as integers.
- A member name, size, and digest are an all-or-none tuple for a member-read specification.
- A ZIP member name is an exact archive member path, not a basename, glob, suffix, or inferred value.
- `max_member_size_bytes` and `max_compression_ratio` must be positive finite values.
- The configured member-size expectation is the primary exact bound; the 64 MiB ceiling is an additional defensive maximum, not permission to accept a larger-than-expected member.
- `max_compression_ratio` is calculated as uncompressed member size divided by the member's ZIP `compress_size`, not by total archive size. A zero compressed size with non-zero uncompressed size is rejected.

### 2.2 IOAuditRecord

Each successful or failed operation returns or records a structured audit entry containing, at minimum:

- operation name;
- artifact name;
- configured path and resolved path, where applicable;
- exact member name, where applicable;
- observed byte size and SHA-256, where applicable;
- result status;
- UTC timestamp;
- concise non-sensitive diagnostic details.

Do not log source contents, credentials, environment secrets, or full exception tracebacks into ordinary audit records. Failed operations must retain enough metadata to diagnose the failure without weakening the fail-closed behavior.

### 2.3 Exception hierarchy

The implementation must expose explicit, stable error classes:

- `IOGuardError`
- `ConfigurationError`
- `PathResolutionError`
- `SymlinkPolicyError`
- `FileTypeError`
- `FileSizeMismatchError`
- `DigestMismatchError`
- `ArchiveValidationError`
- `MemberValidationError`
- `ProtectedPathError`
- `OutputExistsError`
- `AtomicWriteError`

Errors must not be silently converted to warnings, empty data, fallback paths, or success-shaped return values.

---

## 3. Configuration and path resolution

### 3.1 Configuration sources

Path configuration must be explicit and external to the Git repository. The approved resolution order is:

1. explicitly supplied function argument;
2. explicitly named environment variable;
3. explicitly configured local JSON configuration file outside the repository.

No implicit current-working-directory fallback, filename search, Downloads-directory guessing, or silent default path is allowed.

Missing, malformed, contradictory, or inaccessible configuration raises `ConfigurationError` or `PathResolutionError`.

### 3.2 Repository boundary

The repository root must be explicitly identified by configuration or a trusted caller. Path resolution must not infer the repository root from an arbitrary current working directory.

A path resolving into the Git repository is subject to the stricter in-repository symlink policy below. External source locations must not be silently copied into protected repository locations.

### 3.3 Symlink policy

**Inside the Git repository:** reject traversal through any symbolic-link component, including broken symlinks. Inspect each existing path component with `lstat`; do not rely only on a final `resolve()` result. A broken symlink is a policy failure, not a missing-file fallback.

**Outside the Git repository:** OS-managed path mappings may be traversed only when explicitly configured. The final resolved target must be a readable regular file with the exact expected size and SHA-256. Reject a final target that resolves back into the repository.

A symlink policy failure must never trigger a search for another copy of the artifact.

### 3.4 File type and readability

The resolved target must be a regular file. Reject directories, devices, FIFOs, sockets, and other non-regular objects. Open read-only and fail closed on permission or I/O errors.

---

## 4. File identity verification

`verify_file_identity(...)` must:

1. open the resolved file read-only;
2. use `fstat` on the opened descriptor to confirm a regular file and capture its identity metadata;
3. compare exact observed size with `expected_size_bytes`;
4. stream SHA-256 in bounded chunks (never load an unbounded file wholly into memory);
5. compare the computed digest with `expected_sha256`;
6. detect observable changes during verification and fail closed;
7. return an `IOAuditRecord` only for the verified object.

A pathname check followed by a separate unbound reopen is not an acceptable identity-verification pattern. The descriptor used for hashing is the descriptor whose file identity is being verified.

---

## 5. ZIP archive and member contract

### 5.1 Archive identity first

Before reading a member, verify the ZIP archive itself against its `ExpectedArtifactSpec`: regular-file status, exact archive size, and exact SHA-256.

### 5.2 Exact member selection

- Require one exact `member_name`.
- Reject absent members, duplicate entries with the same exact name, directory entries, encrypted members, and entries identified as symlinks or non-regular objects.
- Never select the first matching basename or use wildcard/substring matching.
- The exact member path must come from an authoritative source record or explicit caller configuration.

### 5.3 Size and compression-ratio guards

Before reading member bytes:

- compare `ZipInfo.file_size` with the exact expected `member_size_bytes`;
- reject a member larger than `max_member_size_bytes` (default 64 MiB);
- compute the ratio using `ZipInfo.file_size / ZipInfo.compress_size`;
- reject ratios greater than 25.0 by default;
- reject malformed or internally inconsistent metadata.

The exact expected member size remains the strictest bound whenever it is lower than the configured maximum.

The defaults 64 MiB and 25.0 are defensive contract limits, not empirical claims that the source members have those compression ratios. Previously reported divisions of member size by whole-archive size are not ZIP member compression ratios. Actual ratios, if reported in a future audit, must be calculated from the corresponding `ZipInfo` values.

### 5.4 In-memory read only

Read the exact member into memory in bounded chunks, enforcing the configured maximum while reading. Verify the final byte count and member SHA-256 against the specification. ZIP CRC validation must complete successfully.

No temporary TXT/CSV extraction, intermediate member file, or source-member copy to disk is permitted.

---

## 6. Same-open-file-object ZIP verification

The future implementation must avoid a pathname reopen between archive verification and ZIP parsing.

Required pattern:

1. open the archive once as a binary file object `fp`;
2. use `fstat(fp.fileno())` and compute the archive SHA-256 from that same open descriptor;
3. after successful identity checks, call `fp.seek(0)`;
4. pass that same file object to `zipfile.ZipFile(fp, mode="r")`;
5. read and verify the exact member;
6. close the ZIP wrapper and the original file object deterministically.

This prevents a pathname substitution between the identity check and ZIP open. It does **not**, by itself, prevent another process with write access from modifying the same underlying file in place while it is open. The implementation must therefore re-check observable descriptor metadata after member reading and fail if it changed; the source directory must be treated as non-writable during the operation. Where the platform cannot provide the required stable-read assumptions, the operation must fail closed rather than claim race-free verification.

### 6.1 Path resolver return-value alignment

`resolve_configured_path(...)` returns `tuple[Path, IOAuditRecord]`: the resolved `Path` is paired with the structured audit record generated by successful path resolution. This is the required implementation interface and aligns path resolution with the audit behavior of `read_verified_zip_member(...)`.

---

## 7. Output publication contract

### 7.1 Minimal signature

The future API must include an explicit output boundary:

```python
safe_write_output(
    destination_path: Path,
    data: bytes,
    *,
    allowed_output_root: Path,
    allow_overwrite: bool = False,
    repository_root: Path,
) -> IOAuditRecord
```

The `allowed_output_root` argument is mandatory. A destination must resolve strictly beneath this root; equality with the root itself is not a valid file destination.

### 7.2 Protected paths

Regardless of the supplied output root, writes into or beneath these repository paths are prohibited:

- `01_Raw_Data/`
- `02_Batch_Inputs/`
- `05_Scripts/`
- `docs/`

The future implementation must also reject writes to raw-source locations, Layer 1 artifacts, manifests, symlinks, and protected branches as governed by the repository's existing policies. The output-root check is not a way to override these protections.

### 7.3 No overwrite by default

- `allow_overwrite=False` is mandatory as the default.
- An existing destination raises `OutputExistsError`.
- No `exists()`-then-write sequence is an acceptable no-overwrite guarantee.
- No silent rename, suffix addition, truncation, or replacement is permitted.
- Any future overwrite capability requires a separate, explicit owner authorization and a separately reviewed contract.

### 7.4 Atomic no-replace creation and publication

For `allow_overwrite=False`, `safe_write_output` supports a two-tier POSIX no-overwrite strategy and records the strategy actually used in `IOAuditRecord.details["publication_method"]`.

1. **Primary strategy (`hard_link_no_replace` — atomic publication):** When `os.link` is available and supported by the target filesystem:
   - Require the destination parent directory to exist.
   - Create a temporary file in the same directory, write all bytes, flush, and `fsync`.
   - Compute exact byte size and SHA-256.
   - Publish with `os.link(temp_path, destination)`; an existing destination raises `OutputExistsError` and must never trigger fallback.
   - Remove the temporary name after successful publication and `fsync` the parent directory where supported.
2. **Secondary strategy (`posix_exclusive_create` — atomic no-overwrite creation):** Used only when `os.link` is absent or raises a positively identified unsupported-operation error (`ENOTSUP` / `EOPNOTSUPP`):
   - Verify that `os.O_WRONLY`, `os.O_CREAT`, `os.O_EXCL`, and `os.O_NOFOLLOW` are available and effective. If any required flag is missing or unsupported, raise `AtomicWriteError`; never leak `AttributeError`.
   - Open the destination with `os.open(destination, O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW, 0o600)`. An existing destination raises `OutputExistsError`.
   - Keep the descriptor open throughout writing; compute byte size and SHA-256, then `fsync` before closing. `fsync` the parent directory where supported.
   - If writing or syncing fails after creation, unlink only if `os.lstat(destination)` and `os.fstat(fd)` identify the same object by `(st_dev, st_ino)`. Never unlink a path that has been replaced. Preserve cleanup failures in the resulting `AtomicWriteError` context.
3. **EPERM handling:** `EPERM` is not, by itself, proof that hard links are unsupported. Do not automatically fall back on `EPERM`; raise `AtomicWriteError` unless the implementation can positively establish that the specific error represents an unsupported hard-link operation.
4. **Fail-closed boundary:** If neither strategy is supported, raise `AtomicWriteError`. Never use an `exists()`-then-write sequence or an overwrite-prone rename.
5. **Runtime storage constraint:** Layer 2 output directories must reside on a local POSIX-capable filesystem (for example, Termux internal storage under `$HOME` or a Linux runner), not Android shared storage such as `/sdcard` or FUSE-backed `~/storage/...`.

### 7.5 Output audit record

On successful publication, return an `IOAuditRecord` containing the final resolved path, exact byte size, SHA-256, operation, and timestamp. The record must identify the actual published object, not merely the temporary file.

---

## 8. Required source identity references

This section records identities already present in project audit evidence. It does not claim that the connector independently re-read the owner's local files.

### 8.1 Raw PHMSA source archive

| Item | Recorded value |
|---|---|
| Archive | `incident_gas_transmission_gathering_jan2010_present.zip` |
| Archive size | 2,304,737 bytes |
| Archive SHA-256 | `68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782` |
| TXT member size | 6,954,199 bytes |
| TXT member SHA-256 | `3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05` |
| Exact TXT member name | Not established by the referenced ENV-01 evidence; must be supplied from an authoritative archive/manifest record before a member-read call |

The ENV-01 evidence reports the archive and member sizes/digests, but does not state the exact TXT member path. Do not infer it from the archive filename.

### 8.2 Layer 1 v4.9 validated output

| Item | Recorded value |
|---|---|
| Workflow run | `45978643082` |
| Artifact ID | `15187903466` |
| Artifact ZIP size | 54,401 bytes |
| Artifact ZIP SHA-256 | `7c1984257f136f84bf641c772f6352703dd603d8c49822ca957eef5b7370a236` |
| Matrix member | `layer1_unified_feature_matrix_621.csv` |
| Matrix size | 109,687 bytes |
| Matrix SHA-256 | `f8f546acd5166d678c8ba7a66f2de2fada6ebca1aa50d04f553d935fcd0a3b68` |
| Manifest SHA-256 | `b857dae5b2e7e0cb57e6c9c43c8f360b03b44e0fcb5193664741f6bcae2dab97` |

The exact matrix member path inside the artifact ZIP must be taken from its authoritative manifest/artifact record before a member-read call; do not infer a directory prefix.

---

## 9. Acceptance test matrix (T01–T30)

The future implementation must pass all tests before it can be considered implementation-complete. Tests must use isolated synthetic fixtures and must not require reading, extracting, or modifying the actual PHMSA source archive or immutable Layer 1 artifacts.

| Test | Required behavior |
|---|---|
| T01 | Valid explicit configuration resolves to the configured path |
| T02 | Missing configuration fails; no CWD fallback |
| T03 | Malformed configuration fails with a typed error |
| T04 | Contradictory configuration sources fail or follow the documented precedence deterministically |
| T05 | Repository-root regular file resolves under the in-repository policy |
| T06 | In-repository symlink traversal is rejected |
| T07 | Broken in-repository symlink is rejected distinctly from an absent path |
| T08 | External configured OS-managed symlink resolves only to a readable regular file |
| T09 | External symlink resolving back into the repository is rejected |
| T10 | Directory/device/FIFO/socket target is rejected |
| T11 | Exact expected file size passes |
| T12 | File-size mismatch fails |
| T13 | Exact SHA-256 passes |
| T14 | Digest mismatch fails |
| T15 | Read/permission failure is typed and fail-closed |
| T16 | File mutation detectable during verification fails |
| T17 | Exact ZIP archive identity passes |
| T18 | ZIP archive size or digest mismatch fails before member access |
| T19 | Exact member path is selected; basename-only selection is rejected |
| T20 | Missing or duplicate exact member names fail |
| T21 | Directory, encrypted, symlink, or non-regular member fails |
| T22 | Member expected-size mismatch fails before reading payload |
| T23 | Member above 64 MiB default cap fails |
| T24 | Member compression ratio above 25.0 fails using ZipInfo member sizes |
| T25 | Member CRC or SHA-256 mismatch fails |
| T26 | Successful member read returns bytes in memory and creates no extracted file |
| T27 | Destination outside `allowed_output_root` fails |
| T28 | Protected repository output path fails |
| T29 | Existing destination is never overwritten under both strategies; concurrent creation races are safe |
| T30 | Both publication strategies are exercised; missing/unsupported required flags fail closed and EPERM does not trigger unverified fallback |

Test results must be recorded with environment, Python version, filesystem type where available, and test fixture identities. Passing synthetic tests does not establish G01 passage or authorize analytical execution.

---

## 10. Audit, provenance, and reproducibility

Every future operation must produce a machine-readable audit record suitable for inclusion in the Layer 2 execution manifest. At minimum, the manifest must link:

- the exact `ExpectedArtifactSpec` values used;
- configured and resolved paths;
- observed sizes and SHA-256 digests;
- exact ZIP member path and member digest, when applicable;
- operation status and typed failure, if any;
- Python/runtime and platform metadata;
- output path, size, and digest for successful writes.

Audit records must be append-only within the execution record. They must not be used to rewrite historical Layer 1 manifests or source artifacts.

---

## 11. Implementation constraints and non-goals

- Standard library only; no third-party dependency is required for this I/O boundary.
- No extraction of raw ZIP members to disk.
- No path guessing, CWD dependence, silent fallback, or source substitution.
- No schema parsing, CSV semantic validation, target mapping, feature selection, or ML logic.
- No source archive, Batch ZIP, Layer 1 output, manifest, symlink, or protected branch modification.
- No implicit network access or remote download behavior.
- No overwrite unless separately authorized.
- No weakening of protections to accommodate an unsupported filesystem.

---

## 12. Governance status and authorization

**Contract status:** OWNER-APPROVED v1.1 AMENDMENT — LIMITED IMPLEMENTATION AND SYNTHETIC-TEST AUTHORIZATION.

- Layer 1 v4.9: LOCKED.
- Primary Set A v1.0: OWNER-APPROVED / LOCKED (33 fields), subject to its recorded field-specific conditions.
- Conditional Set A: eight E7/E8 child fields and two parent fields remain conditional and outside the 33-field baseline.
- G01 Overall: UNRESOLVED.
- G01-D: FAIL — INSPECTED SCRIPTS.
- G04 Overall: UNRESOLVED.
- MDM design: DESIGN APPROVED — SPEC COMPLETE.
- `io_guard.py` implementation: OWNER-AUTHORIZED ONLY FOR THE BOUNDED v1.1 IO Guard scope.
- MDM materialization and preprocessing: NOT AUTHORIZED.
- CV, model fitting, probability calibration, conformal fitting, SHAP, and training: NOT AUTHORIZED.
- Training: STOPPED.
- Empirical validation: PENDING.

This contract authorizes only the bounded IO Guard implementation and synthetic T01–T30 tests. It does not authorize tests against project source artifacts or any analytical operation. Approval does not pass G01 or G04 and does not change `main`.


## 14. Security and implementation limitations

- **Visibility semantics of `posix_exclusive_create`:** `hard_link_no_replace` provides atomic publication of a complete file. `posix_exclusive_create` (`O_CREAT | O_EXCL | O_NOFOLLOW`) guarantees atomic no-overwrite creation and excludes competing writers from creating the same path, but it does **not** provide all-or-nothing visibility to concurrent readers while bytes are being written. Callers requiring strict reader isolation must not read the destination concurrently with an in-progress write.
- The actual strategy is recorded as `hard_link_no_replace` or `posix_exclusive_create` in the successful output audit record. Failed attempts must not be represented as successful publication.
- Cleanup after a failed exclusive-create write is permitted only after matching the still-open descriptor identity with the destination's `lstat` identity using `(st_dev, st_ino)`. If identity cannot be established, the destination must not be unlinked; cleanup failure must be retained in the typed error context.
- `EPERM` alone is not an unsupported-operation signal and must not silently activate the secondary strategy.
