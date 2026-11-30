#!/usr/bin/env python3
"""
TP-Cause Layer 1 — Unified Feature Matrix & Record-Level Gate Reconciliation (v4.7)
===================================================================================
Implements every v4.2 audit requirement and design decision:
  1. Operator Registry (`in`, `not_in`, `is_blank`, `is_not_blank`, `mutual_exclusion_blank`, `none`)
     with explicit semantics, valid relation types, empty-value behavior, and unit tests.
  2. Single Source of Truth `canonical_gate_rule`: auto-generated from `(parent, child, gate_operator,
     gate_expected_values)`; any mismatch with human-readable `gate_rule` is a blocking error.
  3. Edge Approval Gating (`edge_approval_status` in `{APPROVED_ACTIVE, CANDIDATE_UNVERIFIED}`):
     only `APPROVED_ACTIVE` edges execute in the Gate Engine; `CANDIDATE_UNVERIFIED` edges are logged
     in `layer1_dag_candidate_edges.csv` for coverage without auto-activation.
  4. Dual Schema Contracts:
       - `EXACT_SCHEMA` (exact column set AND exact order) for DAGs, `layer1_conflict_resolutions.csv`,
         and `layer1_gate_anomaly_resolutions.csv`.
       - `REQUIRED_AND_ALLOWED_SCHEMA` (required columns must exist; ANY column outside allowed set
         is a blocking error; column order free) for audit/profile CSVs.
  5. Strict Conflict Resolution Validation:
       - `FINAL_RESOLUTION_STATUSES` = `{resolved_human_review, resolved_exclude, resolved_conditional_keep}`.
       - `deferred_needs_further_evidence` remains in `unresolved_conflicted_fields` (never counted as resolved).
       - `temporal_class` is mandatory; compatibility checked between `decision_status`, `set_assignment`,
         and `primary_model_eligibility`.
  6. Dedicated Gate Anomaly Resolution Engine (`layer1_gate_anomaly_resolutions.csv`):
       - Raw-data-preserving (never mutates raw values).
       - Tracks `unresolved_record_gate_anomalies_n` vs `total_record_gate_anomalies_n` so Layer 1 lock
         depends on documented human disposition rather than deleting valid historical anomalies.
  7. Independent Record-Level Numeric Validation Layer (Part F):
       - Checks `NUM_EMPLOYEES_TESTED/FAILED` and `NUM_CONTRACTORS_TESTED/FAILED` for non-negativity,
         `failed <= tested`, and zero vs blank distinction (`layer1_numeric_validation_anomalies.csv`).
  8. Explicit distinction of `eligible`, `populated`, and `required` in `layer1_dag_eligible_blank_summary.csv`.
  9. Strict raw TSV row-length check (immediate halt with `RAW_STRUCTURE_INVALID`), Tarjan SCC exact cycle
     extraction, self-loop explicit reporting, and 3-state lock readiness (`technical_validation_passed`,
     `human_review_complete`, `ready_for_layer1_lock`).
"""

import csv
import hashlib
import io
import json
import os
import platform
import re
import sys
import zipfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Union

import pandas as pd

# Load the shared protected I/O boundary when this legacy script is run directly.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from tp_cause import io_guard

_REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


def _write_csv_output(frame: pd.DataFrame, destination: Path, **kwargs) -> None:
    """Serialize CSV in memory, then publish atomically without replacement."""
    buffer = io.StringIO(newline="")
    frame.to_csv(buffer, **kwargs)
    io_guard.safe_write_output(
        destination, buffer.getvalue().encode("utf-8"),
        allowed_output_root=destination.parent,
        repository_root=_REPOSITORY_ROOT,
    )


def _write_json_output(payload: dict, destination: Path) -> None:
    """Publish a complete JSON document atomically without replacement."""
    data = json.dumps(payload, indent=2).encode("utf-8")
    io_guard.safe_write_output(
        destination, data,
        allowed_output_root=destination.parent,
        repository_root=_REPOSITORY_ROOT,
    )


def _publish_self_test_report(report: dict, configured_path: str | None, label: str) -> Path:
    """Publish self-test JSON externally using the same no-replace boundary."""
    if configured_path is None:
        report_dir, _ = io_guard.create_output_directory(
            OUTPUT_ROOT / f"{label}_{RUN_ID}", repository_root=_REPOSITORY_ROOT
        )
        destination = report_dir / "test_report.json"
    else:
        destination = Path(configured_path).expanduser()
        if not destination.is_absolute():
            raise ValueError("--test-report must be an absolute path outside the repository")
        if not destination.parent.is_dir():
            raise ValueError("--test-report parent directory must already exist")
    _write_json_output(report, destination)
    return destination

# ==============================================================================
# CONFIG & SCHEMA CONTRACTS
# ==============================================================================
RAW_SOURCE: Union[Path, tuple[Path, str]] = (
    Path("incident_gas_transmission_gathering_jan2010_present.zip"),
    "incident_gas_transmission_gathering_jan2010_present.txt",
)

# EXACT_SCHEMA (exact column list AND exact order)
EXACT_DAG_SCHEMA = [
    "parent", "child", "relation_type", "gate_operator",
    "gate_expected_values", "gate_rule", "evidence_basis", "edge_approval_status",
]

EXACT_CONFLICT_RESOLUTION_SCHEMA = [
    "field", "conflict_reference", "set_assignment", "primary_model_eligibility",
    "temporal_class", "rationale", "reviewer", "resolution_date", "decision_status",
]

EXACT_GATE_ANOMALY_RESOLUTION_SCHEMA = [
    "report_number", "parent", "child", "observed_parent_raw", "observed_child_raw",
    "anomaly_type", "resolution_decision", "evidence_basis", "human_review_status",
    "uncertainty_or_limitation", "reviewer", "resolution_date",
]

EXACT_NUMERIC_ANOMALY_RESOLUTION_SCHEMA = [
    "report_number", "rule_group", "anomaly_type", "tested_raw", "failed_raw",
    "resolution_decision", "evidence_basis", "human_review_status",
    "uncertainty_or_limitation", "reviewer", "resolution_date",
]

# REQUIRED_AND_ALLOWED_SCHEMA for audit/profile sources (unknown extra columns -> blocking error)
AUDIT_SOURCES = [
    {
        "source_tag": "Batch1_GJKEH",
        "source": (Path("tp_cause_audit_batch1.zip"), "semantic_audit_batch1_G_J_K_E_H.csv"),
        "col_map": {},
        "required_cols": {"field", "form_part", "temporal_class", "set_assignment", "decision_status"},
        "allowed_cols": {
            "field", "form_part", "n_nonblank", "pct_missing", "n_unique_nonblank",
            "first_year", "last_year", "temporal_class", "leakage_risk",
            "set_assignment", "decision_status",
        },
    },
    {
        "source_tag": "Unmatched18",
        "source": (Path("tp_cause_audit_batch1_unmatched18.zip"), "unmatched18_historical_audit.csv"),
        "col_map": {"field_name": "field"},
        "required_cols": {"field"},
        # Profile file contains historical summary columns (`n_present`, `values`, `report_type_counts`) plus dynamic annual/cause columns
        "allowed_cols": {
            "field", "n_present", "values", "report_type_counts",
            "n_nonblank", "pct_nonblank", "first_year", "last_year",
            "notes", "decision_status", "set_assignment", "form_part",
        },
        "allowed_col_regex": r"^(20\d{2}.*|cause_.*|top_values|n_unique.*)$",
    },
    {
        "source_tag": "ABC_v2",
        "source": (Path("tp_cause_audit_batch2_ABC_v2.zip"), "parts_A_C_semantic_audit_v2.csv"),
        "col_map": {"set_A_evidence_basis": "evidence_basis"},
        "required_cols": {"field", "form_part", "temporal_class", "set_assignment", "evidence_basis", "era_shift_flag", "decision_status"},
        "allowed_cols": {
            "field", "form_part", "n_nonblank", "pct_nonblank", "first_year", "last_year",
            "temporal_class", "set_assignment", "evidence_basis",
            "availability_evidence_at_t1", "actual_known_time_in_report_lifecycle",
            "era_shift_flag", "decision_status",
        },
    },
    {
        "source_tag": "DF_profile_parts",
        "source": (Path("tp_cause_audit_DF_batch3.zip"), "DF_field_profile.csv"),
        "col_map": {"part": "form_part"},
        "required_cols": {"field", "form_part"},
        "allowed_cols": {
            "form_part", "field", "n_records", "n_nonblank", "pct_nonblank",
            "first_incident_year_nonblank", "last_incident_year_nonblank",
            "n_unique_nonblank", "top_values",
        },
        "keep_only_cols": ["field", "form_part"],
    },
    {
        "source_tag": "DF_addendum",
        "source": Path("DF_feature_decision_addendum_v2_4_draft.csv"),
        "col_map": {
            "provisional_decision": "set_assignment",
            "rationale_and_conditions": "rationale_notes",
        },
        "required_cols": {"field", "form_part", "temporal_class", "set_assignment", "era_shift_flag", "decision_status", "rationale_notes"},
        "allowed_cols": {"field", "form_part", "temporal_class", "set_assignment", "era_shift_flag", "decision_status", "rationale_notes"},
    },
]

DAG_SOURCES = [
    (Path("tp_cause_audit_batch2_ABC_v2.zip"), "parts_A_C_dependency_DAG_v2.csv"),
    Path("parts_D_F_dependency_DAG_v2_2.csv"),
]

CONFLICT_RESOLUTIONS_CSV = Path("layer1_conflict_resolutions.csv")
GATE_ANOMALY_RESOLUTIONS_CSV = Path("layer1_gate_anomaly_resolutions.csv")
NUMERIC_ANOMALY_RESOLUTIONS_CSV = Path("layer1_numeric_anomaly_resolutions.csv")
RUN_ID = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
OUTPUT_ROOT = Path(os.environ.get("TP_CAUSE_OUTPUT_ROOT", str(Path.home() / "TP-Cause-Outputs"))).expanduser()
OUT_DIR = OUTPUT_ROOT / f"tp_cause_layer1_unified_v4_7_{RUN_ID}"

# ==============================================================================
# CONTROLLED VOCABULARIES & COMPATIBILITY MATRICES
# ==============================================================================
ALLOWED_SET_VOCAB = {
    "TARGET",
    "SET_A_CANDIDATE",
    "SET_A_CONDITIONAL",
    "SET_B_CANDIDATE",
    "SET_B_CANDIDATE_WITH_CONDITIONALITY",
    "SET_B_EXPLORATORY",
    "SET_C_POST_EVENT",
    "EXCLUDE",
    "EXCLUDE_ERA_SHIFT",
    "EXCLUDE_ERA_PROXY",
    "EXCLUDE_FROM_PRIMARY_A_B",
    "PENDING_REVIEW",
}

ALLOWED_ELIGIBILITY_VOCAB = {
    "TARGET",
    "ELIGIBLE",
    "CONDITIONAL_REVIEW",
    "EXPLORATORY_ONLY",
    "EXCLUDED",
}

COMPATIBLE_ELIGIBILITY_MAP: dict[str, set[str]] = {
    "TARGET": {"TARGET"},
    "SET_A_CANDIDATE": {"ELIGIBLE", "CONDITIONAL_REVIEW"},
    "SET_A_CONDITIONAL": {"CONDITIONAL_REVIEW"},
    "SET_B_CANDIDATE": {"ELIGIBLE", "CONDITIONAL_REVIEW"},
    "SET_B_CANDIDATE_WITH_CONDITIONALITY": {"CONDITIONAL_REVIEW"},
    "SET_B_EXPLORATORY": {"EXPLORATORY_ONLY"},
    "SET_C_POST_EVENT": {"EXCLUDED"},
    "EXCLUDE": {"EXCLUDED"},
    "EXCLUDE_ERA_SHIFT": {"EXCLUDED"},
    "EXCLUDE_ERA_PROXY": {"EXCLUDED"},
    "EXCLUDE_FROM_PRIMARY_A_B": {"EXCLUDED"},
    "PENDING_REVIEW": {"CONDITIONAL_REVIEW", "EXCLUDED"},
}

FINAL_RESOLUTION_STATUSES = {
    "resolved_human_review",
    "resolved_exclude",
    "resolved_conditional_keep",
}
DEFERRED_RESOLUTION_STATUSES = {
    "deferred_needs_further_evidence",
}
ALLOWED_RESOLUTION_STATUS_VOCAB = FINAL_RESOLUTION_STATUSES | DEFERRED_RESOLUTION_STATUSES

FINAL_ANOMALY_REVIEW_STATUSES = {
    "REVIEWED_DOCUMENTED_KEEP_RAW",
    "REVIEWED_EXCLUDE_FEATURE_KEEP_RAW",
    "REVIEWED_FORM_REGIME_ARTIFACT_KEEP_RAW",
}
ALLOWED_ANOMALY_REVIEW_STATUSES = FINAL_ANOMALY_REVIEW_STATUSES | {"DEFERRED_NEEDS_REVIEW"}

FINAL_NUMERIC_REVIEW_STATUSES = {
    "CONFIRMED_DATA_ERROR_KEEP_RAW",
    "REVIEWED_DOCUMENTED_EXPLANATION_KEEP_RAW",
}
ALLOWED_NUMERIC_REVIEW_STATUSES = FINAL_NUMERIC_REVIEW_STATUSES | {"DEFERRED_NEEDS_REVIEW"}

COMPATIBLE_NUMERIC_DECISION_MAP: dict[str, set[str]] = {
    "CONFIRMED_DATA_ERROR_KEEP_RAW": {
        "flag_data_error_keep_raw",
        "exclude_from_numeric_analysis_keep_raw",
    },
    "REVIEWED_DOCUMENTED_EXPLANATION_KEEP_RAW": {
        "accept_documented_reporting_behavior_keep_raw",
        "keep_raw_with_documented_caveat",
    },
    "DEFERRED_NEEDS_REVIEW": {
        "defer_pending_source_verification",
    },
}

