"""Campaign profit, ROI, and call-budget optimization from propensity deciles."""
from __future__ import annotations

from typing import Any

from .config import BusinessAssumptions


def simulate_budget_curve(
    deciles: list[dict[str, Any]],
    total_contacts: int,
    cost_per_call: float = BusinessAssumptions.cost_per_call,
    revenue_per_subscription: float = BusinessAssumptions.revenue_per_subscription,
) -> dict[str, Any]:
    """Scale holdout decile capture to full campaign volume and compute ROI curve."""
    if not deciles:
        return {"curve": [], "optimal": None, "baseline": None}

    holdout_total = deciles[-1]["cum_contacts"]
    scale = total_contacts / holdout_total if holdout_total else 1.0

    curve: list[dict[str, Any]] = []
    for d in deciles:
        targeted_calls = round(d["cum_contacts"] * scale)
        expected_subs = round(d["cum_subscriptions"] * scale)
        cost = targeted_calls * cost_per_call
        revenue = expected_subs * revenue_per_subscription
        net_profit = revenue - cost
        roi_pct = (net_profit / cost * 100.0) if cost > 0 else 0.0
        curve.append(
            {
                "decile": d["decile"],
                "budget_pct": d["cum_contact_pct"],
                "targeted_calls": targeted_calls,
                "expected_subscriptions": expected_subs,
                "capture_pct": d["cum_capture_pct"],
                "cost": round(cost, 2),
                "revenue": round(revenue, 2),
                "net_profit": round(net_profit, 2),
                "roi_pct": round(roi_pct, 1),
            }
        )

    optimal = max(curve, key=lambda r: r["net_profit"])
    baseline = curve[-1]
    return {
        "assumptions": {
            "cost_per_call": cost_per_call,
            "revenue_per_subscription": revenue_per_subscription,
            "total_contacts": total_contacts,
        },
        "curve": curve,
        "optimal": optimal,
        "baseline": baseline,
        "incremental_profit_vs_all": round(optimal["net_profit"] - baseline["net_profit"], 2),
        "calls_saved_pct": round(100.0 - optimal["budget_pct"], 1),
    }
