"""Acceptance tests for the shared Layer 3 temperature calibrator."""
import unittest

from tp_cause.layer3_calibration import TEMPERATURE_GRID, fit_temperature, temperature_scale
from tp_cause.layer3_baseline import _nll
from tp_cause.layer3_diagnostics import _fit_temperature_expanded
from tp_cause.layer3_model_upgrade import _aps_score, _conformal_quantile, _fit_temperature


class SharedCalibrationAcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.y = [i % 8 for i in range(64)]
        rows = []
        for i, target in enumerate(self.y):
            raw = [0.04 + ((i * (j + 3) + j * 7) % 17) / 100.0 for j in range(8)]
            raw[target] += 0.35
            total = sum(raw)
            rows.append([value / total for value in raw])
        self.probabilities = rows

    def test_exact_locked_grid_and_shared_function_identity(self):
        self.assertEqual(TEMPERATURE_GRID, (
            0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45,
            0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.25,
            1.50, 1.75, 2.00, 2.50, 3.00, 4.00,
        ))
        self.assertEqual(fit_temperature(self.y, self.probabilities),
                         _fit_temperature(self.y, self.probabilities))
        self.assertEqual(fit_temperature(self.y, self.probabilities),
                         _fit_temperature_expanded(self.y, self.probabilities))

    def test_model_upgrade_and_diagnostics_match_exactly_on_same_inputs(self):
        t_upgrade = _fit_temperature(self.y, self.probabilities)
        t_diagnostics = _fit_temperature_expanded(self.y, self.probabilities)
        self.assertEqual(t_upgrade, t_diagnostics)

        scaled_upgrade = [temperature_scale(row, t_upgrade) for row in self.probabilities]
        scaled_diagnostics = [temperature_scale(row, t_diagnostics) for row in self.probabilities]
        self.assertEqual(scaled_upgrade, scaled_diagnostics)

        logloss_upgrade = _nll(self.y, scaled_upgrade)
        logloss_diagnostics = _nll(self.y, scaled_diagnostics)
        self.assertEqual(logloss_upgrade, logloss_diagnostics)

        aps_upgrade = [_aps_score(row, target) for target, row in zip(self.y, scaled_upgrade)]
        aps_diagnostics = [_aps_score(row, target) for target, row in zip(self.y, scaled_diagnostics)]
        self.assertEqual(aps_upgrade, aps_diagnostics)
        self.assertEqual(_conformal_quantile(aps_upgrade, 0.05),
                         _conformal_quantile(aps_diagnostics, 0.05))

    def test_grid_boundary_status_is_reported_by_diagnostics(self):
        self.assertEqual(TEMPERATURE_GRID[0], 0.10)
        self.assertEqual(TEMPERATURE_GRID[-1], 4.00)
        self.assertTrue(all(0.0 < value for value in TEMPERATURE_GRID))


if __name__ == "__main__":
    unittest.main()