ALLOWED_EDGE_APPROVAL_STATUSES = {"APPROVED_ACTIVE", "CANDIDATE_UNVERIFIED"}

VOCAB_SYNONYM_MAP: dict[str, tuple[str, str]] = {
    "target": ("TARGET", "TARGET"),
    "set a candidate": ("SET_A_CANDIDATE", "ELIGIBLE"),
    "set_a_candidate": ("SET_A_CANDIDATE", "ELIGIBLE"),
    "set a conditional": ("SET_A_CONDITIONAL", "CONDITIONAL_REVIEW"),
    "set a conditional child": ("SET_A_CONDITIONAL", "CONDITIONAL_REVIEW"),
    "set_a_conditional": ("SET_A_CONDITIONAL", "CONDITIONAL_REVIEW"),
    "set b candidate": ("SET_B_CANDIDATE", "ELIGIBLE"),
    "set_b_candidate": ("SET_B_CANDIDATE", "ELIGIBLE"),
    "set_b_candidate_with_conditionality": ("SET_B_CANDIDATE_WITH_CONDITIONALITY", "CONDITIONAL_REVIEW"),
    "set b exploratory": ("SET_B_EXPLORATORY", "EXPLORATORY_ONLY"),
    "set b exploratory / exclude primary": ("SET_B_EXPLORATORY", "EXPLORATORY_ONLY"),
    "set_b_exploratory": ("SET_B_EXPLORATORY", "EXPLORATORY_ONLY"),
    "set c": ("SET_C_POST_EVENT", "EXCLUDED"),
    "set_c_post_event": ("SET_C_POST_EVENT", "EXCLUDED"),
    "exclude": ("EXCLUDE", "EXCLUDED"),
    "exclude_era_shift": ("EXCLUDE_ERA_SHIFT", "EXCLUDED"),
    "exclude_era_proxy": ("EXCLUDE_ERA_PROXY", "EXCLUDED"),
    "exclude_from_primary_a_b": ("EXCLUDE_FROM_PRIMARY_A_B", "EXCLUDED"),
    "exclude from primary a/b": ("EXCLUDE_FROM_PRIMARY_A_B", "EXCLUDED"),
    "pending / low-frequency candidate": ("PENDING_REVIEW", "CONDITIONAL_REVIEW"),
    "pending_review": ("PENDING_REVIEW", "CONDITIONAL_REVIEW"),
}

POLICY_RULES_SOURCE = [
    {
        "field": "ACCIDENT_PSIG", "form_part": "Part E", "temporal_class": "at-event",
        "set_assignment": "SET_B_EXPLORATORY", "primary_model_eligibility": "EXPLORATORY_ONLY",
        "decision_status": "audited_exploratory",
        "rationale_notes": "At-event operating pressure (2,071 nonblank); excluded from primary Set A.",
    },
    {
        "field": "ACCIDENT_PRESSURE", "form_part": "Part E", "temporal_class": "at-event",
        "set_assignment": "SET_B_EXPLORATORY", "primary_model_eligibility": "EXPLORATORY_ONLY",
        "decision_status": "audited_exploratory",
        "rationale_notes": "At-event MAOP exceedance status (2,071 nonblank); excluded from primary Set A.",
    },
    {
        "field": "GAS_ODORIZED_IND", "form_part": "Part E", "temporal_class": "pre-event",
        "set_assignment": "EXCLUDE_FROM_PRIMARY_A_B", "primary_model_eligibility": "EXCLUDED",
        "decision_status": "resolved_exclude_parent_891",
        "rationale_notes": "Child of 891-record block parent GAS_REQUIRED_ODORIZED_IND; 13 E5 anomalies logged.",
    },
    {
        "field": "INCOMPAT_COMMOD_IND", "form_part": "Part E", "temporal_class": "pre-event",
        "set_assignment": "EXCLUDE_ERA_SHIFT", "primary_model_eligibility": "EXCLUDED",
        "era_shift_flag": "TRUE", "decision_status": "resolved_exclude_zero_in_train",
        "rationale_notes": "6 nonblank records (2019-2026); 0 in Train 2010-2017.",
    },
    {
        "field": "EXTRA_THICK_WALL_IND", "form_part": "Part E", "temporal_class": "pre-event",
        "set_assignment": "PENDING_REVIEW", "primary_model_eligibility": "CONDITIONAL_REVIEW",
        "decision_status": "unresolved_reverse_sparsity_4_in_train_0_post2017",
        "rationale_notes": "4 records in 2011-2017; 0 in Validation/Test (2018-2026) — temporally untestable.",
    },
    {
        "field": "PHMSA_RESTRICTION_IND", "form_part": "Part E", "temporal_class": "pre-event",
        "set_assignment": "SET_A_CONDITIONAL", "primary_model_eligibility": "CONDITIONAL_REVIEW",
        "decision_status": "unresolved_high_sparsity",
        "rationale_notes": "Independent E4b column (40 YES: 30 NOT MANDATED, 5 STATE, 5 PHMSA); conditional child of E4.",
    },
]

TRUE_DECISION_COLS = ["set_assignment", "primary_model_eligibility", "temporal_class"]
METADATA_DIFF_COLS = ["form_part", "era_shift_flag", "decision_status"]
ALL_CONSOLIDATION_COLS = TRUE_DECISION_COLS + METADATA_DIFF_COLS

TARGET_COLS = [
    "field", "form_part",
    "dependency_parent_active", "structural_gate_active",
    "dependency_parent_all", "structural_gate_all",
    "temporal_class", "set_assignment", "primary_model_eligibility",
    "evidence_basis", "era_shift_flag", "decision_status", "rationale_notes",
    "temporal_class_source",
]

ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


# ==============================================================================
# OPERATOR REGISTRY & CANONICAL GATE RULE GENERATOR (Single Source of Truth)
# ==============================================================================
def _eval_in(p_series: pd.Series, expected_vals: set[str]) -> pd.Series:
    return p_series.str.strip().str.upper().isin(expected_vals)


def _eval_not_in(p_series: pd.Series, expected_vals: set[str]) -> pd.Series:
    p_clean = p_series.str.strip().str.upper()
    return (p_clean != "") & (~p_clean.isin(expected_vals))


def _eval_is_blank(p_series: pd.Series, _expected_vals: set[str]) -> pd.Series:
    return p_series.str.strip() == ""


def _eval_is_not_blank(p_series: pd.Series, _expected_vals: set[str]) -> pd.Series:
    return p_series.str.strip() != ""


OPERATOR_REGISTRY: dict[str, dict] = {
    "in": {
        "valid_relation_types": {"hard_gate"},
        "requires_expected_values": True,
        "eval_parent_eligible": _eval_in,
        "blank_parent_is_eligible": False,
    },
    "not_in": {
        "valid_relation_types": {"hard_gate"},
        "requires_expected_values": True,
        "eval_parent_eligible": _eval_not_in,
        "blank_parent_is_eligible": False,
    },
    "is_blank": {
        "valid_relation_types": {"hard_gate"},
        "requires_expected_values": False,
        "eval_parent_eligible": _eval_is_blank,
        "blank_parent_is_eligible": True,
    },
    "is_not_blank": {
        "valid_relation_types": {"hard_gate"},
        "requires_expected_values": False,
        "eval_parent_eligible": _eval_is_not_blank,
        "blank_parent_is_eligible": False,
    },
    "mutual_exclusion_blank": {
        "valid_relation_types": {"semantic_reference"},
        "requires_expected_values": True,
        "eval_parent_eligible": _eval_in,
        "blank_parent_is_eligible": False,
    },
    "none": {
        "valid_relation_types": {"semantic_reference"},
        "requires_expected_values": False,
        "eval_parent_eligible": None,
        "blank_parent_is_eligible": False,
    },
}


def canonical_gate_rule(parent: str, child: str, operator: str, expected_values: str) -> str:
    op = operator.strip().lower()
    p = parent.strip()
    c = child.strip()
    vals = [v.strip() for v in expected_values.split("|") if v.strip()]
    if op == "in":
        if len(vals) == 1:
            return f"{p} == '{vals[0]}'"
        joined = ", ".join(f"'{v}'" for v in vals)
        return f"{p} in {{{joined}}}"
    if op == "not_in":
        joined = ", ".join(f"'{v}'" for v in vals)
        return f"{p} not in {{{joined}}}"
    if op == "is_blank":
        return f"{p} is BLANK"
    if op == "is_not_blank":
        return f"{p} is NOT BLANK"
    if op == "mutual_exclusion_blank":
        joined = ", ".join(f"'{v}'" for v in vals)
        return f"{p} in {{{joined}}} => {c} must be BLANK"
    if op == "none":
        return f"SEMANTIC_REFERENCE({p} -> {c})"
    raise ValueError(f"Unsupported operator in canonical_gate_rule: '{op}'")


# ==============================================================================
# SOURCE-SCOPED TEMPORAL CONTRACTS & TRIPLE VALIDATOR (v4.7)
# ==============================================================================
SOURCE_TEMPORAL_VOCAB = {
    "DF_addendum": {"pre-event", "at-event", "post-event", "temporally_unresolved"},
    "Batch1_GJKEH": {"target", "post-event", "pre-event_cause_gated", "metadata"},
    "ABC_v2": {
        "pre-event", "pre-event_gated", "at-event_failure_mode", "at-event_or_era",
        "field_observed_as_found", "field_observed_or_c3_gated", "post-event",
        "mixed_free_text", "metadata",
    },
    "Audit_Policy_Rules": {"pre-event", "at-event", "post-event", "temporally_unresolved"},
}

TEMPORAL_SET_COMPATIBILITY = {
    "pre-event": {"SET_A_CANDIDATE", "SET_A_CONDITIONAL", "EXCLUDE", "EXCLUDE_ERA_SHIFT", "EXCLUDE_ERA_PROXY", "EXCLUDE_FROM_PRIMARY_A_B", "PENDING_REVIEW"},
    "at-event": {"SET_B_EXPLORATORY", "EXCLUDE", "EXCLUDE_FROM_PRIMARY_A_B", "EXCLUDE_ERA_SHIFT"},
    "at-event_failure_mode": {"SET_B_EXPLORATORY", "EXCLUDE", "EXCLUDE_FROM_PRIMARY_A_B", "EXCLUDE_ERA_SHIFT"},
    "at-event_or_era": {"EXCLUDE_ERA_SHIFT", "EXCLUDE"},
    "post-event": {"SET_C_POST_EVENT", "EXCLUDE"},
    "temporally_unresolved": {"PENDING_REVIEW", "EXCLUDE", "EXCLUDE_FROM_PRIMARY_A_B"},
    "pre-event_cause_gated": {"SET_B_CANDIDATE_WITH_CONDITIONALITY", "EXCLUDE"},
    "pre-event_gated": {"EXCLUDE", "SET_A_CONDITIONAL", "SET_B_CANDIDATE"},
    "field_observed_as_found": {"SET_B_CANDIDATE", "EXCLUDE"},
    "field_observed_or_c3_gated": {"SET_B_CANDIDATE", "EXCLUDE"},
    "metadata": {"EXCLUDE"},
    "mixed_free_text": {"EXCLUDE"},
    "target": {"TARGET"},
}

CONDITIONAL_SET_A_STATUSES = {
    "conditional_gate_reviewed_impl_constraints",
    "conditional_pending_gate_review",
    "conditional_spatial_generalization",
    "unresolved_high_sparsity",
}


def validate_source_temporal_contract(df: pd.DataFrame, source_tag: str) -> None:
    """Reject blank or out-of-contract temporal labels in decision-bearing sources."""
    if source_tag not in SOURCE_TEMPORAL_VOCAB:
        return
    if "temporal_class" not in df.columns:
        raise ValueError(f"[{source_tag}] temporal_class column is required by source-scoped contract.")
    allowed = SOURCE_TEMPORAL_VOCAB[source_tag]
    vals = df["temporal_class"].astype(str).str.strip()
    blanks = df.index[vals.eq("")].tolist()
    if blanks:
        raise ValueError(f"[{source_tag}] blank temporal_class values at source rows {blanks[:20]} (n={len(blanks)}).")
    invalid = sorted(set(vals) - allowed)
    if invalid:
        raise ValueError(f"[{source_tag}] invalid temporal_class values {invalid}; allowed={sorted(allowed)}.")


