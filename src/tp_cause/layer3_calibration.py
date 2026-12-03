"""Single source of truth for deterministic Layer 3 temperature calibration.

Calibration uses the locked finite 22-value grid and NLL minimization.
Exact/tolerance ties retain the first (lowest) grid value. The module is
independent of model implementations to avoid import cycles.
"""
from __future__ import annotations

import math
from typing import Sequence

from .layer3_baseline import CalibrationError

TEMPERATURE_GRID = (
    0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45,
    0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.25,
    1.50, 1.75, 2.00, 2.50, 3.00, 4.00,
)

def _softmax(logits: Sequence[float]) -> list[float]:
    maximum = max(logits)
    exponentials = [math.exp(max(-700.0, value - maximum)) for value in logits]
    total = sum(exponentials)
    return [value / total for value in exponentials]


def temperature_scale(probabilities: Sequence[float], temperature: float) -> list[float]:
    if not math.isfinite(temperature) or temperature <= 0.0:
        raise CalibrationError("temperature must be finite and strictly positive")
    if not probabilities:
        raise CalibrationError("probability vector is empty")
    logits = [math.log(max(1e-15, value)) / temperature for value in probabilities]
    return _softmax(logits)


def fit_temperature(y: Sequence[int], probabilities: Sequence[Sequence[float]]) -> float:
    """Select T by NLL on the one locked 22-point grid; ties keep the lower T."""
    if not y or len(y) != len(probabilities):
        raise CalibrationError("temperature calibration requires aligned, nonempty inputs")
    if any(not row or any(not math.isfinite(float(v)) or float(v) < 0.0 for v in row)
           for row in probabilities):
        raise CalibrationError("calibration probabilities must be finite and nonnegative")
    if any(target < 0 or target >= len(probabilities[0]) for target in y):
        raise CalibrationError("calibration target is outside the probability vector")
    if any(len(row) != len(probabilities[0]) for row in probabilities):
        raise CalibrationError("calibration probability rows have inconsistent widths")

    best_t = TEMPERATURE_GRID[0]
    best_loss = float("inf")
    for temperature in TEMPERATURE_GRID:
        loss = -sum(
            math.log(max(1e-15, temperature_scale(row, temperature)[target]))
            for target, row in zip(y, probabilities)
        ) / len(y)
        if loss < best_loss - 1e-14:
            best_t, best_loss = temperature, loss
    return best_t
