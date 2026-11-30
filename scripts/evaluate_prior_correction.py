#!/usr/bin/env python3
"""Run the locked Layer 3 balanced-logistic prior-correction comparison."""
from __future__ import annotations

import hashlib
import json
import math
import os
from collections import Counter
from pathlib import Path

from tp_cause import io_guard
from tp_cause.mdm_builder import (
    PHMSA_SOURCE_PROFILE,
    build_option_a_from_archive,
    write_option_a_build,
)
from tp_cause.layer3_baseline import (
    _encode,
    _fit_encoder,
    _temperature_scale,
    _validation_split,
    load_dataset,
)
from tp_cause.layer3_model_upgrade import (
    ALPHAS,
    _aps_score,
    _classification_metrics,
    _class_weights,
    _conformal_quantile,
    _fit_temperature,
    _fit_weighted_logistic,
    _predict_linear,
)

ROOT = Path(__file__).resolve().parents[1]
SOURCE_URL = (
    "https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/data_statistics/"
    "pipeline/incident_gas_transmission_gathering_jan2010_present.zip"
)
SOURCE_PATH = Path(os.environ.get("TP_CAUSE_SOURCE_ZIP", "/tmp/phmsa_source.zip"))
MDM_DIR = Path(os.environ.get("TP_CAUSE_MDM_DIR", "/tmp/tp-cause-mdm-v1"))
OUTPUT = Path(os.environ.get("TP_CAUSE_OUTPUT", "/tmp/tp-cause-prior-correction-output/prior_correction_comparison.json")).expanduser()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def softmax(values):
    maximum = max(values)
    exps = [math.exp(max(-700.0, value - maximum)) for value in values]
    total = sum(exps)
    return [value / total for value in exps]


def correct_priors(probabilities, class_weights):
    corrected = [p / w for p, w in zip(probabilities, class_weights)]
    total = sum(corrected)
    if not math.isfinite(total) or total <= 0:
        raise RuntimeError("Prior correction produced an invalid probability denominator")
    return [value / total for value in corrected]


