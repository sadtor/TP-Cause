"""Leakage-controlled Layer 3 baseline v1.1 for TP-Cause.

Standard-library implementation. Reads only the three approved Layer 2 CSV
artifacts and config/class_index_map.json. It never writes to the Layer 2
materialization directory. Model fitting is Train-only; Validation is split
by a stable hash of REPORT_NUMBER into disjoint probability-calibration and
conformal-calibration subsets. Test_1/Test_2 are evaluation-only.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import Counter
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

from . import io_guard
from .gate_policy import (GATE_PARENT_FIELDS, classify_blank_target_state, is_raw_blank)

READY_FIELDS = (
    "MOP_PSIG", "PIR_RADIUS", "OFF_WATER_DEPTH", "WATER_DEPTH",
    "ONSHORE_STATE_ABBREVIATION", "OFFSHORE_STATE_ABBREVIATION",
    "OFFSHORE_COUNTY_NAME", "FEDERAL", "LOCATION_TYPE", "CROSSING",
    "PIPE_FACILITY_TYPE", "CLASS_LOCATION_TYPE", "PRESSURE_RESTRICTION_IND",
)
# Full raw Layer 2 primary artifact schema. Non-READY columns are schema-checked
# only; the loader never reads their cell values into modeling records.
PRIMARY_SET_A_ALL = (
    "COMMODITY_RELEASED_TYPE", "ON_OFF_SHORE", "ONSHORE_STATE_ABBREVIATION",
    "FEDERAL", "LOCATION_TYPE", "CROSSING", "BRIDGE_CROSSING_IND", "BRIDGE_TYPE",
    "RAILROAD_CROSSING_IND", "RAILROAD_TYPE", "ROAD_CROSSING_IND", "ROAD_TYPE",
    "WATER_CROSSING_IND", "WATER_TYPE", "WATER_DEPTH", "WATER_SUBTYPE",
    "CROSSING_100_FEET", "OFF_WATER_DEPTH", "OFF_ACCIDENT_ORIGIN",
    "OFFSHORE_STATE_ABBREVIATION", "OFFSHORE_COUNTY_NAME", "OCS_TYPE",
    "OFF_AREA_ACCIDENT_TYPE", "PIPE_FACILITY_TYPE", "SYSTEM_PART_INVOLVED",
    "CLASS_LOCATION_TYPE", "COULD_BE_HCA", "DETERMINATION_METHOD", "PIR_RADIUS",
    "MOP_PSIG", "PRESSURE_RESTRICTION_IND", "PIPELINE_FUNCTION", "SCADA_IN_PLACE_IND",
)
NUMERIC_FIELDS = ("MOP_PSIG", "PIR_RADIUS", "OFF_WATER_DEPTH", "WATER_DEPTH")
MODEL_FEATURE_FIELDS = tuple(x for x in READY_FIELDS if x not in GATE_PARENT_FIELDS)
CATEGORICAL_FIELDS = tuple(x for x in MODEL_FEATURE_FIELDS if x not in NUMERIC_FIELDS)
PARTITION_COUNTS = {
    "Train": 985, "Validation": 377, "Test_1": 247,
    "Test_2": 374, "Partial_2026": 88,
}
PARTITION_YEARS = {
    "Train": (2010, 2017), "Validation": (2018, 2020),
    "Test_1": (2021, 2022), "Test_2": (2023, 2025),
    "Partial_2026": (2026, 2026),
}
ALPHAS = (0.01, 0.05, 0.10)
SEED = 42
LOGISTIC_EPOCHS = 100
LOGISTIC_LEARNING_RATE = 0.035
LOGISTIC_L2 = 0.001
LOGISTIC_MODEL_ID = "multinomial_logistic_sgd_v1"
PRIOR_MODEL_ID = "empirical_class_prior_v1"
CLASS_MAP_CANONICAL_SHA256 = "ddd96267b8f6b61189650ea79bca6355bc0d5721736dcee624a0e071ed1f7411"


class Layer3Error(ValueError):
    """Base error for a fail-closed Layer 3 contract violation."""


class InputContractError(Layer3Error):
    pass


class PartitionIntegrityError(Layer3Error):
    pass


class FeatureIsolationError(Layer3Error):
    pass


class CalibrationError(Layer3Error):
    pass


def _read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            headers = list(reader.fieldnames or ())
            if not headers or len(headers) != len(set(headers)):
                raise InputContractError(f"{path.name}: empty or duplicate CSV headers")
            rows = []
            for line_no, row in enumerate(reader, start=2):
                if None in row or any(value is None for value in row.values()):
                    raise InputContractError(f"{path.name}: ragged row at line {line_no}")
                rows.append(dict(row))
            return headers, rows
    except OSError as exc:
        raise InputContractError(f"cannot read approved input {path}: {exc}") from exc


def _load_class_map(path: Path) -> tuple[dict[str, int], dict[int, str]]:
    try:
        obj = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise InputContractError(f"cannot read class map {path}: {exc}") from exc
    if not isinstance(obj, dict):
        raise InputContractError("class_index_map must be a JSON object")
    if obj.get("mapping_version") != "1.0" or obj.get("target_field") != "CAUSE":
        raise InputContractError("unsupported class_index_map version or target")
    canonical = (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    if hashlib.sha256(canonical).hexdigest() != CLASS_MAP_CANONICAL_SHA256:
        raise InputContractError("class_index_map does not match the canonical version-controlled artifact")
    items = obj.get("classes")
    if not isinstance(items, list) or len(items) != 8:
        raise InputContractError("class_index_map must define exactly eight classes")
    raw_to_index: dict[str, int] = {}
    index_to_id: dict[int, str] = {}
    for item in items:
        raw, idx, class_id = item.get("raw_value"), item.get("index"), item.get("id")
        if not isinstance(raw, str) or not isinstance(class_id, str) or type(idx) is not int:
            raise InputContractError("malformed class_index_map entry")
        if raw in raw_to_index or idx in index_to_id:
            raise InputContractError("duplicate class raw value or index")
        raw_to_index[raw] = idx
        index_to_id[idx] = class_id
    if set(raw_to_index.values()) != set(range(8)):
        raise InputContractError("class indices must be exactly 0..7")
    return raw_to_index, index_to_id


def _canonical_int(value: str, label: str) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise PartitionIntegrityError(f"{label} is not an integer: {value!r}") from exc
    if str(parsed) != str(value).strip():
        raise PartitionIntegrityError(f"{label} is not canonical: {value!r}")
    return parsed


def _partition_for_year(year: int) -> str:
    for name, (start, end) in PARTITION_YEARS.items():
        if start <= year <= end:
            return name
    raise PartitionIntegrityError(f"year outside locked partitions: {year}")


def _validate_artifact_headers(primary_headers: Sequence[str],
                               manifest_headers: Sequence[str],
                               missing_headers: Sequence[str]) -> None:
    expected_primary = [
        "REPORT_NUMBER", "IYEAR", "PARTITION", "CAUSE_RAW", "CAUSE_ID", "CAUSE_INDEX",
        *PRIMARY_SET_A_ALL,
    ]
    if list(primary_headers) != expected_primary:
        raise FeatureIsolationError(
            "mdm_primary_set_a.csv header differs from the exact locked Layer 2 primary artifact schema"
        )
    if list(manifest_headers) != [
        "REPORT_NUMBER", "IYEAR", "PARTITION", "CAUSE_RAW", "CAUSE_ID", "CAUSE_INDEX", "FEATURE_VIEW"
    ]:
        raise InputContractError("mdm_row_manifest.csv header does not match the locked row-manifest contract")
    if list(missing_headers) != [
        "REPORT_NUMBER", "SOURCE_FIELD", "RAW_VALUE", "MISSINGNESS_STATE"
    ]:
        raise InputContractError("mdm_missingness.csv header does not match the locked missingness contract")


def load_dataset(input_dir: str | Path, class_map_path: str | Path | None = None,
                 *, enforce_locked_counts: bool = True) -> dict[str, Any]:
    """Load and reconcile only the approved Layer 2 artifacts.

    input_dir must be the existing, read-only Layer 2 output directory.
    This function performs no writes.
    """
    root = Path(input_dir)
    if class_map_path is None:
        class_map_path = Path(__file__).resolve().parents[2] / "config" / "class_index_map.json"
    class_map_path = Path(class_map_path)
    primary_h, primary = _read_csv(root / "mdm_primary_set_a.csv")
    manifest_h, manifest = _read_csv(root / "mdm_row_manifest.csv")
    missing_h, missing = _read_csv(root / "mdm_missingness.csv")
    _validate_artifact_headers(primary_h, manifest_h, missing_h)
    gate_h, gate_rows = _read_csv(root / "mdm_gate_parent_context.csv")
    if gate_h != ["REPORT_NUMBER", "PARTITION", *GATE_PARENT_FIELDS]:
        raise FeatureIsolationError("mdm_gate_parent_context.csv header differs from the exact v1.1 gate-parent contract")
    gate_by_key = {}
    for gate_row in gate_rows:
        key = gate_row["REPORT_NUMBER"]
        if not key or key in gate_by_key:
            raise InputContractError("blank or duplicate REPORT_NUMBER in gate-parent context")
        gate_by_key[key] = gate_row
    raw_to_index, index_to_id = _load_class_map(class_map_path)

    if len(primary) != len(manifest):
        raise InputContractError("primary and row-manifest row counts differ")
    if len(gate_rows) != len(primary):
        raise InputContractError("gate-parent context row count differs from primary artifact")
    if enforce_locked_counts and len(primary) != sum(PARTITION_COUNTS.values()):
        raise PartitionIntegrityError(f"expected 2,071 rows; observed {len(primary)}")

    manifest_by_key: dict[str, dict[str, str]] = {}
    for row in manifest:
        key = row["REPORT_NUMBER"]
        if not key or key in manifest_by_key:
            raise InputContractError("blank or duplicate REPORT_NUMBER in row manifest")
        manifest_by_key[key] = row

    missing_by_key_field: dict[tuple[str, str], tuple[str, str]] = {}
    for row in missing:
        field = row["SOURCE_FIELD"]
        if field not in READY_FIELDS:
            continue
        key = (row["REPORT_NUMBER"], field)
        if key in missing_by_key_field:
            raise InputContractError(f"duplicate READY missingness record: {key}")
        missing_by_key_field[key] = (row["RAW_VALUE"], row["MISSINGNESS_STATE"])

    expected_missing_keys = {(r["REPORT_NUMBER"], f) for r in primary for f in READY_FIELDS}
    if set(missing_by_key_field) != expected_missing_keys:
        raise InputContractError("READY-field missingness records do not reconcile exactly to primary rows")

    records: list[dict[str, Any]] = []
    seen: set[str] = set()
    counts = Counter()
    for pos, row in enumerate(primary):
        key = row["REPORT_NUMBER"]
        if not key or key in seen:
            raise InputContractError(f"blank or duplicate primary REPORT_NUMBER at row {pos + 2}")
        seen.add(key)
        m = manifest_by_key.get(key)
        if m is None:
            raise InputContractError(f"primary row missing from row manifest: {key}")
        year = _canonical_int(row["IYEAR"], "primary IYEAR")
        manifest_year = _canonical_int(m["IYEAR"], "manifest IYEAR")
        expected_partition = _partition_for_year(year)
        if year != manifest_year or row["PARTITION"] != expected_partition or m["PARTITION"] != expected_partition:
            raise PartitionIntegrityError(f"temporal metadata disagreement for REPORT_NUMBER {key}")
        if (row["CAUSE_RAW"] != m["CAUSE_RAW"] or row["CAUSE_ID"] != m["CAUSE_ID"]
                or row["CAUSE_INDEX"] != m["CAUSE_INDEX"]):
            raise InputContractError(f"target/manifest disagreement for REPORT_NUMBER {key}")
        raw = row["CAUSE_RAW"]
        if raw not in raw_to_index or _canonical_int(row["CAUSE_INDEX"], "CAUSE_INDEX") != raw_to_index[raw]:
            raise InputContractError(f"target does not match locked class map for REPORT_NUMBER {key}")
        if row["CAUSE_ID"] != index_to_id[raw_to_index[raw]]:
            raise InputContractError(f"CAUSE_ID mismatch for REPORT_NUMBER {key}")

        gate = gate_by_key.get(key)
        if gate is None or gate["PARTITION"] != expected_partition:
            raise InputContractError(f"missing or temporally inconsistent gate-parent context for {key}")
        parents = {field: gate[field] for field in GATE_PARENT_FIELDS}
        for field in ("ON_OFF_SHORE", "OFF_ACCIDENT_ORIGIN", "CROSSING", "WATER_CROSSING_IND"):
            if field in row and row[field] != parents[field]:
                raise InputContractError(f"gate-parent context disagrees with primary raw value: {key}/{field}")
        features: dict[str, str] = {}
        for field in READY_FIELDS:
            value = row[field]
            missing_raw, state = missing_by_key_field[(key, field)]
            if missing_raw != value:
                raise InputContractError(f"missingness raw-value mismatch for {key}/{field}")
            if is_raw_blank(value):
                expected_state = classify_blank_target_state(field, parents)
                if state != expected_state:
                    raise InputContractError(
                        f"READY blank gate-state mismatch for {key}/{field}: {state} != {expected_state}"
                    )
            elif state not in {"OBSERVED_VALID", "INVALID_OR_OUT_OF_DOMAIN"}:
                raise InputContractError(
                    f"nonblank READY target violated target-cell precedence for {key}/{field}: {state}"
                )
            if field in MODEL_FEATURE_FIELDS:
                features[field] = value
        records.append({
            "key": key, "year": year, "partition": expected_partition,
            "y": raw_to_index[raw], "features": features,
        })
        counts[expected_partition] += 1

    if seen != set(manifest_by_key) or seen != set(gate_by_key):
        raise InputContractError("primary, row-manifest, and gate-parent context REPORT_NUMBER sets differ")
    for name, expected in PARTITION_COUNTS.items():
        if enforce_locked_counts and counts[name] != expected:
            raise PartitionIntegrityError(f"{name}: expected {expected} rows, observed {counts[name]}")
        if counts[name] == 0:
            raise PartitionIntegrityError(f"partition {name} is empty")
    return {
        "records": records, "class_ids": [index_to_id[i] for i in range(8)],
        "partition_counts": dict(counts), "input_row_count": len(records),
        "ready_fields": list(READY_FIELDS), "feature_fields": list(MODEL_FEATURE_FIELDS),
    }


def _numeric_value(field: str, raw: str) -> float | None:
    if raw.strip() == "":
        return None
    if field == "WATER_DEPTH" and raw == "UNKNOWN":
        return None
    try:
        value = float(raw)
    except ValueError as exc:
        raise FeatureIsolationError(f"non-numeric nonblank value in numeric READY field {field}: {raw!r}") from exc
    if not math.isfinite(value):
        raise FeatureIsolationError(f"non-finite numeric value in {field}")
    return value


def _fit_encoder(train: Sequence[dict[str, Any]]) -> tuple[dict[str, Any], list[str]]:
    state: dict[str, Any] = {"numeric": {}, "categorical": {}}
    names: list[str] = []
    for field in NUMERIC_FIELDS:
        values = [_numeric_value(field, r["features"][field]) for r in train]
        observed = [v for v in values if v is not None]
        if not observed:
            raise FeatureIsolationError(f"numeric field has no observed Train values: {field}")
        mean = sum(observed) / len(observed)
        variance = sum((x - mean) ** 2 for x in observed) / len(observed)
        scale = math.sqrt(variance) or 1.0
        median_values = sorted(observed)
        mid = len(median_values) // 2
        median = (median_values[mid] if len(median_values) % 2 else
                  (median_values[mid - 1] + median_values[mid]) / 2)
        state["numeric"][field] = {"mean": mean, "scale": scale, "median": median}
        names.append(field)
    for field in CATEGORICAL_FIELDS:
        vocab = sorted({r["features"][field] for r in train if r["features"][field].strip()})
        state["categorical"][field] = vocab
        names.extend(f"{field}=={token}" for token in vocab)
    return state, names


def _encode(record: dict[str, Any], state: Mapping[str, Any], names: Sequence[str]) -> list[float]:
    index = {name: i for i, name in enumerate(names)}
    vector = [0.0] * len(names)
    for field in NUMERIC_FIELDS:
        raw = record["features"][field]
        blank = raw.strip() == ""
        value = _numeric_value(field, raw)
        spec = state["numeric"][field]
        imputed = spec["median"] if value is None else value
        vector[index[field]] = (imputed - spec["mean"]) / spec["scale"]
    for field in CATEGORICAL_FIELDS:
        raw = record["features"][field]
        vocab = state["categorical"][field]
        if raw in vocab and raw.strip():
            vector[index[f"{field}=={raw}"]] = 1.0
    return vector


def _softmax(logits: Sequence[float]) -> list[float]:
    maximum = max(logits)
    exps = [math.exp(max(-700.0, x - maximum)) for x in logits]
    total = sum(exps)
    return [x / total for x in exps]


def _fit_logistic(x: Sequence[Sequence[float]], y: Sequence[int], n_features: int,
                  *, epochs: int = LOGISTIC_EPOCHS) -> list[list[float]]:
    """Deterministic full-batch multinomial logistic gradient descent; Train-only inputs."""
    weights = [[0.0] * (n_features + 1) for _ in range(8)]
    n = len(x)
    sparse_rows = [[(j, value) for j, value in enumerate(row) if value] for row in x]
    for epoch in range(epochs):
        grad = [[0.0] * (n_features + 1) for _ in range(8)]
        for sparse, target in zip(sparse_rows, y):
            logits = [weights[c][0] + sum(weights[c][j + 1] * value
                      for j, value in sparse) for c in range(8)]
            probs = _softmax(logits)
            for c in range(8):
                error = probs[c] - (1.0 if c == target else 0.0)
                grad[c][0] += error
                for j, value in sparse:
                    grad[c][j + 1] += error * value
        rate = LOGISTIC_LEARNING_RATE / math.sqrt(1.0 + epoch / 20.0)
        for c in range(8):
            weights[c][0] -= rate * grad[c][0] / n
            for j in range(n_features):
                weights[c][j + 1] -= rate * (
                    grad[c][j + 1] / n + LOGISTIC_L2 * weights[c][j + 1]
                )
    return weights


def _predict_logistic(weights: Sequence[Sequence[float]], x: Sequence[float]) -> list[float]:
    logits = [w[0] + sum(w[j + 1] * value for j, value in enumerate(x) if value)
              for w in weights]
    return _softmax(logits)


def _fit_prior(y: Sequence[int]) -> list[float]:
    counts = Counter(y)
    total = len(y)
    # Jeffreys smoothing prevents zero-probability classes in the baseline.
    return [(counts[c] + 0.5) / (total + 4.0) for c in range(8)]


def _nll(y: Sequence[int], probabilities: Sequence[Sequence[float]]) -> float:
    return -sum(math.log(max(1e-15, p[t])) for t, p in zip(y, probabilities)) / len(y)


def _fit_temperature(y: Sequence[int], probabilities: Sequence[Sequence[float]]) -> float:
    if not y:
        raise CalibrationError("probability-calibration subset is empty")
    # Fixed deterministic grid; no Test data and no adaptive hyperparameter search.
    candidates = [0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.25,
                  1.50, 1.75, 2.00, 2.50, 3.00, 4.00]
    best_t, best_loss = 1.0, float("inf")
    for temperature in candidates:
        scaled = []
        for p in probabilities:
            logits = [math.log(max(1e-15, v)) / temperature for v in p]
            scaled.append(_softmax(logits))
        loss = _nll(y, scaled)
        if loss < best_loss - 1e-14:
            best_t, best_loss = temperature, loss
    return best_t


def _temperature_scale(probabilities: Sequence[float], temperature: float) -> list[float]:
    return _softmax([math.log(max(1e-15, p)) / temperature for p in probabilities])


def _validation_split(rows: Sequence[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Stable hash split independent of outcomes: 50/50 disjoint validation roles."""
    probability_cal, conformal_cal = [], []
    for row in rows:
        digest = hashlib.sha256((f"TP-Cause-L3-v1-seed-{SEED}|" + row["key"]).encode("utf-8")).digest()
        (probability_cal if digest[0] < 128 else conformal_cal).append(row)
    if not probability_cal or not conformal_cal:
        raise CalibrationError("stable Validation split produced an empty calibration role")
    return probability_cal, conformal_cal


