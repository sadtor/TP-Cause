"""Synthetic-only Stage 6D-4 opt-in MDM builder integration tests."""
from __future__ import annotations

import csv
import inspect
import io
import sys
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from tp_cause import mdm_builder as builder_module  # noqa: E402
from tp_cause.mdm_builder import (
    MDMBuildResult, MDMBuilderError, RowIntegrityError,
    build_from_rows, build_from_rows_with_validation_adapter,
)
from tp_cause.mdm_validation_adapter_prototype import (
    RawMDMValues, export_production_mdm_validators, guard_predictive_feature_matrix,
)
from tp_cause.tristate_validation_prototype import (
    ContextDatum, KnowledgeStatus, Outcome, PrototypeNotProductionReady,
    ReasonCode, SourceRowContext, ValidationRule, ValidationScope,
)


def datum(value, status=KnowledgeStatus.KNOWN, refs=("synthetic:evidence",)):
    return ContextDatum(value=value, status=status, evidence_refs=tuple(refs))


def make_context(row_id="row:1", revision_status=KnowledgeStatus.KNOWN):
    return SourceRowContext(
        event_year=datum(2024), export_schema=datum("synthetic-schema"),
        form_revision=datum(
            "synthetic-rev-v1" if revision_status == KnowledgeStatus.KNOWN else None,
            revision_status,
            ("synthetic:revision",) if revision_status == KnowledgeStatus.KNOWN else (),
        ),
        report_lifecycle=datum("ORIGINAL"), report_received_date=datum("2024-02-01"),
        source_artifact=datum("synthetic-fixture"), row_locator=datum(row_id),
        provenance=datum("synthetic-test"),
    )


def make_rule(scope=ValidationScope.VERSIONED_TOKEN_DOMAIN, field_name='SYNTHETIC_FIELD'):
    return ValidationRule(
        rule_id="SYNTHETIC.BUILDER.RULE", rule_version="1.0",
        field_name=field_name, scope=scope, accepted_values=("A",),
        exhaustive=False, evidence_refs=("synthetic:rule-evidence",),
        required_context=("form_revision",),
        allowed_form_revisions=("synthetic-rev-v1",),
    )


def fake_build_result():
    return MDMBuildResult(
        artifacts={}, row_count=1, source_column_count=1,
        partition_counts={}, artifact_sha256={}, source_identity={"fixture": "synthetic"},
    )


