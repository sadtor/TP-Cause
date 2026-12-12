import unittest

from tp_cause.layer3_baseline import MODEL_FEATURE_FIELDS
from d5.feature_ablation import (
    ARM_REMOVALS, arm_features, encode_row, ece_equal_width,
    fit_encoder, paired_bootstrap_delta, record_key_hash,
)


class FeatureAblationContractTests(unittest.TestCase):
    def test_exact_arm_definitions(self):
        self.assertEqual(arm_features("A0"), tuple(MODEL_FEATURE_FIELDS))
        self.assertEqual(set(arm_features("A1")), set(MODEL_FEATURE_FIELDS) - {"PIR_RADIUS"})
        self.assertEqual(set(arm_features("A2")), set(MODEL_FEATURE_FIELDS) - {"OFF_WATER_DEPTH"})
        self.assertEqual(set(arm_features("A3")), set(MODEL_FEATURE_FIELDS) - {"WATER_DEPTH"})
        self.assertEqual(
            set(arm_features("A4")),
            set(MODEL_FEATURE_FIELDS) - {"PIR_RADIUS", "OFF_WATER_DEPTH", "WATER_DEPTH"},
        )
        self.assertNotIn("CROSSING", arm_features("A0"))
        self.assertEqual(tuple(ARM_REMOVALS), ("A0", "A1", "A2", "A3", "A4"))

    def test_encoder_uses_only_selected_fields(self):
        rows = []
        for mop, pir in (("10", "100"), ("20", "200")):
            features = {field: "CAT_A" for field in MODEL_FEATURE_FIELDS}
            features.update({
                "MOP_PSIG": mop, "PIR_RADIUS": pir,
                "OFF_WATER_DEPTH": "5", "WATER_DEPTH": "7",
            })
            rows.append({"features": features})
        fields = arm_features("A1")
        state, names, numeric, categorical = fit_encoder(rows, fields)
        self.assertNotIn("PIR_RADIUS", state["numeric"])
        self.assertFalse(any(name.startswith("PIR_RADIUS==") for name in names))
        self.assertEqual(state["numeric"]["MOP_PSIG"]["median"], 15.0)
        vector = encode_row({"features": rows[0]["features"]}, state, names, numeric, categorical)
        self.assertEqual(len(vector), len(names))
        self.assertEqual(len(vector), len(set(names)))

    def test_hash_is_deterministic_and_namespaced(self):
        first = record_key_hash("TEST-REPORT-001")
        self.assertEqual(first, record_key_hash("TEST-REPORT-001"))
        self.assertEqual(len(first), 64)
        self.assertNotEqual(first, "TEST-REPORT-001")

    def test_paired_bootstrap_zero_difference(self):
        result = paired_bootstrap_delta([1.0, 2.0, 3.0], [1.0, 2.0, 3.0],
                                        seed=42, replicates=250)
        self.assertEqual(result["mean_difference_candidate_minus_A0"], 0.0)
        self.assertEqual(result["paired_percentile_bootstrap_95pct_ci"], [0.0, 0.0])
        self.assertEqual(result["n"], 3)

    def test_ece_perfect_confidence_prediction(self):
        probabilities = [[0.9, 0.1, 0, 0, 0, 0, 0, 0],
                         [0.1, 0.9, 0, 0, 0, 0, 0, 0]]
        self.assertAlmostEqual(ece_equal_width([0, 1], probabilities), 0.1)


if __name__ == "__main__":
    unittest.main()
