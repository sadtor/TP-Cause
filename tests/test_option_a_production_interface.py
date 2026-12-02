"""Synthetic-only tests for Stage 6D-5 Option A.

No PHMSA archive is accessed. Run at repository root:
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -v
"""
import csv
import hashlib
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from tp_cause import io_guard
from tp_cause.mdm_builder import (
    MDMBuilderError, SchemaLockError, build_from_rows, build_from_archive,
    build_option_a_from_rows, build_option_a_from_archive, write_option_a_build, PRIMARY_SET_A,
    PHMSA_SOURCE_PROFILE, EXPECTED_PARTITION_COUNTS, PARTITIONS,
    _parse_positional_source,
)
from tp_cause.primary_set_a_validators import (
    OPTION_A_READY_FIELDS, OPTION_A_DESIGN_CANDIDATE_FIELDS,
    OPTION_A_BLOCKED_FIELDS, ValidatorReadinessError,
    export_production_validators, export_option_a_ready_validators,
)


def class_map():
    path = Path(__file__).resolve().parents[1] / "config" / "class_index_map.json"
    return json.loads(path.read_text(encoding="utf-8"))


def strict_identity():
    return {
        "artifact_name": PHMSA_SOURCE_PROFILE["artifact_name"],
        "archive_size_bytes": PHMSA_SOURCE_PROFILE["expected_size_bytes"],
        "archive_sha256": PHMSA_SOURCE_PROFILE["expected_sha256"],
        "member_name": PHMSA_SOURCE_PROFILE["member_name"],
        "member_size_bytes": PHMSA_SOURCE_PROFILE["member_size_bytes"],
        "member_sha256": PHMSA_SOURCE_PROFILE["member_sha256"],
        "expected_kind": "zip",
        "parsing_profile": {"delimiter": "\t", "encoding": "cp1252", "quoting": "QUOTE_NONE"},
        "positional_header_contract": {
            "physical_header_positions": 623,
            "unique_nonblank_named_columns": 621,
            "unnamed_position_count": 2,
            "unnamed_physical_indices": [621, 622],
            "row_width_physical_fields": 623,
        },
    }


def synthetic_fixture():
    columns = list(dict.fromkeys(["REPORT_NUMBER", "IYEAR", "CAUSE"] + list(PRIMARY_SET_A) + ["NOT_FLAMMABLE_IND"]))
    while len(columns) < 621:
        columns.append("ZZ_SYNTHETIC_FIELD_%03d" % len(columns))
    years = []
    for partition, (start, end) in PARTITIONS.items():
        years.extend(start + (i % (end - start + 1))
                     for i in range(EXPECTED_PARTITION_COUNTS[partition]))
    raw_classes = [x["raw_value"] for x in class_map()["classes"]]
    valid = {
        "MOP_PSIG": "0", "PIR_RADIUS": "1.25", "OFF_WATER_DEPTH": "2",
        "WATER_DEPTH": "UNKNOWN", "ONSHORE_STATE_ABBREVIATION": "TX",
        "OFFSHORE_STATE_ABBREVIATION": "CA", "OFFSHORE_COUNTY_NAME": "County",
        "FEDERAL": "YES", "LOCATION_TYPE": "OPERATOR-CONTROLLED PROPERTY",
        "CROSSING": "NO", "ON_OFF_SHORE": "ONSHORE",
        "OFF_ACCIDENT_ORIGIN": "", "WATER_CROSSING_IND": "",
        "NOT_FLAMMABLE_IND": "", "PIPE_FACILITY_TYPE": "INTERSTATE",
        "CLASS_LOCATION_TYPE": "CLASS 1 LOCATION", "PRESSURE_RESTRICTION_IND": "NO",
    }
    rows = []
    for i, year in enumerate(years):
        row = {field: "" for field in columns}
        row.update({"REPORT_NUMBER": "SYN-%04d" % i, "IYEAR": str(year),
                    "CAUSE": raw_classes[i % 8]})
        row.update(valid)
        rows.append(row)
    return columns, rows


