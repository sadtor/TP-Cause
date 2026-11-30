#!/usr/bin/env python3
"""
TP-Cause Layer 1 — Unified Feature Matrix & Record-Level Gate Reconciliation (v4.9)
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
import math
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
        "source": Path("DF_feature_decision_addendum_v2_5_draft.csv"),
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
OUT_DIR = OUTPUT_ROOT / f"tp_cause_layer1_unified_v4_9_{RUN_ID}"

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

# F-03 contract: strictly limited to the 2 human_review_status values and 7 combinations
# present in layer1_gate_anomaly_resolutions_v2_reviewed.csv.
FINAL_ANOMALY_REVIEW_STATUSES = {
    "REVIEWED_DOCUMENTED_KEEP_RAW",
    "REVIEWED_EXCLUDE_FEATURE_KEEP_RAW",
}
ALLOWED_ANOMALY_REVIEW_STATUSES = FINAL_ANOMALY_REVIEW_STATUSES

# Strictly limited to the 7 empirically verified combinations in layer1_gate_anomaly_resolutions_v2_reviewed.csv (F-03).
# Undocumented statuses (e.g., REVIEWED_FORM_REGIME_ARTIFACT_KEEP_RAW, DEFERRED_NEEDS_REVIEW) are intentionally
# excluded until an approved source document defines their controlled resolution_decision vocabulary.
COMPATIBLE_GATE_DECISION_MAP: dict[str, set[str]] = {
    "REVIEWED_DOCUMENTED_KEEP_RAW": {
        "DOCUMENTED_GATE_ANOMALY; RETAIN_RAW; RETAIN_SET_A_CONDITIONAL_AND_RUNTIME_PARENT_SCOPE_CHECK",
        "DOCUMENTED_LEGACY_OR_REPORT_REVISION_ANOMALY; RETAIN_RAW_AND_ACTIVE_HARD_GATE; EXCLUDE_FROM_SET_A",
        "DOCUMENTED_TEMPORAL_SCOPE_UNCERTAINTY; RETAIN_RAW_AND_ACTIVE_HARD_GATE; NO_DAG_CHANGE",
    },
    "REVIEWED_EXCLUDE_FEATURE_KEEP_RAW": {
        "DOCUMENTED_GATE_ANOMALY; EXCLUDE_CHILD_FROM_PRIMARY_A_B; RETAIN_RAW_AND_ACTIVE_DAG",
        "DOCUMENTED_OUT_OF_BRANCH_DETAIL; EXCLUDE_WELD_DETAILS_FROM_FEATURES; RETAIN_RAW_AND_ACTIVE_HARD_GATE",
        "DOCUMENTED_DETAILS_FIELD_OUTSIDE_OTHER_BRANCH; EXCLUDE_FROM_FEATURES; RETAIN_RAW_AND_ACTIVE_HARD_GATE",
        "DOCUMENTED_OUT_OF_BRANCH_DETAIL; EXCLUDE_RELEASE_TYPE_DETAILS_FROM_FEATURES; RETAIN_RAW_AND_ACTIVE_HARD_GATE",
    },
}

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
        "set_assignment": "EXCLUDE_FROM_PRIMARY_A_B", "primary_model_eligibility": "EXCLUDED",
        "decision_status": "resolved_exclude_reverse_sparsity",
        "rationale_notes": "E7 select-all child of INTERNAL_INSPECTION_IND==NO. Only 4 observations occur in Train (2011-2017) and none in Validation/Test (2018-2026); temporally untestable for the primary model. Preserve raw values for descriptive analysis; exclude from Primary A/B.",
    },
    {
        "field": "PHMSA_RESTRICTION_IND", "form_part": "Part E", "temporal_class": "pre-event",
        "set_assignment": "EXCLUDE_FROM_PRIMARY_A_B", "primary_model_eligibility": "EXCLUDED",
        "decision_status": "resolved_exclude_high_sparsity",
        "rationale_notes": "Independent E4b categorical field (40 YES: 30 NOT MANDATED, 5 STATE, 5 PHMSA); sparse categories and zero-count folds make primary estimation unstable. Preserve raw values for descriptive analysis; exclude from Primary A/B.",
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
# SOURCE-SCOPED TEMPORAL CONTRACTS & TRIPLE VALIDATOR (v4.8)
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
        # F-06: Independent non-final contract for deferred resolutions.
        # Deferred rows can NEVER claim ELIGIBLE or TARGET eligibility, and any temporal_class
        # provided is treated strictly as a provisional hypothesis (matrix always stores UNRESOLVED_TEMPORAL_CLASS).
        allowed_deferred_temporal = CONFLICT_RESOLUTION_TEMPORAL_VOCAB | {"UNRESOLVED_TEMPORAL_CLASS"}
        if not t or t not in allowed_deferred_temporal:
            raise ValueError(
                f"[Conflict_Resolutions] {fld}: deferred temporal_class '{t}' is empty or outside allowed vocabulary."
            )
        if final_elig not in {"EXCLUDED", "CONDITIONAL_REVIEW"}:
            raise ValueError(
                f"[Conflict_Resolutions] {fld}: deferred resolution cannot carry primary_model_eligibility='{final_elig}' "
                "(allowed: ['CONDITIONAL_REVIEW', 'EXCLUDED'])."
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


def derive_conditional_child_state(parent_gate_value: str, child_value: str, eligible_parent_value: str) -> str:
    """
    Conservative downstream-only encoding for E7/E8 select-all children.
    This helper is not applied to raw data or the Layer 1 audit matrix.
    """
    parent = str(parent_gate_value).strip().upper()
    eligible = str(eligible_parent_value).strip().upper()
    if parent not in {"YES", "NO"} or eligible not in {"YES", "NO"}:
        return "GATE_UNKNOWN_PARENT"
    if parent != eligible:
        return "NOT_APPLICABLE_OUT_OF_GATE"
    child = str(child_value).strip().upper()
    if child == "YES":
        return "YES"
    if child == "":
        return "UNCHECKED_OR_UNREPORTED_ELIGIBLE"
    return "CHILD_UNKNOWN_VALUE"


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
) -> tuple[set[tuple[str, str, str]], set[tuple[str, str, str]], list[dict]]:
    """
    EXACT_SCHEMA validation for record-level gate anomaly resolutions (F-03, raw-preserving).
    Contract:
      - Key (report_number, parent, child) matches an observed anomaly;
      - Compatible (human_review_status, resolution_decision) via COMPATIBLE_GATE_DECISION_MAP
        (strictly limited to the 2 CSV-verified statuses and 7 decision pairs);
      - Exact (byte/character-preserving, NO whitespace stripping) comparison of
        `observed_parent_raw` and `observed_child_raw` against current run's raw evidence,
        plus exact match of `anomaly_type` against observed `anomaly_status`.
    Stale/mismatched raw evidence rows are NEVER auto-applied: they are returned in
    `stale_mismatched_rows` and omitted from `final_keys` so the anomaly remains unresolved.
    Returns (final_resolved_keys, deferred_keys, stale_mismatched_rows).
    """
    validate_exact_schema(anom_res_df, EXACT_GATE_ANOMALY_RESOLUTION_SCHEMA, "Gate_Anomaly_Resolutions")
    if len(anom_res_df) == 0:
        return set(), set(), []

    df = anom_res_df.copy()
    raw_evidence_cols = {"observed_parent_raw", "observed_child_raw"}
    for c in df.columns:
        df[c] = df[c].astype(str) if c in raw_evidence_cols else df[c].astype(str).str.strip()

    observed_map: dict[tuple[str, str, str], dict[str, str]] = {}
    if len(observed_anomalies_df) > 0:
        for _, r in observed_anomalies_df.iterrows():
            k = (str(r["report_number"]).strip(), str(r["parent"]).strip(), str(r["child"]).strip())
            observed_map[k] = {
                "anomaly_type": str(r.get("anomaly_status", "")).strip(),
                "observed_parent_raw": str(r.get("observed_parent_raw", "")),
                "observed_child_raw": str(r.get("observed_child_raw", "")),
            }

    seen_keys = set()
    final_keys, deferred_keys = set(), set()
    stale_mismatched: list[dict] = []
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
            if not str(r[req_c]).strip():
                raise ValueError(f"Gate_Anomaly_Resolutions row {idx} {key}: required column '{req_c}' is empty.")
        validate_iso_calendar_date(r["resolution_date"], f"Gate_Anomaly_Resolutions row {idx} {key}")
        hstat = r["human_review_status"]
        if hstat not in ALLOWED_ANOMALY_REVIEW_STATUSES:
            raise ValueError(f"Gate_Anomaly_Resolutions row {idx} {key}: invalid human_review_status '{hstat}'.")
        dec = r["resolution_decision"]
        allowed_decs = COMPATIBLE_GATE_DECISION_MAP.get(hstat, set())
        if dec not in allowed_decs:
            raise ValueError(
                f"Gate_Anomaly_Resolutions row {idx} {key}: resolution_decision '{dec}' "
                f"is incompatible with human_review_status '{hstat}'."
            )
        if key not in observed_map:
            raise ValueError(f"Gate_Anomaly_Resolutions row {idx}: key {key} does not match any observed record anomaly.")

        obs = observed_map[key]
        mismatches = []
        if r["anomaly_type"] != obs["anomaly_type"]:
            mismatches.append(f"anomaly_type: res={r['anomaly_type']!r} vs obs={obs['anomaly_type']!r}")
        if r["observed_parent_raw"] != obs["observed_parent_raw"]:
            mismatches.append(f"observed_parent_raw: res={r['observed_parent_raw']!r} vs obs={obs['observed_parent_raw']!r}")
        if r["observed_child_raw"] != obs["observed_child_raw"]:
            mismatches.append(f"observed_child_raw: res={r['observed_child_raw']!r} vs obs={obs['observed_child_raw']!r}")

        if mismatches:
            stale_mismatched.append({
                "report_number": r["report_number"],
                "parent": r["parent"],
                "child": r["child"],
                "resolution_anomaly_type": r["anomaly_type"],
                "observed_anomaly_type": obs["anomaly_type"],
                "resolution_parent_raw": r["observed_parent_raw"],
                "observed_parent_raw": obs["observed_parent_raw"],
                "resolution_child_raw": r["observed_child_raw"],
                "observed_child_raw": obs["observed_child_raw"],
                "mismatch_details": " ; ".join(mismatches),
                "action": "NOT_AUTO_APPLIED_NEEDS_RE_REVIEW",
            })
            continue

        if hstat in FINAL_ANOMALY_REVIEW_STATUSES:
            final_keys.add(key)
        else:
            deferred_keys.add(key)
    return final_keys, deferred_keys, stale_mismatched


def validate_numeric_anomaly_resolutions(
    num_res_df: pd.DataFrame,
    observed_num_map: dict[tuple[str, str, str], tuple[str, str]],
) -> tuple[set[tuple[str, str, str]], set[tuple[str, str, str]], list[dict]]:
    """
    EXACT_SCHEMA validation for Part F numeric anomaly resolutions (F-04, raw-preserving).
    - Rejects unmatched keys even when observed_num_map is empty.
    - Enforces decision/status compatibility via COMPATIBLE_NUMERIC_DECISION_MAP.
    - Enforces blank raw value rules: blank tested_raw/failed_raw permitted ONLY for
      ONE_BLANK_ONE_POPULATED (and exactly one blank).
    - Compares (tested_raw, failed_raw) against current run's observed raw values;
      stale/mismatched resolutions are NOT auto-applied and are returned in stale_mismatched_rows.
    """
    validate_exact_schema(num_res_df, EXACT_NUMERIC_ANOMALY_RESOLUTION_SCHEMA, "Numeric_Anomaly_Resolutions")
    if len(num_res_df) == 0:
        return set(), set(), []

    df = num_res_df.copy()
    for c in df.columns:
        df[c] = df[c].astype(str).str.strip()

    seen_keys = set()
    final_keys, deferred_keys = set(), set()
    stale_mismatched: list[dict] = []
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

        t_res, f_res = r["tested_raw"], r["failed_raw"]
        if r["anomaly_type"] == "ONE_BLANK_ONE_POPULATED":
            if (t_res == "") == (f_res == ""):
                raise ValueError(
                    f"Numeric_Anomaly_Resolutions row {idx} {key}: ONE_BLANK_ONE_POPULATED requires "
                    "exactly one of tested_raw or failed_raw to be blank."
                )
        else:
            if t_res == "" or f_res == "":
                raise ValueError(
                    f"Numeric_Anomaly_Resolutions row {idx} {key}: blank tested_raw/failed_raw is permitted "
                    "only for anomaly_type='ONE_BLANK_ONE_POPULATED'."
                )

        if key not in observed_num_map:
            raise ValueError(
                f"Numeric_Anomaly_Resolutions row {idx}: key {key} does not match any observed numeric anomaly."
            )

        obs_t, obs_f = observed_num_map[key]
        if t_res != obs_t or f_res != obs_f:
            stale_mismatched.append({
                "report_number": r["report_number"],
                "rule_group": r["rule_group"],
                "anomaly_type": r["anomaly_type"],
                "resolution_tested_raw": t_res,
                "observed_tested_raw": obs_t,
                "resolution_failed_raw": f_res,
                "observed_failed_raw": obs_f,
                "action": "NOT_AUTO_APPLIED_NEEDS_RE_REVIEW",
            })
            continue

        if hstat in FINAL_NUMERIC_REVIEW_STATUSES:
            final_keys.add(key)
        else:
            deferred_keys.add(key)
    return final_keys, deferred_keys, stale_mismatched


def _parse_part_f_count(raw_str: str) -> tuple[int | None, str | None]:
    """
    Parse a Part F count string strictly (F-02):
      - Must be numeric and finite (`math.isfinite`, rejecting NaN, inf, -inf)
      - Must be an exact integer (`val.is_integer()`, accepting '12' and '12.0', rejecting '12.5')
      - Must be non-negative (`>= 0`)
    Returns (int_value_or_None, error_code_or_None).
    """
    try:
        v = float(raw_str)
    except ValueError:
        return None, "NON_NUMERIC"
    if not math.isfinite(v):
        return None, "NON_FINITE"
    if not v.is_integer():
        return None, "NON_INTEGER"
    if v < 0:
        return None, "NEGATIVE"
    return int(v), None


def run_part_f_numeric_validation(df_raw_unmod: pd.DataFrame, df_norm: pd.DataFrame) -> list[dict]:
    """
    Independent record-level numeric validation layer for Part F drug/alcohol counts (F-02):
      - `ind_col` is checked solely for structural column presence; indicator-to-count gating
        is enforced independently by the Stage 5 Hard Gate engine.
      - Validates finite, integer, non-negative counts (rejecting NaN, inf, -inf, 12.5, -1).
      - Checks `failed <= tested` only after both counts are valid non-negative integers.
      - Keeps zero ('0') strictly distinct from blank ('') and flags ONE_BLANK_ONE_POPULATED.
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
            t_unmod = df_raw_unmod.at[idx, tested_col]
            f_unmod = df_raw_unmod.at[idx, failed_col]

            t_int, f_int = None, None
            if t_raw != "":
                t_int, t_err = _parse_part_f_count(t_raw)
                if t_err is not None:
                    anomalies.append({
                        "rule_group": f"{tested_col}/{failed_col}", "report_number": rep, "incident_year": yr,
                        "anomaly_type": f"{t_err}_TESTED", "tested_raw": t_unmod, "failed_raw": f_unmod,
                    })
            if f_raw != "":
                f_int, f_err = _parse_part_f_count(f_raw)
                if f_err is not None:
                    anomalies.append({
                        "rule_group": f"{tested_col}/{failed_col}", "report_number": rep, "incident_year": yr,
                        "anomaly_type": f"{f_err}_FAILED", "tested_raw": t_unmod, "failed_raw": f_unmod,
                    })
            if t_int is not None and f_int is not None and f_int > t_int:
                anomalies.append({
                    "rule_group": f"{tested_col}/{failed_col}", "report_number": rep, "incident_year": yr,
                    "anomaly_type": "FAILED_EXCEEDS_TESTED", "tested_raw": t_unmod, "failed_raw": f_unmod,
                })
            if (t_raw == "") != (f_raw == ""):
                anomalies.append({
                    "rule_group": f"{tested_col}/{failed_col}", "report_number": rep, "incident_year": yr,
                    "anomaly_type": "ONE_BLANK_ONE_POPULATED", "tested_raw": t_unmod, "failed_raw": f_unmod,
                })
    return anomalies