def validate_decision_triple(
    source_tag: str,
    field: str,
    temporal_class: str,
    set_assignment: str,
    decision_status: str,
    rationale_notes: str = "",
    evidence_basis: str = "",
) -> None:
    """Validate source scope, temporal/set compatibility, and status semantics."""
    t = str(temporal_class).strip()
    a = str(set_assignment).strip()
    st = str(decision_status).strip()
    rationale = str(rationale_notes).strip()

    if source_tag in SOURCE_TEMPORAL_VOCAB and t not in SOURCE_TEMPORAL_VOCAB[source_tag]:
        raise ValueError(f"[{source_tag}] {field}: temporal_class '{t}' is outside source vocabulary.")
    if not t:
        raise ValueError(f"[{source_tag}] {field}: temporal_class is blank.")

    allowed_sets = TEMPORAL_SET_COMPATIBILITY.get(t)
    if allowed_sets is None:
        raise ValueError(f"[{source_tag}] {field}: temporal_class '{t}' has no compatibility rule.")
    if a not in allowed_sets:
        raise ValueError(f"[{source_tag}] {field}: incompatible triple temporal_class='{t}', set_assignment='{a}'.")

    if a == "TARGET":
        if field != "CAUSE" or st != "locked_target":
            raise ValueError(f"[{source_tag}] {field}: TARGET is permitted only for CAUSE with locked_target.")
    elif field == "CAUSE":
        raise ValueError(f"[{source_tag}] CAUSE must have set_assignment=TARGET.")

    if a == "PENDING_REVIEW":
        if not (st.startswith("unresolved_") or st.startswith("pending_")):
            raise ValueError(f"[{source_tag}] {field}: PENDING_REVIEW requires unresolved_* or pending_* status.")
    elif a == "SET_A_CONDITIONAL":
        if st not in CONDITIONAL_SET_A_STATUSES:
            raise ValueError(f"[{source_tag}] {field}: SET_A_CONDITIONAL has undefined/non-conditional decision_status '{st}'.")
        evidence = str(evidence_basis).strip()
        if not rationale and not (source_tag == "ABC_v2" and evidence):
            raise ValueError(f"[{source_tag}] {field}: SET_A_CONDITIONAL requires non-empty rationale_notes (DF_addendum) or evidence_basis (ABC_v2).")
    elif a.startswith("EXCLUDE"):
        if not st.startswith("resolved_exclude"):
            raise ValueError(f"[{source_tag}] {field}: {a} requires resolved_exclude* status.")
    elif a == "SET_B_EXPLORATORY":
        if not st.startswith("audited_exploratory"):
            raise ValueError(f"[{source_tag}] {field}: SET_B_EXPLORATORY requires audited_exploratory* status.")
    elif a == "SET_C_POST_EVENT":
        if not st.startswith("resolved_set_c"):
            raise ValueError(f"[{source_tag}] {field}: SET_C_POST_EVENT requires resolved_set_c* status.")
    elif a == "SET_B_CANDIDATE":
        if not st.startswith("resolved_set_b"):
            raise ValueError(f"[{source_tag}] {field}: SET_B_CANDIDATE requires resolved_set_b* status.")
    elif a == "SET_B_CANDIDATE_WITH_CONDITIONALITY":
        if not (st.startswith("unresolved_") or st.startswith("conditional_") or st.startswith("resolved_set_b")):
            raise ValueError(f"[{source_tag}] {field}: conditional Set B requires unresolved_*, conditional_* or resolved_set_b* status.")
    elif a == "SET_A_CANDIDATE":
        if not (st == "pending_final_lock" or st.startswith("resolved_set_a")):
            raise ValueError(f"[{source_tag}] {field}: SET_A_CANDIDATE requires pending_final_lock or resolved_set_a* status.")


# ==============================================================================
# CONFLICT RESOLUTION SEMANTIC CONTRACT (CR-01, v4.7)
# ==============================================================================
CONFLICT_RESOLUTION_TEMPORAL_VOCAB = (
    SOURCE_TEMPORAL_VOCAB["DF_addendum"]
    | SOURCE_TEMPORAL_VOCAB["Batch1_GJKEH"]
    | SOURCE_TEMPORAL_VOCAB["ABC_v2"]
)

CONFLICT_RESOLUTION_STATUS_ALLOWED_SETS: dict[str, set[str]] = {
    "resolved_exclude": {
        "EXCLUDE",
        "EXCLUDE_ERA_SHIFT",
        "EXCLUDE_ERA_PROXY",
        "EXCLUDE_FROM_PRIMARY_A_B",
    },
    "resolved_conditional_keep": {
        "SET_A_CONDITIONAL",
        "SET_B_CANDIDATE_WITH_CONDITIONALITY",
        "SET_B_EXPLORATORY",
    },
    "resolved_human_review": {
        "TARGET",
        "SET_A_CANDIDATE",
        "SET_B_CANDIDATE",
        "SET_C_POST_EVENT",
    },
}

MIN_CONDITIONAL_RATIONALE_LEN = 15
INSUFFICIENT_RATIONALE_PLACEHOLDERS = {
    "tbd", "todo", "n/a", "na", "none", "null", "ok", "yes", "no", "pending", "-", "--", "...",
}


def validate_conflict_resolution_triple(
    field: str,
    temporal_class: str,
    set_assignment: str,
    primary_model_eligibility: str,
    decision_status: str,
    rationale: str,
) -> tuple[str, str]:
    """
    Independent semantic validator for Conflict Resolution rows (CR-01).
    Enforces:
      - Independent temporal vocabulary (union of DF_addendum, Batch1_GJKEH, ABC_v2).
      - Disjoint final decision_status -> set_assignment mapping (no EXCLUDE* overlap;
        PENDING_REVIEW forbidden in all final statuses).
      - Exact pair compatibility via COMPATIBLE_ELIGIBILITY_MAP (no free Cartesian product).
      - Temporal/set compatibility via TEMPORAL_SET_COMPATIBILITY.
      - TARGET restricted strictly to field == 'CAUSE'.
      - Sufficient rationale for resolved_conditional_keep.
      - Conservative deferred_needs_further_evidence handling (kept outside final rules).
    Returns normalized (canon_set, final_elig).
    """
    fld = str(field).strip()
    t = str(temporal_class).strip()
    st = str(decision_status).strip()
    rat = str(rationale).strip()

    if st not in ALLOWED_RESOLUTION_STATUS_VOCAB:
        raise ValueError(f"[Conflict_Resolutions] {fld}: invalid decision_status '{st}'.")

    if not rat:
        raise ValueError(f"[Conflict_Resolutions] {fld}: rationale is empty.")

    canon_set, final_elig, _ = normalize_set_vocab(
        str(set_assignment), str(primary_model_eligibility), fld, "conflict_resolutions"
    )

    if st in DEFERRED_RESOLUTION_STATUSES:
        allowed_deferred_temporal = CONFLICT_RESOLUTION_TEMPORAL_VOCAB | {"UNRESOLVED_TEMPORAL_CLASS"}
        if not t or t not in allowed_deferred_temporal:
            raise ValueError(
                f"[Conflict_Resolutions] {fld}: deferred temporal_class '{t}' is empty or outside allowed vocabulary."
            )
        return canon_set, final_elig

    # Final resolution statuses (resolved_exclude, resolved_conditional_keep, resolved_human_review)
    if not t or t not in CONFLICT_RESOLUTION_TEMPORAL_VOCAB:
        raise ValueError(
            f"[Conflict_Resolutions] {fld}: final resolution temporal_class '{t}' is outside "
            f"CONFLICT_RESOLUTION_TEMPORAL_VOCAB (UNRESOLVED_TEMPORAL_CLASS and blank values are forbidden)."
        )

    if canon_set == "PENDING_REVIEW":
        raise ValueError(
            f"[Conflict_Resolutions] {fld}: PENDING_REVIEW is forbidden under final decision_status '{st}'; "
            "use deferred_needs_further_evidence instead."
        )

    allowed_sets_for_status = CONFLICT_RESOLUTION_STATUS_ALLOWED_SETS[st]
    if canon_set not in allowed_sets_for_status:
        raise ValueError(
            f"[Conflict_Resolutions] {fld}: set_assignment '{canon_set}' is not permitted under "
            f"decision_status '{st}' (allowed: {sorted(allowed_sets_for_status)})."
        )

    allowed_sets_for_temporal = TEMPORAL_SET_COMPATIBILITY.get(t)
    if allowed_sets_for_temporal is None or canon_set not in allowed_sets_for_temporal:
        raise ValueError(
            f"[Conflict_Resolutions] {fld}: incompatible temporal_class='{t}' with set_assignment='{canon_set}'."
        )

    if canon_set == "TARGET":
        if fld != "CAUSE" or final_elig != "TARGET":
            raise ValueError(f"[Conflict_Resolutions] {fld}: TARGET is permitted only for field 'CAUSE' with eligibility 'TARGET'.")
    elif fld == "CAUSE":
        raise ValueError(f"[Conflict_Resolutions] CAUSE must have set_assignment='TARGET' (got '{canon_set}').")

    if st == "resolved_conditional_keep":
        if len(rat) < MIN_CONDITIONAL_RATIONALE_LEN or rat.lower() in INSUFFICIENT_RATIONALE_PLACEHOLDERS:
            raise ValueError(
                f"[Conflict_Resolutions] {fld}: resolved_conditional_keep requires a substantive rationale "
                f"(>= {MIN_CONDITIONAL_RATIONALE_LEN} chars, non-placeholder)."
            )

    return canon_set, final_elig


def is_human_review_pending(set_assignment: str, decision_status: str) -> bool:
    """Distinguish unresolved human review from administrative pending_final_lock."""
    assignment = str(set_assignment).strip()
    status = str(decision_status).strip()
    if assignment == "PENDING_REVIEW":
        return True
    if status == "pending_final_lock":
        return False
    if status in {"conditional_gate_reviewed_impl_constraints", "conditional_spatial_generalization"}:
        return False
    if status == "conditional_pending_gate_review":
        return True
    if status.startswith(("unresolved_", "pending_")):
        return True
    upper = status.upper()
    return any(token in upper for token in ("UNMAPPED", "CONFLICT", "DEFERRED", "REVIEW_NEEDED"))


# ==============================================================================
# HELPERS & VALIDATORS
# ==============================================================================
def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def normalize_cell(val: str) -> str:
    s = str(val).strip()
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        s = s[1:-1].strip()
    return s


def validate_exact_schema(df: pd.DataFrame, exact_cols: list[str], label: str):
    """Enforce exact column names AND exact column order."""
    actual = list(df.columns)
    if actual != exact_cols:
        missing = [c for c in exact_cols if c not in actual]
        extra = [c for c in actual if c not in exact_cols]
        raise KeyError(
            f"[{label}] EXACT_SCHEMA violation: expected order={exact_cols}, "
            f"actual={actual} (missing={missing}, extra={extra})."
        )


def validate_required_and_allowed_schema(
    df: pd.DataFrame,
    required_cols: set[str],
    allowed_cols: set[str],
    label: str,
    allowed_col_regex: str = "",
):
    """Enforce required columns present AND reject any unexpected column outside allowlist."""
    actual = set(df.columns)
    missing = sorted(required_cols - actual)
    if missing:
        raise KeyError(f"[{label}] REQUIRED_AND_ALLOWED_SCHEMA missing required columns: {missing}")
    rx = re.compile(allowed_col_regex) if allowed_col_regex else None
    unexpected = sorted(
        c for c in actual if c not in allowed_cols and not (rx and rx.match(c))
    )
    if unexpected:
        raise KeyError(f"[{label}] REQUIRED_AND_ALLOWED_SCHEMA unexpected columns (rejected): {unexpected}")


def validate_iso_calendar_date(date_str: str, context: str):
    if not ISO_DATE_RE.match(date_str):
        raise ValueError(f"{context}: date '{date_str}' must match YYYY-MM-DD.")
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError as ex:
        raise ValueError(f"{context}: invalid calendar date '{date_str}': {ex}") from ex


def normalize_set_vocab(raw_val: str, raw_elig: str, field: str, source_tag: str) -> tuple[str, str, str]:
    s = raw_val.strip()
    e = raw_elig.strip().upper()
    if not s:
        if e and e not in ALLOWED_ELIGIBILITY_VOCAB:
            raise ValueError(f"Invalid primary_model_eligibility '{e}' for '{field}' in '{source_tag}'")
        return "", e, ""
    key = s.lower()
    if key not in VOCAB_SYNONYM_MAP:
        raise ValueError(
            f"Unrecognized set_assignment '{s}' for field '{field}' in source '{source_tag}'. "
            "Add an approved controlled-vocabulary mapping before running."
        )
    canon_set, inferred_elig = VOCAB_SYNONYM_MAP[key]
    final_elig = e if e else inferred_elig
    if final_elig not in ALLOWED_ELIGIBILITY_VOCAB:
        raise ValueError(f"Invalid primary_model_eligibility '{final_elig}' for '{field}' in '{source_tag}'")
    allowed_for_set = COMPATIBLE_ELIGIBILITY_MAP[canon_set]
    if final_elig not in allowed_for_set:
        raise ValueError(
            f"Incompatible vocabulary pair for field '{field}' in '{source_tag}': "
            f"set_assignment='{canon_set}' incompatible with primary_model_eligibility='{final_elig}' "
            f"(allowed: {sorted(allowed_for_set)})."
        )
    note = f"original_label='{s}'" if canon_set.lower() != key else ""
    return canon_set, final_elig, note


def _source_dimensions(label: str, payload: bytes) -> tuple[int | None, int | None]:
    """Return source record count and unique field count where a field key exists."""
    try:
        if label == "RAW_PHMSA":
            text = payload.decode("cp1252")
            rows = list(csv.reader(io.StringIO(text), delimiter="\t", quoting=csv.QUOTE_NONE))
            if not rows:
                return 0, 0
            named = [x.strip() for x in rows[0] if x.strip()]
            return max(0, len(rows) - 1), len(set(named))
        frame = pd.read_csv(io.BytesIO(payload), dtype=str, keep_default_na=False)
        field_col = next((c for c in ("field", "field_name", "child") if c in frame.columns), None)
        unique_fields = (
            int(frame[field_col].astype(str).str.strip().replace("", pd.NA).dropna().nunique())
            if field_col else None
        )
        return int(len(frame)), unique_fields
    except Exception:
        return None, None


def validate_source_exists(src: Union[Path, tuple[Path, str]], label: str) -> dict:
    if isinstance(src, tuple):
        zpath, member = src
        if not zpath.exists():
            raise FileNotFoundError(f"[{label}] Missing ZIP archive: {zpath}")
        with zipfile.ZipFile(zpath, "r") as zf:
            if member not in zf.namelist():
                raise FileNotFoundError(f"[{label}] Member '{member}' not in {zpath}.")
            member_bytes = zf.read(member)
        rows_n, unique_fields_n = _source_dimensions(label, member_bytes)
        return {
            "source_tag": label,
            "container": str(zpath),
            "container_bytes": zpath.stat().st_size,
            "container_sha256": sha256_file(zpath),
            "member": member,
            "member_sha256": sha256_bytes(member_bytes),
            "member_bytes": len(member_bytes),
            "rows_n": rows_n,
            "unique_fields_n": unique_fields_n,
        }
    if not src.exists():
        raise FileNotFoundError(f"[{label}] Missing file: {src}")
    payload = src.read_bytes()
    rows_n, unique_fields_n = _source_dimensions(label, payload)
    return {
        "source_tag": label,
        "file": str(src),
        "file_sha256": sha256_bytes(payload),
        "file_bytes": len(payload),
        "rows_n": rows_n,
        "unique_fields_n": unique_fields_n,
    }


