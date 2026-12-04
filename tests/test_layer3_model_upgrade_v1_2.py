"""Synthetic tests for Layer 3 Model Upgrade v1.2."""
import unittest

from tp_cause.layer3_model_upgrade_v1_2 import (
    MODEL_CONFIGS, NEW_MODEL_NAMES, _class_weight_vector, _folds,
    _fit_new_estimator, _mondrian_status, _normalize_probability_row,
    _prior_correct, _raps_prediction_set, _raps_score,
    _predict_new_estimator,
)


class Layer3UpgradeV12Tests(unittest.TestCase):
    def test_expanding_window_schedule_has_exact_membership_and_chronology(self):
        year_counts = {
            2010: 116, 2011: 128, 2012: 116, 2013: 112,
            2014: 142, 2015: 149, 2016: 96, 2017: 126,
        }
        records = []
        serial = 0
        for year, count in year_counts.items():
            for i in range(count):
                records.append({
                    "key": f"R{serial:05d}", "year": year,
                    "partition": "Train", "y": i % 8,
                })
                serial += 1
        folds = _folds(records)
        self.assertEqual(
            [(f["oof_year"], f["train_n"], f["oof_n"]) for f in folds],
            [(2014, 472, 142), (2015, 614, 149), (2016, 763, 96), (2017, 859, 126)],
        )
        self.assertEqual(sum(f["oof_n"] for f in folds), 513)
        for fold in folds:
            self.assertTrue(all(r["year"] < fold["oof_year"] for r in fold["fit_rows"]))
            self.assertTrue(all(r["year"] == fold["oof_year"] for r in fold["oof_rows"]))
            self.assertEqual({r["y"] for r in fold["fit_rows"]}, set(range(8)))

    def test_fold_weights_are_inverse_frequency_and_eight_class(self):
        y = [0] * 4 + [1] * 2 + [2] * 2 + [3] * 2 + [4, 5, 6, 7]
        weights = _class_weight_vector(y)
        self.assertEqual(len(weights), 8)
        self.assertAlmostEqual(weights[0], len(y) / (8 * 4))
        self.assertAlmostEqual(weights[7], len(y) / (8 * 1))

    def test_prior_correction_uses_inverse_class_weights(self):
        p = [0.5, 0.5] + [0.0] * 6
        w = [2.0, 1.0] + [1.0] * 6
        corrected = _prior_correct(p, w)
        self.assertAlmostEqual(corrected[0], 1.0 / 3.0)
        self.assertAlmostEqual(corrected[1], 2.0 / 3.0)
        self.assertAlmostEqual(sum(corrected), 1.0)

    def test_raps_score_and_prediction_set_are_deterministic(self):
        p = [0.4, 0.4, 0.2] + [0.0] * 5
        self.assertAlmostEqual(_raps_score(p, 1, k_reg=1, lambda_reg=0.01), 0.81)
        self.assertEqual(_raps_prediction_set(p, 0.80), [0, 1])
        self.assertEqual(_raps_prediction_set(p, 1.0), [0, 1, 2])
        self.assertEqual(_raps_prediction_set(p, float("inf")), list(range(8)))

    def test_mondrian_support_statuses_follow_locked_policy(self):
        self.assertEqual(_mondrian_status(4, 0.10)["status"], "UNAVAILABLE — INSUFFICIENT CALIBRATION SUPPORT")
        self.assertEqual(_mondrian_status(18, 0.05)["status"], "UNAVAILABLE — INSUFFICIENT CALIBRATION SUPPORT")
        self.assertEqual(_mondrian_status(18, 0.10)["status"], "LOW_SUPPORT_WARNING")
        self.assertEqual(_mondrian_status(58, 0.10)["status"], "AVAILABLE")
        self.assertEqual(_mondrian_status(58, 0.05)["status"], "LOW_SUPPORT_WARNING")
        self.assertEqual(_mondrian_status(58, 0.01)["status"], "UNAVAILABLE — INSUFFICIENT CALIBRATION SUPPORT")

    def test_probability_normalization_rejects_bad_rows(self):
        normalized = _normalize_probability_row([2.0, 2.0] + [0.0] * 6)
        self.assertAlmostEqual(sum(normalized), 1.0)
        with self.assertRaises(ValueError):
            _normalize_probability_row([0.0] * 8)

    def test_four_new_model_families_fit_and_return_fixed_eight_class_probabilities(self):
        x = [[float(i % 5), float((i // 2) % 7), float(i % 3)] for i in range(64)]
        y = [i % 8 for i in range(64)]
        sample_weights = [1.0 + (i % 3) * 0.1 for i in range(64)]
        overrides = {
            "random_forest": {"n_estimators": 8, "min_samples_leaf": 1},
            "xgboost": {"n_estimators": 8, "max_depth": 2},
            "lightgbm": {"n_estimators": 8, "num_leaves": 7, "min_child_samples": 2},
            "catboost": {"iterations": 8, "depth": 3},
        }
        self.assertEqual(set(NEW_MODEL_NAMES), set(MODEL_CONFIGS))
        for name in NEW_MODEL_NAMES:
            with self.subTest(model=name):
                estimator = _fit_new_estimator(
                    name, x, y, sample_weights, test_overrides=overrides[name]
                )
                probabilities = _predict_new_estimator(estimator, x[:4])
                self.assertEqual(len(probabilities), 4)
                for row in probabilities:
                    self.assertEqual(len(row), 8)
                    self.assertAlmostEqual(sum(row), 1.0, places=6)
                    self.assertTrue(all(value >= 0.0 for value in row))


if __name__ == "__main__":
    unittest.main()