def validate_dag_semantics(
    dag_all: pd.DataFrame,
    raw_set: set[str],
    df_norm: pd.DataFrame,
    approved_value_domains: dict[str, set[str]] | None = None,
) -> tuple[list[str], list[dict]]:
    """
    Validate DAG nodes, operators, canonical_gate_rule match, edge_approval_status,
    expected-value token structure, optional official PHMSA value domains, and non-blocking
    empirical observation warnings against `df_norm` (F-07).
    Returns (blocking_errors, non_blocking_warnings).
    """
    errors: list[str] = []
    warnings: list[dict] = []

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
        p_col, c_col = r["parent"], r["child"]

        if op not in OPERATOR_REGISTRY:
            errors.append(f"DAG row {idx} ({p_col}->{c_col}): unregistered gate_operator '{op}'.")
            continue
        spec = OPERATOR_REGISTRY[op]
        if rt not in spec["valid_relation_types"]:
            errors.append(f"DAG row {idx} ({p_col}->{c_col}): operator '{op}' invalid for relation_type '{rt}'.")
        if spec["requires_expected_values"] and not ev:
            errors.append(f"DAG row {idx} ({p_col}->{c_col}): operator '{op}' requires non-empty gate_expected_values.")
            continue
        if (not spec["requires_expected_values"]) and ev:
            errors.append(f"DAG row {idx} ({p_col}->{c_col}): operator '{op}' must have empty gate_expected_values.")

        # F-07: Structural token validation (empty tokens like 'A||B' or duplicate tokens like 'YES|yes')
        if spec["requires_expected_values"] and ev:
            raw_tokens = [tok.strip() for tok in ev.split("|")]
            if any(tok == "" for tok in raw_tokens):
                errors.append(f"DAG row {idx} ({p_col}->{c_col}): gate_expected_values '{ev}' contains empty token.")
            upper_tokens = [tok.upper() for tok in raw_tokens if tok != ""]
            if len(upper_tokens) != len(set(upper_tokens)):
                errors.append(f"DAG row {idx} ({p_col}->{c_col}): gate_expected_values '{ev}' contains duplicate tokens.")

            # Official PHMSA domain validation (blocking ONLY when an explicit approved domain is supplied)
            if approved_value_domains and p_col in approved_value_domains:
                official_upper = {v.strip().upper() for v in approved_value_domains[p_col]}
                out_of_domain = sorted(set(upper_tokens) - official_upper)
                if out_of_domain:
                    errors.append(
                        f"DAG row {idx} ({p_col}->{c_col}): gate_expected_values {out_of_domain} outside "
                        f"approved PHMSA domain for '{p_col}'."
                    )

            # Empirical observation check against df_norm (STRICTLY non-blocking warning)
            if p_col in df_norm.columns and len(df_norm) > 0:
                observed_upper = set(df_norm[p_col].astype(str).str.strip().str.upper().unique()) - {""}
                unseen = sorted(set(upper_tokens) - observed_upper)
                if unseen:
                    warnings.append({
                        "parent": p_col,
                        "child": c_col,
                        "gate_operator": op,
                        "unobserved_expected_values": unseen,
                        "note": "NON_BLOCKING_WARNING: expected value not observed in current sample; may still be valid per official PHMSA form.",
                    })

        # Canonical gate_rule exact match
        expected_canon = canonical_gate_rule(p_col, c_col, op, ev)
        if r["gate_rule"] != expected_canon:
            errors.append(
                f"DAG row {idx} ({p_col}->{c_col}): gate_rule mismatch. "
                f"Expected canonical='{expected_canon}', found='{r['gate_rule']}'."
            )
    return errors, warnings


def classify_ancestor_risk(anc_set: str, anc_temp: str) -> str:
    t = anc_temp.lower()
    if anc_set in {"TARGET", "SET_C_POST_EVENT"} or any(k in t for k in ["post-event", "at-event", "field_observed", "discovery"]):
        return "HIGH_LEAKAGE_RISK"
    if anc_set in {"EXCLUDE_ERA_SHIFT", "EXCLUDE_ERA_PROXY", "EXCLUDE_FROM_PRIMARY_A_B"}:
        return "ERA_OR_EXCLUSION_REVIEW"
    return "STRUCTURAL_SCOPE_REVIEW"


METHODOLOGICAL_META_COLS = {"era_shift_flag", "decision_status"}
DESCRIPTIVE_META_COLS = {"form_part"}
ALLOWED_BLANK_TEMPORAL_PAIRS = {
    ("", "UNMAPPED_NEEDS_AUDIT"),
    ("CONFLICT_PENDING", "UNRESOLVED_NO_DECISION"),
}


def consolidate_unified_matrix(
    named_cols: list[str],
    valid_audits: pd.DataFrame,
    conflicted_fields: set[str],
    resolutions: dict[str, dict],
    final_resolved_fields: set[str],
    deferred_conflict_fields: set[str],
    dag_parent_active: dict[str, list[str]],
    dag_gate_active: dict[str, list[str]],
    dag_parent_all: dict[str, list[str]],
    dag_gate_all: dict[str, list[str]],
    expected_col_count: int | None = 621,
) -> pd.DataFrame:
    """
    Stage 4 matrix consolidation (v4.8 — implements F-01, F-05, F-06):
      - F-01: Blank temporal_class is permitted ONLY for UNMAPPED_NEEDS_AUDIT and CONFLICT_PENDING
        (logged as unresolved, never silently filled, never crashes report generation).
        Blank temporal_class on any final/mapped row raises ValueError.
      - F-05: Differences in methodological metadata (era_shift_flag, decision_status) are written
        as 'METADATA_REVIEW_NEEDED' instead of hidden via ' | '; descriptive metadata (form_part)
        remains concatenated and non-blocking.
      - F-06: Deferred conflicts store temporal_class='UNRESOLVED_TEMPORAL_CLASS' in the matrix
        and preserve any reviewer temporal hypothesis strictly inside rationale_notes.
    """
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
            # F-06: Never copy set_assignment, primary_model_eligibility, or unverified temporal hypothesis as final
            row["set_assignment"] = "CONFLICT_DEFERRED"
            row["primary_model_eligibility"] = "EXCLUDED"
            row["temporal_class"] = "UNRESOLVED_TEMPORAL_CLASS"
            row["decision_status"] = "DEFERRED_NEEDS_FURTHER_EVIDENCE"
            rn_all = rn_orig + [
                f"[Deferred:{rr['conflict_reference']}|{rr['reviewer']}@{rr['resolution_date']}"
                f"|provisional_temporal_hypothesis={rr['temporal_class']}] {rr['rationale']}"
            ]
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
                    if len(vals) == 1:
                        row[c] = vals[0]
                    elif len(vals) > 1:
                        row[c] = "METADATA_REVIEW_NEEDED" if c in METHODOLOGICAL_META_COLS else " | ".join(vals)
                    else:
                        row[c] = ""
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
                if len(vals) == 1:
                    row[c] = vals[0]
                elif len(vals) > 1:
                    # F-05: Methodological metadata diffs must NOT be hidden with ' | '
                    row[c] = "METADATA_REVIEW_NEEDED" if c in METHODOLOGICAL_META_COLS else " | ".join(vals)
                else:
                    row[c] = ""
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
    if expected_col_count is not None and (len(unified) != expected_col_count or unified["field"].nunique() != expected_col_count):
        raise ValueError(
            f"Unified matrix must contain {expected_col_count} unique fields; "
            f"got rows={len(unified)}, unique={unified['field'].nunique()}."
        )

    # F-01: Blank temporal_class is permitted ONLY when (set_assignment, decision_status) matches
    # ('', 'UNMAPPED_NEEDS_AUDIT') or ('CONFLICT_PENDING', 'UNRESOLVED_NO_DECISION').
    blank_tc_mask = unified["temporal_class"].astype(str).str.strip().eq("")
    allowed_blank_mask = unified.apply(
        lambda r: (str(r["set_assignment"]).strip(), str(r["decision_status"]).strip()) in ALLOWED_BLANK_TEMPORAL_PAIRS,
        axis=1,
    )
    final_blank_mask = blank_tc_mask & (~allowed_blank_mask)
    if final_blank_mask.any():
        bad_fields = unified.loc[final_blank_mask, "field"].tolist()
        raise ValueError(f"Unified matrix contains blank temporal_class on finalized/mapped rows: {bad_fields}")
    return unified