def read_csv_source(src: Union[Path, tuple[Path, str]]) -> pd.DataFrame:
    if isinstance(src, tuple):
        zpath, member = src
        with zipfile.ZipFile(zpath, "r") as zf:
            with zf.open(member) as f:
                return pd.read_csv(f, dtype=str, keep_default_na=False)
    return pd.read_csv(src, dtype=str, keep_default_na=False)


def load_raw_dataframes_strict(src: Union[Path, tuple[Path, str]]):
    if isinstance(src, tuple):
        zpath, member = src
        with zipfile.ZipFile(zpath, "r") as zf:
            raw_bytes = zf.read(member)
    else:
        raw_bytes = src.read_bytes()
    txt_sha256 = sha256_bytes(raw_bytes)
    text = raw_bytes.decode("cp1252")
    reader = csv.reader(io.StringIO(text), delimiter="\t", quoting=csv.QUOTE_NONE)
    rows = list(reader)
    if not rows:
        raise ValueError("Raw TSV file is empty.")
    header = rows[0]
    expected_len = len(header)
    trailing_empty = [i for i, col in enumerate(header) if col.strip() == ""]
    named_idx = [i for i, col in enumerate(header) if col.strip() != ""]
    named_cols = [header[i].strip() for i in named_idx]

    row_len_anomalies = []
    for record_number, r in enumerate(rows[1:], start=2):
        if len(r) != expected_len:
            row_len_anomalies.append({
                "record_number": record_number,
                "expected_positions": expected_len,
                "observed_positions": len(r),
                "diff": len(r) - expected_len,
            })

    if row_len_anomalies:
        return None, None, header, named_cols, trailing_empty, row_len_anomalies, txt_sha256

    raw_records = [[r[i] for i in named_idx] for r in rows[1:]]
    norm_records = [[normalize_cell(r[i]) for i in named_idx] for r in rows[1:]]
    df_raw_unmodified = pd.DataFrame(raw_records, columns=named_cols, dtype=str)
    df_norm = pd.DataFrame(norm_records, columns=named_cols, dtype=str)
    return df_raw_unmodified, df_norm, header, named_cols, trailing_empty, row_len_anomalies, txt_sha256


def tarjan_scc(nodes: set[str], adj: dict[str, list[str]]) -> list[list[str]]:
    index = 0
    indices: dict[str, int] = {}
    lowlink: dict[str, int] = {}
    stack: list[str] = []
    on_stack: set[str] = set()
    sccs: list[list[str]] = []

    def strongconnect(v: str):
        nonlocal index
        indices[v] = index
        lowlink[v] = index
        index += 1
        stack.append(v)
        on_stack.add(v)
        for w in adj.get(v, []):
            if w not in indices:
                strongconnect(w)
                lowlink[v] = min(lowlink[v], lowlink[w])
            elif w in on_stack:
                lowlink[v] = min(lowlink[v], indices[w])
        if lowlink[v] == indices[v]:
            comp = []
            while True:
                w = stack.pop()
                on_stack.remove(w)
                comp.append(w)
                if w == v:
                    break
            sccs.append(comp)

    for v in sorted(nodes):
        if v not in indices:
            strongconnect(v)
    return sccs


def extract_true_cycles(nodes: set[str], adj: dict[str, list[str]], edges_df: pd.DataFrame):
    sccs = tarjan_scc(nodes, adj)
    cyclic_sccs = []
    self_loops = []
    for comp in sccs:
        if len(comp) > 1:
            cyclic_sccs.append(sorted(comp))
        elif len(comp) == 1 and comp[0] in adj.get(comp[0], []):
            cyclic_sccs.append(comp)
            self_loops.append(comp[0])
    node_to_scc = {n: idx for idx, comp in enumerate(cyclic_sccs) for n in comp}
    cycle_nodes = sorted(node_to_scc.keys())
    cycle_edges = edges_df[
        edges_df.apply(
            lambda r: r["parent"] in node_to_scc
            and r["child"] in node_to_scc
            and node_to_scc[r["parent"]] == node_to_scc[r["child"]],
            axis=1,
        )
    ].copy()
    return cyclic_sccs, self_loops, cycle_nodes, cycle_edges


def validate_conflict_resolution_dataframe(
    res_df: pd.DataFrame, raw_set: set[str], conflict_id_map: dict[str, str]
) -> tuple[dict[str, dict], set[str], set[str]]:
    """
    EXACT_SCHEMA validation for conflict resolutions.
    Returns (all_resolutions, final_resolved_fields, deferred_fields).
    """
    validate_exact_schema(res_df, EXACT_CONFLICT_RESOLUTION_SCHEMA, "Conflict_Resolutions")
    res_df = res_df.copy()
    for c in res_df.columns:
        res_df[c] = res_df[c].astype(str).str.strip()

    dup_fields = res_df[res_df["field"].duplicated()]["field"].tolist()
    if dup_fields:
        raise ValueError(f"Duplicate fields in conflict resolution file: {dup_fields}")
    invalid_fields = sorted(set(res_df["field"]) - raw_set)
    if invalid_fields:
        raise ValueError(f"Non-raw fields in conflict resolution file: {invalid_fields}")
    non_conflicted = sorted(set(res_df["field"]) - set(conflict_id_map.keys()))
    if non_conflicted:
        raise ValueError(f"Non-conflicted fields in conflict resolution file (rejected): {non_conflicted}")

    all_res, final_fields, deferred_fields = {}, set(), set()
    for idx, r in res_df.iterrows():
        fld = r["field"]
        for req_c in EXACT_CONFLICT_RESOLUTION_SCHEMA:
            if not r[req_c]:
                raise ValueError(f"Row {idx} (field='{fld}'): required column '{req_c}' is empty.")
        if r["conflict_reference"] != conflict_id_map[fld]:
            raise ValueError(
                f"Row {idx} (field='{fld}'): conflict_reference '{r['conflict_reference']}' "
                f"!= expected '{conflict_id_map[fld]}'."
            )
        validate_iso_calendar_date(r["resolution_date"], f"Conflict_Resolutions row {idx} ({fld})")
        status = r["decision_status"]
        canon_set, final_elig = validate_conflict_resolution_triple(
            field=fld,
            temporal_class=r["temporal_class"],
            set_assignment=r["set_assignment"],
            primary_model_eligibility=r["primary_model_eligibility"],
            decision_status=status,
            rationale=r["rationale"],
        )

        d = r.to_dict()
        d["set_assignment"] = canon_set
        d["primary_model_eligibility"] = final_elig
        all_res[fld] = d
        if status in FINAL_RESOLUTION_STATUSES:
            final_fields.add(fld)
        else:
            deferred_fields.add(fld)
    return all_res, final_fields, deferred_fields


def validate_gate_anomaly_resolutions(
    anom_res_df: pd.DataFrame, observed_anomalies_df: pd.DataFrame
) -> tuple[set[tuple[str, str, str]], set[tuple[str, str, str]]]:
    """
    EXACT_SCHEMA validation for record-level gate anomaly resolutions (raw-preserving).
    Returns (final_resolved_keys, deferred_keys) where key = (report_number, parent, child).
    """
    validate_exact_schema(anom_res_df, EXACT_GATE_ANOMALY_RESOLUTION_SCHEMA, "Gate_Anomaly_Resolutions")
    if len(anom_res_df) == 0:
        return set(), set()

    df = anom_res_df.copy()
    for c in df.columns:
        df[c] = df[c].astype(str).str.strip()

    observed_keys = set()
    if len(observed_anomalies_df) > 0:
        for _, r in observed_anomalies_df.iterrows():
            observed_keys.add((str(r["report_number"]).strip(), str(r["parent"]).strip(), str(r["child"]).strip()))

    seen_keys = set()
    final_keys, deferred_keys = set(), set()
    for idx, r in df.iterrows():
        key = (r["report_number"], r["parent"], r["child"])
        if key in seen_keys:
            raise ValueError(f"Duplicate gate anomaly resolution key at row {idx}: {key}")
        seen_keys.add(key)
        for req_c in [
            "report_number", "parent", "child", "anomaly_type", "resolution_decision",
            "evidence_basis", "human_review_status", "uncertainty_or_limitation",
            "reviewer", "resolution_date",
        ]:
            if not r[req_c]:
                raise ValueError(f"Gate_Anomaly_Resolutions row {idx} {key}: required column '{req_c}' is empty.")
        validate_iso_calendar_date(r["resolution_date"], f"Gate_Anomaly_Resolutions row {idx} {key}")
        hstat = r["human_review_status"]
        if hstat not in ALLOWED_ANOMALY_REVIEW_STATUSES:
            raise ValueError(f"Gate_Anomaly_Resolutions row {idx} {key}: invalid human_review_status '{hstat}'.")
        if key not in observed_keys:
            raise ValueError(f"Gate_Anomaly_Resolutions row {idx}: key {key} does not match any observed record anomaly.")
        if hstat in FINAL_ANOMALY_REVIEW_STATUSES:
            final_keys.add(key)
        else:
            deferred_keys.add(key)
    return final_keys, deferred_keys


def validate_numeric_anomaly_resolutions(
    num_res_df: pd.DataFrame,
    observed_num_keys: set[tuple[str, str, str]],
) -> tuple[set[tuple[str, str, str]], set[tuple[str, str, str]]]:
    """
    EXACT_SCHEMA validation for Part F numeric anomaly resolutions (raw-preserving).
    Rejects unmatched keys even when observed_num_keys is empty, enforces decision/status compatibility.
    """
    validate_exact_schema(num_res_df, EXACT_NUMERIC_ANOMALY_RESOLUTION_SCHEMA, "Numeric_Anomaly_Resolutions")
    if len(num_res_df) == 0:
        return set(), set()

    df = num_res_df.copy()
    for c in df.columns:
        df[c] = df[c].astype(str).str.strip()

    seen_keys = set()
    final_keys, deferred_keys = set(), set()
    for idx, r in df.iterrows():
        key = (r["report_number"], r["rule_group"], r["anomaly_type"])
        if key in seen_keys:
            raise ValueError(f"Duplicate numeric anomaly resolution key at row {idx}: {key}")
        seen_keys.add(key)

        for req_c in [
            "report_number", "rule_group", "anomaly_type", "resolution_decision",
            "evidence_basis", "human_review_status", "uncertainty_or_limitation",
            "reviewer", "resolution_date",
        ]:
            if not r[req_c]:
                raise ValueError(f"Numeric_Anomaly_Resolutions row {idx} {key}: required column '{req_c}' is empty.")

        validate_iso_calendar_date(r["resolution_date"], f"Numeric_Anomaly_Resolutions row {idx} {key}")

        hstat = r["human_review_status"]
        if hstat not in ALLOWED_NUMERIC_REVIEW_STATUSES:
            raise ValueError(f"Numeric_Anomaly_Resolutions row {idx} {key}: invalid human_review_status '{hstat}'.")

        dec = r["resolution_decision"]
        allowed_decs = COMPATIBLE_NUMERIC_DECISION_MAP[hstat]
        if dec not in allowed_decs:
            raise ValueError(
                f"Numeric_Anomaly_Resolutions row {idx} {key}: resolution_decision '{dec}' "
                f"is incompatible with human_review_status '{hstat}' (allowed: {sorted(allowed_decs)})."
            )

        if key not in observed_num_keys:
            raise ValueError(
                f"Numeric_Anomaly_Resolutions row {idx}: key {key} does not match any observed numeric anomaly."
            )

        if hstat in FINAL_NUMERIC_REVIEW_STATUSES:
            final_keys.add(key)
        else:
            deferred_keys.add(key)
    return final_keys, deferred_keys


def run_part_f_numeric_validation(df_raw_unmod: pd.DataFrame, df_norm: pd.DataFrame) -> list[dict]:
    """
    Independent record-level numeric validation layer for Part F drug/alcohol counts:
      - tested >= 0, failed >= 0, failed <= tested
      - zero ('0') kept strictly distinct from blank ('')
    """
    pairs = [
        ("EMPLOYEE_DRUG_TEST_IND", "NUM_EMPLOYEES_TESTED", "NUM_EMPLOYEES_FAILED"),
        ("CONTRACTOR_DRUG_TEST_IND", "NUM_CONTRACTORS_TESTED", "NUM_CONTRACTORS_FAILED"),
    ]
    anomalies = []
    for ind_col, tested_col, failed_col in pairs:
        if not {ind_col, tested_col, failed_col}.issubset(df_norm.columns):
            continue
        for idx in df_norm.index:
            t_raw = df_norm.at[idx, tested_col].strip()
            f_raw = df_norm.at[idx, failed_col].strip()
            rep = df_norm.at[idx, "REPORT_NUMBER"] if "REPORT_NUMBER" in df_norm.columns else ""
            yr = df_norm.at[idx, "IYEAR"] if "IYEAR" in df_norm.columns else ""

            t_val, f_val = None, None
            if t_raw != "":
                try:
                    t_val = float(t_raw)
                except ValueError:
                    anomalies.append({
                        "rule_group": f"{tested_col}/{failed_col}", "report_number": rep, "incident_year": yr,
                        "anomaly_type": "NON_NUMERIC_TESTED", "tested_raw": df_raw_unmod.at[idx, tested_col],
                        "failed_raw": df_raw_unmod.at[idx, failed_col],
                    })
            if f_raw != "":
                try:
                    f_val = float(f_raw)
                except ValueError:
                    anomalies.append({
                        "rule_group": f"{tested_col}/{failed_col}", "report_number": rep, "incident_year": yr,
                        "anomaly_type": "NON_NUMERIC_FAILED", "tested_raw": df_raw_unmod.at[idx, tested_col],
                        "failed_raw": df_raw_unmod.at[idx, failed_col],
                    })
            if t_val is not None and t_val < 0:
                anomalies.append({
                    "rule_group": f"{tested_col}/{failed_col}", "report_number": rep, "incident_year": yr,
                    "anomaly_type": "NEGATIVE_TESTED", "tested_raw": df_raw_unmod.at[idx, tested_col],
                    "failed_raw": df_raw_unmod.at[idx, failed_col],
                })
            if f_val is not None and f_val < 0:
                anomalies.append({
                    "rule_group": f"{tested_col}/{failed_col}", "report_number": rep, "incident_year": yr,
                    "anomaly_type": "NEGATIVE_FAILED", "tested_raw": df_raw_unmod.at[idx, tested_col],
                    "failed_raw": df_raw_unmod.at[idx, failed_col],
                })
            if t_val is not None and f_val is not None and f_val > t_val:
                anomalies.append({
                    "rule_group": f"{tested_col}/{failed_col}", "report_number": rep, "incident_year": yr,
                    "anomaly_type": "FAILED_EXCEEDS_TESTED", "tested_raw": df_raw_unmod.at[idx, tested_col],
                    "failed_raw": df_raw_unmod.at[idx, failed_col],
                })
            if (t_raw == "") != (f_raw == ""):
                anomalies.append({
                    "rule_group": f"{tested_col}/{failed_col}", "report_number": rep, "incident_year": yr,
                    "anomaly_type": "ONE_BLANK_ONE_POPULATED", "tested_raw": df_raw_unmod.at[idx, tested_col],
                    "failed_raw": df_raw_unmod.at[idx, failed_col],
                })
    return anomalies


