#!/usr/bin/env python3
"""Read-only Stage 3 Train-only PHMSA serialization audit.

This script verifies the complete ZIP and exact TXT member through IO Guard v1.1.
csv.DictReader necessarily parses each row's fields. For rows outside IYEAR
2010..2017, this script reads only the IYEAR value semantically; all other
parsed values are used only for structural row-width validation and are then
discarded. Only the 33 locked Primary Set A fields are semantically inspected
for Train rows. No incident rows or output files are retained.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
import unicodedata
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path

SCRIPT_REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SCRIPT_REPO_ROOT / "src"))

from tp_cause import io_guard  # noqa: E402
from tp_cause.mdm_builder import (  # noqa: E402
    PHMSA_SOURCE_PROFILE,
    PRIMARY_SET_A,
    SOURCE_PARSE_PROFILE,
)

LOCKED_FIELDS = (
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

BINARY_FIELDS = {
    "ON_OFF_SHORE", "FEDERAL", "CROSSING", "BRIDGE_CROSSING_IND",
    "RAILROAD_CROSSING_IND", "ROAD_CROSSING_IND", "WATER_CROSSING_IND",
    "CROSSING_100_FEET", "COULD_BE_HCA", "PRESSURE_RESTRICTION_IND",
    "SCADA_IN_PLACE_IND",
}
MULTI_SELECT_FIELDS = {"RAILROAD_TYPE", "ROAD_TYPE"}
NUMERIC_FIELDS = {"WATER_DEPTH", "OFF_WATER_DEPTH", "PIR_RADIUS", "MOP_PSIG"}
STATE_FIELDS = {"ONSHORE_STATE_ABBREVIATION", "OFFSHORE_STATE_ABBREVIATION"}
FREE_TEXT_FIELDS = {"OFFSHORE_COUNTY_NAME"}
EXTRA_FIELDS_KEY = "__TP_CAUSE_STAGE3_EXTRA_FIELDS__"
YEAR_RE = re.compile(r"^[0-9]{4}$")
NUMBER_RE = re.compile(r"^([+-]?)(?:(\d+)(?:\.(\d*))?|\.(\d+))(?:[eE]([+-]?\d+))?$")

DEFAULT_ARCHIVE = (
    "/sdcard/Download/incident_gas_transmission_gathering_jan2010_present.zip"
)


def require_locked_contract() -> None:
    if tuple(PRIMARY_SET_A) != LOCKED_FIELDS:
        raise RuntimeError("Imported Primary Set A differs from the Stage 3 locked 33-field list")
    expected = {
        "artifact_name": "phmsa_raw_gtgg_2010_present",
        "expected_size_bytes": 2304737,
        "expected_sha256": "68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782",
        "member_name": "incident_gas_transmission_gathering_jan2010_present.txt",
        "member_size_bytes": 6954199,
        "member_sha256": "3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05",
    }
    for key, value in expected.items():
        if PHMSA_SOURCE_PROFILE.get(key) != value:
            raise RuntimeError(f"Imported PHMSA source profile differs from locked value: {key}")
    if SOURCE_PARSE_PROFILE != {
        "delimiter": "\t",
        "encoding": "cp1252",
        "quoting": "QUOTE_NONE",
        "source": "Layer 1 v4.9 raw-source parser",
    }:
        raise RuntimeError("Imported parser profile differs from the locked Layer 1 v4.9 profile")
    if len(LOCKED_FIELDS) != 33 or len(set(LOCKED_FIELDS)) != 33:
        raise RuntimeError("The locked Primary Set A field list is not exactly 33 unique names")


def case_pattern(value: str) -> str:
    letters = [c for c in value if c.isalpha()]
    if not letters:
        return "no_letters"
    if all(c.isupper() for c in letters):
        return "upper"
    if all(c.islower() for c in letters):
        return "lower"
    if value.istitle():
        return "title"
    return "mixed"


def token_profile(value: str) -> dict[str, object]:
    return {
        "value": value,
        "count": 0,
        "case_pattern": case_pattern(value),
        "leading_or_trailing_whitespace": value != value.strip(),
        "contains_repeated_whitespace": bool(re.search(r"\s{2,}", value)),
        "contains_control_character": any(ord(c) < 32 or ord(c) == 127 for c in value),
    }


def new_field_accumulator() -> dict[str, object]:
    return {
        "blank_count": 0,
        "nonblank_count": 0,
        "tokens": {},
        "numeric_format_counts": Counter(),
        "numeric_non_numeric_tokens": Counter(),
        "numeric_min": None,
        "numeric_max": None,
        "numeric_zero_count": 0,
        "numeric_negative_count": 0,
        "numeric_negative_zero_count": 0,
        "numeric_plus_sign_count": 0,
        "numeric_unsigned_count": 0,
        "numeric_exponent_count": 0,
        "numeric_leading_zero_count": 0,
        "numeric_trailing_decimal_zero_count": 0,
        "candidate_delimiter_cell_counts": Counter(),
        "candidate_delimiter_character_counts": Counter(),
    }


def add_token(acc: dict[str, object], value: str) -> None:
    tokens = acc["tokens"]
    if value not in tokens:
        tokens[value] = token_profile(value)
    tokens[value]["count"] += 1


def add_numeric(acc: dict[str, object], value: str) -> None:
    match = NUMBER_RE.fullmatch(value)
    if match is None:
        acc["numeric_non_numeric_tokens"][value] += 1
        return

    sign, integer_part, fraction_after_integer, fraction_without_integer, exponent = match.groups()
    fraction = fraction_after_integer if integer_part is not None else fraction_without_integer
    try:
        number = Decimal(value)
    except InvalidOperation:
        acc["numeric_non_numeric_tokens"][value] += 1
        return

    notation = "exponent" if exponent is not None else ("decimal" if fraction is not None else "integer")
    decimal_places = len(fraction) if fraction is not None else 0
    acc["numeric_format_counts"][(notation, decimal_places, sign or "unsigned")] += 1
    if sign == "+":
        acc["numeric_plus_sign_count"] += 1
    elif sign == "-":
        if number == 0:
            acc["numeric_negative_zero_count"] += 1
        else:
            acc["numeric_negative_count"] += 1
    else:
        acc["numeric_unsigned_count"] += 1
    if number == 0:
        acc["numeric_zero_count"] += 1
    if exponent is not None:
        acc["numeric_exponent_count"] += 1
    if integer_part is not None and len(integer_part) > 1 and integer_part.startswith("0"):
        acc["numeric_leading_zero_count"] += 1
    if fraction and fraction.endswith("0"):
        acc["numeric_trailing_decimal_zero_count"] += 1

    if acc["numeric_min"] is None or number < acc["numeric_min"]:
        acc["numeric_min"] = number
    if acc["numeric_max"] is None or number > acc["numeric_max"]:
        acc["numeric_max"] = number


def inspect_train_value(field: str, value: str, acc: dict[str, object]) -> None:
    # DictReader missing cells (None) are rejected by structural checks first.
    if value == "":
        acc["blank_count"] += 1
        return

    acc["nonblank_count"] += 1
    if field in NUMERIC_FIELDS:
        add_numeric(acc, value)
        return

    add_token(acc, value)
    if field in MULTI_SELECT_FIELDS:
        punctuation = sorted({char for char in value if unicodedata.category(char).startswith("P")})
        for delimiter in punctuation:
            occurrences = value.count(delimiter)
            acc["candidate_delimiter_cell_counts"][delimiter] += 1
            acc["candidate_delimiter_character_counts"][delimiter] += occurrences


def finalize_field(field: str, acc: dict[str, object]) -> dict[str, object]:
    result: dict[str, object] = {
        "field_archetype": (
            "BINARY_YES_NO" if field in BINARY_FIELDS else
            "MULTI_SELECT_ENUM" if field in MULTI_SELECT_FIELDS else
            "NUMERIC_MEASUREMENT" if field in NUMERIC_FIELDS else
            "STATE_CODE" if field in STATE_FIELDS else
            "FREE_TEXT_NONBLANK" if field in FREE_TEXT_FIELDS else
            "SINGLE_SELECT_ENUM"
        ),
        "denominator": acc["blank_count"] + acc["nonblank_count"],
        "blank_count": acc["blank_count"],
        "nonblank_count": acc["nonblank_count"],
    }
    if field in NUMERIC_FIELDS:
        result.update({
            "numeric_grammar": "ASCII signed integer/decimal with optional exponent; observed syntax only, not a validator",
            "numeric_format_counts": [
                {"notation": k[0], "decimal_places": k[1], "sign": k[2], "count": v}
                for k, v in sorted(acc["numeric_format_counts"].items())
            ],
            "numeric_non_numeric_tokens": [
                {"value": value, "count": count}
                for value, count in sorted(acc["numeric_non_numeric_tokens"].items())
            ],
            "numeric_zero_count": acc["numeric_zero_count"],
            "numeric_negative_count": acc["numeric_negative_count"],
            "numeric_negative_zero_count": acc["numeric_negative_zero_count"],
            "numeric_plus_sign_count": acc["numeric_plus_sign_count"],
            "numeric_unsigned_count": acc["numeric_unsigned_count"],
            "numeric_exponent_count": acc["numeric_exponent_count"],
            "numeric_leading_zero_count": acc["numeric_leading_zero_count"],
            "numeric_trailing_decimal_zero_count": acc["numeric_trailing_decimal_zero_count"],
            "descriptive_minimum": str(acc["numeric_min"]) if acc["numeric_min"] is not None else None,
            "descriptive_maximum": str(acc["numeric_max"]) if acc["numeric_max"] is not None else None,
        })
    else:
        result["distinct_nonblank_tokens"] = [
            acc["tokens"][value] for value in sorted(acc["tokens"])
        ]
        if field in MULTI_SELECT_FIELDS:
            result["candidate_delimiter_cell_counts"] = dict(
                sorted(acc["candidate_delimiter_cell_counts"].items())
            )
            result["candidate_delimiter_character_counts"] = dict(
                sorted(acc["candidate_delimiter_character_counts"].items())
            )
            result["multi_select_note"] = (
                "Raw cell strings are counted exactly; all observed Unicode punctuation characters are candidates only. "
                "No cell is split, normalized, or interpreted as a token list."
            )
        if field in STATE_FIELDS:
            result["state_code_note"] = "Observed Train strings only; not an authoritative complete code vocabulary."
        if field in FREE_TEXT_FIELDS:
            result["free_text_note"] = "Exact observed strings are aggregate token keys; no geographic vocabulary is inferred."
    if field == "OFF_ACCIDENT_ORIGIN":
        result["mapping_caveat"] = (
            "Raw column serialization only. The F 7100.2 PDF did not show an exact annotated "
            "OFF_ACCIDENT_ORIGIN overlay at B13; this audit does not resolve that mapping."
        )
    if field == "PIR_RADIUS":
        result["scope_caveat"] = (
            "NOT_FLAMMABLE_IND is excluded. No row-level relationship or sentinel meaning is assessed."
        )
    return result


def run_audit(archive_path: Path) -> dict[str, object]:
    require_locked_contract()
    spec = io_guard.ExpectedArtifactSpec(
        artifact_name=PHMSA_SOURCE_PROFILE["artifact_name"],
        expected_size_bytes=PHMSA_SOURCE_PROFILE["expected_size_bytes"],
        expected_sha256=PHMSA_SOURCE_PROFILE["expected_sha256"],
        expected_kind="zip",
        member_name=PHMSA_SOURCE_PROFILE["member_name"],
        member_size_bytes=PHMSA_SOURCE_PROFILE["member_size_bytes"],
        member_sha256=PHMSA_SOURCE_PROFILE["member_sha256"],
        max_member_size_bytes=64 * 1024 * 1024,
        max_compression_ratio=25.0,
    )
    # This verifies the whole archive SHA-256, exact member identity/size/SHA-256,
    # ZIP safety constraints, and reads the member fully in memory before parsing.
    member_bytes, audit = io_guard.read_verified_zip_member(
        str(archive_path), spec, repository_root=str(SCRIPT_REPO_ROOT)
    )
    try:
        decoded = member_bytes.decode("cp1252")
    except UnicodeDecodeError as exc:
        raise RuntimeError("Verified member could not be decoded using locked cp1252 encoding") from exc

    reader = csv.DictReader(
        io.StringIO(decoded, newline=""),
        delimiter="\t",
        quoting=csv.QUOTE_NONE,
        restkey=EXTRA_FIELDS_KEY,
        restval=None,
    )
    headers = reader.fieldnames
    if headers is None:
        raise RuntimeError("Source member has no header")
    if len(headers) != len(set(headers)):
        raise RuntimeError("Source header contains duplicate column names")
    if EXTRA_FIELDS_KEY in headers:
        raise RuntimeError("Source header collides with the row-width sentinel")
    required_headers = set(LOCKED_FIELDS) | {"IYEAR"}
    missing_headers = sorted(required_headers - set(headers))
    if missing_headers:
        raise RuntimeError("Source header is missing required locked columns: " + ", ".join(missing_headers))

    accumulators = {field: new_field_accumulator() for field in LOCKED_FIELDS}
    train_year_counts: Counter[int] = Counter()
    train_count = 0

    for row in reader:
        # Structural width validation only: no non-IYEAR value is interpreted here.
        if EXTRA_FIELDS_KEY in row or any(
            value is None for key, value in row.items() if key != EXTRA_FIELDS_KEY
        ):
            raise RuntimeError("Source contains a row with a field-count mismatch")

        year_raw = row.get("IYEAR")
        if not isinstance(year_raw, str) or YEAR_RE.fullmatch(year_raw) is None:
            raise RuntimeError("Source contains a blank or invalid IYEAR; audit stopped")
        year = int(year_raw)

        if not 2010 <= year <= 2017:
            # DictReader has parsed the row, but no other field value is accessed,
            # interpreted, aggregated, logged, or retained for non-Train rows.
            del row
            continue

        train_count += 1
        train_year_counts[year] += 1
        for field in LOCKED_FIELDS:
            inspect_train_value(field, row[field], accumulators[field])
        del row

    if train_count != 985:
        raise RuntimeError(
            f"Train row-count assertion failed: expected 985, observed {train_count}"
        )

    fields = {
        field: finalize_field(field, accumulators[field])
        for field in LOCKED_FIELDS
    }
    return {
        "audit": "STAGE_3_READ_ONLY_TRAIN_ONLY_SERIALIZATION_AUDIT",
        "status": "COMPLETED_AGGREGATE_ONLY",
        "source": {
            "artifact_name": PHMSA_SOURCE_PROFILE["artifact_name"],
            "expected_archive_size_bytes": PHMSA_SOURCE_PROFILE["expected_size_bytes"],
            "expected_archive_sha256": PHMSA_SOURCE_PROFILE["expected_sha256"],
            "member_name": PHMSA_SOURCE_PROFILE["member_name"],
            "expected_member_size_bytes": PHMSA_SOURCE_PROFILE["member_size_bytes"],
            "expected_member_sha256": PHMSA_SOURCE_PROFILE["member_sha256"],
            "verification": "IO Guard v1.1 read_verified_zip_member; archive and member identity verified",
            "observed_member_size_bytes": audit.observed_size_bytes,
            "observed_member_sha256": audit.observed_sha256,
        },
        "parser_profile": {
            "delimiter": "TAB",
            "encoding": "cp1252",
            "quoting": "csv.QUOTE_NONE",
            "parser": "csv.DictReader",
        },
        "semantic_inspection_boundary": {
            "partition": "IYEAR 2010..2017",
            "expected_train_rows": 985,
            "observed_train_rows": train_count,
            "train_year_counts": dict(sorted(train_year_counts.items())),
            "non_train_field_values": "not accessed semantically, aggregated, logged, or retained",
            "dictreader_limitation": (
                "DictReader parses all fields in each row. For non-Train rows, only IYEAR is "
                "semantically inspected; other parsed values are used only for structural width "
                "validation and then discarded."
            ),
            "retained_data": "aggregate counters only; no row-level records",
            "report_type": "excluded",
        },
        "io_guard_audit": {
            "operation": audit.operation,
            "status": audit.status,
            "artifact_name": audit.artifact_name,
            "member_name": audit.member_name,
            "observed_size_bytes": audit.observed_size_bytes,
            "observed_sha256": audit.observed_sha256,
            "timestamp_utc": audit.timestamp_utc,
        },
        "fields": fields,
        "interpretation_limits": [
            "Observations describe only the 985 Train rows; they are not exhaustive later-year vocabularies.",
            "Observed numeric minima/maxima are descriptive, not permissible bounds.",
            "Blanks are not converted to NO, zero, N/A, or Unknown.",
            "No validators, MDM, preprocessing, model fitting, CV, calibration, conformal, SHAP, or training are performed.",
            "No REPORT_TYPE stratification or NOT_FLAMMABLE_IND relationship is assessed.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", default=DEFAULT_ARCHIVE, help="Absolute path to the locked PHMSA ZIP archive")
    args = parser.parse_args()
    archive_path = Path(args.archive).expanduser()
    if not archive_path.is_absolute():
        print("ERROR: archive path must be absolute", file=sys.stderr)
        return 2
    try:
        result = run_audit(archive_path)
    except Exception as exc:
        # Never print row content, field values, or raw exception payloads.
        print(f"STAGE 3 STOPPED: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=True, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