def _conformal_quantile(scores: Sequence[float], alpha: float) -> float:
    if not scores:
        raise CalibrationError("conformal calibration subset is empty")
    ordered = sorted(scores)
    k = math.ceil((len(ordered) + 1) * (1.0 - alpha))
    return float("inf") if k > len(ordered) else ordered[k - 1]


def _prediction_set(probabilities: Sequence[float], threshold: float) -> list[int]:
    # Preserve the mathematically defined set, including an empty set if it occurs.
    return [i for i, p in enumerate(probabilities) if 1.0 - p <= threshold]


def _metrics(y: Sequence[int], probabilities: Sequence[Sequence[float]],
             class_ids: Sequence[str], alphas: Sequence[float],
             thresholds: Mapping[float, float]) -> dict[str, Any]:
    if not y:
        raise InputContractError("cannot evaluate an empty partition")
    predictions = [max(range(8), key=lambda i: p[i]) for p in probabilities]
    confusion = [[0] * 8 for _ in range(8)]
    for actual, predicted in zip(y, predictions):
        confusion[actual][predicted] += 1
    per_class = {}
    f1s, recalls = [], []
    for c, class_id in enumerate(class_ids):
        tp = confusion[c][c]
        fp = sum(confusion[r][c] for r in range(8) if r != c)
        fn = sum(confusion[c][j] for j in range(8) if j != c)
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        per_class[class_id] = {"support": sum(confusion[c]), "precision": precision,
                               "recall": recall, "f1": f1}
        f1s.append(f1)
        recalls.append(recall)
    sets = {}
    for alpha in alphas:
        threshold = thresholds[alpha]
        prediction_sets = [_prediction_set(p, threshold) for p in probabilities]
        sets[str(alpha)] = {
            "threshold": threshold if math.isfinite(threshold) else None,
            "threshold_is_infinite": not math.isfinite(threshold),
            "empirical_coverage": sum(actual in pred for actual, pred in zip(y, prediction_sets)) / len(y),
            "mean_set_size": sum(len(pred) for pred in prediction_sets) / len(y),
            "singleton_rate": sum(len(pred) == 1 for pred in prediction_sets) / len(y),
            "empty_rate": sum(len(pred) == 0 for pred in prediction_sets) / len(y),
        }
    return {
        "n": len(y),
        "accuracy": sum(a == p for a, p in zip(y, predictions)) / len(y),
        "macro_f1": sum(f1s) / 8,
        "balanced_accuracy": sum(recalls) / 8,
        "log_loss": _nll(y, probabilities),
        "per_class": per_class,
        "confusion_matrix": confusion,
        "conformal": sets,
    }


