"""Owner-authorized MDM v1.1 Primary Set A gate semantics.

Gate-parent comparisons are exact raw-string comparisons: no trimming, case
folding, or coercion. This module classifies blank target cells only.
"""
from __future__ import annotations

GATE_PARENT_FIELDS = (
    "ON_OFF_SHORE", "OFF_ACCIDENT_ORIGIN", "CROSSING",
    "WATER_CROSSING_IND", "NOT_FLAMMABLE_IND",
)
GATE_PARENT_DOMAINS = {
    "ON_OFF_SHORE": frozenset({"ONSHORE", "OFFSHORE"}),
    "OFF_ACCIDENT_ORIGIN": frozenset({
        "ON THE OUTER CONTINENTAL SHELF (OCS)", "IN STATE WATERS",
    }),
    "CROSSING": frozenset({"YES", "NO"}),
    "WATER_CROSSING_IND": frozenset({"YES"}),
    "NOT_FLAMMABLE_IND": frozenset({"NOT FLAMMABLE"}),
}
MDM_V1_1_STATES = (
    "OBSERVED_VALID", "ELIGIBLE_BUT_BLANK", "STRUCTURAL_NOT_APPLICABLE",
    "GATE_UNKNOWN_PARENT", "INVALID_OR_OUT_OF_DOMAIN",
)


def is_raw_blank(value: object) -> bool:
    return value is None or (isinstance(value, str) and value.strip() == "")


def classify_blank_target_state(field: str, parents: dict[str, object]) -> str:
    """Return one authorized missingness state for a blank READY target cell."""
    shore, origin = parents.get("ON_OFF_SHORE"), parents.get("OFF_ACCIDENT_ORIGIN")
    crossing, water = parents.get("CROSSING"), parents.get("WATER_CROSSING_IND")
    not_flammable = parents.get("NOT_FLAMMABLE_IND")
    if field == "PIR_RADIUS":
        return "STRUCTURAL_NOT_APPLICABLE" if not_flammable == "NOT FLAMMABLE" else "GATE_UNKNOWN_PARENT"
    if field == "OFF_WATER_DEPTH":
        if shore == "ONSHORE": return "STRUCTURAL_NOT_APPLICABLE"
        if shore == "OFFSHORE": return "ELIGIBLE_BUT_BLANK"
        return "GATE_UNKNOWN_PARENT"
    if field == "WATER_DEPTH":
        if shore == "OFFSHORE" or (shore == "ONSHORE" and crossing == "NO"):
            return "STRUCTURAL_NOT_APPLICABLE"
        if shore == "ONSHORE" and crossing == "YES" and water == "YES":
            return "ELIGIBLE_BUT_BLANK"
        return "GATE_UNKNOWN_PARENT"
    if field in {"ONSHORE_STATE_ABBREVIATION", "FEDERAL", "LOCATION_TYPE", "CROSSING"}:
        if shore == "OFFSHORE": return "STRUCTURAL_NOT_APPLICABLE"
        if shore == "ONSHORE": return "ELIGIBLE_BUT_BLANK"
        return "GATE_UNKNOWN_PARENT"
    if field in {"OFFSHORE_STATE_ABBREVIATION", "OFFSHORE_COUNTY_NAME"}:
        if shore == "ONSHORE": return "STRUCTURAL_NOT_APPLICABLE"
        if shore == "OFFSHORE" and origin == "ON THE OUTER CONTINENTAL SHELF (OCS)":
            return "STRUCTURAL_NOT_APPLICABLE"
        if shore == "OFFSHORE" and origin == "IN STATE WATERS":
            return "ELIGIBLE_BUT_BLANK"
        return "GATE_UNKNOWN_PARENT"
    return "ELIGIBLE_BUT_BLANK"


def collect_parent_anomalies(key: str, partition: str, parents: dict[str, object]):
    """Return separate gate-consistency and non-canonical-parent ledgers."""
    shore, crossing = parents.get("ON_OFF_SHORE"), parents.get("CROSSING")
    water, origin = parents.get("WATER_CROSSING_IND"), parents.get("OFF_ACCIDENT_ORIGIN")
    consistency = []

    def add(rule_id: str, fields: tuple[str, ...]):
        consistency.append((key, partition, rule_id, "|".join(fields)))

    if shore == "OFFSHORE" and not is_raw_blank(crossing):
        add("OFFSHORE_WITH_NONBLANK_CROSSING", ("ON_OFF_SHORE", "CROSSING"))
    if shore == "OFFSHORE" and water == "YES":
        add("OFFSHORE_WITH_WATER_CROSSING_YES", ("ON_OFF_SHORE", "WATER_CROSSING_IND"))
    if shore == "ONSHORE" and crossing == "NO" and water == "YES":
        add("ONSHORE_CROSSING_NO_WITH_WATER_CROSSING_YES",
            ("ON_OFF_SHORE", "CROSSING", "WATER_CROSSING_IND"))
    if shore == "ONSHORE" and not is_raw_blank(origin):
        add("ONSHORE_WITH_NONBLANK_OFF_ACCIDENT_ORIGIN",
            ("ON_OFF_SHORE", "OFF_ACCIDENT_ORIGIN"))
    domains = {
        "ON_OFF_SHORE": {"ONSHORE", "OFFSHORE"},
        "OFF_ACCIDENT_ORIGIN": {"ON THE OUTER CONTINENTAL SHELF (OCS)", "IN STATE WATERS"},
        "CROSSING": {"YES", "NO"}, "WATER_CROSSING_IND": {"YES"},
        "NOT_FLAMMABLE_IND": {"NOT FLAMMABLE"},
    }
    noncanonical = []
    for field in GATE_PARENT_FIELDS:
        value = parents.get(field)
        if not is_raw_blank(value) and value not in domains[field]:
            noncanonical.append((key, partition, field, str(value), "NON_CANONICAL_PARENT_VALUE"))
    return consistency, noncanonical