def main() -> None:
    if not SOURCE_PATH.is_file():
        raise FileNotFoundError(f"PHMSA source ZIP not found: {SOURCE_PATH}")
    expected = PHMSA_SOURCE_PROFILE
    observed_hash = sha256_file(SOURCE_PATH)
    observed_size = SOURCE_PATH.stat().st_size
    if observed_hash != expected["expected_sha256"] or observed_size != expected["expected_size_bytes"]:
        raise RuntimeError(
            "Downloaded PHMSA archive does not match the locked source identity: "
            f"size={observed_size}, sha256={observed_hash}"
        )

    if MDM_DIR.exists():
        raise RuntimeError(f"Refusing to reuse existing MDM output directory: {MDM_DIR}")
    MDM_DIR.mkdir(parents=True)
    spec = io_guard.ExpectedArtifactSpec(
        artifact_name=expected["artifact_name"],
        expected_size_bytes=expected["expected_size_bytes"],
        expected_sha256=expected["expected_sha256"],
        expected_kind="zip",
        member_name=expected["member_name"],
        member_size_bytes=expected["member_size_bytes"],
        member_sha256=expected["member_sha256"],
        max_member_size_bytes=64 * 1024 * 1024,
        max_compression_ratio=25.0,
    )
    build = build_option_a_from_archive(
        str(SOURCE_PATH),
        archive_spec=spec,
        repository_root=str(ROOT),
        class_index_map=json.loads((ROOT / "config/class_index_map.json").read_text(encoding="utf-8")),
    )
    write_option_a_build(build, output_root=str(MDM_DIR), repository_root=str(ROOT))
    data = load_dataset(MDM_DIR, ROOT / "config/class_index_map.json", enforce_locked_counts=True)
    records = data["records"]
    train = [row for row in records if row["partition"] == "Train"]
    validation = [row for row in records if row["partition"] == "Validation"]
    probability_cal, conformal_cal = _validation_split(validation)
    if (len(train), len(validation), len(probability_cal), len(conformal_cal)) != (985, 377, 196, 181):
        raise RuntimeError("Locked Train/Validation/calibration counts failed")

    encoder, feature_names = _fit_encoder(train)
    x_train = [_encode(row, encoder, feature_names) for row in train]
    y_train = [row["y"] for row in train]
    model_weights = _fit_weighted_logistic(x_train, y_train, len(feature_names))
    class_weights_by_class = [len(y_train) / (8.0 * Counter(y_train)[c]) for c in range(8)]

    def predict(rows):
        result = []
        for row in rows:
            vector = _encode(row, encoder, feature_names)
            result.append(_predict_linear(model_weights, vector))
        return result

    # Compare the unchanged balanced probabilities with inverse-weight prior correction.
    cal_raw = predict(probability_cal)
    conf_raw = predict(conformal_cal)
    variants = {
        "balanced_logistic_uncorrected": {
            "probability_calibration_raw": cal_raw,
            "conformal_raw": conf_raw,
        },
        "balanced_logistic_prior_corrected": {
            "probability_calibration_raw": [correct_priors(p, class_weights_by_class) for p in cal_raw],
            "conformal_raw": [correct_priors(p, class_weights_by_class) for p in conf_raw],
        },
    }

    test_partitions = ("Test_1", "Test_2", "Partial_2026")
    evaluations = {}
    temperatures = {}
    conformal_thresholds = {}
    for variant, payload in variants.items():
        y_prob = [row["y"] for row in probability_cal]
        temperature = _fit_temperature(y_prob, payload["probability_calibration_raw"])
        temperatures[variant] = temperature
        y_conf = [row["y"] for row in conformal_cal]
        conf_probs = [
            _temperature_scale(row, temperature) for row in payload["conformal_raw"]
        ]
        lac_scores = [1.0 - row[target] for target, row in zip(y_conf, conf_probs)]
        aps_scores = [_aps_score(row, target) for target, row in zip(y_conf, conf_probs)]
        thresholds = {
            "LAC": {alpha: _conformal_quantile(lac_scores, alpha) for alpha in ALPHAS},
            "APS": {alpha: _conformal_quantile(aps_scores, alpha) for alpha in ALPHAS},
        }
        conformal_thresholds[variant] = {
            method: {str(alpha): (value if math.isfinite(value) else None)
                     for alpha, value in method_thresholds.items()}
            for method, method_thresholds in thresholds.items()
        }
        evaluations[variant] = {}
        for partition in test_partitions:
            subset = [row for row in records if row["partition"] == partition]
            raw = predict(subset)
            if variant.endswith("prior_corrected"):
                raw = [correct_priors(p, class_weights_by_class) for p in raw]
            calibrated = [_temperature_scale(row, temperature) for row in raw]
            evaluations[variant][partition] = _classification_metrics(
                [row["y"] for row in subset], calibrated, data["class_ids"], thresholds
            )

    result = {
        "study": "TP-Cause balanced-logistic probability prior-correction comparison",
        "comparison_version": "1.0",
        "source": {
            "url": SOURCE_URL,
            "archive_size_bytes": observed_size,
            "archive_sha256": observed_hash,
            "member_name": expected["member_name"],
            "member_sha256": expected["member_sha256"],
            "verification": "PHMSA_SOURCE_PROFILE plus IO Guard v1.1 verified ZIP member",
        },
        "git": {
            "commit": os.environ.get("GITHUB_SHA"),
            "ref": os.environ.get("GITHUB_REF"),
        },
        "data": {
            "input_rows": data["input_row_count"],
            "partition_counts": data["partition_counts"],
            "feature_fields": data["feature_fields"],
            "encoded_feature_count": len(feature_names),
            "training_class_counts": {f"C{i+1:02d}": Counter(y_train)[i] for i in range(8)},
        },
        "method": {
            "model": "Exact Layer 3 v1.1 class-balanced multinomial logistic implementation",
            "prior_correction": "p_corrected[c] = (p_balanced[c] / w[c]) / sum_j(p_balanced[j] / w[j]); w[c]=n_train/(8*n_train_class_c)",
            "separate_temperature_calibration": "Each variant fits its own fixed-grid temperature on the locked 196-row probability-calibration subset",
            "conformal_calibration": "Disjoint locked 181-row Validation subset; LAC and nonrandomized APS; alpha levels inherited from Layer 3 v1.1",
            "test_partitions_used_for_fitting_calibration_or_quantiles": [],
            "partial_2026_pooled": False,
        },
        "temperatures": temperatures,
        "conformal_thresholds": conformal_thresholds,
        "evaluation": evaluations,
    }
    output_path = OUTPUT if OUTPUT.is_absolute() else OUTPUT.absolute()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    io_guard.safe_write_output(
        output_path, payload, allowed_output_root=output_path.parent,
        repository_root=ROOT,
    )
    print("#############")
    print("STATUS: PASS")
    print(f"OUTPUT: {output_path}")
    print(f"SIZE_BYTES: {len(payload)}")
    print(f"SHA256: {hashlib.sha256(payload).hexdigest()}")
    print(f"TEMPERATURES: {json.dumps(temperatures, sort_keys=True)}")
    for variant, partitions in evaluations.items():
        for partition, metrics in partitions.items():
            print(
                f"{variant} | {partition} | n={metrics['n']} "
                f"accuracy={metrics['accuracy']:.6f} "
                f"macro_f1={metrics['macro_f1']:.6f} "
                f"balanced_accuracy={metrics['balanced_accuracy']:.6f} "
                f"log_loss={metrics['log_loss']:.6f}"
            )


if __name__ == "__main__":
    main()
