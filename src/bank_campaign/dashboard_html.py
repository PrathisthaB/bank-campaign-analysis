"""Generate the semantic HTML shell for the GitHub Pages analytics dashboard."""
from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any


def build_dashboard_html(payload: dict[str, Any], out_path: Path) -> Path:
    """Render docs/index.html embedding safe JSON data for offline & GitHub Pages use."""
    meta = payload["meta"]
    title = html.escape(meta.get("title", "Bank Campaign Analysis"))
    credit = html.escape(meta.get("credit", ""))
    subtitle = html.escape(
        f"{meta.get('clean_rows', 0):,} unique contacts · "
        f"{meta.get('subscriptions', 0):,} subscriptions · "
        f"{meta.get('baseline_rate_pct', 0):.1f}% baseline conversion"
    )
    # Safely embed JSON so closing script tags can never break HTML
    safe_json = json.dumps(payload, separators=(",", ":")).replace("</", "<\\/")

    markup = f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} — Executive Analytics Dashboard</title>
  <meta name="description" content="Interactive bank term-deposit campaign analytics: Wilson CIs, macro confounding audit, leakage-free propensity modeling, ROI simulator, and A/B test power calculator.">
  <link rel="stylesheet" href="assets/tokens.css">
  <link rel="stylesheet" href="assets/layout.css">
  <link rel="stylesheet" href="assets/charts.css">
  <link rel="stylesheet" href="assets/interactive.css">
</head>
<body>
  <header class="site-header">
    <div class="container">
      <div class="header-inner">
        <div class="brand">
          <div class="brand-mark" aria-hidden="true">BC</div>
          <div>
            <h1>{title}</h1>
            <p class="brand-sub">{subtitle}</p>
          </div>
        </div>
        <div class="header-actions">
          <span class="badge teal">Leakage-Free · Duration Excluded</span>
          <button id="themeToggle" class="icon-btn" type="button" aria-label="Toggle color theme">Dark mode</button>
        </div>
      </div>
      <nav class="tabs" role="tablist" aria-label="Analytics sections">
        <button class="tab-btn active" role="tab" data-tab="overview">Executive Overview</button>
        <button class="tab-btn" role="tab" data-tab="segments">Segment Explorer</button>
        <button class="tab-btn" role="tab" data-tab="confounding">Confounding Lab</button>
        <button class="tab-btn" role="tab" data-tab="modeling">Propensity Model</button>
        <button class="tab-btn" role="tab" data-tab="roi">ROI Simulator</button>
        <button class="tab-btn" role="tab" data-tab="experiment">A/B Test Planner</button>
        <button class="tab-btn" role="tab" data-tab="quality">Data Audit</button>
      </nav>
    </div>
  </header>

  <main class="container">
    <section id="tab-overview" class="tab-panel active" role="tabpanel"></section>
    <section id="tab-segments" class="tab-panel" role="tabpanel"></section>
    <section id="tab-confounding" class="tab-panel" role="tabpanel"></section>
    <section id="tab-modeling" class="tab-panel" role="tabpanel"></section>
    <section id="tab-roi" class="tab-panel" role="tabpanel"></section>
    <section id="tab-experiment" class="tab-panel" role="tabpanel"></section>
    <section id="tab-quality" class="tab-panel" role="tabpanel"></section>
  </main>

  <footer class="container site-footer">
    <span>{credit}. Observational associations do not prove causation.</span>
    <span>Built with Python, scikit-learn, SciPy &amp; zero-dependency SVG · <a href="https://github.com/PrathisthaB/bank-campaign-analysis" target="_blank" rel="noopener">View Source on GitHub</a></span>
  </footer>

  <div id="tooltip" class="tooltip" role="tooltip" aria-hidden="true"></div>
  <script id="analytics-data" type="application/json">{safe_json}</script>
  <script src="assets/core.js"></script>
  <script src="assets/tab_segments.js"></script>
  <script src="assets/tab_confounding.js"></script>
  <script src="assets/tab_modeling.js"></script>
  <script src="assets/tab_roi.js"></script>
  <script src="assets/tab_experiment.js"></script>
</body>
</html>
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(markup, encoding="utf-8")
    return out_path
