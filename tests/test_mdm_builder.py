"""Synthetic-only acceptance tests for TP-Cause MDM Builder v1."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import sys
import tempfile
import unittest
from unittest import mock
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from tp_cause import io_guard
from tp_cause import mdm_builder as m


CLASS_MAP = {
    "mapping_version": "1.0",
    "target_field": "CAUSE",
    "classes": [
        {"id": "C01", "index": 0, "raw_value": "EQUIPMENT FAILURE"},
        {"id": "C02", "index": 1, "raw_value": "CORROSION FAILURE"},
        {"id": "C03", "index": 2, "raw_value": "MATERIAL FAILURE OF PIPE OR WELD"},
        {"id": "C04", "index": 3, "raw_value": "EXCAVATION DAMAGE"},
        {"id": "C05", "index": 4, "raw_value": "NATURAL FORCE DAMAGE"},
        {"id": "C06", "index": 5, "raw_value": "INCORRECT OPERATION"},
        {"id": "C07", "index": 6, "raw_value": "OTHER OUTSIDE FORCE DAMAGE"},
        {"id": "C08", "index": 7, "raw_value": "OTHER INCIDENT CAUSE"},
    ],
}
SOURCE_IDENTITY = {
    "artifact_name": "synthetic_phmsa_fixture",
    "expected_kind": "synthetic",
    "evidence_scope": "unit-test fixture; not a PHMSA source identity",
}


def make_row(key="SYN-001", year=2010, cause="EQUIPMENT FAILURE"):
    row = {field: "synthetic-value" for field in m.PRIMARY_SET_A}
    row.update({
        "REPORT_NUMBER": key,
        "IYEAR": year,
        "CAUSE": cause,
        "PIPELINE_FUNCTION": "TYPE C GATHERING",
        "COULD_BE_HCA": "",
        "DETERMINATION_METHOD": "",
    })
    return row


def make_columns():
    return list(m.PRIMARY_SET_A) + [
        "REPORT_NUMBER", "IYEAR", "CAUSE", "CAUSE_DETAILS",
        "ROOT_CAUSE_CATEGORY", "G001_EXAMPLE", "J001_EXAMPLE",
        "K001_EXAMPLE", "I001_EXAMPLE", "INTERNAL_INSPECTION_IND",
        "DIAMETER_CHANGE_IND", "OPERATION_COMPLICATIONS_IND",
        "LOW_FLOW_IND", "NARRATIVE", "REPORT_TYPE", "NOT_FLAMMABLE_IND",
    ]


def make_strict_fixture():
    columns = make_columns()
    columns.extend(f"SYNTHETIC_EXTRA_{i:03d}" for i in range(621 - len(columns)))
    rows = []
    serial = 0
    for year, count in ((2010, 985), (2018, 377), (2021, 247), (2023, 374), (2026, 88)):
        for _ in range(count):
            serial += 1
            row = {field: "synthetic-value" for field in columns}
            row.update({
                "REPORT_NUMBER": f"STRICT-{serial:04d}",
                "IYEAR": str(year),
                "CAUSE": "EQUIPMENT FAILURE",
                "PIPELINE_FUNCTION": "TYPE C GATHERING",
            })
            rows.append(row)
    return rows, columns


def strict_validators(exclude=()):
    return {
        field: (lambda value: isinstance(value, str))
        for field in m.PRIMARY_SET_A if field not in set(exclude)
    }


def build(rows=None, **kwargs):
    if rows is None:
        rows = [make_row()]
    if "validators" not in kwargs:
        # Synthetic-only validators: populated fixture strings are valid by fixture construction.
        kwargs["validators"] = {field: lambda value: isinstance(value, str) for field in m.PRIMARY_SET_A}
    return m.build_from_rows(
        rows,
        source_columns=kwargs.pop("source_columns", make_columns()),
        class_index_map=kwargs.pop("class_index_map", CLASS_MAP),
        source_identity=kwargs.pop("source_identity", SOURCE_IDENTITY),
        **kwargs,
    )


def make_positional_header():
    required = list(dict.fromkeys(list(m.REQUIRED_METADATA) + list(m.PRIMARY_SET_A)))
    extras = [f"SYNTHETIC_EXTRA_{i:03d}" for i in range(621 - len(required))]
    return required + extras + ["", ""]


def make_positional_text(header=None, row=None):
    """Build a literal TSV fixture without csv.writer's QUOTE_NONE restrictions.

    The positional parser must receive the quote characters exactly as supplied;
    this helper deliberately performs no CSV quoting, escaping, or normalization.
    """
    header = list(make_positional_header() if header is None else header)
    if row is None:
        row = [""] * len(header)
        values = {
            "REPORT_NUMBER": "SYN-HEADER-001",
            "IYEAR": "2010",
            "CAUSE": "EQUIPMENT FAILURE",
            "SYSTEM_PART_INVOLVED": '"ONSHORE, VALVE SITE"',
        }
        for field, value in values.items():
            # Resolve header identity using the parser's whitespace rule. If a
            # test deliberately removes a required field, leave it absent so
            # the parser—not the fixture helper—raises the expected error.
            index = next(
                (i for i, name in enumerate(header) if name.strip() == field),
                None,
            )
            if index is not None:
                row[index] = value

    return "\t".join(header) + "\n" + "\t".join(row) + "\n"


class TestMDMBuilderSynthetic(unittest.TestCase):
    def test_T01_exact_ordered_33_field_schema_lock(self):
        self.assertEqual(len(m.PRIMARY_SET_A), 33)
        result = build()
        matrix = next(csv.reader(io.StringIO(result.artifacts["mdm_primary_set_a.csv"].decode())))
        self.assertEqual(matrix[6:], list(m.PRIMARY_SET_A))

    def test_T02_all_ten_E7_E8_fields_excluded_from_primary(self):
        result = build()
        matrix = next(csv.reader(io.StringIO(result.artifacts["mdm_primary_set_a.csv"].decode())))
        self.assertTrue(set(m.CONDITIONAL_SET_A).isdisjoint(matrix))
        self.assertEqual(len(m.CONDITIONAL_SET_A), 10)

    def test_T03_four_state_missingness_and_blank_preservation(self):
        self.assertEqual(m.classify_missingness("value", validator=lambda x: x == "value"), "OBSERVED_VALID")
        self.assertEqual(m.classify_missingness(""), "ELIGIBLE_BUT_BLANK")
        self.assertEqual(m.classify_missingness(None, structural_not_applicable=True),
                         "STRUCTURAL_NOT_APPLICABLE")
        self.assertEqual(m.classify_missingness("bad", validator=lambda x: x == "good"),
                         "INVALID_OR_OUT_OF_DOMAIN")
        result = build()
        matrix = list(csv.DictReader(io.StringIO(result.artifacts["mdm_missingness.csv"].decode())))
        blank = next(x for x in matrix if x["SOURCE_FIELD"] == "DETERMINATION_METHOD")
        self.assertEqual(blank["RAW_VALUE"], "")
        self.assertEqual(blank["MISSINGNESS_STATE"], "ELIGIBLE_BUT_BLANK")

    def test_T04_primary_structural_NA_is_rejected_without_a_locked_field_rule(self):
        with self.assertRaises(m.MissingnessError):
            build([make_row()], structural_na_by_key={"SYN-001": ["COULD_BE_HCA"]})
        with self.assertRaises(m.MissingnessError):
            build([make_row()], structural_na_by_key={"SYN-001": ["NOT_A_PRIMARY_FIELD"]})

    def test_T04b_nonblank_primary_values_require_explicit_validators(self):
        with self.assertRaises(m.MissingnessError):
            build([make_row()], validators={})

    def test_T05_exact_CAUSE_mapping_and_fixed_index(self):
        canonical_file_map = json.loads((ROOT / "config" / "class_index_map.json").read_text(encoding="utf-8"))
        self.assertEqual(canonical_file_map, CLASS_MAP)
        lookup, canonical = m.validate_class_index_map(canonical_file_map)
        self.assertEqual(lookup["OTHER INCIDENT CAUSE"], ("C08", 7))
        self.assertEqual(hashlib.sha256(canonical).hexdigest(), m.CLASS_MAP_CANONICAL_SHA256)
        changed = json.loads(json.dumps(CLASS_MAP))
        changed["classes"][0]["raw_value"] = "ALTERED BUT UNIQUE"
        with self.assertRaises(m.TargetMappingError):
            m.validate_class_index_map(changed)
        result = build([make_row(cause="CORROSION FAILURE")])
        row = next(csv.DictReader(io.StringIO(result.artifacts["mdm_row_manifest.csv"].decode())))
        self.assertEqual((row["CAUSE_ID"], row["CAUSE_INDEX"]), ("C02", "1"))

    def test_T06_unexpected_or_variant_CAUSE_fails_closed(self):
        for bad in (None, "", " corrosion failure ", "UNKNOWN CAUSE"):
            with self.subTest(value=bad), self.assertRaises(m.TargetMappingError):
                build([make_row(cause=bad)])

    def test_T07_temporal_partition_boundaries(self):
        expected = {
            2010: "Train", 2017: "Train", 2018: "Validation", 2020: "Validation",
            2021: "Test_1", 2022: "Test_1", 2023: "Test_2", 2025: "Test_2",
            2026: "Partial_2026",
        }
        for year, partition in expected.items():
            self.assertEqual(m.assign_partition(year), partition)
        with self.assertRaises(m.RowIntegrityError):
            m.assign_partition(2009)

    def test_T08_PIPELINE_FUNCTION_unseen_category_is_preserved_and_reported(self):
        row = make_row()
        result = build([row], reference_categories={"PIPELINE_FUNCTION": ["TRANSMISSION"]})
        primary = list(csv.DictReader(io.StringIO(result.artifacts["mdm_primary_set_a.csv"].decode())))
        self.assertEqual(primary[0]["PIPELINE_FUNCTION"], "TYPE C GATHERING")
        quality = json.loads(result.artifacts["mdm_quality_report.json"])
        self.assertEqual(quality["pipeline_function"]["unseen_vs_supplied_reference"],
                         ["TYPE C GATHERING"])
        self.assertIn("no encoder fitting", quality["pipeline_function"]["category_handling"])

    def test_T09_leakage_and_metadata_columns_never_enter_primary_view(self):
        result = build()
        header = next(csv.reader(io.StringIO(result.artifacts["mdm_primary_set_a.csv"].decode())))
        self.assertTrue(set(("CAUSE_DETAILS", "ROOT_CAUSE_CATEGORY", "NARRATIVE",
                             "REPORT_TYPE", "G001_EXAMPLE", "J001_EXAMPLE",
                             "K001_EXAMPLE", "I001_EXAMPLE")).isdisjoint(header))
        exclusions = list(csv.DictReader(io.StringIO(result.artifacts["mdm_exclusion_audit.csv"].decode())))
        dispositions = {x["source_field"]: x["disposition"] for x in exclusions}
        self.assertEqual(dispositions["DIAMETER_CHANGE_IND"],
                         "DEFERRED_CONDITIONAL_SET_A_E7_E8_EXCLUDED_FROM_PRIMARY")

    def test_T10_duplicate_report_number_fails(self):
        with self.assertRaises(m.RowIntegrityError):
            build([make_row("DUP"), make_row("DUP", year=2011)])

    def test_T11_required_schema_and_duplicate_columns_fail(self):
        with self.assertRaises(m.SchemaLockError):
            build(source_columns=["REPORT_NUMBER", "IYEAR", "CAUSE"])
        columns = make_columns()
        with self.assertRaises(m.SchemaLockError):
            build(source_columns=columns + ["CAUSE"])

    def test_T12_manifest_and_artifact_digests_are_emitted(self):
        result = build()
        manifest = json.loads(result.artifacts["mdm_schema_manifest.json"])
        self.assertEqual(manifest["feature_sets"]["Primary_Set_A"], list(m.PRIMARY_SET_A))
        self.assertEqual(manifest["source_identity"], SOURCE_IDENTITY)
        for name, digest in manifest["artifact_sha256"].items():
            self.assertEqual(hashlib.sha256(result.artifacts[name]).hexdigest(), digest)
        self.assertIn("mdm_schema_manifest.json", result.artifact_sha256)
        self.assertEqual(
            manifest["conditional_set_a_gate_policy_version"],
            m.CONDITIONAL_SET_A_GATE_POLICY_VERSION,
        )
        self.assertEqual(
            manifest["conditional_set_a_gate_policy"]["status"],
            "CANDIDATE_RELATIONSHIPS_ONLY_NOT_EXECUTABLE",
        )
        self.assertEqual(
            manifest["layer1_v4_9_source_artifact_provenance"],
            m.LAYER1_V49_PROVENANCE,
        )
        self.assertEqual(
            manifest["locked_source_parsing_profile"], m.SOURCE_PARSE_PROFILE,
        )
        self.assertEqual(
            manifest["phmsa_source_profile"]["expected_sha256"],
            m.PHMSA_SOURCE_PROFILE["expected_sha256"],
        )
        self.assertEqual(
            manifest["phmsa_source_profile"]["status"],
            "EXPECTED_SOURCE_IDENTITY_PROFILE_NOT_RUNTIME_VERIFIED_BY_THIS_BUILD",
        )

    def test_T13_class_map_rejects_noncontiguous_or_duplicate_indices(self):
        bad = json.loads(json.dumps(CLASS_MAP))
        bad["classes"][7]["index"] = 6
        with self.assertRaises(m.TargetMappingError):
            m.validate_class_index_map(bad)

    def test_T14_output_uses_io_guard_external_root_and_no_overwrite(self):
        result = build()
        with tempfile.TemporaryDirectory(prefix="tp-cause-mdm-synthetic-") as tmp:
            root = Path(tmp) / "out"
            root.mkdir()
            records = m.write_build(result, output_root=str(root), repository_root=str(ROOT))
            self.assertEqual(set(records), set(result.artifacts))
            self.assertTrue(all(r.status == "SUCCESS" for r in records.values()))
            self.assertEqual(records["mdm_schema_manifest.json"].details["publication_method"],
                             "hard_link_no_replace" if callable(getattr(io_guard.os, "link", None))
                             else "posix_exclusive_create")
            with self.assertRaises(io_guard.OutputExistsError):
                m.write_build(result, output_root=str(root), repository_root=str(ROOT))

    def test_T15_builder_does_not_perform_preprocessing_or_model_fitting(self):
        result = build()
        quality = json.loads(result.artifacts["mdm_quality_report.json"])
        self.assertFalse(quality["preprocessing_fit_performed"])
        self.assertFalse(quality["model_fit_performed"])

    def test_T17_synthetic_tab_delimited_cp1252_zip_input_is_read_through_io_guard(self):
        columns = make_columns()
        row = make_row()
        row["NARRATIVE"] = "synthetic café narrative"
        stream = io.StringIO(newline="")
        writer = csv.DictWriter(
            stream, fieldnames=columns, delimiter="\t",
            quoting=csv.QUOTE_NONE, lineterminator="\n",
        )
        writer.writeheader()
        writer.writerow({key: row.get(key, "") for key in columns})
        member = stream.getvalue().encode("cp1252")
        with tempfile.TemporaryDirectory() as tmp:
            archive_path = Path(tmp) / "synthetic.zip"
            with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_STORED) as archive:
                archive.writestr("synthetic_member.txt", member)
            archive_bytes = archive_path.read_bytes()
            spec = io_guard.ExpectedArtifactSpec(
                artifact_name="synthetic_archive",
                expected_size_bytes=len(archive_bytes),
                expected_sha256=hashlib.sha256(archive_bytes).hexdigest(),
                expected_kind="zip",
                member_name="synthetic_member.txt",
                member_size_bytes=len(member),
                member_sha256=hashlib.sha256(member).hexdigest(),
            )
            result = m.build_from_archive(
                str(archive_path), archive_spec=spec, repository_root=str(ROOT),
                class_index_map=CLASS_MAP,
                delimiter="\t",
                encoding="cp1252",
                validators={field: lambda value: isinstance(value, str) for field in m.PRIMARY_SET_A},
                strict_source_profile=False,
            )
        manifest = json.loads(result.artifacts["mdm_schema_manifest.json"])
        self.assertEqual(
            manifest["source_identity"]["verification"],
            "IO Guard v1.1 read_verified_zip_member",
        )
        self.assertEqual(manifest["source_identity"]["member_name"], "synthetic_member.txt")
        self.assertEqual(
            manifest["source_identity"]["parsing_profile"],
            {
                "delimiter": "\t",
                "encoding": "cp1252",
                "quoting": "QUOTE_NONE",
                "profile_source": m.SOURCE_PARSE_PROFILE["source"],
                "reader": "csv.DictReader",
            },
        )
        self.assertEqual(manifest["locked_source_parsing_profile"], m.SOURCE_PARSE_PROFILE)
        audit = manifest["source_identity"]["verification_audit"]
        self.assertEqual(audit["status"], "SUCCESS")
        self.assertEqual(audit["observed_member_size_bytes"], len(member))
        self.assertEqual(audit["observed_member_sha256"], hashlib.sha256(member).hexdigest())

    def test_T16_source_profile_strict_checks_are_not_applied_to_synthetic_rows(self):
        result = build()
        self.assertEqual(result.row_count, 1)
        with self.assertRaises(m.SchemaLockError):
            build(strict_source_profile=True)

    def test_T18_strict_mode_requires_all_33_callable_validators_even_for_blank_column(self):
        rows, columns = make_strict_fixture()
        for row in rows:
            row["WATER_DEPTH"] = ""
        with self.assertRaisesRegex(m.MissingnessError, "all 33 Primary Set A fields"):
            m.build_from_rows(
                rows, source_columns=columns, class_index_map=CLASS_MAP,
                source_identity=SOURCE_IDENTITY,
                validators=strict_validators(exclude=("WATER_DEPTH",)),
                strict_source_profile=True,
            )

    def test_T19_strict_mode_reconciles_test_1_partition_count(self):
        rows, columns = make_strict_fixture()
        with mock.patch.dict(m.EXPECTED_PARTITION_COUNTS, {"Test_1": 246}):
            with self.assertRaisesRegex(m.RowIntegrityError, "Test_1 requires 246 rows"):
                m.build_from_rows(
                    rows, source_columns=columns, class_index_map=CLASS_MAP,
                    source_identity=SOURCE_IDENTITY, validators=strict_validators(),
                    strict_source_profile=True,
                )

    def test_T20_strict_mode_reconciles_test_2_partition_count(self):
        rows, columns = make_strict_fixture()
        with mock.patch.dict(m.EXPECTED_PARTITION_COUNTS, {"Test_2": 373}):
            with self.assertRaisesRegex(m.RowIntegrityError, "Test_2 requires 373 rows"):
                m.build_from_rows(
                    rows, source_columns=columns, class_index_map=CLASS_MAP,
                    source_identity=SOURCE_IDENTITY, validators=strict_validators(),
                    strict_source_profile=True,
                )

    def test_T21_structural_na_overrides_are_rejected_before_row_iteration(self):
        def rows_that_must_not_be_consumed():
            raise AssertionError("row iterable was consumed before structural override rejection")
            yield {}
        with self.assertRaises(m.MissingnessError):
            m.build_from_rows(
                rows_that_must_not_be_consumed(),
                source_columns=make_columns(), class_index_map=CLASS_MAP,
                source_identity=SOURCE_IDENTITY,
                validators=strict_validators(),
                structural_na_by_key={"SYN-001": ["COULD_BE_HCA"]},
            )

    def test_T22_strict_archive_parser_rejects_nonlocked_delimiter_before_io(self):
        spec = io_guard.ExpectedArtifactSpec(
            artifact_name="synthetic_archive",
            expected_size_bytes=1,
            expected_sha256="0" * 64,
            expected_kind="zip",
            member_name="synthetic_member.txt",
            member_size_bytes=1,
            member_sha256="0" * 64,
        )
        with self.assertRaisesRegex(m.MDMBuilderError, "locked Layer 1 v4.9"):
            m.build_from_archive(
                "/path/that/must/not/be/read.zip", archive_spec=spec,
                repository_root=str(ROOT), class_index_map=CLASS_MAP,
                delimiter=",", strict_source_profile=True,
            )


    def test_T23_positional_header_contract_preserves_two_unnamed_slots_and_raw_cells(self):
        header = make_positional_header()
        header[header.index("IYEAR")] = " IYEAR "
        columns, rows, contract = m._parse_positional_source(make_positional_text(header))
        self.assertEqual(len(columns), 621)
        self.assertEqual(len(set(columns)), 621)
        self.assertEqual(contract["physical_header_positions"], 623)
        self.assertEqual(contract["unique_nonblank_named_columns"], 621)
        self.assertEqual(contract["unnamed_position_count"], 2)
        self.assertEqual(contract["unnamed_physical_indices"], [621, 622])
        self.assertEqual(rows[0]["IYEAR"], "2010")
        self.assertEqual(rows[0]["SYSTEM_PART_INVOLVED"], '"ONSHORE, VALVE SITE"')
        self.assertNotIn("", rows[0])
        self.assertEqual(len(rows[0]), 621)

    def test_T24_positional_header_rejects_duplicate_names_after_strip(self):
        header = make_positional_header()
        header[-3] = " IYEAR "
        with self.assertRaisesRegex(m.SchemaLockError, "duplicate nonblank"):
            m._parse_positional_source(make_positional_text(header))

    def test_T25_positional_header_rejects_missing_required_field(self):
        header = make_positional_header()
        header[header.index("CAUSE")] = "SYNTHETIC_REPLACEMENT"
        with self.assertRaisesRegex(m.SchemaLockError, "missing required"):
            m._parse_positional_source(make_positional_text(header))

    def test_T26_positional_header_requires_exact_623_positions(self):
        for size in (622, 624):
            with self.subTest(size=size):
                header = make_positional_header()
                if size == 622:
                    header.pop()
                else:
                    header.append("")
                with self.assertRaisesRegex(m.SchemaLockError, "623 physical header positions"):
                    m._parse_positional_source(make_positional_text(header, row=[""] * size))

    def test_T27_positional_rows_require_exact_623_fields(self):
        header = make_positional_header()
        for size in (622, 624):
            with self.subTest(size=size):
                row = [""] * size
                with self.assertRaisesRegex(m.RowIntegrityError, "exactly 623 physical fields"):
                    m._parse_positional_source(make_positional_text(header, row=row))


    def test_T28_strict_archive_path_uses_positional_reader_and_records_header_contract(self):
        profile = m.PHMSA_SOURCE_PROFILE
        spec = io_guard.ExpectedArtifactSpec(
            artifact_name=profile["artifact_name"],
            expected_size_bytes=profile["expected_size_bytes"],
            expected_sha256=profile["expected_sha256"],
            expected_kind="zip",
            member_name=profile["member_name"],
            member_size_bytes=profile["member_size_bytes"],
            member_sha256=profile["member_sha256"],
        )
        member = make_positional_text().encode("cp1252")
        audit = mock.Mock(
            operation="read_verified_zip_member",
            status="SUCCESS",
            observed_size_bytes=len(member),
            observed_sha256=hashlib.sha256(member).hexdigest(),
            timestamp_utc="2026-01-01T00:00:00+00:00",
            details={},
        )
        sentinel = object()
        with mock.patch.object(m.io_guard, "read_verified_zip_member", return_value=(member, audit)):
            with mock.patch.object(m, "build_from_rows", return_value=sentinel) as build_rows:
                result = m.build_from_archive(
                    "/synthetic/mocked-archive.zip",
                    archive_spec=spec,
                    repository_root=str(ROOT),
                    class_index_map=CLASS_MAP,
                    validators={field: lambda value: True for field in m.PRIMARY_SET_A},
                    strict_source_profile=True,
                )
        self.assertIs(result, sentinel)
        args, kwargs = build_rows.call_args
        self.assertEqual(len(kwargs["source_columns"]), 621)
        self.assertEqual(len(set(kwargs["source_columns"])), 621)
        self.assertEqual(args[0][0]["IYEAR"], "2010")
        self.assertEqual(args[0][0]["SYSTEM_PART_INVOLVED"], '"ONSHORE, VALVE SITE"')
        identity = kwargs["source_identity"]
        self.assertEqual(identity["parsing_profile"]["reader"], "csv.reader")
        self.assertEqual(identity["positional_header_contract"]["unnamed_physical_indices"], [621, 622])


    def test_T29_positional_header_requires_exactly_two_unnamed_positions(self):
        for blank_count in (1, 3):
            with self.subTest(blank_count=blank_count):
                header = make_positional_header()
                if blank_count == 1:
                    header[621] = "SYNTHETIC_REPLACEMENT_621"
                else:
                    header[-3] = ""
                with self.assertRaisesRegex(m.SchemaLockError, "621 nonblank named columns and 2 unnamed"):
                    m._parse_positional_source(make_positional_text(header))


    def test_T30_positional_header_requires_unnamed_positions_at_locked_indices(self):
        header = make_positional_header()
        header[620] = ""
        header[621] = "SYNTHETIC_EXTRA_620"
        with self.assertRaisesRegex(m.SchemaLockError, "indices 621 and 622"):
            m._parse_positional_source(make_positional_text(header))


if __name__ == "__main__":
    unittest.main(verbosity=2)
