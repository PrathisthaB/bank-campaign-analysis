"""Confidence interval and lift calculation helpers."""
from __future__ import annotations

import math


def wilson_ci(successes: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """Return the Wilson score (lower, upper) confidence interval for a binomial proportion."""
    if n <= 0:
        return (0.0, 0.0)
    p = max(0.0, min(1.0, successes / n))
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    margin = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n)) / denom
    return (max(0.0, center - margin), min(1.0, center + margin))


def compute_lift(segment_rate: float, baseline_rate: float) -> float:
    """Return multiplicative lift of a segment conversion rate over baseline."""
    if baseline_rate <= 0:
        return 0.0
    return segment_rate / baseline_rate


def percentage_point_delta(segment_rate: float, baseline_rate: float) -> float:
    """Return absolute difference in percentage points."""
    return (segment_rate - baseline_rate) * 100.0
