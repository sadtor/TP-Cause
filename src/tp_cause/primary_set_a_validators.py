"""Synthetic-only candidate validators for the locked Primary Set A.

This module deliberately does not integrate with the real-data MDM builder.
Seven bounded Tier 2 rules and six bounded Tier 1 exact-token rules are READY_FOR_IMPLEMENTATION; the remaining Tier 1 candidates and Tier 3 blockers retain their prior states.
"""
from __future__ import annotations

from dataclasses import dataclass
import re
from types import MappingProxyType
from typing import Callable, Mapping


READINESS_STATES = frozenset({
    "READY_FOR_IMPLEMENTATION",
    "DESIGN_CANDIDATE",
    "BLOCKED",
    "EXCLUDED",
})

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

# USPS Publication 28 Appendix B, scoped by Owner policy to 50 states,
# DC, and five USPS-listed U.S. territories. FM/MH/PW and AA/AE/AP excluded.
USPS_PUBLICATION_28_CODES = frozenset("""
AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN
MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA
WA WV WI WY DC AS GU MP PR VI
""".split())
USPS_REFERENCE_URL = "https://pe.usps.com/text/pub28/pub28apb.htm"
USPS_REFERENCE_SNAPSHOT_DATE = "2026-11-29"

_NUMERIC_PATTERN = re.compile(r"^[0-9]+(?:\.[0-9]+)?$", flags=re.ASCII)


@dataclass(frozen=True)
class TokenEvidence:
    raw_value: str
    evidence_class: str
    source: str
    source_revision: str | None
    observed_coverage: str | None
    accepted_by_candidate_validator: bool


@dataclass(frozen=True)
class FieldValidatorSpec:
    field: str
    tier: int
    readiness: str
    rule_type: str
    dependency: str
    evidence_status: str
    token_metadata: tuple[TokenEvidence, ...]
    validator: Callable[[object], bool] | None


class ValidatorReadinessError(RuntimeError):
    """Raised when a production validator export is requested before all fields are ready."""


_TRAIN_SOURCE = "Stage 3 Train-only aggregate serialization audit"
_TRAIN_COVERAGE = "2010–2017; aggregate observations; not exhaustive"
_TRAIN_REVISION = None


def _observed_tokens(*values: str) -> tuple[TokenEvidence, ...]:
    return tuple(
        TokenEvidence(
            raw_value=value,
            evidence_class="TRAIN_OBSERVED_EXPORT_TOKEN",
            source=_TRAIN_SOURCE,
            source_revision=_TRAIN_REVISION,
            observed_coverage=_TRAIN_COVERAGE,
            accepted_by_candidate_validator=True,
        )
        for value in values
    )


def _form_only_tokens(
    *values: str,
    source_revision: str | None = None,
) -> tuple[TokenEvidence, ...]:
    return tuple(
        TokenEvidence(
            raw_value=value,
            evidence_class="FORM_CHOICE_ONLY_NOT_CONFIRMED_EXPORT",
            source="PHMSA form evidence recorded in Stage 5 / Stage 6A contract",
            source_revision=(source_revision or "sampled form revision; no export effective date established"),
            observed_coverage=None,
            accepted_by_candidate_validator=False,
        )
        for value in values
    )


def _exact_validator(tokens: tuple[TokenEvidence, ...]) -> Callable[[object], bool]:
    accepted = frozenset(
        item.raw_value for item in tokens if item.accepted_by_candidate_validator
    )
    return lambda value: isinstance(value, str) and value in accepted


def _numeric_validator(value: object) -> bool:
    return isinstance(value, str) and _NUMERIC_PATTERN.fullmatch(value) is not None


def _water_depth_validator(value: object) -> bool:
    return isinstance(value, str) and (
        value == "UNKNOWN" or _NUMERIC_PATTERN.fullmatch(value) is not None
    )


def _usps_validator(value: object) -> bool:
    return isinstance(value, str) and value in USPS_PUBLICATION_28_CODES


def offshore_county_name_printable(value: object) -> bool:
    """Owner-approved predicate for cp1252-decoded strings; never normalize."""
    return (
        isinstance(value, str)
        and bool(value.strip())
        and all(character.isprintable() for character in value)
    )