class OptionAValidatorExportTests(unittest.TestCase):
    def test_exact_13_16_4_partition_and_immutable_ready_export(self):
        self.assertEqual((len(OPTION_A_READY_FIELDS), len(OPTION_A_DESIGN_CANDIDATE_FIELDS),
                          len(OPTION_A_BLOCKED_FIELDS)), (13, 16, 4))
        self.assertEqual(OPTION_A_READY_FIELDS | OPTION_A_DESIGN_CANDIDATE_FIELDS |
                         OPTION_A_BLOCKED_FIELDS, frozenset(PRIMARY_SET_A))
        exported = export_option_a_ready_validators()
        self.assertEqual(frozenset(exported), OPTION_A_READY_FIELDS)
        with self.assertRaises(TypeError):
            exported["ROAD_TYPE"] = lambda _: True
        with self.assertRaises(ValidatorReadinessError):
            export_production_validators()


class OptionABuildTests(unittest.TestCase):
    def setUp(self):
        self.columns, self.rows = synthetic_fixture()

    def build(self, rows=None, **kwargs):
        return build_option_a_from_rows(
            self.rows if rows is None else rows, source_columns=self.columns,
            class_index_map=class_map(), source_identity=strict_identity(), **kwargs
        )

    def test_strict_source_profile_cannot_be_disabled(self):
        with self.assertRaises(MDMBuilderError):
            self.build(strict_source_profile=False)

    def test_wrong_positional_profile_fails_closed(self):
        identity = strict_identity()
        identity["positional_header_contract"]["physical_header_positions"] = 622
        with self.assertRaises(SchemaLockError):
            build_option_a_from_rows(self.rows, source_columns=self.columns,
                class_index_map=class_map(), source_identity=identity)

    def test_locked_archive_limits_are_enforced_before_any_file_read(self):
        spec = io_guard.ExpectedArtifactSpec(
            artifact_name=PHMSA_SOURCE_PROFILE["artifact_name"],
            expected_size_bytes=PHMSA_SOURCE_PROFILE["expected_size_bytes"],
            expected_sha256=PHMSA_SOURCE_PROFILE["expected_sha256"],
            expected_kind="zip", member_name=PHMSA_SOURCE_PROFILE["member_name"],
            member_size_bytes=PHMSA_SOURCE_PROFILE["member_size_bytes"],
            member_sha256=PHMSA_SOURCE_PROFILE["member_sha256"],
            max_member_size_bytes=64 * 1024 * 1024, max_compression_ratio=26.0)
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(MDMBuilderError):
                build_option_a_from_archive(str(Path(temp) / "must-not-be-opened.zip"),
                    archive_spec=spec, repository_root=temp, class_index_map=class_map())

    def test_full_strict_synthetic_shape_and_eight_classes(self):
        result = self.build()
        self.assertEqual((result.row_count, result.source_column_count), (2071, 621))
        self.assertEqual(dict(result.partition_counts), EXPECTED_PARTITION_COUNTS)
        quality = json.loads(result.artifacts["mdm_quality_report.json"])
        self.assertEqual(len(quality["target_mapping_counts"]), 8)
        self.assertEqual(quality["option_a_readiness_counts"], {
            "READY_FOR_IMPLEMENTATION": 13, "DESIGN_CANDIDATE": 16,
            "BLOCKED": 4, "EXCLUDED": 0,
        })
        self.assertEqual(quality["missingness_states"], [
            "OBSERVED_VALID", "ELIGIBLE_BUT_BLANK", "STRUCTURAL_NOT_APPLICABLE",
            "GATE_UNKNOWN_PARENT", "INVALID_OR_OUT_OF_DOMAIN",
        ])
        self.assertIn("mdm_gate_parent_context.csv", result.artifacts)
        self.assertIn("mdm_gate_consistency_anomalies.csv", result.artifacts)
        self.assertIn("mdm_noncanonical_parent_values.csv", result.artifacts)

    def test_gate_state_precedence_and_separate_anomaly_ledgers(self):
        rows = [dict(row) for row in self.rows]
        rows[0]["PIR_RADIUS"] = ""
        rows[0]["NOT_FLAMMABLE_IND"] = "NOT FLAMMABLE"
        rows[1]["PIR_RADIUS"] = ""
        rows[1]["NOT_FLAMMABLE_IND"] = ""
        rows[2]["WATER_DEPTH"] = ""
        rows[2]["CROSSING"] = "YES"
        rows[2]["WATER_CROSSING_IND"] = ""
        rows[3]["WATER_DEPTH"] = ""
        rows[3]["CROSSING"] = "NO"
        rows[3]["WATER_CROSSING_IND"] = "YES"
        rows[4]["PIR_RADIUS"] = "1.5"
        rows[4]["NOT_FLAMMABLE_IND"] = ""
        rows[5]["WATER_CROSSING_IND"] = "NO"

        result = self.build(rows)
        missing = {
            (row["REPORT_NUMBER"], row["SOURCE_FIELD"]): row["MISSINGNESS_STATE"]
            for row in csv.DictReader(io.StringIO(
                result.artifacts["mdm_missingness.csv"].decode("utf-8")))
        }
        self.assertEqual(missing[("SYN-0000", "PIR_RADIUS")], "STRUCTURAL_NOT_APPLICABLE")
        self.assertEqual(missing[("SYN-0001", "PIR_RADIUS")], "GATE_UNKNOWN_PARENT")
        self.assertEqual(missing[("SYN-0002", "WATER_DEPTH")], "GATE_UNKNOWN_PARENT")
        self.assertEqual(missing[("SYN-0003", "WATER_DEPTH")], "STRUCTURAL_NOT_APPLICABLE")
        self.assertEqual(missing[("SYN-0004", "PIR_RADIUS")], "OBSERVED_VALID")

        consistency = list(csv.DictReader(io.StringIO(
            result.artifacts["mdm_gate_consistency_anomalies.csv"].decode("utf-8"))))
        noncanonical = list(csv.DictReader(io.StringIO(
            result.artifacts["mdm_noncanonical_parent_values.csv"].decode("utf-8"))))
        self.assertEqual(
            [(row["REPORT_NUMBER"], row["RULE_ID"]) for row in consistency],
            [("SYN-0003", "ONSHORE_CROSSING_NO_WITH_WATER_CROSSING_YES")],
        )
        self.assertEqual(
            [(row["REPORT_NUMBER"], row["PARENT_FIELD"], row["RAW_VALUE"])
             for row in noncanonical],
            [("SYN-0005", "WATER_CROSSING_IND", "NO")],
        )

    def test_candidate_and_blocked_values_are_unresolved_and_raw_preserved(self):
        rows = [dict(r) for r in self.rows]
        rows[0]["COMMODITY_RELEASED_TYPE"] = "SYNTHETIC UNKNOWN TOKEN"
        rows[0]["RAILROAD_TYPE"] = "opaque;raw"
        result = self.build(rows)
        side = list(csv.DictReader(io.StringIO(
            result.artifacts["mdm_validation_sidecar.csv"].decode("utf-8"))))
        candidate = next(x for x in side if x["REPORT_NUMBER"] == "SYN-0000"
                         and x["SOURCE_FIELD"] == "COMMODITY_RELEASED_TYPE")
        blocked = next(x for x in side if x["REPORT_NUMBER"] == "SYN-0000"
                       and x["SOURCE_FIELD"] == "RAILROAD_TYPE")
        self.assertEqual(candidate["VALIDATION_OUTCOME"], "UNRESOLVED")
        self.assertEqual(blocked["VALIDATION_OUTCOME"], "UNRESOLVED")
        self.assertEqual(blocked["REASON_CODE"], "FIELD_BLOCKED")
        self.assertEqual(blocked["RAW_VALUE"], "opaque;raw")
        primary = list(csv.DictReader(io.StringIO(
            result.artifacts["mdm_primary_set_a.csv"].decode("utf-8"))))
        self.assertEqual(primary[0]["RAILROAD_TYPE"], "opaque;raw")

    def test_wrong_schema_and_wrong_row_count_fail_closed(self):
        with self.assertRaises(SchemaLockError):
            build_option_a_from_rows(self.rows, source_columns=self.columns[:-1],
                class_index_map=class_map(), source_identity=strict_identity())
        with self.assertRaises(Exception):
            self.build(self.rows[:-1])

    def test_positional_parser_enforces_623_physical_slots_and_trailing_blanks(self):
        header = self.columns + ["", ""]
        row = ["x" if name else "" for name in header]
        source = "\t".join(header) + "\n" + "\t".join(row) + "\n"
        parsed, rows, contract = _parse_positional_source(source)
        self.assertEqual(len(parsed), 621)
        self.assertEqual(contract["unnamed_physical_indices"], [621, 622])
        self.assertEqual(len(rows), 1)
        with self.assertRaises(SchemaLockError):
            _parse_positional_source("\t".join(self.columns) + "\n")

    def test_manifest_last_publication_uses_io_guard_and_rejects_reuse(self):
        result = self.build()
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            repo, output = base / "repo", base / "external-output"
            repo.mkdir()
            output.mkdir()
            records = write_option_a_build(result, output_root=str(output),
                                           repository_root=str(repo))
            self.assertEqual(list(records)[-1], "mdm_schema_manifest.json")
            manifest = json.loads((output / "mdm_schema_manifest.json").read_text())
            self.assertTrue(manifest["manifest_last_completion_marker"])
            self.assertEqual(manifest["publication_order"][-1], "mdm_schema_manifest.json")
            self.assertTrue((output / "mdm_io_audit.json").is_file())
            with self.assertRaises(Exception):
                write_option_a_build(result, output_root=str(output),
                                     repository_root=str(repo))


