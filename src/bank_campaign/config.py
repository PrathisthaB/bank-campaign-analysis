"""Central configuration, domain constants, and editorial palette."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

DATA_CREDIT = (
    "UCI Bank Marketing Dataset (S. Moro, P. Cortez & P. Rita, 2014), CC BY 4.0"
)
LEAKAGE_COLUMNS = ("duration",)
SENTINEL_PDAYS = 999
LOW_SAMPLE_THRESHOLD = 600
RANDOM_STATE = 42

MACRO_COLUMNS = (
    "emp.var.rate",
    "cons.price.idx",
    "cons.conf.idx",
    "euribor3m",
    "nr.employed",
)

NATURAL_ORDERS: dict[str, list[str]] = {
    "contact": ["cellular", "telephone"],
    "poutcome": ["success", "failure", "nonexistent"],
    "contact_attempts": ["1", "2", "3", "4-5", "6+"],
    "age_group": ["Under 30", "30-44", "45-59", "60+"],
    "month": ["mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"],
    "day_of_week": ["mon", "tue", "wed", "thu", "fri"],
    "education": [
        "illiterate",
        "basic.4y",
        "basic.6y",
        "basic.9y",
        "high.school",
        "professional.course",
        "university.degree",
        "unknown",
    ],
    "macro_regime": [
        "Low rate (<1.5%)",
        "Moderate (1.5-3.5%)",
        "High rate (3.5-4.8%)",
        "Peak rate (4.8%+)",
    ],
    "prev_contacted": ["Previously contacted", "Never contacted"],
}

SEGMENT_SPECS: list[tuple[str, str]] = [
    ("contact", "Contact channel"),
    ("poutcome", "Previous campaign outcome"),
    ("contact_attempts", "Contact attempts"),
    ("age_group", "Age group"),
    ("job", "Job"),
    ("month", "Month"),
    ("day_of_week", "Day of week"),
    ("education", "Education"),
    ("marital", "Marital status"),
    ("housing", "Housing loan"),
    ("loan", "Personal loan"),
    ("default", "Credit default"),
    ("macro_regime", "Euribor macro regime"),
    ("prev_contacted", "Prior contact history"),
]

CROSSTAB_SPECS: list[dict[str, str]] = [
    {
        "id": "contact_x_poutcome",
        "title": "Contact Channel x Previous Outcome",
        "row": "contact",
        "col": "poutcome",
        "insight": "Among prior campaign responders ('success'), cellular (65.2%) and telephone (64.1%) perform almost identically.",
    },
    {
        "id": "contact_x_macro",
        "title": "Contact Channel x Euribor Regime",
        "row": "macro_regime",
        "col": "contact",
        "insight": "Controlling for interest-rate regime narrows the apparent cellular vs telephone gap dramatically.",
    },
    {
        "id": "job_x_age",
        "title": "Job x Age Group",
        "row": "job",
        "col": "age_group",
        "insight": "Students under 30 and retired 60+ segments consistently outperform working-age mid-career cohorts.",
    },
    {
        "id": "attempts_x_contact",
        "title": "Contact Attempts x Channel",
        "row": "contact_attempts",
        "col": "contact",
        "insight": "Diminishing returns intensify past 3 calls regardless of channel.",
    },
]

PALETTE = {
    "primary": "#0f766e",
    "primary_light": "#14b8a6",
    "primary_soft": "#ccfbf1",
    "slate_900": "#0f172a",
    "slate_700": "#334155",
    "slate_500": "#64748b",
    "slate_200": "#e2e8f0",
    "slate_100": "#f1f5f9",
    "surface": "#ffffff",
    "bg": "#f8fafc",
    "amber": "#d97706",
    "coral": "#e11d48",
    "indigo": "#4f46e5",
    "sky": "#0284c7",
}


@dataclass(frozen=True)
class BusinessAssumptions:
    """Default unit-economics assumptions for campaign ROI simulation."""

    cost_per_call: float = 2.50
    revenue_per_subscription: float = 120.00
    budget_fraction: float = 0.30
    daily_capacity: int = 250


@dataclass(frozen=True)
class ProjectPaths:
    """Resolved output and input paths relative to repository root."""

    root: Path

    @property
    def data_csv(self) -> Path:
        return self.root / "data" / "bank.csv"

    @property
    def docs_dir(self) -> Path:
        return self.root / "docs"

    @property
    def docs_data_json(self) -> Path:
        return self.docs_dir / "data" / "analytics.json"

    @property
    def docs_index(self) -> Path:
        return self.docs_dir / "index.html"

    @property
    def charts_dir(self) -> Path:
        return self.root / "assets" / "charts"

    @property
    def reports_dir(self) -> Path:
        return self.root / "reports"

    @property
    def findings_md(self) -> Path:
        return self.reports_dir / "findings.md"

    @property
    def campaign_plan_md(self) -> Path:
        return self.reports_dir / "campaign_plan.md"

    @property
    def deck_pptx(self) -> Path:
        return self.reports_dir / "campaign_review.pptx"