def _field(
    name: str,
    tier: int,
    rule_type: str,
    dependency: str,
    evidence_status: str,
    validator: Callable[[object], bool] | None,
    tokens: tuple[TokenEvidence, ...] = (),
    readiness: str | None = None,
) -> FieldValidatorSpec:
    readiness = readiness or ("BLOCKED" if tier == 3 else "DESIGN_CANDIDATE")
    return FieldValidatorSpec(
        field=name,
        tier=tier,
        readiness=readiness,
        rule_type=rule_type,
        dependency=dependency,
        evidence_status=evidence_status,
        token_metadata=tokens,
        validator=validator,
    )


def _t1(
    name: str,
    tokens: tuple[str, ...],
    *,
    dependency: str = "historical export compatibility not established",
    evidence_status: str = "TRAIN_RAW_TOKEN_OBSERVED; HISTORICAL_COMPATIBILITY_UNVERIFIED",
    form_only: tuple[str, ...] = (),
    form_only_revision: str | None = None,
    rule_type: str = "VERSIONED_EXACT_RAW_TOKEN",
    readiness: str = "DESIGN_CANDIDATE",
) -> FieldValidatorSpec:
    metadata = _observed_tokens(*tokens) + _form_only_tokens(
        *form_only, source_revision=form_only_revision
    )
    return _field(
        name, 1, rule_type, dependency, evidence_status,
        _exact_validator(metadata), metadata, readiness=readiness,
    )


def _t2(
    name: str,
    validator: Callable[[object], bool],
    rule_type: str,
    dependency: str,
    evidence_status: str,
) -> FieldValidatorSpec:
    return _field(
        name, 2, rule_type, dependency, evidence_status, validator,
        readiness="READY_FOR_IMPLEMENTATION",
    )


def _blocked(name: str, rule_type: str, dependency: str, evidence_status: str) -> FieldValidatorSpec:
    return _field(name, 3, rule_type, dependency, evidence_status, None)


