"""Synthetic-only MDM validation adapter and leakage-control prototype.

Caller-supplied synthetic decoded rows only. No I/O, archive access, parsing,
network access, production integration, or model fitting is performed.
"""
from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping, Sequence

from tp_cause.tristate_validation_prototype import (
    Outcome, PrototypeNotProductionReady, ReasonCode, SourceRowContext,
    ValidationResult, ValidationRule, ValidationScope, evaluate_domain,
    reject_validation_metadata_as_feature,
)

ADAPTER_VERSION = "1.0"
_METADATA_KEYS = frozenset({
    "OUTCOME", "VALIDATION_OUTCOME", "REASON_CODE", "REASON_CODES",
    "VALIDATION_RESULT", "VALIDATION_RESULTS", "VALIDATION_SCOPE",
    "RULE_ID", "RULE_VERSION", "EVIDENCE_REFERENCES", "EVIDENCE_REFS",
    "CONTEXT", "CONTEXT_FINGERPRINT", "CONTEXT_REFERENCE",
    "SOURCE_ROW_CONTEXT", "KNOWLEDGE_STATUS", "PROVENANCE",
    "CONTEXT_SCHEMA_VERSION", "EVENT_YEAR", "EXPORT_SCHEMA", "FORM_REVISION",
    "REPORT_LIFECYCLE", "REPORT_RECEIVED_DATE", "SOURCE_ARTIFACT", "ROW_LOCATOR",
    "MISSINGNESS_STATE", "MISSINGNESS_BOUNDARY_REQUIRED", "DIAGNOSTIC",
    "FIELD_NAME", "ADAPTER_VERSION", "VALIDATION_SIDECAR", "RAW_MDM", "RAW_VALUE",
})


class AdapterInputError(ValueError):
    """Malformed synthetic row or rule registry."""


@dataclass(frozen=True)
class RawMDMValues:
    """Read-only copy of decoded raw values; no normalization is performed."""
    values: Mapping[str, str]

    def __post_init__(self):
        if not isinstance(self.values, Mapping):
            raise TypeError("values must be a mapping")
        copied = dict(self.values)
        if any(not isinstance(k, str) or not k for k in copied):
            raise TypeError("raw field names must be non-empty strings")
        if any(not isinstance(v, str) for v in copied.values()):
            raise TypeError("raw MDM values must be unchanged decoded strings")
        object.__setattr__(self, "values", MappingProxyType(copied))


@dataclass(frozen=True)
class FieldValidationAudit:
    field_name: str
    outcome: Outcome | None
    reason_code: ReasonCode | None
    rule_id: str
    rule_version: str
    evidence_references: tuple[str, ...]
    context_fingerprint: str | None
    missingness_boundary_required: bool = False

    def __post_init__(self):
        if not self.field_name or not self.rule_id or not self.rule_version:
            raise ValueError("field and rule identity are required")
        if not isinstance(self.evidence_references, tuple):
            raise TypeError("evidence_references must be an immutable tuple")
        if self.missingness_boundary_required:
            if self.outcome is not None or self.reason_code is not None:
                raise ValueError("missingness-boundary records must not carry tri-state outcomes")
        elif not isinstance(self.outcome, Outcome) or not isinstance(self.reason_code, ReasonCode):
            raise TypeError("nonblank records require controlled tri-state values")


@dataclass(frozen=True)
class ValidationSidecar:
    records: tuple[FieldValidationAudit, ...]
    context_fingerprint: str | None
    adapter_version: str = ADAPTER_VERSION

    def __post_init__(self):
        if not isinstance(self.records, tuple):
            raise TypeError("sidecar records must be an immutable tuple")


@dataclass(frozen=True)
class MDMValidationAdapterResult:
    raw_mdm: RawMDMValues
    validation_sidecar: ValidationSidecar


def _unresolved_for_context(raw_value, rule, reason, diagnostic):
    return ValidationResult(
        outcome=Outcome.UNRESOLVED, field_name=rule.field_name,
        raw_value=raw_value, validation_scope=rule.scope,
        rule_id=rule.rule_id, rule_version=rule.rule_version,
        context_reference=None, evidence_references=rule.evidence_refs,
        reason_code=reason, diagnostic=diagnostic,
    )


def _freeze_rule_registry(rule_registry):
    if not isinstance(rule_registry, Mapping):
        raise AdapterInputError("rule_registry must map field names to ValidationRule")
    copied = dict(rule_registry)
    if not copied:
        raise AdapterInputError("rule_registry must not be empty")
    for field_name, rule in copied.items():
        if not isinstance(field_name, str) or not field_name:
            raise AdapterInputError("registry keys must be non-empty field names")
        if not isinstance(rule, ValidationRule):
            raise AdapterInputError("every registry value must be a ValidationRule")
        if field_name != rule.field_name:
            raise AdapterInputError("registry key must exactly match rule.field_name")
    return MappingProxyType(copied)


