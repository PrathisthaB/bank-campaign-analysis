"""Build the designed 10-slide executive PowerPoint review deck with embedded charts."""
from __future__ import annotations

from pathlib import Path
from typing import Any
from pptx.util import Inches, Pt

from .deck_theme import (
    C_BODY,
    C_DARK,
    C_TEAL,
    add_cover_slide,
    add_header,
    add_kpi_card,
    create_deck,
)


def _add_chart_slide(prs, title: str, subtitle: str, img_path: Path, page_num: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, title, subtitle, page_num=page_num)
    if img_path.exists():
        slide.shapes.add_picture(str(img_path), Inches(0.65), Inches(1.32), width=Inches(12.0))


def _add_bullet_panel(slide, left: float, top: float, width: float, height: float, heading: str, items: list[str]) -> None:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    h = tf.paragraphs[0]
    h.text = heading
    h.font.size = Pt(15)
    h.font.bold = True
    h.font.color.rgb = C_TEAL
    h.space_after = Pt(8)

    for line in items:
        p = tf.add_paragraph()
        p.text = f"•  {line}"
        p.font.size = Pt(13)
        p.font.color.rgb = C_BODY
        p.space_after = Pt(10)


def build_executive_deck(payload: dict[str, Any], charts: dict[str, Path], out_path: Path) -> Path:
    """Create reports/campaign_review.pptx with KPI summary, visual charts & roadmap."""
    prs = create_deck()
    meta = payload["meta"]
    mh = payload["confounding"]["mantel_haenszel"]
    champ = payload["modeling"]["metrics"][0]
    roi = payload["roi"]["optimal"]

    # Slide 1: Cover
    add_cover_slide(
        prs,
        "Bank Term-Deposit\nCampaign Analysis",
        "Statistical segmentation, macroeconomic confounding audit, leakage-free propensity modeling, and ROI targeting strategy.",
        f"{meta['clean_rows']:,} unique contacts  ·  {meta['subscriptions']:,} subscriptions  ·  {meta['credit']}",
    )

    # Slide 2: Executive KPIs
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s2, "Executive Summary & Headline Metrics", "Key insights across conversion, confounding control, targeting lift, and economics.", page_num=2)
    add_kpi_card(s2, 0.65, 1.55, 2.85, 1.65, "Unique Contacts", f"{meta['clean_rows']:,}", f"{payload['quality']['duplicates_removed']} exact duplicates removed")
    add_kpi_card(s2, 3.70, 1.55, 2.85, 1.65, "Baseline Conversion", f"{meta['baseline_rate_pct']:.1f}%", f"{meta['subscriptions']:,} subscriptions", accent=True)
    add_kpi_card(s2, 6.75, 1.55, 2.85, 1.65, "Adjusted Channel OR", f"{mh['adjusted_or']:.2f}×", f"Down from {mh['crude_or']:.2f}× crude OR")
    add_kpi_card(s2, 9.80, 1.55, 2.85, 1.65, "Champion Model AUC", f"{champ['test_roc_auc']:.3f}", f"{champ['name']} (no duration)")

    _add_bullet_panel(
        s2, 0.65, 3.65, 11.9, 3.0,
        "Strategic Takeaways",
        [
            f"Previous campaign outcome is the strongest single pre-call signal ({payload['segments']['poutcome']['best']['rate_pct']:.1f}% conversion for prior responders).",
            f"Macroeconomic timing explains {mh['excess_odds_attenuated_pct']:.1f}% of the apparent cellular vs telephone advantage — do not rely on unadjusted averages.",
            f"Targeting the top {roi['budget_pct']:.0f}% of propensity-scored leads peaks projected profit at ${roi['net_profit']:,.0f} ({roi['roi_pct']:.0f}% ROI).",
            "Call duration is strictly excluded from all models to guarantee deployable pre-call scoring performance.",
        ],
    )

    # Slides 3-9: Embedded publication charts
    chart_specs = [
        ("overview", "Segment Conversion Overview", "95% Wilson confidence intervals vs baseline conversion rate.", 3),
        ("confounding", "Macro Confounding Audit: Channel vs Euribor", "Stratifying by interest-rate regime and prior outcome substantially narrows raw gaps.", 4),
        ("monthly", "Monthly Conversion Rate vs Interest Rates", "Peak-converting months coincide with low Euribor rates and smaller outreach volumes.", 5),
        ("attempts", "Diminishing Returns from Repeat Outreach", "Capping repeat attempts saves major calling volume while retaining most conversions.", 6),
        ("heatmap", "Segment Interaction Heatmap", "Joint conversion rates and contact counts across key client segments.", 7),
        ("roc_pr", "Leakage-Free Propensity Model Benchmark", "Stratified holdout ROC and Precision-Recall evaluation without call duration.", 8),
        ("importance", "Top Pre-Call Drivers (Permutation Importance)", "Holdout ROC-AUC drop when each feature is randomly permuted.", 9),
        ("roi", "Targeting Lift & Net Profit Optimization", "Cumulative gains curve and profit sensitivity by outreach budget share.", 10),
    ]
    for key, title, sub, pnum in chart_specs:
        if key in charts:
            _add_chart_slide(prs, title, sub, charts[key], pnum)

    # Slide 11: Next Steps & Experimentation
    s_last = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s_last, "Recommended Next Steps & A/B Roadmap", "Controlled, macro-stratified experiments to validate causal lift before scaling.", page_num=11)
    _add_bullet_panel(
        s_last, 0.65, 1.55, 5.7, 4.9,
        "Immediate Actions",
        [
            "Deploy leakage-free propensity scoring before campaign dialing lists are assigned.",
            "Prioritize prior campaign responders and low-fatigue leads in Wave 1.",
            "Pilot a 3-attempt contact cap and track marginal yield per additional call.",
            "Embed interactive dashboard on GitHub Pages for live stakeholder scenario planning.",
        ],
    )
    _add_bullet_panel(
        s_last, 6.85, 1.55, 5.7, 4.9,
        "Power-Calculated Experiments",
        [
            f"{sc['name']}: {sc['total_sample_size']:,} total contacts (~{sc['estimated_weeks']} wks) for +{sc['mde_pp']:.1f} pp MDE at {int(sc['power']*100)}% power."
            for sc in payload["experiments"]
        ]
        + ["Block randomize by Euribor regime, prior outcome, and age group; monitor opt-out guardrails."],
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(out_path)
    return out_path