_specs = (
    _t1("COMMODITY_RELEASED_TYPE",
        ("NATURAL GAS", "OTHER GAS", "HYDROGEN GAS", "LANDFILL GAS"),
        form_only=("PROPANE GAS", "SYNTHETIC GAS"),
        dependency="form-only Propane/Synthetic choices are not confirmed export tokens; historical option compatibility unresolved"),
    _t1("ON_OFF_SHORE", ("ONSHORE", "OFFSHORE"),
        rule_type="SINGLE_SELECT_TOKEN",
        dependency="historical explicit-choice versus later auto-population mechanism unresolved"),
    _t2("ONSHORE_STATE_ABBREVIATION", _usps_validator,
        "USPS_JURISDICTION_REFERENCE",
        "USPS Publication 28 Appendix B; historical PHMSA geographic applicability unresolved",
        "REFERENCE_SELECTED_NOT_TEMPORALLY_CROSSED"),
    _t1("FEDERAL", ("YES", "NO"), rule_type="EXACT_RAW_TOKEN", readiness="READY_FOR_IMPLEMENTATION", dependency="Train-observed exact raw tokens only; 2010–2017 aggregate observations are non-exhaustive; export-domain completeness and continuity across PHMSA revisions are unverified; value-only validation does not enforce year/revision-specific applicability", evidence_status="TRAIN_RAW_TOKEN_OBSERVED; NON_EXHAUSTIVE; HISTORICAL_CONTINUITY_UNVERIFIED; NO_TEMPORAL_VALIDATION"),
    _t1("LOCATION_TYPE", ("OPERATOR-CONTROLLED PROPERTY", "PIPELINE RIGHT-OF-WAY"),
        rule_type="EXACT_RAW_TOKEN", readiness="READY_FOR_IMPLEMENTATION",
        dependency="Train-observed exact raw tokens only; 2010–2017 aggregate observations are non-exhaustive; export-domain completeness and continuity across PHMSA revisions are unverified; value-only validation does not enforce year/revision-specific applicability", evidence_status="TRAIN_RAW_TOKEN_OBSERVED; NON_EXHAUSTIVE; HISTORICAL_CONTINUITY_UNVERIFIED; NO_TEMPORAL_VALIDATION"),
    _t1("CROSSING", ("YES", "NO"), rule_type="EXACT_RAW_TOKEN", readiness="READY_FOR_IMPLEMENTATION", dependency="Train-observed exact raw tokens only; 2010–2017 aggregate observations are non-exhaustive; export-domain completeness and continuity across PHMSA revisions are unverified; value-only validation does not enforce year/revision-specific applicability", evidence_status="TRAIN_RAW_TOKEN_OBSERVED; NON_EXHAUSTIVE; HISTORICAL_CONTINUITY_UNVERIFIED; NO_TEMPORAL_VALIDATION"),
    _t1("BRIDGE_CROSSING_IND", ("YES",), rule_type="CHECKBOX_YES_ONLY",
        dependency="blank remains ELIGIBLE_BUT_BLANK; no NO token inferred",
        evidence_status="TRAIN_RAW_TOKEN_OBSERVED; CHECKBOX_SEMANTICS_UNRESOLVED"),
    _t1("BRIDGE_TYPE", ("UNCASED",), form_only=("CASED",)),
    _t1("RAILROAD_CROSSING_IND", ("YES",), rule_type="CHECKBOX_YES_ONLY",
        dependency="blank remains ELIGIBLE_BUT_BLANK; no NO token inferred",
        evidence_status="TRAIN_RAW_TOKEN_OBSERVED; CHECKBOX_SEMANTICS_UNRESOLVED"),
    _blocked("RAILROAD_TYPE", "BLOCKED_OPAQUE_MULTI_SELECT",
             "authoritative multi-select serialization: delimiter, escaping, order, duplicates, empty selection",
             "AUTHORITATIVE_SERIALIZATION_REQUIRED"),
    _t1("ROAD_CROSSING_IND", ("YES",), rule_type="CHECKBOX_YES_ONLY",
        dependency="blank remains ELIGIBLE_BUT_BLANK; no NO token inferred",
        evidence_status="TRAIN_RAW_TOKEN_OBSERVED; CHECKBOX_SEMANTICS_UNRESOLVED"),
    _blocked("ROAD_TYPE", "BLOCKED_OPAQUE_MULTI_SELECT",
             "authoritative multi-select serialization: delimiter, escaping, order, duplicates, empty selection",
             "AUTHORITATIVE_SERIALIZATION_REQUIRED"),
    _t1("WATER_CROSSING_IND", ("YES",), rule_type="CHECKBOX_YES_ONLY",
        dependency="blank remains ELIGIBLE_BUT_BLANK; no NO token inferred",
        evidence_status="TRAIN_RAW_TOKEN_OBSERVED; CHECKBOX_SEMANTICS_UNRESOLVED"),
    _t1("WATER_TYPE", ("UNCASED",), form_only=("CASED",)),
    _t2("WATER_DEPTH", _water_depth_validator,
        "ASCII_UNSIGNED_INTEGER_OR_DECIMAL_PLUS_UNKNOWN",
        "Owner-approved ASCII lexical grammar; no bounds or precision; UNKNOWN exception only here",
        "LEXICAL_RULE_OWNER_APPROVED; HISTORICAL_UNKNOWN_MAPPING_UNVERIFIED"),
    _t1("WATER_SUBTYPE", (
        '"BELOW WATER, PIPE BURIED BELOW BOTTOM (NOT IN BORED/DRILLED CROSSING)"',
        '"BELOW WATER, PIPE IN BORED/DRILLED CROSSING"',
        '"BELOW WATER, PIPE ON OR ABOVE BOTTOM"',
        "SHORELINE/BANK/MARSH CROSSING",
    ), dependency="historical export compatibility and sampled Marsh revision timing unresolved"),
    _blocked("CROSSING_100_FEET", "BLOCKED_UNRESOLVED_DOMAIN",
             "authoritative export schema, nonblank serialization, and historical applicability",
             "AUTHORITATIVE_SERIALIZATION_REQUIRED"),
    _t2("OFF_WATER_DEPTH", _numeric_validator, "ASCII_UNSIGNED_INTEGER_OR_DECIMAL",
        "Owner-approved ASCII lexical grammar; no bounds or precision",
        "LEXICAL_RULE_OWNER_APPROVED; BUSINESS_DOMAIN_UNRESOLVED"),
    _blocked("OFF_ACCIDENT_ORIGIN", "BLOCKED_UNRESOLVED_MAPPING",
             "authoritative annotated PDF overlay-to-export-column mapping",
             "CONTEXTUAL_MAPPING_ONLY; AUTHORITATIVE_MAPPING_REQUIRED"),
    _t2("OFFSHORE_STATE_ABBREVIATION", _usps_validator,
        "USPS_JURISDICTION_REFERENCE",
        "USPS Publication 28 Appendix B; historical PHMSA geographic applicability unresolved",
        "REFERENCE_SELECTED_NOT_TEMPORALLY_CROSSED"),
    _t2("OFFSHORE_COUNTY_NAME", offshore_county_name_printable,
        "PRINTABLE_NONBLANK_TEXT",
        "cp1252-decoded text predicate; no county vocabulary, normalization, or geographic inference",
        "OWNER_APPROVED_PRINTABLE_PREDICATE; HISTORICAL_TEXT_COMPATIBILITY_UNVERIFIED"),
    _t1("OCS_TYPE", ("OCS-GULF OF MEXICO",),
        form_only=(
            "OCS–Alaska", "OCS–Atlantic", "OCS–Gulf of Mexico", "OCS–Pacific",
            "OCS–Gulf of America",
        ),
        form_only_revision="Rev. 9/2023 and later sampled form wording; no export effective date",
        dependency="sampled form wording changes; no export effective date or other export token established"),
    _t1("OFF_AREA_ACCIDENT_TYPE", (
        '"BELOW WATER, PIPE BURIED OR JETTED BELOW SEABED"',
        '"BELOW WATER, PIPE ON OR ABOVE SEABED"',
        '"PORTION OF RISER OUTSIDE OF SPLASH ZONE, INCLUDING RISER BEND"',
        "PLATFORM",
        "SPLASH ZONE OF RISER",
    ), form_only=(
        "shoreline/shore approach",
        "below-water burial/position",
        "splash zone",
        "riser outside splash zone",
    ), form_only_revision="B14 form-choice categories summarized in Stage 5; no export crosswalk",
        dependency="form-only choices and historical export compatibility unresolved"),
    _t1("PIPE_FACILITY_TYPE", ("INTERSTATE", "INTRASTATE"), rule_type="EXACT_RAW_TOKEN", readiness="READY_FOR_IMPLEMENTATION", dependency="Train-observed exact raw tokens only; 2010–2017 aggregate observations are non-exhaustive; export-domain completeness and continuity across PHMSA revisions are unverified; value-only validation does not enforce year/revision-specific applicability", evidence_status="TRAIN_RAW_TOKEN_OBSERVED; NON_EXHAUSTIVE; HISTORICAL_CONTINUITY_UNVERIFIED; NO_TEMPORAL_VALIDATION"),
    _t1("SYSTEM_PART_INVOLVED", (
        '"ABOVEGROUND STORAGE, INCLUDING ASSOCIATED EQUIPMENT AND PIPING"',
        '"BELOWGROUND STORAGE, INCLUDING ASSOCIATED EQUIPMENT AND PIPING"',
        '"OFFSHORE PIPELINE, INCLUDING RISER AND RISER BEND"',
        '"OFFSHORE PLATFORM, INCLUDING PLATFORM-MOUNTED EQUIPMENT AND PIPING"',
        '"ONSHORE PIPELINE, INCLUDING VALVE SITES"',
        "ONSHORE COMPRESSOR STATION EQUIPMENT AND PIPING",
        "ONSHORE REGULATOR/METERING STATION EQUIPMENT AND PIPING",
    ), dependency="historical export continuity across question relocation unresolved"),
    _t1("CLASS_LOCATION_TYPE", (
        "CLASS 1 LOCATION", "CLASS 2 LOCATION", "CLASS 3 LOCATION", "CLASS 4 LOCATION",
    ), rule_type="EXACT_RAW_TOKEN", readiness="READY_FOR_IMPLEMENTATION",
        dependency="Train-observed exact raw tokens only; 2010–2017 aggregate observations are non-exhaustive; export-domain completeness and continuity across PHMSA revisions are unverified; value-only validation does not enforce year/revision-specific applicability",
        evidence_status="TRAIN_RAW_TOKEN_OBSERVED; NON_EXHAUSTIVE; HISTORICAL_CONTINUITY_UNVERIFIED; NO_TEMPORAL_VALIDATION"),
    _t1("COULD_BE_HCA", ("YES", "NO"), rule_type="EXACT_RAW_TOKEN",
        dependency="incident-time meaning does not prove pre-event availability or row-level gates",
        evidence_status="TRAIN_RAW_TOKEN_OBSERVED; PREDICTION_TIME_AVAILABILITY_UNRESOLVED"),
    _t1("DETERMINATION_METHOD", ("METHOD1", "METHOD2"), rule_type="EXACT_RAW_TOKEN",
        dependency="historical wording and row-wise relation to COULD_BE_HCA unresolved"),
    _t2("PIR_RADIUS", _numeric_validator, "ASCII_UNSIGNED_INTEGER_OR_DECIMAL",
        "Owner-approved ASCII lexical grammar; no bounds, precision, or Not-Flammable sentinel",
        "LEXICAL_RULE_OWNER_APPROVED; BUSINESS_DOMAIN_UNRESOLVED"),
    _t2("MOP_PSIG", _numeric_validator, "ASCII_UNSIGNED_INTEGER_OR_DECIMAL",
        "Owner-approved ASCII lexical grammar; no bounds or precision; zero is valid",
        "LEXICAL_RULE_OWNER_APPROVED; PREDICTION_TIME_AVAILABILITY_UNRESOLVED"),
    _t1("PRESSURE_RESTRICTION_IND", ("YES", "NO"), rule_type="EXACT_RAW_TOKEN", readiness="READY_FOR_IMPLEMENTATION", dependency="Train-observed exact raw tokens only; 2010–2017 aggregate observations are non-exhaustive; export-domain completeness and continuity across PHMSA revisions are unverified; value-only validation does not enforce year/revision-specific applicability", evidence_status="TRAIN_RAW_TOKEN_OBSERVED; NON_EXHAUSTIVE; HISTORICAL_CONTINUITY_UNVERIFIED; NO_TEMPORAL_VALIDATION"),
    _t1("PIPELINE_FUNCTION", (
        "OFFSHORE GATHERING",
        "TRANSMISSION IN STORAGE FIELD",
        "TRANSMISSION LINE OF DISTRIBUTION SYSTEM",
        "TRANSMISSION SYSTEM",
        "TYPE A GATHERING",
        "TYPE B GATHERING",
    ), form_only=("TYPE C GATHERING",),
        form_only_revision="sampled 2022 and later forms; no export effective date",
        dependency="Type C appears in sampled later forms but is not a Train-observed export token; no effective date"),
    _t1("SCADA_IN_PLACE_IND", ("YES", "NO"), rule_type="EXACT_RAW_TOKEN",
        dependency="question-number and historical export continuity unresolved"),
)

