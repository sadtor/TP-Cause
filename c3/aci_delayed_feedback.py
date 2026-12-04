"""C3-only ACI delayed-feedback evaluation; no model-family selection or MC1-MC5."""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import math
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Sequence

EXPECTED_C2_SHA256 = "1dcefc1e897fb105bd9a095e1d2b953b2f91ea9efaa0b4697c6b7e1039f9c00c"
EXPECTED_ARCHIVE_SHA256 = "68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782"
EXPECTED_MEMBER_SHA256 = "3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05"
EXPECTED_ARCHIVE_SIZE = 2304737
EXPECTED_MEMBER_SIZE = 6954199
MEMBER_NAME = "incident_gas_transmission_gathering_jan2010_present.txt"
C2_ARTIFACT_SHA256 = "8fd3f41153049338ff40f57f7f355804bc7ebe85a1d8ff0d31bccdc9124b1442"
C2_ARTIFACT_ID = 15827310449
C2_RUN_ID = 47306519556
PRIOR_JSON_FILENAMES = {
    "v1_1": "layer3_model_upgrade_v1_1.json",
    "v1_2": "layer3_model_upgrade_v1_2.json",
    "c1_v1_3": "layer3_c1_nested_selection_v1_3.json",
    "c2_v1_4": "layer3_c2_shap_stability_v1_4.json",
}
PRIOR_JSON_SHA256 = {
    "v1_1": "4ac7b12f2903eeaa4d5b6b26f31637afe5bf7b9ef35457519e192f5d010a9668",
    "v1_2": "1dcefc1e897fb105bd9a095e1d2b953b2f91ea9efaa0b4697c6b7e1039f9c00c",
    "c1_v1_3": "6b361c1cd7dc137c6b6e38001fe9306f5bf50ab087faf18cc3627f391ec6881a",
    "c2_v1_4": "d21a66adf252a23e585595b0c8e73980524f7e38e56d51a17c7317008788ac72",
}
MODELS = ("catboost", "random_forest")
FIXED_TEMPERATURES = {"catboost": 1.0, "random_forest": 0.9}
ALPHAS = (0.10, 0.05)
GAMMAS = (0.0, 0.005, 0.01, 0.02, 0.05)
CALENDAR_DELAYS = (0, 30, 90, 180)
EVENT_DELAYS = (0, 5, 15, 30)
CLASS_IDS = tuple(f"C{i:02d}" for i in range(1, 9))


def verify_prior_json_hashes(observed: dict[str, str]) -> dict[str, str]:
    if set(observed) != set(PRIOR_JSON_SHA256):
        raise ValueError("prior JSON SHA manifest has missing or unexpected entries")
    for label, expected in PRIOR_JSON_SHA256.items():
        if observed[label] != expected:
            raise ValueError(f"{label}: locked prior JSON SHA-256 mismatch")
    return dict(observed)


def verify_prior_json_files(reference_dir: Path) -> dict[str, str]:
    observed = {}
    for label, filename in PRIOR_JSON_FILENAMES.items():
        path = reference_dir / filename
        if not path.is_file():
            raise FileNotFoundError(f"locked prior JSON missing: {filename}")
        observed[label] = hashlib.sha256(path.read_bytes()).hexdigest()
    return verify_prior_json_hashes(observed)


def _alpha_t_mismatch_count(alpha_path: Sequence[float], alpha: float) -> int:
    return sum(float(value) != float(alpha) for value in alpha_path)


def _refit_parity_gate(fold_rows, validation_test_metrics, validation_conformal, test_static_conformal) -> bool:
    return (
        all(bool(v.get("passed")) for v in fold_rows.values())
        and all(bool(branch.get("passed")) for model in validation_test_metrics.values()
                for label in model.values() for branch in label.values())
        and all(bool(entry.get("metric_parity")) for model in validation_conformal.values()
                for entry in model.values())
        and all(bool(entry.get("passed")) for model in test_static_conformal.values()
                for partition in model.values() for entry in partition.values())
    )


def canonical_probability_sha256(values: Sequence[Sequence[float]]) -> str:
    import numpy as np
    array = np.asarray(values, dtype="<f8", order="C")
    if array.ndim != 2 or array.shape[1] != 8:
        raise ValueError("probability array must have shape (N,8)")
    if not np.isfinite(array).all():
        raise ValueError("probability array contains NaN or Inf")
    if array.shape[0] and np.any(np.abs(array.sum(axis=1, dtype=np.float64) - 1.0) > 1e-9):
        raise ValueError("probability row sums deviate from one by more than 1e-9")
    return hashlib.sha256(array.tobytes(order="C")).hexdigest()