def validate_dag_semantics(dag_all: pd.DataFrame, raw_set: set[str], df_norm: pd.DataFrame) -> list[str]:
    """Validate DAG nodes, operators, canonical_gate_rule match, edge_approval_status, and expected-value domain."""
    errors = []
    empty_nodes = dag_all[dag_all["parent"].eq("") | dag_all["child"].eq("")]
    if len(empty_nodes) > 0:
        errors.append(f"DAG contains {len(empty_nodes)} row(s) with empty parent or child.")

    bad_status = dag_all[~dag_all["edge_approval_status"].isin(ALLOWED_EDGE_APPROVAL_STATUSES)]
    if len(bad_status) > 0:
        errors.append(f"DAG contains {len(bad_status)} row(s) with invalid edge_approval_status.")

    unknown_rel = dag_all[~dag_all["relation_type_norm"].isin(["hard_gate", "semantic_reference"])]
    if len(unknown_rel) > 0:
        errors.append(f"DAG contains {len(unknown_rel)} row(s) with unknown relation_type.")

    missing_nodes = sorted((set(dag_all["parent"]) | set(dag_all["child"])) - raw_set - {""})
    if missing_nodes:
        errors.append(f"DAG references non-raw nodes: {missing_nodes}")

    dup_edges = dag_all[dag_all.duplicated(subset=["parent", "child", "relation_type_norm"], keep=False)]
    if len(dup_edges) > 0:
        errors.append(f"Duplicate DAG edges detected: {len(dup_edges)} rows.")

    for idx, r in dag_all.iterrows():
        op = r["gate_operator_norm"]
        rt = r["relation_type_norm"]
        ev = r["gate_expected_values"]
        if op not in OPERATOR_REGISTRY:
            errors.append(f"DAG row {idx} ({r['parent']}->{r['child']}): unregistered gate_operator '{op}'.")
            continue
        spec = OPERATOR_REGISTRY[op]
        if rt not in spec["valid_relation_types"]:
            errors.append(f"DAG row {idx} ({r['parent']}->{r['child']}): operator '{op}' invalid for relation_type '{rt}'.")
        if spec["requires_expected_values"] and not ev:
            errors.append(f"DAG row {idx} ({r['parent']}->{r['child']}): operator '{op}' requires non-empty gate_expected_values.")
        if (not spec["requires_expected_values"]) and ev:
            errors.append(f"DAG row {idx} ({r['parent']}->{r['child']}): operator '{op}' must have empty gate_expected_values.")
        # Canonical gate_rule exact match
        expected_canon = canonical_gate_rule(r["parent"], r["child"], op, ev)
        if r["gate_rule"] != expected_canon:
            errors.append(
                f"DAG row {idx} ({r['parent']}->{r['child']}): gate_rule mismatch. "
                f"Expected canonical='{expected_canon}', found='{r['gate_rule']}'."
            )
    return errors


def classify_ancestor_risk(anc_set: str, anc_temp: str) -> str:
    t = anc_temp.lower()
    if anc_set in {"TARGET", "SET_C_POST_EVENT"} or any(k in t for k in ["post-event", "at-event", "field_observed", "discovery"]):
        return "HIGH_LEAKAGE_RISK"
    if anc_set in {"EXCLUDE_ERA_SHIFT", "EXCLUDE_ERA_PROXY", "EXCLUDE_FROM_PRIMARY_A_B"}:
        return "ERA_OR_EXCLUSION_REVIEW"
    return "STRUCTURAL_SCOPE_REVIEW"