if tuple(spec.field for spec in _specs) != PRIMARY_SET_A:
    raise RuntimeError("validator registry field order does not match locked PRIMARY_SET_A")

if len(_specs) != 33:
    raise RuntimeError("validator registry must contain exactly 33 fields")

_READY_FIELDS = frozenset({
    "MOP_PSIG",
    "PIR_RADIUS",
    "OFF_WATER_DEPTH",
    "WATER_DEPTH",
    "ONSHORE_STATE_ABBREVIATION",
    "OFFSHORE_STATE_ABBREVIATION",
    "OFFSHORE_COUNTY_NAME",
    "FEDERAL",
    "LOCATION_TYPE",
    "CROSSING",
    "PIPE_FACILITY_TYPE",
    "CLASS_LOCATION_TYPE",
    "PRESSURE_RESTRICTION_IND",
})
if {spec.field for spec in _specs if spec.readiness == "READY_FOR_IMPLEMENTATION"} != _READY_FIELDS:
    raise RuntimeError("only the 13 Owner-approved bounded fields may be READY_FOR_IMPLEMENTATION")
if sum(spec.readiness == "READY_FOR_IMPLEMENTATION" for spec in _specs) != 13:
    raise RuntimeError("validator registry must contain exactly 13 READY_FOR_IMPLEMENTATION fields")
