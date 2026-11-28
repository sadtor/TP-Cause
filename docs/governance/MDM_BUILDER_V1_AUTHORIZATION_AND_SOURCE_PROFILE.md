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


## 7. Reviewer #2 remediation — synthetic-only bounded patch (2026-11-28)

**Owner authorization:** The Owner directly authorized one bounded remediation pass on the existing `feat/layer2-mdm-builder-v1` branch after receipt of Reviewer #2's source-level verdict. Authorization is limited to code, synthetic tests, branch-scoped synthetic CI, and governance documentation. It does not expand into raw PHMSA or Layer 1 artifact access, real-data materialization, or downstream ML execution.

**Reviewer #2 disposition:** `PASS (SYNTHETIC BUILDER PHASE) — BLOCKED FOR REAL-DATA MATERIALIZATION`. The remediation addresses the three blocking findings and the two minor implementation notes without changing the locked Primary Set A membership or methodology.

**Parsing contract:** `build_from_archive` now accepts explicit `delimiter` and `encoding` arguments. The strict production profile is locked to tab (`\\t`) and `cp1252`, with CSV quoting disabled (`QUOTE_NONE`), matching the version-controlled Layer 1 v4.9 raw parser in `05_Scripts/reconcile_layer1_unified_v4_9.py`. Strict mode rejects alternate delimiter/encoding values before archive I/O. Synthetic ZIP regression coverage uses a tab-delimited member containing a Windows-1252 non-ASCII character. This is source-code contract review only; the raw PHMSA archive and Layer 1 output artifacts were not accessed.

**Strict validators:** Before row iteration, strict mode now requires callable validators for every one of the 33 locked Primary Set A fields. The synthetic regression test deliberately makes one field entirely blank and omits its validator; strict mode must still reject the build before scanning rows. This check verifies validator registration only. Production field-domain validators remain unapproved and must be specified from the authoritative PHMSA F7100.2 schema / approved Layer 1 evidence before any real-data materialization.

**Temporal count reconciliation:** Strict mode now checks all five partitions against the owner-accepted G04 audit: Train 985; Validation 377; Test_1 247; Test_2 374; Partial_2026 88. The Test_1 and Test_2 counts are taken directly from `docs/audits/G04_TEMPORAL_DESCRIPTIVE_REAUDIT.md`; they are not inferred by subtraction. Synthetic negative tests independently alter each expected Test partition count and require rejection.

**Manifest traceability:** `mdm_schema_manifest.json` now records:
- `conditional_set_a_gate_policy_version` = `LAYER1_V4_9_E7_E8_CANDIDATE_RELATIONSHIPS_ONLY`;
- the E7/E8 candidate parent-child relationships and explicit status `CANDIDATE_RELATIONSHIPS_ONLY_NOT_EXECUTABLE`;
- Layer 1 v4.9 lock branch, lock commit/tag, primary validation run/artifact IDs and digests, follow-up run/artifact IDs and digests, and matrix digest;
- the parser profile and its source.

The manifest explicitly states that candidate relationships do not certify executable gate definitions, normalized parent values, or anomaly resolutions. Conditional Set A remains excluded from the Primary Set A build. These provenance values are copied from the version-controlled identity audit; this remediation did not independently retrieve or re-hash Layer 1 artifacts. Runtime raw archive/member identity remains a separate IO Guard verification.

**Minor corrections:** Non-empty `structural_na_by_key` overrides are rejected before consuming the row iterable; external output paths are joined with `pathlib.Path`. Empty structural override keys are still checked against observed report keys after row processing.

**Missingness serialization:** `None` and empty strings may serialize to the same empty CSV cell because the delimited source format has no distinct native null token. The explicit `MISSINGNESS_STATE` column preserves `ELIGIBLE_BUT_BLANK`; this does not authorize conversion to `STRUCTURAL_NOT_APPLICABLE` or interpretation of literal strings such as `NA` as blank.

**Synthetic acceptance tests added:** tab-delimited CP1252 ZIP ingestion; manifest parser/provenance fields; strict rejection when one all-blank Primary Set A field lacks a callable validator; independent Test_1 and Test_2 partition-count mismatch rejection; structural-N/A override rejection before row iteration; and strict parser-profile override rejection. Tests remain synthetic-only.

