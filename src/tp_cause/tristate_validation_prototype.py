"""Synthetic-only tri-state validation prototype for TP-Cause Stage 6D-3A.

This module is deliberately standalone. It does not import, wrap, or modify the
production validator registry, missingness classifier, or MDM builder.
No PHMSA incident data is read by this module.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
import json
from typing import Any


class Outcome(str, Enum):
    VALID = "VALID"
    INVALID = "INVALID"
    UNRESOLVED = "UNRESOLVED"


class ReasonCode(str, Enum):
    RULE_MATCH_LEXICAL = "RULE_MATCH_LEXICAL"
    RULE_MATCH_REFERENCE = "RULE_MATCH_REFERENCE"
    RULE_MATCH_VERSIONED_TOKEN = "RULE_MATCH_VERSIONED_TOKEN"
    RULE_VIOLATION_LEXICAL = "RULE_VIOLATION_LEXICAL"
    RULE_VIOLATION_CLOSED_DOMAIN = "RULE_VIOLATION_CLOSED_DOMAIN"
    CONTEXT_MISSING = "CONTEXT_MISSING"
    CONTEXT_INFERRED_NOT_AUTHORIZED = "CONTEXT_INFERRED_NOT_AUTHORIZED"
    CONTEXT_CONFLICT = "CONTEXT_CONFLICT"
    REVISION_NOT_MAPPED = "REVISION_NOT_MAPPED"
    DOMAIN_NON_EXHAUSTIVE = "DOMAIN_NON_EXHAUSTIVE"
    TOKEN_NOT_IN_CANDIDATE_EVIDENCE = "TOKEN_NOT_IN_CANDIDATE_EVIDENCE"
    FORM_CHOICE_NOT_EXPORT_CONFIRMED = "FORM_CHOICE_NOT_EXPORT_CONFIRMED"
    CONDITIONAL_APPLICABILITY_UNKNOWN = "CONDITIONAL_APPLICABILITY_UNKNOWN"
    SERIALIZATION_UNSPECIFIED = "SERIALIZATION_UNSPECIFIED"
    FIELD_MAPPING_UNCONFIRMED = "FIELD_MAPPING_UNCONFIRMED"
    FIELD_BLOCKED = "FIELD_BLOCKED"
    EVIDENCE_CONFLICT = "EVIDENCE_CONFLICT"
    RULE_NOT_APPLICABLE_OR_UNKNOWN = "RULE_NOT_APPLICABLE_OR_UNKNOWN"


class KnowledgeStatus(str, Enum):
    KNOWN = "KNOWN"
    INFERRED = "INFERRED"
    UNKNOWN = "UNKNOWN"
    CONFLICT = "CONFLICT"


class ValidationScope(str, Enum):
    LEXICAL_ONLY = "LEXICAL_ONLY"
    REFERENCE_MEMBERSHIP = "REFERENCE_MEMBERSHIP"
    VERSIONED_TOKEN_DOMAIN = "VERSIONED_TOKEN_DOMAIN"
    CONDITIONAL_APPLICABILITY = "CONDITIONAL_APPLICABILITY"
    OPAQUE_PRESERVATION = "OPAQUE_PRESERVATION"
    OBSERVED_TOKEN_MATCH = "OBSERVED_TOKEN_MATCH"


class MissingnessState(str, Enum):
    """Names of the existing four-state model; this prototype does not classify it."""
    OBSERVED_VALID = "OBSERVED_VALID"
    STRUCTURAL_NOT_APPLICABLE = "STRUCTURAL_NOT_APPLICABLE"
    ELIGIBLE_BUT_BLANK = "ELIGIBLE_BUT_BLANK"
    INVALID_OR_OUT_OF_DOMAIN = "INVALID_OR_OUT_OF_DOMAIN"


@dataclass(frozen=True)
class ContextDatum:
    value: Any
    status: KnowledgeStatus
    evidence_refs: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.status, KnowledgeStatus):
            raise TypeError("status must be a KnowledgeStatus")
        if self.value is not None and not isinstance(self.value, (str, int, float, bool)):
            raise TypeError("context values must be immutable scalar metadata")
        if not isinstance(self.evidence_refs, tuple):
            raise TypeError("evidence_refs must be an immutable tuple")
        if any(not isinstance(item, str) or not item for item in self.evidence_refs):
            raise ValueError("evidence references must be non-empty strings")
        if self.status in (KnowledgeStatus.UNKNOWN, KnowledgeStatus.CONFLICT) and self.value is not None:
            raise ValueError("UNKNOWN/CONFLICT context values must be None")
        if self.status == KnowledgeStatus.KNOWN and self.value is None:
            raise ValueError("KNOWN context requires a value")


@dataclass(frozen=True)
class SourceRowContext:
    """Immutable context envelope; no field is inferred from another dimension."""
    event_year: ContextDatum
    export_schema: ContextDatum
    form_revision: ContextDatum
    report_lifecycle: ContextDatum
    report_received_date: ContextDatum
    source_artifact: ContextDatum
    row_locator: ContextDatum
    provenance: ContextDatum
    context_schema_version: str = "1.0"

    def __post_init__(self) -> None:
        if not self.context_schema_version:
            raise ValueError("context_schema_version is required")
        for name in _CONTEXT_FIELDS:
            if not isinstance(getattr(self, name), ContextDatum):
                raise TypeError(f"{name} must be ContextDatum")

    @property
    def fingerprint(self) -> str:
        payload = {
            "context_schema_version": self.context_schema_version,
            **{
                name: {
                    "value": getattr(self, name).value,
                    "status": getattr(self, name).status.value,
                    "evidence_refs": getattr(self, name).evidence_refs,
                }
                for name in sorted(_CONTEXT_FIELDS)
            },
        }
        encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
        return sha256(encoded).hexdigest()


@dataclass(frozen=True)
class ValidationRule:
    rule_id: str
    rule_version: str
    field_name: str
    scope: ValidationScope
    accepted_values: tuple[str, ...]
    exhaustive: bool
    evidence_refs: tuple[str, ...]
    required_context: tuple[str, ...] = ()
    allowed_form_revisions: tuple[str, ...] = ()
    match_reason: ReasonCode = ReasonCode.RULE_MATCH_VERSIONED_TOKEN
    violation_reason: ReasonCode = ReasonCode.RULE_VIOLATION_CLOSED_DOMAIN

    def __post_init__(self) -> None:
        for name in ("rule_id", "rule_version", "field_name"):
            if not getattr(self, name):
                raise ValueError(f"{name} is required")
        if not isinstance(self.scope, ValidationScope):
            raise TypeError("scope must be a ValidationScope")
        for name in ("accepted_values", "evidence_refs", "required_context", "allowed_form_revisions"):
            if not isinstance(getattr(self, name), tuple):
                raise TypeError(f"{name} must be an immutable tuple")
        if any(not isinstance(value, str) for value in self.accepted_values):
            raise TypeError("accepted_values must contain strings")
        if any(not isinstance(ref, str) or not ref for ref in self.evidence_refs):
            raise ValueError("evidence_refs must contain non-empty strings")
        if not set(self.required_context).issubset(_CONTEXT_FIELDS):
            raise ValueError("required_context contains an unknown context dimension")
        if self.allowed_form_revisions and "form_revision" not in self.required_context:
            raise ValueError("allowed_form_revisions requires form_revision context")
        if self.scope == ValidationScope.VERSIONED_TOKEN_DOMAIN and "form_revision" not in self.required_context:
            raise ValueError("VERSIONED_TOKEN_DOMAIN requires authoritative form_revision context")
        if self.scope == ValidationScope.CONDITIONAL_APPLICABILITY and not self.required_context:
            raise ValueError("CONDITIONAL_APPLICABILITY requires explicit context dimensions")
        if self.exhaustive and not self.accepted_values:
            raise ValueError("an exhaustive domain must declare accepted_values")


@dataclass(frozen=True)
class ValidationResult:
    outcome: Outcome
    field_name: str
    raw_value: str
    validation_scope: ValidationScope
    rule_id: str
    rule_version: str
    context_reference: str | None
    evidence_references: tuple[str, ...]
    reason_code: ReasonCode
    diagnostic: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.outcome, Outcome):
            raise TypeError("outcome must be an Outcome")
        if not isinstance(self.reason_code, ReasonCode):
            raise TypeError("reason_code must be a controlled ReasonCode")
        if not isinstance(self.evidence_references, tuple):
            raise TypeError("evidence_references must be an immutable tuple")


class MissingnessPrecedenceError(ValueError):
    """Raised when a missing/blank value is incorrectly sent to domain validation."""


class PrototypeNotProductionReady(RuntimeError):
    """The Stage 6D-3A prototype is never eligible for production export."""


class UnresolvedResultError(RuntimeError):
    """Raised when a caller attempts to consume UNRESOLVED as a resolved value."""


_CONTEXT_FIELDS = frozenset({
    "event_year", "export_schema", "form_revision", "report_lifecycle",
    "report_received_date", "source_artifact", "row_locator", "provenance",
})


def _unresolved(
    raw_value: str,
    rule: ValidationRule,
    context: SourceRowContext | None,
    reason: ReasonCode,
    diagnostic: str,
) -> ValidationResult:
    return ValidationResult(
        outcome=Outcome.UNRESOLVED,
        field_name=rule.field_name,
        raw_value=raw_value,
        validation_scope=rule.scope,
        rule_id=rule.rule_id,
        rule_version=rule.rule_version,
        context_reference=context.fingerprint if context is not None else None,
        evidence_references=rule.evidence_refs,
        reason_code=reason,
        diagnostic=diagnostic,
    )


def evaluate_domain(
    raw_value: str,
    rule: ValidationRule,
    context: SourceRowContext | None = None,
) -> ValidationResult:
    """Evaluate a non-missing raw cell without normalization or coercion.

    The caller must apply the existing missingness-first boundary before calling.
    A non-exhaustive candidate set can establish an observed-token match only;
    absence from it is UNRESOLVED, never INVALID.
    """
    if not isinstance(raw_value, str):
        raise TypeError("raw_value must be the unchanged decoded source string")
    if raw_value == "" or not raw_value.strip():
        raise MissingnessPrecedenceError(
            "blank values must be classified by the existing missingness boundary first"
        )
    if not isinstance(rule, ValidationRule):
        raise TypeError("rule must be a ValidationRule")
    if rule.scope == ValidationScope.OPAQUE_PRESERVATION:
        return _unresolved(
            raw_value, rule, context if isinstance(context, SourceRowContext) else None,
            ReasonCode.FIELD_BLOCKED,
            "Opaque-preservation fields are retained raw and are not domain-validated.",
        )
    if context is not None and not isinstance(context, SourceRowContext):
        return _unresolved(
            raw_value, rule, None, ReasonCode.CONTEXT_MISSING,
            "context must be an explicit SourceRowContext instance.",
        )
    if not rule.evidence_refs:
        return _unresolved(
            raw_value, rule, context, ReasonCode.RULE_NOT_APPLICABLE_OR_UNKNOWN,
            "The rule has no traceable evidence references.",
        )
    if rule.required_context and context is None:
        return _unresolved(
            raw_value, rule, None, ReasonCode.CONTEXT_MISSING,
            "Required source context was not supplied.",
        )
    if context is not None:
        if not isinstance(context, SourceRowContext):
            return _unresolved(
                raw_value, rule, None, ReasonCode.CONTEXT_MISSING,
                "context must be an explicit SourceRowContext instance.",
            )
        for dimension in rule.required_context:
            datum = getattr(context, dimension)
            if datum.status == KnowledgeStatus.CONFLICT:
                return _unresolved(
                    raw_value, rule, context, ReasonCode.CONTEXT_CONFLICT,
                    f"Required context dimension {dimension} has conflicting evidence.",
                )
            if datum.status == KnowledgeStatus.INFERRED:
                return _unresolved(
                    raw_value, rule, context, ReasonCode.CONTEXT_INFERRED_NOT_AUTHORIZED,
                    f"Required context dimension {dimension} is inferred, not authoritative.",
                )
            if datum.status == KnowledgeStatus.UNKNOWN:
                reason = (
                    ReasonCode.REVISION_NOT_MAPPED
                    if dimension == "form_revision"
                    else ReasonCode.CONTEXT_MISSING
                )
                return _unresolved(
                    raw_value, rule, context, reason,
                    f"Required context dimension {dimension} is unknown.",
                )
        if rule.allowed_form_revisions:
            revision = context.form_revision.value
            if revision not in rule.allowed_form_revisions:
                return _unresolved(
                    raw_value, rule, context, ReasonCode.REVISION_NOT_MAPPED,
                    "No rule mapping is established for this form revision.",
                )
    if raw_value in rule.accepted_values:
        return ValidationResult(
            outcome=Outcome.VALID,
            field_name=rule.field_name,
            raw_value=raw_value,
            validation_scope=rule.scope,
            rule_id=rule.rule_id,
            rule_version=rule.rule_version,
            context_reference=context.fingerprint if context is not None else None,
            evidence_references=rule.evidence_refs,
            reason_code=rule.match_reason,
            diagnostic="Exact raw-value match; no normalization was performed.",
        )
    if not rule.exhaustive:
        return _unresolved(
            raw_value, rule, context, ReasonCode.DOMAIN_NON_EXHAUSTIVE,
            "The candidate domain is non-exhaustive; absence cannot establish invalidity.",
        )
    return ValidationResult(
        outcome=Outcome.INVALID,
        field_name=rule.field_name,
        raw_value=raw_value,
        validation_scope=rule.scope,
        rule_id=rule.rule_id,
        rule_version=rule.rule_version,
        context_reference=context.fingerprint if context is not None else None,
        evidence_references=rule.evidence_refs,
        reason_code=rule.violation_reason,
        diagnostic="The value violates a complete, applicable rule.",
    )


def require_resolved(result: ValidationResult) -> Outcome:
    """Return VALID/INVALID; refuse to collapse UNRESOLVED into either."""
    if not isinstance(result, ValidationResult):
        raise TypeError("result must be a ValidationResult")
    if result.outcome == Outcome.UNRESOLVED:
        raise UnresolvedResultError("UNRESOLVED cannot be consumed as VALID or INVALID")
    return result.outcome


def project_to_missingness(result: ValidationResult) -> MissingnessState:
    """No implicit tri-state-to-four-state projection is authorized in this prototype."""
    raise PrototypeNotProductionReady(
        "tri-state outcomes require a separate validation-status dimension; "
        "no four-state missingness projection is implemented"
    )


def reject_validation_metadata_as_feature(value: object) -> object:
    """Prevent validation outcomes/results from being inserted as predictive features."""
    if isinstance(value, (
        Outcome, ValidationResult, ReasonCode, KnowledgeStatus, ValidationScope,
        ContextDatum, SourceRowContext,
    )):
        raise PrototypeNotProductionReady(
            "tri-state validation metadata is audit context, never a predictive feature"
        )
    return value


def export_production_validators() -> None:
    """Always fail closed: this synthetic prototype is not a production registry."""
    raise PrototypeNotProductionReady(
        "Stage 6D-3A is synthetic-only and is not eligible for production export"
    )
