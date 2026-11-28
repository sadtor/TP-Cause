# MDM Builder v1 — Authorization and Source-Profile Record

**Status:** LIMITED IMPLEMENTATION AND SYNTHETIC TESTING AUTHORIZED; REAL-DATA MATERIALIZATION NOT AUTHORIZED  
**Branch:** `feat/layer2-mdm-builder-v1`  
**Exact base commit:** `70acabb49f3fdc48a020df9391e1f4c8c8d72764`  
**Owner authorization:** Direct instruction in the TP-Cause project conversation, 2026-11-28.

## 1. Authorized scope

The Owner authorized implementation of `src/tp_cause/mdm_builder.py`, an isolated synthetic test suite `tests/test_mdm_builder.py`, and the minimum version-controlled target-map artifact required by the approved MDM design. Work is limited to synthetic fixtures. A branch-scoped, sparse-checkout CI workflow may be used solely to execute that synthetic test suite.

`main` must remain at `534177f7f52895523743399eea30b40f403ad426`; no merge or pull request is authorized. The raw PHMSA archive and locked Layer 1 v4.9 artifacts must not be accessed or materialized. Real MDM materialization, preprocessing, CV, calibration, conformal fitting, SHAP, model fitting, and Training remain **NOT AUTHORIZED / STOPPED**. G01 Overall and G04 Overall remain **UNRESOLVED**.

## 2. PHMSA ZIP member-name evidence

The Owner supplied the read-only Termux output of:

```sh
python3 -m zipfile -l /sdcard/Download/incident_gas_transmission_gathering_jan2010_present.zip
```

That listing directly showed the root-level member name:

`incident_gas_transmission_gathering_jan2010_present.txt`

and uncompressed member size:

`6,954,199` bytes.

This command is evidence only for the listed member path and uncompressed size. It did not calculate or independently verify the ZIP archive byte size, archive SHA-256, or member SHA-256.

## 3. Source identity profile and evidence attribution

The following profile values are retained from their prior source-identity evidence records supplied in the project history; they are **not** attributed to the read-only ZIP listing above:

| Property | Recorded value | Evidence attribution |
|---|---:|---|
| Artifact name | `phmsa_raw_gtgg_2010_present` | Prior source-identity record |
| Kind | `zip` | Prior source-identity record |
| Archive size | `2,304,737` bytes | Prior source-identity record |
| Archive SHA-256 | `68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782` | Prior source-identity record |
| Exact member name | `incident_gas_transmission_gathering_jan2010_present.txt` | Owner-supplied read-only Termux ZIP listing |
| Member size | `6,954,199` bytes | Owner-supplied read-only Termux ZIP listing |
| Member SHA-256 | `3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05` | Prior source-identity record |

The archive and member digests remain unverified by the current read-only listing. Any later real-data invocation must verify the archive and member identity through IO Guard v1.1 before parsing. This record does not authorize that invocation.

## 4. Design and implementation constraints

- The ordered 33-field Primary Set A is taken verbatim from `docs/layer2/MDM_DESIGN_SPEC_v1_0.md` and the owner lock record.
- The eight E7/E8 child fields and two parent fields remain Conditional Set A and are excluded from the primary baseline.
- The four row-level Primary Set A states are `OBSERVED_VALID`, `STRUCTURAL_NOT_APPLICABLE`, `ELIGIBLE_BUT_BLANK`, and `INVALID_OR_OUT_OF_DOMAIN`. `GATE_UNKNOWN_PARENT` is reserved for conditional child-gate handling and is not emitted for Primary Set A; `NOT_IN_SOURCE_SCHEMA` is a schema failure, not a row-level state.
- Primary Set A has no approved field-specific structural-N/A rules in v1.0; the builder therefore rejects any attempted Primary Set A structural-N/A override. Blank eligible values remain `ELIGIBLE_BUT_BLANK`.
- A nonblank Primary Set A value cannot be labelled `OBSERVED_VALID` without an explicit field-specific validator. Missing validators fail closed; synthetic tests supply fixture-only validators and do not establish production domain rules.
- The exact eight-class `CAUSE` mapping is version-controlled in `config/class_index_map.json`; this is the single mapping artifact. The builder validates its canonical semantic SHA-256 as `ddd96267b8f6b61189650ea79bca6355bc0d5721736dcee624a0e071ed1f7411` rather than maintaining a second class-order constant.
- Temporal partitions follow the approved `IYEAR` year ranges.
- All source archive reads and output writes must use IO Guard v1.1. The synthetic ZIP integration test exercises `read_verified_zip_member` and verifies that the manifest preserves its observed member digest, size, status, and verification timestamp; the output test exercises `safe_write_output`. Output roots must be pre-existing local POSIX directories outside the repository. The builder must not create output directories or write repository-internal outputs.
- No learned preprocessing, category encoding/fitting, imputation, model fitting, or analytical execution is part of the builder.

## 5. Synthetic-test boundary

Only synthetic in-memory rows, temporary output directories, and synthetic ZIPs may be used. Synthetic tests must not open the PHMSA archive, access Layer 1 artifacts, or infer real-data quality/counts. Passing synthetic tests does not establish G01/G04 passage or authorize real-data materialization.

## 6. Review handoff

After implementation and synthetic test execution, report exact branch/commit identities, changed-file inventory, test command and output, and source files for independent Reviewer #2 source-level review. Reviewer #2 review and a further explicit Owner decision are prerequisites before any separate real-data materialization authorization.
