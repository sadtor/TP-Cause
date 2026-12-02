"""Synthetic unit tests for MC1–MC5 diagnostic primitives; no PHMSA data access."""
import tempfile
import unittest
from pathlib import Path

from tp_cause.gate_policy import MDM_V1_1_STATES
from tp_cause.layer3_diagnostics import (
    _classification, _bootstrap_ci, _conformal_detail, _distribution_drift,
    _ece_reliability, _temperature_ci, _salt_split, _raw_blank_rate,
    EXPECTED_RAW_BLANK_TOTALS, write_revision_diagnostics,
)


class Layer3RevisionDiagnosticTests(unittest.TestCase):
    def setUp(self):
        self.y = [0, 1, 2, 3, 4, 5, 6, 7] * 2
        self.probs = []
        for target in self.y:
            row = [0.02] * 8
            row[target] = 0.86
            self.probs.append(row)

    def test_metrics_include_multiclass_brier_and_per_class_confusion(self):
        result = _classification(self.y, self.probs)
        self.assertEqual(result["accuracy"], 1.0)
        self.assertEqual(result["balanced_accuracy"], 1.0)
        self.assertEqual(result["macro_f1"], 1.0)
        self.assertEqual(len(result["confusion_matrix"]), 8)
        self.assertEqual(result["per_class"]["C08"]["support"], 2)
        self.assertGreaterEqual(result["multiclass_brier_score"], 0.0)

    def test_bootstrap_intervals_are_deterministic_and_complete(self):
        first = _bootstrap_ci(self.y, self.probs, 42)
        second = _bootstrap_ci(self.y, self.probs, 42)
        self.assertEqual(first, second)
        self.assertEqual(set(first), {
            "accuracy", "balanced_accuracy", "macro_f1", "log_loss", "multiclass_brier_score"
        })
        self.assertTrue(all(v["bootstrap_replicates"] == 500 for v in first.values()))

    def test_prevalence_drift_zero_for_identical_distribution(self):
        result = _distribution_drift(self.y, self.y)
        self.assertEqual(result["total_variation_distance"], 0.0)
        self.assertEqual(result["jensen_shannon_divergence_bits"], 0.0)

    def test_reliability_has_ten_bins_and_empty_bins(self):
        result = _ece_reliability(self.y, self.probs, 10)
        self.assertEqual(result["bin_count"], 10)
        self.assertEqual(len(result["bins"]), 10)
        self.assertEqual(sum(x["count"] for x in result["bins"]), len(self.y))

    def test_conformal_detail_reports_class_conditional_and_histogram_0_to_8(self):
        result = _conformal_detail(self.y, self.probs, {0.01: 1.0, 0.05: 1.0, 0.10: 1.0}, "APS")
        self.assertEqual(set(result), {"0.01", "0.05", "0.1"})
        entry = result["0.05"]
        self.assertEqual(set(entry["set_size_histogram_0_to_8"]), {str(i) for i in range(9)})
        self.assertEqual(set(entry["class_conditional_coverage"]), {f"C{i:02d}" for i in range(1, 9)})
        self.assertEqual(entry["marginal_coverage"], 1.0)

    def test_raw_blank_rate_counts_empty_and_whitespace_only_cells(self):
        values = ["", "   ", chr(9), "observed"]
        rate = _raw_blank_rate(values)
        self.assertEqual(rate, 0.75)
        self.assertNotEqual(rate, 0.0)

    def test_mdm_v1_1_missingness_vocabulary_has_five_exclusive_states(self):
        self.assertEqual(len(MDM_V1_1_STATES), 5)
        self.assertIn("GATE_UNKNOWN_PARENT", MDM_V1_1_STATES)

    def test_locked_raw_blank_totals_cover_all_thirteen_ready_fields(self):
        self.assertEqual(len(EXPECTED_RAW_BLANK_TOTALS), 13)
        self.assertEqual(EXPECTED_RAW_BLANK_TOTALS["PIR_RADIUS"], 21)
        self.assertEqual(EXPECTED_RAW_BLANK_TOTALS["OFF_WATER_DEPTH"], 1842)
        self.assertEqual(EXPECTED_RAW_BLANK_TOTALS["WATER_DEPTH"], 2012)
        self.assertEqual(EXPECTED_RAW_BLANK_TOTALS["OFFSHORE_STATE_ABBREVIATION"], 2042)
        self.assertEqual(EXPECTED_RAW_BLANK_TOTALS["OFFSHORE_COUNTY_NAME"], 2044)
        self.assertEqual(sum(v > 0 for v in EXPECTED_RAW_BLANK_TOTALS.values()), 9)

    def test_temperature_bootstrap_reports_expanded_grid_boundary_and_interval(self):
        result = _temperature_ci(self.y, self.probs, 42)
        self.assertEqual(result["bootstrap_replicates"], 500)
        self.assertEqual(result["candidate_grid"][0], 0.10)
        self.assertIn(0.50, result["candidate_grid"])
        self.assertEqual(result["candidate_grid"][-1], 4.0)
        self.assertIn("lower_grid_boundary_hit", result)
        self.assertEqual(len(result["bootstrap_95_ci"]), 2)

    def test_sha256_salt_split_is_deterministic_disjoint_and_complete(self):
        rows = [{"key": f"R-{i:03d}", "y": i % 8} for i in range(377)]
        a, b = _salt_split(rows, "fixed-test-salt")
        a2, b2 = _salt_split(rows, "fixed-test-salt")
        self.assertEqual([x["key"] for x in a], [x["key"] for x in a2])
        self.assertEqual([x["key"] for x in b], [x["key"] for x in b2])
        self.assertFalse({x["key"] for x in a} & {x["key"] for x in b})
        self.assertEqual(len(a) + len(b), len(rows))

    def test_writer_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            layer2 = root / "mdm"
            layer2.mkdir()
            output = root / "out" / "layer3_revision_diagnostics_v1.json"
            write_revision_diagnostics({"status": "first"}, output, layer2_input_dir=layer2)
            original = output.read_bytes()
            with self.assertRaises(Exception):
                write_revision_diagnostics({"status": "second"}, output, layer2_input_dir=layer2)
            self.assertEqual(output.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
