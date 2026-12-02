"""Owner-authorized Layer 3 revision diagnostics (MC1–MC5).

All fitted preprocessing/models use Train only. The canonical 196/181 Validation
split is retained for primary estimates; alternate SHA-256 salts are sensitivity
analyses only. Test_1/Test_2/Partial_2026 are never used for fitting or selection.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import random
from collections import Counter
from pathlib import Path
from statistics import mean, pstdev
from typing import Any, Mapping, Sequence

from . import io_guard
from .gate_policy import (GATE_PARENT_FIELDS, MDM_V1_1_STATES,
                          classify_blank_target_state)
from .layer3_baseline import (
    ALPHAS, READY_FIELDS, MODEL_FEATURE_FIELDS, SEED, _encode, _fit_encoder,
    _nll, _temperature_scale, load_dataset, CalibrationError,
)
from .layer3_model_upgrade import (
    _fit_logistic, _predict_linear, _fit_weighted_logistic, _fit_prior,
    _fit_tree_ensemble, _predict_ensemble, _aps_score, _aps_prediction_set,
    _conformal_quantile, _softmax, FOREST_TREES,
)

B = 500
TEMPERATURE_GRID = (
    0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45,
    0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.25,
    1.50, 1.75, 2.00, 2.50, 3.00, 4.00,
)
# These are raw blank-cell totals independently verified against the locked
# real-data MDM quality report. Nine field names are listed by the Owner's
# correction (despite the accompanying "8 of 13" wording).
EXPECTED_RAW_BLANK_TOTALS = {
    "MOP_PSIG": 0,
    "PIR_RADIUS": 21,
    "OFF_WATER_DEPTH": 1842,
    "WATER_DEPTH": 2012,
    "ONSHORE_STATE_ABBREVIATION": 231,
    "OFFSHORE_STATE_ABBREVIATION": 2042,
    "OFFSHORE_COUNTY_NAME": 2044,
    "FEDERAL": 231,
    "LOCATION_TYPE": 231,
    "CROSSING": 231,
    "PIPE_FACILITY_TYPE": 0,
    "CLASS_LOCATION_TYPE": 0,
    "PRESSURE_RESTRICTION_IND": 0,
}
SPLIT_SALTS = tuple(f"TP-Cause-L3-revision-split-{i:02d}-v1" for i in range(1, 21))
EVAL_PARTITIONS = ("Test_1", "Test_2", "Partial_2026")
MODEL_ARMS = (
    "empirical_prior", "multinomial_logistic",
    "class_balanced_multinomial_logistic",
    "balanced_logistic_prior_corrected", "nonlinear_tree_ensemble",
)


def _normalize(row: Sequence[float]) -> list[float]:
    total = sum(row)
    if not math.isfinite(total) or total <= 0:
        raise ValueError("probability row has invalid total")
    return [max(0.0, x) / total for x in row]


def _prior_correct(probabilities: Sequence[float], weights: Sequence[float]) -> list[float]:
    return _normalize([p / w for p, w in zip(probabilities, weights)])


def _aps_set(probabilities: Sequence[float], threshold: float) -> list[int]:
    return _aps_prediction_set(probabilities, threshold)


def _conformal_scores(y: Sequence[int], probs: Sequence[Sequence[float]], method: str) -> list[float]:
    if method == "LAC":
        return [1.0 - p[target] for target, p in zip(y, probs)]
    return [_aps_score(p, target) for target, p in zip(y, probs)]


def _sets(probs: Sequence[Sequence[float]], threshold: float, method: str) -> list[list[int]]:
    if method == "LAC":
        return [[i for i, p in enumerate(row) if 1.0 - p <= threshold] for row in probs]
    return [_aps_set(row, threshold) for row in probs]


def _classification(y: Sequence[int], probs: Sequence[Sequence[float]]) -> dict[str, Any]:
    n = len(y)
    if n == 0:
        raise ValueError("empty evaluation partition")
    pred = [max(range(8), key=lambda c: p[c]) for p in probs]
    cm = [[0] * 8 for _ in range(8)]
    for a, p in zip(y, pred):
        cm[a][p] += 1
    per_class = {}
    recalls, f1s = [], []
    for c in range(8):
        tp = cm[c][c]
        fp = sum(cm[r][c] for r in range(8) if r != c)
        fn = sum(cm[c][j] for j in range(8) if j != c)
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        per_class[f"C{c + 1:02d}"] = {
            "support": sum(cm[c]), "precision": precision, "recall": recall, "f1": f1,
        }
        recalls.append(recall)
        f1s.append(f1)
    brier = sum(sum((p[c] - (1.0 if y[i] == c else 0.0)) ** 2 for c in range(8))
                for i, p in enumerate(probs)) / n
    return {
        "n": n,
        "accuracy": sum(a == p for a, p in zip(y, pred)) / n,
        "balanced_accuracy": mean(recalls),
        "macro_f1": mean(f1s),
        "log_loss": _nll(y, probs),
        "multiclass_brier_score": brier,
        "per_class": per_class,
        "confusion_matrix": cm,
    }


def _metric_values(y: Sequence[int], probs: Sequence[Sequence[float]]) -> dict[str, float]:
    m = _classification(y, probs)
    return {k: m[k] for k in (
        "accuracy", "balanced_accuracy", "macro_f1", "log_loss", "multiclass_brier_score"
    )}


def _percentile(values: Sequence[float], q: float) -> float:
    ordered = sorted(values)
    pos = (len(ordered) - 1) * q
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    return ordered[lo] if lo == hi else ordered[lo] * (hi - pos) + ordered[hi] * (pos - lo)


def _bootstrap_ci(y: Sequence[int], probs: Sequence[Sequence[float]], seed: int) -> dict[str, Any]:
    rng = random.Random(seed)
    n = len(y)
    by_class = {c: [i for i, target in enumerate(y) if target == c] for c in range(8)}
    if any(not idx for idx in by_class.values()):
        raise ValueError("bootstrap evaluation partition lacks one or more locked classes")
    samples = {k: [] for k in (
        "accuracy", "balanced_accuracy", "macro_f1", "log_loss", "multiclass_brier_score"
    )}
    for _ in range(B):
        # Stratified nonparametric bootstrap preserves the observed class supports,
        # avoiding undefined/zero-filled macro metrics for absent resampled classes.
        idx = [rng.choice(by_class[c]) for c in range(8) for _ in range(len(by_class[c]))]
        rng.shuffle(idx)
        vals = _metric_values([y[i] for i in idx], [probs[i] for i in idx])
        for key, value in vals.items():
            samples[key].append(value)
    return {
        key: {"lower_95": _percentile(vals, 0.025), "upper_95": _percentile(vals, 0.975),
              "bootstrap_replicates": B, "interval": "stratified percentile"}
        for key, vals in samples.items()
    }


def _ece_reliability(y: Sequence[int], probs: Sequence[Sequence[float]], bins: int = 10) -> dict[str, Any]:
    buckets = [[] for _ in range(bins)]
    for target, row in zip(y, probs):
        label = max(range(8), key=lambda c: row[c])
        confidence = row[label]
        index = min(bins - 1, int(confidence * bins))
        buckets[index].append((confidence, 1.0 if label == target else 0.0))
    summary = []
    ece = 0.0
    n = len(y)
    for i, bucket in enumerate(buckets):
        count = len(bucket)
        avg_conf = mean(x[0] for x in bucket) if count else None
        accuracy = mean(x[1] for x in bucket) if count else None
        if count:
            ece += count / n * abs(avg_conf - accuracy)
        summary.append({
            "bin": i, "lower": i / bins, "upper": (i + 1) / bins,
            "count": count, "mean_confidence": avg_conf, "empirical_accuracy": accuracy,
        })
    return {"top_label_ece": ece, "bins": summary, "bin_count": bins}


def _conformal_detail(y: Sequence[int], probs: Sequence[Sequence[float]],
                      thresholds: Mapping[float, float], method: str) -> dict[str, Any]:
    output = {}
    for alpha in ALPHAS:
        threshold = thresholds[alpha]
        pred_sets = _sets(probs, threshold, method)
        hist = {str(i): sum(len(s) == i for s in pred_sets) for i in range(9)}
        class_cond = {}
        for c in range(8):
            idx = [i for i, target in enumerate(y) if target == c]
            class_cond[f"C{c + 1:02d}"] = {
                "support": len(idx),
                "coverage": (sum(y[i] in pred_sets[i] for i in idx) / len(idx)) if idx else None,
            }
        sizes = [len(s) for s in pred_sets]
        output[str(alpha)] = {
            "threshold": threshold if math.isfinite(threshold) else None,
            "threshold_is_infinite": not math.isfinite(threshold),
            "marginal_coverage": sum(y[i] in pred_sets[i] for i in range(len(y))) / len(y),
            "class_conditional_coverage": class_cond,
            "set_size_histogram_0_to_8": hist,
            "mean_set_size": mean(sizes),
            "median_set_size": _percentile(sizes, 0.5),
            "singleton_rate": sum(s == 1 for s in sizes) / len(sizes),
            "empty_rate": sum(s == 0 for s in sizes) / len(sizes),
        }
    return output


def _distribution_drift(base: Sequence[int], other: Sequence[int]) -> dict[str, Any]:
    p = [base.count(c) / len(base) for c in range(8)]
    q = [other.count(c) / len(other) for c in range(8)]
    tv = 0.5 * sum(abs(a - b) for a, b in zip(p, q))
    m = [(a + b) / 2 for a, b in zip(p, q)]
    def kl(a, b):
        return sum(x * math.log2(x / y) for x, y in zip(a, b) if x > 0 and y > 0)
    js = 0.5 * kl(p, m) + 0.5 * kl(q, m)
    return {"train_prevalence": p, "partition_prevalence": q,
            "total_variation_distance": tv, "jensen_shannon_divergence_bits": js}


def _is_raw_blank(value: Any) -> bool:
    return value is None or str(value).strip() == ""


def _raw_blank_rate(values: Sequence[Any]) -> float:
    if not values:
        raise ValueError("cannot calculate a raw-blank rate for an empty partition")
    return sum(_is_raw_blank(value) for value in values) / len(values)


def _raw_missingness_by_partition(input_dir: str | Path,
                                  records: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Recount raw blank cells from the original MDM primary CSV and reconcile sidecar states."""
    root = Path(input_dir)
    with (root / "mdm_primary_set_a.csv").open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {"REPORT_NUMBER", "PARTITION", *READY_FIELDS}
        if not required.issubset(set(reader.fieldnames or ())):
            raise ValueError("mdm_primary_set_a.csv is missing raw READY fields or partition metadata")
        primary_rows = {}
        for line_no, row in enumerate(reader, start=2):
            key = row.get("REPORT_NUMBER")
            if not key or key in primary_rows:
                raise ValueError(f"duplicate/blank REPORT_NUMBER in raw primary CSV at line {line_no}")
            primary_rows[key] = row

    record_by_key = {row["key"]: row for row in records}
    with (root / "mdm_gate_parent_context.csv").open("r", encoding="utf-8-sig", newline="") as stream:
        gate_reader = csv.DictReader(stream)
        if list(gate_reader.fieldnames or ()) != ["REPORT_NUMBER", "PARTITION", *GATE_PARENT_FIELDS]:
            raise ValueError("mdm_gate_parent_context.csv has an unexpected schema")
        gate_rows = {row["REPORT_NUMBER"]: row for row in gate_reader}
    if set(gate_rows) != set(primary_rows):
        raise ValueError("gate-parent context REPORT_NUMBER set differs from raw primary CSV")
    if set(primary_rows) != set(record_by_key):
        raise ValueError("raw primary CSV REPORT_NUMBER set differs from reconciled modeling records")

    partitions = ("Train", "Validation", *EVAL_PARTITIONS)
    counts = {p: {field: 0 for field in READY_FIELDS} for p in partitions}
    state_counts = {
        p: {field: {state: 0 for state in MDM_V1_1_STATES} for field in READY_FIELDS}
        for p in partitions
    }
    raw_values = {}
    for key, row in primary_rows.items():
        partition = row["PARTITION"]
        if partition not in counts or partition != record_by_key[key]["partition"]:
            raise ValueError(f"raw primary partition mismatch for REPORT_NUMBER {key}")
        for field in READY_FIELDS:
            value = row.get(field)
            raw_values[(key, field)] = value
            if _is_raw_blank(value):
                counts[partition][field] += 1
            if field in record_by_key[key]["features"] and value != record_by_key[key]["features"][field]:
                raise ValueError(f"raw primary value differs from reconciled model feature: {key}/{field}")
            if field == "CROSSING" and value != gate_rows[key]["CROSSING"]:
                raise ValueError(f"raw CROSSING differs from gate-parent context: {key}")

    seen_sidecar = set()
    with (root / "mdm_missingness.csv").open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {"REPORT_NUMBER", "SOURCE_FIELD", "RAW_VALUE", "MISSINGNESS_STATE"}
        if not required.issubset(set(reader.fieldnames or ())):
            raise ValueError("mdm_missingness.csv has an unexpected schema")
        for line_no, row in enumerate(reader, start=2):
            field = row["SOURCE_FIELD"]
            if field not in READY_FIELDS:
                continue
            key = row["REPORT_NUMBER"]
            pair = (key, field)
            if pair in seen_sidecar or pair not in raw_values:
                raise ValueError(f"duplicate/orphan READY missingness sidecar row at line {line_no}")
            seen_sidecar.add(pair)
            raw_value = raw_values[pair]
            if row["RAW_VALUE"] != raw_value:
                raise ValueError(f"raw primary / missingness sidecar value mismatch: {key}/{field}")
            blank = _is_raw_blank(raw_value)
            state = row["MISSINGNESS_STATE"]
            parents = {parent: gate_rows[key][parent] for parent in GATE_PARENT_FIELDS}
            if blank:
                expected_state = classify_blank_target_state(field, parents)
                if state != expected_state:
                    raise ValueError(f"raw blank / gate sidecar state mismatch: {key}/{field}/{state}!={expected_state}")
            elif state not in {"OBSERVED_VALID", "INVALID_OR_OUT_OF_DOMAIN"}:
                raise ValueError(f"nonblank target violates target-cell precedence: {key}/{field}/{state}")
            if state not in state_counts[record_by_key[key]["partition"]][field]:
                raise ValueError(f"unexpected missingness state: {key}/{field}/{state}")
            state_counts[record_by_key[key]["partition"]][field][state] += 1

    expected_pairs = len(primary_rows) * len(READY_FIELDS)
    if len(seen_sidecar) != expected_pairs:
        raise ValueError(f"READY missingness sidecar row count mismatch: {len(seen_sidecar)} != {expected_pairs}")

    totals = {field: sum(counts[p][field] for p in partitions) for field in READY_FIELDS}
    if totals != EXPECTED_RAW_BLANK_TOTALS:
        differences = {field: {"observed": totals[field], "expected": EXPECTED_RAW_BLANK_TOTALS[field]}
                       for field in READY_FIELDS if totals[field] != EXPECTED_RAW_BLANK_TOTALS[field]}
        raise ValueError("raw READY blank totals do not match locked real-data MDM quality report: "
                         + json.dumps(differences, sort_keys=True))
    for partition in partitions:
        for field in READY_FIELDS:
            state_blank = sum(state_counts[partition][field][state]
                               for state in ("ELIGIBLE_BUT_BLANK", "STRUCTURAL_NOT_APPLICABLE",
                                             "GATE_UNKNOWN_PARENT"))
            if state_blank != counts[partition][field]:
                raise ValueError(f"raw blank / sidecar state count mismatch: {partition}/{field}")

    return {
        "definition": 'raw blank iff value is None or str(value).strip() == ""',
        "source": "mdm_primary_set_a.csv raw cells, cross-checked against mdm_missingness.csv",
        "raw_blank_counts_by_partition": counts,
        "raw_blank_totals_by_field": totals,
        "sidecar_state_counts_by_partition": state_counts,
        "expected_real_data_totals": dict(EXPECTED_RAW_BLANK_TOTALS),
        "nonzero_field_count": sum(value > 0 for value in totals.values()),
    }