def run_baseline(input_dir: str | Path, class_map_path: str | Path | None = None,
                 *, alphas: Sequence[float] = ALPHAS,
                 enforce_locked_counts: bool = True) -> dict[str, Any]:
    """Fit locked baselines, calibrate on disjoint Validation subsets, evaluate frozen partitions.

    No hyperparameter search is performed. All learned preprocessing/model state
    comes from Train. Probability temperature comes from Validation-Cal.
    Split-conformal thresholds come from disjoint Validation-Conformal only.
    Test_1, Test_2, and Partial_2026 are read only after all fitted state is frozen.
    """
    alpha_values = tuple(float(a) for a in alphas)
    if not alpha_values or any(not 0.0 < a < 1.0 for a in alpha_values):
        raise ValueError("alphas must be nonempty values strictly between 0 and 1")
    data = load_dataset(input_dir, class_map_path, enforce_locked_counts=enforce_locked_counts)
    rows = data["records"]
    train = [r for r in rows if r["partition"] == "Train"]
    validation = [r for r in rows if r["partition"] == "Validation"]
    if len(train) < 8:
        raise InputContractError("Train partition is too small for eight-class baseline")
    if {r["y"] for r in train} != set(range(8)):
        raise InputContractError("Train must contain all eight locked CAUSE classes")
    probability_cal, conformal_cal = _validation_split(validation)

    encoder, feature_names = _fit_encoder(train)
    x_train = [_encode(r, encoder, feature_names) for r in train]
    y_train = [r["y"] for r in train]
    weights = _fit_logistic(x_train, y_train, len(feature_names))
    prior = _fit_prior(y_train)

    def raw_probs(record: dict[str, Any]) -> tuple[list[float], list[float]]:
        vector = _encode(record, encoder, feature_names)
        return _predict_logistic(weights, vector), list(prior)

    cal_log_raw, cal_prior_raw = zip(*(raw_probs(r) for r in probability_cal))
    y_cal = [r["y"] for r in probability_cal]
    log_temperature = _fit_temperature(y_cal, cal_log_raw)
    prior_temperature = _fit_temperature(y_cal, cal_prior_raw)

    conf_log_raw, conf_prior_raw = zip(*(raw_probs(r) for r in conformal_cal))
    conf_log = [_temperature_scale(p, log_temperature) for p in conf_log_raw]
    conf_prior = [_temperature_scale(p, prior_temperature) for p in conf_prior_raw]
    y_conf = [r["y"] for r in conformal_cal]
    thresholds = {}
    for alpha in alpha_values:
        scores_log = [1.0 - p[target] for target, p in zip(y_conf, conf_log)]
        scores_prior = [1.0 - p[target] for target, p in zip(y_conf, conf_prior)]
        thresholds[("logistic", alpha)] = _conformal_quantile(scores_log, alpha)
        thresholds[("prior", alpha)] = _conformal_quantile(scores_prior, alpha)

    # Freeze all fitted objects before opening the evaluation partitions.
    frozen = {
        "encoder": encoder, "feature_names": feature_names, "weights": weights,
        "prior": prior, "log_temperature": log_temperature,
        "prior_temperature": prior_temperature, "thresholds": thresholds,
    }
    evaluations = {}
    for partition in ("Test_1", "Test_2", "Partial_2026"):
        subset = [r for r in rows if r["partition"] == partition]
        log_probs, prior_probs, targets = [], [], []
        for record in subset:
            vector = _encode(record, frozen["encoder"], frozen["feature_names"])
            log_probs.append(_temperature_scale(
                _predict_logistic(frozen["weights"], vector), frozen["log_temperature"]))
            prior_probs.append(_temperature_scale(frozen["prior"], frozen["prior_temperature"]))
            targets.append(record["y"])
        evaluations[partition] = {
            "logistic": _metrics(targets, log_probs, data["class_ids"], alpha_values,
                                 {a: thresholds[("logistic", a)] for a in alpha_values}),
            "empirical_prior": _metrics(targets, prior_probs, data["class_ids"], alpha_values,
                                        {a: thresholds[("prior", a)] for a in alpha_values}),
        }

    return {
        "specification": "TP-Cause Layer 3 Baseline v1.1",
        "seed": SEED,
        "input_rows": data["input_row_count"],
        "partition_counts": data["partition_counts"],
        "ready_fields": list(READY_FIELDS),
        "feature_fields": list(MODEL_FEATURE_FIELDS),
        "feature_count": len(feature_names),
        "feature_names": feature_names,
        "models": {
            "empirical_prior": {"id": PRIOR_MODEL_ID, "smoothing": "Jeffreys 0.5 per class",
                                "temperature": prior_temperature},
            "multinomial_logistic": {
                "id": LOGISTIC_MODEL_ID, "epochs": LOGISTIC_EPOCHS,
                "learning_rate": LOGISTIC_LEARNING_RATE, "l2": LOGISTIC_L2,
                "temperature": log_temperature,
            },
        },
        "calibration_design": {
            "model_fit": "Train only",
            "probability_calibration": "Validation stable SHA-256 split, digest byte 0 < 128",
            "conformal_calibration": "disjoint Validation stable SHA-256 split, digest byte 0 >= 128",
            "validation_probability_calibration_n": len(probability_cal),
            "validation_conformal_calibration_n": len(conformal_cal),
            "probability_calibration_report_numbers": [r["key"] for r in probability_cal],
            "conformal_calibration_report_numbers": [r["key"] for r in conformal_cal],
            "probability_calibrator": "temperature scaling; fixed candidate grid selected by NLL on the disjoint probability-calibration subset",
            "conformal_method": "global split conformal; nonconformity=1-p_true; finite-sample ceil((n+1)*(1-alpha)) quantile",
            "test_partitions_used_for_fit_calibration_or_quantiles": [],
            "partial_2026_pooled": False,
        },
        "evaluation": evaluations,
    }


