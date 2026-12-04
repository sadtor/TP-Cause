"""Synthetic-first Model Design Matrix builder for TP-Cause Layer 2.

This module performs deterministic schema/row/target/missingness bookkeeping only.
It does not fit preprocessing, encoders, estimators, calibrators, or conformal scores.
All filesystem reads/writes are delegated to IO Guard v1.1.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
from types import MappingProxyType
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, Mapping, Sequence

from . import io_guard
from .gate_policy import (GATE_PARENT_FIELDS, MDM_V1_1_STATES,
                          classify_blank_target_state, collect_parent_anomalies)


PRIMARY_SET_A = (
    "COMMODITY_RELEASED_TYPE",
    "ON_OFF_SHORE",
    "ONSHORE_STATE_ABBREVIATION",
    "FEDERAL",
    "LOCATION_TYPE",
    "CROSSING",
    "BRIDGE_CROSSING_IND",
    "BRIDGE_TYPE",
    "RAILROAD_CROSSING_IND",
    "RAILROAD_TYPE",
    "ROAD_CROSSING_IND",
    "ROAD_TYPE",
    "WATER_CROSSING_IND",
    "WATER_TYPE",
    "WATER_DEPTH",
    "WATER_SUBTYPE",
    "CROSSING_100_FEET",
    "OFF_WATER_DEPTH",
    "OFF_ACCIDENT_ORIGIN",
    "OFFSHORE_STATE_ABBREVIATION",
    "OFFSHORE_COUNTY_NAME",
    "OCS_TYPE",
    "OFF_AREA_ACCIDENT_TYPE",
    "PIPE_FACILITY_TYPE",
    "SYSTEM_PART_INVOLVED",
    "CLASS_LOCATION_TYPE",
    "COULD_BE_HCA",
    "DETERMINATION_METHOD",
    "PIR_RADIUS",
    "MOP_PSIG",
    "PRESSURE_RESTRICTION_IND",
    "PIPELINE_FUNCTION",
    "SCADA_IN_PLACE_IND",
)

E7_CHILDREN = (
    "DIAMETER_CHANGE_IND",
    "UNSUITABLE_MAINLINE_IND",
    "TIGHT_MITERED_IND",
    "OTHER_RESTRICTIONS_IND",
    "OTHER_INSPECTION_IND",
)
E8_CHILDREN = ("LOW_OP_PRESSURE_IND", "LOW_FLOW_IND", "OTHER_COMPLICATIONS_IND")
CONDITIONAL_PARENTS = ("INTERNAL_INSPECTION_IND", "OPERATION_COMPLICATIONS_IND")
CONDITIONAL_SET_A = E7_CHILDREN + E8_CHILDREN + CONDITIONAL_PARENTS

MISSINGNESS_STATES = (
    "OBSERVED_VALID",
    "STRUCTURAL_NOT_APPLICABLE",
    "ELIGIBLE_BUT_BLANK",
    "INVALID_OR_OUT_OF_DOMAIN",
)

PHMSA_SOURCE_PROFILE = {
    "artifact_name": "phmsa_raw_gtgg_2010_present",
    "expected_size_bytes": 2304737,
    "expected_sha256": "68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782",
    "member_name": "incident_gas_transmission_gathering_jan2010_present.txt",
    "member_size_bytes": 6954199,
    "member_sha256": "3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05",
    "archive_digest_evidence": "prior source-identity record; not the read-only ZIP listing",
    "member_digest_evidence": "prior source-identity record; not the read-only ZIP listing",
    "member_name_and_size_evidence": "Owner-supplied read-only Termux zipfile -l output, 2026-11-28",
}

EXPECTED_PARTITION_COUNTS = {
    "Train": 985,
    "Validation": 377,
    "Test_1": 247,
    "Test_2": 374,
    "Partial_2026": 88,
}

# Locked Layer 1 v4.9 parser contract: cp1252 decoding and raw tab-separated
# fields with quoting disabled. Source: 05_Scripts/reconcile_layer1_unified_v4_9.py.
SOURCE_PARSE_PROFILE = {
    "delimiter": "\t",
    "encoding": "cp1252",
    "quoting": "QUOTE_NONE",
    "source": "Layer 1 v4.9 raw-source parser",
}

# Provenance is static schema lineage; runtime archive verification remains separate.
LAYER1_V49_PROVENANCE = {
    "lock_branch": "feature/layer1-v4.9",
    "lock_commit": "fa77d4241a8beed51adc2fe28608af1f7bcebe8f",
    "lock_tag": "layer1-v4.9-locked",
    "primary_validation": {
        "run_id": "45978643082",
        "artifact_id": "15187903466",
        "artifact_name": "tp-cause-v4-9-full-layer1-validation",
        "run_commit": "4e48074fdd463fb6fe4651eb482049eeb59f6edb",
        "artifact_zip_sha256": "7c1984257f136f84bf641c772f6352703dd603d8c49822ca957eef5b7370a236",
        "manifest_sha256": "b857dae5b2e7e0cb57e6c9c43c8f360b03b44e0fcb5193664741f6bcae2dab97",
        "matrix_file": "layer1_unified_feature_matrix_621.csv",
        "matrix_sha256": "f8f546acd5166d678c8ba7a66f2de2fada6ebca1aa50d04f553d935fcd0a3b68",
    },
    "follow_up_validation": {
        "run_id": "45981924857",
        "artifact_id": "15190106341",
        "run_commit": "c14ee2e3d59fd27ed387d359e932630469b6e8ec",
        "artifact_zip_sha256": "f0967e7862fc5d7b6834b63d99c7e5f117f8faede460d0c6bd6f242c701f7e70",
        "manifest_sha256": "bf16eb732526aacc642e46f053626fabd8465135b52650f31435c61a41237f54",
        "matrix_sha256": "f8f546acd5166d678c8ba7a66f2de2fada6ebca1aa50d04f553d935fcd0a3b68",
    },
}
CONDITIONAL_SET_A_GATE_POLICY_VERSION = "LAYER1_V4_9_E7_E8_CANDIDATE_RELATIONSHIPS_ONLY"

PARTITIONS = {
    "Train": (2010, 2017),
    "Validation": (2018, 2020),
    "Test_1": (2021, 2022),
    "Test_2": (2023, 2025),
    "Partial_2026": (2026, 2026),
}

REQUIRED_METADATA = ("REPORT_NUMBER", "IYEAR", "CAUSE")
FORBIDDEN_EXACT = {
    "CAUSE", "CAUSE_DETAILS", "ROOT_CAUSE_CATEGORY", "ROOT_CAUSE_TYPE",
    "REPORT_NUMBER", "REPORT_TYPE", "REPORT_RECEIVED_DATE",
    "LOCAL_DATETIME", "NARRATIVE",
}


class MDMBuilderError(ValueError):
    """Base class for fail-closed MDM contract violations."""


class SchemaLockError(MDMBuilderError):
    pass


class TargetMappingError(MDMBuilderError):
    pass


class LeakageError(MDMBuilderError):
    pass


class RowIntegrityError(MDMBuilderError):
    pass


class MissingnessError(MDMBuilderError):
    pass


class OutputError(MDMBuilderError):
    pass


@dataclass(frozen=True)
class MDMBuildResult:
    artifacts: Mapping[str, bytes]
    row_count: int
    source_column_count: int
    partition_counts: Mapping[str, int]
    artifact_sha256: Mapping[str, str]
    source_identity: Mapping[str, object]


def _canonical_json(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


CLASS_MAP_CANONICAL_SHA256 = "ddd96267b8f6b61189650ea79bca6355bc0d5721736dcee624a0e071ed1f7411"


def validate_class_index_map(class_map: Mapping[str, object]) -> tuple[dict[str, tuple[str, int]], bytes]:
    """Validate the canonical config/class_index_map.json semantic digest and return its lookup."""

    if not isinstance(class_map, Mapping):
        raise TargetMappingError("class_index_map must be a mapping loaded from the versioned artifact")
    if class_map.get("mapping_version") != "1.0" or class_map.get("target_field") != "CAUSE":
        raise TargetMappingError("unsupported class-map version or target field")
    classes = class_map.get("classes")
    if not isinstance(classes, list) or len(classes) != 8:
        raise TargetMappingError("class map must contain exactly eight classes")
    result: dict[str, tuple[str, int]] = {}
    ids: set[str] = set()
    indices: set[int] = set()
    for item in classes:
        if not isinstance(item, Mapping):
            raise TargetMappingError("each class-map entry must be an object")
        raw, class_id, index = item.get("raw_value"), item.get("id"), item.get("index")
        if not isinstance(raw, str) or not raw or not isinstance(class_id, str) or not class_id:
            raise TargetMappingError("class raw_value and id must be non-empty strings")
        if isinstance(index, bool) or not isinstance(index, int):
            raise TargetMappingError("class index must be an integer")
        if raw in result or class_id in ids or index in indices:
            raise TargetMappingError("duplicate raw value, class id, or class index")
        result[raw] = (class_id, index)
        ids.add(class_id)
        indices.add(index)
    if indices != set(range(8)):
        raise TargetMappingError("class indices must be contiguous 0..7")
    if [item["index"] for item in classes] != list(range(8)):
        raise TargetMappingError("class-map entries must be ordered by fixed index 0..7")
    canonical = _canonical_json(dict(class_map))
    if _sha256(canonical) != CLASS_MAP_CANONICAL_SHA256:
        raise TargetMappingError("class map does not match the canonical version-controlled config/class_index_map.json")
    return result, canonical


def assign_partition(year: object) -> str:
    """Assign the approved temporal partition from IYEAR; unknown years fail closed."""
    try:
        parsed = int(year)
    except (TypeError, ValueError) as exc:
        raise RowIntegrityError(f"IYEAR is not an integer year: {year!r}") from exc
    if isinstance(year, bool) or str(parsed) != str(year).strip():
        raise RowIntegrityError(f"IYEAR is not a canonical integer year: {year!r}")
    for name, (start, end) in PARTITIONS.items():
        if start <= parsed <= end:
            return name
    raise RowIntegrityError(f"IYEAR outside approved temporal partitions: {parsed}")


def classify_missingness(
    value: object,
    *,
    structural_not_applicable: bool = False,
    validator: Callable[[object], bool] | None = None,
) -> str:
    """Four-state primary-feature missingness; structural N/A requires explicit approved evidence."""
    blank = value is None or (isinstance(value, str) and value.strip() == "")
    if structural_not_applicable:
        if not blank:
            raise MissingnessError("a structurally-not-applicable field cannot also contain a value")
        return "STRUCTURAL_NOT_APPLICABLE"
    if blank:
        return "ELIGIBLE_BUT_BLANK"
    if validator is None:
        raise MissingnessError(
            "nonblank values require an explicit field-specific type/domain validator before OBSERVED_VALID"
        )
    try:
        valid = bool(validator(value))
    except Exception as exc:
        raise MissingnessError("field validator raised an exception") from exc
    if not valid:
        return "INVALID_OR_OUT_OF_DOMAIN"
    return "OBSERVED_VALID"


def unseen_categories(
    values: Iterable[object], reference_categories: Iterable[str]
) -> tuple[str, ...]:
    """Report values outside a supplied, preregistered reference vocabulary; never encode or fit."""
    reference = set(reference_categories)
    observed = {value for value in values if isinstance(value, str) and value.strip()}
    return tuple(sorted(observed - reference))


def _csv_bytes(headers: Sequence[str], rows: Iterable[Sequence[object]]) -> bytes:
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(headers)
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def _validate_feature_lock(columns: Sequence[str]) -> None:
    if len(PRIMARY_SET_A) != 33 or len(set(PRIMARY_SET_A)) != 33:
        raise SchemaLockError("internal Primary Set A lock is malformed")
    missing = [field for field in PRIMARY_SET_A if field not in columns]
    if missing:
        raise SchemaLockError("source schema is missing locked Primary Set A fields: " + ", ".join(missing))
    forbidden = []
    for field in PRIMARY_SET_A:
        upper = field.upper()
        if upper in FORBIDDEN_EXACT or upper.startswith(("G", "J", "K", "I")):
            forbidden.append(field)
    if forbidden:
        raise LeakageError("locked Primary Set A contains prohibited target/leakage fields: " + ", ".join(forbidden))
    if any(field in PRIMARY_SET_A for field in CONDITIONAL_SET_A):
        raise LeakageError("conditional E7/E8 fields or parents cannot enter Primary Set A")


PHMSA_HEADER_PHYSICAL_COUNT = 623
PHMSA_HEADER_NAMED_COUNT = 621
PHMSA_HEADER_UNNAMED_COUNT = 2
PHMSA_HEADER_UNNAMED_INDICES = (621, 622)


def _parse_positional_source(text: str) -> tuple[list[str], list[dict[str, str]], dict[str, object]]:
    """Parse the locked PHMSA 623-position header without inventing blank-slot names.

    Header labels are stripped for schema identity only. Cell values are retained
    exactly as emitted by csv.reader with QUOTE_NONE.
    """
    reader = csv.reader(
        io.StringIO(text, newline=""),
        delimiter="\t",
        quoting=csv.QUOTE_NONE,
    )
    try:
        raw_header = next(reader)
    except StopIteration as exc:
        raise SchemaLockError("CSV member has no header") from exc

    if len(raw_header) != PHMSA_HEADER_PHYSICAL_COUNT:
        raise SchemaLockError(
            "strict PHMSA source profile requires exactly 623 physical header positions; "
            f"observed {len(raw_header)}"
        )

    normalized_header = [name.strip() for name in raw_header]
    unnamed_positions = [i for i, name in enumerate(normalized_header) if not name]
    named_positions = [i for i, name in enumerate(normalized_header) if name]
    if len(named_positions) != PHMSA_HEADER_NAMED_COUNT or len(unnamed_positions) != PHMSA_HEADER_UNNAMED_COUNT:
        raise SchemaLockError(
            "strict PHMSA source profile requires 621 nonblank named columns and 2 unnamed positions; "
            f"observed {len(named_positions)} named and {len(unnamed_positions)} unnamed"
        )
    if tuple(unnamed_positions) != PHMSA_HEADER_UNNAMED_INDICES:
        raise SchemaLockError(
            "strict PHMSA source profile requires unnamed header positions at physical indices 621 and 622; "
            f"observed {unnamed_positions}"
        )

    seen: set[str] = set()
    duplicates: list[str] = []
    for name in normalized_header:
        if not name:
            continue
        if name in seen and name not in duplicates:
            duplicates.append(name)
        seen.add(name)
    if duplicates:
        raise SchemaLockError(
            "duplicate nonblank source column names after whitespace stripping: "
            + ", ".join(duplicates)
        )

    required = set(REQUIRED_METADATA) | set(PRIMARY_SET_A)
    missing = sorted(required - seen)
    if missing:
        raise SchemaLockError(
            "source schema is missing required metadata/Primary Set A fields: "
            + ", ".join(missing)
        )

    named_columns = [normalized_header[i] for i in named_positions]
    rows: list[dict[str, str]] = []
    for row_number, positional_row in enumerate(reader, start=2):
        if len(positional_row) != PHMSA_HEADER_PHYSICAL_COUNT:
            raise RowIntegrityError(
                f"source row {row_number} must contain exactly 623 physical fields; "
                f"observed {len(positional_row)}"
            )
        # Blank header positions remain structural only: no synthetic names are
        # assigned and their cell values are deliberately not added to row maps.
        rows.append({
            normalized_header[index]: value
            for index, value in enumerate(positional_row)
            if normalized_header[index]
        })

    contract = {
        "physical_header_positions": PHMSA_HEADER_PHYSICAL_COUNT,
        "unique_nonblank_named_columns": PHMSA_HEADER_NAMED_COUNT,
        "unnamed_position_count": PHMSA_HEADER_UNNAMED_COUNT,
        "unnamed_physical_indices": unnamed_positions,
        "header_name_normalization": "strip whitespace for header identity only",
        "cell_value_policy": "preserve raw csv.reader cell strings; QUOTE_NONE; no quote stripping or value normalization",
        "row_width_physical_fields": PHMSA_HEADER_PHYSICAL_COUNT,
    }
    return named_columns, rows, contract


def build_from_rows(
    rows: Iterable[Mapping[str, object]],
    *,
    source_columns: Sequence[str],
    class_index_map: Mapping[str, object],
    source_identity: Mapping[str, object],
    structural_na_by_key: Mapping[str, Iterable[str]] | None = None,
    validators: Mapping[str, Callable[[object], bool]] | None = None,
    reference_categories: Mapping[str, Iterable[str]] | None = None,
    strict_source_profile: bool = False,
) -> MDMBuildResult:
    """Build deterministic MDM audit/data artifacts from supplied rows (synthetic tests use this API).

    This function performs no filesystem I/O. It does not learn categories or preprocess features.
    """
    columns = tuple(source_columns)
    if not columns or any(not isinstance(c, str) or not c for c in columns):
        raise SchemaLockError("source_columns must be a non-empty sequence of non-empty strings")
    if len(columns) != len(set(columns)):
        raise SchemaLockError("duplicate source column names are prohibited")
    required = set(REQUIRED_METADATA) | set(PRIMARY_SET_A)
    absent = sorted(required - set(columns))
    if absent:
        raise SchemaLockError("required source columns absent: " + ", ".join(absent))
    _validate_feature_lock(columns)
    if strict_source_profile and len(columns) != 621:
        raise SchemaLockError(f"strict PHMSA source profile requires 621 named columns; observed {len(columns)}")

    validator_map = dict(validators or {})
    if strict_source_profile:
        missing_validators = [
            field for field in PRIMARY_SET_A if not callable(validator_map.get(field))
        ]
        if missing_validators:
            raise MissingnessError(
                "strict source profile requires callable validators for all 33 Primary Set A fields; "
                "missing or non-callable: " + ", ".join(missing_validators)
            )

    structural = {
        key: tuple(fields)
        for key, fields in (structural_na_by_key or {}).items()
    }
    for key, fields in structural.items():
        if fields:
            raise MissingnessError(
                f"no approved Primary Set A structural-N/A rule is registered for row {key}: {sorted(fields)}"
            )

    class_lookup, class_map_bytes = validate_class_index_map(class_index_map)
    if not isinstance(source_identity, Mapping) or not source_identity:
        raise MDMBuilderError("source_identity must be a non-empty provenance mapping")

    materialized_rows = [dict(row) for row in rows]
    if strict_source_profile and len(materialized_rows) != 2071:
        raise RowIntegrityError(f"strict PHMSA source profile requires 2,071 rows; observed {len(materialized_rows)}")

    seen_keys: set[str] = set()
    partitions = {name: 0 for name in PARTITIONS}
    missingness_counts = {field: {state: 0 for state in MISSINGNESS_STATES} for field in PRIMARY_SET_A}
    primary_rows = []
    row_manifest_rows = []
    missingness_rows = []
    pipeline_values: list[object] = []
    target_counts = {raw: 0 for raw in class_lookup}

    for row_number, row in enumerate(materialized_rows, start=1):
        if not required.issubset(row):
            raise SchemaLockError(f"row {row_number} does not contain all required fields")
        if strict_source_profile and (set(row) != set(columns) or None in row or None in row.values()):
            raise RowIntegrityError(f"strict source row {row_number} is ragged or differs from the declared schema")
        key_value = row.get("REPORT_NUMBER")
        if key_value is None or not str(key_value).strip():
            raise RowIntegrityError(f"row {row_number} has a blank REPORT_NUMBER")
        key = str(key_value)
        if key in seen_keys:
            raise RowIntegrityError(f"duplicate REPORT_NUMBER at row {row_number}: {key}")
        seen_keys.add(key)

        year = row.get("IYEAR")
        partition = assign_partition(year)
        partitions[partition] += 1
        raw_target = row.get("CAUSE")
        if not isinstance(raw_target, str) or raw_target not in class_lookup:
            raise TargetMappingError(f"row {row_number} has null, blank, variant, or unexpected CAUSE: {raw_target!r}")
        class_id, class_index = class_lookup[raw_target]
        target_counts[raw_target] += 1

        primary_values = []
        for field in PRIMARY_SET_A:
            value = row.get(field)
            structural_fields = set(structural.get(key, ()))
            is_structural = field in structural_fields
            state = classify_missingness(value, structural_not_applicable=is_structural,
                                         validator=validator_map.get(field))
            missingness_counts[field][state] += 1
            primary_values.append(value)
            missingness_rows.append((key, field, "" if value is None else value, state))
        if "PIPELINE_FUNCTION" in row:
            pipeline_values.append(row["PIPELINE_FUNCTION"])

        primary_rows.append((key, year, partition, raw_target, class_id, class_index, *primary_values))
        row_manifest_rows.append((key, year, partition, raw_target, class_id, class_index, "PRIMARY_SET_A"))
    if strict_source_profile:
        for name, expected_count in EXPECTED_PARTITION_COUNTS.items():
            observed_count = partitions[name]
            if observed_count != expected_count:
                raise RowIntegrityError(
                    f"strict source partition {name} requires {expected_count} rows; observed {observed_count}"
                )

    for key in structural:
        if key not in seen_keys:
            raise MissingnessError(f"structural-N/A override references unknown REPORT_NUMBER: {key}")

    target_headers = ["REPORT_NUMBER", "IYEAR", "PARTITION", "CAUSE_RAW", "CAUSE_ID", "CAUSE_INDEX"]
    primary_headers = target_headers + list(PRIMARY_SET_A)
    row_headers = target_headers + ["FEATURE_VIEW"]
    artifacts: dict[str, bytes] = {}
    artifacts["mdm_primary_set_a.csv"] = _csv_bytes(primary_headers, primary_rows)
    artifacts["mdm_row_manifest.csv"] = _csv_bytes(row_headers, row_manifest_rows)
    artifacts["mdm_missingness.csv"] = _csv_bytes(
        ["REPORT_NUMBER", "SOURCE_FIELD", "RAW_VALUE", "MISSINGNESS_STATE"], missingness_rows
    )

    feature_dictionary = []
    lineage = {}
    for field in PRIMARY_SET_A:
        feature_dictionary.append((
            field, "Primary Set A v1.0", "PRE_EVENT", "SOURCE_TYPE_NOT_INFERRED",
            "NO_PRIMARY_GATE_RULE_ASSUMED", "|".join(MISSINGNESS_STATES),
            "LOCKED_PRIMARY_SET_A", "raw field preserved; no learned transform"
        ))
        lineage[field] = {"source_fields": [field], "transform": "identity_raw_value", "feature_set": "Primary Set A"}
    artifacts["mdm_feature_dictionary.csv"] = _csv_bytes(
        ["feature", "feature_set", "temporal_class", "source_type", "gate_policy",
         "missingness_states", "eligibility", "transformed_lineage"], feature_dictionary
    )

    exclusions = []
    for field in columns:
        if field in PRIMARY_SET_A:
            reason = "INCLUDED_LOCKED_PRIMARY_SET_A"
        elif field in CONDITIONAL_SET_A:
            reason = "DEFERRED_CONDITIONAL_SET_A_E7_E8_EXCLUDED_FROM_PRIMARY"
        elif field == "CAUSE":
            reason = "TARGET_NOT_A_FEATURE"
        elif field in ("REPORT_NUMBER", "IYEAR"):
            reason = "ROW_LINEAGE_OR_TEMPORAL_ASSIGNMENT_METADATA_NOT_PREDICTOR"
        elif field.upper().startswith(("G", "J", "K", "I")):
            reason = "PREFIX_BASED_LEAKAGE_EXCLUSION"
        else:
            reason = "NOT_SELECTED_BY_EXACT_LOCKED_PRIMARY_SET_A"
        exclusions.append((field, reason))
    artifacts["mdm_exclusion_audit.csv"] = _csv_bytes(["source_field", "disposition"], exclusions)

    gate_rows = []
    for field in CONDITIONAL_SET_A:
        parent = "INTERNAL_INSPECTION_IND" if field in E7_CHILDREN else (
            "OPERATION_COMPLICATIONS_IND" if field in E8_CHILDREN else "PARENT_FIELD"
        )
        gate_rows.append((field, parent, "CONDITIONAL_SET_A", "NOT_EVALUATED_SYNTHETIC_PRIMARY_BUILD",
                          "EXCLUDED_FROM_PRIMARY_BASELINE"))
    artifacts["mdm_gate_audit.csv"] = _csv_bytes(
        ["field", "candidate_parent", "set", "gate_status", "primary_disposition"], gate_rows
    )

    ref = (reference_categories or {}).get("PIPELINE_FUNCTION", ())
    unseen = unseen_categories(pipeline_values, ref) if ref else ()
    quality = {
        "build_mode": "synthetic_or_caller_supplied_rows_only",
        "row_count": len(materialized_rows),
        "source_named_column_count": len(columns),
        "row_key": "REPORT_NUMBER",
        "row_key_unique": True,
        "target_field": "CAUSE",
        "target_mapping_counts": target_counts,
        "partition_counts": partitions,
        "missingness_counts": missingness_counts,
        "pipeline_function": {
            "category_handling": "preserve_raw_values; no encoder fitting or category remapping",
            "observed_distinct_values": sorted({str(v) for v in pipeline_values if v is not None and str(v).strip()}),
            "unseen_vs_supplied_reference": list(unseen),
            "reference_vocabulary_supplied": bool(ref),
            "TYPE_C_GATHERING_policy": "preserve and report; never collapse or ordinal-encode"
        },
        "conditional_fields": list(CONDITIONAL_SET_A),
        "leakage_check": "PASS: exact locked Primary Set A only; no conditional fields in primary view",
        "preprocessing_fit_performed": False,
        "model_fit_performed": False,
    }
    artifacts["mdm_quality_report.json"] = _canonical_json(quality)
    artifacts["mdm_feature_lineage.json"] = _canonical_json(lineage)

    artifact_hashes = {name: _sha256(payload) for name, payload in sorted(artifacts.items())}
    schema_digest = _sha256(_canonical_json(list(columns)))
    manifest = {
        "manifest_version": "1.0",
        "builder": "tp_cause.mdm_builder",
        "build_scope": "synthetic_testable_deterministic_schema_and_row_build_only",
        "source_identity": dict(source_identity),
        "source_schema": {"named_column_count": len(columns), "ordered_columns_sha256": schema_digest},
        "locked_source_parsing_profile": dict(SOURCE_PARSE_PROFILE),
        "phmsa_source_profile": {
            **PHMSA_SOURCE_PROFILE,
            "status": "EXPECTED_SOURCE_IDENTITY_PROFILE_NOT_RUNTIME_VERIFIED_BY_THIS_BUILD",
        },
        "row_grain": "one selected analysis record per unique REPORT_NUMBER; no deduplication performed",
        "row_count": len(materialized_rows),
        "feature_sets": {
            "Primary_Set_A": list(PRIMARY_SET_A),
            "Conditional_Set_A_excluded": list(CONDITIONAL_SET_A),
        },
        "conditional_set_a_gate_policy_version": CONDITIONAL_SET_A_GATE_POLICY_VERSION,
        "conditional_set_a_gate_policy": {
            "status": "CANDIDATE_RELATIONSHIPS_ONLY_NOT_EXECUTABLE",
            "candidate_fields": list(CONDITIONAL_SET_A),
            "candidate_parent_child_relationships": {
                "E7_parent": "INTERNAL_INSPECTION_IND",
                "E7_children": list(E7_CHILDREN),
                "E8_parent": "OPERATION_COMPLICATIONS_IND",
                "E8_children": list(E8_CHILDREN),
            },
            "note": (
                "Layer 1 v4.9 records candidate parent-child relationships; this manifest does not "
                "certify executable gate definitions, normalized parent values, or anomaly resolutions. "
                "Conditional Set A remains excluded from the Primary Set A build."
            ),
        },
        "layer1_v4_9_source_artifact_provenance": LAYER1_V49_PROVENANCE,
        "target": {
            "field": "CAUSE", "mapping_version": class_index_map["mapping_version"],
            "class_index_map_sha256": _sha256(class_map_bytes),
        },
        "temporal_partitions": {k: {"start_year": v[0], "end_year": v[1]} for k, v in PARTITIONS.items()},
        "missingness_states": list(MISSINGNESS_STATES),
        "non_primary_missingness_and_schema_states": {
            "GATE_UNKNOWN_PARENT": "conditional child-gate state; not emitted for Primary Set A",
            "NOT_IN_SOURCE_SCHEMA": "hard schema failure; never encoded as row-level missingness",
        },
        "artifact_sha256": artifact_hashes,
        "io_policy": "IO Guard v1.1; external local POSIX output root; no overwrite",
        "limitations": [
            "No real PHMSA or Layer 1 input was accessed by this implementation/test phase.",
            "No learned preprocessing, category encoding, model fitting, CV, calibration, conformal, SHAP, or training was performed.",
            "Source type/domain metadata is not inferred; field-level validators must be explicitly supplied from approved evidence."
        ],
    }
    artifacts["mdm_schema_manifest.json"] = _canonical_json(manifest)
    final_hashes = {name: _sha256(payload) for name, payload in sorted(artifacts.items())}
    return MDMBuildResult(artifacts, len(materialized_rows), len(columns), partitions, final_hashes, dict(source_identity))



@dataclass(frozen=True)
class MDMBuilderValidationIntegrationResult:
    """Opt-in synthetic integration result; validation sidecars stay outside MDM artifacts."""
    build_result: MDMBuildResult
    validation_results: tuple[object, ...]


def build_from_rows_with_validation_adapter(
    rows: Iterable[Mapping[str, object]],
    *,
    row_contexts: Sequence[object],
    validation_rule_registry: Mapping[str, object],
    **build_kwargs: object,
) -> MDMBuilderValidationIntegrationResult:
    """Explicit opt-in synthetic integration; the legacy builder API is untouched.

    This wrapper delegates the ordinary MDM build and separately returns one
    immutable adapter result per input row. It performs no filesystem, archive,
    network, or PHMSA access. Context is supplied per row and never inferred.
    """
    from .mdm_validation_adapter_prototype import adapt_synthetic_row
    from .tristate_validation_prototype import SourceRowContext

    if isinstance(row_contexts, (str, bytes)) or not isinstance(row_contexts, Sequence):
        raise MDMBuilderError("row_contexts must be an explicit per-row sequence")
    materialized_rows = []
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, Mapping):
            raise RowIntegrityError(f"synthetic integration row {index} must be a mapping")
        materialized_rows.append(dict(row))
    if len(row_contexts) != len(materialized_rows):
        raise RowIntegrityError(
            "row_contexts length must exactly match the number of materialized rows"
        )
    for context in row_contexts:
        if context is not None and not isinstance(context, SourceRowContext):
            # The adapter receives the original invalid value and fails closed.
            continue
    base_result = build_from_rows(materialized_rows, **build_kwargs)
    adapter_results = tuple(
        adapt_synthetic_row(row, context, validation_rule_registry)
        for row, context in zip(materialized_rows, row_contexts)
    )
    return MDMBuilderValidationIntegrationResult(base_result, adapter_results)


def build_option_a_from_rows(
    rows: Iterable[Mapping[str, object]], *, source_columns: Sequence[str],
    class_index_map: Mapping[str, object], source_identity: Mapping[str, object],
    strict_source_profile: bool = True,
) -> MDMBuildResult:
    """Dedicated strict 13-READY / 20-UNRESOLVED build; legacy APIs are untouched."""
    from .primary_set_a_validators import (
        OPTION_A_READY_FIELDS, OPTION_A_DESIGN_CANDIDATE_FIELDS,
        OPTION_A_BLOCKED_FIELDS, export_option_a_ready_validators,
    )
    if strict_source_profile is not True:
        raise MDMBuilderError("Option A requires strict_source_profile=True")
    columns = tuple(source_columns)
    if len(columns) != 621 or len(set(columns)) != 621:
        raise SchemaLockError("Option A requires 621 unique named source columns")
    _validate_feature_lock(columns)
    if not (set(REQUIRED_METADATA) | set(PRIMARY_SET_A) | set(GATE_PARENT_FIELDS)).issubset(columns):
        raise SchemaLockError("Option A source schema lacks required fields, including all five gate parents")
    identity = dict(source_identity)
    checks = {
        "artifact_name": PHMSA_SOURCE_PROFILE["artifact_name"],
        "archive_size_bytes": PHMSA_SOURCE_PROFILE["expected_size_bytes"],
        "archive_sha256": PHMSA_SOURCE_PROFILE["expected_sha256"],
        "member_name": PHMSA_SOURCE_PROFILE["member_name"],
        "member_size_bytes": PHMSA_SOURCE_PROFILE["member_size_bytes"],
        "member_sha256": PHMSA_SOURCE_PROFILE["member_sha256"],
    }
    for key, expected in checks.items():
        if identity.get(key) != expected:
            raise MDMBuilderError("Option A source identity mismatch: " + key)
    if identity.get("expected_kind") != "zip":
        raise MDMBuilderError("Option A source identity must declare expected_kind='zip'")
    parse_profile = identity.get("parsing_profile")
    if not isinstance(parse_profile, Mapping) or any(
        parse_profile.get(key) != value
        for key, value in {
            "delimiter": SOURCE_PARSE_PROFILE["delimiter"],
            "encoding": SOURCE_PARSE_PROFILE["encoding"],
            "quoting": SOURCE_PARSE_PROFILE["quoting"],
        }.items()
    ):
        raise MDMBuilderError("Option A requires the exact locked delimiter/encoding/QUOTE_NONE profile")
    header = identity.get("positional_header_contract")
    if not isinstance(header, Mapping) or (
        header.get("physical_header_positions") != 623
        or header.get("unique_nonblank_named_columns") != 621
        or header.get("unnamed_position_count") != 2
        or header.get("unnamed_physical_indices") != [621, 622]
        or header.get("row_width_physical_fields") != 623
    ):
        raise SchemaLockError("Option A requires exact 623/621/2 positional header contract")
    validators = export_option_a_ready_validators()
    if frozenset(validators) != OPTION_A_READY_FIELDS or len(validators) != 13:
        raise MissingnessError("Option A validator export must contain exactly 13 READY fields")
    class_lookup, class_bytes = validate_class_index_map(class_index_map)
    if len(class_lookup) != 8:
        raise TargetMappingError("Option A requires the exact eight-class canonical CAUSE map")
    materialized = [dict(row) for row in rows]
    if len(materialized) != 2071:
        raise RowIntegrityError("Option A requires exactly 2,071 rows")
    seen, partitions = set(), {name: 0 for name in PARTITIONS}
    targets = {raw: 0 for raw in class_lookup}
    miss = {field: {state: 0 for state in MDM_V1_1_STATES} for field in PRIMARY_SET_A}
    primary, row_manifest, missing, sidecar = [], [], [], []
    gate_parent_context, gate_consistency, noncanonical_parents = [], [], []
    state_counts_by_partition = {
        part: {field: {state: 0 for state in MDM_V1_1_STATES} for field in OPTION_A_READY_FIELDS}
        for part in PARTITIONS
    }
    for number, row in enumerate(materialized, 1):
        if set(row) != set(columns) or None in row or None in row.values():
            raise RowIntegrityError("Option A row %d is ragged or differs from schema" % number)
        key = row.get("REPORT_NUMBER")
        if key is None or not str(key).strip() or str(key) in seen:
            raise RowIntegrityError("Option A blank or duplicate REPORT_NUMBER at row %d" % number)
        key = str(key)
        seen.add(key)
        year = row.get("IYEAR")
        part = assign_partition(year)
        partitions[part] += 1
        target = row.get("CAUSE")
        if not isinstance(target, str) or target not in class_lookup:
            raise TargetMappingError("Option A blank or unmapped CAUSE at row %d" % number)
        cid, cidx = class_lookup[target]
        targets[target] += 1
        parents = {field: row.get(field) for field in GATE_PARENT_FIELDS}
        gate_parent_context.append((key, part, *(("" if parents[field] is None else parents[field])
                                                   for field in GATE_PARENT_FIELDS)))
        consistency_rows, noncanonical_rows = collect_parent_anomalies(key, part, parents)
        gate_consistency.extend(consistency_rows)
        noncanonical_parents.extend(noncanonical_rows)
        raw_values = [row[field] for field in PRIMARY_SET_A]
        for field in PRIMARY_SET_A:
            value = row[field]
            blank = value is None or (isinstance(value, str) and value.strip() == "")
            if field in OPTION_A_READY_FIELDS:
                # Nonblank target-cell validation has precedence over all parent gates.
                state = (classify_blank_target_state(field, parents) if blank
                         else classify_missingness(value, validator=validators[field]))
                miss[field][state] += 1
                state_counts_by_partition[part][field][state] += 1
                missing.append((key, field, "" if value is None else value, state))
            elif blank:
                miss[field]["ELIGIBLE_BUT_BLANK"] += 1
                missing.append((key, field, "" if value is None else value, "ELIGIBLE_BUT_BLANK"))
                sidecar.append((key, field, "" if value is None else value,
                    "DESIGN_CANDIDATE" if field in OPTION_A_DESIGN_CANDIDATE_FIELDS else "BLOCKED",
                    "", "MISSINGNESS_BOUNDARY", "OPTION_A_UNRESOLVED_V1",
                    "READINESS_REGISTRY", "CONTEXT_NOT_INFERRED"))
            elif field in OPTION_A_DESIGN_CANDIDATE_FIELDS:
                sidecar.append((key, field, value, "DESIGN_CANDIDATE", "UNRESOLVED",
                    "CANDIDATE_DOMAIN_OR_CONTEXT_UNRESOLVED", "OPTION_A_UNRESOLVED_V1",
                    "VALIDATOR_REGISTRY_EVIDENCE", "CONTEXT_NOT_INFERRED"))
            else:
                sidecar.append((key, field, value, "BLOCKED", "UNRESOLVED", "FIELD_BLOCKED",
                    "OPTION_A_UNRESOLVED_V1", "AUTHORITATIVE_SERIALIZATION_OR_MAPPING_REQUIRED",
                    "CONTEXT_NOT_INFERRED"))
        primary.append((key, year, part, target, cid, cidx, *raw_values))
        row_manifest.append((key, year, part, target, cid, cidx, "PRIMARY_SET_A_RAW_AUDIT_ONLY"))
    if partitions != EXPECTED_PARTITION_COUNTS:
        raise RowIntegrityError("Option A partition counts differ from the locked five partitions")
    if any(value == 0 for value in targets.values()) or len(targets) != 8:
        raise TargetMappingError("Option A requires all eight canonical CAUSE classes")

    target_headers = ["REPORT_NUMBER", "IYEAR", "PARTITION", "CAUSE_RAW", "CAUSE_ID", "CAUSE_INDEX"]
    artifacts = {}
    artifacts["mdm_primary_set_a.csv"] = _csv_bytes(target_headers + list(PRIMARY_SET_A), primary)
    artifacts["mdm_row_manifest.csv"] = _csv_bytes(target_headers + ["FEATURE_VIEW"], row_manifest)
    artifacts["mdm_missingness.csv"] = _csv_bytes(
        ["REPORT_NUMBER", "SOURCE_FIELD", "RAW_VALUE", "MISSINGNESS_STATE"], missing)
    artifacts["mdm_validation_sidecar.csv"] = _csv_bytes(
        ["REPORT_NUMBER", "SOURCE_FIELD", "RAW_VALUE", "READINESS_STATE", "VALIDATION_OUTCOME",
         "REASON_CODE", "RULE_ID_VERSION", "EVIDENCE_REFERENCE", "CONTEXT_REFERENCE"], sidecar)
    artifacts["mdm_gate_parent_context.csv"] = _csv_bytes(
        ["REPORT_NUMBER", "PARTITION", *GATE_PARENT_FIELDS], gate_parent_context)
    artifacts["mdm_gate_consistency_anomalies.csv"] = _csv_bytes(
        ["REPORT_NUMBER", "PARTITION", "RULE_ID", "PARENT_FIELDS"], gate_consistency)
    artifacts["mdm_noncanonical_parent_values.csv"] = _csv_bytes(
        ["REPORT_NUMBER", "PARTITION", "PARENT_FIELD", "RAW_VALUE", "ANOMALY_TYPE"], noncanonical_parents)
    readiness = {**{f: "READY_FOR_IMPLEMENTATION" for f in OPTION_A_READY_FIELDS},
        **{f: "DESIGN_CANDIDATE" for f in OPTION_A_DESIGN_CANDIDATE_FIELDS},
        **{f: "BLOCKED" for f in OPTION_A_BLOCKED_FIELDS}}
    artifacts["mdm_feature_dictionary.csv"] = _csv_bytes(
        ["feature", "feature_set", "temporal_class", "source_type", "gate_policy",
         "missingness_states", "eligibility", "transformed_lineage"],
        [(f, "Primary Set A v1.1", "PRE_EVENT", "SOURCE_TYPE_NOT_INFERRED",
          ("GATE_PARENT_METADATA_ONLY_NOT_PREDICTIVE" if f in GATE_PARENT_FIELDS
           else "NO_GATE_PARENT_FEATURE_AUTHORIZATION"),
          "|".join(MDM_V1_1_STATES), readiness[f],
          "identity_raw_value; audit-only; predictive use not authorized") for f in PRIMARY_SET_A])
    exclusions = []
    for field in columns:
        if field in PRIMARY_SET_A: reason = "RAW_AUDIT_PRESERVED_NOT_AUTOMATICALLY_PREDICTIVE"
        elif field in CONDITIONAL_SET_A: reason = "DEFERRED_CONDITIONAL_SET_A_E7_E8"
        elif field == "CAUSE": reason = "TARGET_NOT_A_FEATURE"
        elif field in ("REPORT_NUMBER", "IYEAR"): reason = "LINEAGE_OR_TEMPORAL_METADATA"
        elif field.upper().startswith(("G", "J", "K", "I")): reason = "PREFIX_BASED_LEAKAGE_EXCLUSION"
        else: reason = "NOT_SELECTED_BY_PRIMARY_SET_A"
        exclusions.append((field, reason))
    artifacts["mdm_exclusion_audit.csv"] = _csv_bytes(["source_field", "disposition"], exclusions)
    gate = []
    for field in CONDITIONAL_SET_A:
        parent = "INTERNAL_INSPECTION_IND" if field in E7_CHILDREN else (
            "OPERATION_COMPLICATIONS_IND" if field in E8_CHILDREN else "PARENT_FIELD")
        gate.append((field, parent, "CONDITIONAL_SET_A", "NOT_EVALUATED_OPTION_A",
                     "EXCLUDED_FROM_PRIMARY_BASELINE"))
    artifacts["mdm_gate_audit.csv"] = _csv_bytes(
        ["field", "candidate_parent", "set", "gate_status", "primary_disposition"], gate)
    quality = {
        "build_mode": "option_a_mdm_v1_1_gate_aware_13_ready_20_unresolved", "row_count": 2071,
        "source_named_column_count": 621, "row_key": "REPORT_NUMBER", "row_key_unique": True,
        "target_field": "CAUSE", "target_mapping_counts": targets, "partition_counts": partitions,
        "missingness_states": list(MDM_V1_1_STATES),
        "missingness_counts": miss,
        "sidecar_state_counts_by_partition": state_counts_by_partition,
        "gate_parent_fields_excluded_from_predictors": list(GATE_PARENT_FIELDS),
        "gate_consistency_anomaly_count": len(gate_consistency),
        "non_canonical_parent_value_count": len(noncanonical_parents),
        "option_a_readiness_counts": {"READY_FOR_IMPLEMENTATION": 13,
            "DESIGN_CANDIDATE": 16, "BLOCKED": 4, "EXCLUDED": 0},
        "validation_sidecar_rows": len(sidecar),
        "validation_policy": "candidate nonblank UNRESOLVED; blocked nonblank UNRESOLVED/FIELD_BLOCKED; blanks ELIGIBLE_BUT_BLANK",
        "form_revision": "NOT_INFERRED", "preprocessing_fit_performed": False,
        "model_fit_performed": False,
    }
    artifacts["mdm_quality_report.json"] = _canonical_json(quality)
    lineage = {f: {"source_fields": [f], "transform": "identity_raw_value",
        "readiness": readiness[f], "predictive_eligibility": "NOT_AUTHORIZED"} for f in PRIMARY_SET_A}
    artifacts["mdm_feature_lineage.json"] = _canonical_json(lineage)
    hashes = {name: _sha256(data) for name, data in sorted(artifacts.items())}
    manifest = {
        "manifest_version": "1.1", "builder": "tp_cause.mdm_builder",
        "build_scope": "OPTION_A_STRICT_INTERFACE; ROWS_API_DOES_NOT_VERIFY_ARCHIVE_BYTES",
        "source_identity": identity,
        "source_schema": {"named_column_count": 621, "ordered_columns_sha256": _sha256(_canonical_json(list(columns)))},
        "locked_source_parsing_profile": dict(SOURCE_PARSE_PROFILE),
        "phmsa_source_profile": {**PHMSA_SOURCE_PROFILE, "status": "CALLER_IDENTITY_ASSERTION; ARCHIVE_API_VERIFIES_BYTES"},
        "positional_header_contract": dict(header),
        "feature_sets": {"Primary_Set_A_raw_audit": list(PRIMARY_SET_A),
            "Option_A_READY": sorted(OPTION_A_READY_FIELDS),
            "model_feature_fields": sorted(f for f in OPTION_A_READY_FIELDS if f not in GATE_PARENT_FIELDS),
            "gate_parent_fields": list(GATE_PARENT_FIELDS),
            "DESIGN_CANDIDATE_unresolved": sorted(OPTION_A_DESIGN_CANDIDATE_FIELDS),
            "BLOCKED_unresolved": sorted(OPTION_A_BLOCKED_FIELDS)},
        "target": {"field": "CAUSE", "mapping_version": class_index_map["mapping_version"],
            "class_index_map_sha256": _sha256(class_bytes)},
        "temporal_partitions": {k: {"start_year": v[0], "end_year": v[1]} for k, v in PARTITIONS.items()},
        "missingness_states": list(MDM_V1_1_STATES), "artifact_sha256": hashes,
        "io_policy": "IO Guard v1.1; external output; no overwrite; manifest last",
        "limitations": ["All 33 fields are raw audit data, not an authorized predictive projection.",
            "No form revision inference, preprocessing, model fitting, CV, calibration, conformal, SHAP, or training."]
    }
    artifacts["mdm_schema_manifest.json"] = _canonical_json(manifest)
    final_hashes = {name: _sha256(data) for name, data in sorted(artifacts.items())}
    return MDMBuildResult(MappingProxyType(artifacts), 2071, 621,
        MappingProxyType(dict(partitions)), MappingProxyType(final_hashes), MappingProxyType(identity))


def build_option_a_from_archive(archive_path: str, *, archive_spec: io_guard.ExpectedArtifactSpec,
    repository_root: str, class_index_map: Mapping[str, object]) -> MDMBuildResult:
    """Verify exact PHMSA ZIP/member via IO Guard v1.1 and invoke strict Option A."""
    expected = PHMSA_SOURCE_PROFILE
    observed = (archive_spec.artifact_name, archive_spec.expected_size_bytes, archive_spec.expected_sha256,
        archive_spec.member_name, archive_spec.member_size_bytes, archive_spec.member_sha256)
    locked = (expected["artifact_name"], expected["expected_size_bytes"], expected["expected_sha256"],
        expected["member_name"], expected["member_size_bytes"], expected["member_sha256"])
    if (observed != locked or archive_spec.expected_kind != "zip"
        or archive_spec.max_member_size_bytes != 64 * 1024 * 1024
        or archive_spec.max_compression_ratio != 25.0):
        raise MDMBuilderError("Option A archive spec differs from PHMSA_SOURCE_PROFILE / IO Guard v1.1 limits")
    member, audit = io_guard.read_verified_zip_member(
        archive_path, archive_spec, repository_root=repository_root)
    try: text = member.decode(SOURCE_PARSE_PROFILE["encoding"])
    except UnicodeDecodeError as exc: raise SchemaLockError("Option A member is not cp1252-decodable") from exc
    columns, rows, header = _parse_positional_source(text)
    identity = {
        "artifact_name": archive_spec.artifact_name, "expected_kind": archive_spec.expected_kind,
        "archive_size_bytes": archive_spec.expected_size_bytes,
        "archive_sha256": archive_spec.expected_sha256, "member_name": archive_spec.member_name,
        "member_size_bytes": archive_spec.member_size_bytes, "member_sha256": archive_spec.member_sha256,
        "positional_header_contract": header, "parsing_profile": {
            "delimiter": SOURCE_PARSE_PROFILE["delimiter"],
            "encoding": SOURCE_PARSE_PROFILE["encoding"],
            "quoting": SOURCE_PARSE_PROFILE["quoting"],
        },
        "verification": "IO Guard v1.1 read_verified_zip_member",
        "verification_audit": {"operation": audit.operation, "status": audit.status,
            "observed_member_size_bytes": audit.observed_size_bytes,
            "observed_member_sha256": audit.observed_sha256, "timestamp_utc": audit.timestamp_utc,
            "details": dict(audit.details)}}
    return build_option_a_from_rows(rows, source_columns=columns, class_index_map=class_index_map,
        source_identity=identity, strict_source_profile=True)


def write_option_a_build(result: MDMBuildResult, *, output_root: str,
    repository_root: str) -> Mapping[str, io_guard.IOAuditRecord]:
    """IO Guard-only publication; manifest is the final completion marker."""
    from pathlib import Path
    root_raw = Path(output_root).expanduser()
    if not root_raw.is_absolute() or root_raw.is_symlink():
        raise OutputError("Option A output root must be absolute and non-symlinked")
    try:
        root = root_raw.resolve(strict=True)
        repo = Path(repository_root).expanduser().resolve(strict=True)
    except OSError as exc: raise OutputError("Option A roots cannot be resolved") from exc
    if not root.is_dir() or root == repo or repo in root.parents or root in repo.parents:
        raise OutputError("Option A output root must be external to repository")
    if any(root.iterdir()): raise OutputError("Option A output root must be empty and never reused")
    artifacts = dict(result.artifacts)
    manifest_name = "mdm_schema_manifest.json"
    if manifest_name not in artifacts: raise OutputError("Option A manifest is missing")
    records = {}
    for name, payload in artifacts.items():
        if name != manifest_name:
            records[name] = io_guard.safe_write_output(str(root / name), payload,
                allowed_output_root=str(root), repository_root=str(repo))
    audit_bytes = _canonical_json({"audit_version": "1.0",
        "note": "Records prior artifact writes; self-publication is not self-recorded.",
        "records": {name: {"operation": rec.operation, "status": rec.status,
            "observed_size_bytes": rec.observed_size_bytes, "observed_sha256": rec.observed_sha256,
            "timestamp_utc": rec.timestamp_utc, "details": dict(rec.details)}
            for name, rec in records.items()}})
    records["mdm_io_audit.json"] = io_guard.safe_write_output(str(root / "mdm_io_audit.json"),
        audit_bytes, allowed_output_root=str(root), repository_root=str(repo))
    manifest = json.loads(artifacts[manifest_name].decode("utf-8"))
    manifest["artifact_sha256"] = {name: _sha256(data) for name, data in artifacts.items()
        if name != manifest_name}
    manifest["artifact_sha256"]["mdm_io_audit.json"] = _sha256(audit_bytes)
    manifest["publication_order"] = list(records) + [manifest_name]
    manifest["manifest_last_completion_marker"] = True
    records[manifest_name] = io_guard.safe_write_output(str(root / manifest_name),
        _canonical_json(manifest), allowed_output_root=str(root), repository_root=str(repo))
    return MappingProxyType(dict(records))


def build_from_archive(
    archive_path: str,
    *,
    archive_spec: io_guard.ExpectedArtifactSpec,
    repository_root: str,
    class_index_map: Mapping[str, object],
    delimiter: str = SOURCE_PARSE_PROFILE["delimiter"],
    encoding: str = SOURCE_PARSE_PROFILE["encoding"],
    validators: Mapping[str, Callable[[object], bool]] | None = None,
    reference_categories: Mapping[str, Iterable[str]] | None = None,
    strict_source_profile: bool = True,
) -> MDMBuildResult:
    """Future real-source entry point. Calling it is separately unauthorized at present."""
    if not isinstance(delimiter, str) or len(delimiter) != 1:
        raise MDMBuilderError("delimiter must be exactly one character")
    if not isinstance(encoding, str) or not encoding.strip():
        raise MDMBuilderError("encoding must be a non-empty codec name")
    if strict_source_profile and (
        delimiter != SOURCE_PARSE_PROFILE["delimiter"]
        or encoding.lower().replace("_", "-") != SOURCE_PARSE_PROFILE["encoding"]
    ):
        raise MDMBuilderError(
            "strict source profile requires the locked Layer 1 v4.9 delimiter and encoding "
            f"({SOURCE_PARSE_PROFILE['delimiter']!r}, {SOURCE_PARSE_PROFILE['encoding']})"
        )
    if strict_source_profile:
        expected = PHMSA_SOURCE_PROFILE
        observed = (archive_spec.artifact_name, archive_spec.expected_size_bytes,
                    archive_spec.expected_sha256, archive_spec.member_name,
                    archive_spec.member_size_bytes, archive_spec.member_sha256)
        locked = (expected["artifact_name"], expected["expected_size_bytes"],
                  expected["expected_sha256"], expected["member_name"],
                  expected["member_size_bytes"], expected["member_sha256"])
        if observed != locked:
            raise MDMBuilderError("archive ExpectedArtifactSpec differs from the recorded PHMSA source profile")
    member_bytes, audit = io_guard.read_verified_zip_member(
        archive_path, archive_spec, repository_root=repository_root
    )
    try:
        text = member_bytes.decode(encoding)
    except UnicodeDecodeError as exc:
        raise SchemaLockError(f"source member cannot be decoded using locked encoding {encoding!r}") from exc
    positional_header_contract = None
    if strict_source_profile:
        source_columns, rows, positional_header_contract = _parse_positional_source(text)
    else:
        # Preserve the pre-existing synthetic/non-strict archive path. The
        # production PHMSA path above uses positional parsing exclusively.
        reader = csv.DictReader(
            io.StringIO(text, newline=""),
            delimiter=delimiter,
            quoting=csv.QUOTE_NONE,
        )
        if reader.fieldnames is None:
            raise SchemaLockError("CSV member has no header")
        source_columns = list(reader.fieldnames)
        rows = list(reader)
    verified_identity = {
        "artifact_name": archive_spec.artifact_name,
        "expected_kind": archive_spec.expected_kind,
        "archive_size_bytes": archive_spec.expected_size_bytes,
        "archive_sha256": archive_spec.expected_sha256,
        "member_name": archive_spec.member_name,
        "member_size_bytes": archive_spec.member_size_bytes,
        "member_sha256": archive_spec.member_sha256,
        "parsing_profile": {
            "delimiter": delimiter,
            "encoding": encoding,
            "quoting": "QUOTE_NONE",
            "profile_source": SOURCE_PARSE_PROFILE["source"],
            "reader": "csv.reader" if strict_source_profile else "csv.DictReader",
        },
        "positional_header_contract": positional_header_contract,
        "verification": "IO Guard v1.1 read_verified_zip_member",
        "verification_audit": {
            "operation": audit.operation,
            "status": audit.status,
            "observed_member_size_bytes": audit.observed_size_bytes,
            "observed_member_sha256": audit.observed_sha256,
            "timestamp_utc": audit.timestamp_utc,
            "details": dict(audit.details),
        },
    }
    return build_from_rows(
        rows, source_columns=source_columns, class_index_map=class_index_map,
        source_identity=verified_identity, validators=validators,
        reference_categories=reference_categories,
        strict_source_profile=strict_source_profile
    )


def write_build(
    result: MDMBuildResult,
    *,
    output_root: str,
    repository_root: str,
) -> Mapping[str, io_guard.IOAuditRecord]:
    """Write all artifacts beneath a pre-existing external output root via IO Guard only."""
    records = {}
    for name, payload in result.artifacts.items():
        destination = str(Path(output_root) / name)
        records[name] = io_guard.safe_write_output(
            destination, payload, allowed_output_root=output_root,
            repository_root=repository_root
        )
    return records
