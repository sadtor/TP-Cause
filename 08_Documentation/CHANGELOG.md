# TP-Cause Layer 1 — Audit & Versioning Changelog

- **v4.3 -> v4.4:** Separated `dependency_parent_active`/`all` and `structural_gate_active`/`all`; added 3-way conflict states (`RESOLVED`, `DEFERRED_NEEDS_FURTHER_EVIDENCE`, `UNRESOLVED_NO_DECISION`); added Part F numeric anomaly resolution engine; renamed `line_number` to `record_number`; replaced mid-loop `raise` on unregistered operator with `blocking_errors` logging.
- **v4.4 -> v4.5:** Fixed `Unmatched18` `REQUIRED_AND_ALLOWED_SCHEMA` allowlist to accept `n_present`, `values`, and `report_type_counts`. Full 2,071-record run succeeded (`technical_validation_passed=True`, 621 columns, 0 row-length anomalies, 71 Gate anomalies).
- **Addendum v1 -> v2 -> v2.1 -> v2.2 -> v2.3 -> v2.4:**
  - `v2`: Added `form_part`, `temporal_class`, `era_shift_flag`, `decision_status` for all 75 D-F fields.
  - `v2.1`: Moved 5 Part A fields (`UPSTREAM/DOWNSTREAM_VALVE_TYPE_IND`, `ACCIDENT_IDENTIFIER`, `ACCIDENT_DETAILS`, `OPERATOR_TYPE`) from Part E to Part A per PHMSA F 7100.2 Rev 9/2023; updated 3 detection fields to `at-event`.
  - `v2.2`: Moved `ACCIDENT_IDENTIFIER` and `OPERATOR_TYPE` to `SET_B_EXPLORATORY` (`audited_exploratory`).
  - `v2.3`: Updated 3 Group-2 E6-E8 fields to `conditional_gate_reviewed_impl_constraints` and removed unproven gate claim on the 2 valve fields after 2,071-record empirical audit (`audit_valve_type_gates_2071.py`).
  - `v2.4`: Replaced `pre-event_response_gated` with `temporally_unresolved` on `UPSTREAM_VALVE_TYPE_IND` and `DOWNSTREAM_VALVE_TYPE_IND` (all 75 rows strictly within 4-value Addendum temporal vocabulary).
- **Gate Resolutions (`v2_reviewed`):** All 71 Gate anomalies (38 unique reports across 6 groups) reviewed raw-preserving (`52 REVIEWED_DOCUMENTED_KEEP_RAW`, `19 REVIEWED_EXCLUDE_FEATURE_KEEP_RAW`) and passed `v4.5` validator.
- **v4.5 -> v4.6 (Patched):** Added dynamic `execution_status` and `lock_stage_status`, source-scoped `temporal_class` vocabulary contracts, 3-way `(temporal_class, set_assignment, decision_status)` validator, 34 unit tests (`34/34 PASS`), full input/script/output SHA-256 logging in `manifest.json`, and fixed Stage 2 guard so profile-only sources (`Unmatched18`, `DF_profile_parts`) skip triple validation.