def _missingness_drift(raw_missingness: Mapping[str, Any],
                       partition_sizes: Mapping[str, int]) -> dict[str, Any]:
    counts = raw_missingness["raw_blank_counts_by_partition"]
    train_rates = {field: counts["Train"][field] / partition_sizes["Train"] for field in READY_FIELDS}
    output = {}
    for partition in ("Train", "Validation", *EVAL_PARTITIONS):
        rates = {field: counts[partition][field] / partition_sizes[partition] for field in READY_FIELDS}
        delta = {field: rates[field] - train_rates[field] for field in READY_FIELDS}
        output[partition] = {
            "raw_blank_counts": dict(counts[partition]),
            "raw_blank_rates": rates,
            "delta_vs_train": delta,
            "max_absolute_delta_vs_train": max(abs(value) for value in delta.values()),
            "mean_absolute_delta_vs_train": mean(abs(value) for value in delta.values()),
        }
    return output


def _fit_temperature_expanded(y: Sequence[int],
                              probabilities: Sequence[Sequence[float]]) -> float:
    if not y:
        raise CalibrationError("probability-calibration subset is empty")
    best_t, best_loss = TEMPERATURE_GRID[0], float("inf")
    for temperature in TEMPERATURE_GRID:
        scaled = []
        for probability in probabilities:
            logits = [math.log(max(1e-15, value)) / temperature for value in probability]
            scaled.append(_softmax(logits))
        loss = _nll(y, scaled)
        if loss < best_loss - 1e-14:
            best_t, best_loss = temperature, loss
    return best_t


