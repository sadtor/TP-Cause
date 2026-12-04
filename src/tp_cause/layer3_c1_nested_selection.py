"""C1: nested Train-only calibrated OOF selection and top-label ECE."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any, Mapping, Sequence

from . import io_guard
from .layer3_baseline import (
    GATE_PARENT_FIELDS, MODEL_FEATURE_FIELDS, PARTITION_COUNTS,
    _encode, _fit_encoder, _fit_logistic, _validation_split, load_dataset,
)
from .layer3_calibration import TEMPERATURE_GRID, fit_temperature, temperature_scale
from .layer3_model_upgrade import _predict_linear
from .layer3_model_upgrade_v1_2 import (
    _classification_metrics, _fit_new_estimator, _normalize_probability_row,
    _predict_new_estimator,
)

SPECIFICATION = "TP-Cause Layer 3 C1 Nested Train-Only Calibrated OOF Selection v1.3"
OUTER_YEARS = (2015, 2016, 2017)
EXPECTED_INNER_N = {2015: 142, 2016: 291, 2017: 387}
EXPECTED_OUTER_N = {2015: 149, 2016: 96, 2017: 126}
EXPECTED_OUTER_TOTAL = 371
EXPECTED_OOF_TOTAL = 513
TIE_TOLERANCE = 0.005
ECE_BIN_COUNT = 10

CANDIDATE_MODELS = (
    "multinomial_logistic", "random_forest", "xgboost", "lightgbm", "catboost",
)
DISPLAY_NAMES = {
    "multinomial_logistic": "Multinomial Logistic",
    "random_forest": "Random Forest",
    "xgboost": "XGBoost",
    "lightgbm": "LightGBM",
    "catboost": "CatBoost",
}
DIAGNOSTIC_REFERENCES = {
    "empirical_prior": "unweighted_raw",
    "class_balanced_multinomial_logistic": "weighted_prior_corrected",
    "nonlinear_tree_ensemble": "weighted_prior_corrected",
}


def _fit_temperature_record(y: Sequence[int], probabilities: Sequence[Sequence[float]]) -> dict[str, Any]:
    """Fit only through the shared locked calibration module and expose grid-boundary flags."""
    temperature = fit_temperature(y, probabilities)
    return {
        "n": len(y),
        "temperature": temperature,
        "lower_grid_boundary_hit": temperature == TEMPERATURE_GRID[0],
        "upper_grid_boundary_hit": temperature == TEMPERATURE_GRID[-1],
        "grid_min": TEMPERATURE_GRID[0],
        "grid_max": TEMPERATURE_GRID[-1],
        "grid_count": len(TEMPERATURE_GRID),
    }


def _fit_nested_temperature_for_year(
    outer_year: int,
    membership: Sequence[Mapping[str, Any]],
    probabilities: Sequence[Sequence[float]],
) -> tuple[dict[str, Any], list[int], list[int]]:
    """Return T fitted on prior-year inner OOF rows, never on outer-year labels."""
    if len(membership) != len(probabilities):
        raise ValueError("OOF membership and probability rows are not aligned")
    inner_indices = [
        i for i, row in enumerate(membership)
        if 2014 <= int(row["IYEAR"]) < outer_year
    ]
    outer_indices = [
        i for i, row in enumerate(membership)
        if int(row["IYEAR"]) == outer_year
    ]
    expected_years = set(range(2014, outer_year))
    observed_years = {int(membership[i]["IYEAR"]) for i in inner_indices}
    if observed_years != expected_years:
        raise ValueError(f"outer year {outer_year}: inner OOF years are incomplete")
    if len(inner_indices) != EXPECTED_INNER_N[outer_year]:
        raise ValueError(f"outer year {outer_year}: inner OOF count mismatch")
    if len(outer_indices) != EXPECTED_OUTER_N[outer_year]:
        raise ValueError(f"outer year {outer_year}: outer OOF count mismatch")
    if any(int(membership[i]["IYEAR"]) >= outer_year for i in inner_indices):
        raise ValueError("outer-year label leakage detected in inner temperature fit")
    inner_y = [int(membership[i]["CAUSE_INDEX"]) for i in inner_indices]
    inner_probabilities = [probabilities[i] for i in inner_indices]
    return _fit_temperature_record(inner_y, inner_probabilities), inner_indices, outer_indices


def _ece(y: Sequence[int], probabilities: Sequence[Sequence[float]]) -> dict[str, Any]:
    """Top-label confidence ECE using ten equal-width bins on [0, 1]."""
    if not y or len(y) != len(probabilities):
        raise ValueError("ECE requires aligned, nonempty targets and probabilities")
    counts = [0] * ECE_BIN_COUNT
    correct = [0] * ECE_BIN_COUNT
    confidence_sums = [0.0] * ECE_BIN_COUNT
    for target, raw_row in zip(y, probabilities):
        row = _normalize_probability_row(raw_row)
        if int(target) < 0 or int(target) >= len(row):
            raise ValueError("ECE target is outside the fixed class vector")
        prediction = max(range(len(row)), key=lambda index: row[index])
        confidence = max(row)
        bin_index = min(int(confidence * ECE_BIN_COUNT), ECE_BIN_COUNT - 1)
        counts[bin_index] += 1
        correct[bin_index] += int(prediction == int(target))
        confidence_sums[bin_index] += confidence
    bins = []
    ece = 0.0
    n = len(y)
    for index in range(ECE_BIN_COUNT):
        lower = index / ECE_BIN_COUNT
        upper = (index + 1) / ECE_BIN_COUNT
        count = counts[index]
        accuracy = correct[index] / count if count else None
        mean_confidence = confidence_sums[index] / count if count else None
        if count:
            ece += (count / n) * abs(accuracy - mean_confidence)
        bins.append({
            "bin": index + 1,
            "lower_inclusive": lower,
            "upper_exclusive": (upper if index < ECE_BIN_COUNT - 1 else None),
            "upper_inclusive_for_final_bin": index == ECE_BIN_COUNT - 1,
            "count": count,
            "accuracy": accuracy,
            "mean_confidence": mean_confidence,
        })
    return {"n": n, "ece": ece, "bin_count": ECE_BIN_COUNT, "bins": bins}


def _rank_candidates(metrics: Mapping[str, Mapping[str, float]]) -> list[dict[str, Any]]:
    """Rank by Log Loss; resolve each <=0.005 band against its best remaining loss."""
    remaining = set(CANDIDATE_MODELS)
    ranking: list[dict[str, Any]] = []
    rank = 1
    group_id = 0
    for name in remaining:
        if name not in metrics:
            raise ValueError(f"missing selection metrics for {name}")
    while remaining:
        anchor = min(float(metrics[name]["log_loss"]) for name in remaining)
        group = [
            name for name in remaining
            if float(metrics[name]["log_loss"]) - anchor <= TIE_TOLERANCE + 1e-12
        ]
        group.sort(key=lambda name: (
            -float(metrics[name]["macro_f1"]),
            -float(metrics[name]["balanced_accuracy"]),
            float(metrics[name]["multiclass_brier_sum_over_classes"]),
            DISPLAY_NAMES[name].casefold(),
        ))
        group_id += 1
        for name in group:
            item = {
                "rank": rank,
                "tie_group": group_id,
                "tie_break_applied": len(group) > 1,
                "model": name,
                "display_name": DISPLAY_NAMES[name],
                **{key: float(metrics[name][key]) for key in (
                    "log_loss", "macro_f1", "balanced_accuracy",
                    "multiclass_brier_sum_over_classes",
                )},
            }
            ranking.append(item)
            rank += 1
        remaining.difference_update(group)
    return ranking


def _assert_metrics_match(observed: Mapping[str, Any], expected: Mapping[str, Any],
                          *, label: str) -> None:
    for key in ("log_loss", "macro_f1", "balanced_accuracy",
                "multiclass_brier_sum_over_classes"):
        if key not in observed or key not in expected:
            raise ValueError(f"{label}: missing reproducibility metric {key}")
        if not math.isclose(float(observed[key]), float(expected[key]),
                            rel_tol=1e-9, abs_tol=1e-10):
            raise ValueError(f"{label}: deterministic refit mismatch for {key}")


def run_c1(input_dir: str | Path, v1_2_result: Mapping[str, Any],
           *, v1_2_input_sha256: str) -> dict[str, Any]:
    """Build C1 from v1.2 Train OOF plus deterministic final-model probability refits."""
    data = load_dataset(input_dir, enforce_locked_counts=True)
    records = data["records"]
    train = [row for row in records if row["partition"] == "Train"]
    validation = [row for row in records if row["partition"] == "Validation"]
    probability_eval, _ = _validation_split(validation)
    if len(train) != 985 or len(probability_eval) != 196:
        raise ValueError("C1 locked Train/Validation counts failed")
    if len(MODEL_FEATURE_FIELDS) != 12 or "CROSSING" in MODEL_FEATURE_FIELDS:
        raise ValueError("C1 requires the unchanged twelve-field predictor space")
    if set(MODEL_FEATURE_FIELDS).intersection(GATE_PARENT_FIELDS):
        raise ValueError("C1 model feature space includes a protected gate parent")
    if len(v1_2_result.get("final_feature_names", ())) != 75:
        raise ValueError("C1 requires the locked 75 encoded features")
    if list(v1_2_result.get("feature_fields", ())) != list(MODEL_FEATURE_FIELDS):
        raise ValueError("C1 v1.2 feature-field identity mismatch")

    oof = v1_2_result["oof"]
    membership = oof["report_number_membership"]
    if len(membership) != EXPECTED_OOF_TOTAL or oof["observed_n"] != EXPECTED_OOF_TOTAL:
        raise ValueError("C1 requires exactly 513 unique Train OOF rows")
    if len({row["REPORT_NUMBER"] for row in membership}) != EXPECTED_OOF_TOTAL:
        raise ValueError("C1 OOF REPORT_NUMBER membership is duplicated")
    train_by_key = {row["key"]: row for row in train}
    expected_keys = {row["key"] for row in train if 2014 <= row["year"] <= 2017}
    observed_keys = {row["REPORT_NUMBER"] for row in membership}
    if observed_keys != expected_keys:
        raise ValueError("C1 OOF membership differs from locked Train 2014–2017 rows")
    for item in membership:
        source = train_by_key[item["REPORT_NUMBER"]]
        if int(item["IYEAR"]) != int(source["year"]) or int(item["CAUSE_INDEX"]) != int(source["y"]):
            raise ValueError("C1 OOF membership target/year does not reconcile to Train source")

    y_oof = [int(row["CAUSE_INDEX"]) for row in membership]
    raw_oof = oof["predictions"]
    for name in CANDIDATE_MODELS:
        if name not in raw_oof or "unweighted_raw" not in raw_oof[name]:
            raise ValueError(f"C1 missing unweighted raw OOF predictions for {name}")
        if len(raw_oof[name]["unweighted_raw"]) != EXPECTED_OOF_TOTAL:
            raise ValueError(f"C1 OOF probability count mismatch for {name}")

    nested_temperatures: dict[str, Any] = {}
    nested_metrics: dict[str, Any] = {}
    nested_raw_by_model: dict[str, list[list[float]]] = {}
    nested_calibrated_by_model: dict[str, list[list[float]]] = {}
    for name in CANDIDATE_MODELS:
        model_raw = raw_oof[name]["unweighted_raw"]
        nested_temperatures[name] = {}
        nested_metrics[name] = {"by_outer_year": {}}
        nested_raw: list[list[float]] = []
        nested_calibrated: list[list[float]] = []
        for outer_year in OUTER_YEARS:
            temperature_info, inner_indices, outer_indices = _fit_nested_temperature_for_year(
                outer_year, membership, model_raw
            )
            temperature = float(temperature_info["temperature"])
            outer_y = [y_oof[i] for i in outer_indices]
            outer_raw = [model_raw[i] for i in outer_indices]
            outer_calibrated = [
                temperature_scale(row, temperature) for row in outer_raw
            ]
            if any(int(membership[i]["IYEAR"]) != outer_year for i in outer_indices):
                raise ValueError("outer scoring rows do not match the held-out year")
            nested_temperatures[name][str(outer_year)] = {
                **temperature_info,
                "inner_oof_years": list(range(2014, outer_year)),
                "inner_oof_n": len(inner_indices),
                "outer_oof_year": outer_year,
                "outer_oof_n": len(outer_indices),
                "outer_year_labels_used_for_temperature_fit": False,
            }
            nested_metrics[name]["by_outer_year"][str(outer_year)] = _classification_metrics(
                outer_y, outer_calibrated
            )
            nested_raw.extend(outer_raw)
            nested_calibrated.extend(outer_calibrated)
        if len(nested_raw) != EXPECTED_OUTER_TOTAL:
            raise ValueError(f"C1 nested outer OOF total mismatch for {name}")
        nested_raw_by_model[name] = nested_raw
        nested_calibrated_by_model[name] = nested_calibrated
        nested_metrics[name]["aggregate_2015_2017"] = _classification_metrics(
            [int(row["CAUSE_INDEX"]) for row in membership if int(row["IYEAR"]) in OUTER_YEARS],
            nested_calibrated,
        )

    aggregate_metrics = {
        name: nested_metrics[name]["aggregate_2015_2017"] for name in CANDIDATE_MODELS
    }
    ranking = _rank_candidates(aggregate_metrics)
    selected_top2 = [item["model"] for item in ranking[:2]]

    # Final temperatures are fitted only after top-two selection is fixed, using all 513 Train OOF rows.
    final_temperatures: dict[str, Any] = {}
    for name in CANDIDATE_MODELS:
        final_temperatures[name] = _fit_temperature_record(y_oof, raw_oof[name]["unweighted_raw"])

    # Refit the unchanged final models to recover row-level probabilities for ECE.
    final_encoder, feature_names = _fit_encoder(train)
    if feature_names != list(v1_2_result["final_feature_names"]) or len(feature_names) != 75:
        raise ValueError("C1 deterministic final encoder differs from the v1.2 locked encoder")
    x_train = [_encode(row, final_encoder, feature_names) for row in train]
    y_train = [int(row["y"]) for row in train]
    final_models: dict[str, Any] = {}
    for name in CANDIDATE_MODELS:
        if name == "multinomial_logistic":
            final_models[name] = _fit_logistic(x_train, y_train, len(feature_names))
        else:
            final_models[name] = _fit_new_estimator(name, x_train, y_train)

    eval_rows: dict[str, list[dict[str, Any]]] = {
        "Validation_probability_eval_196": probability_eval,
        "Test_1": [row for row in records if row["partition"] == "Test_1"],
        "Test_2": [row for row in records if row["partition"] == "Test_2"],
        "Partial_2026": [row for row in records if row["partition"] == "Partial_2026"],
    }
    for partition, expected_n in (
        ("Test_1", PARTITION_COUNTS["Test_1"]),
        ("Test_2", PARTITION_COUNTS["Test_2"]),
        ("Partial_2026", PARTITION_COUNTS["Partial_2026"]),
    ):
        if len(eval_rows[partition]) != expected_n:
            raise ValueError(f"C1 {partition} row count mismatch")

    ece_partitions: dict[str, Any] = {}
    outer_y = [
        int(row["CAUSE_INDEX"]) for row in membership
        if int(row["IYEAR"]) in OUTER_YEARS
    ]
    ece_partitions["Nested_Outer_OOF_2015_2017"] = {}
    for name in CANDIDATE_MODELS:
        ece_partitions["Nested_Outer_OOF_2015_2017"][name] = {
            "n": EXPECTED_OUTER_TOTAL,
            "pre_calibration": _ece(outer_y, nested_raw_by_model[name]),
            "post_calibration": _ece(outer_y, nested_calibrated_by_model[name]),
            "calibration": "outer-year-specific T_t fitted only on earlier-year inner OOF predictions",
        }

    final_probability_cache: dict[str, dict[str, list[list[float]]]] = {}
    for partition, rows in eval_rows.items():
        targets = [int(row["y"]) for row in rows]
        ece_partitions[partition] = {}
        for name in CANDIDATE_MODELS:
            x_rows = [_encode(row, final_encoder, feature_names) for row in rows]
            model = final_models[name]
            if name == "multinomial_logistic":
                raw = [_predict_linear(model, vector) for vector in x_rows]
            else:
                raw = _predict_new_estimator(model, x_rows)
            raw = [_normalize_probability_row(row) for row in raw]
            observed_metrics = _classification_metrics(targets, raw)
            if partition == "Validation_probability_eval_196":
                expected_metrics = v1_2_result["validation_probability_evaluation"][name]["unweighted_raw"]
            else:
                expected_metrics = v1_2_result["evaluation"][partition][name]["unweighted_raw"]
            _assert_metrics_match(
                observed_metrics, expected_metrics,
                label=f"{partition}/{name} deterministic final-model refit",
            )
            calibrated = [
                temperature_scale(row, float(final_temperatures[name]["temperature"]))
                for row in raw
            ]
            ece_partitions[partition][name] = {
                "n": len(rows),
                "pre_calibration": _ece(targets, raw),
                "post_calibration": _ece(targets, calibrated),
                "calibration": "final T fitted on all 513 Train-only OOF predictions; descriptive evaluation only",
            }
            final_probability_cache.setdefault(partition, {})[name] = raw

    diagnostic_metrics: dict[str, Any] = {}
    for name, branch in DIAGNOSTIC_REFERENCES.items():
        diagnostic_metrics[name] = {
            "role": "diagnostic reference only; excluded from Top-2 candidate set",
            "branch": branch,
            "train_oof_513_metrics": oof["evaluation"][name][branch],
        }

    return {
        "specification": SPECIFICATION,
        "version": "1.3-C1",
        "seed": 42,
        "source_v1_2_json_sha256": v1_2_input_sha256,
        "partition_counts": dict(v1_2_result["partition_counts"]),
        "feature_contract": {
            "raw_ready_fields": 13,
            "model_predictor_fields": list(MODEL_FEATURE_FIELDS),
            "model_predictor_field_count": len(MODEL_FEATURE_FIELDS),
            "encoded_feature_count": len(feature_names),
            "encoded_feature_names_sha256": v1_2_result["final_feature_names_sha256"],
            "crossing_in_model_X": False,
            "gate_parent_fields_in_model_X": [],
            "design_candidate_promotion": False,
        },
        "nested_design": {
            "fit_scope": "Train 2010–2017 only",
            "outer_years": list(OUTER_YEARS),
            "outer_training_n": {"2015": 614, "2016": 763, "2017": 859},
            "inner_oof_n": {str(k): v for k, v in EXPECTED_INNER_N.items()},
            "outer_oof_n": {str(k): v for k, v in EXPECTED_OUTER_N.items()},
            "outer_oof_total": EXPECTED_OUTER_TOTAL,
            "inner_predictions": "raw expanding-window OOF predictions from years 2014 through t-1",
            "outer_labels_used_for_model_fit_or_temperature_fit": False,
            "validation_test_partitions_used_for_selection_or_temperature_fit": [],
            "temperature_module": "tp_cause.layer3_calibration.fit_temperature",
            "temperature_grid": list(TEMPERATURE_GRID),
            "temperature_transform": "softmax(log(max(1e-15, p)) / T)",
        },
        "candidate_models": list(CANDIDATE_MODELS),
        "nested_temperatures_by_model_and_outer_year": nested_temperatures,
        "nested_outer_oof_metrics": nested_metrics,
        "top2_selection_rule": {
            "primary": "minimum aggregate nested calibrated outer OOF Log Loss",
            "tie_tolerance": TIE_TOLERANCE,
            "tie_grouping": "each group is anchored to its lowest remaining Log Loss; candidates within 0.005 of that anchor are resolved by Macro-F1 descending, Balanced Accuracy descending, multiclass Brier ascending, then alphabetical display name",
            "secondary_order": [
                "macro_f1_descending", "balanced_accuracy_descending",
                "multiclass_brier_ascending", "alphabetical_display_name",
            ],
            "selection_scope": "Nested Outer OOF 2015–2017 only (371 rows)",
            "selected_top2_models": selected_top2,
            "full_ranking": ranking,
            "validation_or_test_metrics_used_for_selection": False,
        },
        "final_temperatures": final_temperatures,
        "ece": {
            "definition": "top-label confidence ECE; 10 equal-width bins on [0,1]; sum_b (n_b/N)*abs(accuracy_b-mean_confidence_b)",
            "bin_count": ECE_BIN_COUNT,
            "partitions": ece_partitions,
            "evaluation_partitions_used_for_selection": [],
        },
        "diagnostic_reference_models": diagnostic_metrics,
        "integrity": {
            "oof_rows": EXPECTED_OOF_TOTAL,
            "nested_outer_oof_rows": EXPECTED_OUTER_TOTAL,
            "nested_outer_oof_unique_report_numbers": EXPECTED_OUTER_TOTAL,
            "validation_probability_eval_rows": len(probability_eval),
            "final_model_refit_reproduced_v1_2_raw_metrics": True,
            "v1_0_v1_1_v1_2_outputs_modified": False,
        },
    }


def write_c1_result(result: Mapping[str, Any], output_path: str | Path,
                    *, layer2_input_dir: str | Path) -> None:
    root = Path(layer2_input_dir).resolve(strict=True)
    path = Path(output_path).expanduser()
    if not path.is_absolute():
        path = path.absolute()
    try:
        path.relative_to(root)
    except ValueError:
        pass
    else:
        raise ValueError("C1 result destination must be outside the immutable Layer 2 input directory")
    payload = (json.dumps(result, ensure_ascii=False, sort_keys=True,
                          indent=2, allow_nan=False) + "\n").encode("utf-8")
    io_guard.safe_write_output(
        path, payload, allowed_output_root=path.parent,
        repository_root=Path(__file__).resolve().parents[2],
    )