def run_stage5_audit(
    out_dir: Path,
    run_id: str,
    df_raw_unmod: pd.DataFrame,
    df_norm: pd.DataFrame,
    raw_header: list[str],
    named_cols: list[str],
    trailing_empty: list[int],
    row_len_anomalies: list[dict],
    txt_sha256: str,
    raw_set: set[str],
    raw_not_in_audit: list[str],
    audit_not_in_raw: list[str],
    unified: pd.DataFrame,
    dag_all: pd.DataFrame,
    resolution_file_present: bool,
    conflicted_fields: set[str],
    final_resolved_fields: set[str],
    deferred_conflict_fields: set[str],
    unresolved_conflicted_fields: list[str],
    metadata_diff_rows: list[dict],
    gate_anom_res_df: pd.DataFrame | None = None,
    numeric_anom_res_df: pd.DataFrame | None = None,
    approved_value_domains: dict[str, set[str]] | None = None,
) -> dict:
    """
    Stage 5 DAG validation, Gate/Numeric engines, resolution matching, and 3-state lock readiness (v4.8).
    """
    if not out_dir.is_dir():
        raise RuntimeError("Stage 5 output directory must be pre-created by the protected run initializer")
    blocking_errors, dag_expected_value_warnings = validate_dag_semantics(
        dag_all, raw_set, df_norm, approved_value_domains=approved_value_domains
    )

    candidate_edges = dag_all[dag_all["edge_approval_status"] == "CANDIDATE_UNVERIFIED"].copy()
    _write_csv_output(candidate_edges, out_dir / "layer1_dag_candidate_edges.csv", index=False)

    active_dag = dag_all[dag_all["edge_approval_status"] == "APPROVED_ACTIVE"].copy()
    hard_edges = active_dag[active_dag["relation_type_norm"] == "hard_gate"].copy()
    semantic_edges = active_dag[active_dag["relation_type_norm"] == "semantic_reference"].copy()
    _write_csv_output(semantic_edges, out_dir / "layer1_dag_semantic_references.csv", index=False)

    adj = defaultdict(list)
    parents_map = defaultdict(set)
    hard_nodes = set(hard_edges["parent"]) | set(hard_edges["child"])
    for _, r in hard_edges.iterrows():
        adj[r["parent"]].append(r["child"])
        parents_map[r["child"]].add(r["parent"])
    cyclic_sccs, self_loops, cycle_nodes, cycle_edges = extract_true_cycles(hard_nodes, adj, hard_edges)
    has_cycle = len(cyclic_sccs) > 0
    _write_csv_output(cycle_edges, out_dir / "layer1_dag_cycle_edges.csv", index=False)
    if has_cycle:
        blocking_errors.append(f"Cycle detected in active hard_gate DAG (SCCs={cyclic_sccs}, self_loops={self_loops})")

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
    _write_csv_output(dep_review_df, out_dir / "layer1_dag_setA_dependency_review.csv", index=False)
    high_leakage_risk_n = int((dep_review_df["risk_tier"] == "HIGH_LEAKAGE_RISK").sum()) if len(dep_review_df) else 0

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
    _write_csv_output(anom_df, out_dir / "layer1_dag_record_gate_anomalies.csv", index=False)
    _write_csv_output(pd.DataFrame(eligible_blank_summary), out_dir / "layer1_dag_eligible_blank_summary.csv", index=False)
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

    # F-03: Gate anomaly resolutions with full raw evidence matching
    gate_anom_res_present = gate_anom_res_df is not None
    resolved_anom_keys, deferred_anom_keys, stale_gate_rows = set(), set(), []
    if gate_anom_res_present:
        resolved_anom_keys, deferred_anom_keys, stale_gate_rows = validate_gate_anomaly_resolutions(gate_anom_res_df, anom_df)
    _write_csv_output(pd.DataFrame(stale_gate_rows), out_dir / "layer1_gate_anomaly_stale_resolutions.csv", index=False)
    # Separate unresolved (no valid final or deferred resolution) vs deferred
    unresolved_anom_keys = observed_anom_keys - resolved_anom_keys - deferred_anom_keys

    # Active semantic_reference rule validation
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
    _write_csv_output(pd.DataFrame(semantic_anomalies), out_dir / "layer1_dag_semantic_rule_anomalies.csv", index=False)

    # F-02 & F-04: Independent Part F numeric consistency validation + raw-evidence resolution matching
    numeric_anomalies = run_part_f_numeric_validation(df_raw_unmod, df_norm)
    _write_csv_output(pd.DataFrame(numeric_anomalies), out_dir / "layer1_numeric_validation_anomalies.csv", index=False)

    observed_num_keys_list = [
        (str(a["report_number"]).strip(), str(a["rule_group"]).strip(), str(a["anomaly_type"]).strip())
        for a in numeric_anomalies
    ]
    observed_num_map: dict[tuple[str, str, str], tuple[str, str]] = {
        (str(a["report_number"]).strip(), str(a["rule_group"]).strip(), str(a["anomaly_type"]).strip()): (
            str(a["tested_raw"]).strip(),
            str(a["failed_raw"]).strip(),
        )
        for a in numeric_anomalies
    }
    observed_num_keys = set(observed_num_keys_list)
    numeric_key_collision = len(observed_num_keys) != len(numeric_anomalies)
    if numeric_key_collision:
        blocking_errors.append(
            f"Numeric anomaly key collision: {len(numeric_anomalies)} anomalies produced only "
            f"{len(observed_num_keys)} unique (report_number, rule_group, anomaly_type) keys; auto-matching disabled."
        )

    numeric_anom_res_present = numeric_anom_res_df is not None
    resolved_num_keys, deferred_num_keys, stale_num_rows = set(), set(), []
    if numeric_anom_res_present and not numeric_key_collision:
        resolved_num_keys, deferred_num_keys, stale_num_rows = validate_numeric_anomaly_resolutions(
            numeric_anom_res_df, observed_num_map
        )
    _write_csv_output(pd.DataFrame(stale_num_rows), out_dir / "layer1_numeric_anomaly_stale_resolutions.csv", index=False)
    unresolved_num_keys = observed_num_keys - resolved_num_keys - deferred_num_keys

    # F-05: Methodological vs descriptive metadata diagnostics
    methodological_meta_diff_fields = sorted({
        r["field"] for r in metadata_diff_rows
        if set(r["differing_metadata_columns"].split("|")) & METHODOLOGICAL_META_COLS
    })
    descriptive_meta_diff_fields = sorted({
        r["field"] for r in metadata_diff_rows
        if set(r["differing_metadata_columns"].split("|")) <= DESCRIPTIVE_META_COLS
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
    matrix_unmapped_fields_n = int(
        unified["decision_status"].str.strip().eq("UNMAPPED_NEEDS_AUDIT").sum()
    )
    unresolved_conflicted_without_resolution = sorted(conflicted_fields - final_resolved_fields - deferred_conflict_fields)

    unresolved_mask = unified.apply(
        lambda row: is_human_review_pending(row["set_assignment"], row["decision_status"])
        or str(row["decision_status"]).strip() == "",
        axis=1,
    )
    unresolved = unified[unresolved_mask]
    _write_csv_output(unresolved, out_dir / "layer1_unresolved_items.csv", index=False)

    # Three-state lock readiness (F-01, F-03, F-04, F-05, F-06)
    technical_validation_passed = (
        len(blocking_errors) == 0
        and len(audit_not_in_raw) == 0
        and len(semantic_anomalies) == 0
    )
    human_review_complete = (
        len(raw_not_in_audit) == 0
        and matrix_unmapped_fields_n == 0
        and len(unresolved_conflicted_fields) == 0
        and len(deferred_conflict_fields) == 0
        and len(unresolved) == 0
        and high_leakage_risk_n == 0
        and len(unresolved_anom_keys) == 0
        and len(deferred_anom_keys) == 0
        and len(stale_gate_rows) == 0
        and len(unresolved_num_keys) == 0
        and len(deferred_num_keys) == 0
        and len(stale_num_rows) == 0
        and len(methodological_meta_diff_fields) == 0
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
        "run_id": run_id,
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
        "matrix_unmapped_fields_n": matrix_unmapped_fields_n,
        "audit_fields_not_in_raw_n": len(audit_not_in_raw),
        "conflict_resolution_file_present": resolution_file_present,
        "conflicted_fields_total_n": len(conflicted_fields),
        "conflicted_fields_final_resolved_n": len(final_resolved_fields),
        "conflicted_fields_deferred_n": len(deferred_conflict_fields),
        "unresolved_conflicted_without_resolution_n": len(unresolved_conflicted_without_resolution),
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
        "dag_expected_values_not_observed_in_raw_n": len(dag_expected_value_warnings),
        "dag_expected_values_not_observed_in_raw": dag_expected_value_warnings,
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
        "gate_anomalies_stale_or_mismatched_n": len(stale_gate_rows),
        "gate_anomalies_unresolved_n": len(unresolved_anom_keys),
        "eligible_blank_summary_is_blocking": False,
        "dag_semantic_rule_anomalies_n": len(semantic_anomalies),
        "part_f_numeric_validation_anomalies_total_n": len(numeric_anomalies),
        "numeric_anomaly_resolution_file_present": numeric_anom_res_present,
        "numeric_anomalies_resolved_n": len(resolved_num_keys),
        "numeric_anomalies_deferred_n": len(deferred_num_keys),
        "numeric_anomalies_stale_or_mismatched_n": len(stale_num_rows),
        "numeric_anomalies_unresolved_n": len(unresolved_num_keys),
        "blocking_errors": blocking_errors,
        "technical_validation_passed": technical_validation_passed,
        "human_review_complete": human_review_complete,
        "ready_for_layer1_lock": ready_for_layer1_lock,
    }
    _write_json_output(report, out_dir / "layer1_merge_audit_report.json")
    return report


def normalize_policy_era_shift_flag(policy_df: pd.DataFrame) -> pd.DataFrame:
    """Normalize omitted era_shift_flag values before policy validation/comparison."""
    if "era_shift_flag" not in policy_df.columns:
        policy_df["era_shift_flag"] = ""
    policy_df["era_shift_flag"] = policy_df["era_shift_flag"].fillna("")
    return policy_df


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

    policy_df = normalize_policy_era_shift_flag(pd.DataFrame(POLICY_RULES_SOURCE))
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

    unified = consolidate_unified_matrix(
        named_cols=named_cols,
        valid_audits=valid_audits,
        conflicted_fields=conflicted_fields,
        resolutions=resolutions,
        final_resolved_fields=final_resolved_fields,
        deferred_conflict_fields=deferred_conflict_fields,
        dag_parent_active=dag_parent_active,
        dag_gate_active=dag_gate_active,
        dag_parent_all=dag_parent_all,
        dag_gate_all=dag_gate_all,
        expected_col_count=621,
    )
    _write_csv_output(unified, OUT_DIR / "layer1_unified_feature_matrix_621.csv", index=False)

    # ==========================================================================
    # STAGE 5: DAG Validation, Active Gate Engine & Independent Numeric Layer
    # ==========================================================================
    gate_anom_res_df = None
    if GATE_ANOMALY_RESOLUTIONS_CSV.exists():
        manifest_inputs.append(validate_source_exists(GATE_ANOMALY_RESOLUTIONS_CSV, "Gate_Anomaly_Resolutions"))
        gate_anom_res_df = pd.read_csv(GATE_ANOMALY_RESOLUTIONS_CSV, dtype=str, keep_default_na=False)

    numeric_anom_res_df = None
    if NUMERIC_ANOMALY_RESOLUTIONS_CSV.exists():
        manifest_inputs.append(validate_source_exists(NUMERIC_ANOMALY_RESOLUTIONS_CSV, "Numeric_Anomaly_Resolutions"))
        numeric_anom_res_df = pd.read_csv(NUMERIC_ANOMALY_RESOLUTIONS_CSV, dtype=str, keep_default_na=False)

    report = run_stage5_audit(
        out_dir=OUT_DIR,
        run_id=RUN_ID,
        df_raw_unmod=df_raw_unmod,
        df_norm=df_norm,
        raw_header=raw_header,
        named_cols=named_cols,
        trailing_empty=trailing_empty,
        row_len_anomalies=row_len_anomalies,
        txt_sha256=txt_sha256,
        raw_set=raw_set,
        raw_not_in_audit=raw_not_in_audit,
        audit_not_in_raw=audit_not_in_raw,
        unified=unified,
        dag_all=dag_all,
        resolution_file_present=resolution_file_present,
        conflicted_fields=conflicted_fields,
        final_resolved_fields=final_resolved_fields,
        deferred_conflict_fields=deferred_conflict_fields,
        unresolved_conflicted_fields=unresolved_conflicted_fields,
        metadata_diff_rows=metadata_diff_rows,
        gate_anom_res_df=gate_anom_res_df,
        numeric_anom_res_df=numeric_anom_res_df,
    )
    blocking_errors = report["blocking_errors"]

    script_path = Path(__file__).resolve()
    output_files = sorted([p for p in OUT_DIR.glob("*") if p.is_file() and p.name != "manifest.json"])
    manifest = {
        "project": "TP-Cause",
        "stage": "Layer 1 Unified Reconciliation (v4.9)",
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


# ==============================================================================
# 52 NEW v4.8 REGRESSION & INTEGRATION TESTS (F-01 through F-08)
# ==============================================================================
def _make_audit_row(field, source_file, temporal_class="pre-event", set_assignment="SET_A_CANDIDATE",
                    elig="ELIGIBLE", form_part="Part E", era_shift_flag="FALSE",
                    decision_status="resolved_set_a", evidence_basis="", rationale_notes="Verified"):
    return {
        "field": field, "form_part": form_part,
        "dependency_parent_active": "", "structural_gate_active": "",
        "dependency_parent_all": "", "structural_gate_all": "",
        "temporal_class": temporal_class, "set_assignment": set_assignment,
        "primary_model_eligibility": elig, "evidence_basis": evidence_basis,
        "era_shift_flag": era_shift_flag, "decision_status": decision_status,
        "rationale_notes": rationale_notes, "temporal_class_source": source_file,
        "source_file": source_file,
    }


def _make_empty_dag():
    df = pd.DataFrame(columns=EXACT_DAG_SCHEMA)
    df["relation_type_norm"] = pd.Series(dtype=str)
    df["gate_operator_norm"] = pd.Series(dtype=str)
    return df


def _make_dag(rows: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(rows, columns=EXACT_DAG_SCHEMA)
    for c in EXACT_DAG_SCHEMA:
        df[c] = df[c].astype(str).str.strip()
    df["relation_type_norm"] = df["relation_type"].str.lower()
    df["gate_operator_norm"] = df["gate_operator"].str.lower()
    return df


def _run_case(tid: str, group: str, fn: Callable[[], None], positive: bool = True) -> dict:
    try:
        fn()
        return {"test_id": tid, "group": group, "type": "positive" if positive else "negative",
                "expected": "PASS", "actual": "PASS", "test_passed": True, "message": ""}
    except Exception as exc:
        return {"test_id": tid, "group": group, "type": "positive" if positive else "negative",
                "expected": "PASS", "actual": "FAIL", "test_passed": False, "message": str(exc)}


def _expect_raises(fn: Callable[[], None], exc_type=Exception):
    try:
        fn()
    except exc_type:
        return
    raise AssertionError(f"Expected {exc_type.__name__} to be raised, but call succeeded.")


def run_v4_8_regression_and_integration_tests() -> dict:
    import tempfile
    results = []
    d_empty: dict[str, list[str]] = {}

    # ------------------------------------------------------------------
    # GROUP 1: Temporal / Stage 4 (F-01) — 6 tests
    # ------------------------------------------------------------------
    def t_f01_1():
        aud = pd.DataFrame([_make_audit_row("F1", "DF_addendum")])
        u = consolidate_unified_matrix(["F1", "F_UNMAPPED"], aud, set(), {}, set(), set(), d_empty, d_empty, d_empty, d_empty, expected_col_count=2)
        row = u[u["field"] == "F_UNMAPPED"].iloc[0]
        assert row["decision_status"] == "UNMAPPED_NEEDS_AUDIT" and row["temporal_class"] == ""

    def t_f01_2():
        aud = pd.DataFrame([
            _make_audit_row("F_CONF", "ABC_v2", "pre-event", "SET_A_CANDIDATE"),
            _make_audit_row("F_CONF", "DF_addendum", "post-event", "SET_C_POST_EVENT", "EXCLUDED"),
        ])
        u = consolidate_unified_matrix(["F_CONF"], aud, {"F_CONF"}, {}, set(), set(), d_empty, d_empty, d_empty, d_empty, expected_col_count=1)
        row = u.iloc[0]
        assert row["set_assignment"] == "CONFLICT_PENDING" and row["decision_status"] == "UNRESOLVED_NO_DECISION" and row["temporal_class"] == ""

    def t_f01_3():
        aud = pd.DataFrame([_make_audit_row("F_BAD", "DF_addendum", temporal_class="", set_assignment="SET_A_CANDIDATE", decision_status="pending_final_lock")])
        _expect_raises(lambda: consolidate_unified_matrix(["F_BAD"], aud, set(), {}, set(), set(), d_empty, d_empty, d_empty, d_empty, expected_col_count=1), ValueError)

    def t_f01_4():
        aud = pd.DataFrame([_make_audit_row("F1", "DF_addendum")])
        u = consolidate_unified_matrix(["F1", "F_UNMAPPED"], aud, set(), {}, set(), set(), d_empty, d_empty, d_empty, d_empty, expected_col_count=2)
        assert u.loc[u["field"] == "F_UNMAPPED", "temporal_class"].iloc[0] == ""  # no fabricated value

    def t_f01_5():
        aud = pd.DataFrame([_make_audit_row("F1", "DF_addendum")])
        _expect_raises(lambda: consolidate_unified_matrix(["F1"], aud, set(), {}, set(), set(), d_empty, d_empty, d_empty, d_empty, expected_col_count=2), ValueError)

    def t_f01_6():
        aud = pd.DataFrame([_make_audit_row("F1", "DF_addendum", "pre-event", "SET_A_CANDIDATE", "ELIGIBLE", decision_status="pending_final_lock")])
        u = consolidate_unified_matrix(["F1"], aud, set(), {}, set(), set(), d_empty, d_empty, d_empty, d_empty, expected_col_count=1)
        assert u.iloc[0]["temporal_class"] == "pre-event" and u.iloc[0]["temporal_class_source"] == "DF_addendum"

    def t_f01_7():
        # UNRESOLVED_NO_DECISION without CONFLICT_PENDING must NOT bypass blank temporal_class check
        aud = pd.DataFrame([_make_audit_row("F_BAD_PAIR", "DF_addendum", temporal_class="", set_assignment="SET_A_CANDIDATE", decision_status="UNRESOLVED_NO_DECISION")])
        _expect_raises(lambda: consolidate_unified_matrix(["F_BAD_PAIR"], aud, set(), {}, set(), set(), d_empty, d_empty, d_empty, d_empty, expected_col_count=1), ValueError)

    for tid, fn, pos in [
        ("F01_T1_unmapped_no_crash", t_f01_1, True),
        ("F01_T2_conflict_pending_no_crash", t_f01_2, True),
        ("F01_T3_final_blank_temporal_rejected", t_f01_3, False),
        ("F01_T4_no_synthetic_temporal_injected", t_f01_4, True),
        ("F01_T5_col_count_mismatch_rejected", t_f01_5, False),
        ("F01_T6_valid_mapped_temporal_preserved", t_f01_6, True),
        ("F01_T7_unresolved_no_decision_without_conflict_pending_rejected", t_f01_7, False),
    ]:
        results.append(_run_case(tid, "F01_Temporal_Stage4", fn, pos))

    # ------------------------------------------------------------------
    # GROUP 2: Part F Numeric (F-02) — 8 tests
    # ------------------------------------------------------------------
    def _num_df(tested: str, failed: str) -> pd.DataFrame:
        return pd.DataFrame([{
            "REPORT_NUMBER": "20200001", "IYEAR": "2020",
            "EMPLOYEE_DRUG_TEST_IND": "YES",
            "NUM_EMPLOYEES_TESTED": tested, "NUM_EMPLOYEES_FAILED": failed,
        }])

    def t_f02_nan():
        df = _num_df("NaN", "0")
        an = run_part_f_numeric_validation(df, df)
        assert any(a["anomaly_type"] == "NON_FINITE_TESTED" for a in an)

    def t_f02_inf():
        df = _num_df("inf", "0")
        an = run_part_f_numeric_validation(df, df)
        assert any(a["anomaly_type"] == "NON_FINITE_TESTED" for a in an)

    def t_f02_ninf():
        df = _num_df("5", "-inf")
        an = run_part_f_numeric_validation(df, df)
        assert any(a["anomaly_type"] == "NON_FINITE_FAILED" for a in an)

    def t_f02_frac():
        df = _num_df("12.5", "1")
        an = run_part_f_numeric_validation(df, df)
        assert any(a["anomaly_type"] == "NON_INTEGER_TESTED" for a in an)

    def t_f02_neg():
        df = _num_df("-1", "0")
        an = run_part_f_numeric_validation(df, df)
        assert any(a["anomaly_type"] == "NEGATIVE_TESTED" for a in an) and not any(a["anomaly_type"] == "FAILED_EXCEEDS_TESTED" for a in an)

    def t_f02_gt():
        df = _num_df("2", "5")
        an = run_part_f_numeric_validation(df, df)
        assert any(a["anomaly_type"] == "FAILED_EXCEEDS_TESTED" for a in an)

    def t_f02_one_blank():
        df = _num_df("3", "")
        an = run_part_f_numeric_validation(df, df)
        assert any(a["anomaly_type"] == "ONE_BLANK_ONE_POPULATED" for a in an)

    def t_f02_float_int_ok():
        df = _num_df("12.0", "0.0")
        an = run_part_f_numeric_validation(df, df)
        assert len(an) == 0

    for tid, fn, pos in [
        ("F02_T1_nan_flagged", t_f02_nan, False),
        ("F02_T2_pos_inf_flagged", t_f02_inf, False),
        ("F02_T3_neg_inf_flagged", t_f02_ninf, False),
        ("F02_T4_fractional_12_5_flagged", t_f02_frac, False),
        ("F02_T5_negative_minus1_flagged", t_f02_neg, False),
        ("F02_T6_failed_exceeds_tested", t_f02_gt, False),
        ("F02_T7_one_blank_one_populated", t_f02_one_blank, False),
        ("F02_T8_integer_as_12_0_accepted", t_f02_float_int_ok, True),
    ]:
        results.append(_run_case(tid, "F02_PartF_Numeric", fn, pos))

    # ------------------------------------------------------------------
    # GROUP 3: Gate Resolution (F-03) — 6 tests
    # ------------------------------------------------------------------
    def _obs_gate(parent_raw="NO", child_raw="YES", anom_stat="OUT_OF_GATE_POPULATED_CHILD_NEEDS_REVIEW"):
        return pd.DataFrame([{
            "report_number": "20190001", "parent": "P1", "child": "C1",
            "observed_parent_raw": parent_raw, "observed_child_raw": child_raw,
            "anomaly_status": anom_stat,
        }])

    def _res_gate(parent_raw="NO", child_raw="YES", anom_type="OUT_OF_GATE_POPULATED_CHILD_NEEDS_REVIEW",
                  hstat="REVIEWED_DOCUMENTED_KEEP_RAW",
                  dec="DOCUMENTED_GATE_ANOMALY; RETAIN_RAW; RETAIN_SET_A_CONDITIONAL_AND_RUNTIME_PARENT_SCOPE_CHECK"):
        return pd.DataFrame([{
            "report_number": "20190001", "parent": "P1", "child": "C1",
            "observed_parent_raw": parent_raw, "observed_child_raw": child_raw,
            "anomaly_type": anom_type, "resolution_decision": dec,
            "evidence_basis": "Reviewed against PHMSA form", "human_review_status": hstat,
            "uncertainty_or_limitation": "Historical record", "reviewer": "AUDITOR",
            "resolution_date": "2026-11-26",
        }])[EXACT_GATE_ANOMALY_RESOLUTION_SCHEMA]

    def t_f03_valid():
        fin, dfd, stale = validate_gate_anomaly_resolutions(_res_gate(), _obs_gate())
        assert ("20190001", "P1", "C1") in fin and len(stale) == 0

    def t_f03_all7_valid():
        # Verify every single one of the 7 real combinations passes
        for hs, decs in COMPATIBLE_GATE_DECISION_MAP.items():
            if hs in FINAL_ANOMALY_REVIEW_STATUSES:
                for dec in decs:
                    fin, _, stale = validate_gate_anomaly_resolutions(_res_gate(hstat=hs, dec=dec), _obs_gate())
                    assert len(fin) == 1 and len(stale) == 0

    def t_f03_bad_anom_type():
        fin, _, stale = validate_gate_anomaly_resolutions(_res_gate(anom_type="DIFFERENT_ANOMALY_TYPE"), _obs_gate())
        assert len(fin) == 0 and len(stale) == 1

    def t_f03_stale_parent_raw():
        fin, _, stale = validate_gate_anomaly_resolutions(_res_gate(parent_raw="OLD_VAL"), _obs_gate(parent_raw="NEW_VAL"))
        assert len(fin) == 0 and len(stale) == 1

    def t_f03_stale_child_raw():
        fin, _, stale = validate_gate_anomaly_resolutions(_res_gate(child_raw="OLD_CHILD"), _obs_gate(child_raw="NEW_CHILD"))
        assert len(fin) == 0 and len(stale) == 1

    def t_f03_incompatible_dec():
        _expect_raises(lambda: validate_gate_anomaly_resolutions(
            _res_gate(hstat="REVIEWED_DOCUMENTED_KEEP_RAW", dec="DOCUMENTED_GATE_ANOMALY; EXCLUDE_CHILD_FROM_PRIMARY_A_B; RETAIN_RAW_AND_ACTIVE_DAG"),
            _obs_gate()
        ), ValueError)

    def t_f03_undoc_form_regime():
        _expect_raises(lambda: validate_gate_anomaly_resolutions(
            _res_gate(hstat="REVIEWED_FORM_REGIME_ARTIFACT_KEEP_RAW", dec="DOCUMENTED_FORM_REGIME_ARTIFACT; RETAIN_RAW_AND_ACTIVE_HARD_GATE"),
            _obs_gate()
        ), ValueError)

    def t_f03_undoc_deferred():
        _expect_raises(lambda: validate_gate_anomaly_resolutions(
            _res_gate(hstat="DEFERRED_NEEDS_REVIEW", dec="DEFER_PENDING_SOURCE_VERIFICATION"),
            _obs_gate()
        ), ValueError)

    for tid, fn, pos in [
        ("F03_T1_valid_gate_resolution_applied", t_f03_valid, True),
        ("F03_T2_all_verified_status_decision_pairs_valid", t_f03_all7_valid, True),
        ("F03_T3_mismatched_anomaly_type_blocked", t_f03_bad_anom_type, False),
        ("F03_T4_stale_parent_raw_blocked", t_f03_stale_parent_raw, False),
        ("F03_T5_stale_child_raw_blocked", t_f03_stale_child_raw, False),
        ("F03_T6_incompatible_status_decision_rejected", t_f03_incompatible_dec, False),
        ("F03_T7_undocumented_form_regime_status_rejected", t_f03_undoc_form_regime, False),
        ("F03_T8_undocumented_deferred_gate_decision_rejected", t_f03_undoc_deferred, False),
        ("F03_T9_whitespace_diff_in_raw_evidence_blocked", lambda: (
            lambda fin, _, stale: (_ for _ in ()).throw(AssertionError("expected stale")) if (len(fin) or len(stale) != 1) else None
        )(*validate_gate_anomaly_resolutions(_res_gate(parent_raw="NO "), _obs_gate(parent_raw="NO"))), False),
    ]:
        results.append(_run_case(tid, "F03_Gate_Resolution", fn, pos))

    # ------------------------------------------------------------------
    # GROUP 4: Numeric Resolution (F-04) — 5 tests
    # ------------------------------------------------------------------
    def _res_num(anom_type="FAILED_EXCEEDS_TESTED", t_raw="2", f_raw="5",
                 hstat="CONFIRMED_DATA_ERROR_KEEP_RAW", dec="flag_data_error_keep_raw"):
        return pd.DataFrame([{
            "report_number": "20200001", "rule_group": "NUM_EMPLOYEES_TESTED/NUM_EMPLOYEES_FAILED",
            "anomaly_type": anom_type, "tested_raw": t_raw, "failed_raw": f_raw,
            "resolution_decision": dec, "evidence_basis": "PHMSA record verified",
            "human_review_status": hstat, "uncertainty_or_limitation": "Raw preserved",
            "reviewer": "AUDITOR", "resolution_date": "2026-11-26",
        }])[EXACT_NUMERIC_ANOMALY_RESOLUTION_SCHEMA]

    def t_f04_valid():
        obs = {("20200001", "NUM_EMPLOYEES_TESTED/NUM_EMPLOYEES_FAILED", "FAILED_EXCEEDS_TESTED"): ("2", "5")}
        fin, _, stale = validate_numeric_anomaly_resolutions(_res_num(), obs)
        assert len(fin) == 1 and len(stale) == 0

    def t_f04_stale_tested():
        obs = {("20200001", "NUM_EMPLOYEES_TESTED/NUM_EMPLOYEES_FAILED", "FAILED_EXCEEDS_TESTED"): ("3", "5")}
        fin, _, stale = validate_numeric_anomaly_resolutions(_res_num(t_raw="2", f_raw="5"), obs)
        assert len(fin) == 0 and len(stale) == 1

    def t_f04_stale_failed():
        obs = {("20200001", "NUM_EMPLOYEES_TESTED/NUM_EMPLOYEES_FAILED", "FAILED_EXCEEDS_TESTED"): ("2", "7")}
        fin, _, stale = validate_numeric_anomaly_resolutions(_res_num(t_raw="2", f_raw="5"), obs)
        assert len(fin) == 0 and len(stale) == 1

    def t_f04_illegal_blank():
        obs = {("20200001", "NUM_EMPLOYEES_TESTED/NUM_EMPLOYEES_FAILED", "FAILED_EXCEEDS_TESTED"): ("2", "5")}
        _expect_raises(lambda: validate_numeric_anomaly_resolutions(_res_num(t_raw="", f_raw="5"), obs), ValueError)

    def t_f04_valid_one_blank():
        obs = {("20200001", "NUM_EMPLOYEES_TESTED/NUM_EMPLOYEES_FAILED", "ONE_BLANK_ONE_POPULATED"): ("3", "")}
        fin, _, stale = validate_numeric_anomaly_resolutions(
            _res_num(anom_type="ONE_BLANK_ONE_POPULATED", t_raw="3", f_raw=""), obs
        )
        assert len(fin) == 1 and len(stale) == 0

    for tid, fn, pos in [
        ("F04_T1_valid_numeric_resolution_applied", t_f04_valid, True),
        ("F04_T2_stale_tested_raw_blocked", t_f04_stale_tested, False),
        ("F04_T3_stale_failed_raw_blocked", t_f04_stale_failed, False),
        ("F04_T4_illegal_blank_raw_rejected", t_f04_illegal_blank, False),
        ("F04_T5_valid_one_blank_resolution_applied", t_f04_valid_one_blank, True),
    ]:
        results.append(_run_case(tid, "F04_Numeric_Resolution", fn, pos))

    # ------------------------------------------------------------------
    # GROUP 5: Metadata (F-05) — 4 tests
    # ------------------------------------------------------------------
    def t_f05_era_diff():
        aud = pd.DataFrame([
            _make_audit_row("F1", "ABC_v2", era_shift_flag="FALSE"),
            _make_audit_row("F1", "DF_addendum", era_shift_flag="TRUE"),
        ])
        u = consolidate_unified_matrix(["F1"], aud, set(), {}, set(), set(), d_empty, d_empty, d_empty, d_empty, expected_col_count=1)
        assert u.iloc[0]["era_shift_flag"] == "METADATA_REVIEW_NEEDED"

    def t_f05_status_diff():
        aud = pd.DataFrame([
            _make_audit_row("F1", "ABC_v2", decision_status="pending_final_lock"),
            _make_audit_row("F1", "DF_addendum", decision_status="resolved_set_a"),
        ])
        u = consolidate_unified_matrix(["F1"], aud, set(), {}, set(), set(), d_empty, d_empty, d_empty, d_empty, expected_col_count=1)
        assert u.iloc[0]["decision_status"] == "METADATA_REVIEW_NEEDED"

    def t_f05_descriptive_form_part_nonblocking():
        aud = pd.DataFrame([
            _make_audit_row("F1", "ABC_v2", form_part="Part E (E11)"),
            _make_audit_row("F1", "DF_addendum", form_part="Part E"),
        ])
        u = consolidate_unified_matrix(["F1"], aud, set(), {}, set(), set(), d_empty, d_empty, d_empty, d_empty, expected_col_count=1)
        assert u.iloc[0]["form_part"] == "Part E (E11) | Part E"
        assert not u.iloc[0].astype(str).str.contains("METADATA_REVIEW_NEEDED").any()

    def t_f05_methodological_diff_blocks_human_review():
        with tempfile.TemporaryDirectory() as td:
            aud = pd.DataFrame([_make_audit_row("F1", "ABC_v2", decision_status="pending_final_lock")])
            u = consolidate_unified_matrix(["F1"], aud, set(), {}, set(), set(), d_empty, d_empty, d_empty, d_empty, expected_col_count=1)
            raw_df = pd.DataFrame([{"F1": "YES", "REPORT_NUMBER": "1", "IYEAR": "2020"}])
            rep = run_stage5_audit(
                Path(td), "T_META", raw_df, raw_df, ["F1"], ["F1"], [], [], "0"*64, {"F1"},
                [], [], u, _make_empty_dag(), False, set(), set(), set(), [],
                [{"field": "F1", "source_file": "ABC_v2", "differing_metadata_columns": "era_shift_flag",
                  "form_part": "Part E", "era_shift_flag": "TRUE", "decision_status": "pending_final_lock"}],
            )
            assert rep["metadata_diff_methodological_fields_n"] == 1
            assert rep["human_review_complete"] is False and rep["lock_stage_status"] == "HUMAN_REVIEW_PENDING"

    for tid, fn, pos in [
        ("F05_T1_era_shift_diff_marked_review_needed", t_f05_era_diff, True),
        ("F05_T2_decision_status_diff_marked_review_needed", t_f05_status_diff, True),
        ("F05_T3_descriptive_form_part_kept_separate", t_f05_descriptive_form_part_nonblocking, True),
        ("F05_T4_methodological_diff_blocks_lock", t_f05_methodological_diff_blocks_human_review, False),
    ]:
        results.append(_run_case(tid, "F05_Metadata", fn, pos))

    # ------------------------------------------------------------------
    # GROUP 6: Deferred Contract (F-06) — 4 tests
    # ------------------------------------------------------------------
    def t_f06_matrix_forces_unresolved_temporal():
        aud = pd.DataFrame([
            _make_audit_row("F_DEF", "ABC_v2", "pre-event", "SET_A_CANDIDATE"),
            _make_audit_row("F_DEF", "DF_addendum", "post-event", "SET_C_POST_EVENT", "EXCLUDED"),
        ])
        res = {"F_DEF": {
            "field": "F_DEF", "conflict_reference": "CONF_F_DEF", "set_assignment": "PENDING_REVIEW",
            "primary_model_eligibility": "EXCLUDED", "temporal_class": "pre-event",
            "rationale": "Need official 2015 PHMSA form", "reviewer": "AUDITOR",
            "resolution_date": "2026-11-26", "decision_status": "deferred_needs_further_evidence",
        }}
        u = consolidate_unified_matrix(["F_DEF"], aud, {"F_DEF"}, res, set(), {"F_DEF"}, d_empty, d_empty, d_empty, d_empty, expected_col_count=1)
        row = u.iloc[0]
        assert row["temporal_class"] == "UNRESOLVED_TEMPORAL_CLASS"
        assert row["set_assignment"] == "CONFLICT_DEFERRED" and row["primary_model_eligibility"] == "EXCLUDED"
        assert "provisional_temporal_hypothesis=pre-event" in row["rationale_notes"]

    def t_f06_forbids_eligible_in_deferred():
        _expect_raises(lambda: validate_conflict_resolution_triple(
            "F_DEF", "pre-event", "SET_A_CANDIDATE", "ELIGIBLE",
            "deferred_needs_further_evidence", "Deferred pending verification"
        ), ValueError)

    def t_f06_forbids_target_in_deferred():
        _expect_raises(lambda: validate_conflict_resolution_triple(
            "CAUSE", "target", "TARGET", "TARGET",
            "deferred_needs_further_evidence", "Deferred pending verification"
        ), ValueError)

    def t_f06_accepts_unresolved_temporal_in_deferred():
        c_set, c_elig = validate_conflict_resolution_triple(
            "F_DEF", "UNRESOLVED_TEMPORAL_CLASS", "PENDING_REVIEW", "EXCLUDED",
            "deferred_needs_further_evidence", "Deferred pending official form check"
        )
        assert c_set == "PENDING_REVIEW" and c_elig == "EXCLUDED"

    for tid, fn, pos in [
        ("F06_T1_deferred_forces_unresolved_temporal_in_matrix", t_f06_matrix_forces_unresolved_temporal, True),
        ("F06_T2_deferred_forbids_eligible_status", t_f06_forbids_eligible_in_deferred, False),
        ("F06_T3_deferred_forbids_target_status", t_f06_forbids_target_in_deferred, False),
        ("F06_T4_deferred_accepts_unresolved_temporal_class", t_f06_accepts_unresolved_temporal_in_deferred, True),
    ]:
        results.append(_run_case(tid, "F06_Deferred", fn, pos))

    # ------------------------------------------------------------------
    # GROUP 7: DAG Semantics (F-07) — 5 tests
    # ------------------------------------------------------------------
    def _dag_row(parent="P", child="C", op="in", ev="YES", rule="P == 'YES'", rt="hard_gate", st="APPROVED_ACTIVE"):
        return {
            "parent": parent, "child": child, "relation_type": rt, "gate_operator": op,
            "gate_expected_values": ev, "gate_rule": rule, "evidence_basis": "Form", "edge_approval_status": st,
        }

    def t_f07_empty_token():
        d = _make_dag([_dag_row(ev="YES||NO", rule="P in {'YES', 'NO'}")])
        errs, _ = validate_dag_semantics(d, {"P", "C"}, pd.DataFrame([{"P": "YES", "C": "1"}]))
        assert any("empty token" in e for e in errs)

    def t_f07_dup_token():
        d = _make_dag([_dag_row(ev="YES|yes", rule="P in {'YES', 'yes'}")])
        errs, _ = validate_dag_semantics(d, {"P", "C"}, pd.DataFrame([{"P": "YES", "C": "1"}]))
        assert any("duplicate tokens" in e for e in errs)

    def t_f07_unobserved_warning_nonblocking():
        d = _make_dag([_dag_row(ev="YES|MAYBE", rule="P in {'YES', 'MAYBE'}")])
        errs, warns = validate_dag_semantics(d, {"P", "C"}, pd.DataFrame([{"P": "YES", "C": "1"}]))
        assert len(errs) == 0 and len(warns) == 1 and warns[0]["unobserved_expected_values"] == ["MAYBE"]

    def t_f07_official_domain_violation():
        d = _make_dag([_dag_row(ev="INVALID_OPT", rule="P == 'INVALID_OPT'")])
        errs, _ = validate_dag_semantics(d, {"P", "C"}, pd.DataFrame([{"P": "YES", "C": "1"}]), approved_value_domains={"P": {"YES", "NO"}})
        assert any("approved PHMSA domain" in e for e in errs)

    def t_f07_official_domain_valid():
        d = _make_dag([_dag_row(ev="YES|NO", rule="P in {'YES', 'NO'}")])
        errs, warns = validate_dag_semantics(d, {"P", "C"}, pd.DataFrame([{"P": "YES", "C": "1"}]), approved_value_domains={"P": {"YES", "NO"}})
        assert len(errs) == 0 and len(warns) == 1  # NO unobserved in 1-row sample -> warning only, not error

    def t_f07_report_key_name():
        with tempfile.TemporaryDirectory() as td:
            aud = pd.DataFrame([_make_audit_row("P", "DF_addendum"), _make_audit_row("C", "DF_addendum")])
            u = consolidate_unified_matrix(["P", "C"], aud, set(), {}, set(), set(), d_empty, d_empty, d_empty, d_empty, expected_col_count=2)
            dag = _make_dag([_dag_row("P", "C", "in", "YES|MAYBE", "P in {'YES', 'MAYBE'}")])
            raw_df = pd.DataFrame([{"P": "YES", "C": "1", "REPORT_NUMBER": "R1", "IYEAR": "2020"}])
            rep = run_stage5_audit(Path(td), "T_F07", raw_df, raw_df, ["P", "C"], ["P", "C"], [], [], "0"*64, {"P", "C"}, [], [], u, dag, False, set(), set(), set(), [], [])
            assert "dag_expected_values_not_observed_in_raw" in rep and rep["dag_expected_values_not_observed_in_raw_n"] == 1
            assert rep["dag_expected_values_not_observed_in_raw"][0]["unobserved_expected_values"] == ["MAYBE"]

    for tid, fn, pos in [
        ("F07_T1_empty_expected_token_rejected", t_f07_empty_token, False),
        ("F07_T2_duplicate_expected_token_rejected", t_f07_dup_token, False),
        ("F07_T3_unobserved_value_nonblocking_warning", t_f07_unobserved_warning_nonblocking, True),
        ("F07_T4_official_domain_violation_blocked", t_f07_official_domain_violation, False),
        ("F07_T5_official_domain_valid_passes", t_f07_official_domain_valid, True),
        ("F07_T6_report_uses_exact_spec_key_name", t_f07_report_key_name, True),
    ]:
        results.append(_run_case(tid, "F07_DAG", fn, pos))

    # ------------------------------------------------------------------
    # GROUP 8: Stage 4 & Stage 5 Integration Tests (F-08) — 14 tests
    # ------------------------------------------------------------------
    def _run_mini_pipeline(
        named_cols, raw_rows, audits_df, dag_df=None,
        conflicted_fields=None, resolutions=None, final_res=None, deferred_res=None,
        meta_diffs=None, gate_res_df=None, num_res_df=None, raw_not_in_audit=None,
    ):
        conflicted_fields = conflicted_fields or set()
        resolutions = resolutions or {}
        final_res = final_res or set()
        deferred_res = deferred_res or set()
        meta_diffs = meta_diffs or []
        raw_not_in_audit = raw_not_in_audit or []
        dag_df = dag_df if dag_df is not None else _make_empty_dag()
        raw_df = pd.DataFrame(raw_rows, dtype=str)
        u = consolidate_unified_matrix(
            named_cols, audits_df, conflicted_fields, resolutions, final_res, deferred_res,
            d_empty, d_empty, d_empty, d_empty, expected_col_count=len(named_cols),
        )
        with tempfile.TemporaryDirectory() as td:
            rep = run_stage5_audit(
                Path(td), "INT_TEST", raw_df, raw_df, named_cols, named_cols, [], [], "0"*64, set(named_cols),
                raw_not_in_audit, [], u, dag_df, bool(resolutions), conflicted_fields, final_res, deferred_res,
                sorted(conflicted_fields - final_res), meta_diffs, gate_anom_res_df=gate_res_df, numeric_anom_res_df=num_res_df,
            )
            assert (Path(td) / "layer1_merge_audit_report.json").exists()
        return u, rep

    # INT 1: Final resolved conflict -> READY_FOR_LAYER1_LOCK
    def t_int_01():
        aud = pd.DataFrame([
            _make_audit_row("F1", "ABC_v2", "pre-event", "SET_A_CANDIDATE"),
            _make_audit_row("F1", "DF_addendum", "post-event", "SET_C_POST_EVENT", "EXCLUDED"),
        ])
        res = {"F1": {
            "field": "F1", "conflict_reference": "CONF_F1", "set_assignment": "SET_A_CANDIDATE",
            "primary_model_eligibility": "ELIGIBLE", "temporal_class": "pre-event",
            "rationale": "Verified pre-event in PHMSA", "reviewer": "REV",
            "resolution_date": "2026-11-26", "decision_status": "resolved_human_review",
        }}
        u, rep = _run_mini_pipeline(["F1"], [{"F1": "1", "REPORT_NUMBER": "R1", "IYEAR": "2020"}], aud,
                                    conflicted_fields={"F1"}, resolutions=res, final_res={"F1"})
        assert rep["ready_for_layer1_lock"] is True and rep["lock_stage_status"] == "READY_FOR_LAYER1_LOCK"
        assert u.iloc[0]["temporal_class_source"] == "Conflict_Resolutions"

    # INT 2: Deferred conflict -> HUMAN_REVIEW_PENDING, temporal=UNRESOLVED_TEMPORAL_CLASS
    def t_int_02():
        aud = pd.DataFrame([
            _make_audit_row("F1", "ABC_v2", "pre-event", "SET_A_CANDIDATE"),
            _make_audit_row("F1", "DF_addendum", "post-event", "SET_C_POST_EVENT", "EXCLUDED"),
        ])
        res = {"F1": {
            "field": "F1", "conflict_reference": "CONF_F1", "set_assignment": "PENDING_REVIEW",
            "primary_model_eligibility": "EXCLUDED", "temporal_class": "pre-event",
            "rationale": "Waiting for 2015 form", "reviewer": "REV",
            "resolution_date": "2026-11-26", "decision_status": "deferred_needs_further_evidence",
        }}
        u, rep = _run_mini_pipeline(["F1"], [{"F1": "1", "REPORT_NUMBER": "R1", "IYEAR": "2020"}], aud,
                                    conflicted_fields={"F1"}, resolutions=res, deferred_res={"F1"})
        assert rep["technical_validation_passed"] is True and rep["human_review_complete"] is False
        assert rep["lock_stage_status"] == "HUMAN_REVIEW_PENDING" and rep["conflicted_fields_deferred_n"] == 1
        assert u.iloc[0]["temporal_class"] == "UNRESOLVED_TEMPORAL_CLASS"

    # INT 3: Unresolved conflict (no resolution row) -> report generated, HUMAN_REVIEW_PENDING
    def t_int_03():
        aud = pd.DataFrame([
            _make_audit_row("F1", "ABC_v2", "pre-event", "SET_A_CANDIDATE"),
            _make_audit_row("F1", "DF_addendum", "post-event", "SET_C_POST_EVENT", "EXCLUDED"),
        ])
        u, rep = _run_mini_pipeline(["F1"], [{"F1": "1", "REPORT_NUMBER": "R1", "IYEAR": "2020"}], aud, conflicted_fields={"F1"})
        assert rep["execution_status"] == "EXECUTION_COMPLETED"
        assert rep["lock_stage_status"] == "HUMAN_REVIEW_PENDING"
        assert rep["unresolved_conflicted_without_resolution_n"] == 1 and rep["matrix_unresolved_temporal_class_n"] == 1

    # INT 4: Unmapped field -> report generated, HUMAN_REVIEW_PENDING
    def t_int_04():
        aud = pd.DataFrame([_make_audit_row("F1", "DF_addendum")])
        u, rep = _run_mini_pipeline(["F1", "F_NEW"], [{"F1": "1", "F_NEW": "X", "REPORT_NUMBER": "R1", "IYEAR": "2020"}],
                                    aud, raw_not_in_audit=["F_NEW"])
        assert rep["execution_status"] == "EXECUTION_COMPLETED" and rep["matrix_unmapped_fields_n"] == 1
        assert rep["human_review_complete"] is False and rep["lock_stage_status"] == "HUMAN_REVIEW_PENDING"

    # INT 5: Unresolved Gate anomaly -> HUMAN_REVIEW_PENDING
    def t_int_05():
        aud = pd.DataFrame([_make_audit_row("P1", "DF_addendum"), _make_audit_row("C1", "DF_addendum")])
        dag = _make_dag([_dag_row("P1", "C1", "in", "YES", "P1 == 'YES'")])
        _, rep = _run_mini_pipeline(["P1", "C1"], [{"P1": "NO", "C1": "VAL", "REPORT_NUMBER": "R1", "IYEAR": "2020"}], aud, dag_df=dag)
        assert rep["dag_record_gate_anomalies_relational_n"] == 1 and rep["gate_anomalies_unresolved_n"] == 1
        assert rep["human_review_complete"] is False

    # INT 6: Valid Gate anomaly resolution -> READY_FOR_LAYER1_LOCK
    def t_int_06():
        aud = pd.DataFrame([_make_audit_row("P1", "DF_addendum"), _make_audit_row("C1", "DF_addendum")])
        dag = _make_dag([_dag_row("P1", "C1", "in", "YES", "P1 == 'YES'")])
        gres = _res_gate(parent_raw="NO", child_raw="VAL")
        gres["report_number"] = "R1"
        _, rep = _run_mini_pipeline(["P1", "C1"], [{"P1": "NO", "C1": "VAL", "REPORT_NUMBER": "R1", "IYEAR": "2020"}],
                                    aud, dag_df=dag, gate_res_df=gres)
        assert rep["gate_anomalies_resolved_n"] == 1 and rep["gate_anomalies_unresolved_n"] == 0
        assert rep["ready_for_layer1_lock"] is True

    # INT 7: Stale Gate resolution (changed raw value) -> NOT auto-applied, HUMAN_REVIEW_PENDING
    def t_int_07():
        aud = pd.DataFrame([_make_audit_row("P1", "DF_addendum"), _make_audit_row("C1", "DF_addendum")])
        dag = _make_dag([_dag_row("P1", "C1", "in", "YES", "P1 == 'YES'")])
        gres = _res_gate(parent_raw="NO", child_raw="OLD_VAL")
        gres["report_number"] = "R1"
        _, rep = _run_mini_pipeline(["P1", "C1"], [{"P1": "NO", "C1": "NEW_VAL", "REPORT_NUMBER": "R1", "IYEAR": "2020"}],
                                    aud, dag_df=dag, gate_res_df=gres)
        assert rep["gate_anomalies_stale_or_mismatched_n"] == 1 and rep["gate_anomalies_unresolved_n"] == 1
        assert rep["human_review_complete"] is False

    # INT 8: Valid Numeric anomaly + matching resolution -> READY_FOR_LAYER1_LOCK
    def t_int_08():
        cols = ["EMPLOYEE_DRUG_TEST_IND", "NUM_EMPLOYEES_TESTED", "NUM_EMPLOYEES_FAILED"]
        aud = pd.DataFrame([_make_audit_row(c, "DF_addendum") for c in cols])
        nres = _res_num("FAILED_EXCEEDS_TESTED", "2", "5")
        _, rep = _run_mini_pipeline(cols, [{"REPORT_NUMBER": "20200001", "IYEAR": "2020", "EMPLOYEE_DRUG_TEST_IND": "YES",
                                            "NUM_EMPLOYEES_TESTED": "2", "NUM_EMPLOYEES_FAILED": "5"}],
                                    aud, num_res_df=nres)
        assert rep["part_f_numeric_validation_anomalies_total_n"] == 1 and rep["numeric_anomalies_resolved_n"] == 1
        assert rep["ready_for_layer1_lock"] is True

    # INT 9: Stale Numeric resolution (changed raw count) -> NOT auto-applied, HUMAN_REVIEW_PENDING
    def t_int_09():
        cols = ["EMPLOYEE_DRUG_TEST_IND", "NUM_EMPLOYEES_TESTED", "NUM_EMPLOYEES_FAILED"]
        aud = pd.DataFrame([_make_audit_row(c, "DF_addendum") for c in cols])
        nres = _res_num("FAILED_EXCEEDS_TESTED", "2", "5")
        _, rep = _run_mini_pipeline(cols, [{"REPORT_NUMBER": "20200001", "IYEAR": "2020", "EMPLOYEE_DRUG_TEST_IND": "YES",
                                            "NUM_EMPLOYEES_TESTED": "2", "NUM_EMPLOYEES_FAILED": "9"}],
                                    aud, num_res_df=nres)
        assert rep["numeric_anomalies_stale_or_mismatched_n"] == 1 and rep["numeric_anomalies_unresolved_n"] == 1
        assert rep["human_review_complete"] is False

    # INT 10: DAG with cycle -> TECHNICAL_VALIDATION_FAILED
    def t_int_10():
        aud = pd.DataFrame([_make_audit_row("A", "DF_addendum"), _make_audit_row("B", "DF_addendum")])
        dag = _make_dag([_dag_row("A", "B", "in", "YES", "A == 'YES'"), _dag_row("B", "A", "in", "YES", "B == 'YES'")])
        _, rep = _run_mini_pipeline(["A", "B"], [{"A": "YES", "B": "YES", "REPORT_NUMBER": "R1", "IYEAR": "2020"}], aud, dag_df=dag)
        assert rep["dag_has_cycle"] is True and rep["technical_validation_passed"] is False
        assert rep["lock_stage_status"] == "TECHNICAL_VALIDATION_FAILED"

    # INT 11: DAG with invalid edge -> TECHNICAL_VALIDATION_FAILED
    def t_int_11():
        aud = pd.DataFrame([_make_audit_row("A", "DF_addendum"), _make_audit_row("B", "DF_addendum")])
        dag = _make_dag([_dag_row("A", "B", "in", "YES||NO", "A in {'YES', 'NO'}")])
        _, rep = _run_mini_pipeline(["A", "B"], [{"A": "YES", "B": "YES", "REPORT_NUMBER": "R1", "IYEAR": "2020"}], aud, dag_df=dag)
        assert rep["technical_validation_passed"] is False and rep["lock_stage_status"] == "TECHNICAL_VALIDATION_FAILED"

    # INT 12: Methodological metadata difference -> HUMAN_REVIEW_PENDING
    def t_int_12():
        aud = pd.DataFrame([
            _make_audit_row("F1", "ABC_v2", era_shift_flag="FALSE"),
            _make_audit_row("F1", "DF_addendum", era_shift_flag="TRUE"),
        ])
        u, rep = _run_mini_pipeline(["F1"], [{"F1": "1", "REPORT_NUMBER": "R1", "IYEAR": "2020"}], aud,
                                    meta_diffs=[{"field": "F1", "source_file": "DF_addendum", "differing_metadata_columns": "era_shift_flag",
                                                 "form_part": "Part E", "era_shift_flag": "TRUE", "decision_status": "resolved_set_a"}])
        assert u.iloc[0]["era_shift_flag"] == "METADATA_REVIEW_NEEDED"
        assert rep["matrix_metadata_review_needed_n"] == 1 and rep["metadata_diff_methodological_fields_n"] == 1
        assert rep["human_review_complete"] is False

    # INT 13: Combined multi-anomaly scenario (gate + numeric NaN + unmapped + conflict) -> full report generated
    def t_int_13():
        cols = ["P1", "C1", "EMPLOYEE_DRUG_TEST_IND", "NUM_EMPLOYEES_TESTED", "NUM_EMPLOYEES_FAILED", "F_UNMAPPED"]
        aud = pd.DataFrame([_make_audit_row(c, "DF_addendum") for c in cols[:-1]])
        dag = _make_dag([_dag_row("P1", "C1", "in", "YES", "P1 == 'YES'")])
        _, rep = _run_mini_pipeline(
            cols,
            [{"P1": "NO", "C1": "VAL", "EMPLOYEE_DRUG_TEST_IND": "YES", "NUM_EMPLOYEES_TESTED": "NaN",
              "NUM_EMPLOYEES_FAILED": "0", "F_UNMAPPED": "Z", "REPORT_NUMBER": "R9", "IYEAR": "2021"}],
            aud, dag_df=dag, raw_not_in_audit=["F_UNMAPPED"],
        )
        assert rep["execution_status"] == "EXECUTION_COMPLETED"
        assert rep["dag_record_gate_anomalies_relational_n"] == 1
        assert rep["part_f_numeric_validation_anomalies_total_n"] == 1
        assert rep["matrix_unmapped_fields_n"] == 1
        assert rep["human_review_complete"] is False and rep["ready_for_layer1_lock"] is False

    # INT 14: Clean run with descriptive form_part diff only -> READY_FOR_LAYER1_LOCK
    def t_int_14():
        aud = pd.DataFrame([
            _make_audit_row("F1", "ABC_v2", form_part="Part E (E11)"),
            _make_audit_row("F1", "DF_addendum", form_part="Part E"),
        ])
        _, rep = _run_mini_pipeline(["F1"], [{"F1": "1", "REPORT_NUMBER": "R1", "IYEAR": "2020"}], aud,
                                    meta_diffs=[{"field": "F1", "source_file": "DF_addendum", "differing_metadata_columns": "form_part",
                                                 "form_part": "Part E", "era_shift_flag": "FALSE", "decision_status": "resolved_set_a"}])
        assert rep["metadata_diff_descriptive_only_fields_n"] == 1
        assert rep["metadata_diff_methodological_fields_n"] == 0
        assert rep["ready_for_layer1_lock"] is True and rep["lock_stage_status"] == "READY_FOR_LAYER1_LOCK"

    for tid, fn, pos in [
        ("INT_01_final_resolved_conflict_ready", t_int_01, True),
        ("INT_02_deferred_conflict_pending_and_unresolved_tc", t_int_02, True),
        ("INT_03_unresolved_conflict_generates_report", t_int_03, True),
        ("INT_04_unmapped_field_generates_report", t_int_04, True),
        ("INT_05_unresolved_gate_anomaly_blocks_lock", t_int_05, True),
        ("INT_06_valid_gate_resolution_passes", t_int_06, True),
        ("INT_07_stale_gate_resolution_blocked", t_int_07, False),
        ("INT_08_valid_numeric_resolution_passes", t_int_08, True),
        ("INT_09_stale_numeric_resolution_blocked", t_int_09, False),
        ("INT_10_dag_cycle_technical_fail", t_int_10, False),
        ("INT_11_dag_invalid_edge_technical_fail", t_int_11, False),
        ("INT_12_methodological_meta_diff_blocks_lock", t_int_12, False),
        ("INT_13_multi_anomaly_full_report", t_int_13, True),
        ("INT_14_descriptive_meta_diff_nonblocking", t_int_14, True),
    ]:
        results.append(_run_case(tid, "F08_Integration_Stage4_5", fn, pos))

    return {
        "suite": "TP-Cause v4.8 regression & integration tests (F-01 through F-08, 57 tests)",
        "total_tests": len(results),
        "positive_tests": sum(r["type"] == "positive" for r in results),
        "negative_tests": sum(r["type"] == "negative" for r in results),
        "passed": sum(bool(r["test_passed"]) for r in results),
        "failed": sum(not bool(r["test_passed"]) for r in results),
        "results": results,
    }


def run_v4_9_additional_tests() -> dict:
    results = []

    def decision_test(test_id, source, field, temporal, assignment, status, rationale=""):
        try:
            validate_decision_triple(source, field, temporal, assignment, status, rationale)
            if assignment == "SET_A_CONDITIONAL" and is_human_review_pending(assignment, status):
                raise AssertionError(f"{field}: reviewed conditional status must not remain human-review pending")
            results.append({"test_id": test_id, "type": "positive", "expected": "PASS", "actual": "PASS", "test_passed": True, "message": ""})
        except Exception as exc:
            results.append({"test_id": test_id, "type": "positive", "expected": "PASS", "actual": "FAIL", "test_passed": False, "message": str(exc)})

    decision_test("V49_J_PART_EXCLUSION", "Batch1_GJKEH", "PART_J_FIELD_EXAMPLE", "pre-event_cause_gated", "EXCLUDE", "resolved_exclude_target_dependent_reporting_gate", "Part J reporting eligibility depends on post-event CAUSE and ITEM_INVOLVED; exclude all 95 fields from Primary A/B.")
    decision_test("V49_UPSTREAM_VALVE_EXCLUSION", "DF_addendum", "UPSTREAM_VALVE_TYPE_IND", "temporally_unresolved", "EXCLUDE_FROM_PRIMARY_A_B", "resolved_exclude_reporting_lifecycle_uncertainty", "Reporting lifecycle timing is unresolved.")
    decision_test("V49_DOWNSTREAM_VALVE_EXCLUSION", "DF_addendum", "DOWNSTREAM_VALVE_TYPE_IND", "temporally_unresolved", "EXCLUDE_FROM_PRIMARY_A_B", "resolved_exclude_reporting_lifecycle_uncertainty", "Reporting lifecycle timing is unresolved.")
    decision_test("V49_EXTRA_THICK_WALL_EXCLUSION", "DF_addendum", "EXTRA_THICK_WALL_IND", "pre-event", "EXCLUDE_FROM_PRIMARY_A_B", "resolved_exclude_reverse_sparsity", "Reverse sparsity makes the field temporally untestable.")
    decision_test("V49_PHMSA_RESTRICTION_EXCLUSION", "DF_addendum", "PHMSA_RESTRICTION_IND", "pre-event", "EXCLUDE_FROM_PRIMARY_A_B", "resolved_exclude_high_sparsity", "Sparse categories and zero-count folds.")
    decision_test("V49_EXCESSIVE_DEBRIS_EXCLUSION", "DF_addendum", "EXCESSIVE_DEBRIS_IND", "pre-event", "EXCLUDE_FROM_PRIMARY_A_B", "resolved_exclude_high_sparsity", "High sparsity; retain raw only.")

    conditional_fields = [
        "DIAMETER_CHANGE_IND", "UNSUITABLE_MAINLINE_IND", "TIGHT_MITERED_IND",
        "OTHER_RESTRICTIONS_IND", "OTHER_INSPECTION_IND", "LOW_OP_PRESSURE_IND",
        "LOW_FLOW_IND", "OTHER_COMPLICATIONS_IND",
    ]
    for field in conditional_fields:
        decision_test(
            "V49_CONDITIONAL_" + field, "DF_addendum", field, "pre-event",
            "SET_A_CONDITIONAL", "conditional_gate_reviewed_impl_constraints",
            "Parent Gate reviewed; downstream encoding remains conditional and conservative.",
        )

    try:
        policy_df = normalize_policy_era_shift_flag(pd.DataFrame(POLICY_RULES_SOURCE))
        if len(policy_df) != 6 or policy_df["era_shift_flag"].isna().any():
            raise AssertionError("Expected six policy rows and no NaN era_shift_flag values.")
        incompat = policy_df.loc[policy_df["field"] == "INCOMPAT_COMMOD_IND", "era_shift_flag"]
        if len(incompat) != 1 or incompat.iloc[0] != "TRUE":
            raise AssertionError("INCOMPAT_COMMOD_IND must retain era_shift_flag=TRUE.")
        other = policy_df.loc[policy_df["field"] != "INCOMPAT_COMMOD_IND", "era_shift_flag"]
        if len(other) != 5 or not (other == "").all():
            raise AssertionError("The other five policy rows must normalize to empty string.")
        results.append({"test_id": "V49_POLICY_ERA_SHIFT_NAN_REGRESSION", "type": "positive", "expected": "PASS", "actual": "PASS", "test_passed": True, "message": ""})
    except Exception as exc:
        results.append({"test_id": "V49_POLICY_ERA_SHIFT_NAN_REGRESSION", "type": "positive", "expected": "PASS", "actual": "FAIL", "test_passed": False, "message": str(exc)})

    gate_cases = [
        ("V49_E7_BLANK_PARENT_UNKNOWN", "", "", "NO", "GATE_UNKNOWN_PARENT"),
        ("V49_E8_BLANK_PARENT_UNKNOWN", "", "", "YES", "GATE_UNKNOWN_PARENT"),
        ("V49_E8_INVALID_PARENT_UNKNOWN", "MAYBE", "", "YES", "GATE_UNKNOWN_PARENT"),
        ("V49_E7_OUT_OF_GATE", "YES", "YES", "NO", "NOT_APPLICABLE_OUT_OF_GATE"),
        ("V49_E7_ELIGIBLE_BLANK_CHILD", "NO", "", "NO", "UNCHECKED_OR_UNREPORTED_ELIGIBLE"),
        ("V49_E8_ELIGIBLE_YES_CHILD", "YES", "YES", "YES", "YES"),
        ("V49_CHILD_UNRECOGNIZED_NOT_NO", "NO", "NO", "NO", "CHILD_UNKNOWN_VALUE"),
    ]
    for test_id, parent, child, eligible, expected in gate_cases:
        try:
            actual = derive_conditional_child_state(parent, child, eligible)
            if actual != expected:
                raise AssertionError(f"expected {expected}, got {actual}")
            results.append({"test_id": test_id, "type": "positive", "expected": expected, "actual": actual, "test_passed": True, "message": ""})
        except Exception as exc:
            results.append({"test_id": test_id, "type": "positive", "expected": expected, "actual": "FAIL", "test_passed": False, "message": str(exc)})

    return {
        "suite": "TP-Cause v4.9 additive decision, metadata, and E7/E8 gate-state tests",
        "total_tests": len(results),
        "positive_tests": len(results),
        "negative_tests": 0,
        "passed": sum(bool(r["test_passed"]) for r in results),
        "failed": sum(not bool(r["test_passed"]) for r in results),
        "results": results,
    }


def run_all_v4_9_unit_tests() -> dict:
    src_suite = run_validator_unit_tests()
    v49_suite = run_v4_9_additional_tests()
    cr_suite = run_conflict_resolution_unit_tests()
    v48_suite = run_v4_8_regression_and_integration_tests()
    all_results = src_suite["results"] + v49_suite["results"] + cr_suite["results"] + v48_suite["results"]
    script_path = Path(__file__).resolve()
    return {
        "suite": "TP-Cause v4.9 full unit & integration validator suite (34 baseline source + 22 additive v4.9 + 22 CR-01 + 57 F01-F08)",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "script_name": script_path.name,
        "script_bytes": script_path.stat().st_size,
        "script_sha256": sha256_file(script_path),
        "total_tests": len(all_results),
        "positive_tests": src_suite["positive_tests"] + v49_suite["positive_tests"] + cr_suite["positive_tests"] + v48_suite["positive_tests"],
        "negative_tests": src_suite["negative_tests"] + v49_suite["negative_tests"] + cr_suite["negative_tests"] + v48_suite["negative_tests"],
        "passed": src_suite["passed"] + v49_suite["passed"] + cr_suite["passed"] + v48_suite["passed"],
        "failed": src_suite["failed"] + v49_suite["failed"] + cr_suite["failed"] + v48_suite["failed"],
        "sub_suites": {
            "source_decision_validator_34_unchanged": {k: v for k, v in src_suite.items() if k != "results"},
            "v4_9_additive_decision_metadata_gate_22": {k: v for k, v in v49_suite.items() if k != "results"},
            "conflict_resolution_validator_22": {k: v for k, v in cr_suite.items() if k != "results"},
            "v4_9_regression_and_integration_57": {k: v for k, v in v48_suite.items() if k != "results"},
        },
        "results": all_results,
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="TP-Cause Layer 1 reconciliation v4.9")
    parser.add_argument("--self-test", action="store_true", help="Run all 134 unit & integration tests and exit")
    parser.add_argument("--test-report", default=None, help="Optional absolute path outside the repository; default is an isolated report under TP_CAUSE_OUTPUT_ROOT")
    args = parser.parse_args()
    test_report = run_all_v4_9_unit_tests()
    test_report_path = _publish_self_test_report(test_report, args.test_report, "tp_cause_v4_9_selftest")
    print("SELF_TEST_REPORT:", test_report_path)
    print(json.dumps({k: v for k, v in test_report.items() if k != "results"}, indent=2))
    if test_report["failed"]:
        raise SystemExit(f"Validator unit tests failed: {test_report['failed']}")
    if not args.self_test:
        main()
