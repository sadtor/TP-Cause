"""Synthetic tests for the authorized C1 nested selection and ECE contract."""
import unittest

from tp_cause.layer3_c1_nested_selection import (
    _ece, _fit_nested_temperature_for_year, _fit_temperature_record, _rank_candidates,
)


class Layer3C1NestedSelectionTests(unittest.TestCase):
    def test_outer_year_labels_do_not_change_inner_temperature(self):
        membership = []
        probabilities = []
        for year, count in ((2014, 142), (2015, 149)):
            for i in range(count):
                target = i % 8
                membership.append({"IYEAR": year, "CAUSE_INDEX": target})
                row = [0.01] * 8
                row[target] = 0.93
                probabilities.append(row)
        first, inner_a, outer_a = _fit_nested_temperature_for_year(2015, membership, probabilities)
        changed = [dict(row) for row in membership]
        for row in changed:
            if row["IYEAR"] == 2015:
                row["CAUSE_INDEX"] = (row["CAUSE_INDEX"] + 3) % 8
        second, inner_b, outer_b = _fit_nested_temperature_for_year(2015, changed, probabilities)
        self.assertEqual(inner_a, inner_b)
        self.assertEqual(outer_a, outer_b)
        self.assertEqual(first["temperature"], second["temperature"])
        self.assertEqual(first["n"], 142)
        self.assertFalse(first["upper_grid_boundary_hit"] and first["lower_grid_boundary_hit"])

    def test_nested_temperature_uses_only_strictly_earlier_inner_years(self):
        membership = []
        probabilities = []
        for year, count in ((2014, 142), (2015, 149)):
            for i in range(count):
                target = i % 8
                membership.append({"IYEAR": year, "CAUSE_INDEX": target})
                row = [0.01] * 8
                row[target] = 0.93
                probabilities.append(row)
        info, inner, outer = _fit_nested_temperature_for_year(2015, membership, probabilities)
        self.assertEqual(len(inner), 142)
        self.assertEqual(len(outer), 149)
        self.assertTrue(all(membership[i]["IYEAR"] < 2015 for i in inner))
        self.assertEqual(info["inner_oof_n"] if "inner_oof_n" in info else info["n"], 142)

    def test_tie_breaking_uses_macro_f1_then_balanced_accuracy_then_brier(self):
        metrics = {
            "multinomial_logistic": {
                "log_loss": 1.000, "macro_f1": 0.30, "balanced_accuracy": 0.35,
                "multiclass_brier_sum_over_classes": 0.80,
            },
            "random_forest": {
                "log_loss": 1.004, "macro_f1": 0.40, "balanced_accuracy": 0.36,
                "multiclass_brier_sum_over_classes": 0.90,
            },
            "xgboost": {
                "log_loss": 1.010, "macro_f1": 0.99, "balanced_accuracy": 0.99,
                "multiclass_brier_sum_over_classes": 0.01,
            },
            "lightgbm": {
                "log_loss": 1.030, "macro_f1": 0.20, "balanced_accuracy": 0.20,
                "multiclass_brier_sum_over_classes": 1.10,
            },
            "catboost": {
                "log_loss": 1.050, "macro_f1": 0.10, "balanced_accuracy": 0.10,
                "multiclass_brier_sum_over_classes": 1.20,
            },
        }
        ranking = _rank_candidates(metrics)
        self.assertEqual(ranking[0]["model"], "random_forest")
        self.assertEqual(ranking[1]["model"], "multinomial_logistic")
        self.assertEqual(ranking[2]["model"], "xgboost")
        self.assertTrue(ranking[0]["tie_break_applied"])
        self.assertFalse(ranking[2]["tie_break_applied"])

    def test_tie_breaking_reaches_alphabetical_final_layer(self):
        metrics = {
            name: {
                "log_loss": 1.0, "macro_f1": 0.2, "balanced_accuracy": 0.3,
                "multiclass_brier_sum_over_classes": 0.8,
            }
            for name in (
                "multinomial_logistic", "random_forest", "xgboost", "lightgbm", "catboost"
            )
        }
        ranking = _rank_candidates(metrics)
        self.assertEqual(
            [row["display_name"] for row in ranking],
            ["CatBoost", "LightGBM", "Multinomial Logistic", "Random Forest", "XGBoost"],
        )

    def test_ten_bin_ece_and_bin_summaries(self):
        y = [0] * 5 + [1] * 5
        probabilities = []
        for i in range(5):
            probabilities.append([0.85, 0.15] + [0.0] * 6)
        for i in range(5):
            probabilities.append([0.05, 0.95] + [0.0] * 6)
        # Four of five predictions in bin 8 are correct; all five in bin 9 are correct.
        y[4] = 1
        result = _ece(y, probabilities)
        self.assertEqual(result["bin_count"], 10)
        self.assertEqual(result["n"], 10)
        self.assertEqual(result["bins"][8]["count"], 5)
        self.assertEqual(result["bins"][9]["count"], 5)
        self.assertAlmostEqual(result["bins"][8]["accuracy"], 0.8)
        self.assertAlmostEqual(result["bins"][8]["mean_confidence"], 0.85)
        self.assertAlmostEqual(result["bins"][9]["accuracy"], 1.0)
        self.assertAlmostEqual(result["bins"][9]["mean_confidence"], 0.95)
        self.assertAlmostEqual(result["ece"], 0.05)

    def test_temperature_boundary_flags_are_explicit(self):
        correct_y = list(range(8))
        correct_p = []
        wrong_p = []
        for target in range(8):
            row = [0.001] * 8
            row[target] = 0.993
            correct_p.append(row)
            wrong = [0.001] * 8
            wrong[(target + 1) % 8] = 0.993
            wrong_p.append(wrong)
        lower = _fit_temperature_record(correct_y, correct_p)
        upper = _fit_temperature_record(correct_y, wrong_p)
        self.assertTrue(lower["lower_grid_boundary_hit"])
        self.assertFalse(lower["upper_grid_boundary_hit"])
        self.assertFalse(upper["lower_grid_boundary_hit"])
        self.assertTrue(upper["upper_grid_boundary_hit"])


if __name__ == "__main__":
    unittest.main()