def main():
    global OUT_DIR
    OUT_DIR, _ = io_guard.create_output_directory(OUT_DIR, repository_root=Path(__file__).resolve().parents[1])

    # ==========================================================================
    # STAGE 1: Source Validation
    # ==========================================================================
    manifest_inputs = [validate_source_exists(RAW_SOURCE, "RAW_PHMSA")]
    for s in AUDIT_SOURCES:
        manifest_inputs.append(validate_source_exists(s["source"], s["source_tag"]))
    for i, d_src in enumerate(DAG_SOURCES, 1):
        manifest_inputs.append(validate_source_exists(d_src, f"DAG_{i}"))

    # ==========================================================================
    # STAGE 2: Strict Raw Structure Audit & Dual-Contract Schema Validation
    # ==========================================================================
    df_raw_unmod, df_norm, raw_header, named_cols, trailing_empty, row_len_anomalies, txt_sha256 = load_raw_dataframes_strict(RAW_SOURCE)
    _write_csv_output(pd.DataFrame(row_len_anomalies), OUT_DIR / "layer1_raw_row_length_anomalies.csv", index=False)

    if row_len_anomalies:
        abort_report = {
            "run_id": RUN_ID,
            "execution_status": "RAW_STRUCTURE_INVALID",
            "lock_stage_status": "TECHNICAL_VALIDATION_FAILED",
            "status": "RAW_STRUCTURE_INVALID",
            "raw_txt_sha256": txt_sha256,
            "raw_total_positions": len(raw_header),
            "raw_row_length_anomalies_n": len(row_len_anomalies),
            "technical_validation_passed": False,
            "human_review_complete": False,
            "ready_for_layer1_lock": False,
        }
        _write_json_output(abort_report, OUT_DIR / "layer1_merge_abort_report.json")
        raise RuntimeError(f"RAW_STRUCTURE_INVALID: {len(row_len_anomalies)} row-length anomalies logged in {OUT_DIR}.")

    dup_raw = pd.Series(named_cols)[pd.Series(named_cols).duplicated()].tolist()
    if len(named_cols) != 621 or dup_raw:
        raise ValueError(f"Raw schema error: named={len(named_cols)}, duplicates={dup_raw}")
    raw_set = set(named_cols)

    loaded_records = []
    for s in AUDIT_SOURCES:
        df_s = read_csv_source(s["source"]).rename(columns=s.get("col_map", {}))
        dup_mapped = df_s.columns[df_s.columns.duplicated()].tolist()
        if dup_mapped:
            raise ValueError(f"[{s['source_tag']}] Duplicate columns after col_map rename: {dup_mapped}")
        validate_required_and_allowed_schema(
            df_s,
            s["required_cols"],
            s["allowed_cols"],
            s["source_tag"],
            s.get("allowed_col_regex", ""),
        )
        if "keep_only_cols" in s:
            df_s = df_s[s["keep_only_cols"]].copy()
        validate_source_temporal_contract(df_s, s["source_tag"])
        df_s["field"] = df_s["field"].str.strip()
        if "form_part" in df_s.columns:
            df_s["form_part"] = df_s["form_part"].str.strip().replace(
                {"A": "Part A", "B": "Part B", "C": "Part C", "D": "Part D", "E": "Part E", "F": "Part F"}
            )
        for c in TARGET_COLS:
            if c not in df_s.columns:
                df_s[c] = ""
        canon_sets, canon_eligs, extra_notes = [], [], []
        for _, r in df_s.iterrows():
            c_set, c_elig, note = normalize_set_vocab(
                r["set_assignment"], r["primary_model_eligibility"], r["field"], s["source_tag"]
            )
            canon_sets.append(c_set)
            canon_eligs.append(c_elig)
            extra_notes.append(note)
        df_s["set_assignment"] = canon_sets
        df_s["primary_model_eligibility"] = canon_eligs
        df_s["rationale_notes"] = [
            f"{rn}; {en}".strip("; ") if en else rn
            for rn, en in zip(df_s["rationale_notes"].str.strip(), extra_notes)
        ]
        df_s["source_file"] = s["source_tag"]
        if s["source_tag"] in SOURCE_TEMPORAL_VOCAB:
            df_s["temporal_class_source"] = s["source_tag"]
            for _, vr in df_s.iterrows():
                validate_decision_triple(
                    s["source_tag"],
                    vr["field"],
                    vr["temporal_class"],
                    vr["set_assignment"],
                    vr["decision_status"],
                    vr["rationale_notes"],
                    vr.get("evidence_basis", ""),
                )
        else:
            df_s["temporal_class_source"] = ""
        loaded_records.append(df_s[TARGET_COLS + ["source_file"]])

    policy_df = pd.DataFrame(POLICY_RULES_SOURCE)
    missing_policy = set(policy_df["field"]) - raw_set
    if missing_policy:
        raise ValueError(f"POLICY_RULES_SOURCE references non-existent raw fields: {missing_policy}")
    for c in TARGET_COLS:
        if c not in policy_df.columns:
            policy_df[c] = ""
    for _, r in policy_df.iterrows():
        normalize_set_vocab(r["set_assignment"], r["primary_model_eligibility"], r["field"], "Audit_Policy_Rules")
    policy_df["source_file"] = "Audit_Policy_Rules"
    policy_df["temporal_class_source"] = "Audit_Policy_Rules"
    validate_source_temporal_contract(policy_df, "Audit_Policy_Rules")
    for _, vr in policy_df.iterrows():
        validate_decision_triple(
            "Audit_Policy_Rules",
            vr["field"],
            vr["temporal_class"],
            vr["set_assignment"],
            vr["decision_status"],
            vr["rationale_notes"],
            vr.get("evidence_basis", ""),
        )
    loaded_records.append(policy_df[TARGET_COLS + ["source_file"]])

    all_audits = pd.concat(loaded_records, ignore_index=True)
    audit_fields_set = set(all_audits["field"])
    audit_not_in_raw = sorted(audit_fields_set - raw_set)
    raw_not_in_audit = sorted(raw_set - audit_fields_set)
    _write_csv_output(pd.DataFrame({"field": audit_not_in_raw}), OUT_DIR / "layer1_audit_fields_not_in_raw.csv", index=False)
    _write_csv_output(pd.DataFrame({"field": raw_not_in_audit}), OUT_DIR / "layer1_raw_fields_not_in_audit.csv", index=False)

    # ==========================================================================
    # STAGE 3: Conflict Detection
    # ==========================================================================
    valid_audits = all_audits[all_audits["field"].isin(raw_set)].copy()
    conflict_rows, metadata_diff_rows = [], []
    conflicted_fields: set[str] = set()
    conflict_id_map: dict[str, str] = {}

    for field, grp in valid_audits.groupby("field"):
        if len(grp) <= 1:
            continue
        dec_diffs = [c for c in TRUE_DECISION_COLS if len({v for v in grp[c].str.strip() if v != ""}) > 1]
        meta_diffs = [c for c in METADATA_DIFF_COLS if len({v for v in grp[c].str.strip() if v != ""}) > 1]
        if dec_diffs:
            conflicted_fields.add(field)
            cid = f"CONF_{field}"
            conflict_id_map[field] = cid
            for _, r in grp.iterrows():
                conflict_rows.append({
                    "conflict_reference": cid, "field": field, "source_file": r["source_file"],
                    "conflicting_decision_columns": "|".join(dec_diffs),
                    "set_assignment": r["set_assignment"],
                    "primary_model_eligibility": r["primary_model_eligibility"],
                    "temporal_class": r["temporal_class"],
                    "evidence_basis": r["evidence_basis"], "rationale_notes": r["rationale_notes"],
                    "resolution_status": "UNRESOLVED",
                })
        if meta_diffs:
            for _, r in grp.iterrows():
                metadata_diff_rows.append({
                    "field": field, "source_file": r["source_file"],
                    "differing_metadata_columns": "|".join(meta_diffs),
                    "form_part": r["form_part"], "era_shift_flag": r["era_shift_flag"],
                    "decision_status": r["decision_status"],
                })

    _write_csv_output(pd.DataFrame(conflict_rows), OUT_DIR / "layer1_source_conflicts.csv", index=False)
    _write_csv_output(pd.DataFrame(metadata_diff_rows), OUT_DIR / "layer1_metadata_differences.csv", index=False)

    # ==========================================================================
    # STAGE 4: Conflict Resolution Validation & Matrix Consolidation
    # ==========================================================================
    resolution_file_present = CONFLICT_RESOLUTIONS_CSV.exists()
    resolutions, final_resolved_fields, deferred_conflict_fields = {}, set(), set()
    if resolution_file_present:
        manifest_inputs.append(validate_source_exists(CONFLICT_RESOLUTIONS_CSV, "Conflict_Resolutions"))
        res_df = pd.read_csv(CONFLICT_RESOLUTIONS_CSV, dtype=str, keep_default_na=False)
        resolutions, final_resolved_fields, deferred_conflict_fields = validate_conflict_resolution_dataframe(
            res_df, raw_set, conflict_id_map
        )

    # Deferred conflicts remain unresolved!
    unresolved_conflicted_fields = sorted(conflicted_fields - final_resolved_fields)

    dag_frames = []
    for i, d_src in enumerate(DAG_SOURCES, 1):
        d = read_csv_source(d_src)
        validate_exact_schema(d, EXACT_DAG_SCHEMA, f"DAG_{i}")
        dag_frames.append(d)
    dag_all = pd.concat(dag_frames, ignore_index=True)
    for c in EXACT_DAG_SCHEMA:
        dag_all[c] = dag_all[c].str.strip()
    dag_all["relation_type_norm"] = dag_all["relation_type"].str.lower()
    dag_all["gate_operator_norm"] = dag_all["gate_operator"].str.lower()

    dag_parent_active, dag_gate_active = defaultdict(list), defaultdict(list)
    dag_parent_all, dag_gate_all = defaultdict(list), defaultdict(list)
    for _, r in dag_all.iterrows():
        dag_parent_all[r["child"]].append(f"{r['parent']} ({r['relation_type_norm']}|{r['edge_approval_status']})")
        dag_gate_all[r["child"]].append(f"{r['parent']}: {r['gate_rule']} [{r['edge_approval_status']}]")
        if r["edge_approval_status"] == "APPROVED_ACTIVE":
            dag_parent_active[r["child"]].append(f"{r['parent']} ({r['relation_type_norm']})")
            dag_gate_active[r["child"]].append(f"{r['parent']}: {r['gate_rule']}")

    consolidated_rows = []
    for col in named_cols:
        grp = valid_audits[valid_audits["field"] == col]
        eb_orig = [f"[{r['source_file']}] {r['evidence_basis'].strip()}" for _, r in grp.iterrows() if r["evidence_basis"].strip()]
        rn_orig = [f"[{r['source_file']}] {r['rationale_notes'].strip()}" for _, r in grp.iterrows() if r["rationale_notes"].strip()]

        if len(grp) == 0:
            row = {c: "" for c in TARGET_COLS}
            row["field"] = col
            row["decision_status"] = "UNMAPPED_NEEDS_AUDIT"
        elif col in conflicted_fields and col not in resolutions:
            row = {c: "" for c in TARGET_COLS}
            row["field"] = col
            row["set_assignment"] = "CONFLICT_PENDING"
            row["primary_model_eligibility"] = "EXCLUDED"
            row["decision_status"] = "UNRESOLVED_NO_DECISION"
            row["evidence_basis"] = " | ".join(dict.fromkeys(eb_orig))
            row["rationale_notes"] = " | ".join(dict.fromkeys(rn_orig))
        elif col in deferred_conflict_fields:
            rr = resolutions[col]
            row = {c: "" for c in TARGET_COLS}
            row["field"] = col
            # Never copy set_assignment or primary_model_eligibility from deferred resolution
            row["set_assignment"] = "CONFLICT_DEFERRED"
            row["primary_model_eligibility"] = "EXCLUDED"
            row["temporal_class"] = rr["temporal_class"]
            row["decision_status"] = "DEFERRED_NEEDS_FURTHER_EVIDENCE"
            rn_all = rn_orig + [f"[Deferred:{rr['conflict_reference']}|{rr['reviewer']}@{rr['resolution_date']}] {rr['rationale']}"]
            row["evidence_basis"] = " | ".join(dict.fromkeys(eb_orig))
            row["rationale_notes"] = " | ".join(dict.fromkeys(rn_all))
        elif col in final_resolved_fields:
            rr = resolutions[col]
            row = {c: "" for c in TARGET_COLS}
            row["field"] = col
            for c in ALL_CONSOLIDATION_COLS:
                if rr.get(c, "").strip():
                    row[c] = rr[c].strip()
                else:
                    vals = [v for v in grp[c].str.strip().unique() if v != ""]
                    row[c] = vals[0] if len(vals) == 1 else "METADATA_REVIEW_NEEDED"
            rn_all = rn_orig + [f"[Resolved:{rr['conflict_reference']}|{rr['reviewer']}@{rr['resolution_date']}] {rr['rationale']}"]
            row["evidence_basis"] = " | ".join(dict.fromkeys(eb_orig))
            row["rationale_notes"] = " | ".join(dict.fromkeys(rn_all))
        else:
            row = {"field": col}
            for c in TRUE_DECISION_COLS:
                vals = [v for v in grp[c].str.strip().unique() if v != ""]
                row[c] = vals[0] if vals else ""
            for c in METADATA_DIFF_COLS:
                vals = [v for v in grp[c].str.strip().unique() if v != ""]
                row[c] = vals[0] if len(vals) == 1 else (" | ".join(vals) if vals else "")
            row["evidence_basis"] = " | ".join(dict.fromkeys(eb_orig))
            row["rationale_notes"] = " | ".join(dict.fromkeys(rn_orig))

        if col in final_resolved_fields or col in deferred_conflict_fields:
            row["temporal_class_source"] = "Conflict_Resolutions"
        elif len(grp) and "temporal_class" in grp.columns:
            row["temporal_class_source"] = "|".join(
                sorted({str(x).strip() for x in grp.loc[grp["temporal_class"].astype(str).str.strip().ne(""), "source_file"]})
            )
        else:
            row["temporal_class_source"] = ""
        row["dependency_parent_active"] = " ; ".join(dict.fromkeys(dag_parent_active.get(col, [])))
        row["structural_gate_active"] = " ; ".join(dict.fromkeys(dag_gate_active.get(col, [])))
        row["dependency_parent_all"] = " ; ".join(dict.fromkeys(dag_parent_all.get(col, [])))
        row["structural_gate_all"] = " ; ".join(dict.fromkeys(dag_gate_all.get(col, [])))
        consolidated_rows.append(row)

    unified = pd.DataFrame(consolidated_rows)[TARGET_COLS]
    if len(unified) != 621 or unified["field"].nunique() != 621:
        raise ValueError(f"Unified matrix must contain 621 unique fields; got rows={len(unified)}, unique={unified['field'].nunique()}.")
    if unified["temporal_class"].astype(str).str.strip().eq("").any():
        missing_t = unified.loc[unified["temporal_class"].astype(str).str.strip().eq(""), "field"].tolist()
        raise ValueError(f"Unified matrix contains blank temporal_class after source-scoped reconciliation: {missing_t}")
    _write_csv_output(unified, OUT_DIR / "layer1_unified_feature_matrix_621.csv", index=False)

    # ==========================================================================
    # STAGE 5: DAG Validation, Active Gate Engine & Independent Numeric Layer
    # ==========================================================================
    blocking_errors = validate_dag_semantics(dag_all, raw_set, df_norm)

    candidate_edges = dag_all[dag_all["edge_approval_status"] == "CANDIDATE_UNVERIFIED"].copy()
    _write_csv_output(candidate_edges, OUT_DIR / "layer1_dag_candidate_edges.csv", index=False)

    active_dag = dag_all[dag_all["edge_approval_status"] == "APPROVED_ACTIVE"].copy()
    hard_edges = active_dag[active_dag["relation_type_norm"] == "hard_gate"].copy()
    semantic_edges = active_dag[active_dag["relation_type_norm"] == "semantic_reference"].copy()
    _write_csv_output(semantic_edges, OUT_DIR / "layer1_dag_semantic_references.csv", index=False)

    adj = defaultdict(list)
    parents_map = defaultdict(set)
    hard_nodes = set(hard_edges["parent"]) | set(hard_edges["child"])
    for _, r in hard_edges.iterrows():
        adj[r["parent"]].append(r["child"])
        parents_map[r["child"]].add(r["parent"])
    cyclic_sccs, self_loops, cycle_nodes, cycle_edges = extract_true_cycles(hard_nodes, adj, hard_edges)
    has_cycle = len(cyclic_sccs) > 0
    _write_csv_output(cycle_edges, OUT_DIR / "layer1_dag_cycle_edges.csv", index=False)
    if has_cycle:
        blocking_errors.append(f"Cycle detected in active hard_gate DAG (SCCs={cyclic_sccs}, self_loops={self_loops})")

    # Set A dependency review (active hard_gate only)
    dep_review_rows = []
    dep_check_status = "SKIPPED_DUE_TO_CYCLE" if has_cycle else "EXECUTED"
    if not has_cycle:
        set_lookup = dict(zip(unified["field"], unified["set_assignment"].str.strip()))
        temp_lookup = dict(zip(unified["field"], unified["temporal_class"].str.strip()))
        for node in sorted(hard_nodes):
            node_set = set_lookup.get(node, "")
            if not node_set.startswith("SET_A"):
                continue
            seen_anc = set()
            stack = list(parents_map[node])
            while stack:
                anc = stack.pop()
                if anc in seen_anc:
                    continue
                seen_anc.add(anc)
                anc_set = set_lookup.get(anc, "")
                anc_temp = temp_lookup.get(anc, "")
                if not anc_set.startswith("SET_A"):
                    dep_review_rows.append({
                        "child": node, "child_set": node_set, "ancestor": anc,
                        "ancestor_set": anc_set, "ancestor_temporal_class": anc_temp,
                        "is_direct_parent": anc in parents_map[node],
                        "risk_tier": classify_ancestor_risk(anc_set, anc_temp),
                    })
                stack.extend(parents_map[anc])
    dep_review_df = pd.DataFrame(dep_review_rows)
    _write_csv_output(dep_review_df, OUT_DIR / "layer1_dag_setA_dependency_review.csv", index=False)
    high_leakage_risk_n = int((dep_review_df["risk_tier"] == "HIGH_LEAKAGE_RISK").sum()) if len(dep_review_df) else 0

    # Active hard_gate record-level execution using Operator Registry
    record_anomalies = []
    eligible_blank_summary = []
    for _, gr in hard_edges.iterrows():
        op = gr["gate_operator_norm"]
        if op not in OPERATOR_REGISTRY:
            blocking_errors.append(
                f"Unregistered operator '{op}' reached active hard_gate execution ({gr['parent']}->{gr['child']})."
            )
            continue
        p_col, c_col = gr["parent"], gr["child"]
        if p_col not in df_norm.columns or c_col not in df_norm.columns:
            blocking_errors.append(f"Active hard_gate references missing raw column: {p_col}->{c_col}.")
            continue
        expected_vals = {v.strip().upper() for v in gr["gate_expected_values"].split("|") if v.strip()}
        eval_fn = OPERATOR_REGISTRY[op]["eval_parent_eligible"]
        p_eligible = eval_fn(df_norm[p_col], expected_vals)
        c_populated = df_norm[c_col].str.strip() != ""

        bad_mask = c_populated & (~p_eligible)
        for idx in df_norm.index[bad_mask]:
            record_anomalies.append({
                "parent": p_col, "child": c_col, "gate_operator": op,
                "expected_parent_value": gr["gate_expected_values"],
                "observed_parent_raw": df_raw_unmod.at[idx, p_col],
                "observed_parent_normalized": df_norm.at[idx, p_col],
                "observed_child_raw": df_raw_unmod.at[idx, c_col],
                "observed_child_normalized": df_norm.at[idx, c_col],
                "report_number": df_norm.at[idx, "REPORT_NUMBER"] if "REPORT_NUMBER" in df_norm.columns else "",
                "incident_year": df_norm.at[idx, "IYEAR"] if "IYEAR" in df_norm.columns else "",
                "report_type": df_norm.at[idx, "REPORT_TYPE"] if "REPORT_TYPE" in df_norm.columns else "",
                "anomaly_status": "OUT_OF_GATE_POPULATED_CHILD_NEEDS_REVIEW",
            })

        elig_n = int(p_eligible.sum())
        elig_pop_n = int((p_eligible & c_populated).sum())
        elig_blank_n = elig_n - elig_pop_n
        eligible_blank_summary.append({
            "parent": p_col, "child": c_col, "gate_operator": op,
            "eligible_parent_n": elig_n,
            "populated_when_eligible_n": elig_pop_n,
            "blank_when_eligible_n": elig_blank_n,
            "blank_when_eligible_pct": round(100.0 * elig_blank_n / elig_n, 2) if elig_n > 0 else 0.0,
            "required_by_form": "UNVERIFIED_NON_BLOCKING",
            "out_of_gate_populated_n": int(bad_mask.sum()),
        })

    anom_df = pd.DataFrame(record_anomalies)
    _write_csv_output(anom_df, OUT_DIR / "layer1_dag_record_gate_anomalies.csv", index=False)
    _write_csv_output(pd.DataFrame(eligible_blank_summary), OUT_DIR / "layer1_dag_eligible_blank_summary.csv", index=False)
    unique_anom_reports_n = int(anom_df["report_number"].nunique()) if len(anom_df) and "report_number" in anom_df.columns else 0

    anomalies_by_gate = []
    observed_anom_keys = set()
    if len(anom_df) > 0:
        for _, r in anom_df.iterrows():
            observed_anom_keys.add((str(r["report_number"]).strip(), str(r["parent"]).strip(), str(r["child"]).strip()))
        for (p_c, c_c), g in anom_df.groupby(["parent", "child"]):
            anomalies_by_gate.append({
                "parent": p_c, "child": c_c,
                "relational_anomalies_n": len(g),
                "unique_reports_n": int(g["report_number"].nunique()),
            })

    # Gate anomaly resolutions (raw-preserving human disposition)
    gate_anom_res_present = GATE_ANOMALY_RESOLUTIONS_CSV.exists()
    resolved_anom_keys, deferred_anom_keys = set(), set()
    if gate_anom_res_present:
        manifest_inputs.append(validate_source_exists(GATE_ANOMALY_RESOLUTIONS_CSV, "Gate_Anomaly_Resolutions"))
        gar_df = pd.read_csv(GATE_ANOMALY_RESOLUTIONS_CSV, dtype=str, keep_default_na=False)
        resolved_anom_keys, deferred_anom_keys = validate_gate_anomaly_resolutions(gar_df, anom_df)
    unresolved_anom_keys = observed_anom_keys - resolved_anom_keys

    # Active semantic_reference rule validation (e.g., D3 mutual exclusion)
    semantic_anomalies = []
    for _, sr in semantic_edges[semantic_edges["gate_operator_norm"] == "mutual_exclusion_blank"].iterrows():
        p_col, c_col = sr["parent"], sr["child"]
        if p_col not in df_norm.columns or c_col not in df_norm.columns:
            continue
        expected_vals = {v.strip().upper() for v in sr["gate_expected_values"].split("|") if v.strip()}
        p_trig = OPERATOR_REGISTRY["mutual_exclusion_blank"]["eval_parent_eligible"](df_norm[p_col], expected_vals)
        c_populated = df_norm[c_col].str.strip() != ""
        for idx in df_norm.index[p_trig & c_populated]:
            semantic_anomalies.append({
                "parent": p_col, "child": c_col, "rule_type": "MUTUAL_EXCLUSION_BLANK",
                "trigger_value": sr["gate_expected_values"],
                "observed_parent_raw": df_raw_unmod.at[idx, p_col],
                "observed_child_raw": df_raw_unmod.at[idx, c_col],
                "report_number": df_norm.at[idx, "REPORT_NUMBER"] if "REPORT_NUMBER" in df_norm.columns else "",
                "incident_year": df_norm.at[idx, "IYEAR"] if "IYEAR" in df_norm.columns else "",
            })
    _write_csv_output(pd.DataFrame(semantic_anomalies), OUT_DIR / "layer1_dag_semantic_rule_anomalies.csv", index=False)

    # Independent Part F numeric consistency validation layer + key uniqueness check
    numeric_anomalies = run_part_f_numeric_validation(df_raw_unmod, df_norm)
    _write_csv_output(pd.DataFrame(numeric_anomalies), OUT_DIR / "layer1_numeric_validation_anomalies.csv", index=False)

    observed_num_keys_list = [
        (str(a["report_number"]).strip(), str(a["rule_group"]).strip(), str(a["anomaly_type"]).strip())
        for a in numeric_anomalies
    ]
    observed_num_keys = set(observed_num_keys_list)
    numeric_key_collision = len(observed_num_keys) != len(numeric_anomalies)
    if numeric_key_collision:
        blocking_errors.append(
            f"Numeric anomaly key collision: {len(numeric_anomalies)} anomalies produced only "
            f"{len(observed_num_keys)} unique (report_number, rule_group, anomaly_type) keys; auto-matching disabled."
        )

    numeric_anom_res_present = NUMERIC_ANOMALY_RESOLUTIONS_CSV.exists()
    resolved_num_keys, deferred_num_keys = set(), set()
    if numeric_anom_res_present and not numeric_key_collision:
        manifest_inputs.append(validate_source_exists(NUMERIC_ANOMALY_RESOLUTIONS_CSV, "Numeric_Anomaly_Resolutions"))
        nar_df = pd.read_csv(NUMERIC_ANOMALY_RESOLUTIONS_CSV, dtype=str, keep_default_na=False)
        resolved_num_keys, deferred_num_keys = validate_numeric_anomaly_resolutions(nar_df, observed_num_keys)
    unresolved_num_keys = observed_num_keys - resolved_num_keys

    # Complementary metadata, temporal_class, and PENDING_REVIEW diagnostics
    methodological_meta_cols = {"era_shift_flag", "decision_status"}
    descriptive_meta_cols = {"form_part"}
    methodological_meta_diff_fields = sorted({
        r["field"] for r in metadata_diff_rows
        if set(r["differing_metadata_columns"].split("|")) & methodological_meta_cols
    })
    descriptive_meta_diff_fields = sorted({
        r["field"] for r in metadata_diff_rows
        if set(r["differing_metadata_columns"].split("|")) <= descriptive_meta_cols
    })
    matrix_metadata_review_needed_n = int(
        unified.apply(lambda row: row.astype(str).str.contains("METADATA_REVIEW_NEEDED", na=False).any(), axis=1).sum()
    )
    matrix_unresolved_temporal_class_n = int(
        (unified["temporal_class"].str.strip().eq("") | unified["temporal_class"].str.strip().eq("UNRESOLVED_TEMPORAL_CLASS")).sum()
    )
    matrix_pending_review_set_n = int(
        unified["set_assignment"].str.strip().eq("PENDING_REVIEW").sum()
    )

    unresolved_mask = unified.apply(
        lambda row: is_human_review_pending(row["set_assignment"], row["decision_status"])
        or str(row["decision_status"]).strip() == "",
        axis=1,
    )
    unresolved = unified[unresolved_mask]
    _write_csv_output(unresolved, OUT_DIR / "layer1_unresolved_items.csv", index=False)

    # Three-state lock readiness
    technical_validation_passed = (
        len(blocking_errors) == 0
        and len(raw_not_in_audit) == 0
        and len(audit_not_in_raw) == 0
        and len(semantic_anomalies) == 0
    )
    human_review_complete = (
        len(unresolved_conflicted_fields) == 0
        and len(deferred_conflict_fields) == 0
        and len(unresolved) == 0
        and high_leakage_risk_n == 0
        and len(unresolved_anom_keys) == 0
        and len(deferred_anom_keys) == 0
        and len(unresolved_num_keys) == 0
        and len(deferred_num_keys) == 0
        and matrix_metadata_review_needed_n == 0
        and matrix_unresolved_temporal_class_n == 0
        and matrix_pending_review_set_n == 0
    )
    ready_for_layer1_lock = technical_validation_passed and human_review_complete
    lock_stage_status = (
        "TECHNICAL_VALIDATION_FAILED" if not technical_validation_passed
        else "HUMAN_REVIEW_PENDING" if not human_review_complete
        else "READY_FOR_LAYER1_LOCK"
    )

    report = {
        "run_id": RUN_ID,
        "execution_status": "EXECUTION_COMPLETED",
        "lock_stage_status": lock_stage_status,
        "status": "COMPLETED",
        "raw_records_n": len(df_norm),
        "raw_txt_sha256": txt_sha256,
        "raw_total_positions": len(raw_header),
        "raw_named_columns_n": len(named_cols),
        "raw_trailing_empty_positions": trailing_empty,
        "raw_row_length_anomalies_n": len(row_len_anomalies),
        "raw_fields_not_in_audit_n": len(raw_not_in_audit),
        "audit_fields_not_in_raw_n": len(audit_not_in_raw),
        "conflict_resolution_file_present": resolution_file_present,
        "conflicted_fields_total_n": len(conflicted_fields),
        "conflicted_fields_final_resolved_n": len(final_resolved_fields),
        "conflicted_fields_deferred_n": len(deferred_conflict_fields),
        "unresolved_conflicted_fields_n": len(unresolved_conflicted_fields),
        "metadata_difference_rows_n": len(metadata_diff_rows),
        "metadata_diff_methodological_fields_n": len(methodological_meta_diff_fields),
        "metadata_diff_descriptive_only_fields_n": len(descriptive_meta_diff_fields),
        "matrix_metadata_review_needed_n": matrix_metadata_review_needed_n,
        "matrix_unresolved_temporal_class_n": matrix_unresolved_temporal_class_n,
        "matrix_pending_review_set_n": matrix_pending_review_set_n,
        "unresolved_items_n": len(unresolved),
        "dag_active_hard_gate_edges_n": len(hard_edges),
        "dag_active_semantic_reference_edges_n": len(semantic_edges),
        "dag_candidate_unverified_edges_n": len(candidate_edges),
        "dag_has_cycle": has_cycle,
        "dag_cyclic_sccs": cyclic_sccs,
        "dag_self_loops": self_loops,
        "dag_dependency_review_status": dep_check_status,
        "dag_setA_dependency_review_total_n": len(dep_review_df),
        "dag_setA_high_leakage_risk_n": high_leakage_risk_n,
        "dag_record_gate_anomalies_relational_n": len(record_anomalies),
        "dag_record_gate_anomalies_unique_reports_n": unique_anom_reports_n,
        "dag_record_gate_anomalies_by_gate": anomalies_by_gate,
        "gate_anomaly_resolution_file_present": gate_anom_res_present,
        "gate_anomalies_resolved_n": len(resolved_anom_keys),
        "gate_anomalies_deferred_n": len(deferred_anom_keys),
        "gate_anomalies_unresolved_n": len(unresolved_anom_keys),
        "eligible_blank_summary_is_blocking": False,
        "dag_semantic_rule_anomalies_n": len(semantic_anomalies),
        "part_f_numeric_validation_anomalies_total_n": len(numeric_anomalies),
        "numeric_anomaly_resolution_file_present": numeric_anom_res_present,
        "numeric_anomalies_resolved_n": len(resolved_num_keys),
        "numeric_anomalies_deferred_n": len(deferred_num_keys),
        "numeric_anomalies_unresolved_n": len(unresolved_num_keys),
        "blocking_errors": blocking_errors,
        "technical_validation_passed": technical_validation_passed,
        "human_review_complete": human_review_complete,
        "ready_for_layer1_lock": ready_for_layer1_lock,
    }
    _write_json_output(report, OUT_DIR / "layer1_merge_audit_report.json")

    script_path = Path(__file__).resolve()
    output_files = sorted([p for p in OUT_DIR.glob("*") if p.is_file() and p.name != "manifest.json"])
    manifest = {
        "project": "TP-Cause",
        "stage": "Layer 1 Unified Reconciliation (v4.7)",
        "run_id": RUN_ID,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "environment": {
            "python_version": sys.version,
            "platform": platform.platform(),
            "pandas_version": pd.__version__,
        },
        "script": {"name": script_path.name, "bytes": script_path.stat().st_size, "sha256": sha256_file(script_path)},
        "inputs": manifest_inputs,
        "outputs": {p.name: {"bytes": p.stat().st_size, "sha256": sha256_file(p)} for p in output_files},
        "manifest_self_hash_note": "manifest.json is excluded from its own outputs map to avoid recursive self-hashing; hash it externally after completion.",
        "layer1_locked": False,
    }
    _write_json_output(manifest, OUT_DIR / "manifest.json")
    print(json.dumps(report, indent=2))
    if blocking_errors:
        raise RuntimeError(f"Blocking errors detected (reports saved to {OUT_DIR}): {blocking_errors}")


