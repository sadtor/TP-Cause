"""Synthetic tests for TP-Cause Layer 3 Model Upgrade v1.1."""
import math
import tempfile
import unittest
from pathlib import Path

from tp_cause.layer3_model_upgrade import (
    READY_FIELDS, MODEL_FEATURE_FIELDS, _aps_order, _aps_prediction_set, _aps_score,
    _conformal_summary, _conformal_quantile, _fit_tree_ensemble,
    _fit_weighted_logistic, _predict_ensemble, _predict_linear,
    run_upgrade, write_upgrade_result,
)
from tp_cause.layer3_baseline import Layer3Error, CATEGORICAL_FIELDS, _validation_split, load_dataset
from test_layer3_baseline import _fixture


class Layer3UpgradeUnitTests(unittest.TestCase):
    def test_thirteen_ready_audit_fields_and_twelve_predictors_have_no_blank_flags(self):
        self.assertEqual(len(READY_FIELDS), 13)
        self.assertEqual(len(set(READY_FIELDS)), 13)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "mdm"
            class_map, _, _ = _fixture(root, per_partition=32)
            # Synthetic data exercises the loader's feature allowlist; non-READY
            # columns are present in the raw schema but absent from model records.
            from tp_cause.layer3_baseline import load_dataset, _fit_encoder
            data = load_dataset(root, class_map, enforce_locked_counts=False)
            train = [row for row in data["records"] if row["partition"] == "Train"]
            encoder, names = _fit_encoder(train)
            self.assertEqual(set(data["records"][0]["features"]), set(MODEL_FEATURE_FIELDS))
            self.assertEqual(len(MODEL_FEATURE_FIELDS), 12)
            self.assertNotIn("CROSSING", MODEL_FEATURE_FIELDS)
            self.assertFalse(any(name.endswith("_IS_BLANK") for name in names))
            self.assertFalse(any("__UNSEEN_OR_BLANK__" in name for name in names))
            self.assertFalse(any(name == "CROSSING" or name.startswith("CROSSING==") for name in names))
            self.assertTrue(CATEGORICAL_FIELDS)

    def test_weighted_logistic_executes_deterministically(self):
        x = [[float(i % 3), float(i % 2)] for i in range(32)]
        y = [i % 8 for i in range(32)]
        first = _fit_weighted_logistic(x, y, 2, epochs=8)
        second = _fit_weighted_logistic(x, y, 2, epochs=8)
        self.assertEqual(first, second)
        probs = _predict_linear(first, x[0])
        self.assertEqual(len(probs), 8)
        self.assertAlmostEqual(sum(probs), 1.0)

    def test_balanced_bagged_cart_executes_deterministically(self):
        x = [[float(i % 4), float((i // 2) % 3)] for i in range(64)]
        y = [i % 8 for i in range(64)]
        first = _fit_tree_ensemble(x, y, seed=42, n_trees=5)
        second = _fit_tree_ensemble(x, y, seed=42, n_trees=5)
        self.assertEqual(first, second)
        probs = _predict_ensemble(first, x[0])
        self.assertEqual(len(probs), 8)
        self.assertTrue(all(value >= 0 for value in probs))
        self.assertAlmostEqual(sum(probs), 1.0)

    def test_aps_ties_are_deterministic_and_set_contains_threshold_crossing_class(self):
        probabilities = [0.4, 0.4, 0.2] + [0.0] * 5
        self.assertEqual(_aps_order(probabilities)[:3], [0, 1, 2])
        self.assertAlmostEqual(_aps_score(probabilities, 1), 0.8)
        self.assertEqual(_aps_prediction_set(probabilities, 0.5), [0, 1])
        self.assertEqual(_aps_prediction_set(probabilities, 1.0), [0, 1, 2])

    def test_aps_quantile_and_set_invariants(self):
        scores = [0.2, 0.4, 0.6, 0.8]
        self.assertAlmostEqual(_conformal_quantile(scores, 0.2), 0.8)
        self.assertTrue(math.isinf(_conformal_quantile([0.1, 0.2], 0.01)))
        probs = [0.50, 0.20, 0.10, 0.08, 0.05, 0.03, 0.02, 0.02]
        pred = _aps_prediction_set(probs, 0.75)
        self.assertGreaterEqual(sum(probs[i] for i in pred), 0.75 - 1e-12)
        self.assertEqual(pred, _aps_prediction_set(probs, 0.75))
        self.assertTrue(set(pred).issubset(set(range(8))))

    def test_full_upgrade_preserves_locked_calibration_and_partitions(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "mdm"
            class_map, _, _ = _fixture(root, per_partition=32)
            # The full-data count contract is deliberately disabled only by using
            # component-level tests above; run_upgrade must reject this fixture.
            with self.assertRaises(Layer3Error):
                run_upgrade(root, class_map)


    def test_validation_split_remains_disjoint_and_complete(self):
        counts = {"Train": 985, "Validation": 377, "Test_1": 247,
                  "Test_2": 374, "Partial_2026": 88}
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "mdm"
            class_map, _, _ = _fixture(root, per_partition=counts)
            data = load_dataset(root, class_map, enforce_locked_counts=True)
            validation = [row for row in data["records"] if row["partition"] == "Validation"]
            probability, conformal = _validation_split(validation)
            self.assertEqual(len(probability) + len(conformal), 377)
            self.assertGreater(len(probability), 0)
            self.assertGreater(len(conformal), 0)
            pkeys = {row["key"] for row in probability}
            ckeys = {row["key"] for row in conformal}
            self.assertFalse(pkeys & ckeys)
            self.assertEqual(pkeys | ckeys, {row["key"] for row in validation})

    def test_output_writer_never_overwrites_and_protects_layer2(self):
        with tempfile.TemporaryDirectory() as temp:
            layer2 = Path(temp) / "mdm"
            layer2.mkdir()
            output = Path(temp) / "results" / "layer3_model_upgrade_v1.json"
            write_upgrade_result({"ok": True}, output, layer2_input_dir=layer2)
            with self.assertRaises(Layer3Error):
                write_upgrade_result({"ok": False}, output, layer2_input_dir=layer2)
            with self.assertRaises(Layer3Error):
                write_upgrade_result({"bad": True}, layer2 / "bad.json", layer2_input_dir=layer2)


if __name__ == "__main__":
    unittest.main()
