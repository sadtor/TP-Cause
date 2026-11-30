"""Synthetic-only tests for the Stage 6D-3B MDM validation adapter."""
from __future__ import annotations

import sys
from dataclasses import FrozenInstanceError
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from tp_cause.tristate_validation_prototype import (  # noqa: E402
    ContextDatum, KnowledgeStatus, Outcome, PrototypeNotProductionReady,
    ReasonCode, SourceRowContext, ValidationRule, ValidationScope,
)
from tp_cause.mdm_validation_adapter_prototype import (  # noqa: E402
    AdapterInputError, RawMDMValues, adapt_synthetic_row,
    build_predictive_feature_row, export_production_mdm_validators,
    guard_predictive_feature_matrix,
)


def datum(value, status=KnowledgeStatus.KNOWN, refs=("synthetic:evidence",)):
    return ContextDatum(value=value, status=status, evidence_refs=tuple(refs))


def make_context(revision_status=KnowledgeStatus.KNOWN):
    return SourceRowContext(
        event_year=datum(2024), export_schema=datum("synthetic-schema-v1"),
        form_revision=datum("synthetic-rev-v1", revision_status,
                            ("synthetic:revision",) if revision_status == KnowledgeStatus.KNOWN else ()),
        report_lifecycle=datum("ORIGINAL"), report_received_date=datum("2024-02-01"),
        source_artifact=datum("synthetic-fixture"), row_locator=datum("row:1"),
        provenance=datum("synthetic-test"),
    )


def make_rule(scope=ValidationScope.VERSIONED_TOKEN_DOMAIN, exhaustive=False):
    return ValidationRule(
        rule_id="SYNTHETIC.FIELD.RULE", rule_version="1.0",
        field_name="SYNTHETIC_FIELD", scope=scope, accepted_values=("A",),
        exhaustive=exhaustive, evidence_refs=("synthetic:rule-evidence",),
        required_context=("form_revision",),
        allowed_form_revisions=("synthetic-rev-v1",),
    )