if sum(spec.readiness == "DESIGN_CANDIDATE" for spec in _specs) != 16:
    raise RuntimeError("validator registry must retain 16 DESIGN_CANDIDATE fields")
if sum(spec.readiness == "BLOCKED" for spec in _specs) != 4:
    raise RuntimeError("validator registry must retain four BLOCKED fields")
if sum(spec.readiness == "EXCLUDED" for spec in _specs) != 0:
    raise RuntimeError("validator registry must retain zero EXCLUDED fields")

VALIDATOR_REGISTRY: Mapping[str, FieldValidatorSpec] = MappingProxyType({
    spec.field: spec for spec in _specs
})


def export_production_validators() -> Mapping[str, Callable[[object], bool]]:
    """Fail closed until every Primary Set A field is explicitly READY and implemented."""
    not_ready = tuple(
        f"{spec.field}={spec.readiness}"
        for spec in _specs
        if spec.readiness != "READY_FOR_IMPLEMENTATION" or spec.validator is None
    )
    if not_ready:
        raise ValidatorReadinessError(
            "strict-MDM validator export blocked; fields not READY_FOR_IMPLEMENTATION: "
            + ", ".join(not_ready)
        )
    return MappingProxyType({
        spec.field: spec.validator
        for spec in _specs
        if spec.validator is not None
    })


