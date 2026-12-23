/* Executive Overview & Interactive Segment Explorer tabs */
(function () {
  "use strict";

  function barListHtml(rows, baselinePct) {
    const maxVal = Math.max(...rows.map((r) => r.ci_high_pct), baselinePct * 1.4, 1);
    const baseLeft = Math.min(100, (baselinePct / maxVal) * 100);
    const { fmt } = window.BC;
    return rows
      .map((r) => {
        const w = (r.rate_pct / maxVal) * 100;
        const ciL = (r.ci_low_pct / maxVal) * 100;
        const ciW = Math.max(0.8, ((r.ci_high_pct - r.ci_low_pct) / maxVal) * 100);
        const above = r.rate_pct >= baselinePct;
        const warn = r.low_sample ? `<span class="badge amber" title="Small sample size">n&lt;600</span>` : "";
        const tip = `<strong>${fmt.esc(r.label)}</strong><br>Rate: ${r.rate_pct.toFixed(2)}% (95% CI: ${r.ci_low_pct.toFixed(1)}%–${r.ci_high_pct.toFixed(1)}%)<br>Subscriptions: ${fmt.int(r.subscriptions)} / ${fmt.int(r.count)} (${r.share_pct.toFixed(1)}% of calls)<br>Lift vs baseline: ${r.lift.toFixed(2)}× · OR vs ${fmt.esc(r.reference_label)}: ${r.odds_ratio.toFixed(2)}×`;
        return `<div class="bar-row" tabindex="0" data-tip="${fmt.esc(tip)}">
          <div class="bar-label" title="${fmt.esc(r.label)}"><span>${fmt.esc(r.label)}</span>${warn}</div>
          <div class="bar-track">
            <div class="baseline-line" style="left:${baseLeft.toFixed(2)}%"></div>
            <div class="bar-fill ${above ? "above" : ""}" style="width:${w.toFixed(2)}%"></div>
            <div class="bar-ci" style="left:${ciL.toFixed(2)}%;width:${ciW.toFixed(2)}%"></div>
          </div>
          <div class="bar-rate">${r.rate_pct.toFixed(1)}%</div>
          <div class="bar-n">n=${fmt.int(r.count)}</div>
          <div class="bar-lift ${above ? "pos" : "neg"}">${r.lift.toFixed(2)}×</div>
        </div>`;
      })
      .join("");
  }

  function renderOverview() {
    const { DATA, fmt, bindTooltips } = window.BC;
    const host = document.getElementById("tab-overview");
    const m = DATA.meta;
    const mh = DATA.confounding.mantel_haenszel;
    const topSeg = DATA.segments.poutcome.best;
    const champ = DATA.modeling.metrics[0];
    const roiOpt = DATA.roi.optimal;

    const kpis = [
      { label: "Unique Contacts", value: fmt.int(m.clean_rows), meta: `${DATA.quality.duplicates_removed} exact duplicates removed` },
      { label: "Subscriptions", value: fmt.int(m.subscriptions), meta: `${fmt.pct(m.baseline_rate_pct)} baseline conversion`, accent: true },
      { label: "Top Pre-Call Segment", value: fmt.pct(topSeg.rate_pct), meta: `poutcome = ${topSeg.label} (${topSeg.lift.toFixed(1)}× lift)` },
      { label: "Macro-Adjusted Channel OR", value: `${mh.adjusted_or.toFixed(2)}×`, meta: `Down from ${mh.crude_or.toFixed(2)}× crude (${mh.excess_odds_attenuated_pct}% attenuated)` },
      { label: "Champion Model AUC", value: champ.test_roc_auc.toFixed(3), meta: `${champ.name} (no duration)` },
      { label: "Optimal Budget ROI", value: fmt.pct(roiOpt.roi_pct, 0), meta: `Target top ${roiOpt.budget_pct.toFixed(0)}% · ${fmt.money(roiOpt.net_profit)} profit` },
    ];

    const quickDims = ["poutcome", "contact", "contact_attempts", "age_group"];
    const miniCards = quickDims
      .map((id) => {
        const seg = DATA.segments[id];
        return `<div class="card">
          <div class="card-head">
            <div>
              <h3 class="card-title">${fmt.esc(seg.label)}</h3>
              <p class="card-sub">Cramér's V = ${seg.association.cramers_v.toFixed(3)} (${seg.association.strength}) · p ${fmt.pVal(seg.association.p_value)}</p>
            </div>
            <span class="badge indigo">${seg.rows.length} groups</span>
          </div>
          <div class="bar-list">${barListHtml(seg.rows, m.baseline_rate_pct)}</div>
        </div>`;
      })
      .join("");

    host.innerHTML = `
      <div class="section-head">
        <div>
          <h2>Executive Summary</h2>
          <p>Key conversion drivers, macroeconomic confounding check, leakage-free propensity modeling, and targeting economics on the UCI Portuguese bank campaign.</p>
        </div>
      </div>
      <div class="kpi-grid">
        ${kpis
          .map(
            (k) => `<div class="kpi-card ${k.accent ? "accent" : ""}">
              <span class="kpi-label">${fmt.esc(k.label)}</span>
              <span class="kpi-value">${fmt.esc(k.value)}</span>
              <span class="kpi-meta">${fmt.esc(k.meta)}</span>
            </div>`
          )
          .join("")}
      </div>
      <div class="callout warn">
        <strong>Headline Analytical Finding:</strong> Unadjusted cellular outreach appears nearly 3× stronger than telephone (${DATA.confounding.overall_channel.cellular_rate_pct.toFixed(1)}% vs ${DATA.confounding.overall_channel.telephone_rate_pct.toFixed(1)}%), but cellular was deployed disproportionately during low-Euribor periods (mean ${DATA.confounding.overall_channel.cellular_mean_euribor}% vs ${DATA.confounding.overall_channel.telephone_mean_euribor}%). After stratifying by interest-rate regime, <strong>${mh.excess_odds_attenuated_pct}% of the excess odds vanish</strong> — explore this in the Confounding Lab tab.
      </div>
      <div class="grid-2">${miniCards}</div>
      <div class="card">
        <div class="card-head">
          <h3 class="card-title">Actionable Recommendations</h3>
        </div>
        <ul class="insight-list" style="grid-template-columns:repeat(auto-fit,minmax(250px,1fr));">
          <li class="insight-item"><strong>1. Score before dialing</strong>Prioritize top-decile propensity leads (especially prior campaign responders) — capturing the bulk of subscriptions at a fraction of total call volume.</li>
          <li class="insight-item"><strong>2. Run a macro-stratified channel A/B test</strong>Do not kill landline budgets based on crude averages; test cellular vs telephone within matched Euribor &amp; segment strata.</li>
          <li class="insight-item"><strong>3. Cap repeat call attempts at 3</strong>Marginal conversion drops sharply past 3 attempts. Testing a cap saves heavy dialing capacity with minimal lost conversions.</li>
          <li class="insight-item"><strong>4. Enforce leakage governance</strong>Keep post-call <code>duration</code> out of production scoring pipelines so offline AUC reflects real pre-call targeting performance.</li>
        </ul>
      </div>
    `;
    bindTooltips(host);
  }

  function renderSegments() {
    const { DATA, fmt, bindTooltips } = window.BC;
    const host = document.getElementById("tab-segments");
    const dimIds = Object.keys(DATA.segments);
    let activeDim = "job";
    let sortMode = "rate";
    let query = "";

    host.innerHTML = `
      <div class="section-head">
        <div>
          <h2>Interactive Segment Explorer</h2>
          <p>Inspect any client, campaign, or macro dimension with 95% Wilson confidence intervals, baseline reference line, odds ratios, and small-sample warnings.</p>
        </div>
      </div>
      <div class="card">
        <div class="toolbar">
          <div id="segPills" class="pill-group">
            ${dimIds.map((id) => `<button type="button" class="pill ${id === activeDim ? "active" : ""}" data-dim="${id}">${fmt.esc(DATA.segments[id].label)}</button>`).join("")}
          </div>
        </div>
        <div class="toolbar">
          <label class="sr-only" for="segSort">Sort order</label>
          <select id="segSort" class="select">
            <option value="rate">Sort: Conversion rate (high → low)</option>
            <option value="natural">Sort: Natural / chronological order</option>
            <option value="count">Sort: Call volume (high → low)</option>
            <option value="lift">Sort: Lift vs baseline</option>
          </select>
          <input id="segSearch" class="input" type="search" placeholder="Filter category label...">
          <span id="segMeta" class="badge teal"></span>
        </div>
        <div id="segBars" class="bar-list" style="margin-bottom:16px;"></div>
        <div class="legend-row">
          <span><span class="legend-dot" style="background:var(--accent)"></span>Above baseline (${DATA.meta.baseline_rate_pct.toFixed(1)}%)</span>
          <span><span class="legend-dot" style="background:var(--bar-muted)"></span>Below baseline</span>
          <span><span class="legend-dot" style="background:var(--amber)"></span>Dashed baseline line</span>
          <span><span class="legend-dot" style="background:var(--text)"></span>95% Wilson CI whiskers</span>
        </div>
      </div>
      <div class="card" style="margin-top:16px;">
        <div class="card-head">
          <h3 class="card-title">Detailed Statistics Table</h3>
        </div>
        <div class="table-wrap" id="segTable"></div>
      </div>
    `;

    function update() {
      const seg = DATA.segments[activeDim];
      let rows = seg.rows.slice();
      if (query.trim()) {
        const q = query.trim().toLowerCase();
        rows = rows.filter((r) => r.label.toLowerCase().includes(q));
      }
      if (sortMode === "rate") rows.sort((a, b) => b.rate_pct - a.rate_pct);
      else if (sortMode === "count") rows.sort((a, b) => b.count - a.count);
      else if (sortMode === "lift") rows.sort((a, b) => b.lift - a.lift);

      document.getElementById("segMeta").textContent = `Cramér's V = ${seg.association.cramers_v.toFixed(3)} (${seg.association.strength}) · χ² = ${seg.association.chi2.toLocaleString()} · p ${fmt.pVal(seg.association.p_value)}`;
      const barsEl = document.getElementById("segBars");
      barsEl.innerHTML = rows.length ? barListHtml(rows, DATA.meta.baseline_rate_pct) : `<p class="card-sub">No segments match "${fmt.esc(query)}".</p>`;

      document.getElementById("segTable").innerHTML = `
        <table class="data-table">
          <thead>
            <tr>
              <th>Category</th>
              <th class="num">Contacts</th>
              <th class="num">Call Share</th>
              <th class="num">Subs</th>
              <th class="num">Conv. Rate</th>
              <th class="num">95% Wilson CI</th>
              <th class="num">Lift</th>
              <th class="num">Odds Ratio (vs ref)</th>
            </tr>
          </thead>
          <tbody>
            ${rows
              .map(
                (r) => `<tr>
                  <td><strong>${fmt.esc(r.label)}</strong> ${r.low_sample ? '<span class="badge amber">small n</span>' : ""}</td>
                  <td class="num">${fmt.int(r.count)}</td>
                  <td class="num">${r.share_pct.toFixed(1)}%</td>
                  <td class="num">${fmt.int(r.subscriptions)}</td>
                  <td class="num"><strong>${r.rate_pct.toFixed(2)}%</strong></td>
                  <td class="num mono">${r.ci_low_pct.toFixed(1)}% – ${r.ci_high_pct.toFixed(1)}%</td>
                  <td class="num">${r.lift.toFixed(2)}×</td>
                  <td class="num">${r.odds_ratio.toFixed(2)}× <span class="kpi-meta">(${r.or_ci_low.toFixed(2)}–${r.or_ci_high.toFixed(2)})</span></td>
                </tr>`
              )
              .join("")}
          </tbody>
        </table>
      `;
      bindTooltips(barsEl);
    }

    host.querySelectorAll("#segPills .pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeDim = btn.dataset.dim;
        host.querySelectorAll("#segPills .pill").forEach((b) => b.classList.toggle("active", b === btn));
        update();
      });
    });
    document.getElementById("segSort").addEventListener("change", (e) => {
      sortMode = e.target.value;
      update();
    });
    document.getElementById("segSearch").addEventListener("input", (e) => {
      query = e.target.value;
      update();
    });

    update();
  }

  document.addEventListener("DOMContentLoaded", () => {
    renderOverview();
    renderSegments();
  });
})();