class TestMDMValidationAdapterPrototype(unittest.TestCase):
    def adapt(self, value="A", context=None, rule=None):
        return adapt_synthetic_row(
            {"SYNTHETIC_FIELD": value, "OTHER_RAW": "  keep raw  "},
            make_context() if context is None else context,
            {"SYNTHETIC_FIELD": rule or make_rule()},
        )

    def test_exact_match_is_valid_and_auditable(self):
        result = self.adapt()
        record = result.validation_sidecar.records[0]
        self.assertEqual(record.outcome, Outcome.VALID)
        self.assertEqual(record.reason_code, ReasonCode.RULE_MATCH_VERSIONED_TOKEN)
        self.assertEqual(record.evidence_references, ("synthetic:rule-evidence",))
        self.assertEqual(record.context_fingerprint, result.validation_sidecar.context_fingerprint)

    def test_non_exhaustive_absence_is_unresolved(self):
        record = self.adapt("UNSEEN").validation_sidecar.records[0]
        self.assertEqual(record.outcome, Outcome.UNRESOLVED)
        self.assertEqual(record.reason_code, ReasonCode.DOMAIN_NON_EXHAUSTIVE)

    def test_opaque_preservation_is_field_blocked_even_for_candidate_match(self):
        record = self.adapt(rule=make_rule(ValidationScope.OPAQUE_PRESERVATION)).validation_sidecar.records[0]
        self.assertEqual(record.outcome, Outcome.UNRESOLVED)
        self.assertEqual(record.reason_code, ReasonCode.FIELD_BLOCKED)

    def test_blank_values_route_to_missingness_boundary_without_tri_state(self):
        for value in ("", " ", "  \t "):
            with self.subTest(value=repr(value)):
                record = self.adapt(value).validation_sidecar.records[0]
                self.assertTrue(record.missingness_boundary_required)
                self.assertIsNone(record.outcome)
                self.assertIsNone(record.reason_code)

    def test_missing_context_fails_closed(self):
        result = adapt_synthetic_row({"SYNTHETIC_FIELD":"A"}, None, {"SYNTHETIC_FIELD":make_rule()})
        record = result.validation_sidecar.records[0]
        self.assertEqual(record.outcome, Outcome.UNRESOLVED)
        self.assertEqual(record.reason_code, ReasonCode.CONTEXT_MISSING)

    def test_wrong_context_type_fails_closed(self):
        result = adapt_synthetic_row({"SYNTHETIC_FIELD":"A"}, {"form_revision":"synthetic-rev-v1"}, {"SYNTHETIC_FIELD":make_rule()})
        self.assertEqual(result.validation_sidecar.records[0].outcome, Outcome.UNRESOLVED)
        self.assertEqual(result.validation_sidecar.records[0].reason_code, ReasonCode.CONTEXT_MISSING)

    def test_inferred_context_fails_closed(self):
        record = self.adapt(context=make_context(KnowledgeStatus.INFERRED)).validation_sidecar.records[0]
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
        record = self.adapt(context=conflict).validation_sidecar.records[0]
        self.assertEqual(record.outcome, Outcome.UNRESOLVED)
        self.assertEqual(record.reason_code, ReasonCode.CONTEXT_CONFLICT)

    def test_known_year_and_receipt_date_do_not_infer_revision(self):
        unknown = SourceRowContext(
            event_year=datum(2024), export_schema=datum("schema"),
            form_revision=datum(None, KnowledgeStatus.UNKNOWN, ()),
            report_lifecycle=datum("ORIGINAL"), report_received_date=datum("2024-02-01"),
            source_artifact=datum("fixture"), row_locator=datum("row:1"),
            provenance=datum("synthetic"),
        )
        record = self.adapt(context=unknown).validation_sidecar.records[0]
        self.assertEqual(record.outcome, Outcome.UNRESOLVED)
        self.assertEqual(record.reason_code, ReasonCode.REVISION_NOT_MAPPED)

    def test_raw_values_are_preserved_exactly_and_separately(self):
        result = self.adapt(" A ")
        self.assertEqual(result.raw_mdm.values["SYNTHETIC_FIELD"], " A ")
        self.assertEqual(result.raw_mdm.values["OTHER_RAW"], "  keep raw  ")
        self.assertEqual(result.validation_sidecar.records[0].outcome, Outcome.UNRESOLVED)
        self.assertNotIn("SYNTHETIC_FIELD", result.validation_sidecar.__dict__)

    def test_raw_output_mapping_is_immutable(self):
        raw = RawMDMValues({"A":" raw "})
        with self.assertRaises(TypeError):
            raw.values["A"]="changed"

    def test_sidecar_is_immutable(self):
        with self.assertRaises(FrozenInstanceError):
            self.adapt().validation_sidecar.records = ()

    def test_registry_requires_typed_rules_and_exact_keys(self):
        with self.assertRaises(AdapterInputError):
            adapt_synthetic_row({"SYNTHETIC_FIELD":"A"}, make_context(), {"SYNTHETIC_FIELD":"bad"})
        with self.assertRaises(AdapterInputError):
            adapt_synthetic_row({"SYNTHETIC_FIELD":"A"}, make_context(), {"OTHER":make_rule()})

    def test_feature_allowlist_projects_raw_only(self):
        result = self.adapt()
        features = build_predictive_feature_row(result.raw_mdm, ("OTHER_RAW",))
        self.assertEqual(dict(features), {"OTHER_RAW":"  keep raw  "})

    def test_feature_allowlist_rejects_metadata_names(self):
        with self.assertRaises(PrototypeNotProductionReady):
            build_predictive_feature_row(self.adapt().raw_mdm, ("OUTCOME",))

    def test_feature_matrix_guard_rejects_metadata_keys_and_values(self):
        with self.assertRaises(PrototypeNotProductionReady):
            guard_predictive_feature_matrix({"row:1":{"REASON_CODE":"VALID"}})
        with self.assertRaises(PrototypeNotProductionReady):
            guard_predictive_feature_matrix({"row:1":{"ordinary":Outcome.VALID}})

    def test_opaque_field_is_blocked_even_when_context_is_missing(self):
        opaque = make_rule(ValidationScope.OPAQUE_PRESERVATION)
        result = adapt_synthetic_row(
            {"SYNTHETIC_FIELD": "A"}, None, {"SYNTHETIC_FIELD": opaque}
        )
        record = result.validation_sidecar.records[0]
        self.assertEqual(record.outcome, Outcome.UNRESOLVED)
        self.assertEqual(record.reason_code, ReasonCode.FIELD_BLOCKED)

    def test_feature_matrix_guard_rejects_context_metadata_and_nested_values(self):
        with self.assertRaises(PrototypeNotProductionReady):
            guard_predictive_feature_matrix({"row:1": {"FORM_REVISION": "Rev X"}})
        with self.assertRaises(PrototypeNotProductionReady):
            guard_predictive_feature_matrix({"row:1": {"ordinary": {"context": "hidden"}}})

    def test_feature_matrix_guard_accepts_ordinary_raw_values(self):
        guard_predictive_feature_matrix({"row:1":{"FIELD":"raw token"}})

    def test_identical_inputs_are_deterministic(self):
        first, second = self.adapt(), self.adapt()
        self.assertEqual(first.raw_mdm.values, second.raw_mdm.values)
        self.assertEqual(first.validation_sidecar, second.validation_sidecar)

    def test_context_isolation_between_rows(self):
        first = self.adapt(context=make_context())
        second_context = SourceRowContext(
            event_year=datum(2025), export_schema=datum("schema-2"),
            form_revision=datum("synthetic-rev-v1"), report_lifecycle=datum("ORIGINAL"),
            report_received_date=datum("2025-02-01"), source_artifact=datum("fixture"),
            row_locator=datum("row:2"), provenance=datum("synthetic"),
        )
        second = self.adapt(context=second_context)
        self.assertNotEqual(first.validation_sidecar.context_fingerprint, second.validation_sidecar.context_fingerprint)
        self.assertEqual(first.validation_sidecar.records[0].context_fingerprint, first.validation_sidecar.context_fingerprint)
        self.assertEqual(second.validation_sidecar.records[0].context_fingerprint, second.validation_sidecar.context_fingerprint)

    def test_production_export_always_fails_closed(self):
        with self.assertRaises(PrototypeNotProductionReady):
            export_production_mdm_validators()

    def test_missing_registered_field_fails_closed(self):
        with self.assertRaises(AdapterInputError):
            adapt_synthetic_row({"OTHER":"x"}, make_context(), {"SYNTHETIC_FIELD":make_rule()})



    def test_feature_matrix_guard_rejects_all_adapter_layer_objects(self):
        from tp_cause.mdm_validation_adapter_prototype import (
            FieldValidationAudit, MDMValidationAdapterResult, ValidationSidecar,
        )
        rule = make_rule()
        raw = RawMDMValues({"SYNTHETIC_FIELD": "A"})
        fingerprint = make_context().fingerprint
        audit = FieldValidationAudit(
            "SYNTHETIC_FIELD", Outcome.VALID, ReasonCode.RULE_MATCH_VERSIONED_TOKEN,
            rule.rule_id, rule.rule_version, rule.evidence_refs, fingerprint, False,
        )
        sidecar = ValidationSidecar((audit,), fingerprint)
        result = MDMValidationAdapterResult(raw, sidecar)
        for value in (raw, audit, sidecar, result, rule):
            with self.subTest(value_type=type(value).__name__):
                with self.assertRaises(PrototypeNotProductionReady):
                    guard_predictive_feature_matrix({"row:1": {"ordinary": value}})


if __name__ == "__main__":
    unittest.main()
