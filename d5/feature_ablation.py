"""Phase D5: controlled A0-A4 feature-ablation study.

Only the locked CatBoost and Random Forest configurations are fitted. Each arm
gets its own Train-only expanding-window OOF temperature, Train-only final fit,
and Validation-Conformal-181 marginal conformal thresholds. Test_1/Test_2 and
Partial_2026 are never used for fitting, feature selection, or calibration.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import zipfile
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

from tp_cause.layer3_baseline import (
    MODEL_FEATURE_FIELDS, NUMERIC_FIELDS, _numeric_value, _validation_split,
    load_dataset,
)
from tp_cause.layer3_calibration import fit_temperature, temperature_scale
from tp_cause.layer3_model_upgrade_v1_2 import (
    FOLD_SCHEDULE, MODEL_CONFIGS, _classification_metrics, _conformal_quantile,
    _conformal_sets_lac, _new_estimator, _predict_new_estimator,
    _raps_prediction_set, _raps_score, _set_metrics,
)

C2_ZIP_SHA256 = "8fd3f41153049338ff40f57f7f355804bc7ebe85a1d8ff0d31bccdc9124b1442"
C3_ZIP_SHA256 = "775ec20075b8ff79e27678ab70a3bd7b86409effc03ba18bcfd573b9c3e12976"
C3_JSON_SHA256 = "588beb3f83699dbbb07e5f7542168df5e5df8c67582fe9e95e4112116b914d93"
A0_ZIP_SHA256 = "00980fe30452e0b2f9ac78f4157e27f0b91e2641dddc6252cee0f83a380ac45e"
A0_JSON_SHA256 = "f11ddc6e75d031af8c0c8071b4de04427b15c19706f51d568c135e84b7dcb241"
A0_MANIFEST_SHA256 = "8f63e786d92dc348a781e8607c87e3d85bef7054bec91c806d858dbb91894477"
C2_ARTIFACT_ID = 15827310449
C3_ARTIFACT_ID = 15837551928
A0_ARTIFACT_ID = 16620798472
A0_RUN_ID = 48984824181
A0_COMMIT = "d946b78411ee32e999e86cfab2f9f05166df9de2"
C3_RUN_ID = 47327137360
C3_COMMIT = "337a9a1d3e348bed8ce16f075d4fcc38026f4912"

MODELS = ("catboost", "random_forest")
CLASS_IDS = tuple(f"C{i:02d}" for i in range(1, 9))
PARTITION_COUNTS = {
    "Train": 985, "Validation": 377, "Test_1": 247,
    "Test_2": 374, "Partial_2026": 88,
}
EVALUATION_COUNTS = {
    "Validation_probability_eval_196": 196,
    "Validation_conformal_181": 181,
    "Test_1": 247, "Test_2": 374, "Partial_2026": 88,
}
ALPHAS = (0.05, 0.10)
CONFORMAL_METHODS = ("RAPS", "LAC")
BOOTSTRAP_REPLICATES = 10000
SEED = 42
EXPECTED_A0_TEMPERATURES = {"catboost": 1.0, "random_forest": 0.9}

ARM_REMOVALS = {
    "A0": (),
    "A1": ("PIR_RADIUS",),
    "A2": ("OFF_WATER_DEPTH",),
    "A3": ("WATER_DEPTH",),
    "A4": ("PIR_RADIUS", "OFF_WATER_DEPTH", "WATER_DEPTH"),
}


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def record_key_hash(report_number: str) -> str:
    if not report_number or not report_number.strip():
        raise ValueError("blank REPORT_NUMBER cannot be pseudonymized")
    return sha256_bytes(("TP-Cause-D1-A0-v1|" + report_number.strip()).encode("utf-8"))


def arm_features(arm: str) -> tuple[str, ...]:
    if arm not in ARM_REMOVALS:
        raise ValueError(f"unknown ablation arm: {arm}")
    removed = set(ARM_REMOVALS[arm])
    fields = tuple(field for field in MODEL_FEATURE_FIELDS if field not in removed)
    if "CROSSING" in fields or len(fields) != len(MODEL_FEATURE_FIELDS) - len(removed):
        raise ValueError(f"{arm}: feature isolation contract failed")
    return fields


def fit_encoder(train_rows: Sequence[dict[str, Any]], fields: Sequence[str]):
    numeric = tuple(field for field in NUMERIC_FIELDS if field in fields)
    categorical = tuple(field for field in MODEL_FEATURE_FIELDS
                        if field in fields and field not in NUMERIC_FIELDS)
    state: dict[str, Any] = {"numeric": {}, "categorical": {}}
    names: list[str] = []
    for field in numeric:
        values = [_numeric_value(field, row["features"][field]) for row in train_rows]
        observed = [value for value in values if value is not None]
        if not observed:
            raise ValueError(f"{field}: no observed values in this training fold")
        mean = sum(observed) / len(observed)
        variance = sum((value - mean) ** 2 for value in observed) / len(observed)
        ordered = sorted(observed)
        mid = len(ordered) // 2
        median = ordered[mid] if len(ordered) % 2 else (ordered[mid - 1] + ordered[mid]) / 2
        state["numeric"][field] = {
            "mean": mean, "scale": math.sqrt(variance) or 1.0, "median": median,
            "observed_train_n": len(observed), "imputed_train_n": len(values) - len(observed),
        }
        names.append(field)
    for field in categorical:
        vocab = sorted({row["features"][field] for row in train_rows
                        if row["features"][field].strip()})
        state["categorical"][field] = vocab
        names.extend(f"{field}=={token}" for token in vocab)
    if not names:
        raise ValueError("empty encoded feature matrix")
    return state, names, numeric, categorical


def encode_row(row: dict[str, Any], state: Mapping[str, Any],
               names: Sequence[str], numeric: Sequence[str],
               categorical: Sequence[str]) -> list[float]:
    index = {name: position for position, name in enumerate(names)}
    vector = [0.0] * len(names)
    for field in numeric:
        value = _numeric_value(field, row["features"][field])
        spec = state["numeric"][field]
        imputed = spec["median"] if value is None else value
        vector[index[field]] = (imputed - spec["mean"]) / spec["scale"]
    for field in categorical:
        raw = row["features"][field]
        if raw.strip() and raw in state["categorical"][field]:
            vector[index[f"{field}=={raw}"]] = 1.0
    return vector


def canonical_probability_sha256(values: Sequence[Sequence[float]]) -> str:
    array = np.asarray(values, dtype="<f8", order="C")
    if array.ndim != 2 or array.shape[1] != 8 or not np.isfinite(array).all():
        raise ValueError("probabilities must be a finite N x 8 matrix")
    if len(array) and np.any(np.abs(array.sum(axis=1) - 1.0) > 1e-9):
        raise ValueError("probability rows do not sum to one")
    return sha256_bytes(array.tobytes(order="C"))


def expected_rows_for_fold(train_rows: Sequence[dict[str, Any]], spec: Mapping[str, int]):
    fit_rows = [row for row in train_rows
                if spec["train_start"] <= row["year"] <= spec["train_end"]]
    oof_rows = [row for row in train_rows if row["year"] == spec["oof_year"]]
    if len(fit_rows) != spec["train_n"] or len(oof_rows) != spec["oof_n"]:
        raise ValueError(f"fold {spec['oof_year']} row-count mismatch")
    if any(row["year"] >= spec["oof_year"] for row in fit_rows):
        raise ValueError("expanding-window fold violates strict chronology")
    if {int(row["y"]) for row in fit_rows} != set(range(8)):
        raise ValueError(f"fold {spec['oof_year']} training rows lack one or more classes")
    return fit_rows, oof_rows


def fit_oof_temperature(arm: str, model_name: str,
                        train_rows: Sequence[dict[str, Any]],
                        fields: Sequence[str]) -> tuple[float, dict[str, Any]]:
    oof_y: list[int] = []
    oof_probabilities: list[list[float]] = []
    fold_records = []
    for spec in FOLD_SCHEDULE:
        fit_rows, oof_rows = expected_rows_for_fold(train_rows, spec)
        encoder, names, numeric, categorical = fit_encoder(fit_rows, fields)
        x_fit = [encode_row(row, encoder, names, numeric, categorical) for row in fit_rows]
        x_oof = [encode_row(row, encoder, names, numeric, categorical) for row in oof_rows]
        estimator = _new_estimator(model_name)
        estimator.fit(np.asarray(x_fit, dtype=np.float32),
                      np.asarray([int(row["y"]) for row in fit_rows], dtype=np.int64))
        predictions = _predict_new_estimator(estimator, x_oof)
        oof_y.extend(int(row["y"]) for row in oof_rows)
        oof_probabilities.extend(predictions)
        fold_records.append({
            "oof_year": spec["oof_year"], "fit_n": len(fit_rows),
            "oof_n": len(oof_rows), "feature_count": len(names),
            "feature_names_sha256": sha256_bytes(
                json.dumps(names, separators=(",", ":")).encode("utf-8")),
        })
    if len(oof_y) != 513 or len(oof_probabilities) != 513:
        raise ValueError(f"{arm}/{model_name}: expected 513 Train-only OOF predictions")
    temperature = float(fit_temperature(oof_y, oof_probabilities))
    return temperature, {
        "oof_n": len(oof_y),
        "oof_probability_sha256": canonical_probability_sha256(oof_probabilities),
        "folds": fold_records,
        "temperature_grid": "locked 22-point Layer3 calibration grid",
    }


def expected_temperature_nll(y: Sequence[int], raw: Sequence[Sequence[float]], temperature: float):
    scaled = [temperature_scale(row, temperature) for row in raw]
    return -sum(math.log(max(1e-15, row[int(target)]))
                 for target, row in zip(scaled, y)) / len(y)


def ece_equal_width(y: Sequence[int], probabilities: Sequence[Sequence[float]],
                    bins: int = 10) -> float:
    if not y or len(y) != len(probabilities):
        raise ValueError("ECE requires aligned nonempty arrays")
    confidence = [max(row) for row in probabilities]
    correct = [int(max(range(8), key=lambda c: row[c]) == int(target))
               for target, row in zip(y, probabilities)]
    total = len(y)
    ece = 0.0
    for bin_index in range(bins):
        lo, hi = bin_index / bins, (bin_index + 1) / bins
        indices = [i for i, value in enumerate(confidence)
                   if (lo <= value < hi) or (bin_index == bins - 1 and value == 1.0)]
        if indices:
            accuracy = sum(correct[i] for i in indices) / len(indices)
            mean_confidence = sum(confidence[i] for i in indices) / len(indices)
            ece += len(indices) / total * abs(accuracy - mean_confidence)
    return ece


def row_log_losses(y: Sequence[int], probabilities: Sequence[Sequence[float]]) -> np.ndarray:
    return np.asarray([
        -math.log(max(1e-15, float(probabilities[i][int(target)])))
        for i, target in enumerate(y)
    ], dtype=float)


def row_brier_losses(y: Sequence[int], probabilities: Sequence[Sequence[float]]) -> np.ndarray:
    return np.asarray([
        sum((float(p[c]) - (1.0 if c == int(target) else 0.0)) ** 2 for c in range(8))
        for target, p in zip(y, probabilities)
    ], dtype=float)


def paired_bootstrap_delta(reference: Sequence[float], candidate: Sequence[float],
                           *, seed: int = SEED, replicates: int = BOOTSTRAP_REPLICATES):
    reference = np.asarray(reference, dtype=float)
    candidate = np.asarray(candidate, dtype=float)
    if reference.ndim != 1 or candidate.ndim != 1 or len(reference) != len(candidate) or not len(reference):
        raise ValueError("paired bootstrap inputs must be aligned nonempty vectors")
    delta = candidate - reference
    rng = np.random.default_rng(seed)
    samples = np.empty(replicates, dtype=float)
    batch = 500
    cursor = 0
    while cursor < replicates:
        size = min(batch, replicates - cursor)
        indices = rng.integers(0, len(delta), size=(size, len(delta)))
        samples[cursor:cursor + size] = delta[indices].mean(axis=1)
        cursor += size
    lower, upper = np.quantile(samples, [0.025, 0.975])
    return {
        "mean_difference_candidate_minus_A0": float(delta.mean()),
        "paired_percentile_bootstrap_95pct_ci": [float(lower), float(upper)],
        "bootstrap_replicates": replicates,
        "seed": seed,
        "n": int(len(delta)),
    }


def load_verified_zip(path: Path, expected_sha: str, expected_members: set[str] | None):
    raw = path.read_bytes()
    observed = sha256_bytes(raw)
    if observed != expected_sha:
        raise ValueError(f"{path.name}: ZIP SHA-256 mismatch: {observed}")
    archive = zipfile.ZipFile(path)
    try:
        if archive.testzip() is not None:
            raise ValueError(f"{path.name}: ZIP integrity check failed")
        names = set(archive.namelist())
        if expected_members is not None and names != expected_members:
            raise ValueError(f"{path.name}: member set mismatch: {sorted(names)}")
        return archive
    except Exception:
        archive.close()
        raise


def verify_inputs(c2_zip: Path, c3_zip: Path, a0_zip: Path,
                  mdm_dir: Path, c3_json_path: Path, a0_json_path: Path):
    c2_members = {
        "layer2_mdm_v1_1/mdm_primary_set_a.csv",
        "layer2_mdm_v1_1/mdm_row_manifest.csv",
        "layer2_mdm_v1_1/mdm_missingness.csv",
        "layer2_mdm_v1_1/mdm_gate_parent_context.csv",
    }
    c3_members = {"layer3_c3_aci_delayed_feedback_v1_5.json", "run_manifest.json"}
    a0_members = {"layer3_d1_a0_reconstruction.json", "run_manifest.json"}
    with load_verified_zip(c2_zip, C2_ZIP_SHA256, None) as c2:
        names = set(c2.namelist())
        if not c2_members.issubset(names):
            raise ValueError("C2 artifact is missing one or more required MDM inputs")
        if any(name.lower().endswith((".zip", ".txt")) for name in names):
            raise ValueError("raw ZIP/TXT members are prohibited")
        prior_hashes = {
            "layer3_model_upgrade_v1_1.json": "4ac7b12f2903eeaa4d5b6b26f31637afe5bf7b9ef35457519e192f5d010a9668",
            "layer3_model_upgrade_v1_2.json": "1dcefc1e897fb105bd9a095e1d2b953b2f91ea9efaa0b4697c6b7e1039f9c00c",
            "layer3_c1_nested_selection_v1_3.json": "6b361c1cd7dc137c6b6e38001fe9306f5bf50ab087faf18cc3627f391ec6881a",
            "layer3_c2_shap_stability_v1_4.json": "d21a66adf252a23e585595b0c8e73980524f7e38e56d51a17c7317008788ac72",
        }
        for filename, expected in prior_hashes.items():
            member = "layer3_results/" + filename
            if sha256_bytes(c2.read(member)) != expected:
                raise ValueError(f"C2 locked JSON hash mismatch: {filename}")
        mdm_dir.mkdir(parents=True, exist_ok=True)
        for member in c2_members:
            (mdm_dir / Path(member).name).write_bytes(c2.read(member))

    with load_verified_zip(c3_zip, C3_ZIP_SHA256, c3_members) as c3:
        c3_json = c3.read("layer3_c3_aci_delayed_feedback_v1_5.json")
        if sha256_bytes(c3_json) != C3_JSON_SHA256:
            raise ValueError("C3 JSON SHA-256 mismatch")
        manifest = json.loads(c3.read("run_manifest.json"))
        if (str(manifest.get("workflow_run_id")) != str(C3_RUN_ID)
                or manifest.get("commit_sha") != C3_COMMIT
                or manifest.get("c2_artifact_id") != C2_ARTIFACT_ID
                or manifest.get("mc1_mc5") != "NOT_RUN"):
            raise ValueError("C3 immutable provenance mismatch")
        c3_json_path.write_bytes(c3_json)

    with load_verified_zip(a0_zip, A0_ZIP_SHA256, a0_members) as a0:
        a0_json = a0.read("layer3_d1_a0_reconstruction.json")
        manifest_bytes = a0.read("run_manifest.json")
        if sha256_bytes(a0_json) != A0_JSON_SHA256:
            raise ValueError("accepted D1/A0 result JSON SHA-256 mismatch")
        if sha256_bytes(manifest_bytes) != A0_MANIFEST_SHA256:
            raise ValueError("accepted D1/A0 run manifest SHA-256 mismatch")
        manifest = json.loads(manifest_bytes)
        if (str(manifest.get("workflow_run_id")) != str(A0_RUN_ID)
                or manifest.get("commit_sha") != A0_COMMIT
                or manifest.get("c2_artifact_id") != C2_ARTIFACT_ID
                or manifest.get("c3_artifact_id") != C3_ARTIFACT_ID
                or manifest.get("arm") != "A0"
                or manifest.get("a1_a4") != "NOT_RUN"):
            raise ValueError("accepted D1/A0 manifest provenance mismatch")
        a0_json_path.write_bytes(a0_json)
    return json.loads(a0_json_path.read_text(encoding="utf-8"))


def summarize_sets(y: Sequence[int], probabilities: Sequence[Sequence[float]],
                   method: str, alpha: float):
    scores = (
        [1.0 - float(row[int(target)]) for target, row in zip(y, probabilities)]
        if method == "LAC"
        else [_raps_score(row, int(target)) for target, row in zip(y, probabilities)]
    )
    threshold = float(_conformal_quantile(scores, alpha))
    sets = (
        [_conformal_sets_lac(row, threshold) for row in probabilities]
        if method == "LAC"
        else [_raps_prediction_set(row, threshold) for row in probabilities]
    )
    return threshold, sets, _set_metrics(y, sets)


def run_ablation(mdm_dir: Path, a0_reference_path: Path, output_path: Path) -> dict[str, Any]:
    data = load_dataset(mdm_dir, enforce_locked_counts=True)
    if data["input_row_count"] != 2071 or data["partition_counts"] != PARTITION_COUNTS:
        raise ValueError("locked row/partition counts mismatch")
    if tuple(data["feature_fields"]) != tuple(MODEL_FEATURE_FIELDS) or len(MODEL_FEATURE_FIELDS) != 12:
        raise ValueError("locked twelve-predictor source feature set changed")
    if "CROSSING" in MODEL_FEATURE_FIELDS:
        raise ValueError("CROSSING must remain excluded from predictive X")

    records = data["records"]
    train = [row for row in records if row["partition"] == "Train"]
    validation = [row for row in records if row["partition"] == "Validation"]
    validation_probability, validation_conformal = _validation_split(validation)
    if (len(train), len(validation_probability), len(validation_conformal)) != (985, 196, 181):
        raise ValueError("locked Train/Validation role counts mismatch")
    eval_rows = {
        "Validation_probability_eval_196": validation_probability,
        "Validation_conformal_181": validation_conformal,
        "Test_1": [row for row in records if row["partition"] == "Test_1"],
        "Test_2": [row for row in records if row["partition"] == "Test_2"],
        "Partial_2026": [row for row in records if row["partition"] == "Partial_2026"],
    }
    if {name: len(rows) for name, rows in eval_rows.items()} != EVALUATION_COUNTS:
        raise ValueError("evaluation partition row counts mismatch")

    a0 = json.loads(a0_reference_path.read_text(encoding="utf-8"))
    if (a0.get("status") != "D1 A0 RECONSTRUCTION PASS"
            or a0.get("scope", {}).get("arms") != ["A0"]
            or a0.get("scope", {}).get("models") != list(MODELS)
            or len(a0.get("row_predictions", [])) != 1086):
        raise ValueError("accepted D1/A0 reference contract mismatch")
    a0_by_key = {}
    for row in a0["row_predictions"]:
        key = row.get("record_key_sha256")
        if not key or key in a0_by_key:
            raise ValueError("A0 reference contains blank or duplicate row keys")
        a0_by_key[key] = row
    if len(a0_by_key) != 1086:
        raise ValueError("A0 reference row-key uniqueness check failed")

    all_arm_predictions: dict[str, dict[str, dict[str, list[list[float]]]]] = {}
    arm_summaries: dict[str, Any] = {}
    row_index: dict[str, dict[str, Any]] = {}

    for arm in ARM_REMOVALS:
        fields = arm_features(arm)
        arm_predictions: dict[str, dict[str, list[list[float]]]] = {}
        arm_summaries[arm] = {
            "removed_fields": list(ARM_REMOVALS[arm]),
            "predictor_fields": list(fields),
            "models": {},
        }
        for model_name in MODELS:
            temperature, oof_meta = fit_oof_temperature(arm, model_name, train, fields)
            if arm == "A0" and not math.isclose(
                    temperature, EXPECTED_A0_TEMPERATURES[model_name], rel_tol=0.0, abs_tol=1e-12):
                raise ValueError(
                    f"A0 OOF temperature changed for {model_name}: {temperature}; "
                    f"accepted D1 value={EXPECTED_A0_TEMPERATURES[model_name]}"
                )

            encoder, feature_names, numeric, categorical = fit_encoder(train, fields)
            x_train = [encode_row(row, encoder, feature_names, numeric, categorical) for row in train]
            y_train = [int(row["y"]) for row in train]
            estimator = _new_estimator(model_name)
            estimator.fit(np.asarray(x_train, dtype=np.float32), np.asarray(y_train, dtype=np.int64))

            predictions: dict[str, list[list[float]]] = {}
            for dataset_name, dataset_rows in eval_rows.items():
                x_rows = [encode_row(row, encoder, feature_names, numeric, categorical)
                          for row in dataset_rows]
                raw = _predict_new_estimator(estimator, x_rows)
                predictions[dataset_name] = [
                    temperature_scale(row, temperature) for row in raw
                ]
            arm_predictions[model_name] = predictions

            a0_max_delta = None
            if arm == "A0":
                if len(feature_names) != 75:
                    raise ValueError(f"A0 expected 75 encoded features; got {len(feature_names)}")
                max_delta = 0.0
                for dataset_name, dataset_rows in eval_rows.items():
                    for i, row in enumerate(dataset_rows):
                        key = record_key_hash(str(row["key"]))
                        ref = a0_by_key.get(key)
                        if ref is None or ref["partition"] != dataset_name:
                            raise ValueError(f"A0 reference row/partition mismatch: {dataset_name}")
                        if ref["true_class"] != CLASS_IDS[int(row["y"])]:
                            raise ValueError("A0 reference true label mismatch")
                        expected = ref["models"][model_name]["probabilities_C01_C08"]
                        delta = float(np.max(np.abs(np.asarray(expected) - np.asarray(predictions[dataset_name][i]))))
                        max_delta = max(max_delta, delta)
                        if delta > 1e-12:
                            raise ValueError(
                                f"A0 reconstruction differs from accepted D1 probabilities: "
                                f"{model_name}/{dataset_name}/row={i}/delta={delta}"
                            )
                if max_delta > 1e-12:
                    raise ValueError("A0 probability parity failed")
                a0_max_delta = max_delta
            arm_summaries[arm]["models"][model_name] = {
                "configuration": MODEL_CONFIGS[model_name],
                "temperature": temperature,
                "temperature_fit_source": "513 Train-only expanding-window OOF predictions",
                "oof": oof_meta,
                "feature_count": len(feature_names),
                "feature_names": feature_names,
                "feature_names_sha256": sha256_bytes(
                    json.dumps(feature_names, ensure_ascii=False, separators=(",", ":")).encode("utf-8")),
                "a0_reference_probability_max_abs_delta": a0_max_delta,
            }
        all_arm_predictions[arm] = arm_predictions

    # Evaluation and conformal thresholds are computed separately for every arm/model.
    for arm in ARM_REMOVALS:
        for model_name in MODELS:
            predictions = all_arm_predictions[arm][model_name]
            y_conf = [int(row["y"]) for row in validation_conformal]
            conf_probs = predictions["Validation_conformal_181"]
            conformal = {}
            for method in CONFORMAL_METHODS:
                conformal[method] = {}
                for alpha in ALPHAS:
                    threshold, _, conf_metrics = summarize_sets(y_conf, conf_probs, method, alpha)
                    conformal[method][str(alpha)] = {
                        "threshold": threshold,
                        "calibration_partition": "Validation_conformal_181",
                        "calibration_n": 181,
                        "calibration_set_metrics_in_sample_descriptive_only": conf_metrics,
                    }
            metrics_by_partition = {}
            for dataset_name, dataset_rows in eval_rows.items():
                y = [int(row["y"]) for row in dataset_rows]
                probs = predictions[dataset_name]
                metric = _classification_metrics(y, probs)
                metric["ece_equal_width_10_bins"] = ece_equal_width(y, probs, bins=10)
                metrics_by_partition[dataset_name] = metric
            conformal_eval = {}
            for dataset_name in ("Validation_conformal_181", "Test_1", "Test_2", "Partial_2026"):
                y = [int(row["y"]) for row in eval_rows[dataset_name]]
                probs = predictions[dataset_name]
                conformal_eval[dataset_name] = {}
                for method in CONFORMAL_METHODS:
                    conformal_eval[dataset_name][method] = {}
                    for alpha in ALPHAS:
                        q = conformal[method][str(alpha)]["threshold"]
                        sets = (
                            [_conformal_sets_lac(row, q) for row in probs]
                            if method == "LAC"
                            else [_raps_prediction_set(row, q) for row in probs]
                        )
                        conformal_eval[dataset_name][method][str(alpha)] = _set_metrics(y, sets)
            arm_summaries[arm]["models"][model_name]["metrics"] = metrics_by_partition
            arm_summaries[arm]["models"][model_name]["conformal_thresholds"] = conformal
            arm_summaries[arm]["models"][model_name]["conformal_evaluation"] = conformal_eval
            arm_summaries[arm]["models"][model_name]["probability_fingerprints"] = {
                name: canonical_probability_sha256(probs)
                for name, probs in predictions.items()
            }

    # Paired row-level uncertainty intervals; each test period remains separate.
    paired = {}
    for arm in ("A1", "A2", "A3", "A4"):
        paired[arm] = {}
        for model_name in MODELS:
            paired[arm][model_name] = {}
            for dataset_name in ("Test_1", "Test_2", "Partial_2026"):
                y = [int(row["y"]) for row in eval_rows[dataset_name]]
                ref_probs = all_arm_predictions["A0"][model_name][dataset_name]
                arm_probs = all_arm_predictions[arm][model_name][dataset_name]
                paired[arm][model_name][dataset_name] = {
                    "log_loss": paired_bootstrap_delta(
                        row_log_losses(y, ref_probs), row_log_losses(y, arm_probs)),
                    "brier": paired_bootstrap_delta(
                        row_brier_losses(y, ref_probs), row_brier_losses(y, arm_probs)),
                }

    # Build one aligned row record with no raw REPORT_NUMBER or timestamps.
    row_outputs = []
    for dataset_name, dataset_rows in eval_rows.items():
        for i, row in enumerate(dataset_rows):
            item = {
                "record_key_sha256": record_key_hash(str(row["key"])),
                "partition": dataset_name,
                "true_class": CLASS_IDS[int(row["y"])],
                "arms": {},
            }
            for arm in ARM_REMOVALS:
                item["arms"][arm] = {}
                for model_name in MODELS:
                    probs = all_arm_predictions[arm][model_name][dataset_name][i]
                    model_item = {
                        "predicted_class": CLASS_IDS[max(range(8), key=lambda c: probs[c])],
                        "probabilities_C01_C08": [float(value) for value in probs],
                    }
                    if dataset_name != "Validation_probability_eval_196":
                        model_item["prediction_sets"] = {}
                        for method in CONFORMAL_METHODS:
                            for alpha in ALPHAS:
                                q = arm_summaries[arm]["models"][model_name][
                                    "conformal_thresholds"][method][str(alpha)]["threshold"]
                                selected = (
                                    _conformal_sets_lac(probs, q) if method == "LAC"
                                    else _raps_prediction_set(probs, q)
                                )
                                model_item["prediction_sets"][f"{method}_alpha_{alpha:.2f}"] = [
                                    CLASS_IDS[c] for c in selected
                                ]
                    item["arms"][arm][model_name] = model_item
            row_outputs.append(item)

    output = {
        "specification": "TP-Cause Phase D5 — A0-A4 controlled feature ablation",
        "status": "D5 A0-A4 EXECUTION PASS",
        "reference": {
            "c2_artifact_id": C2_ARTIFACT_ID, "c2_artifact_sha256": C2_ZIP_SHA256,
            "c3_artifact_id": C3_ARTIFACT_ID, "c3_artifact_sha256": C3_ZIP_SHA256,
            "c3_json_sha256": C3_JSON_SHA256, "c3_run_id": C3_RUN_ID,
            "a0_artifact_id": A0_ARTIFACT_ID, "a0_artifact_sha256": A0_ZIP_SHA256,
            "a0_json_sha256": A0_JSON_SHA256, "a0_run_id": A0_RUN_ID,
            "a0_commit": A0_COMMIT,
        },
        "scope": {
            "arms": list(ARM_REMOVALS), "models": list(MODELS),
            "seed": SEED, "weighting": "unweighted",
            "fold_schedule": list(FOLD_SCHEDULE), "oof_n_per_arm_model": 513,
            "temperature_fit": "arm-specific Train-only expanding-window OOF; locked 22-point grid",
            "conformal_calibration_partition": "Validation_conformal_181",
            "alphas": list(ALPHAS), "conformal_methods": ["RAPS primary", "LAC secondary"],
            "test_partitions_used_for_fit_or_calibration": [],
            "partial_2026_pooled": False, "other_model_families_fit": [],
            "missingness_indicators_added": False, "crossing_in_predictors": False,
        },
        "data": {
            "input_rows": data["input_row_count"], "partition_counts": data["partition_counts"],
            "validation_probability_n": 196, "validation_conformal_n": 181,
            "row_output_count": len(row_outputs),
            "row_key_policy": "same SHA-256 project pseudonym as accepted D1/A0; raw REPORT_NUMBER omitted",
        },
        "arms": arm_summaries,
        "paired_differences_vs_A0": paired,
        "row_predictions": row_outputs,
        "interpretation_limits": [
            "Feature ablation quantifies model dependence, not causal relevance.",
            "It does not establish feature availability at initial incident notification.",
            "Conformal coverage is marginal and retrospective; it is not class-conditional or a future guarantee.",
            "Partial_2026 is reported separately and is not pooled with Test_1 or Test_2.",
        ],
    }
    payload = (json.dumps(output, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.exists():
        raise FileExistsError(f"refusing to overwrite D5 output: {output_path}")
    output_path.write_bytes(payload)
    output["output_sha256"] = sha256_bytes(payload)
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Phase D5 A0-A4 feature ablation")
    parser.add_argument("--c2-zip", required=True, type=Path)
    parser.add_argument("--c3-zip", required=True, type=Path)
    parser.add_argument("--a0-zip", required=True, type=Path)
    parser.add_argument("--mdm-dir", required=True, type=Path)
    parser.add_argument("--c3-json", required=True, type=Path)
    parser.add_argument("--a0-json", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    verify_inputs(args.c2_zip, args.c3_zip, args.a0_zip, args.mdm_dir, args.c3_json, args.a0_json)
    result = run_ablation(args.mdm_dir, args.a0_json, args.output)
    print(json.dumps({
        "status": result["status"], "output": str(args.output),
        "output_sha256": result["output_sha256"],
        "arms": list(result["arms"]), "models": list(MODELS),
        "rows": result["data"]["row_output_count"],
        "test_partitions_used_for_fit_or_calibration": [],
        "raw_report_number_persisted": False,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
