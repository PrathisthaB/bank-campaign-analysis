/* Propensity Model tab: benchmark cards, ROC/PR/Gains/Calibration SVGs, feature importance */
(function () {
  "use strict";

  const MODEL_COLORS = {
    HistGradientBoosting: "var(--accent)",
    "Random Forest": "var(--indigo)",
    "Logistic Regression": "var(--amber)",
  };

  function xyChartSvg(seriesMap, xLabel, yLabel, diagBaseline, hBaseline) {
    const W = 460, H = 260, padL = 46, padR = 16, padT = 16, padB = 40;
    const iw = W - padL - padR;
    const ih = H - padT - padB;
    const xP = (v) => padL + v * iw;
    const yP = (v) => padT + ih - v * ih;

    const grid = [0, 0.25, 0.5, 0.75, 1]
      .map((t) => {
        const y = yP(t), x = xP(t);
        return `<line x1="${padL}" x2="${W - padR}" y1="${y}" y2="${y}" stroke="var(--border)" stroke-dasharray="3,3"/>
          <text x="${padL - 7}" y="${y + 4}" text-anchor="end" font-size="10" fill="var(--text-muted)">${t.toFixed(2)}</text>
          <text x="${x}" y="${H - 22}" text-anchor="middle" font-size="10" fill="var(--text-muted)">${t.toFixed(2)}</text>`;
      })
      .join("");

    const diag = diagBaseline
      ? `<line x1="${xP(0)}" y1="${yP(0)}" x2="${xP(1)}" y2="${yP(1)}" stroke="var(--bar-muted)" stroke-dasharray="5,4" stroke-width="1.4"/>`
      : "";
    const hBase =
      hBaseline !== null
        ? `<line x1="${xP(0)}" y1="${yP(hBaseline)}" x2="${xP(1)}" y2="${yP(hBaseline)}" stroke="var(--bar-muted)" stroke-dasharray="5,4" stroke-width="1.4"/>`
        : "";

    const paths = Object.entries(seriesMap)
      .map(([name, pts]) => {
        const d = pts.map((p, i) => `${i === 0 ? "M" : "L"}${xP(p.x).toFixed(1)},${yP(p.y).toFixed(1)}`).join(" ");
        return `<path d="${d}" fill="none" stroke="${MODEL_COLORS[name] || "var(--accent)"}" stroke-width="2.3"/>`;
      })
      .join("");

    return `<svg class="chart-svg" viewBox="0 0 ${W} ${H}">
      ${grid}${diag}${hBase}${paths}
      <text x="${padL + iw / 2}" y="${H - 4}" text-anchor="middle" font-size="11" fill="var(--text-secondary)" font-weight="600">${xLabel}</text>
      <text transform="rotate(-90)" x="${-(padT + ih / 2)}" y="13" text-anchor="middle" font-size="11" fill="var(--text-secondary)" font-weight="600">${yLabel}</text>
    </svg>`;
  }

  function renderModeling() {
    const { DATA, fmt, bindTooltips } = window.BC;
    const host = document.getElementById("tab-modeling");
    const mod = DATA.modeling;
    const champ = mod.champion_name;

    const cards = mod.metrics
      .map((m) => {
        const isChamp = m.name === champ;
        return `<div class="model-card ${isChamp ? "champion" : ""}">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
            <h3 class="card-title">${fmt.esc(m.name)}</h3>
            ${isChamp ? '<span class="badge teal">Champion</span>' : ""}
          </div>
          <div class="model-stats">
            <div><div class="model-stat-label">Test ROC-AUC</div><div class="model-stat-val">${m.test_roc_auc.toFixed(4)}</div></div>
            <div><div class="model-stat-label">Test PR-AUC</div><div class="model-stat-val">${m.test_pr_auc.toFixed(4)}</div></div>
            <div><div class="model-stat-label">CV ROC-AUC</div><div class="model-stat-val">${m.cv_roc_auc_mean.toFixed(3)} <span class="kpi-meta">±${m.cv_roc_auc_std.toFixed(3)}</span></div></div>
            <div><div class="model-stat-label">Lift @ Top 10%</div><div class="model-stat-val">${m.lift_top_10.toFixed(2)}×</div></div>
          </div>
        </div>`;
      })
      .join("");

    const legendHtml = Object.keys(MODEL_COLORS)
      .map((n) => `<span><span class="legend-dot" style="background:${MODEL_COLORS[n]}"></span>${fmt.esc(n)}</span>`)
      .join("");

    const maxImp = Math.max(...mod.feature_importance.map((f) => f.importance), 0.001);
    const impBars = mod.feature_importance
      .map((f, idx) => {
        const w = (f.importance / maxImp) * 100;
        const tip = `<strong>${fmt.esc(f.feature)}</strong><br>Mean AUC drop: ${f.importance.toFixed(5)} ± ${f.std.toFixed(5)}`;
        return `<div class="bar-row" style="grid-template-columns:150px 1fr 78px;" data-tip="${fmt.esc(tip)}">
          <div class="bar-label">${fmt.esc(f.feature)}</div>
          <div class="bar-track"><div class="bar-fill ${idx < 3 ? "above" : ""}" style="width:${w.toFixed(2)}%"></div></div>
          <div class="bar-rate mono">${f.importance.toFixed(4)}</div>
        </div>`;
      })
      .join("");

    const gainsSeries = {
      [champ]: [{ x: 0, y: 0 }, ...mod.deciles.map((d) => ({ x: d.cum_contact_pct / 100, y: d.cum_capture_pct / 100 }))],
    };

    const calPts = mod.curves.calibration.map((c) => ({ x: c.predicted, y: c.observed }));

    host.innerHTML = `
      <div class="section-head">
        <div>
          <h2>Leakage-Free Propensity Modeling</h2>
          <p>Trained on ${fmt.int(mod.train_rows)} contacts and evaluated on a stratified holdout of ${fmt.int(mod.test_rows)} contacts using ${mod.feature_count} pre-call features (<code>duration</code> excluded).</p>
        </div>
      </div>
      <div class="grid-3">${cards}</div>
      <div class="grid-2">
        <div class="card">
          <div class="card-head"><h3 class="card-title">ROC Curve (Holdout)</h3></div>
          ${xyChartSvg(mod.curves.roc, "False Positive Rate", "True Positive Rate", true, null)}
          <div class="legend-row">${legendHtml}</div>
        </div>
        <div class="card">
          <div class="card-head"><h3 class="card-title">Precision-Recall Curve (Holdout)</h3></div>
          ${xyChartSvg(mod.curves.pr, "Recall", "Precision", false, mod.curves.baseline_positive_rate)}
          <div class="legend-row">${legendHtml}</div>
        </div>
      </div>
      <div class="grid-2">
        <div class="card">
          <div class="card-head"><h3 class="card-title">Cumulative Gains Curve (${fmt.esc(champ)})</h3></div>
          ${xyChartSvg(gainsSeries, "Fraction of Audience Contacted", "Fraction of Subscriptions Captured", true, null)}
        </div>
        <div class="card">
          <div class="card-head"><h3 class="card-title">Calibration Curve (${fmt.esc(champ)})</h3></div>
          ${xyChartSvg({ [champ]: calPts }, "Mean Predicted Probability", "Observed Conversion Rate", true, null)}
        </div>
      </div>
      <div class="card" style="margin-bottom:16px;">
        <div class="card-head">
          <div>
            <h3 class="card-title">Permutation Feature Importance (${fmt.esc(champ)})</h3>
            <p class="card-sub">Drop in holdout ROC-AUC when each feature is randomly shuffled.</p>
          </div>
        </div>
        <div class="bar-list">${impBars}</div>
      </div>
      <div class="card">
        <div class="card-head"><h3 class="card-title">Propensity Decile Scoring Table</h3></div>
        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>Decile</th>
                <th class="num">Contacts</th>
                <th class="num">Min Score</th>
                <th class="num">Subs</th>
                <th class="num">Conv. Rate</th>
                <th class="num">Lift</th>
                <th class="num">Cum. Calls %</th>
                <th class="num">Cum. Capture %</th>
              </tr>
            </thead>
            <tbody>
              ${mod.deciles
                .map(
                  (d) => `<tr class="${d.decile <= 2 ? "highlight" : ""}">
                    <td>D${d.decile}${d.decile === 1 ? " (highest)" : ""}</td>
                    <td class="num">${fmt.int(d.count)}</td>
                    <td class="num mono">${d.min_score.toFixed(3)}</td>
                    <td class="num">${fmt.int(d.subscriptions)}</td>
                    <td class="num">${d.rate_pct.toFixed(1)}%</td>
                    <td class="num">${d.lift.toFixed(2)}×</td>
                    <td class="num">${d.cum_contact_pct.toFixed(0)}%</td>
                    <td class="num"><strong>${d.cum_capture_pct.toFixed(1)}%</strong></td>
                  </tr>`
                )
                .join("")}
            </tbody>
          </table>
        </div>
      </div>
    `;
    bindTooltips(host);
  }

  document.addEventListener("DOMContentLoaded", renderModeling);
})();