def _temperature_ci(y: Sequence[int], probs: Sequence[Sequence[float]], seed: int) -> dict[str, Any]:
    fitted = _fit_temperature_expanded(y, probs)
    temperature_grid = TEMPERATURE_GRID
    rng = random.Random(seed)
    n = len(y)
    values = []
    for _ in range(B):
        idx = [rng.randrange(n) for _ in range(n)]
        values.append(_fit_temperature_expanded([y[i] for i in idx], [probs[i] for i in idx]))
    return {
        "estimate": fitted, "bootstrap_95_ci": [_percentile(values, 0.025), _percentile(values, 0.975)],
        "bootstrap_mean": mean(values), "bootstrap_sd": pstdev(values), "bootstrap_replicates": B,
        "candidate_grid": list(temperature_grid),
        "lower_grid_boundary_hit": fitted == temperature_grid[0],
        "upper_grid_boundary_hit": fitted == temperature_grid[-1],
        "bootstrap_lower_boundary_fraction": sum(v == temperature_grid[0] for v in values) / len(values),
        "bootstrap_upper_boundary_fraction": sum(v == temperature_grid[-1] for v in values) / len(values),
        "note": "Temperature is selected on the fixed finite candidate grid; CI reflects row-resampling instability, not continuous-parameter uncertainty. Boundary hits mean the reported optimum is grid-limited.",

    }