def parse_locked_source(archive_path: Path) -> tuple[dict[str, dt.datetime], dict[str, int], dict[str, Any]]:
    raw = archive_path.read_bytes()
    if len(raw) != EXPECTED_ARCHIVE_SIZE or hashlib.sha256(raw).hexdigest() != EXPECTED_ARCHIVE_SHA256:
        raise ValueError("locked PHMSA archive identity mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        if zf.namelist().count(MEMBER_NAME) != 1:
            raise ValueError("locked PHMSA member missing or duplicated")
        member = zf.read(MEMBER_NAME)
    if len(member) != EXPECTED_MEMBER_SIZE or hashlib.sha256(member).hexdigest() != EXPECTED_MEMBER_SHA256:
        raise ValueError("locked PHMSA member identity mismatch")
    decoded = member.decode("cp1252", errors="strict")
    reader = csv.reader(io.StringIO(decoded, newline=""), delimiter="\t", quoting=csv.QUOTE_NONE)
    rows = list(reader)
    if len(rows) != 2072:
        raise ValueError(f"expected one header plus 2,071 source rows, observed {len(rows)}")
    header = rows[0]
    if len(header) != 623 or header[2] != "REPORT_NUMBER" or header[11] != "LOCAL_DATETIME":
        raise ValueError("locked PHMSA TSV schema/positions changed")
    by_key: dict[str, dt.datetime] = {}
    raw_order: dict[str, int] = {}
    for idx, row in enumerate(rows[1:]):
        if len(row) != 623:
            raise ValueError(f"ragged PHMSA source row {idx + 2}")
        key = row[2].strip()
        if not key or key in by_key:
            raise ValueError(f"blank or duplicate source REPORT_NUMBER: {key!r}")
        stamp = dt.datetime.strptime(row[11].strip(), "%m/%d/%Y %H:%M")
        if stamp.tzinfo is not None:
            stamp = stamp.astimezone(dt.timezone.utc).replace(tzinfo=None)
        by_key[key] = stamp
        raw_order[key] = idx
    if len(by_key) != 2071:
        raise ValueError("source REPORT_NUMBER count is not 2,071")
    return by_key, raw_order, {
        "source_mode": "owner_pinned_external",
        "archive_size_bytes": len(raw), "archive_sha256": hashlib.sha256(raw).hexdigest(),
        "member_name": MEMBER_NAME, "member_size_bytes": len(member),
        "member_sha256": hashlib.sha256(member).hexdigest(),
        "encoding": "cp1252 strict", "delimiter": "TAB", "quoting": "QUOTE_NONE",
        "timestamp_source_column": "LOCAL_DATETIME",
        "timestamp_source_column_zero_based_index": 11,
        "timestamp_parse_format": "%m/%d/%Y %H:%M",
        "timestamp_timezone": "tz-naive; interpreted as a linear naive timeline without artificial DST conversion",
        "timezone_normalization_rule": "timezone-aware values convert to UTC; observed source is tz-naive and remains on a linear naive timeline without artificial DST conversion",
        "timestamp_join": "locked_raw_phmsa_archive:LOCAL_DATETIME via REPORT_NUMBER in-memory join",
    }


def attach_and_audit_chronology(records: list[dict[str, Any]], timestamp_by_key: dict[str, dt.datetime]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    if len(records) != 2071 or len(timestamp_by_key) != 2071:
        raise ValueError("expected exactly 2,071 MDM and source rows")
    seen = set()
    for pos, row in enumerate(records):
        key = str(row["key"])
        if key in seen or key not in timestamp_by_key:
            raise ValueError(f"duplicate or unmatched REPORT_NUMBER: {key}")
        seen.add(key)
        row["timestamp"] = timestamp_by_key[key]
        row["mdm_row_index"] = pos
    targets = [r for r in records if r["partition"] in ("Test_1", "Test_2", "Partial_2026")]
    if len(targets) != 709:
        raise ValueError(f"expected 709 target records, observed {len(targets)}")
    partition_order = ("Test_1", "Test_2", "Partial_2026")
    raw_adjacent = {}
    for name in partition_order:
        part = [r for r in targets if r["partition"] == name]
        descending = equal = ascending = 0
        for left, right in zip(part, part[1:]):
            if right["timestamp"] < left["timestamp"]:
                descending += 1
            elif right["timestamp"] == left["timestamp"]:
                equal += 1
            else:
                ascending += 1
        raw_adjacent[name] = {
            "rows": len(part), "adjacent_pairs": max(0, len(part) - 1),
            "descending_adjacent_pairs": descending,
            "equal_adjacent_timestamps": equal,
            "ascending_adjacent_pairs": ascending,
        }
    groups: dict[dt.datetime, list[dict[str, Any]]] = defaultdict(list)
    for row in targets:
        groups[row["timestamp"]].append(row)
    tied = [group for group in groups.values() if len(group) > 1]
    same_timestamp_tie_count = len(tied)
    records_in_ties = sum(len(group) for group in tied)
    pair_count = sum(len(group) * (len(group) - 1) // 2 for group in tied)
    if (same_timestamp_tie_count, records_in_ties, pair_count) != (4, 8, 4):
        raise ValueError("locked same-timestamp tie counters changed")
    ordered = sorted(targets, key=lambda r: (r["timestamp"], str(r["key"]), int(r["mdm_row_index"])))
    if any(ordered[i]["timestamp"] > ordered[i + 1]["timestamp"] for i in range(len(ordered) - 1)):
        raise ValueError("sorted stream is not monotone")
    by_part = {name: [r for r in ordered if r["partition"] == name] for name in partition_order}
    if not (max(r["timestamp"] for r in by_part["Test_1"]) <
            min(r["timestamp"] for r in by_part["Test_2"]) and
            max(r["timestamp"] for r in by_part["Test_2"]) <
            min(r["timestamp"] for r in by_part["Partial_2026"])):
        raise ValueError("interpartition chronology violation")
    if sum(v["ascending_adjacent_pairs"] for v in raw_adjacent.values()) != 0:
        raise ValueError("raw chronology contains an ascending adjacent pair")
    expected = {"Test_1": (246, 0, 0), "Test_2": (369, 4, 0), "Partial_2026": (87, 0, 0)}
    for name, triple in expected.items():
        observed = raw_adjacent[name]
        if (observed["descending_adjacent_pairs"], observed["equal_adjacent_timestamps"],
            observed["ascending_adjacent_pairs"]) != triple:
            raise ValueError(f"raw adjacent chronology changed in {name}")
    chronology = {
        "target_records": 709, "unmatched_records": 0, "duplicate_join_keys": 0,
        "null_or_unparseable_timestamps": 0, "raw_original_order_adjacent_comparisons": raw_adjacent,
        "raw_original_order_is_nonincreasing_all_partitions": True,
        "sorted_stream_monotonicity": "PASS",
        "interpartition_chronology": "PASS",
        "same_timestamp_tie_count": same_timestamp_tie_count,
        "records_in_same_timestamp_tie_groups": records_in_ties,
        "same_timestamp_tie_pair_count": pair_count,
        "same_timestamp_tie_definitions": {
            "same_timestamp_tie_count": "distinct timestamp groups with more than one target record",
            "records_in_same_timestamp_tie_groups": "records participating in those groups",
            "same_timestamp_tie_pair_count": "sum(n_g*(n_g-1)/2) across tied groups",
        },
        "same_timestamp_tie_group_report_numbers": [
            sorted(str(r["key"]) for r in group)
            for group in sorted(tied, key=lambda g: g[0]["timestamp"])
        ],
        "stream_sort": ["canonical_LOCAL_DATETIME", "ascending_canonical_REPORT_NUMBER", "original_MDM_row_index"],
        "sorted_stream_record_count": len(ordered),
        "sorted_stream_report_number_sha256": hashlib.sha256(
            json.dumps([str(r["key"]) for r in ordered], separators=(",", ":")).encode("utf-8")
        ).hexdigest(),
        "timestamp_values_persisted": False,
    }
    return ordered, chronology


def _quantile(scores: Sequence[float], alpha_t: float) -> tuple[int | None, float | None, str]:
    n = len(scores)
    if alpha_t <= 0.0:
        return None, None, "FULL_SET_ALPHA_NONPOSITIVE"
    if alpha_t >= 1.0:
        return 0, None, "EMPTY_SET_ALPHA_GE_ONE"
    k = math.ceil((n + 1) * (1.0 - alpha_t))
    if k > n:
        return None, None, "FULL_SET_FINITE_SAMPLE_INDEX"
    if k < 1:
        return 0, None, "EMPTY_SET_FINITE_SAMPLE_INDEX"
    return k, float(sorted(scores)[k - 1]), "FINITE_THRESHOLD"


def _prediction_set(probabilities: Sequence[float], method: str, k: int | None,
                    threshold: float | None, status: str, raps_prediction_set) -> list[int]:
    if status.startswith("FULL_SET"):
        return list(range(8))
    if status.startswith("EMPTY_SET"):
        return []
    if threshold is None:
        raise ValueError("finite conformal threshold is missing")
    if method == "LAC":
        return [c for c, p in enumerate(probabilities) if 1.0 - float(p) <= threshold]
    # Must preserve the exact v1.2 threshold-crossing and epsilon behavior.
    return list(raps_prediction_set(probabilities, threshold, k_reg=1, lambda_reg=0.01))


def _metrics(y: Sequence[int], sets: Sequence[Sequence[int]]) -> dict[str, Any]:
    if not y:
        return {"n": 0, "coverage": None, "mean_set_size": None, "singleton_rate": None,
                "empty_rate": None, "full_rate": None}
    sizes = [len(s) for s in sets]
    return {
        "n": len(y), "coverage": sum(int(target) in pred for target, pred in zip(y, sets)) / len(y),
        "mean_set_size": sum(sizes) / len(sizes),
        "singleton_rate": sum(size == 1 for size in sizes) / len(sizes),
        "empty_rate": sum(size == 0 for size in sizes) / len(sizes),
        "full_rate": sum(size == 8 for size in sizes) / len(sizes),
    }


def _rolling50(y: Sequence[int], sets: Sequence[Sequence[int]], *,
              include_windows: bool = False, index_offset: int = 0) -> dict[str, Any]:
    coverages, sizes, windows = [], [], []
    for start in range(0, len(y) - 49):
        yy, ss = y[start:start + 50], sets[start:start + 50]
        coverage = sum(int(t) in s for t, s in zip(yy, ss)) / 50.0
        mean_size = sum(len(s) for s in ss) / 50.0
        coverages.append(coverage)
        sizes.append(mean_size)
        if include_windows:
            windows.append({
                "window_index": len(windows) + 1,
                "start_index_1based": index_offset + start + 1,
                "end_index_1based": index_offset + start + 50,
                "coverage": coverage,
                "mean_set_size": mean_size,
            })
    result = {
        "window_size": 50, "full_windows_only": True, "window_count": len(coverages),
        "coverage_min": min(coverages) if coverages else None,
        "coverage_mean": sum(coverages) / len(coverages) if coverages else None,
        "coverage_max": max(coverages) if coverages else None,
        "mean_set_size_min": min(sizes) if sizes else None,
        "mean_set_size_across_windows": sum(sizes) / len(sizes) if sizes else None,
        "mean_set_size_max": max(sizes) if sizes else None,
    }
    if include_windows:
        result["windows"] = windows
    return result


def _run_one(probabilities: Sequence[Sequence[float]], y: Sequence[int],
             timestamps: Sequence[dt.datetime], calibration_probabilities: Sequence[Sequence[float]],
             calibration_y: Sequence[int], method: str, alpha: float, gamma: float,
             delay_kind: str, delay: int, raps_score, raps_prediction_set,
             include_rolling_windows: bool = False) -> dict[str, Any]:
    if len(probabilities) != len(y) or len(y) != len(timestamps):
        raise ValueError("stream arrays are not aligned")
    if len(calibration_y) != 181 or len(calibration_probabilities) != 181:
        raise ValueError("fixed Validation-Conformal calibration anchor must contain 181 rows")
    if method == "LAC":
        cal_scores = [1.0 - float(p[int(target)]) for p, target in zip(calibration_probabilities, calibration_y)]
    else:
        cal_scores = [raps_score(p, int(target), k_reg=1, lambda_reg=0.01)
                      for p, target in zip(calibration_probabilities, calibration_y)]
    cal_sorted = sorted(cal_scores)
    errors: list[int] = []
    sets: list[list[int]] = []
    alpha_path: list[float] = []
    k_path: list[int | None] = []
    q_path: list[float | None] = []
    status_path: list[str] = []
    feedback_count = feedback_error_sum = 0
    pointer = 0
    release_times = ([stamp + dt.timedelta(days=delay) for stamp in timestamps]
                     if delay_kind == "calendar_day" else [])
    for t, (probs, target, stamp) in enumerate(zip(probabilities, y, timestamps)):
        if delay_kind == "calendar_day":
            while pointer < t and release_times[pointer] <= stamp:
                feedback_count += 1
                feedback_error_sum += errors[pointer]
                pointer += 1
        else:
            eligible = t - delay
            while pointer < max(0, eligible):
                feedback_count += 1
                feedback_error_sum += errors[pointer]
                pointer += 1
        alpha_t = alpha + gamma * (feedback_count * alpha - feedback_error_sum)
        k, q, status = _quantile(cal_sorted, alpha_t)
        pred_set = _prediction_set(probs, method, k, q, status, raps_prediction_set)
        error = int(int(target) not in pred_set)
        alpha_path.append(alpha_t); k_path.append(k); q_path.append(q); status_path.append(status)
        sets.append(pred_set); errors.append(error)
    metrics = _metrics(y, sets)
    return {
        "metrics": metrics,
        "partition_metrics": {
            name: _metrics([int(y[i]) for i in range(len(y)) if PARTITIONS[i] == name],
                           [sets[i] for i in range(len(y)) if PARTITIONS[i] == name])
            for name in ("Test_1", "Test_2", "Partial_2026")
        } if len(y) == len(PARTITIONS) else {},
        "alpha_trajectory": {"min": min(alpha_path), "mean": sum(alpha_path) / len(alpha_path),
                             "max": max(alpha_path), "final": alpha_path[-1]},
        "rolling_50": _rolling50(y, sets, include_windows=include_rolling_windows),
        "prediction_sets": sets, "errors": errors,
        "alpha_path": alpha_path, "k_path": k_path, "q_path": q_path,
        "status_path": status_path,
    }


PARTITIONS: list[str] = []


def run_aci_grid(ordered_records: list[dict[str, Any]], probabilities_by_model: dict[str, list[list[float]]],
                 calibration_by_model: dict[str, list[list[float]]], calibration_y: list[int],
                 output_metadata: dict[str, Any]) -> dict[str, Any]:
    from tp_cause.layer3_model_upgrade_v1_2 import _raps_score, _raps_prediction_set
    global PARTITIONS
    PARTITIONS = [r["partition"] for r in ordered_records]
    y = [int(r["y"]) for r in ordered_records]
    stamps = [r["timestamp"] for r in ordered_records]
    configs = []
    zero_delay_cache: dict[tuple[Any, ...], tuple[list[list[int]], list[float], list[int | None], list[float | None]]] = {}
    for model in MODELS:
        probs = probabilities_by_model[model]
        conf_probs = calibration_by_model[model]
        for method in ("LAC", "RAPS"):
            for alpha in ALPHAS:
                for gamma in GAMMAS:
                    for delay_kind, delays in (("calendar_day", CALENDAR_DELAYS), ("event_lag", EVENT_DELAYS)):
                        for delay in delays:
                            result = _run_one(probs, y, stamps, conf_probs, calibration_y,
                                              method, alpha, gamma, delay_kind, delay,
                                              _raps_score, _raps_prediction_set)
                            sets = result.pop("prediction_sets")
                            errors = result.pop("errors")
                            alpha_path = result.pop("alpha_path")
                            k_path = result.pop("k_path")
                            q_path = result.pop("q_path")
                            status_path = result.pop("status_path")
                            key = (model, method, alpha, gamma)
                            if delay == 0:
                                cache_key = key + (delay_kind,)
                                zero_delay_cache[cache_key] = (sets, alpha_path, k_path, q_path)
                            config = {
                                "model": model, "score": method, "alpha": alpha, "gamma": gamma,
                                "delay_kind": delay_kind, "delay": delay,
                                "metrics": result["metrics"],
                                "partition_metrics": result["partition_metrics"],
                                "alpha_trajectory": result["alpha_trajectory"],
                                "rolling_50": result["rolling_50"],
                                "partial_2026_continuous_stream_within_partition_rolling_50": _rolling50(
                                    y[-88:], sets[-88:], include_windows=True, index_offset=len(y) - 88
                                ),
                            }
                            if delay == 0 and gamma > 0:
                                observed = abs(sum(errors) / len(errors) - alpha)
                                bound = (max(alpha, 1.0 - alpha) + gamma) / (len(y) * gamma)
                                config["algebraic_cumulative_miscoverage_bound_under_immediate_feedback"] = {
                                    "name": "Algebraic Cumulative Miscoverage Bound under Immediate Feedback",
                                    "T": len(y), "alpha_1": alpha, "gamma": gamma,
                                    "observed_absolute_miscoverage_gap": observed,
                                    "bound": bound, "passed": observed <= bound + 1e-15,
                                }
                            else:
                                config["algebraic_cumulative_miscoverage_bound_under_immediate_feedback"] = {
                                    "applicable": False,
                                    "reason": "gamma_zero_or_feedback_not_immediate",
                                }
                            if gamma == 0.0:
                                static, ref_k, ref_q, ref_status = _static_reference_state(
                                    probs, conf_probs, calibration_y, method, alpha,
                                    _raps_score, _raps_prediction_set)
                                config["static_parity"] = {
                                    "reference": "v1.2 exact fixed-anchor marginal Split Conformal",
                                    "row_count": len(y),
                                    "alpha_t_mismatch_count": _alpha_t_mismatch_count(alpha_path, alpha),
                                    "k_t_mismatch_count": sum(value != ref_k for value in k_path),
                                    "q_t_mismatch_count": sum(value != ref_q for value in q_path),
                                    "status_mismatch_count": sum(value != ref_status for value in status_path),
                                    "prediction_set_mismatch_count": sum(a != b for a, b in zip(sets, static)),
                                    "prediction_set_sha256": hashlib.sha256(json.dumps(sets, separators=(",", ":")).encode()).hexdigest(),
                                }
                            configs.append(config)
    # Zero-delay calendar/event-lag equivalence is exact, including sets and trajectories.
    zero_delay_checks = 0
    for model in MODELS:
        for method in ("LAC", "RAPS"):
            for alpha in ALPHAS:
                for gamma in GAMMAS:
                    a = zero_delay_cache[(model, method, alpha, gamma, "calendar_day")]
                    b = zero_delay_cache[(model, method, alpha, gamma, "event_lag")]
                    if a != b:
                        raise ValueError(f"zero-delay bitwise parity failed: {model}/{method}/{alpha}/{gamma}")
                    zero_delay_checks += 1
    if len(configs) != 320:
        raise ValueError(f"expected 320 configurations, observed {len(configs)}")
    # Partial-2026 within-partition diagnostic: same anchor, but the ACI state starts at alpha_1.
    partial_records = [r for r in ordered_records if r["partition"] == "Partial_2026"]
    partial_indices = [i for i, r in enumerate(ordered_records) if r["partition"] == "Partial_2026"]
    partial_views = {}
    for model in MODELS:
        partial_views[model] = {}
        for method in ("LAC", "RAPS"):
            partial_views[model][method] = {}
            for alpha in ALPHAS:
                partial_views[model][method][str(alpha)] = {}
                for gamma in GAMMAS:
                    partial_views[model][method][str(alpha)][str(gamma)] = {}
                    for delay_kind, delays in (("calendar_day", CALENDAR_DELAYS), ("event_lag", EVENT_DELAYS)):
                        for delay in delays:
                            full_config = next(c for c in configs if c["model"] == model and c["score"] == method
                                               and c["alpha"] == alpha and c["gamma"] == gamma
                                               and c["delay_kind"] == delay_kind and c["delay"] == delay)
                            # Re-run only the 88-row slice with reset ACI state.
                            local_probs = [probabilities_by_model[model][i] for i in partial_indices]
                            local_y = [int(r["y"]) for r in partial_records]
                            local_stamps = [r["timestamp"] for r in partial_records]
                            local = _run_one(local_probs, local_y, local_stamps,
                                             calibration_by_model[model], calibration_y,
                                             method, alpha, gamma, delay_kind, delay,
                                             _raps_score, _raps_prediction_set,
                                             include_rolling_windows=True)
                            partial_views[model][method][str(alpha)][str(gamma)][f"{delay_kind}:{delay}"] = {
                                "metrics": local["metrics"],
                                "rolling_50": local["rolling_50"],
                            }
                            full_config.setdefault("partial_2026_continuous_stream", full_config["partition_metrics"]["Partial_2026"])
    return {
        "configuration_count": len(configs), "expected_configuration_count": 320,
        "zero_delay_bitwise_equivalence_checks": zero_delay_checks,
        "configurations": configs,
        "partial_2026_within_partition_reset_diagnostic": partial_views,
    }


def _static_reference_state(probabilities, calibration_probabilities, calibration_y, method, alpha,
                            raps_score, raps_prediction_set):
    if method == "LAC":
        scores = [1.0 - float(p[int(t)]) for p, t in zip(calibration_probabilities, calibration_y)]
    else:
        scores = [raps_score(p, int(t), k_reg=1, lambda_reg=0.01)
                  for p, t in zip(calibration_probabilities, calibration_y)]
    k, q, status = _quantile(scores, alpha)
    sets = [_prediction_set(p, method, k, q, status, raps_prediction_set) for p in probabilities]
    return sets, k, q, status


def _static_reference(probabilities, calibration_probabilities, calibration_y, method, alpha,
                      raps_score, raps_prediction_set):
    return _static_reference_state(probabilities, calibration_probabilities, calibration_y,
                                   method, alpha, raps_score, raps_prediction_set)[0]


def _metric_parity(old: dict[str, Any], new: dict[str, Any]) -> dict[str, Any]:
    fields = ("log_loss", "macro_f1", "balanced_accuracy", "multiclass_brier_sum_over_classes")
    deltas = {}
    passed = True
    for field in fields:
        a, b = float(old[field]), float(new[field])
        delta = abs(a - b)
        deltas[field] = {"reference": a, "refit": b, "absolute_delta": delta}
        if not math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-10):
            passed = False
    return {"passed": passed, "metrics": deltas}


def _align_stream_probabilities(records: list[dict[str, Any]],
                                probabilities_by_partition: dict[str, list[list[float]]],
                                ordered_keys: list[str]) -> list[list[float]]:
    by_key: dict[str, list[float]] = {}
    for partition in ("Test_1", "Test_2", "Partial_2026"):
        part_rows = [row for row in records if row["partition"] == partition]
        part_probs = probabilities_by_partition[partition]
        if len(part_rows) != len(part_probs):
            raise ValueError(f"{partition}: probability/record row count mismatch")
        for row, probs in zip(part_rows, part_probs):
            key = str(row["key"])
            if key in by_key:
                raise ValueError(f"duplicate target REPORT_NUMBER while aligning stream probabilities: {key}")
            by_key[key] = probs
    if len(by_key) != len(ordered_keys) or set(by_key) != set(ordered_keys):
        raise ValueError("stream probability REPORT_NUMBER membership mismatch")
    return [by_key[key] for key in ordered_keys]


def run_c3(mdm_dir: Path, c2_json_path: Path, archive_path: Path, output_path: Path) -> dict[str, Any]:
    import numpy as np
    from tp_cause.layer3_baseline import _encode, _fit_encoder, _validation_split, load_dataset
    from tp_cause.layer3_model_upgrade_v1_2 import (
        _folds, _fit_new_estimator, _predict_new_estimator, _temperature_apply,
        _classification_metrics, MODEL_CONFIGS, _feature_hash,
    )
    from tp_cause.layer3_calibration import fit_temperature

    prior_json_sha256 = verify_prior_json_files(c2_json_path.parent)
    c2_bytes = c2_json_path.read_bytes()
    observed_c2_sha256 = hashlib.sha256(c2_bytes).hexdigest()
    print("C2_JSON_PATH:", c2_json_path.resolve())
    print("C2_JSON_SIZE_BYTES:", len(c2_bytes))
    print("C2_JSON_SHA256:", observed_c2_sha256)
    if observed_c2_sha256 != EXPECTED_C2_SHA256:
        raise ValueError(
            f"C2 v1.2 JSON SHA-256 mismatch: expected={EXPECTED_C2_SHA256} observed={observed_c2_sha256}"
        )
    old = json.loads(c2_bytes.decode("utf-8"))
    data = load_dataset(mdm_dir, enforce_locked_counts=True)
    records = data["records"]
    train = [r for r in records if r["partition"] == "Train"]
    validation = [r for r in records if r["partition"] == "Validation"]
    probability_eval, conformal_cal = _validation_split(validation)
    if (len(train), len(validation), len(probability_eval), len(conformal_cal)) != (985, 377, 196, 181):
        raise ValueError("locked Train/Validation/calibration counts changed")
    if list(old["feature_fields"]) != list(data["feature_fields"]):
        raise ValueError("C2 and MDM feature-field contracts differ")
    expected_membership = old["oof"]["report_number_membership"]
    expected_oof_keys = [x["REPORT_NUMBER"] for x in expected_membership]
    fold_rows: dict[str, dict[str, list[float]]] = {m: {} for m in MODELS}
    fold_predictions: dict[str, dict[str, list[float]]] = {m: {} for m in MODELS}
    for fold in _folds(train):
        fit_rows, held_rows = fold["fit_rows"], fold["oof_rows"]
        encoder, feature_names = _fit_encoder(fit_rows)
        x_fit = [_encode(r, encoder, feature_names) for r in fit_rows]
        y_fit = [int(r["y"]) for r in fit_rows]
        x_held = [_encode(r, encoder, feature_names) for r in held_rows]
        for model in MODELS:
            estimator = _fit_new_estimator(model, x_fit, y_fit)
            predicted = _predict_new_estimator(estimator, x_held)
            for row, probs in zip(held_rows, predicted):
                fold_predictions[model][str(row["key"])] = probs
    for model in MODELS:
        if set(fold_predictions[model]) != set(expected_oof_keys):
            raise ValueError(f"{model}: OOF membership mismatch")
        ref = old["oof"]["predictions"][model]["unweighted_raw"]
        new = [fold_predictions[model][key] for key in expected_oof_keys]
        arr_ref = np.asarray(ref, dtype=np.float64)
        arr_new = np.asarray(new, dtype=np.float64)
        if arr_ref.shape != (513, 8) or arr_new.shape != (513, 8):
            raise ValueError("OOF array shape mismatch")
        delta = np.abs(arr_ref - arr_new)
        fold_rows[model] = {
            "reference_sha256": canonical_probability_sha256(arr_ref),
            "refit_sha256": canonical_probability_sha256(arr_new),
            "max_abs_delta": float(delta.max()),
            "mismatch_count": int(np.count_nonzero(delta != 0.0)),
            "passed": bool(float(delta.max()) <= 1e-10),
        }
        if not fold_rows[model]["passed"]:
            raise ValueError(f"{model}: Train OOF rowwise refit parity exceeded 1e-10")
    final_encoder, feature_names = _fit_encoder(train)
    if feature_names != old["final_feature_names"] or _feature_hash(feature_names) != old["final_feature_names_sha256"]:
        raise ValueError("final encoder feature-name parity failed")
    x_train = [_encode(r, final_encoder, feature_names) for r in train]
    y_train = [int(r["y"]) for r in train]
    final_models = {}
    for model in MODELS:
        final_models[model] = _fit_new_estimator(model, x_train, y_train)
    datasets = {
        "Validation_probability_eval_196": probability_eval,
        "Validation_conformal_181": conformal_cal,
        "Test_1": [r for r in records if r["partition"] == "Test_1"],
        "Test_2": [r for r in records if r["partition"] == "Test_2"],
        "Partial_2026": [r for r in records if r["partition"] == "Partial_2026"],
    }
    probabilities = {m: {} for m in MODELS}
    hashes = {m: {} for m in MODELS}
    parity = {m: {} for m in MODELS}
    for model in MODELS:
        temperature = float(old["calibration_design"]["temperatures"][model]["unweighted_raw"])
        if temperature != FIXED_TEMPERATURES[model]:
            raise ValueError(f"{model}: locked temperature differs from owner authorization")
        for label, rows in datasets.items():
            x_rows = [_encode(r, final_encoder, feature_names) for r in rows]
            raw = _predict_new_estimator(final_models[model], x_rows)
            scaled = _temperature_apply(raw, temperature)
            probabilities[model][label] = scaled
            hashes[model][label] = {
                "raw": canonical_probability_sha256(raw),
                "temperature_scaled": canonical_probability_sha256(scaled),
                "rows": len(rows), "shape": [len(rows), 8],
                "canonical_dtype": "float64 little-endian C-contiguous",
                "class_order": list(CLASS_IDS),
            }
            if label in ("Validation_probability_eval_196", "Test_1", "Test_2", "Partial_2026"):
                old_block = (old["validation_probability_evaluation"][model] if label.startswith("Validation")
                             else old["evaluation"][label][model])
                parity[model][label] = {
                    branch: _metric_parity(old_block[branch], _classification_metrics(
                        [int(r["y"]) for r in rows], raw if branch == "unweighted_raw" else scaled))
                    for branch in ("unweighted_raw", "unweighted_temperature_scaled")
                }
                if not all(v["passed"] for v in parity[model][label].values()):
                    raise ValueError(f"{model}: metric refit parity failed in {label}")
                # Temperature must preserve argmax-derived metrics exactly.
                if (parity[model][label]["unweighted_raw"]["metrics"]["macro_f1"]["refit"] !=
                    parity[model][label]["unweighted_temperature_scaled"]["metrics"]["macro_f1"]["refit"] or
                    parity[model][label]["unweighted_raw"]["metrics"]["balanced_accuracy"]["refit"] !=
                    parity[model][label]["unweighted_temperature_scaled"]["metrics"]["balanced_accuracy"]["refit"]):
                    raise ValueError("temperature scaling changed argmax-derived metrics")
        # OOF temperature is independently recomputed from the refitted OOF arrays.
        y_oof = [int(x["CAUSE_INDEX"]) for x in expected_membership]
        oof_refit = [fold_predictions[model][key] for key in expected_oof_keys]
        if fit_temperature(y_oof, oof_refit) != FIXED_TEMPERATURES[model]:
            raise ValueError(f"{model}: refit OOF temperature parity failed")
    # Conformal-calibration and Partial-2026 diagnostics available in v1.2 are explicitly compared.
    conformal_parity = {}
    from tp_cause.layer3_model_upgrade_v1_2 import _raps_score, _raps_prediction_set
    for model in MODELS:
        conf_probs = probabilities[model]["Validation_conformal_181"]
        conf_y = [int(r["y"]) for r in conformal_cal]
        conf_diag = {}
        for alpha in ALPHAS:
            for method in ("LAC", "RAPS"):
                static = _static_reference(conf_probs, conf_probs, conf_y, method, alpha,
                                           _raps_score, _raps_prediction_set)
                metrics = _metrics(conf_y, static)
                old_metrics = old["conformal_calibration"]["calibration_set_diagnostics"][model]["unweighted_temperature_scaled"][str(alpha)][method]
                conf_diag[f"{method}:{alpha}"] = {
                    "metric_parity": all(math.isclose(float(metrics[k]), float(old_metrics[old_k]),
                        rel_tol=1e-9, abs_tol=1e-10) for k, old_k in
                        (("coverage", "empirical_coverage"), ("mean_set_size", "mean_set_size"),
                         ("singleton_rate", "singleton_rate"), ("empty_rate", "empty_rate"))),
                    "refit_metrics": metrics, "v1_2_metrics": old_metrics,
                }
                if not conf_diag[f"{method}:{alpha}"]["metric_parity"]:
                    raise ValueError(f"{model}: Validation-Conformal 181 metric parity failed for {method}/{alpha}")
        conformal_parity[model] = conf_diag
    # In-memory timestamp join and deterministic stream order.
    timestamp_by_key, raw_order, source_metadata = parse_locked_source(archive_path)
    ordered, chronology = attach_and_audit_chronology(records, timestamp_by_key)
    ordered_keys = [str(r["key"]) for r in ordered]
    ordered_targets = [int(r["y"]) for r in ordered]
    ordered_probabilities = {}
    calibration_probabilities = {}
    calibration_y = [int(r["y"]) for r in conformal_cal]
    for model in MODELS:
        ordered_probabilities[model] = _align_stream_probabilities(
            records,
            {partition: probabilities[model][partition]
             for partition in ("Test_1", "Test_2", "Partial_2026")},
            ordered_keys,
        )
        calibration_probabilities[model] = probabilities[model]["Validation_conformal_181"]
    grid = run_aci_grid(ordered, ordered_probabilities, calibration_probabilities,
                        calibration_y, source_metadata)
    if any(any(c.get("static_parity", {}).get(k, 0) != 0 for k in
                   ("alpha_t_mismatch_count", "k_t_mismatch_count", "q_t_mismatch_count", "status_mismatch_count",
                    "prediction_set_mismatch_count"))
           for c in grid["configurations"] if c["gamma"] == 0.0):
        raise ValueError("gamma=0 rowwise k_t/q_t/status/prediction-set static parity failed")
    conformal_evaluation_parity = {}
    for model in MODELS:
        conformal_evaluation_parity[model] = {}
        for partition in ("Test_1", "Test_2", "Partial_2026"):
            conformal_evaluation_parity[model][partition] = {}
            for alpha in ALPHAS:
                for method in ("LAC", "RAPS"):
                    config = next(c for c in grid["configurations"]
                                  if c["model"] == model and c["score"] == method
                                  and c["alpha"] == alpha and c["gamma"] == 0.0
                                  and c["delay_kind"] == "calendar_day" and c["delay"] == 0)
                    new_metrics = config["partition_metrics"][partition]
                    old_metrics = old["conformal_evaluation"][partition][model][
                        "unweighted_temperature_scaled"][str(alpha)]["marginal"][method]
                    fields = (("coverage", "empirical_coverage"),
                              ("mean_set_size", "mean_set_size"),
                              ("singleton_rate", "singleton_rate"),
                              ("empty_rate", "empty_rate"))
                    deltas = {}
                    passed = True
                    for new_key, old_key in fields:
                        a, b = float(new_metrics[new_key]), float(old_metrics[old_key])
                        deltas[new_key] = {"refit": a, "v1_2": b, "absolute_delta": abs(a-b)}
                        if not math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-10):
                            passed = False
                    conformal_evaluation_parity[model][partition][f"{method}:{alpha}"] = {
                        "passed": passed, "metrics": deltas}
                    if not passed:
                        raise ValueError(f"{model}/{partition}/{method}/{alpha}: v1.2 conformal metric parity failed")
    refit_parity_verified = _refit_parity_gate(
        fold_rows, parity, conformal_parity, conformal_evaluation_parity
    )
    if not refit_parity_verified:
        raise ValueError("refit_parity_verified gate failed")

    result = {
        "specification": "TP-Cause Layer 3 C3 ACI Delayed Feedback v1.5",
        "refit_parity_verified": True,
        "formal_status": "C3 NOT CLOSED — AUDIT HOLD",
        "source": source_metadata,
        "c2_reference": {
            "artifact_id": C2_ARTIFACT_ID, "workflow_run_id": C2_RUN_ID,
            "artifact_sha256": C2_ARTIFACT_SHA256,
            "prior_json_sha256": prior_json_sha256,
            "v1_1_json_sha256": PRIOR_JSON_SHA256["v1_1"],
            "v1_2_json_sha256": PRIOR_JSON_SHA256["v1_2"],
            "c1_v1_3_json_sha256": PRIOR_JSON_SHA256["c1_v1_3"],
            "c2_v1_4_json_sha256": PRIOR_JSON_SHA256["c2_v1_4"],
        },
        "data": {"input_rows": 2071, "target_stream_rows": 709,
                 "partition_counts": {"Test_1": 247, "Test_2": 374, "Partial_2026": 88},
                 "models": list(MODELS), "temperatures": FIXED_TEMPERATURES,
                 "score_methods": ["LAC", "RAPS"], "alphas": list(ALPHAS),
                 "gammas": list(GAMMAS), "calendar_delays_days": list(CALENDAR_DELAYS),
                 "event_lag_delays": list(EVENT_DELAYS)},
        "chronology": chronology,
        "refit_parity": {
            "train_oof_513_rowwise": fold_rows,
            "validation_test_metrics": parity,
            "validation_conformal_181": conformal_parity,
            "test_and_partial_2026_static_conformal_metrics": conformal_evaluation_parity,
            "metric_parity_scope": {
                "Validation_probability_eval_196": "metric parity verified",
                "Validation_conformal_181": "metric parity verified against v1.2 calibration diagnostics",
                "Test_1": "metric parity verified",
                "Test_2": "metric parity verified",
                "Partial_2026": "metric parity verified where v1.2 evaluation metrics exist",
            },
            "refit_parity_verified": True,
            "provenance_probability_sha256": hashes,
            "probability_fingerprints": hashes,
            "probability_hash_interpretation": "SHA-256 fingerprints only; not a substitute for rowwise parity",
            "tolerances": {"rel_tol": 1e-9, "abs_tol": 1e-10},
        },
        "aci": {
            "feedback_update": "alpha_t = alpha_1 + gamma * sum_{j in A_t}(alpha - err_j)",
            "no_clamping": True,
            "saturation": {"alpha_t_le_0_or_k_gt_181": "full_set",
                           "alpha_t_ge_1": "empty_set"},
            "quantile": "k=ceil((181+1)*(1-alpha_t)); one-indexed order statistic",
            "fixed_calibration_anchor": "Validation-Conformal n=181; never updated",
            "primary_score": "LAC; supplementary deterministic RAPS k_reg=1 lambda=0.01",
            "raps_behavior": "exact v1.2 _raps_score/_raps_prediction_set; APS tie order by ascending locked class index; include threshold-crossing class; comparison score + 1e-15 >= threshold",
            "stream": "continuous Test_1 247 -> Test_2 374 -> Partial_2026 88; no reset",
            "static_parity_gamma_zero": "rowwise alpha_t, k_t, q_t, status, and exact prediction-set equality to fixed-anchor marginal Split Conformal",
            "zero_delay_calendar_event_bitwise_parity": "PASS",
            "algebraic_bound": "Algebraic Cumulative Miscoverage Bound under Immediate Feedback",
            **grid,
        },
        "limitations": {
            "mondrian": "not used; unavailable under owner contract",
            "mc1_mc5": "not run",
            "other_model_arms": "not fitted or evaluated",
            "raw_source_archive": "temporary only; not included in output artifact",
            "partial_2026": "reported separately; not pooled with earlier test partitions",
        },
    }
    payload = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.exists():
        raise FileExistsError(f"refusing to overwrite C3 output: {output_path}")
    output_path.write_bytes(payload)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mdm-dir", type=Path, required=True)
    parser.add_argument("--c2-json", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run_c3(args.mdm_dir, args.c2_json, args.archive, args.output)
    print("#############")
    print("C3_STATUS: COMPUTED — AUDIT HOLD")
    print("CONFIGURATIONS:", result["aci"]["configuration_count"])
    print("ZERO_DELAY_BITWISE_CHECKS:", result["aci"]["zero_delay_bitwise_equivalence_checks"])
    print("OUTPUT:", args.output)
    print("OUTPUT_SHA256:", hashlib.sha256(args.output.read_bytes()).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
