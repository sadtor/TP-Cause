"""Layer 3 Model Upgrade v1.2: annual expanding-window OOF and four CPU tree families."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import sys
from collections import Counter
from importlib.metadata import version
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
from catboost import CatBoostClassifier
from lightgbm import LGBMClassifier
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier

from . import io_guard
from .layer3_baseline import (
    ALPHAS, CATEGORICAL_FIELDS, MODEL_FEATURE_FIELDS, READY_FIELDS, SEED,
    CalibrationError, Layer3Error, _conformal_quantile, _encode, _fit_encoder,
    _fit_logistic, _fit_prior, _validation_split, load_dataset,
)
from .layer3_calibration import TEMPERATURE_GRID, fit_temperature, temperature_scale
from .layer3_model_upgrade import (
    _aps_order, _class_weights, _fit_tree_ensemble, _fit_weighted_logistic,
    _nll, _predict_ensemble, _predict_linear,
)

SPECIFICATION = "TP-Cause Layer 3 Model Upgrade v1.2"
FOLD_SCHEDULE = (
    {"oof_year": 2014, "train_start": 2010, "train_end": 2013, "train_n": 472, "oof_n": 142},
    {"oof_year": 2015, "train_start": 2010, "train_end": 2014, "train_n": 614, "oof_n": 149},
    {"oof_year": 2016, "train_start": 2010, "train_end": 2015, "train_n": 763, "oof_n": 96},
    {"oof_year": 2017, "train_start": 2010, "train_end": 2016, "train_n": 859, "oof_n": 126},
)
EXPECTED_OOF_N = 513
RAPS_K_REG = 1
RAPS_LAMBDA = 0.01
MODEL_CONFIGS: dict[str, dict[str, Any]] = {
    "random_forest": {
        "n_estimators": 300, "bootstrap": True, "max_features": "sqrt",
        "min_samples_leaf": 2, "random_state": SEED, "n_jobs": 1,
    },
    "xgboost": {
        "objective": "multi:softprob", "num_class": 8, "n_estimators": 300,
        "max_depth": 3, "learning_rate": 0.05, "subsample": 0.8,
        "colsample_bytree": 0.8, "reg_lambda": 1.0, "tree_method": "hist",
        "eval_metric": "mlogloss", "random_state": SEED, "n_jobs": 1,
        "verbosity": 0,
    },
    "lightgbm": {
        "objective": "multiclass", "num_class": 8, "n_estimators": 300,
        "num_leaves": 15, "max_depth": -1, "learning_rate": 0.05,
        "subsample": 0.8, "subsample_freq": 1, "colsample_bytree": 0.8,
        "min_child_samples": 15, "reg_lambda": 1.0, "random_state": SEED,
        "n_jobs": 1, "verbosity": -1, "deterministic": True,
        "force_col_wise": True,
    },
    "catboost": {
        "loss_function": "MultiClass", "iterations": 300, "depth": 5,
        "learning_rate": 0.05, "l2_leaf_reg": 3.0, "random_seed": SEED,
        "thread_count": 1, "verbose": False, "allow_writing_files": False,
    },
}
NEW_MODEL_NAMES = tuple(MODEL_CONFIGS)


def _class_weight_vector(y: Sequence[int]) -> list[float]:
    counts = Counter(int(v) for v in y)
    present = [c for c in range(8) if counts.get(c, 0) > 0]
    if set(present) != set(range(8)):
        raise Layer3Error("all eight classes must be present in each approved training fold")
    n, k = len(y), len(present)
    return [n / (k * counts[c]) for c in range(8)]


def _row_sample_weights(y: Sequence[int]) -> list[float]:
    by_class = _class_weight_vector(y)
    return [by_class[int(target)] for target in y]


def _prior_correct(probabilities: Sequence[float], class_weights: Sequence[float]) -> list[float]:
    if len(probabilities) != 8 or len(class_weights) != 8:
        raise Layer3Error("prior correction requires fixed eight-class vectors")
    values = [float(p) / float(w) for p, w in zip(probabilities, class_weights)]
    total = sum(values)
    if not math.isfinite(total) or total <= 0:
        raise Layer3Error("prior correction produced a non-positive or non-finite total")
    return [v / total for v in values]


def _normalize_probability_row(values: Sequence[float]) -> list[float]:
    if len(values) != 8:
        raise Layer3Error("model probability row does not contain exactly eight classes")
    row = [float(v) for v in values]
    if any(not math.isfinite(v) or v < 0 for v in row):
        raise Layer3Error("model probability row contains invalid values")
    total = sum(row)
    if total <= 0:
        raise Layer3Error("model probability row has zero total mass")
    return [v / total for v in row]


def _new_estimator(name: str, *, test_overrides: Mapping[str, Any] | None = None) -> Any:
    if name not in MODEL_CONFIGS:
        raise Layer3Error(f"unknown model family: {name}")
    params = dict(MODEL_CONFIGS[name])
    if test_overrides:
        params.update(test_overrides)
    if name == "random_forest":
        return RandomForestClassifier(**params)
    if name == "xgboost":
        return XGBClassifier(**params)
    if name == "lightgbm":
        return LGBMClassifier(**params)
    if name == "catboost":
        return CatBoostClassifier(**params)
    raise Layer3Error(f"unsupported model family: {name}")


def _fit_new_estimator(name: str, x: Sequence[Sequence[float]], y: Sequence[int],
                       sample_weights: Sequence[float] | None = None,
                       *, test_overrides: Mapping[str, Any] | None = None) -> Any:
    if not x or len(x) != len(y):
        raise Layer3Error(f"{name} requires aligned, nonempty training arrays")
    estimator = _new_estimator(name, test_overrides=test_overrides)
    kwargs: dict[str, Any] = {}
    if sample_weights is not None:
        if len(sample_weights) != len(y):
            raise Layer3Error("sample weights do not align with training labels")
        kwargs["sample_weight"] = list(sample_weights)
    estimator.fit(np.asarray(x, dtype=np.float32), np.asarray(y, dtype=np.int64), **kwargs)
    return estimator


def _predict_new_estimator(estimator: Any, x: Sequence[Sequence[float]]) -> list[list[float]]:
    if not x:
        return []
    raw = np.asarray(estimator.predict_proba(np.asarray(x, dtype=np.float32)), dtype=float)
    classes = [int(c) for c in getattr(estimator, "classes_", range(raw.shape[1]))]
    if raw.ndim != 2 or raw.shape[1] != len(classes):
        raise Layer3Error("estimator predict_proba shape does not match estimator classes")
    output: list[list[float]] = []
    for raw_row in raw:
        aligned = [0.0] * 8
        for j, class_index in enumerate(classes):
            if class_index < 0 or class_index >= 8:
                raise Layer3Error("estimator emitted a class outside the locked eight-class map")
            aligned[class_index] = float(raw_row[j])
        output.append(_normalize_probability_row(aligned))
    return output


def _raps_score(probabilities: Sequence[float], true_class: int,
                *, k_reg: int = RAPS_K_REG, lambda_reg: float = RAPS_LAMBDA) -> float:
    row = _normalize_probability_row(probabilities)
    cumulative = 0.0
    for rank, class_index in enumerate(_aps_order(row), start=1):
        cumulative += row[class_index]
        if class_index == true_class:
            return cumulative + lambda_reg * max(0, rank - k_reg)
    raise Layer3Error("RAPS target class is outside the probability vector")


def _raps_prediction_set(probabilities: Sequence[float], threshold: float,
                         *, k_reg: int = RAPS_K_REG,
                         lambda_reg: float = RAPS_LAMBDA) -> list[int]:
    row = _normalize_probability_row(probabilities)
    order = _aps_order(row)
    selected: list[int] = []
    cumulative = 0.0
    for rank, class_index in enumerate(order, start=1):
        selected.append(class_index)
        cumulative += row[class_index]
        score = cumulative + lambda_reg * max(0, rank - k_reg)
        if score + 1e-15 >= threshold:
            break
    return selected


def _mondrian_status(n: int, alpha: float) -> dict[str, Any]:
    if n < 0 or not 0 < alpha < 1:
        raise Layer3Error("invalid Mondrian support or alpha")
    k = math.ceil((n + 1) * (1.0 - alpha))
    n_min = math.ceil(1.0 / alpha) - 1
    tail = n + 1 - k
    if k > n:
        status = "UNAVAILABLE"
        threshold_finite = False
    elif tail <= 2 or n < 30:
        status = "LOW_SUPPORT_WARNING"
        threshold_finite = True
    else:
        status = "AVAILABLE"
        threshold_finite = True
    return {
        "n": n, "k": k, "n_min": n_min, "r_tail": tail,
        "status": status, "threshold_finite": threshold_finite,
    }


def _feature_hash(names: Sequence[str]) -> str:
    payload = json.dumps(list(names), ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _unseen_category_counts(rows: Sequence[dict[str, Any]], encoder: Mapping[str, Any]) -> dict[str, int]:
    counts = {}
    vocabularies = encoder["categorical"]
    for field in CATEGORICAL_FIELDS:
        vocab = set(vocabularies[field])
        counts[field] = sum(
            1 for row in rows
            if row["features"][field].strip() and row["features"][field] not in vocab
        )
    return counts


def _classification_metrics(y: Sequence[int], probabilities: Sequence[Sequence[float]]) -> dict[str, Any]:
    if not y or len(y) != len(probabilities):
        raise Layer3Error("metrics require aligned, nonempty targets and probabilities")
    probs = [_normalize_probability_row(row) for row in probabilities]
    predictions = [max(range(8), key=lambda i: row[i]) for row in probs]
    confusion = [[0] * 8 for _ in range(8)]
    for actual, predicted in zip(y, predictions):
        confusion[int(actual)][predicted] += 1
    per_class: dict[str, Any] = {}
    recalls, f1s = [], []
    for cls in range(8):
        tp = confusion[cls][cls]
        fp = sum(confusion[row][cls] for row in range(8) if row != cls)
        fn = sum(confusion[cls][col] for col in range(8) if col != cls)
        support = sum(confusion[cls])
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / support if support else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        per_class[f"C{cls + 1:02d}"] = {
            "support": support, "precision": precision, "recall": recall, "f1": f1,
        }
        recalls.append(recall)
        f1s.append(f1)
    log_loss = -sum(math.log(max(1e-15, probs[i][int(target)]))
                    for i, target in enumerate(y)) / len(y)
    brier = sum(
        sum((probs[i][c] - (1.0 if c == int(target) else 0.0)) ** 2 for c in range(8))
        for i, target in enumerate(y)
    ) / len(y)
    return {
        "n": len(y),
        "accuracy": sum(a == p for a, p in zip(y, predictions)) / len(y),
        "log_loss": log_loss,
        "macro_f1": sum(f1s) / 8,
        "balanced_accuracy": sum(recalls) / 8,
        "multiclass_brier_sum_over_classes": brier,
        "per_class": per_class,
        "confusion_matrix": confusion,
    }


def _conformal_sets_lac(probabilities: Sequence[float], threshold: float) -> list[int]:
    return [c for c, p in enumerate(probabilities) if 1.0 - p <= threshold]


def _conformal_sets_mondrian(probabilities: Sequence[float], thresholds: Sequence[float],
                             method: str) -> list[int]:
    selected = []
    for cls in range(8):
        score = (1.0 - probabilities[cls]) if method == "LAC" else _raps_score(probabilities, cls)
        if score <= thresholds[cls]:
            selected.append(cls)
    return selected


def _set_metrics(y: Sequence[int], sets: Sequence[Sequence[int]]) -> dict[str, Any]:
    if not y or len(y) != len(sets):
        raise Layer3Error("set metrics require aligned, nonempty targets and sets")
    per_class: dict[str, Any] = {}
    for cls in range(8):
        indices = [i for i, target in enumerate(y) if int(target) == cls]
        per_class[f"C{cls + 1:02d}"] = {
            "support": len(indices),
            "coverage": (sum(int(y[i]) in sets[i] for i in indices) / len(indices)) if indices else None,
            "mean_set_size": (sum(len(sets[i]) for i in indices) / len(indices)) if indices else None,
        }
    return {
        "n": len(y),
        "empirical_coverage": sum(int(target) in pred for target, pred in zip(y, sets)) / len(y),
        "mean_set_size": sum(len(pred) for pred in sets) / len(sets),
        "singleton_rate": sum(len(pred) == 1 for pred in sets) / len(sets),
        "empty_rate": sum(len(pred) == 0 for pred in sets) / len(sets),
        "per_class": per_class,
    }


def _temperature_apply(probabilities: Sequence[Sequence[float]], temperature: float) -> list[list[float]]:
    return [temperature_scale(row, temperature, error_type=CalibrationError) for row in probabilities]


def _branches_with_temperatures(raw_branches: Mapping[str, Sequence[Sequence[float]]],
                                temperatures: Mapping[str, float]) -> dict[str, list[list[float]]]:
    output = {key: [list(row) for row in values] for key, values in raw_branches.items()}
    if "unweighted_raw" in raw_branches and "unweighted_raw" in temperatures:
        output["unweighted_temperature_scaled"] = _temperature_apply(
            raw_branches["unweighted_raw"], temperatures["unweighted_raw"]
        )
    if "weighted_prior_corrected" in raw_branches and "weighted_prior_corrected" in temperatures:
        output["weighted_prior_corrected_temperature_scaled"] = _temperature_apply(
            raw_branches["weighted_prior_corrected"], temperatures["weighted_prior_corrected"]
        )
    return output


def _folds(train: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    folds = []
    for spec in FOLD_SCHEDULE:
        fit_rows = [r for r in train if spec["train_start"] <= r["year"] <= spec["train_end"]]
        oof_rows = [r for r in train if r["year"] == spec["oof_year"]]
        if len(fit_rows) != spec["train_n"] or len(oof_rows) != spec["oof_n"]:
            raise Layer3Error(
                f"fold {spec['oof_year']} count mismatch: fit={len(fit_rows)}, oof={len(oof_rows)}"
            )
        if any(r["year"] >= spec["oof_year"] for r in fit_rows):
            raise Layer3Error("expanding-window fold violates strict chronology")
        if {int(r["y"]) for r in fit_rows} != set(range(8)):
            raise Layer3Error(f"fold {spec['oof_year']} training data do not contain all eight classes")
        folds.append({**spec, "fit_rows": fit_rows, "oof_rows": oof_rows})
    return folds


def _fit_fold_models(x_train: Sequence[Sequence[float]], y_train: Sequence[int]) -> dict[str, Any]:
    sample_weights = _row_sample_weights(y_train)
    class_weights = _class_weight_vector(y_train)
    models: dict[str, Any] = {
        "empirical_prior": {"unweighted_raw": _fit_prior(y_train)},
        "multinomial_logistic": {
            "unweighted_raw": _fit_logistic(x_train, y_train, len(x_train[0]))
        },
        "class_balanced_multinomial_logistic": {
            "weighted_model": _fit_weighted_logistic(x_train, y_train, len(x_train[0])),
            "class_weights": class_weights,
        },
        "nonlinear_tree_ensemble": {
            "weighted_model": _fit_tree_ensemble(x_train, y_train, seed=SEED),
            "class_weights": class_weights,
        },
    }
    for name in NEW_MODEL_NAMES:
        models[name] = {
            "unweighted_model": _fit_new_estimator(name, x_train, y_train),
            "weighted_model": _fit_new_estimator(name, x_train, y_train, sample_weights),
            "class_weights": class_weights,
        }
    return models


def _predict_fold_models(models: Mapping[str, Any], x_rows: Sequence[Sequence[float]]) -> dict[str, dict[str, list[list[float]]]]:
    output: dict[str, dict[str, list[list[float]]]] = {}
    for name, model in models.items():
        branches: dict[str, list[list[float]]] = {}
        if name == "empirical_prior":
            branches["unweighted_raw"] = [list(model["unweighted_raw"]) for _ in x_rows]
        elif name == "multinomial_logistic":
            branches["unweighted_raw"] = [_predict_linear(model["unweighted_raw"], row) for row in x_rows]
        elif name == "class_balanced_multinomial_logistic":
            raw = [_predict_linear(model["weighted_model"], row) for row in x_rows]
            branches["weighted_raw"] = raw
            branches["weighted_prior_corrected"] = [
                _prior_correct(row, model["class_weights"]) for row in raw
            ]
        elif name == "nonlinear_tree_ensemble":
            raw = [_predict_ensemble(model["weighted_model"], row) for row in x_rows]
            branches["weighted_raw"] = raw
            branches["weighted_prior_corrected"] = [
                _prior_correct(row, model["class_weights"]) for row in raw
            ]
        else:
            branches["unweighted_raw"] = _predict_new_estimator(model["unweighted_model"], x_rows)
            raw = _predict_new_estimator(model["weighted_model"], x_rows)
            branches["weighted_raw"] = raw
            branches["weighted_prior_corrected"] = [
                _prior_correct(row, model["class_weights"]) for row in raw
            ]
        output[name] = branches
    return output


def _fit_final_models(x_train: Sequence[Sequence[float]], y_train: Sequence[int]) -> tuple[dict[str, Any], list[float]]:
    sample_weights = _row_sample_weights(y_train)
    class_weights = _class_weight_vector(y_train)
    models: dict[str, Any] = {
        "empirical_prior": {"unweighted_raw": _fit_prior(y_train)},
        "multinomial_logistic": {
            "unweighted_raw": _fit_logistic(x_train, y_train, len(x_train[0]))
        },
        "class_balanced_multinomial_logistic": {
            "weighted_model": _fit_weighted_logistic(x_train, y_train, len(x_train[0])),
            "class_weights": class_weights,
        },
        "nonlinear_tree_ensemble": {
            "weighted_model": _fit_tree_ensemble(x_train, y_train, seed=SEED),
            "class_weights": class_weights,
        },
    }
    for name in NEW_MODEL_NAMES:
        models[name] = {
            "unweighted_model": _fit_new_estimator(name, x_train, y_train),
            "weighted_model": _fit_new_estimator(name, x_train, y_train, sample_weights),
            "class_weights": class_weights,
        }
    return models, class_weights


def _predict_final_models(models: Mapping[str, Any], x_rows: Sequence[Sequence[float]]) -> dict[str, dict[str, list[list[float]]]]:
    return _predict_fold_models(models, x_rows)


def _fit_conformal_thresholds(
    conformal_y: Sequence[int],
    conformal_probabilities: Mapping[str, Mapping[str, Sequence[Sequence[float]]]],
) -> dict[str, Any]:
    thresholds: dict[str, Any] = {}
    for model_name, branches in conformal_probabilities.items():
        thresholds[model_name] = {}
        for branch, probabilities in branches.items():
            lac_scores = [1.0 - row[int(target)] for target, row in zip(conformal_y, probabilities)]
            raps_scores = [_raps_score(row, int(target)) for target, row in zip(conformal_y, probabilities)]
            marginal = {
                "LAC": {str(a): _conformal_quantile(lac_scores, a) for a in ALPHAS},
                "RAPS": {str(a): _conformal_quantile(raps_scores, a) for a in ALPHAS},
            }
            mondrian: dict[str, Any] = {"LAC": {}, "RAPS": {}}
            for method, all_scores in (("LAC", lac_scores), ("RAPS", raps_scores)):
                for cls in range(8):
                    class_scores = [
                        score for score, target in zip(all_scores, conformal_y)
                        if int(target) == cls
                    ]
                    mondrian[method][f"C{cls + 1:02d}"] = {}
                    for alpha in ALPHAS:
                        status = _mondrian_status(len(class_scores), alpha)
                        q = _conformal_quantile(class_scores, alpha) if class_scores else float("inf")
                        status["threshold"] = q if math.isfinite(q) else None
                        mondrian[method][f"C{cls + 1:02d}"][str(alpha)] = status
            thresholds[model_name][branch] = {
                "marginal": {
                    method: {
                        str(alpha): {
                            "threshold": value if math.isfinite(value) else None,
                            "threshold_is_infinite": not math.isfinite(value),
                        }
                        for alpha, value in method_thresholds.items()
                    }
                    for method, method_thresholds in marginal.items()
                },
                "mondrian": mondrian,
            }
    return thresholds


def _evaluate_conformal(
    y: Sequence[int],
    probabilities: Sequence[Sequence[float]],
    threshold_block: Mapping[str, Any],
    alpha: float,
) -> dict[str, Any]:
    output: dict[str, Any] = {"marginal": {}, "mondrian": {}}
    for method in ("LAC", "RAPS"):
        q_info = threshold_block["marginal"][method][str(alpha)]
        q = float("inf") if q_info["threshold_is_infinite"] else float(q_info["threshold"])
        if method == "LAC":
            sets = [_conformal_sets_lac(row, q) for row in probabilities]
        else:
            sets = [_raps_prediction_set(row, q) for row in probabilities]
        output["marginal"][method] = _set_metrics(y, sets)

        class_thresholds = [
            float("inf") if threshold_block["mondrian"][method][f"C{c + 1:02d}"][str(alpha)]["threshold"] is None
            else float(threshold_block["mondrian"][method][f"C{c + 1:02d}"][str(alpha)]["threshold"])
            for c in range(8)
        ]
        mondrian_sets = [
            _conformal_sets_mondrian(row, class_thresholds, method) for row in probabilities
        ]
        output["mondrian"][method] = {
            "support_status_by_class": {
                f"C{c + 1:02d}": threshold_block["mondrian"][method][f"C{c + 1:02d}"][str(alpha)]
                for c in range(8)
            },
            **_set_metrics(y, mondrian_sets),
        }
    return output


def _model_registry() -> dict[str, Any]:
    return {
        "empirical_prior": {"id": "empirical_class_prior_v1", "role": "locked_reference"},
        "multinomial_logistic": {"id": "multinomial_logistic_sgd_v1", "role": "locked_unweighted_reference"},
        "class_balanced_multinomial_logistic": {
            "id": "class_balanced_multinomial_logistic_sgd_v1", "role": "legacy_weighted_comparator",
            "weighting": "inverse fold-local Train class frequency",
        },
        "nonlinear_tree_ensemble": {
            "id": "class_balanced_bagged_cart_v1", "role": "legacy_weighted_diagnostic",
            "implementation": "pure-Python deterministic bagged CART; not Random Forest/XGBoost/LightGBM/CatBoost",
        },
        "random_forest": {"id": "sklearn_random_forest_v1", "role": "new_model_family",
                          "configuration": MODEL_CONFIGS["random_forest"]},
        "xgboost": {"id": "xgboost_multiclass_v1", "role": "new_model_family",
                    "configuration": MODEL_CONFIGS["xgboost"]},
        "lightgbm": {"id": "lightgbm_multiclass_v1", "role": "new_model_family",
                     "configuration": MODEL_CONFIGS["lightgbm"]},
        "catboost": {"id": "catboost_multiclass_v1", "role": "new_model_family",
                     "configuration": MODEL_CONFIGS["catboost"]},
    }


def run_upgrade(input_dir: str | Path, class_map_path: str | Path | None = None) -> dict[str, Any]:
    data = load_dataset(input_dir, class_map_path, enforce_locked_counts=True)
    records = data["records"]
    train = [r for r in records if r["partition"] == "Train"]
    validation = [r for r in records if r["partition"] == "Validation"]
    if len(train) != 985 or len(validation) != 377:
        raise Layer3Error("locked Train/Validation row counts changed")
    if len(MODEL_FEATURE_FIELDS) != 12 or "CROSSING" in MODEL_FEATURE_FIELDS:
        raise Layer3Error("v1.2 requires the exact locked twelve-feature predictor set")
    probability_eval, conformal_cal = _validation_split(validation)
    if len(probability_eval) != 196 or len(conformal_cal) != 181:
        raise CalibrationError("locked Validation role split must be exactly 196/181")

    folds = _folds(train)
    oof_records: list[dict[str, Any]] = []
    fold_summaries = []
    for fold in folds:
        fit_rows, held_rows = fold["fit_rows"], fold["oof_rows"]
        encoder, feature_names = _fit_encoder(fit_rows)
        x_fit = [_encode(row, encoder, feature_names) for row in fit_rows]
        y_fit = [int(row["y"]) for row in fit_rows]
        x_held = [_encode(row, encoder, feature_names) for row in held_rows]
        fold_models = _fit_fold_models(x_fit, y_fit)
        held_predictions = _predict_fold_models(fold_models, x_held)
        for i, row in enumerate(held_rows):
            predictions = {
                model_name: {
                    branch: _normalize_probability_row(values[i])
                    for branch, values in branches.items()
                }
                for model_name, branches in held_predictions.items()
            }
            oof_records.append({
                "key": row["key"], "year": row["year"], "fold": fold["oof_year"],
                "y": int(row["y"]), "predictions": predictions,
            })
        fold_summaries.append({
            "oof_year": fold["oof_year"],
            "training_years": [fold["train_start"], fold["train_end"]],
            "training_n": len(fit_rows), "oof_n": len(held_rows),
            "training_class_counts": {
                f"C{c + 1:02d}": sum(int(r["y"]) == c for r in fit_rows) for c in range(8)
            },
            "oof_class_counts": {
                f"C{c + 1:02d}": sum(int(r["y"]) == c for r in held_rows) for c in range(8)
            },
            "feature_count": len(feature_names),
            "feature_names": feature_names,
            "feature_names_sha256": _feature_hash(feature_names),
            "unseen_category_counts_in_oof": _unseen_category_counts(held_rows, encoder),
        })

    oof_records.sort(key=lambda r: (r["year"], r["key"]))
    oof_keys = [r["key"] for r in oof_records]
    expected_oof_keys = {r["key"] for r in train if 2014 <= r["year"] <= 2017}
    if len(oof_records) != EXPECTED_OOF_N or len(set(oof_keys)) != EXPECTED_OOF_N:
        raise Layer3Error("OOF predictions are missing or duplicated")
    if set(oof_keys) != expected_oof_keys:
        raise Layer3Error("OOF REPORT_NUMBER membership does not match Train 2014–2017")
    if any(r["year"] < 2014 or r["year"] > 2017 for r in oof_records):
        raise Layer3Error("OOF output contains a record outside 2014–2017")

    y_oof = [int(r["y"]) for r in oof_records]
    model_names = list(_model_registry())
    oof_probabilities: dict[str, dict[str, list[list[float]]]] = {}
    for model_name in model_names:
        branch_names = set()
        for row in oof_records:
            branch_names.update(row["predictions"][model_name])
        oof_probabilities[model_name] = {
            branch: [row["predictions"][model_name][branch] for row in oof_records]
            for branch in sorted(branch_names)
        }

    temperatures: dict[str, dict[str, float]] = {}
    oof_evaluation: dict[str, Any] = {}
    for model_name, branches in oof_probabilities.items():
        temperatures[model_name] = {}
        evaluated_branches = {}
        for branch, probabilities in branches.items():
            evaluated_branches[branch] = _classification_metrics(y_oof, probabilities)
            if branch in ("unweighted_raw", "weighted_prior_corrected"):
                temperature = fit_temperature(y_oof, probabilities, error_type=CalibrationError)
                temperatures[model_name][branch] = temperature
                scaled = _temperature_apply(probabilities, temperature)
                scaled_name = (
                    "unweighted_temperature_scaled" if branch == "unweighted_raw"
                    else "weighted_prior_corrected_temperature_scaled"
                )
                evaluated_branches[scaled_name] = _classification_metrics(y_oof, scaled)
        oof_evaluation[model_name] = evaluated_branches

    # Final encoders and models are fitted on Train only, after OOF generation.
    final_encoder, final_feature_names = _fit_encoder(train)
    x_train = [_encode(row, final_encoder, final_feature_names) for row in train]
    y_train = [int(row["y"]) for row in train]
    final_models, final_class_weights = _fit_final_models(x_train, y_train)

    def predict_rows(rows: Sequence[dict[str, Any]]) -> dict[str, dict[str, list[list[float]]]]:
        x_rows = [_encode(row, final_encoder, final_feature_names) for row in rows]
        return _branches_with_temperatures(
            _predict_final_models(final_models, x_rows),
            temperatures={model: value for model, value in []},
        ) if False else _predict_final_models(final_models, x_rows)

    # Keep raw branch predictions separate, then apply the OOF-fitted temperatures.
    def predict_with_calibration(rows: Sequence[dict[str, Any]]) -> dict[str, dict[str, list[list[float]]]]:
        x_rows = [_encode(row, final_encoder, final_feature_names) for row in rows]
        raw = _predict_final_models(final_models, x_rows)
        output = {}
        for model_name, branches in raw.items():
            output[model_name] = _branches_with_temperatures(branches, temperatures[model_name])
        return output

    validation_eval_probs = predict_with_calibration(probability_eval)
    conformal_probs = predict_with_calibration(conformal_cal)
    partition_rows = {
        name: [r for r in records if r["partition"] == name]
        for name in ("Test_1", "Test_2", "Partial_2026")
    }
    evaluation_probs = {
        name: predict_with_calibration(rows) for name, rows in partition_rows.items()
    }

    conformal_y = [int(r["y"]) for r in conformal_cal]
    thresholds = _fit_conformal_thresholds(conformal_y, conformal_probs)
    validation_probability_evaluation: dict[str, Any] = {}
    for model_name, branches in validation_eval_probs.items():
        validation_probability_evaluation[model_name] = {
            branch: _classification_metrics([int(r["y"]) for r in probability_eval], probs)
            for branch, probs in branches.items()
        }

    evaluation: dict[str, Any] = {}
    conformal_evaluation: dict[str, Any] = {}
    for partition, model_predictions in evaluation_probs.items():
        targets = [int(r["y"]) for r in partition_rows[partition]]
        evaluation[partition] = {}
        conformal_evaluation[partition] = {}
        for model_name, branches in model_predictions.items():
            evaluation[partition][model_name] = {}
            conformal_evaluation[partition][model_name] = {}
            for branch, probabilities in branches.items():
                evaluation[partition][model_name][branch] = _classification_metrics(targets, probabilities)
                conformal_evaluation[partition][model_name][branch] = {
                    str(alpha): _evaluate_conformal(
                        targets, probabilities, thresholds[model_name][branch], alpha
                    )
                    for alpha in ALPHAS
                }

    conformal_calibration_summary: dict[str, Any] = {
        "n": len(conformal_cal),
        "class_counts": {
            f"C{c + 1:02d}": sum(int(r["y"]) == c for r in conformal_cal) for c in range(8)
        },
        "role_split": "SHA-256 REPORT_NUMBER split; digest byte 0 >= 128",
        "primary_method": "marginal LAC Split Conformal",
        "supplementary_method": "deterministic non-randomized RAPS",
        "raps_parameters": {"k_reg": RAPS_K_REG, "lambda": RAPS_LAMBDA},
        "thresholds": thresholds,
        "calibration_set_diagnostics": {},
    }
    for model_name, branches in conformal_probs.items():
        conformal_calibration_summary["calibration_set_diagnostics"][model_name] = {}
        for branch, probabilities in branches.items():
            conformal_calibration_summary["calibration_set_diagnostics"][model_name][branch] = {
                str(alpha): {
                    method: _set_metrics(
                        conformal_y,
                        ([_conformal_sets_lac(row, float(thresholds[model_name][branch]["marginal"][method][str(alpha)]["threshold"]))
                          for row in probabilities]
                         if method == "LAC" and thresholds[model_name][branch]["marginal"][method][str(alpha)]["threshold"] is not None
                         else [_conformal_sets_lac(row, float("inf")) for row in probabilities]
                         if method == "LAC"
                         else [_raps_prediction_set(row, float(thresholds[model_name][branch]["marginal"][method][str(alpha)]["threshold"]))
                               for row in probabilities]
                         if thresholds[model_name][branch]["marginal"][method][str(alpha)]["threshold"] is not None
                         else [_raps_prediction_set(row, float("inf")) for row in probabilities])
                    )
                    for method in ("LAC", "RAPS")
                }
                for alpha in ALPHAS
            }

    runtime_versions = {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "numpy": version("numpy"),
        "scipy": version("scipy"),
        "scikit_learn": version("scikit-learn"),
        "xgboost": version("xgboost"),
        "lightgbm": version("lightgbm"),
        "catboost": version("catboost"),
    }
    return {
        "specification": SPECIFICATION,
        "seed": SEED,
        "input_rows": data["input_row_count"],
        "partition_counts": data["partition_counts"],
        "ready_fields": list(READY_FIELDS),
        "feature_fields": list(MODEL_FEATURE_FIELDS),
        "final_feature_count": len(final_feature_names),
        "final_feature_names": final_feature_names,
        "final_feature_names_sha256": _feature_hash(final_feature_names),
        "class_ids": data["class_ids"],
        "models": _model_registry(),
        "runtime_versions": runtime_versions,
        "fold_schedule": [
            {k: v for k, v in fold.items() if k not in ("fit_rows", "oof_rows")}
            for fold in folds
        ],
        "fold_summaries": fold_summaries,
        "oof": {
            "expected_n": EXPECTED_OOF_N,
            "observed_n": len(oof_records),
            "unique_report_numbers": len(set(oof_keys)),
            "report_number_membership": [
                {"REPORT_NUMBER": r["key"], "IYEAR": r["year"], "fold": r["fold"], "CAUSE_INDEX": r["y"]}
                for r in oof_records
            ],
            "predictions": oof_probabilities,
            "evaluation": oof_evaluation,
            "temperatures": temperatures,
            "selection_policy": "descriptive comparison only; no model-family or hyperparameter selection from outer OOF results",
        },
        "calibration_design": {
            "model_fit": "final model fit on Train 2010–2017 only; OOF fold models fit on strictly earlier Train years",
            "probability_calibration": "pooled annual expanding-window Train OOF predictions; 513 records",
            "validation_probability_evaluation": "disjoint SHA-256 Validation subset; 196 records; descriptive only",
            "conformal_calibration": "disjoint SHA-256 Validation subset; 181 records",
            "validation_split": "TP-Cause-L3-v1-seed-42|REPORT_NUMBER; digest byte 0 < 128 for probability evaluation, >= 128 for conformal calibration",
            "temperatures": temperatures,
            "temperature_grid": list(TEMPERATURE_GRID),
            "test_partitions_used_for_fit_preprocessing_calibration_or_quantiles": [],
            "partial_2026_pooled": False,
            "oof_to_final_model_transfer_risk": "OOF calibrator is transferred from shorter-window fold models to final model fit on all Train; Validation is descriptive out-of-time assessment only",
        },
        "oof_evaluation": oof_evaluation,
        "validation_probability_evaluation": validation_probability_evaluation,
        "conformal_calibration": conformal_calibration_summary,
        "evaluation": evaluation,
        "conformal_evaluation": conformal_evaluation,
        "selection_policy": {
            "winner_selected": False,
            "reason": "outer OOF blocks are used for temperature fitting; no adaptive model-family selection is performed on those same labels",
            "metrics": ["log_loss_primary", "macro_f1_secondary", "balanced_accuracy_secondary", "multiclass_brier_secondary"],
        },
    }


def write_upgrade_result(result: Mapping[str, Any], output_path: str | Path,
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
        raise Layer3Error("v1.2 result must be outside the immutable Layer 2 input directory")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = (json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2,
                              allow_nan=False) + "\n").encode("utf-8")
        io_guard.safe_write_output(
            path, payload, allowed_output_root=path.parent,
            repository_root=Path(__file__).resolve().parents[2],
        )
    except (OSError, ValueError, io_guard.IOGuardError) as exc:
        raise Layer3Error(f"could not safely publish v1.2 result: {exc}") from exc


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=SPECIFICATION)
    parser.add_argument("--input-dir", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--class-map", default=None)
    args = parser.parse_args(argv)
    result = run_upgrade(args.input_dir, args.class_map)
    write_upgrade_result(result, args.output, layer2_input_dir=args.input_dir)
    print(json.dumps({
        "output": str(Path(args.output).resolve()),
        "partition_counts": result["partition_counts"],
        "models": list(result["models"]),
        "oof_n": result["oof"]["observed_n"],
        "status": "COMPLETED",
    }, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
