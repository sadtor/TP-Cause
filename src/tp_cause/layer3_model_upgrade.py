"""Deterministic Layer 3 Model Upgrade v1.1 (13 READY audit fields; 12 predictors).

Pure-Python implementation: no optional scientific packages are required.
The v1.0 baseline remains a separate, immutable reference artifact.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from collections import Counter
from pathlib import Path
from typing import Any, Mapping, Sequence

from .layer3_baseline import (
    ALPHAS, READY_FIELDS, MODEL_FEATURE_FIELDS, SEED, Layer3Error, CalibrationError,
    _encode, _fit_encoder, _fit_logistic, _fit_prior,
    _metrics as _unused_metrics, _nll, _partition_for_year,
    _prediction_set, _read_csv, _validation_split,
    load_dataset, _conformal_quantile,
)
from .layer3_calibration import fit_temperature as _shared_fit_temperature, temperature_scale as _temperature_scale_core

FOREST_TREES = 31
FOREST_MAX_DEPTH = 5
FOREST_MIN_LEAF = 12
FOREST_MAX_THRESHOLDS = 16
UPGRADE_SPEC = "TP-Cause Layer 3 Model Upgrade v1.1"
BALANCED_LOGISTIC_ID = "class_balanced_multinomial_logistic_sgd_v1"
TREE_ENSEMBLE_ID = "class_balanced_bagged_cart_v1"


def _fit_temperature(y: Sequence[int], probabilities: Sequence[Sequence[float]]) -> float:
    return _shared_fit_temperature(y, probabilities, error_type=CalibrationError)


def _temperature_scale(probabilities: Sequence[float], temperature: float) -> list[float]:
    return _temperature_scale_core(probabilities, temperature, error_type=CalibrationError)


def _fit_weighted_logistic(x: Sequence[Sequence[float]], y: Sequence[int],
                           n_features: int, *, epochs: int = 100) -> list[list[float]]:
    """Existing v1 SGD objective with inverse-frequency sample weights."""
    counts = Counter(y)
    if set(counts) != set(range(8)):
        raise Layer3Error("class-balanced logistic requires all eight Train classes")
    n = len(y)
    sample_weights = [n / (8.0 * counts[target]) for target in y]
    weight_sum = sum(sample_weights)
    weights = [[0.0] * (n_features + 1) for _ in range(8)]
    sparse_rows = [[(j, value) for j, value in enumerate(row) if value] for row in x]
    for epoch in range(epochs):
        grad = [[0.0] * (n_features + 1) for _ in range(8)]
        for sparse, target, sample_weight in zip(sparse_rows, y, sample_weights):
            logits = [weights[c][0] + sum(weights[c][j + 1] * value
                      for j, value in sparse) for c in range(8)]
            probs = _softmax(logits)
            for c in range(8):
                error = (probs[c] - (1.0 if c == target else 0.0)) * sample_weight
                grad[c][0] += error
                for j, value in sparse:
                    grad[c][j + 1] += error * value
        rate = 0.035 / math.sqrt(1.0 + epoch / 20.0)
        for c in range(8):
            weights[c][0] -= rate * grad[c][0] / weight_sum
            for j in range(n_features):
                weights[c][j + 1] -= rate * (
                    grad[c][j + 1] / weight_sum + 0.001 * weights[c][j + 1]
                )
    return weights


def _softmax(logits: Sequence[float]) -> list[float]:
    maximum = max(logits)
    exps = [math.exp(max(-700.0, value - maximum)) for value in logits]
    total = sum(exps)
    return [value / total for value in exps]


def _predict_linear(weights: Sequence[Sequence[float]], row: Sequence[float]) -> list[float]:
    return _softmax([
        weights[c][0] + sum(weights[c][j + 1] * value
                            for j, value in enumerate(row) if value)
        for c in range(8)
    ])


def _class_weights(y: Sequence[int]) -> list[float]:
    counts = Counter(y)
    if set(counts) != set(range(8)):
        raise Layer3Error("class-balanced tree ensemble requires all eight Train classes")
    n = len(y)
    return [n / (8.0 * counts[target]) for target in y]


def _leaf_probabilities(indices: Sequence[int], y: Sequence[int],
                        sample_weights: Sequence[float]) -> list[float]:
    totals = [0.5] * 8
    for index in indices:
        totals[y[index]] += sample_weights[index]
    total = sum(totals)
    return [value / total for value in totals]


def _gini(counts: Sequence[float]) -> float:
    total = sum(counts)
    if total <= 0:
        return 0.0
    return 1.0 - sum((value / total) ** 2 for value in counts)


def _candidate_positions(n: int, maximum: int) -> set[int]:
    if n <= 1:
        return set()
    stride = max(1, math.ceil(n / maximum))
    return set(range(1, n, stride)) | {n - 1}


def _fit_cart_tree(x: Sequence[Sequence[float]], y: Sequence[int],
                   sample_weights: Sequence[float], bootstrap: Sequence[int],
                   rng: random.Random, *, max_depth: int = FOREST_MAX_DEPTH,
                   min_leaf: int = FOREST_MIN_LEAF) -> Any:
    n_features = len(x[0])
    feature_count = max(1, int(math.sqrt(n_features)))

    def build(indices: list[int], depth: int) -> Any:
        leaf = {"leaf": _leaf_probabilities(indices, y, sample_weights)}
        if depth >= max_depth or len(indices) < 2 * min_leaf:
            return leaf
        parent_counts = [0.0] * 8
        for index in indices:
            parent_counts[y[index]] += sample_weights[index]
        parent_impurity = _gini(parent_counts)
        if parent_impurity <= 1e-14:
            return leaf
        features = sorted(rng.sample(range(n_features), feature_count))
        best = None
        best_gain = 0.0
        for feature in features:
            ordered = sorted(indices, key=lambda idx: (x[idx][feature], idx))
            positions = _candidate_positions(len(ordered), FOREST_MAX_THRESHOLDS)
            left_counts = [0.0] * 8
            right_counts = parent_counts[:]
            for pos, index in enumerate(ordered[:-1], start=1):
                cls = y[index]
                weight = sample_weights[index]
                left_counts[cls] += weight
                right_counts[cls] -= weight
                if pos not in positions or x[index][feature] == x[ordered[pos]][feature]:
                    continue
                if pos < min_leaf or len(ordered) - pos < min_leaf:
                    continue
                left_weight, right_weight = sum(left_counts), sum(right_counts)
                total_weight = left_weight + right_weight
                gain = parent_impurity - (
                    left_weight / total_weight * _gini(left_counts)
                    + right_weight / total_weight * _gini(right_counts)
                )
                if gain > best_gain + 1e-14:
                    threshold = (x[index][feature] + x[ordered[pos]][feature]) / 2.0
                    best_gain = gain
                    best = (feature, threshold, ordered[:pos], ordered[pos:])
        if best is None:
            return leaf
        feature, threshold, left, right = best
        return {
            "feature": feature, "threshold": threshold,
            "left": build(left, depth + 1), "right": build(right, depth + 1),
        }

    return build(list(bootstrap), 0)


def _predict_tree(tree: Any, row: Sequence[float]) -> list[float]:
    node = tree
    while "leaf" not in node:
        node = node["left"] if row[node["feature"]] <= node["threshold"] else node["right"]
    return list(node["leaf"])


def _fit_tree_ensemble(x: Sequence[Sequence[float]], y: Sequence[int], *,
                       seed: int = SEED, n_trees: int = FOREST_TREES) -> list[Any]:
    if not x or len(x) != len(y):
        raise Layer3Error("tree ensemble requires aligned, nonempty Train arrays")
    sample_weights = _class_weights(y)
    rng = random.Random(seed)
    n = len(x)
    trees = []
    for _ in range(n_trees):
        bootstrap = [rng.randrange(n) for _ in range(n)]
        trees.append(_fit_cart_tree(x, y, sample_weights, bootstrap, rng))
    return trees


def _predict_ensemble(trees: Sequence[Any], row: Sequence[float]) -> list[float]:
    if not trees:
        raise Layer3Error("tree ensemble has no fitted trees")
    predictions = [_predict_tree(tree, row) for tree in trees]
    return [sum(pred[c] for pred in predictions) / len(predictions) for c in range(8)]


def _aps_order(probabilities: Sequence[float]) -> list[int]:
    """Descending probability; exact ties resolve by ascending locked class index."""
    return sorted(range(len(probabilities)), key=lambda index: (-probabilities[index], index))


def _aps_score(probabilities: Sequence[float], true_class: int) -> float:
    cumulative = 0.0
    for index in _aps_order(probabilities):
        cumulative += probabilities[index]
        if index == true_class:
            return cumulative
    raise Layer3Error("APS target class is outside the probability vector")


def _aps_prediction_set(probabilities: Sequence[float], threshold: float) -> list[int]:
    """Deterministic non-randomized APS set, including the threshold-crossing class."""
    order = _aps_order(probabilities)
    selected = []
    cumulative = 0.0
    if not math.isfinite(threshold):
        return order
    for index in order:
        selected.append(index)
        cumulative += probabilities[index]
        if cumulative + 1e-15 >= threshold:
            break
    return selected


def _conformal_summary(y: Sequence[int], probabilities: Sequence[Sequence[float]],
                       thresholds: Mapping[float, float], method: str) -> dict[str, Any]:
    output = {}
    for alpha, threshold in thresholds.items():
        if method == "LAC":
            sets = [[i for i, p in enumerate(row) if 1.0 - p <= threshold]
                    for row in probabilities]
        elif method == "APS":
            sets = [_aps_prediction_set(row, threshold) for row in probabilities]
        else:
            raise ValueError(f"unknown conformal method: {method}")
        output[str(alpha)] = {
            "threshold": threshold if math.isfinite(threshold) else None,
            "threshold_is_infinite": not math.isfinite(threshold),
            "empirical_coverage": sum(target in pred for target, pred in zip(y, sets)) / len(y),
            "mean_set_size": sum(len(pred) for pred in sets) / len(sets),
            "singleton_rate": sum(len(pred) == 1 for pred in sets) / len(sets),
            "empty_rate": sum(len(pred) == 0 for pred in sets) / len(sets),
        }
    return output


def _classification_metrics(y: Sequence[int], probabilities: Sequence[Sequence[float]],
                            class_ids: Sequence[str],
                            thresholds: Mapping[str, Mapping[float, float]]) -> dict[str, Any]:
    predictions = [max(range(8), key=lambda index: row[index]) for row in probabilities]
    confusion = [[0] * 8 for _ in range(8)]
    for actual, predicted in zip(y, predictions):
        confusion[actual][predicted] += 1
    per_class = {}
    recalls, f1s = [], []
    for cls, class_id in enumerate(class_ids):
        tp = confusion[cls][cls]
        fp = sum(confusion[row][cls] for row in range(8) if row != cls)
        fn = sum(confusion[cls][col] for col in range(8) if col != cls)
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        per_class[class_id] = {
            "support": sum(confusion[cls]), "precision": precision,
            "recall": recall, "f1": f1,
        }
        recalls.append(recall)
        f1s.append(f1)
    conformal = {}
    for method in ("LAC", "APS"):
        conformal[method] = _conformal_summary(y, probabilities, thresholds[method], method)
    return {
        "n": len(y),
        "accuracy": sum(a == p for a, p in zip(y, predictions)) / len(y),
        "balanced_accuracy": sum(recalls) / 8,
        "macro_f1": sum(f1s) / 8,
        "log_loss": _nll(y, probabilities),
        "per_class": per_class,
        "confusion_matrix": confusion,
        "conformal": conformal,
    }


def run_upgrade(input_dir: str | Path, class_map_path: str | Path | None = None) -> dict[str, Any]:
    """Fit four frozen model arms under the exact v1.0 split and feature contract."""
    data = load_dataset(input_dir, class_map_path, enforce_locked_counts=True)
    records = data["records"]
    train = [row for row in records if row["partition"] == "Train"]
    validation = [row for row in records if row["partition"] == "Validation"]
    if len(train) != 985 or len(validation) != 377:
        raise Layer3Error("locked Train/Validation counts changed")
    if {row["y"] for row in train} != set(range(8)):
        raise Layer3Error("Train must contain all eight locked CAUSE classes")
    probability_cal, conformal_cal = _validation_split(validation)
    if len(probability_cal) != 196 or len(conformal_cal) != 181:
        raise CalibrationError("locked SHA-256 Validation allocation must be exactly 196/181")

    encoder, feature_names = _fit_encoder(train)
    if len(feature_names) != len(set(feature_names)):
        raise Layer3Error("encoded feature names are not unique")
    if any(name.endswith("_IS_BLANK") or "__UNSEEN_OR_BLANK__" in name for name in feature_names):
        raise Layer3Error("v1.1 encoder emitted a retired blank/unseen feature")
    if any(name == "CROSSING" or name.startswith("CROSSING==") for name in feature_names):
        raise Layer3Error("CROSSING gate-parent features are prohibited without separate allowlist authorization")

    x_train = [_encode(row, encoder, feature_names) for row in train]
    y_train = [row["y"] for row in train]
    reference_logistic = _fit_logistic(x_train, y_train, len(feature_names))
    balanced_logistic = _fit_weighted_logistic(x_train, y_train, len(feature_names))
    prior = _fit_prior(y_train)
    forest = _fit_tree_ensemble(x_train, y_train, seed=SEED)

    def raw_predictions(rows: Sequence[dict[str, Any]]) -> dict[str, list[list[float]]]:
        result = {key: [] for key in (
            "empirical_prior", "multinomial_logistic",
            "class_balanced_multinomial_logistic", "nonlinear_tree_ensemble",
        )}
        for row in rows:
            vector = _encode(row, encoder, feature_names)
            result["empirical_prior"].append(list(prior))
            result["multinomial_logistic"].append(_predict_linear(reference_logistic, vector))
            result["class_balanced_multinomial_logistic"].append(_predict_linear(balanced_logistic, vector))
            result["nonlinear_tree_ensemble"].append(_predict_ensemble(forest, vector))
        return result

    cal_raw = raw_predictions(probability_cal)
    y_cal = [row["y"] for row in probability_cal]
    temperatures = {
        key: _fit_temperature(y_cal, values) for key, values in cal_raw.items()
    }
    conf_raw = raw_predictions(conformal_cal)
    y_conf = [row["y"] for row in conformal_cal]
    conformal_probabilities = {
        key: [_temperature_scale(row, temperatures[key]) for row in values]
        for key, values in conf_raw.items()
    }

    thresholds: dict[str, dict[str, dict[float, float]]] = {}
    for model_name, probabilities in conformal_probabilities.items():
        lac_scores = [1.0 - row[target] for target, row in zip(y_conf, probabilities)]
        aps_scores = [_aps_score(row, target) for target, row in zip(y_conf, probabilities)]
        thresholds[model_name] = {
            "LAC": {alpha: _conformal_quantile(lac_scores, alpha) for alpha in ALPHAS},
            "APS": {alpha: _conformal_quantile(aps_scores, alpha) for alpha in ALPHAS},
        }

    # All learned objects are frozen before any evaluation partition is predicted.
    evaluations = {}
    for partition in ("Test_1", "Test_2", "Partial_2026"):
        subset = [row for row in records if row["partition"] == partition]
        raw = raw_predictions(subset)
        targets = [row["y"] for row in subset]
        evaluations[partition] = {}
        for model_name, values in raw.items():
            calibrated = [_temperature_scale(row, temperatures[model_name]) for row in values]
            evaluations[partition][model_name] = _classification_metrics(
                targets, calibrated, data["class_ids"], thresholds[model_name]
            )

    train_counts = Counter(y_train)
    return {
        "specification": UPGRADE_SPEC,
        "seed": SEED,
        "input_rows": data["input_row_count"],
        "partition_counts": data["partition_counts"],
        "ready_fields": list(READY_FIELDS),
        "feature_fields": list(MODEL_FEATURE_FIELDS),
        "feature_count": len(feature_names),
        "feature_names": feature_names,
        "training_class_counts": {f"C{i + 1:02d}": train_counts[i] for i in range(8)},
        "models": {
            "empirical_prior": {"id": "empirical_class_prior_v1", "role": "locked_reference"},
            "multinomial_logistic": {"id": "multinomial_logistic_sgd_v1", "role": "locked_unweighted_reference",
                                    "epochs": 100, "learning_rate": 0.035, "l2": 0.001},
            "class_balanced_multinomial_logistic": {
                "id": BALANCED_LOGISTIC_ID, "role": "upgrade",
                "weighting": "inverse Train class-frequency; normalized mean sample weight 1",
                "epochs": 100, "learning_rate": 0.035, "l2": 0.001,
            },
            "nonlinear_tree_ensemble": {
                "id": TREE_ENSEMBLE_ID, "role": "upgrade",
                "implementation": "pure-Python deterministic bagged CART",
                "trees": FOREST_TREES, "max_depth": FOREST_MAX_DEPTH,
                "min_samples_leaf": FOREST_MIN_LEAF,
                "split_feature_sampling": "sqrt(encoded feature count) without replacement per node",
                "weighting": "inverse Train class-frequency weighted Gini and leaf probabilities",
            },
        },
        "calibration_design": {
            "model_fit": "Train only (985 rows)",
            "probability_calibration": "exact existing v1.0 SHA-256 Validation split; digest byte 0 < 128",
            "conformal_calibration": "disjoint exact existing v1.0 SHA-256 Validation split; digest byte 0 >= 128",
            "validation_probability_calibration_n": len(probability_cal),
            "validation_conformal_calibration_n": len(conformal_cal),
            "probability_calibration_report_numbers": [row["key"] for row in probability_cal],
            "conformal_calibration_report_numbers": [row["key"] for row in conformal_cal],
            "probability_calibrator": "fixed-grid temperature scaling selected by NLL on probability-calibration subset",
            "temperatures": temperatures,
            "conformal_methods": {
                "LAC": "nonconformity=1-p_true; finite-sample ceil((n+1)*(1-alpha)) quantile",
                "APS": "nonrandomized cumulative sorted-probability score through true class; ties by ascending class index; finite-sample ceil((n+1)*(1-alpha)) quantile",
            },
            "alphas": list(ALPHAS),
            "test_partitions_used_for_fit_calibration_or_quantiles": [],
            "partial_2026_pooled": False,
        },
        "evaluation": evaluations,
    }


def write_upgrade_result(result: Mapping[str, Any], output_path: str | Path,
                         *, layer2_input_dir: str | Path) -> None:
    """Publish a new result through IO Guard; refuse overwrite and protect Layer 2."""
    from . import io_guard

    root = Path(layer2_input_dir).resolve(strict=True)
    path = Path(output_path).expanduser()
    if not path.is_absolute():
        path = path.absolute()
    try:
        path.relative_to(root)
    except ValueError:
        pass
    else:
        raise Layer3Error("upgrade result must be outside the immutable Layer 2 input directory")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = (json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2,
                              allow_nan=False) + "\n").encode("utf-8")
        io_guard.safe_write_output(
            path, payload, allowed_output_root=path.parent,
            repository_root=Path(__file__).resolve().parents[2],
        )
    except (OSError, ValueError, io_guard.IOGuardError) as exc:
        raise Layer3Error(f"could not safely publish upgrade result: {exc}") from exc


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run TP-Cause Layer 3 Model Upgrade v1.1")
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
        "status": "COMPLETED",
    }, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
