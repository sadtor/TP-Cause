import datetime as dt
import unittest

from tp_cause.layer3_model_upgrade_v1_2 import _aps_order, _raps_prediction_set, _raps_score

from c3.aci_delayed_feedback import (
    _metrics, _quantile, _rolling50, _run_one, _align_stream_probabilities,
    attach_and_audit_chronology, canonical_probability_sha256,
    CALENDAR_DELAYS, EVENT_DELAYS, GAMMAS,
    MODELS, ALPHAS, PRIOR_JSON_SHA256, verify_prior_json_hashes,
    _alpha_t_mismatch_count, _refit_parity_gate,
)


def fake_raps_score(probabilities, true_class, *, k_reg=1, lambda_reg=0.01):
    order = sorted(range(8), key=lambda i: (-probabilities[i], i))
    total = 0.0
    for rank, cls in enumerate(order, 1):
        total += probabilities[cls]
        if cls == true_class:
            return total + lambda_reg * max(0, rank-k_reg)
    raise AssertionError


def fake_raps_set(probabilities, threshold, *, k_reg=1, lambda_reg=0.01):
    order = sorted(range(8), key=lambda i: (-probabilities[i], i))
    chosen, total = [], 0.0
    for rank, cls in enumerate(order, 1):
        chosen.append(cls)
        total += probabilities[cls]
        if total + lambda_reg * max(0, rank-k_reg) + 1e-15 >= threshold:
            break
    return chosen