# ==============================================================================
# 34 UNIT TESTS: 14 positive + 20 negative
# ==============================================================================
def run_validator_unit_tests() -> dict:
    tests = []

    def add(test_id, positive, source, field, temporal, assignment, status, rationale="", should_pass=True):
        tests.append((test_id, positive, source, field, temporal, assignment, status, rationale, should_pass))

    # P1-P14
    add("P1", True, "DF_addendum", "CLASS_LOCATION_TYPE", "pre-event", "SET_A_CANDIDATE", "pending_final_lock")
    add("P2", True, "DF_addendum", "LENGTH_SEGMENT_ISOLATED", "pre-event", "SET_A_CONDITIONAL", "conditional_gate_reviewed_impl_constraints", "Gate reviewed; implementation constraints remain.")
    add("P3", True, "DF_addendum", "DIAMETER_CHANGE_IND", "pre-event", "SET_A_CONDITIONAL", "conditional_pending_gate_review", "Parent Gate review remains pending.")
    add("P4", True, "DF_addendum", "ACCIDENT_IDENTIFIER", "at-event", "SET_B_EXPLORATORY", "audited_exploratory")
    add("P5", True, "DF_addendum", "UPSTREAM_VALVE_TYPE_IND", "temporally_unresolved", "PENDING_REVIEW", "unresolved_valve_closure_gate_check")
    add("P6", True, "DF_addendum", "EXTRA_THICK_WALL_IND", "pre-event", "PENDING_REVIEW", "unresolved_reverse_sparsity_4_in_train_0_post2017")
    add("P7", True, "Batch1_GJKEH", "CAUSE", "target", "TARGET", "locked_target")
    add("P8", True, "DF_addendum", "NOT_FLAMMABLE_IND", "pre-event", "EXCLUDE_ERA_SHIFT", "resolved_exclude_zero_in_train")
    add("P9", True, "Batch1_GJKEH", "PART_J_FIELD_EXAMPLE", "pre-event_cause_gated", "SET_B_CANDIDATE_WITH_CONDITIONALITY", "unresolved_requires_eligible_subpopulation_design")
    add("P10", True, "ABC_v2", "C3_FIELD_EXAMPLE", "field_observed_or_c3_gated", "SET_B_CANDIDATE", "resolved_set_b_c3_missingness_gate")
    add("P11", True, "ABC_v2", "FAILURE_MODE_FIELD_EXAMPLE", "at-event_failure_mode", "SET_B_EXPLORATORY", "audited_exploratory_leakage_warning")
    add("P12", True, "ABC_v2", "ERA_FIELD_EXAMPLE", "at-event_or_era", "EXCLUDE_ERA_SHIFT", "resolved_exclude_891_block")
    add("P13", True, "ABC_v2", "METADATA_FIELD_EXAMPLE", "metadata", "EXCLUDE", "resolved_exclude_id_admin")
    add("P14", True, "ABC_v2", "AS_FOUND_FIELD_EXAMPLE", "field_observed_as_found", "SET_B_CANDIDATE", "resolved_set_b_as_found")

    # N1-N20
    add("N1", False, "DF_addendum", "POST_FIELD", "post-event", "SET_A_CANDIDATE", "pending_final_lock", should_pass=False)
    add("N2", False, "DF_addendum", "POST_FIELD", "post-event", "SET_A_CONDITIONAL", "conditional_gate_reviewed_impl_constraints", "rationale", should_pass=False)
    add("N3", False, "DF_addendum", "VALVE", "temporally_unresolved", "SET_A_CANDIDATE", "pending_final_lock", should_pass=False)
    add("N4", False, "DF_addendum", "VALVE", "temporally_unresolved", "SET_A_CONDITIONAL", "conditional_pending_gate_review", "rationale", should_pass=False)
    add("N5", False, "DF_addendum", "AT_EVENT", "at-event", "SET_A_CANDIDATE", "pending_final_lock", should_pass=False)
    add("N6", False, "DF_addendum", "VALVE", "pre-event_response_gated", "PENDING_REVIEW", "unresolved_valve_closure_gate_check", should_pass=False)
    add("N7", False, "DF_addendum", "FREE_TEXT", "mixed_free_text", "EXCLUDE", "resolved_exclude_free_text", should_pass=False)
    add("N8", False, "DF_addendum", "PENDING", "pre-event", "PENDING_REVIEW", "resolved_human_review", should_pass=False)
    add("N9", False, "DF_addendum", "CONDITIONAL", "pre-event", "SET_A_CONDITIONAL", "conditional_gate_reviewed_impl_constraints", "", should_pass=False)
    add("N10", False, "DF_addendum", "POST_SET_C", "post-event", "SET_C_POST_EVENT", "audited_exploratory", should_pass=False)
    add("N11", False, "ABC_v2", "META", "metadata", "SET_A_CANDIDATE", "pending_final_lock", should_pass=False)
    add("N12", False, "ABC_v2", "FOUND", "field_observed_as_found", "SET_A_CONDITIONAL", "conditional_spatial_generalization", "rationale", should_pass=False)
    add("N13", False, "Batch1_GJKEH", "PART_J", "pre-event_cause_gated", "SET_A_CANDIDATE", "pending_final_lock", should_pass=False)
    add("N14", False, "ABC_v2", "ERA", "at-event_or_era", "SET_B_CANDIDATE", "resolved_set_b_candidate", should_pass=False)
    add("N15", False, "Batch1_GJKEH", "META", "metadata", "SET_C_POST_EVENT", "resolved_set_c_consequence", should_pass=False)
    add("N16", False, "Batch1_GJKEH", "NOT_CAUSE", "target", "TARGET", "locked_target", should_pass=False)
    add("N17", False, "DF_addendum", "PENDING", "pre-event", "PENDING_REVIEW", "audited_exploratory", should_pass=False)
    add("N18", False, "DF_addendum", "CONDITIONAL", "pre-event", "SET_A_CONDITIONAL", "conditional_future_undefined_status", "rationale", should_pass=False)
    add("N19", False, "ABC_v2", "WRONG_SOURCE", "temporally_unresolved", "PENDING_REVIEW", "unresolved_test", should_pass=False)
    add("N20", False, "DF_addendum", "WRONG_SOURCE", "metadata", "EXCLUDE", "resolved_exclude", should_pass=False)

    results = []
    for tid, positive, source, field, temporal, assignment, status, rationale, expected_pass in tests:
        try:
            validate_decision_triple(source, field, temporal, assignment, status, rationale)
            if tid == "P1" and is_human_review_pending("SET_A_CANDIDATE", "pending_final_lock"):
                raise AssertionError("pending_final_lock must not be treated as pending human review")
            if tid == "P2" and is_human_review_pending("SET_A_CONDITIONAL", "conditional_gate_reviewed_impl_constraints"):
                raise AssertionError("reviewed conditional gate status must not imply pending human review")
            if tid == "P3" and not is_human_review_pending("SET_A_CONDITIONAL", "conditional_pending_gate_review"):
                raise AssertionError("conditional_pending_gate_review must remain human-review pending")
            if tid in {"P5", "P6"} and not is_human_review_pending(assignment, status):
                raise AssertionError("PENDING_REVIEW rows must remain human-review pending")
            if tid == "P7":
                validate_decision_triple("Batch1_GJKEH", "BATCH1_METADATA_EXAMPLE", "metadata", "EXCLUDE", "resolved_exclude")
                validate_source_temporal_contract(pd.DataFrame({"temporal_class": ["target", "metadata"]}), "Batch1_GJKEH")
            if tid == "P14":
                validate_decision_triple("ABC_v2", "LOCATION_LATITUDE", "pre-event", "SET_A_CONDITIONAL", "conditional_spatial_generalization", "", "GIS_context_conceptual")
                if is_human_review_pending("SET_A_CONDITIONAL", "conditional_spatial_generalization"):
                    raise AssertionError("conditional_spatial_generalization is not unresolved human review")
            actual_pass = True
            message = ""
        except Exception as exc:
            actual_pass = False
            message = str(exc)
        ok = actual_pass == expected_pass
        results.append({
            "test_id": tid,
            "type": "positive" if positive else "negative",
            "expected": "PASS" if expected_pass else "FAIL",
            "actual": "PASS" if actual_pass else "FAIL",
            "test_passed": ok,
            "message": message,
        })

    return {
        "suite": "TP-Cause v4.7 source temporal/decision validator (34 baseline tests)",
        "total_tests": len(results),
        "positive_tests": sum(r["type"] == "positive" for r in results),
        "negative_tests": sum(r["type"] == "negative" for r in results),
        "passed": sum(bool(r["test_passed"]) for r in results),
        "failed": sum(not bool(r["test_passed"]) for r in results),
        "results": results,
    }