# Option A production bridge: exactly the independently READY subset.
OPTION_A_READY_FIELDS = frozenset(_READY_FIELDS)
OPTION_A_DESIGN_CANDIDATE_FIELDS = frozenset({"COMMODITY_RELEASED_TYPE", "ON_OFF_SHORE", "BRIDGE_CROSSING_IND", "BRIDGE_TYPE", "RAILROAD_CROSSING_IND", "ROAD_CROSSING_IND", "WATER_CROSSING_IND", "WATER_SUBTYPE", "OCS_TYPE", "OFF_AREA_ACCIDENT_TYPE", "SYSTEM_PART_INVOLVED", "COULD_BE_HCA", "DETERMINATION_METHOD", "SCADA_IN_PLACE_IND", "WATER_TYPE", "PIPELINE_FUNCTION"})
OPTION_A_BLOCKED_FIELDS = frozenset({"RAILROAD_TYPE", "ROAD_TYPE", "CROSSING_100_FEET", "OFF_ACCIDENT_ORIGIN"})
if (len(OPTION_A_READY_FIELDS) != 13 or len(OPTION_A_DESIGN_CANDIDATE_FIELDS) != 16 or len(OPTION_A_BLOCKED_FIELDS) != 4 or OPTION_A_READY_FIELDS & OPTION_A_DESIGN_CANDIDATE_FIELDS or OPTION_A_READY_FIELDS & OPTION_A_BLOCKED_FIELDS or OPTION_A_DESIGN_CANDIDATE_FIELDS & OPTION_A_BLOCKED_FIELDS or OPTION_A_READY_FIELDS | OPTION_A_DESIGN_CANDIDATE_FIELDS | OPTION_A_BLOCKED_FIELDS != frozenset(PRIMARY_SET_A)):
    raise RuntimeError("Option A readiness partition is not exactly 13/16/4")
if any(VALIDATOR_REGISTRY[n].readiness != "READY_FOR_IMPLEMENTATION" or not callable(VALIDATOR_REGISTRY[n].validator) for n in OPTION_A_READY_FIELDS) or any(VALIDATOR_REGISTRY[n].readiness != "DESIGN_CANDIDATE" for n in OPTION_A_DESIGN_CANDIDATE_FIELDS) or any(VALIDATOR_REGISTRY[n].readiness != "BLOCKED" or VALIDATOR_REGISTRY[n].validator is not None for n in OPTION_A_BLOCKED_FIELDS):
    raise RuntimeError("Option A readiness state/validator mismatch")

def export_option_a_ready_validators() -> Mapping[str, Callable[[object], bool]]:
    """Return an immutable mapping containing only the 13 READY validators."""
    return MappingProxyType({name: VALIDATOR_REGISTRY[name].validator for name in sorted(OPTION_A_READY_FIELDS)})
