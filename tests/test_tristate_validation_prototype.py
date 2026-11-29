"""Synthetic-only tests for the Stage 6D-3A tri-state prototype."""
from __future__ import annotations

import sys
from pathlib import Path
import unittest
from dataclasses import FrozenInstanceError

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from tp_cause.tristate_validation_prototype import (  # noqa: E402
    ContextDatum,
    KnowledgeStatus,
    MissingnessPrecedenceError,
    MissingnessState,
    Outcome,
    PrototypeNotProductionReady,
    ReasonCode,
    SourceRowContext,
    UnresolvedResultError,
    ValidationRule,
    ValidationScope,
    ValidationResult,
    evaluate_domain,
    export_production_validators,
    project_to_missingness,
    reject_validation_metadata_as_feature,
    require_resolved,
)


def datum(value=None, status=KnowledgeStatus.UNKNOWN, refs=()):
    return ContextDatum(value=value, status=status, evidence_refs=tuple(refs))


def context(*, revision=None, revision_status=KnowledgeStatus.UNKNOWN,
            schema=None, schema_status=KnowledgeStatus.UNKNOWN,
            received="2020-02-01", received_status=KnowledgeStatus.KNOWN):
    return SourceRowContext(
        event_year=datum(2020, KnowledgeStatus.KNOWN, ("source:IYEAR",)),
        export_schema=datum(schema, schema_status, ("schema:official",) if schema else ()),
        form_revision=datum(
            revision, revision_status, ("form:mapped",) if revision else ()
        ),
        report_lifecycle=datum("ORIGINAL", KnowledgeStatus.KNOWN, ("source:REPORT_TYPE",)),
        report_received_date=datum(
            received, received_status, ("source:REPORT_RECEIVED_DATE",)
        ),
        source_artifact=datum("synthetic-fixture", KnowledgeStatus.KNOWN, ("fixture",)),
        row_locator=datum("row:1", KnowledgeStatus.KNOWN, ("fixture",)),
        provenance=datum("fixture-provenance", KnowledgeStatus.KNOWN, ("fixture",)),
    )


def rule(*, exhaustive=True, required_context=(), revisions=(),
         accepted=("A",), evidence=("evidence:test",)):
    return ValidationRule(
        rule_id="SYNTHETIC.TEST.DOMAIN",
        rule_version="1.0",
        field_name="SYNTHETIC_FIELD",
        scope=(ValidationScope.VERSIONED_TOKEN_DOMAIN if required_context else ValidationScope.OBSERVED_TOKEN_MATCH),
        accepted_values=tuple(accepted),
        exhaustive=exhaustive,
        evidence_refs=tuple(evidence),
        required_context=tuple(required_context),
        allowed_form_revisions=tuple(revisions),
    )