**Continuing gate:** Synthetic passage does not establish that production validators are correct, nor does it authorize real-data MDM materialization. All real-data and downstream ML restrictions in Sections 1 and 5 remain in force. `main` remains unchanged; no merge or PR merge is authorized.

## 8. Remediation synthetic CI result (2026-11-28)

**Final scope-restricted Linux synthetic run — PASS:**
- GitHub Actions run: `46180098877`
- Run URL: https://github.com/sadtor/TP-Cause/actions/runs/46180098877
- Branch: `feat/layer2-mdm-builder-v1`
- Tested commit: `c214c58aeba962dcc2757ec354bdbd6cf40257b5`
- Job ID: `141087487899`; job conclusion: `success`
- Runner: Ubuntu `26.04.1`
- Checkout: `filter: blob:none`; sparse paths limited to the canonical class map, IO Guard, MDM Builder, and synthetic test file.
- Command: `python3 -m unittest discover -s tests -p "test_mdm_builder.py" -v`
- Result: all 23 tests marked `ok`; `Ran 23 tests in 0.591s — OK`.

The final run includes the new T17 CP1252/tab-delimited ZIP test, T18 all-33-validator registration test, T19/T20 independent Test_1/Test_2 count-mismatch tests, T21 early structural-N/A rejection test, and T22 strict parser-profile test.

**Earlier failed attempts — retained transparently:** Runs `46179925930`, `46179967618`, `46179984452`, and `46180095334` failed during integration. Retrieved logs identified implementation/test-fixture defects: the missing `pathlib.Path` import after switching to path joining; incorrect double-escaped tab/newline literals in the synthetic TSV fixture; and an explicit `unittest.mock` import requirement. These were corrected in subsequent branch commits. The final successful run above is the acceptance evidence; the failed attempts are not reclassified as passes.

**Termux status:** No post-remediation Termux execution result has yet been supplied by the Owner. The earlier 18/18 Termux result applies to the pre-remediation implementation only.

**Interpretation:** This closes the authorized Linux synthetic regression gate for the current source/test commit. It is not production-domain validation and does not authorize real-data use.

**Remaining separate prerequisite:** Production validators for all 33 Primary Set A fields must be specified and evidenced against the authoritative PHMSA F7100.2 schema and approved Layer 1 material. Registration of fixture/caller-supplied callables is not proof of correct field-domain semantics.

**Governance boundary — unchanged:** No raw PHMSA archive or Layer 1 output artifact was accessed; `main` remains unchanged; no merge or PR merge occurred; real-data MDM materialization and all downstream ML steps remain `NOT AUTHORIZED / STOPPED`; G01 Overall and G04 Overall remain `UNRESOLVED`.


## 9. Final manifest provenance extension and CI confirmation (2026-11-28)

A final traceability refinement separates the **locked expected source profile** from runtime verification:
- `locked_source_parsing_profile` records the required Layer 1 v4.9 parser settings without implying that an in-memory `build_from_rows` call actually parsed a file.
- `phmsa_source_profile` records the expected PHMSA archive/member identity and evidence-attribution notes, with status `EXPECTED_SOURCE_IDENTITY_PROFILE_NOT_RUNTIME_VERIFIED_BY_THIS_BUILD`.
- For `build_from_archive`, the runtime `source_identity.parsing_profile` records the actual delimiter/encoding passed to the parser, and IO Guard's verification audit remains separately recorded.

This refinement avoids presenting a synthetic fixture identity as though it were a runtime-verified PHMSA archive. The expected PHMSA digest values retain their prior evidence attribution; this patch did not re-hash them.

**Final post-refinement CI — PASS:**
- Run `46180265251`: https://github.com/sadtor/TP-Cause/actions/runs/46180265251
- Tested commit `0e378f7e0e5a9265d578b282096dccb6bbf1f99e`; job `141088002354`; Ubuntu `26.04.1`.
- Sparse checkout remained limited to the four synthetic-test dependencies with `filter: blob:none`.
- Command: `python3 -m unittest discover -s tests -p "test_mdm_builder.py" -v`.
- All 23 tests passed: `Ran 23 tests in 0.369s — OK`; run and job conclusions `success`.

The immediately preceding run `46180254477` failed because the test still asserted the old manifest key name after the deliberate rename to `locked_source_parsing_profile`. The test assertion was updated; the final run above validates the source and tests together.

No post-remediation Termux result has been supplied. All non-authorization restrictions remain unchanged.