def write_result(result: Mapping[str, Any], output_path: str | Path,
                 *, layer2_input_dir: str | Path) -> None:
    """Publish JSON once, outside Layer 2, using the protected IO Guard boundary."""
    root = Path(layer2_input_dir).resolve(strict=True)
    path = Path(output_path).expanduser()
    if not path.is_absolute():
        path = path.absolute()
    try:
        path.relative_to(root)
    except ValueError:
        pass
    else:
        raise Layer3Error("Layer 3 result destination must be outside the read-only Layer 2 input directory")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = (json.dumps(result, ensure_ascii=False, sort_keys=True,
                              indent=2, allow_nan=False) + "\n").encode("utf-8")
        io_guard.safe_write_output(
            path, payload, allowed_output_root=path.parent,
            repository_root=Path(__file__).resolve().parents[2],
        )
    except (OSError, ValueError, io_guard.IOGuardError) as exc:
        raise Layer3Error(f"could not safely publish Layer 3 result: {exc}") from exc


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point; the JSON destination must be outside the Layer 2 input root."""
    parser = argparse.ArgumentParser(description="Run the TP-Cause Layer 3 baseline")
    parser.add_argument("--input-dir", required=True, help="read-only Layer 2 Option A artifact directory")
    parser.add_argument("--output", required=True, help="Layer 3 JSON output path outside --input-dir")
    parser.add_argument("--class-map", default=None, help="optional path to the canonical class_index_map.json")
    args = parser.parse_args(argv)
    result = run_baseline(args.input_dir, args.class_map)
    write_result(result, args.output, layer2_input_dir=args.input_dir)
    print(json.dumps({
        "output": str(Path(args.output).resolve()),
        "partition_counts": result["partition_counts"],
        "evaluation_partitions": list(result["evaluation"]),
        "status": "COMPLETED",
    }, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