class C3ContractTests(unittest.TestCase):
    def test_canonical_probability_hash_is_stable_and_fail_closed(self):
        rows = [[0.5, 0.5, 0, 0, 0, 0, 0, 0], [1, 0, 0, 0, 0, 0, 0, 0]]
        self.assertEqual(canonical_probability_sha256(rows), canonical_probability_sha256(rows))
        with self.assertRaises(ValueError):
            canonical_probability_sha256([[1.0, 0.0]])
        with self.assertRaises(ValueError):
            canonical_probability_sha256([[0.5, 0.4, 0, 0, 0, 0, 0, 0]])
        with self.assertRaises(ValueError):
            canonical_probability_sha256([[float("nan"), 0, 0, 0, 0, 0, 0, 0]])

    def test_quantile_saturation_and_finite_sample_index(self):
        scores = [0.1] * 181
        self.assertEqual(_quantile(scores, 0.0), (None, None, "FULL_SET_ALPHA_NONPOSITIVE"))
        self.assertEqual(_quantile(scores, 1.0), (0, None, "EMPTY_SET_ALPHA_GE_ONE"))
        k, q, status = _quantile(scores, 0.10)
        self.assertEqual((k, q, status), (164, 0.1, "FINITE_THRESHOLD"))
        self.assertEqual(_quantile(scores, 0.001)[2], "FULL_SET_FINITE_SAMPLE_INDEX")

    def test_immediate_feedback_uses_only_prior_observations(self):
        cal = [[0.9, 0.1, 0, 0, 0, 0, 0, 0] for _ in range(181)]
        cy = [0] * 181
        stream = [[0.8, 0.2, 0, 0, 0, 0, 0, 0] for _ in range(3)]
        y = [0, 0, 0]
        stamps = [dt.datetime(2024, 1, 1) + dt.timedelta(days=i) for i in range(3)]
        a = _run_one(stream, y, stamps, cal, cy, "LAC", 0.1, 0.05,
                     "calendar_day", 0, fake_raps_score, fake_raps_set)
        b = _run_one(stream, y, stamps, cal, cy, "LAC", 0.1, 0.05,
                     "event_lag", 0, fake_raps_score, fake_raps_set)
        self.assertAlmostEqual(a["alpha_path"][0], 0.1)
        self.assertAlmostEqual(a["alpha_path"][1], 0.055)
        self.assertAlmostEqual(a["alpha_path"][2], 0.01)
        self.assertEqual(a["alpha_path"], b["alpha_path"])
        self.assertEqual(a["prediction_sets"], b["prediction_sets"])
        delayed = _run_one(stream, y, stamps, cal, cy, "LAC", 0.1, 0.05,
                           "event_lag", 5, fake_raps_score, fake_raps_set)
        self.assertEqual(delayed["alpha_path"], [0.1, 0.1, 0.1])

    def test_rolling_50_uses_complete_windows_only(self):
        y = [0] * 51
        sets = [[0] for _ in y]
        result = _rolling50(y, sets)
        self.assertEqual(result["window_count"], 2)
        self.assertTrue(result["full_windows_only"])
        self.assertEqual(result["coverage_mean"], 1.0)

    def test_partial_2026_has_both_39_window_views(self):
        y = [0] * 709
        sets = [[0] for _ in y]
        continuous = _rolling50(y[-88:], sets[-88:], include_windows=True, index_offset=621)
        reset = _rolling50(y[-88:], sets[-88:], include_windows=True)
        self.assertEqual(continuous["window_count"], 39)
        self.assertEqual(reset["window_count"], 39)
        self.assertEqual(len(continuous["windows"]), 39)
        self.assertEqual(len(reset["windows"]), 39)
        self.assertEqual(continuous["windows"][0]["end_index_1based"], 671)
        self.assertEqual(continuous["windows"][-1]["end_index_1based"], 709)
        self.assertEqual(reset["windows"][0]["start_index_1based"], 1)
        self.assertEqual(reset["windows"][-1]["end_index_1based"], 88)

    def test_static_alpha_path_mismatch_counter_and_refit_gate(self):
        self.assertEqual(_alpha_t_mismatch_count([0.1] * 709, 0.1), 0)
        self.assertEqual(_alpha_t_mismatch_count([0.1, 0.2], 0.1), 1)
        folds = {"catboost": {"passed": True}, "random_forest": {"passed": True}}
        metrics = {"catboost": {"Test_1": {"unweighted_raw": {"passed": True}, "unweighted_temperature_scaled": {"passed": True}}}, "random_forest": {"Test_1": {"unweighted_raw": {"passed": True}, "unweighted_temperature_scaled": {"passed": True}}}}
        conf = {"catboost": {"LAC:0.1": {"metric_parity": True}}, "random_forest": {"LAC:0.1": {"metric_parity": True}}}
        static = {"catboost": {"Test_1": {"LAC:0.1": {"passed": True}}}, "random_forest": {"Test_1": {"LAC:0.1": {"passed": True}}}}
        self.assertTrue(_refit_parity_gate(folds, metrics, conf, static))
        static["random_forest"]["Test_1"]["LAC:0.1"]["passed"] = False
        self.assertFalse(_refit_parity_gate(folds, metrics, conf, static))

    def test_all_four_prior_json_sha256_values_fail_closed(self):
        self.assertEqual(verify_prior_json_hashes(dict(PRIOR_JSON_SHA256)), PRIOR_JSON_SHA256)
        broken = dict(PRIOR_JSON_SHA256)
        broken["c1_v1_3"] = "0" * 64
        with self.assertRaises(ValueError):
            verify_prior_json_hashes(broken)
        with self.assertRaises(ValueError):
            verify_prior_json_hashes({"v1_2": PRIOR_JSON_SHA256["v1_2"]})

    def test_locked_chronology_and_tie_counters(self):
        records, stamps = [], {}
        for partition, count in (("Train", 985), ("Validation", 377),
                                 ("Test_1", 247), ("Test_2", 374),
                                 ("Partial_2026", 88)):
            for i in range(count):
                key = f"{partition}-{i:04d}"
                records.append({"key": key, "partition": partition, "y": 0})
                if partition == "Test_1":
                    stamp = dt.datetime(2022, 12, 30) - dt.timedelta(days=i)
                elif partition == "Test_2":
                    day = (i // 2) * 2 if i < 8 else 8 + (i - 8)
                    stamp = dt.datetime(2025, 12, 27) - dt.timedelta(days=day)
                elif partition == "Partial_2026":
                    stamp = dt.datetime(2026, 10, 3) - dt.timedelta(days=i)
                elif partition == "Validation":
                    stamp = dt.datetime(2020, 12, 31) - dt.timedelta(days=i)
                else:
                    stamp = dt.datetime(2017, 12, 31) - dt.timedelta(days=i)
                stamps[key] = stamp
        ordered, audit = attach_and_audit_chronology(records, stamps)
        self.assertEqual(len(ordered), 709)
        self.assertEqual(audit["same_timestamp_tie_count"], 4)
        self.assertEqual(audit["records_in_same_timestamp_tie_groups"], 8)
        self.assertEqual(audit["same_timestamp_tie_pair_count"], 4)
        self.assertEqual(audit["raw_original_order_adjacent_comparisons"]["Test_1"]["descending_adjacent_pairs"], 246)
        self.assertEqual(audit["raw_original_order_adjacent_comparisons"]["Test_2"]["descending_adjacent_pairs"], 369)
        self.assertEqual(audit["raw_original_order_adjacent_comparisons"]["Test_2"]["equal_adjacent_timestamps"], 4)
        self.assertEqual(audit["raw_original_order_adjacent_comparisons"]["Partial_2026"]["descending_adjacent_pairs"], 87)

    def test_stream_probabilities_align_by_report_number_not_partition_concat_order(self):
        records = [
            {"key": "P-1", "partition": "Partial_2026"},
            {"key": "T2-1", "partition": "Test_2"},
            {"key": "T1-1", "partition": "Test_1"},
        ]
        partition_probs = {
            "Test_1": [[1.0, 0.0]],
            "Test_2": [[0.0, 1.0]],
            "Partial_2026": [[0.0, 0.0, 1.0]],
        }
        aligned = _align_stream_probabilities(records, partition_probs, ["T1-1", "T2-1", "P-1"])
        self.assertEqual(aligned, [[1.0, 0.0], [0.0, 1.0], [0.0, 0.0, 1.0]])

    def test_v12_raps_tie_order_threshold_crossing_and_epsilon(self):
        probabilities = [0.4, 0.4, 0.2, 0.0, 0.0, 0.0, 0.0, 0.0]
        self.assertEqual(_aps_order(probabilities), list(range(8)))
        self.assertAlmostEqual(_raps_score(probabilities, 1, k_reg=1, lambda_reg=0.01), 0.81)
        self.assertEqual(
            _raps_prediction_set(probabilities, 0.4000000000000005, k_reg=1, lambda_reg=0.01),
            [0],
        )
        self.assertEqual(
            _raps_prediction_set(probabilities, 0.8, k_reg=1, lambda_reg=0.01),
            [0, 1],
        )

    def test_locked_grid_has_exactly_320_configurations(self):
        self.assertEqual(len(MODELS) * 2 * len(ALPHAS) * len(GAMMAS) *
                         (len(CALENDAR_DELAYS) + len(EVENT_DELAYS)), 320)


if __name__ == "__main__":
    unittest.main(verbosity=2)
