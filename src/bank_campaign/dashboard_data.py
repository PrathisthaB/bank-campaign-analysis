"""Build structured JSON analytics payload for the interactive web dashboard."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .config import DATA_CREDIT, LOW_SAMPLE_THRESHOLD


def write_analytics_json(payload: dict[str, Any], out_path: Path) -> Path:
    """Serialize analysis results into docs/data/analytics.json."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    enriched = {
        "meta": {
            "title": "Bank Campaign Analysis",
            "credit": DATA_CREDIT,
            "low_sample_threshold": LOW_SAMPLE_THRESHOLD,
            "disclaimer": "Observational associations do not prove causation; validate recommendations via stratified A/B testing.",
            **payload.get("meta", {}),
        },
        **{k: v for k, v in payload.items() if k != "meta"},
    }
    out_path.write_text(json.dumps(enriched, indent=2), encoding="utf-8")
    return out_path
