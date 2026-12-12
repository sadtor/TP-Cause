"""Synthetic-only contract tests for the Phase D1 A0 reconstruction runner."""
import unittest

from d1.a0_reconstruction import (
    _compare_set_metrics, _prediction_sets, _row_conformal_metadata, _set_summary,
    assert_metric_parity, canonical_probability_sha256, record_key_hash,
)


class D1A0ContractTests(unittest.TestCase):
    def test_probability_fingerprint_is_stable_and_class_width_locked(self):
        rows = [[0.125] * 8, [0.2, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.2]]
        first = canonical_probability_sha256(rows)
        second = canonical_probability_sha256(rows)
        self.assertEqual(first, second)
        with self.assertRaises(ValueError):
            canonical_probability_sha256([[0.5, 0.5]])

    def test_probability_fingerprint_rejects_non_normalized_rows(self):
        with self.assertRaises(ValueError):
            canonical_probability_sha256([[0.2] * 8])

    def test_record_key_hash_is_stable_and_does_not_return_source_key(self):
        digest = record_key_hash("20210001")
        self.assertEqual(digest, record_key_hash("20210001"))
        self.assertEqual(len(digest), 64)
        self.assertNotEqual(digest, "20210001")
        with self.assertRaises(ValueError):
            record_key_hash(" ")

    def test_metric_parity_requires_all_primary_and_secondary_metrics(self):
        values = {
            "log_loss": 1.0,
            "multiclass_brier_sum_over_classes": 0.5,
            "macro_f1": 0.3,
            "balanced_accuracy": 0.4,
        }
        deltas = assert_metric_parity(
            values, values, label="synthetic", rel_tol=1e-9, abs_tol=1e-10
        )
        self.assertTrue(all(value == 0 for value in deltas.values()))
        with self.assertRaises(ValueError):
            assert_metric_parity(
                {**values, "log_loss": 1.1}, values,
                label="synthetic", rel_tol=1e-9, abs_tol=1e-10
            )

    def test_raps_and_lac_prediction_sets_are_deterministic(self):
        probabilities = [[0.7, 0.2, 0.1, 0, 0, 0, 0, 0]]
        self.assertEqual(_prediction_sets(probabilities, 0.5, "LAC"), [[0]])
        self.assertEqual(_prediction_sets(probabilities, 0.8, "RAPS"), [[0, 1]])

    def test_row_conformal_metadata_contains_scores_thresholds_and_provenance(self):
        thresholds = {
            "RAPS": {"0.05": 0.81, "0.1": 0.72},
            "LAC": {"0.05": 0.91, "0.1": 0.82},
        }
        probabilities = [0.7, 0.2, 0.1, 0, 0, 0, 0, 0]
        metadata = _row_conformal_metadata(probabilities, 0, thresholds)
        self.assertAlmostEqual(metadata["LAC"]["nonconformity_score"], 0.3)
        self.assertIn("alpha_0.05", metadata["RAPS"]["thresholds"])
        self.assertEqual(metadata["RAPS"]["thresholds"]["alpha_0.10"], 0.72)
        self.assertEqual(
            metadata["RAPS"]["threshold_calibration_partition"],
            "Validation_conformal_181",
        )
        self.assertTrue(all(v["score_role"] == "descriptive_true_label_diagnostic_only"
                            for v in metadata.values()))
        with self.assertRaises(ValueError):
            _row_conformal_metadata(probabilities, 0, {"RAPS": {}, "LAC": {}})

    def test_set_summary_and_parity_include_full_set_rate(self):
        targets = [0, 1, 2, 3]
        sets = [[0], [1, 2], list(range(8)), []]
        observed = _set_summary(targets, sets)
        self.assertEqual(observed["coverage"], 0.75)
        self.assertEqual(observed["full_rate"], 0.25)
        deltas = _compare_set_metrics(
            observed, observed, label="synthetic", rel_tol=1e-9, abs_tol=1e-10
        )
        self.assertTrue(all(value == 0 for value in deltas.values()))
        nested_reference = {
            key: {"refit": observed[key], "v1_2": observed[key], "absolute_delta": 0.0}
            for key in ("coverage", "mean_set_size", "singleton_rate", "empty_rate")
        }
        nested_deltas = _compare_set_metrics(
            observed, nested_reference, label="synthetic nested",
            rel_tol=1e-9, abs_tol=1e-10
        )
        self.assertEqual(set(nested_deltas), {
            "coverage", "mean_set_size", "singleton_rate", "empty_rate"
        })


if __name__ == "__main__":
    unittest.main()
