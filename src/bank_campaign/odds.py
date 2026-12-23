"""Odds ratio and confidence interval helpers for binary conversion outcomes."""
from __future__ import annotations

import math


def odds_ratio_ci(
    a: int, b: int, c: int, d: int, z: float = 1.959963984540054
) -> dict[str, float]:
    """Compute odds ratio and Wald 95% CI for a 2x2 table [[a, b], [c, d]].

    Uses Haldane-Anscombe 0.5 correction if any cell is zero.
    """
    aa, bb, cc, dd = float(a), float(b), float(c), float(d)
    if 0 in (a, b, c, d):
        aa += 0.5
        bb += 0.5
        cc += 0.5
        dd += 0.5
    odds_ratio = (aa * dd) / (bb * cc)
    se_log = math.sqrt(1.0 / aa + 1.0 / bb + 1.0 / cc + 1.0 / dd)
    log_or = math.log(odds_ratio)
    return {
        "odds_ratio": float(odds_ratio),
        "ci_low": float(math.exp(log_or - z * se_log)),
        "ci_high": float(math.exp(log_or + z * se_log)),
    }


def segment_odds_ratios(rows: list[dict]) -> list[dict]:
    """Attach odds ratio relative to the largest-volume segment in a list."""
    if not rows:
        return []
    ref = max(rows, key=lambda r: r["count"])
    ref_yes = int(ref["subscriptions"])
    ref_no = int(ref["count"] - ref_yes)
    enriched: list[dict] = []
    for row in rows:
        seg_yes = int(row["subscriptions"])
        seg_no = int(row["count"] - seg_yes)
        or_info = odds_ratio_ci(seg_yes, seg_no, ref_yes, ref_no)
        enriched.append(
            {
                **row,
                "reference_label": ref["label"],
                "odds_ratio": round(or_info["odds_ratio"], 2),
                "or_ci_low": round(or_info["ci_low"], 2),
                "or_ci_high": round(or_info["ci_high"], 2),
            }
        )
    return enriched
