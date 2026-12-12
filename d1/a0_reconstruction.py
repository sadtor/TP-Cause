"""Phase D1: reconstruct A0 only from locked C2 inputs and the accepted C3 reference.

This runner intentionally fits only the locked unweighted CatBoost and Random
Forest models. It does not invoke run_upgrade(), C3 ACI, MC1-MC5, tuning, or
any A1-A4 feature-ablation arm. D1 needs the locked C2 MDM tables and C3
reference JSON; it does not download or parse the raw PHMSA archive because
LOCAL_DATETIME is not part of this static A0 reconstruction.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any

import numpy as np

from tp_cause.layer3_baseline import (
    MODEL_FEATURE_FIELDS, _encode, _fit_encoder, _validation_split, load_dataset,
)
from tp_cause.layer3_calibration import temperature_scale
from tp_cause.layer3_model_upgrade_v1_2 import (
    MODEL_CONFIGS, _classification_metrics, _conformal_quantile,
    _conformal_sets_lac, _new_estimator, _predict_new_estimator,
    _raps_prediction_set, _raps_score, _set_metrics,
)

C3_JSON_SHA256 = "588beb3f83699dbbb07e5f7542168df5e5df8c67582fe9e95e4112116b914d93"
C2_ZIP_SHA256 = "8fd3f41153049338ff40f57f7f355804bc7ebe85a1d8ff0d31bccdc9124b1442"
C3_ZIP_SHA256 = "775ec20075b8ff79e27678ab70a3bd7b86409effc03ba18bcfd573b9c3e12976"
MODELS = ("catboost", "random_forest")
TEMPERATURES = {"catboost": 1.0, "random_forest": 0.9}
PARTITIONS = {
    "Train": 985, "Validation": 377, "Test_1": 247,
    "Test_2": 374, "Partial_2026": 88,
}
CLASS_IDS = tuple(f"C{i:02d}" for i in range(1, 9))
METRIC_KEYS = (
    "log_loss", "multiclass_brier_sum_over_classes",
    "macro_f1", "balanced_accuracy",
)
ALPHAS = (0.05, 0.10)
SCORES = ("RAPS", "LAC")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def canonical_probability_sha256(values: Any) -> str:
    array = np.asarray(values, dtype="<f8", order="C")
    if array.ndim != 2 or array.shape[1] != 8 or not np.isfinite(array).all():
        raise ValueError("probabilities must be a finite N x 8 matrix")
    if len(array) and np.any(np.abs(array.sum(axis=1) - 1.0) > 1e-9):
        raise ValueError("probability rows do not sum to one within 1e-9")
    return sha256_bytes(array.tobytes(order="C"))


def record_key_hash(report_number: str) -> str:
    if not report_number or not report_number.strip():
        raise ValueError("blank REPORT_NUMBER cannot be pseudonymized")
    return sha256_bytes(("TP-Cause-D1-A0-v1|" + report_number.strip()).encode("utf-8"))


def assert_metric_parity(observed: dict[str, Any], reference: dict[str, Any],
                         *, label: str, rel_tol: float, abs_tol: float) -> dict[str, float]:
    deltas = {}
    for key in METRIC_KEYS:
        if key not in observed or key not in reference:
            raise ValueError(f"{label}: missing required metric {key}")
        actual, expected = float(observed[key]), float(reference[key])
        delta = abs(actual - expected)
        if not math.isclose(actual, expected, rel_tol=rel_tol, abs_tol=abs_tol):
            raise ValueError(
                f"{label}: {key} parity failed; observed={actual:.17g}, "
                f"reference={expected:.17g}, abs_delta={delta:.17g}"
            )
        deltas[key] = delta
    return deltas


def _prediction_sets(probabilities, threshold: float, score: str) -> list[list[int]]:
    if score == "LAC":
        return [_conformal_sets_lac(row, threshold) for row in probabilities]
    if score == "RAPS":
        return [_raps_prediction_set(row, threshold) for row in probabilities]
    raise ValueError(f"unsupported conformal score: {score}")


def _row_conformal_metadata(probabilities, true_class: int,
                            thresholds: dict[str, dict[str, float]]) -> dict[str, Any]:
    """Return auditable true-label scores and locked q-hats for one row.

    Scores are descriptive diagnostics only; they do not update a model,
    calibrator, threshold, or prediction set. Every q-hat is calibrated solely
    on the disjoint Validation-Conformal-181 subset.
    """
    if len(probabilities) != 8 or not 0 <= int(true_class) < 8:
        raise ValueError("row conformal metadata requires an 8-class vector and valid class")
    if set(thresholds) != set(SCORES):
        raise ValueError("row conformal metadata requires exactly RAPS and LAC thresholds")
    result = {}
    for score in SCORES:
        if set(thresholds[score]) != {str(alpha) for alpha in ALPHAS}:
            raise ValueError(f"{score}: threshold alpha keys differ from locked alpha family")
        nonconformity = (
            1.0 - float(probabilities[int(true_class)])
            if score == "LAC"
            else float(_raps_score(probabilities, int(true_class)))
        )
        result[score] = {
            "nonconformity_score": nonconformity,
            "thresholds": {
                f"alpha_{float(alpha):.2f}": float(thresholds[score][str(alpha)])
                for alpha in ALPHAS
            },
            "threshold_calibration_partition": "Validation_conformal_181",
            "score_role": "descriptive_true_label_diagnostic_only",
        }
    return result


def _set_summary(targets, sets) -> dict[str, float]:
    if len(targets) != len(sets) or not targets:
        raise ValueError("set summary requires aligned non-empty arrays")
    return {
        "coverage": sum(int(y) in pred for y, pred in zip(targets, sets)) / len(targets),
        "mean_set_size": sum(len(pred) for pred in sets) / len(sets),
        "singleton_rate": sum(len(pred) == 1 for pred in sets) / len(sets),
        "empty_rate": sum(len(pred) == 0 for pred in sets) / len(sets),
        "full_rate": sum(len(pred) == 8 for pred in sets) / len(sets),
        "n": len(targets),
    }


def _compare_set_metrics(observed: dict[str, Any], expected: dict[str, Any],
                         *, label: str, rel_tol: float, abs_tol: float) -> dict[str, float]:
    # Validation-Conformal records store direct refit values, while Test/Partial
    # records store per-metric {v1_2, refit, absolute_delta} objects. Test
    # reference blocks do not contain full_rate or n, so do not invent parity.
    nested = isinstance(expected.get("coverage"), dict)
    keys = ("coverage", "mean_set_size", "singleton_rate", "empty_rate")
    if not nested:
        keys = keys + ("full_rate",)
    deltas = {}
    for actual_key in keys:
        actual = float(observed[actual_key])
        reference_value = expected[actual_key]
        reference = float(reference_value["refit"] if nested else reference_value)
        delta = abs(actual - reference)
        if not math.isclose(actual, reference, rel_tol=rel_tol, abs_tol=abs_tol):
            raise ValueError(
                f"{label}: {actual_key} parity failed; observed={actual:.17g}, "
                f"reference={reference:.17g}, abs_delta={delta:.17g}"
            )
        deltas[actual_key] = delta
    if "n" in expected and int(observed["n"]) != int(expected["n"]):
        raise ValueError(f"{label}: set-metric sample count mismatch")
    return deltas


def run_d1(mdm_dir: Path, c3_reference_path: Path, output_path: Path) -> dict[str, Any]:
    c3_bytes = c3_reference_path.read_bytes()
    if sha256_bytes(c3_bytes) != C3_JSON_SHA256:
        raise ValueError("C3 reference JSON SHA-256 mismatch")
    c3 = json.loads(c3_bytes)
    if c3.get("refit_parity_verified") is not True:
        raise ValueError("C3 reference does not carry accepted refit parity")
    refit = c3["refit_parity"]
    if refit.get("refit_parity_verified") is not True:
        raise ValueError("nested C3 refit parity gate is not true")
    if set(refit["validation_test_metrics"]) != set(MODELS):
        raise ValueError("C3 reference model set differs from locked A0 pair")
    rel_tol = float(refit["tolerances"]["rel_tol"])
    abs_tol = float(refit["tolerances"]["abs_tol"])

    data = load_dataset(mdm_dir, enforce_locked_counts=True)
    if data["partition_counts"] != PARTITIONS or data["input_row_count"] != 2071:
        raise ValueError("locked row/partition counts mismatch")
    if tuple(data["feature_fields"]) != tuple(MODEL_FEATURE_FIELDS) or len(MODEL_FEATURE_FIELDS) != 12:
        raise ValueError("A0 feature list differs from the locked 12 predictors")
    if "CROSSING" in MODEL_FEATURE_FIELDS:
        raise ValueError("CROSSING is a gate-parent field and must not enter A0")

    rows = data["records"]
    train = [r for r in rows if r["partition"] == "Train"]
    validation = [r for r in rows if r["partition"] == "Validation"]
    validation_probability, validation_conformal = _validation_split(validation)
    if (len(train), len(validation_probability), len(validation_conformal)) != (985, 196, 181):
        raise ValueError("locked Train/Validation role counts mismatch")

    # Train-only encoder and model fits. Exactly two unweighted estimators are created.
    encoder, feature_names = _fit_encoder(train)
    if len(feature_names) != 75:
        raise ValueError(f"locked A0 encoder expected 75 features, observed {len(feature_names)}")
    x_train = [_encode(row, encoder, feature_names) for row in train]
    y_train = [int(row["y"]) for row in train]

    evaluation_rows = {
        "Validation_probability_eval_196": validation_probability,
        "Validation_conformal_181": validation_conformal,
        "Test_1": [r for r in rows if r["partition"] == "Test_1"],
        "Test_2": [r for r in rows if r["partition"] == "Test_2"],
        "Partial_2026": [r for r in rows if r["partition"] == "Partial_2026"],
    }
    if {k: len(v) for k, v in evaluation_rows.items()} != {
        "Validation_probability_eval_196": 196, "Validation_conformal_181": 181,
        "Test_1": 247, "Test_2": 374, "Partial_2026": 88,
    }:
        raise ValueError("A0 evaluation row counts mismatch")

    all_predictions: dict[str, dict[str, list[list[float]]]] = {}
    model_summaries: dict[str, Any] = {}
    for model_name in MODELS:
        if model_name not in MODEL_CONFIGS:
            raise ValueError(f"locked model config unavailable: {model_name}")
        estimator = _new_estimator(model_name)
        estimator.fit(np.asarray(x_train, dtype=np.float32), np.asarray(y_train, dtype=np.int64))
        predictions = {}
        for dataset_name, dataset_rows in evaluation_rows.items():
            x_rows = [_encode(row, encoder, feature_names) for row in dataset_rows]
            raw = _predict_new_estimator(estimator, x_rows)
            scaled = [temperature_scale(row, TEMPERATURES[model_name]) for row in raw]
            predictions[dataset_name] = {"raw": raw, "temperature_scaled": scaled}
        all_predictions[model_name] = predictions

        fingerprints = {}
        metric_checks = {}
        for dataset_name in ("Validation_probability_eval_196", "Test_1", "Test_2", "Partial_2026"):
            y = [int(r["y"]) for r in evaluation_rows[dataset_name]]
            raw = predictions[dataset_name]["raw"]
            scaled = predictions[dataset_name]["temperature_scaled"]
            fingerprints[dataset_name] = {
                "raw": canonical_probability_sha256(raw),
                "temperature_scaled": canonical_probability_sha256(scaled),
                "rows": len(raw), "shape": [len(raw), 8],
                "canonical_dtype": "float64 little-endian C-contiguous",
                "class_order": list(CLASS_IDS),
            }
            reference_fp = refit["probability_fingerprints"][model_name][dataset_name]
            for branch, fp_key in (("raw", "raw"), ("temperature_scaled", "temperature_scaled")):
                if fingerprints[dataset_name][fp_key] != reference_fp[branch]:
                    raise ValueError(
                        f"{model_name}/{dataset_name}/{branch}: exact C3 probability fingerprint mismatch"
                    )
            observed_metrics = _classification_metrics(y, scaled)
            reference_block = refit["validation_test_metrics"][model_name][dataset_name][
                "unweighted_temperature_scaled"
            ]
            if reference_block.get("passed") is not True:
                raise ValueError(f"C3 reference metric parity gate failed: {model_name}/{dataset_name}")
            reference_metrics = {
                metric: reference_block["metrics"][metric]["refit"]
                for metric in METRIC_KEYS
            }
            metric_checks[dataset_name] = assert_metric_parity(
                observed_metrics, reference_metrics,
                label=f"{model_name}/{dataset_name}", rel_tol=rel_tol, abs_tol=abs_tol,
            )

        # C3 stores the Validation-Conformal fingerprint separately from validation/test metrics.
        conf_raw = predictions["Validation_conformal_181"]["raw"]
        conf_scaled = predictions["Validation_conformal_181"]["temperature_scaled"]
        conf_fp = refit["probability_fingerprints"][model_name]["Validation_conformal_181"]
        conf_raw_sha = canonical_probability_sha256(conf_raw)
        conf_scaled_sha = canonical_probability_sha256(conf_scaled)
        if conf_raw_sha != conf_fp["raw"]:
            raise ValueError(f"{model_name}: Validation-Conformal raw fingerprint mismatch")
        if conf_scaled_sha != conf_fp["temperature_scaled"]:
            raise ValueError(f"{model_name}: Validation-Conformal scaled fingerprint mismatch")
        fingerprints["Validation_conformal_181"] = {
            "raw": conf_raw_sha,
            "temperature_scaled": conf_scaled_sha,
            "rows": len(conf_raw), "shape": [len(conf_raw), 8],
            "canonical_dtype": "float64 little-endian C-contiguous",
            "class_order": list(CLASS_IDS),
        }

        conf_y = [int(r["y"]) for r in validation_conformal]
        thresholds: dict[str, dict[str, float]] = {}
        conformal_checks = {}
        for score in SCORES:
            scores = (
                [1.0 - p[int(y)] for y, p in zip(conf_y, conf_scaled)]
                if score == "LAC"
                else [_raps_score(p, int(y)) for y, p in zip(conf_y, conf_scaled)]
            )
            thresholds[score] = {}
            for alpha in ALPHAS:
                threshold = _conformal_quantile(scores, alpha)
                thresholds[score][str(alpha)] = threshold
                for dataset_name in ("Validation_conformal_181", "Test_1", "Test_2", "Partial_2026"):
                    y = [int(r["y"]) for r in evaluation_rows[dataset_name]]
                    probs = predictions[dataset_name]["temperature_scaled"]
                    sets = _prediction_sets(probs, threshold, score)
                    observed = _set_summary(y, sets)
                    if dataset_name == "Validation_conformal_181":
                        expected_block = refit["validation_conformal_181"][model_name][f"{score}:{alpha}"]
                        if expected_block.get("metric_parity") is not True:
                            raise ValueError(f"C3 Validation-Conformal parity gate failed: {model_name}/{score}/{alpha}")
                        expected = expected_block["refit_metrics"]
                    else:
                        expected_block = refit["test_and_partial_2026_static_conformal_metrics"][
                            model_name
                        ][dataset_name][f"{score}:{alpha}"]
                        if expected_block.get("passed") is not True:
                            raise ValueError(f"C3 static conformal parity gate failed: {model_name}/{dataset_name}/{score}/{alpha}")
                        expected = expected_block["metrics"]
                    conformal_checks[f"{dataset_name}/{score}/{alpha}"] = _compare_set_metrics(
                        observed, expected, label=f"{model_name}/{dataset_name}/{score}/{alpha}",
                        rel_tol=rel_tol, abs_tol=abs_tol,
                    )

        model_summaries[model_name] = {
            "configuration": MODEL_CONFIGS[model_name],
            "temperature": TEMPERATURES[model_name],
            "probability_fingerprints": fingerprints,
            "metric_parity": metric_checks,
            "conformal_thresholds": thresholds,
            "conformal_parity": conformal_checks,
        }

    # Publish only after every model, fingerprint, metric, and conformal parity gate passes.
    row_outputs = []
    for dataset_name, dataset_rows in evaluation_rows.items():
        for i, row in enumerate(dataset_rows):
            item = {
                "record_key_sha256": record_key_hash(str(row["key"])),
                "partition": dataset_name,
                "true_class": CLASS_IDS[int(row["y"])],
                "models": {},
            }
            for model_name in MODELS:
                probs = all_predictions[model_name][dataset_name]["temperature_scaled"][i]
                model_item = {
                    "predicted_class": CLASS_IDS[max(range(8), key=lambda c: probs[c])],
                    "probabilities_C01_C08": [float(x) for x in probs],
                    "conformal": _row_conformal_metadata(
                        probs, int(row["y"]),
                        model_summaries[model_name]["conformal_thresholds"],
                    ),
                }
                if dataset_name != "Validation_probability_eval_196":
                    model_item["prediction_sets"] = {}
                    for score in SCORES:
                        for alpha in ALPHAS:
                            q = model_summaries[model_name]["conformal_thresholds"][score][str(alpha)]
                            model_item["prediction_sets"][f"{score}_alpha_{alpha:.2f}"] = [
                                CLASS_IDS[c] for c in _prediction_sets([probs], q, score)[0]
                            ]
                item["models"][model_name] = model_item
            row_outputs.append(item)

    output = {
        "specification": "TP-Cause Phase D1 — A0 reconstruction only",
        "status": "D1 A0 RECONSTRUCTION PASS",
        "reference": {
            "c2_artifact_sha256": C2_ZIP_SHA256,
            "c3_artifact_sha256": C3_ZIP_SHA256,
            "c3_json_sha256": C3_JSON_SHA256,
            "c3_executed_commit": "337a9a1d3e348bed8ce16f075d4fcc38026f4912",
            "c3_workflow_run_id": 47327137360,
            "c3_artifact_id": 15837551928,
            "formal_status_field_caveat": (
                "The C3 JSON formal_status remains AUDIT HOLD; the later authoritative "
                "governance closure accepts this exact artifact and closes Phase C3."
            ),
        },
        "scope": {
            "arms": ["A0"],
            "models": list(MODELS),
            "fit": "unweighted Train-only refit",
            "predictors": list(MODEL_FEATURE_FIELDS),
            "feature_count": len(feature_names),
            "temperatures_fixed": TEMPERATURES,
            "seed": 42,
            "alphas": list(ALPHAS),
            "conformal_scores": ["RAPS primary", "LAC secondary"],
            "raps_k_reg": 1,
            "raps_lambda_reg": 0.01,
            "test_partitions_used_for_fit_or_calibration": [],
            "partial_2026_pooled": False,
            "other_model_families_fit": [],
            "aci_mc1_mc5_tuning_or_ablation_arms_run": False,
        },
        "data": {
            "input_rows": data["input_row_count"],
            "partition_counts": data["partition_counts"],
            "validation_probability_n": len(validation_probability),
            "validation_conformal_n": len(validation_conformal),
            "row_output_count": len(row_outputs),
            "row_key_policy": "SHA-256 of fixed project namespace plus REPORT_NUMBER; raw REPORT_NUMBER omitted",
        },
        "feature_names": feature_names,
        "feature_names_sha256": sha256_bytes(
            json.dumps(feature_names, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        ),
        "models": model_summaries,
        "row_output_contract": {
            "conformal_row_metadata": (
                "Each row/model stores true-label RAPS and LAC nonconformity scores, "
                "both alpha thresholds, and the Validation-Conformal-181 threshold provenance."
            ),
            "nonconformity_scores_are_descriptive_only": True,
            "thresholds_calibrated_only_on": "Validation_conformal_181",
            "validation_probability_prediction_set_exclusion": {
                "partition": "Validation_probability_eval_196",
                "expected_rows": 196,
                "reason": "reserved for probability calibration/evaluation; no conformal prediction sets are emitted",
            },
            "prediction_sets_emitted_for": [
                "Validation_conformal_181", "Test_1", "Test_2", "Partial_2026"
            ],
        },
        "row_predictions": row_outputs,
    }
    payload = (json.dumps(output, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.exists():
        raise FileExistsError(f"refusing to overwrite existing D1 output: {output_path}")
    output_path.write_bytes(payload)
    output["output_sha256"] = sha256_bytes(payload)
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description="Reconstruct Phase D A0 only")
    parser.add_argument("--mdm-dir", required=True, type=Path)
    parser.add_argument("--c3-reference", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = run_d1(args.mdm_dir, args.c3_reference, args.output)
    print(json.dumps({
        "status": result["status"],
        "output": str(args.output),
        "output_sha256": result["output_sha256"],
        "models": list(result["models"]),
        "row_predictions": result["data"]["row_output_count"],
        "a1_a4_run": False,
        "mc1_mc5_run": False,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