def adapt_synthetic_row(
    synthetic_row: Mapping[str, str],
    context: SourceRowContext | None,
    rule_registry: Mapping[str, ValidationRule],
) -> MDMValidationAdapterResult:
    """Return separate immutable raw-value and validation-sidecar outputs.

    Blank/whitespace cells are routed to the missingness boundary with no
    tri-state outcome. Missing or wrongly typed context fails closed.
    """
    if not isinstance(synthetic_row, Mapping):
        raise AdapterInputError("synthetic_row must be a mapping")
    raw = RawMDMValues(synthetic_row)
    registry = _freeze_rule_registry(rule_registry)
    absent = sorted(set(registry) - set(raw.values))
    if absent:
        raise AdapterInputError("registered fields absent from row: " + ", ".join(absent))

    typed_context = context if isinstance(context, SourceRowContext) else None
    fingerprint = typed_context.fingerprint if typed_context is not None else None
    records = []
    for field_name, rule in registry.items():
        raw_value = raw.values[field_name]
        if raw_value == "" or not raw_value.strip():
            records.append(FieldValidationAudit(
                field_name, None, None, rule.rule_id, rule.rule_version,
                rule.evidence_refs, fingerprint, True,
            ))
            continue
        if rule.scope == ValidationScope.OPAQUE_PRESERVATION:
            result = evaluate_domain(raw_value, rule, typed_context)
        elif typed_context is None:
            result = _unresolved_for_context(
                raw_value, rule, ReasonCode.CONTEXT_MISSING,
                "An explicit SourceRowContext is required; absent or wrongly typed context fails closed.",
            )
        else:
            result = evaluate_domain(raw_value, rule, typed_context)
        records.append(FieldValidationAudit(
            field_name, result.outcome, result.reason_code,
            result.rule_id, result.rule_version, result.evidence_references,
            fingerprint, False,
        ))
    return MDMValidationAdapterResult(
        raw, ValidationSidecar(tuple(records), fingerprint)
    )


def build_predictive_feature_row(
    raw_mdm: RawMDMValues, feature_allowlist: Sequence[str]
) -> Mapping[str, str]:
    """Project raw values only, using a separate explicit feature allowlist."""
    if not isinstance(raw_mdm, RawMDMValues):
        raise AdapterInputError("predictive features must come from RawMDMValues only")
    if not isinstance(feature_allowlist, (tuple, list)) or any(
        not isinstance(field, str) or not field for field in feature_allowlist
    ):
        raise AdapterInputError("feature_allowlist must be an explicit sequence of names")
    if len(feature_allowlist) != len(set(feature_allowlist)):
        raise AdapterInputError("feature_allowlist must not contain duplicates")
    forbidden = [field for field in feature_allowlist if field.upper() in _METADATA_KEYS]
    if forbidden:
        raise PrototypeNotProductionReady(
            "validation/context metadata fields are prohibited: " + ", ".join(forbidden)
        )
    missing = [field for field in feature_allowlist if field not in raw_mdm.values]
    if missing:
        raise AdapterInputError("allowlisted raw fields are absent: " + ", ".join(missing))
    projected = {field: raw_mdm.values[field] for field in feature_allowlist}
    for value in projected.values():
        reject_validation_metadata_as_feature(value)
    return MappingProxyType(projected)


def guard_predictive_feature_matrix(matrix: Mapping[str, Mapping[str, object]]) -> None:
    """Reject metadata keys and metadata objects in any candidate feature row."""
    if not isinstance(matrix, Mapping):
        raise AdapterInputError("matrix must map row IDs to feature mappings")
    for row_id, row in matrix.items():
        if not isinstance(row, Mapping):
            raise AdapterInputError("each feature row must be a mapping")
        for field_name, value in row.items():
            if not isinstance(field_name, str) or field_name.upper() in _METADATA_KEYS:
                raise PrototypeNotProductionReady(
                    f"validation/context metadata field is prohibited in row {row_id!r}"
                )
            if isinstance(value, (Mapping, list, tuple, set, frozenset)):
                raise PrototypeNotProductionReady(
                    f"non-scalar/nested value is prohibited in feature row {row_id!r}"
                )
            if isinstance(value, (
                RawMDMValues, FieldValidationAudit, ValidationSidecar,
                MDMValidationAdapterResult, ValidationRule,
            )):
                raise PrototypeNotProductionReady(
                    "adapter-layer objects are audit metadata, never predictive features"
                )
            reject_validation_metadata_as_feature(value)


def export_production_mdm_validators() -> None:
    """This synthetic adapter is never a production export mechanism."""
    raise PrototypeNotProductionReady(
        "Stage 6D-3B is synthetic-only; production MDM export remains fail-closed"
    )
