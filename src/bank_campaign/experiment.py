"""Statistical power and sample-size planning for controlled A/B campaign tests."""
from __future__ import annotations

import math
from typing import Any
from scipy import stats


def sample_size_two_proportions(
    baseline_rate: float,
    mde_pp: float,
    alpha: float = 0.05,
    power: float = 0.80,
    daily_capacity: int = 250,
) -> dict[str, Any]:
    """Calculate required contacts per arm for a two-sided A/B conversion test."""
    p1 = max(0.001, min(0.999, baseline_rate))
    p2 = max(0.001, min(0.999, p1 + mde_pp / 100.0))
    if abs(p2 - p1) < 1e-6:
        raise ValueError("Minimum detectable effect must be non-zero.")

    z_alpha = float(stats.norm.ppf(1.0 - alpha / 2.0))
    z_beta = float(stats.norm.ppf(power))
    p_bar = (p1 + p2) / 2.0

    term1 = z_alpha * math.sqrt(2.0 * p_bar * (1.0 - p_bar))
    term2 = z_beta * math.sqrt(p1 * (1.0 - p1) + p2 * (1.0 - p2))
    n_per_arm = math.ceil(((term1 + term2) / (p2 - p1)) ** 2)
    total_n = n_per_arm * 2
    est_days = math.ceil(total_n / max(1, daily_capacity))

    return {
        "baseline_rate_pct": round(p1 * 100, 2),
        "target_rate_pct": round(p2 * 100, 2),
        "mde_pp": round(mde_pp, 2),
        "alpha": alpha,
        "power": power,
        "n_per_arm": n_per_arm,
        "total_sample_size": total_n,
        "daily_capacity": daily_capacity,
        "estimated_days": est_days,
        "estimated_weeks": round(est_days / 5.0, 1),  # 5 calling days/week
    }


def build_experiment_scenarios(baseline_rate: float) -> list[dict[str, Any]]:
    """Build preset A/B test sizing scenarios covering small, medium, and large lifts."""
    return [
        {
            "name": "Channel A/B (Cellular vs Telephone, stratified by Euribor)",
            **sample_size_two_proportions(baseline_rate, mde_pp=2.0, alpha=0.05, power=0.80, daily_capacity=300),
        },
        {
            "name": "Call-Cap Test (Cap 3 attempts vs uncapped)",
            **sample_size_two_proportions(baseline_rate, mde_pp=1.5, alpha=0.05, power=0.80, daily_capacity=300),
        },
        {
            "name": "Model-Scored vs Random Prioritization (top-30% holdout)",
            **sample_size_two_proportions(baseline_rate, mde_pp=3.0, alpha=0.05, power=0.90, daily_capacity=250),
        },
    ]