# ==============================================================================
# 22 CONFLICT RESOLUTION UNIT TESTS (CR-01): 9 positive + 13 negative
# ==============================================================================
def run_conflict_resolution_unit_tests() -> dict:
    cases = [
        # Positive cases (CR_P1 - CR_P9)
        ("CR_P1", True, "TEST_PRE_A", "pre-event", "SET_A_CANDIDATE", "ELIGIBLE", "resolved_human_review", "Confirmed pre-event availability from PHMSA instructions.", True),
        ("CR_P2", True, "TEST_POST_C", "post-event", "SET_C_POST_EVENT", "EXCLUDED", "resolved_human_review", "Confirmed post-event consequence field; assign Set C.", True),
        ("CR_P3", True, "CAUSE", "target", "TARGET", "TARGET", "resolved_human_review", "Locked primary target variable per Layer 1 policy.", True),
        ("CR_P4", True, "TEST_AS_FOUND", "field_observed_as_found", "SET_B_CANDIDATE", "ELIGIBLE", "resolved_human_review", "Confirmed as-found field for Set B analysis.", True),
        ("CR_P5", True, "TEST_COND_A", "pre-event", "SET_A_CONDITIONAL", "CONDITIONAL_REVIEW", "resolved_conditional_keep", "Pre-event field retained conditionally pending parent gate enforcement.", True),
        ("CR_P6", True, "TEST_EXPL_B", "at-event", "SET_B_EXPLORATORY", "EXPLORATORY_ONLY", "resolved_conditional_keep", "At-event indicator retained for exploratory Set B only; excluded from Set A.", True),
        ("CR_P7", True, "UPSTREAM_VALVE_TYPE_IND", "temporally_unresolved", "EXCLUDE", "EXCLUDED", "resolved_exclude", "Reporting-lifecycle timing unproven; conservatively excluded to prevent leakage.", True),
        ("CR_P8", True, "DOWNSTREAM_VALVE_TYPE_IND", "temporally_unresolved", "EXCLUDE_FROM_PRIMARY_A_B", "EXCLUDED", "resolved_exclude", "Reporting-lifecycle timing unproven; excluded from primary Sets A and B.", True),
        ("CR_P9", True, "TEST_DEFERRED", "temporally_unresolved", "PENDING_REVIEW", "CONDITIONAL_REVIEW", "deferred_needs_further_evidence", "Deferred pending official PHMSA form revision verification.", True),

        # Negative cases (CR_N1 - CR_N13)
        ("CR_N1", False, "TEST_LEAK_1", "post-event", "SET_A_CANDIDATE", "ELIGIBLE", "resolved_human_review", "Invalid attempt to put post-event in Set A.", False),
        ("CR_N2", False, "TEST_META_A", "metadata", "SET_A_CANDIDATE", "ELIGIBLE", "resolved_human_review", "Invalid attempt to put metadata in Set A.", False),
        ("CR_N3", False, "TEST_PEND_FINAL", "temporally_unresolved", "PENDING_REVIEW", "CONDITIONAL_REVIEW", "resolved_human_review", "PENDING_REVIEW cannot be closed with resolved_human_review.", False),
        ("CR_N4", False, "TEST_PEND_EXCL", "temporally_unresolved", "PENDING_REVIEW", "EXCLUDED", "resolved_exclude", "PENDING_REVIEW cannot be closed with resolved_exclude.", False),
        ("CR_N5", False, "TEST_OVERLAP", "pre-event", "EXCLUDE", "EXCLUDED", "resolved_human_review", "EXCLUDE* must use resolved_exclude, not resolved_human_review.", False),
        ("CR_N6", False, "TEST_BAD_EXCL", "pre-event", "SET_A_CANDIDATE", "ELIGIBLE", "resolved_exclude", "resolved_exclude cannot assign SET_A_CANDIDATE.", False),
        ("CR_N7", False, "TEST_BAD_COND", "pre-event", "SET_A_CANDIDATE", "ELIGIBLE", "resolved_conditional_keep", "SET_A_CANDIDATE is not permitted under resolved_conditional_keep.", False),
        ("CR_N8", False, "TEST_BAD_ELIG_1", "at-event", "SET_B_EXPLORATORY", "CONDITIONAL_REVIEW", "resolved_conditional_keep", "SET_B_EXPLORATORY requires EXPLORATORY_ONLY, not CONDITIONAL_REVIEW.", False),
        ("CR_N9", False, "TEST_BAD_ELIG_2", "post-event", "SET_C_POST_EVENT", "ELIGIBLE", "resolved_human_review", "SET_C_POST_EVENT requires EXCLUDED, not ELIGIBLE.", False),
        ("CR_N10", False, "NOT_CAUSE", "target", "TARGET", "TARGET", "resolved_human_review", "TARGET is permitted only for field CAUSE.", False),
        ("CR_N11", False, "TEST_SHORT_RAT", "pre-event", "SET_A_CONDITIONAL", "CONDITIONAL_REVIEW", "resolved_conditional_keep", "TBD", False),
        ("CR_N12", False, "TEST_EMPTY_RAT", "pre-event", "SET_A_CONDITIONAL", "CONDITIONAL_REVIEW", "resolved_conditional_keep", "", False),
        ("CR_N13", False, "TEST_BAD_TEMP", "pre-event_response_gated", "EXCLUDE", "EXCLUDED", "resolved_exclude", "Unapproved temporal label outside Conflict Resolution vocabulary.", False),
    ]

    results = []
    for tid, positive, field, temporal, assignment, elig, status, rationale, expected_pass in cases:
        try:
            canon_set, final_elig = validate_conflict_resolution_triple(
                field=field,
                temporal_class=temporal,
                set_assignment=assignment,
                primary_model_eligibility=elig,
                decision_status=status,
                rationale=rationale,
            )
            # Also verify DataFrame-level integration via validate_conflict_resolution_dataframe
            df_one = pd.DataFrame([{
                "field": field,
                "conflict_reference": f"CONF_{field}",
                "set_assignment": assignment,
                "primary_model_eligibility": elig,
                "temporal_class": temporal,
                "rationale": rationale,
                "reviewer": "UNIT_TEST_REVIEWER",
                "resolution_date": "2026-11-26",
                "decision_status": status,
            }])[EXACT_CONFLICT_RESOLUTION_SCHEMA]
            all_res, final_f, deferred_f = validate_conflict_resolution_dataframe(
                df_one, {field}, {field: f"CONF_{field}"}
            )
            if tid == "CR_P9":
                assert field in deferred_f and field not in final_f, "Deferred row must stay in deferred_fields, not final_fields."
                assert is_human_review_pending("CONFLICT_DEFERRED", "DEFERRED_NEEDS_FURTHER_EVIDENCE"), "Deferred conflict must block human_review_complete."
            elif expected_pass:
                assert field in final_f and field not in deferred_f, "Final resolved row must land in final_fields."
                assert not is_human_review_pending(canon_set, status), f"Final resolution ({canon_set}, {status}) must not be flagged as pending human review."
            actual_pass = True
            message = ""
        except Exception as exc:
            actual_pass = False
            message = str(exc)

        ok = actual_pass == expected_pass
        results.append({
            "test_id": tid,
            "type": "positive" if positive else "negative",
            "expected": "PASS" if expected_pass else "FAIL",
            "actual": "PASS" if actual_pass else "FAIL",
            "test_passed": ok,
            "message": message,
        })

    return {
        "suite": "TP-Cause v4.7 conflict resolution semantic validator (CR-01, 22 tests)",
        "total_tests": len(results),
        "positive_tests": sum(r["type"] == "positive" for r in results),
        "negative_tests": sum(r["type"] == "negative" for r in results),
        "passed": sum(bool(r["test_passed"]) for r in results),
        "failed": sum(not bool(r["test_passed"]) for r in results),
        "results": results,
    }


def run_all_v4_7_unit_tests() -> dict:
    src_suite = run_validator_unit_tests()
    cr_suite = run_conflict_resolution_unit_tests()
    all_results = src_suite["results"] + cr_suite["results"]
    return {
        "suite": "TP-Cause v4.7 combined validator unit tests (34 source + 22 CR-01)",
        "total_tests": len(all_results),
        "positive_tests": src_suite["positive_tests"] + cr_suite["positive_tests"],
        "negative_tests": src_suite["negative_tests"] + cr_suite["negative_tests"],
        "passed": src_suite["passed"] + cr_suite["passed"],
        "failed": src_suite["failed"] + cr_suite["failed"],
        "sub_suites": {
            "source_decision_validator_34": {k: v for k, v in src_suite.items() if k != "results"},
            "conflict_resolution_validator_22": {k: v for k, v in cr_suite.items() if k != "results"},
        },
        "results": all_results,
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="TP-Cause Layer 1 reconciliation v4.7")
    parser.add_argument("--self-test", action="store_true", help="Run all 56 unit tests (34 source + 22 CR-01) and exit")
    parser.add_argument("--test-report", default=None, help="Optional absolute path outside the repository; default is an isolated report under TP_CAUSE_OUTPUT_ROOT")
    args = parser.parse_args()
    test_report = run_all_v4_7_unit_tests()
    test_report_path = _publish_self_test_report(test_report, args.test_report, "tp_cause_v4_7_selftest")
    print("SELF_TEST_REPORT:", test_report_path)
    print(json.dumps({k: v for k, v in test_report.items() if k != "results"}, indent=2))
    if test_report["failed"]:
        raise SystemExit(f"Validator unit tests failed: {test_report['failed']}")
    if not args.self_test:
        main()