def _salt_split(rows: Sequence[dict[str, Any]], salt: str):
    left, right = [], []
    for row in rows:
        digest = hashlib.sha256((salt + "|" + row["key"]).encode("utf-8")).digest()
        (left if digest[0] < 128 else right).append(row)
    if not left or not right:
        raise CalibrationError(f"empty calibration role for salt {salt}")
    return left, right


def run_revision_diagnostics(input_dir: str | Path, class_map_path: str | Path | None = None) -> dict[str, Any]:
    data = load_dataset(input_dir, class_map_path, enforce_locked_counts=True)
    records = data["records"]
    part = {name: [r for r in records if r["partition"] == name]
            for name in ("Train", "Validation", *EVAL_PARTITIONS)}
    train, validation = part["Train"], part["Validation"]
    if tuple(len(part[x]) for x in ("Train", "Validation", "Test_1", "Test_2", "Partial_2026")) != (985, 377, 247, 374, 88):
        raise ValueError("locked partition sizes changed")
    encoder, feature_names = _fit_encoder(train)
    x_train = [_encode(r, encoder, feature_names) for r in train]
    y_train = [r["y"] for r in train]
    counts = Counter(y_train)
    weights = [len(y_train) / (8.0 * counts[c]) for c in range(8)]
    fitted = {
        "empirical_prior": _fit_prior(y_train),
        "multinomial_logistic": _fit_logistic(x_train, y_train, len(feature_names)),
        "class_balanced_multinomial_logistic": _fit_weighted_logistic(x_train, y_train, len(feature_names)),
        "nonlinear_tree_ensemble": _fit_tree_ensemble(x_train, y_train, seed=SEED, n_trees=FOREST_TREES),
    }

    def raw_probs(rows):
        result = {name: [] for name in fitted}
        for r in rows:
            x = _encode(r, encoder, feature_names)
            result["empirical_prior"].append(list(fitted["empirical_prior"]))
            result["multinomial_logistic"].append(_predict_linear(fitted["multinomial_logistic"], x))
            result["class_balanced_multinomial_logistic"].append(_predict_linear(fitted["class_balanced_multinomial_logistic"], x))
            result["nonlinear_tree_ensemble"].append(_predict_ensemble(fitted["nonlinear_tree_ensemble"], x))
        for p in result["class_balanced_multinomial_logistic"]:
            result.setdefault("balanced_logistic_prior_corrected", []).append(_prior_correct(p, weights))
        return result

    cal_rows, conf_rows = _salt_split(validation, "TP-Cause-L3-v1-seed-42")
    if len(cal_rows) != 196 or len(conf_rows) != 181:
        raise ValueError("canonical Validation split no longer yields 196/181")
    cal_raw, conf_raw = raw_probs(cal_rows), raw_probs(conf_rows)
    y_cal, y_conf = [r["y"] for r in cal_rows], [r["y"] for r in conf_rows]
    temperatures, temperature_cis, conf_probs, thresholds = {}, {}, {}, {}
    for arm in MODEL_ARMS:
        temperature_source = cal_raw[arm]
        temperatures[arm] = _fit_temperature_expanded(y_cal, temperature_source)
        temperature_cis[arm] = _temperature_ci(y_cal, temperature_source, SEED + 100 + MODEL_ARMS.index(arm))
        conf_probs[arm] = [_temperature_scale(p, temperatures[arm]) for p in conf_raw[arm]]
        thresholds[arm] = {}
        for method in ("LAC", "APS"):
            scores = _conformal_scores(y_conf, conf_probs[arm], method)
            thresholds[arm][method] = {a: _conformal_quantile(scores, a) for a in ALPHAS}

    # Freeze all fitted state before predictions on any evaluation partition.
    evaluations = {}
    for partition in EVAL_PARTITIONS:
        subset = part[partition]
        y = [r["y"] for r in subset]
        raw = raw_probs(subset)
        evaluations[partition] = {}
        for arm in MODEL_ARMS:
            probs = [_temperature_scale(p, temperatures[arm]) for p in raw[arm]]
            metrics = _classification(y, probs)
            metrics["bootstrap_95_ci"] = _bootstrap_ci(
                y, probs, SEED + 1000 * (EVAL_PARTITIONS.index(partition) + 1) + MODEL_ARMS.index(arm)
            )
            metrics["calibration"] = {
                "multiclass_brier_score": metrics["multiclass_brier_score"],
                **_ece_reliability(y, probs, 10),
            }
            metrics["conformal"] = {
                method: _conformal_detail(y, probs, thresholds[arm][method], method)
                for method in ("LAC", "APS")
            }
            evaluations[partition][arm] = metrics

    # Partition class counts and prevalence drift, with Partial_2026 explicitly preliminary.
    class_counts = {}
    for name in ("Train", "Validation", *EVAL_PARTITIONS):
        y = [r["y"] for r in part[name]]
        counts_here = Counter(y)
        class_counts[name] = {
            "n": len(y),
            "classes": {f"C{i + 1:02d}": {"count": counts_here[i], "proportion": counts_here[i] / len(y)}
                        for i in range(8)},
        }
    train_y = [r["y"] for r in train]
    class_drift = {
        name: _distribution_drift(train_y, [r["y"] for r in part[name]])
        for name in ("Train", "Validation", *EVAL_PARTITIONS)
    }
    raw_missingness = _raw_missingness_by_partition(input_dir, records)
    partition_sizes = {name: len(part[name]) for name in ("Train", "Validation", *EVAL_PARTITIONS)}
    missingness = _missingness_drift(raw_missingness, partition_sizes)

    # Twenty pre-registered SHA-256 split salts: Train model state remains fixed.
    split_sensitivity = []
    raw_eval = {p: raw_probs(part[p]) for p in EVAL_PARTITIONS}
    for salt in SPLIT_SALTS:
        p_rows, c_rows = _salt_split(validation, salt)
        yp, yc = [r["y"] for r in p_rows], [r["y"] for r in c_rows]
        p_raw, c_raw = raw_probs(p_rows), raw_probs(c_rows)
        salt_arms = {}
        for arm in MODEL_ARMS:
            temp = _fit_temperature_expanded(yp, p_raw[arm])
            c_cal = [_temperature_scale(p, temp) for p in c_raw[arm]]
            salt_arms[arm] = {"temperature": temp, "partitions": {}}
            for method in ("LAC", "APS"):
                scores = _conformal_scores(yc, c_cal, method)
                q = {a: _conformal_quantile(scores, a) for a in ALPHAS}
                salt_arms[arm][method] = {str(a): (q[a] if math.isfinite(q[a]) else None) for a in ALPHAS}
                for partition in EVAL_PARTITIONS:
                    y_eval = [r["y"] for r in part[partition]]
                    pred = [_temperature_scale(p, temp) for p in raw_eval[partition][arm]]
                    salt_arms[arm]["partitions"].setdefault(partition, {}).setdefault(method, {})
                    for alpha in ALPHAS:
                        ss = _sets(pred, q[alpha], method)
                        sizes = [len(s) for s in ss]
                        salt_arms[arm]["partitions"][partition][method][str(alpha)] = {
                            "coverage": sum(y_eval[i] in ss[i] for i in range(len(y_eval))) / len(y_eval),
                            "mean_set_size": mean(sizes),
                        }
        split_sensitivity.append({"salt": salt, "probability_calibration_n": len(p_rows),
                                  "conformal_calibration_n": len(c_rows), "models": salt_arms})

    sensitivity_summary = {}
    for arm in MODEL_ARMS:
        temps = [x["models"][arm]["temperature"] for x in split_sensitivity]
        sensitivity_summary[arm] = {
            "temperature": {"mean": mean(temps), "min": min(temps), "max": max(temps), "sd": pstdev(temps)},
            "conformal_quantiles": {},
            "test_coverage_and_mean_set_size": {},
        }
        for method in ("LAC", "APS"):
            sensitivity_summary[arm]["conformal_quantiles"][method] = {}
            for alpha in ALPHAS:
                vals = [x["models"][arm][method][str(alpha)] for x in split_sensitivity]
                finite = [v for v in vals if v is not None]
                sensitivity_summary[arm]["conformal_quantiles"][method][str(alpha)] = {
                    "mean": mean(finite) if finite else None, "min": min(finite) if finite else None,
                    "max": max(finite) if finite else None, "sd": pstdev(finite) if finite else None,
                    "infinite_count": len(vals) - len(finite),
                }
        for partition in ("Test_1", "Test_2"):
            sensitivity_summary[arm]["test_coverage_and_mean_set_size"][partition] = {}
            for method in ("LAC", "APS"):
                for alpha in ALPHAS:
                    cov = [x["models"][arm]["partitions"][partition][method][str(alpha)]["coverage"]
                           for x in split_sensitivity]
                    sizes = [x["models"][arm]["partitions"][partition][method][str(alpha)]["mean_set_size"]
                             for x in split_sensitivity]
                    sensitivity_summary[arm]["test_coverage_and_mean_set_size"][partition].setdefault(method, {})[str(alpha)] = {
                        "coverage": {"mean": mean(cov), "min": min(cov), "max": max(cov), "sd": pstdev(cov)},
                        "mean_set_size": {"mean": mean(sizes), "min": min(sizes), "max": max(sizes), "sd": pstdev(sizes)},
                    }

    n_conf = len(conf_rows)
    ceiling = {str(a): {
        "n": n_conf, "required_order_statistic_k": math.ceil((n_conf + 1) * (1 - a)),
        "finite_quantile": math.ceil((n_conf + 1) * (1 - a)) <= n_conf,
        "at_maximum_order_statistic": math.ceil((n_conf + 1) * (1 - a)) == n_conf,
    } for a in ALPHAS}
    return {
        "specification": "TP-Cause Layer 3 Revision Diagnostics v1.1",
        "status": "DIAGNOSTICS_PENDING_SCIENTIFIC_REVIEW",
        "seed": SEED, "bootstrap_replicates": B, "bootstrap_seed_policy": "fixed deterministic seeds derived from 42",
        "input_rows": len(records), "partition_counts": data["partition_counts"],
        "ready_fields": list(READY_FIELDS), "feature_fields": list(MODEL_FEATURE_FIELDS),
        "gate_parent_fields_excluded": list(GATE_PARENT_FIELDS), "feature_names": feature_names,
        "feature_count": len(feature_names),
        "fit_boundary": "Train only (985 rows); encoder and all estimators fit only on Train",
        "validation_roles": {"probability_calibration_n": len(cal_rows), "conformal_calibration_n": len(conf_rows),
                             "disjoint": True, "canonical_split_salt": "TP-Cause-L3-v1-seed-42"},
        "test_boundary": "Test_1 and Test_2 frozen evaluation only; Partial_2026 unpooled preliminary-reporting slice",
        "partition_roles": {
            "Train": "fit-only",
            "Validation": "disjoint probability-calibration and conformal-calibration roles",
            "Test_1": "frozen temporal generalization evaluation",
            "Test_2": "frozen temporal generalization evaluation",
            "Partial_2026": "PRELIMINARY_REPORTING_SLICE; unpooled and not a full-year equivalent",
        },
        "class_counts_and_proportions": class_counts,
        "temporal_class_prevalence_drift_vs_train": class_drift,
        "missingness_rate_drift": missingness,
        "raw_missingness_audit": raw_missingness,
        "models": {arm: {"temperature": temperatures[arm], "temperature_bootstrap_ci": temperature_cis[arm]}
                   for arm in MODEL_ARMS},
        "evaluation": evaluations,
        "conformal_finite_sample_quantile_ceiling": {
            "calibration_n": n_conf, "alpha_diagnostics": ceiling,
            "interpretation": "At alpha=0.01 the quantile uses the maximum calibration order statistic; the nominal tail resolution is 1/(n+1), so the estimate is highly sensitive to individual calibration scores.",
        },
        "validation_split_sensitivity": {
            "fixed_salts": list(SPLIT_SALTS), "replicates": len(SPLIT_SALTS),
            "summary": sensitivity_summary, "replicate_details": split_sensitivity,
        },
        "leakage_boundary": {
            "test_partitions_used_for_fit_calibration_or_quantiles": [],
            "partial_2026_pooled": False,
        },
    }


def write_revision_diagnostics(result: Mapping[str, Any], output_path: str | Path,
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
        raise ValueError("diagnostics output must be outside read-only Layer 2 input")
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    io_guard.safe_write_output(path, payload, allowed_output_root=path.parent,
                               repository_root=Path(__file__).resolve().parents[2])