class TestMDMBuilderTriStateIntegration(unittest.TestCase):
    def call_wrapper(self, rows, contexts, rule=None):
        with patch("tp_cause.mdm_builder.build_from_rows", return_value=fake_build_result()) as base:
            result = build_from_rows_with_validation_adapter(
                rows, row_contexts=contexts,
                validation_rule_registry={"SYNTHETIC_FIELD": rule or make_rule()},
                source_columns=("SYNTHETIC_FIELD",),
                class_index_map={}, source_identity={"fixture": "synthetic"},
            )
        return result, base

    def test_legacy_builder_signature_is_unchanged(self):
        params = inspect.signature(build_from_rows).parameters
        self.assertNotIn("row_contexts", params)
        self.assertNotIn("validation_rule_registry", params)
        self.assertNotIn("validation_adapter", params)

    def test_legacy_builder_is_unchanged_when_opt_in_hook_is_unused(self):
        self.assertEqual(build_from_rows.__name__, "build_from_rows")
        self.assertNotIn("validation_results", MDMBuildResult.__dataclass_fields__)

    def test_opt_in_wrapper_delegates_to_legacy_builder_once(self):
        result, base = self.call_wrapper([{"SYNTHETIC_FIELD": "A"}], (make_context(),))
        base.assert_called_once()
        self.assertEqual(result.build_result.row_count, 1)
        self.assertEqual(len(result.validation_results), 1)
        self.assertEqual(result.validation_results[0].validation_sidecar.records[0].outcome, Outcome.VALID)

    def test_raw_values_remain_exact_and_separate_from_sidecar(self):
        result, _ = self.call_wrapper([{"SYNTHETIC_FIELD": " A "}], (make_context(),))
        adapter_result = result.validation_results[0]
        self.assertIsInstance(adapter_result.raw_mdm, RawMDMValues)
        self.assertEqual(adapter_result.raw_mdm.values["SYNTHETIC_FIELD"], " A ")
        self.assertNotIn("SYNTHETIC_FIELD", adapter_result.validation_sidecar.__dict__)

    def test_blank_values_use_missingness_boundary_without_tri_state(self):
        result, _ = self.call_wrapper([{"SYNTHETIC_FIELD": "  "}], (make_context(),))
        record = result.validation_results[0].validation_sidecar.records[0]
        self.assertTrue(record.missingness_boundary_required)
        self.assertIsNone(record.outcome)
        self.assertIsNone(record.reason_code)

    def test_missing_context_fails_closed(self):
        result, _ = self.call_wrapper([{"SYNTHETIC_FIELD": "A"}], (None,))
        record = result.validation_results[0].validation_sidecar.records[0]
        self.assertEqual(record.outcome, Outcome.UNRESOLVED)
        self.assertEqual(record.reason_code, ReasonCode.CONTEXT_MISSING)

    def test_wrong_context_type_fails_closed(self):
        result, _ = self.call_wrapper(
            [{"SYNTHETIC_FIELD": "A"}], ({"form_revision": "synthetic-rev-v1"},)
        )
        record = result.validation_results[0].validation_sidecar.records[0]
        self.assertEqual(record.outcome, Outcome.UNRESOLVED)
        self.assertEqual(record.reason_code, ReasonCode.CONTEXT_MISSING)

    def test_inferred_context_fails_closed(self):
        result, _ = self.call_wrapper(
            [{"SYNTHETIC_FIELD": "A"}],
            (make_context(revision_status=KnowledgeStatus.INFERRED),),
        )
        record = result.validation_results[0].validation_sidecar.records[0]
        self.assertEqual(record.outcome, Outcome.UNRESOLVED)
        self.assertEqual(record.reason_code, ReasonCode.CONTEXT_INFERRED_NOT_AUTHORIZED)

    def test_conflicting_context_fails_closed(self):
        conflict = SourceRowContext(
            event_year=datum(2024), export_schema=datum("schema"),
            form_revision=datum(None, KnowledgeStatus.CONFLICT, ()),
            report_lifecycle=datum("ORIGINAL"), report_received_date=datum("2024-02-01"),
            source_artifact=datum("fixture"), row_locator=datum("row:1"),
            provenance=datum("synthetic"),
        )
        result, _ = self.call_wrapper([{"SYNTHETIC_FIELD": "A"}], (conflict,))
        record = result.validation_results[0].validation_sidecar.records[0]
        self.assertEqual(record.outcome, Outcome.UNRESOLVED)
        self.assertEqual(record.reason_code, ReasonCode.CONTEXT_CONFLICT)

    def test_opaque_preservation_is_field_blocked(self):
        result, _ = self.call_wrapper(
            [{"SYNTHETIC_FIELD": "A"}], (None,), make_rule(ValidationScope.OPAQUE_PRESERVATION)
        )
        record = result.validation_results[0].validation_sidecar.records[0]
        self.assertEqual(record.outcome, Outcome.UNRESOLVED)
        self.assertEqual(record.reason_code, ReasonCode.FIELD_BLOCKED)

    def test_context_isolation_between_rows(self):
        result, _ = self.call_wrapper(
            [{"SYNTHETIC_FIELD": "A"}, {"SYNTHETIC_FIELD": "A"}],
            (make_context("row:1"), make_context("row:2")),
        )
        first, second = result.validation_results
        self.assertNotEqual(first.validation_sidecar.context_fingerprint,
                            second.validation_sidecar.context_fingerprint)

    def test_context_count_mismatch_fails_closed(self):
        with self.assertRaises(RowIntegrityError):
            self.call_wrapper([{"SYNTHETIC_FIELD": "A"}], ())

    def test_invalid_context_sequence_fails_closed(self):
        with self.assertRaises(MDMBuilderError):
            self.call_wrapper([{"SYNTHETIC_FIELD": "A"}], None)

    def test_validation_metadata_cannot_enter_predictive_feature_matrix(self):
        result, _ = self.call_wrapper([{"SYNTHETIC_FIELD": "A"}], (make_context(),))
        with self.assertRaises(PrototypeNotProductionReady):
            guard_predictive_feature_matrix({"row:1": {"validation": result.validation_results[0]}})

    def test_production_export_remains_fail_closed(self):
        with self.assertRaises(PrototypeNotProductionReady):
            export_production_mdm_validators()



    def test_synthetic_builder_path_runs_without_io_and_preserves_four_state_missingness(self):
        class_map = {
            "mapping_version": "1.0", "target_field": "CAUSE",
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
        columns = list(builder_module.PRIMARY_SET_A) + [
            "REPORT_NUMBER", "IYEAR", "CAUSE", "SYNTHETIC_FIELD",
        ]
        row = {field: "synthetic-value" for field in builder_module.PRIMARY_SET_A}
        row.update({
            "REPORT_NUMBER": "SYNTHETIC-001", "IYEAR": "2010",
            "CAUSE": "EQUIPMENT FAILURE", "SYNTHETIC_FIELD": "A",
            "FEDERAL": "  ",
        })
        validators = {
            field: (lambda value: isinstance(value, str))
            for field in builder_module.PRIMARY_SET_A
        }
        with patch("builtins.open", side_effect=AssertionError("synthetic path attempted file I/O")):
            result = build_from_rows_with_validation_adapter(
                [row], row_contexts=(make_context(),),
                validation_rule_registry={
                    "SYNTHETIC_FIELD": make_rule(),
                    "FEDERAL": make_rule(field_name="FEDERAL"),
                },
                source_columns=columns, class_index_map=class_map,
                source_identity={"fixture": "synthetic-only"},
                validators=validators,
            )
        self.assertEqual(result.build_result.row_count, 1)
        records = {record.field_name: record for record in
                   result.validation_results[0].validation_sidecar.records}
        self.assertEqual(records["SYNTHETIC_FIELD"].outcome, Outcome.VALID)
        self.assertTrue(records["FEDERAL"].missingness_boundary_required)
        self.assertIsNone(records["FEDERAL"].outcome)
        self.assertIsNone(records["FEDERAL"].reason_code)
        self.assertEqual(result.validation_results[0].raw_mdm.values["FEDERAL"], "  ")
        missingness = list(csv.DictReader(io.StringIO(
            result.build_result.artifacts["mdm_missingness.csv"].decode("utf-8")
        )))
        federal = next(item for item in missingness if item["SOURCE_FIELD"] == "FEDERAL")
        self.assertEqual(federal["MISSINGNESS_STATE"], "ELIGIBLE_BUT_BLANK")


if __name__ == "__main__":
    unittest.main()