class LegacyCompatibilityTests(unittest.TestCase):
    def test_legacy_rows_builder_default_path(self):
        columns = ["REPORT_NUMBER", "IYEAR", "CAUSE"] + list(PRIMARY_SET_A)
        row = {name: "" for name in columns}
        row.update({"REPORT_NUMBER": "LEGACY-1", "IYEAR": "2010",
                    "CAUSE": class_map()["classes"][0]["raw_value"]})
        result = build_from_rows([row], source_columns=columns,
            class_index_map=class_map(), source_identity={"fixture": "synthetic-only"})
        self.assertEqual(result.row_count, 1)
        self.assertNotIn("mdm_validation_sidecar.csv", result.artifacts)

    def test_legacy_archive_builder_non_strict_synthetic_zip(self):
        columns = ["REPORT_NUMBER", "IYEAR", "CAUSE"] + list(PRIMARY_SET_A)
        row = {name: "" for name in columns}
        row.update({"REPORT_NUMBER": "LEGACY-ZIP-1", "IYEAR": "2010",
                    "CAUSE": class_map()["classes"][0]["raw_value"]})
        text = io.StringIO(newline="")
        writer = csv.DictWriter(text, fieldnames=columns, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerow(row)
        member = text.getvalue().encode("cp1252")
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("synthetic.txt", member)
        data = archive.getvalue()
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            repo = base / "repo"
            repo.mkdir()
            path = base / "synthetic.zip"
            path.write_bytes(data)
            spec = io_guard.ExpectedArtifactSpec(
                artifact_name="synthetic_legacy", expected_size_bytes=len(data),
                expected_sha256=hashlib.sha256(data).hexdigest(), expected_kind="zip",
                member_name="synthetic.txt", member_size_bytes=len(member),
                member_sha256=hashlib.sha256(member).hexdigest())
            result = build_from_archive(str(path), archive_spec=spec,
                repository_root=str(repo), class_index_map=class_map(),
                strict_source_profile=False)
        self.assertEqual(result.row_count, 1)
        self.assertNotIn("mdm_validation_sidecar.csv", result.artifacts)


if __name__ == "__main__":
    unittest.main()