class TestTriStatePrototype(unittest.TestCase):
    def test_exact_match_is_valid_with_controlled_reason(self):
        result = evaluate_domain("A", rule())
        self.assertEqual(result.outcome, Outcome.VALID)
        self.assertEqual(result.reason_code, ReasonCode.RULE_MATCH_VERSIONED_TOKEN)
        self.assertEqual(require_resolved(result), Outcome.VALID)

    def test_closed_complete_domain_violation_is_invalid(self):
        result = evaluate_domain("B", rule(exhaustive=True))
        self.assertEqual(result.outcome, Outcome.INVALID)
        self.assertEqual(result.reason_code, ReasonCode.RULE_VIOLATION_CLOSED_DOMAIN)

    def test_non_exhaustive_unknown_token_is_unresolved_not_invalid(self):
        result = evaluate_domain("B", rule(exhaustive=False))
        self.assertEqual(result.outcome, Outcome.UNRESOLVED)
        self.assertEqual(result.reason_code, ReasonCode.DOMAIN_NON_EXHAUSTIVE)
        with self.assertRaises(UnresolvedResultError):
            require_resolved(result)

    def test_incomplete_evidence_is_unresolved(self):
        result = evaluate_domain("A", rule(evidence=()))
        self.assertEqual(result.outcome, Outcome.UNRESOLVED)
        self.assertEqual(result.reason_code, ReasonCode.RULE_NOT_APPLICABLE_OR_UNKNOWN)

    def test_missing_required_context_is_unresolved(self):
        result = evaluate_domain("A", rule(required_context=("form_revision",)))
        self.assertEqual(result.outcome, Outcome.UNRESOLVED)
        self.assertEqual(result.reason_code, ReasonCode.CONTEXT_MISSING)

    def test_known_i_year_and_receipt_date_do_not_infer_form_revision(self):
        ctx = context()
        self.assertEqual(ctx.event_year.status, KnowledgeStatus.KNOWN)
        self.assertEqual(ctx.report_received_date.status, KnowledgeStatus.KNOWN)
        self.assertEqual(ctx.form_revision.status, KnowledgeStatus.UNKNOWN)
        result = evaluate_domain(
            "A", rule(required_context=("form_revision",)), ctx
        )
        self.assertEqual(result.outcome, Outcome.UNRESOLVED)
        self.assertEqual(result.reason_code, ReasonCode.REVISION_NOT_MAPPED)

    def test_inferred_form_revision_is_unresolved(self):
        ctx = context(revision="Rev 3/2022", revision_status=KnowledgeStatus.INFERRED)
        result = evaluate_domain(
            "A", rule(required_context=("form_revision",)), ctx
        )
        self.assertEqual(result.outcome, Outcome.UNRESOLVED)
        self.assertEqual(result.reason_code, ReasonCode.CONTEXT_INFERRED_NOT_AUTHORIZED)

    def test_conflicting_form_revision_is_unresolved(self):
        ctx = context(revision_status=KnowledgeStatus.CONFLICT)
        result = evaluate_domain(
            "A", rule(required_context=("form_revision",)), ctx
        )
        self.assertEqual(result.outcome, Outcome.UNRESOLVED)
        self.assertEqual(result.reason_code, ReasonCode.CONTEXT_CONFLICT)

    def test_known_but_unmapped_revision_is_unresolved(self):
        ctx = context(revision="Rev 9/2023", revision_status=KnowledgeStatus.KNOWN)
        result = evaluate_domain(
            "A",
            rule(required_context=("form_revision",), revisions=("Rev 3/2022",)),
            ctx,
        )
        self.assertEqual(result.outcome, Outcome.UNRESOLVED)
        self.assertEqual(result.reason_code, ReasonCode.REVISION_NOT_MAPPED)

    def test_known_supported_revision_can_be_used(self):
        ctx = context(revision="Rev 3/2022", revision_status=KnowledgeStatus.KNOWN)
        result = evaluate_domain(
            "A",
            rule(required_context=("form_revision",), revisions=("Rev 3/2022",)),
            ctx,
        )
        self.assertEqual(result.outcome, Outcome.VALID)

    def test_context_is_immutable(self):
        ctx = context()
        with self.assertRaises(FrozenInstanceError):
            ctx.event_year = datum(2021, KnowledgeStatus.KNOWN)

    def test_context_datum_is_immutable(self):
        item = datum(2020, KnowledgeStatus.KNOWN, ("source",))
        with self.assertRaises(FrozenInstanceError):
            item.value = 2021

    def test_context_rejects_mutable_values(self):
        with self.assertRaises(TypeError):
            ContextDatum(value=["mutable"], status=KnowledgeStatus.KNOWN)

    def test_context_fingerprint_changes_when_context_changes(self):
        first = context()
        second = context(received="2020-02-02")
        self.assertNotEqual(first.fingerprint, second.fingerprint)

    def test_result_is_immutable(self):
        result = evaluate_domain("A", rule())
        with self.assertRaises(FrozenInstanceError):
            result.outcome = Outcome.INVALID

    def test_rule_is_immutable(self):
        spec = rule()
        with self.assertRaises(FrozenInstanceError):
            spec.exhaustive = False

    def test_raw_value_is_not_normalized(self):
        result = evaluate_domain(" A ", rule(exhaustive=False))
        self.assertEqual(result.raw_value, " A ")
        self.assertEqual(result.outcome, Outcome.UNRESOLVED)

    def test_blank_value_is_rejected_before_domain_validation(self):
        for value in ("", " ", "  \t  "):
            with self.subTest(value=repr(value)):
                with self.assertRaises(MissingnessPrecedenceError):
                    evaluate_domain(value, rule())

    def test_non_string_raw_value_is_rejected(self):
        with self.assertRaises(TypeError):
            evaluate_domain(1, rule())  # type: ignore[arg-type]

    def test_four_state_missingness_vocabulary_is_separate(self):
        self.assertEqual(
            {state.value for state in MissingnessState},
            {
                "OBSERVED_VALID",
                "STRUCTURAL_NOT_APPLICABLE",
                "ELIGIBLE_BUT_BLANK",
                "INVALID_OR_OUT_OF_DOMAIN",
            },
        )
        self.assertNotIn("UNRESOLVED", {state.value for state in MissingnessState})

    def test_no_tri_state_result_is_projected_into_four_state_missingness(self):
        result = evaluate_domain("B", rule(exhaustive=False))
        with self.assertRaises(PrototypeNotProductionReady):
            project_to_missingness(result)

    def test_unresolved_cannot_be_consumed_as_valid_or_invalid(self):
        result = evaluate_domain("B", rule(exhaustive=False))
        with self.assertRaises(UnresolvedResultError):
            require_resolved(result)

    def test_validation_metadata_cannot_be_a_predictive_feature(self):
        unresolved = evaluate_domain("B", rule(exhaustive=False))
        with self.assertRaises(PrototypeNotProductionReady):
            reject_validation_metadata_as_feature(unresolved)
        with self.assertRaises(PrototypeNotProductionReady):
            reject_validation_metadata_as_feature(Outcome.UNRESOLVED)


    def test_wrong_context_type_fails_closed(self):
        result = evaluate_domain("A", rule(required_context=("form_revision",)), {"form_revision": "Rev 3/2022"})
        self.assertEqual(result.outcome, Outcome.UNRESOLVED)
        self.assertEqual(result.reason_code, ReasonCode.CONTEXT_MISSING)

    def test_opaque_preservation_is_always_field_blocked(self):
        opaque = ValidationRule(
            rule_id="SYNTHETIC.OPAQUE", rule_version="1",
            field_name="SYNTHETIC_FIELD",
            scope=ValidationScope.OPAQUE_PRESERVATION,
            accepted_values=("A",), exhaustive=False,
            evidence_refs=("evidence:opaque",),
        )
        result = evaluate_domain("A", opaque)
        self.assertEqual(result.outcome, Outcome.UNRESOLVED)
        self.assertEqual(result.reason_code, ReasonCode.FIELD_BLOCKED)

    def test_all_validation_and_context_metadata_types_are_rejected_as_features(self):
        ctx = context()
        values = (
            Outcome.VALID, evaluate_domain("A", rule()), ReasonCode.FIELD_BLOCKED,
            KnowledgeStatus.KNOWN, ValidationScope.OPAQUE_PRESERVATION,
            datum("x", KnowledgeStatus.KNOWN), ctx,
        )
        for value in values:
            with self.subTest(value_type=type(value).__name__):
                with self.assertRaises(PrototypeNotProductionReady):
                    reject_validation_metadata_as_feature(value)

    def test_ordinary_scalar_is_not_rejected_as_validation_metadata(self):
        self.assertEqual(reject_validation_metadata_as_feature("ordinary feature"), "ordinary feature")

    def test_versioned_rule_requires_form_revision_context_at_construction(self):
        with self.assertRaises(ValueError):
            ValidationRule(
                rule_id="SYNTHETIC.BAD.VERSIONED",
                rule_version="1",
                field_name="SYNTHETIC_FIELD",
                scope=ValidationScope.VERSIONED_TOKEN_DOMAIN,
                accepted_values=("A",),
                exhaustive=False,
                evidence_refs=("evidence:test",),
            )

    def test_prototype_production_export_always_fails_closed(self):
        with self.assertRaises(PrototypeNotProductionReady):
            export_production_validators()

    def test_result_evidence_references_are_immutable(self):
        result = evaluate_domain("A", rule())
        self.assertIsInstance(result.evidence_references, tuple)
        with self.assertRaises(FrozenInstanceError):
            result.evidence_references = ("changed",)



    def test_wrong_context_type_precedes_missing_evidence_early_return(self):
        result = evaluate_domain("A", rule(evidence=()), context={"form_revision": "Rev X"})
        self.assertEqual(result.outcome, Outcome.UNRESOLVED)
        self.assertEqual(result.reason_code, ReasonCode.CONTEXT_MISSING)

    def test_validation_rule_reuses_context_field_registry(self):
        with self.assertRaises(ValueError):
            ValidationRule(
                rule_id="SYNTHETIC.BAD.CONTEXT", rule_version="1.0",
                field_name="SYNTHETIC_FIELD",
                scope=ValidationScope.OBSERVED_TOKEN_MATCH,
                accepted_values=("A",), exhaustive=False,
                evidence_refs=("evidence:test",),
                required_context=("not_a_context_dimension",),
            )


if __name__ == "__main__":
    unittest.main()
