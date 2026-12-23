/* Macro Confounding Lab: dual-axis monthly trend, Euribor stratification & heatmaps */
(function () {
  "use strict";

  function dualAxisSvg(rows) {
    const W = 760, H = 290, padL = 48, padR = 52, padT = 20, padB = 40;
    const iw = W - padL - padR;
    const ih = H - padT - padB;
    const maxRate = Math.max(...rows.map((r) => r.rate_pct)) * 1.15;
    const maxEur = Math.max(...rows.map((r) => r.mean_euribor)) * 1.15;
    const xPos = (i) => padL + (i / Math.max(1, rows.length - 1)) * iw;
    const yRate = (v) => padT + ih - (v / maxRate) * ih;
    const yEur = (v) => padT + ih - (v / maxEur) * ih;

    const ratePath = rows.map((r, i) => `${i === 0 ? "M" : "L"}${xPos(i).toFixed(1)},${yRate(r.rate_pct).toFixed(1)}`).join(" ");
    const eurPath = rows.map((r, i) => `${i === 0 ? "M" : "L"}${xPos(i).toFixed(1)},${yEur(r.mean_euribor).toFixed(1)}`).join(" ");

    const grid = [0, 0.25, 0.5, 0.75, 1]
      .map((f) => {
        const y = padT + ih - f * ih;
        return `<line x1="${padL}" x2="${W - padR}" y1="${y}" y2="${y}" stroke="var(--border)" stroke-dasharray="3,3"/>
          <text x="${padL - 8}" y="${y + 4}" text-anchor="end" font-size="10.5" fill="var(--accent)">${(maxRate * f).toFixed(0)}%</text>
          <text x="${W - padR + 8}" y="${y + 4}" text-anchor="start" font-size="10.5" fill="var(--coral)">${(maxEur * f).toFixed(1)}%</text>`;
      })
      .join("");

    const labels = rows
      .map((r, i) => `<text x="${xPos(i)}" y="${H - 16}" text-anchor="middle" font-size="11" font-weight="600" fill="var(--text-secondary)">${r.month.toUpperCase()}</text>`)
      .join("");

    const dots = rows
      .map((r, i) => {
        const tip = `<strong>${r.month.toUpperCase()}</strong><br>Conversion: ${r.rate_pct.toFixed(1)}% (n=${r.count.toLocaleString()})<br>Mean Euribor 3m: ${r.mean_euribor.toFixed(2)}%<br>Cellular share: ${r.cellular_share_pct.toFixed(0)}%`;
        return `<circle cx="${xPos(i)}" cy="${yRate(r.rate_pct)}" r="5" fill="var(--accent)" stroke="var(--surface)" stroke-width="1.5" data-tip="${tip.replace(/"/g, "&quot;")}"/>
          <circle cx="${xPos(i)}" cy="${yEur(r.mean_euribor)}" r="4.5" fill="var(--coral)" stroke="var(--surface)" stroke-width="1.5" data-tip="${tip.replace(/"/g, "&quot;")}"/>`;
      })
      .join("");

    return `<svg class="chart-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="Monthly conversion rate vs Euribor 3-month interest rate">
      ${grid}
      <path d="${ratePath}" fill="none" stroke="var(--accent)" stroke-width="2.6"/>
      <path d="${eurPath}" fill="none" stroke="var(--coral)" stroke-width="2.2" stroke-dasharray="6,4"/>
      ${labels}
      ${dots}
    </svg>`;
  }

  function heatColor(rate, maxRate) {
    const t = Math.max(0, Math.min(1, rate / Math.max(1, maxRate)));
    const alpha = 0.08 + t * 0.78;
    const text = t > 0.56 ? "#ffffff" : "var(--text)";
    return { bg: `rgba(15, 118, 110, ${alpha.toFixed(2)})`, fg: text };
  }

  function renderConfounding() {
    const { DATA, fmt, bindTooltips } = window.BC;
    const host = document.getElementById("tab-confounding");
    const c = DATA.confounding;
    const mh = c.mantel_haenszel;
    let activeCt = DATA.crosstabs[0].id;

    host.innerHTML = `
      <div class="section-head">
        <div>
          <h2>Macroeconomic Confounding &amp; Simpson's Check</h2>
          <p>Why naive univariate averages distort campaign strategy — interest rates changed dramatically across months and channel rollouts.</p>
        </div>
      </div>
      <div class="kpi-grid">
        <div class="kpi-card">
          <span class="kpi-label">Crude Channel OR</span>
          <span class="kpi-value">${mh.crude_or.toFixed(2)}×</span>
          <span class="kpi-meta">95% CI ${mh.crude_ci[0]}–${mh.crude_ci[1]}</span>
        </div>
        <div class="kpi-card accent">
          <span class="kpi-label">Mantel-Haenszel Adjusted OR</span>
          <span class="kpi-value">${mh.adjusted_or.toFixed(2)}×</span>
          <span class="kpi-meta">Stratified by Euribor regime</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">Excess Odds Attenuated</span>
          <span class="kpi-value">${mh.excess_odds_attenuated_pct.toFixed(1)}%</span>
          <span class="kpi-meta">Explained by macro timing</span>
        </div>
        <div class="kpi-card">
          <span class="kpi-label">Avg. Euribor Exposure</span>
          <span class="kpi-value">${c.overall_channel.cellular_mean_euribor}% / ${c.overall_channel.telephone_mean_euribor}%</span>
          <span class="kpi-meta">Cellular vs Telephone</span>
        </div>
      </div>

      <div class="card" style="margin-bottom:16px;">
        <div class="card-head">
          <div>
            <h3 class="card-title">Monthly Conversion Rate vs Euribor 3-Month Rate</h3>
            <p class="card-sub">Hover any month to inspect volume, conversion rate, Euribor rate, and cellular share.</p>
          </div>
        </div>
        <div class="svg-wrap">${dualAxisSvg(c.monthly_macro)}</div>
        <div class="legend-row">
          <span><span class="legend-dot" style="background:var(--accent)"></span>Conversion rate (%) — left axis</span>
          <span><span class="legend-dot" style="background:var(--coral)"></span>Mean Euribor 3m (%) — right axis</span>
        </div>
      </div>

      <div class="grid-2">
        <div class="card">
          <div class="card-head">
            <h3 class="card-title">Channel Comparison by Euribor Regime</h3>
          </div>
          <div class="table-wrap">
            <table class="data-table">
              <thead>
                <tr>
                  <th>Regime</th>
                  <th class="num">Cellular</th>
                  <th class="num">Telephone</th>
                  <th class="num">Gap (pp)</th>
                  <th class="num">p-value</th>
                </tr>
              </thead>
              <tbody>
                ${c.by_macro_regime
                  .map(
                    (r) => `<tr>
                      <td><strong>${fmt.esc(r.regime)}</strong><br><span class="kpi-meta">avg Euribor ${r.mean_euribor}%</span></td>
                      <td class="num">${r.cellular_rate_pct.toFixed(1)}%<br><span class="kpi-meta">n=${fmt.int(r.cellular_n)}</span></td>
                      <td class="num">${r.telephone_rate_pct.toFixed(1)}%<br><span class="kpi-meta">n=${fmt.int(r.telephone_n)}</span></td>
                      <td class="num"><strong>${r.gap_pp > 0 ? "+" : ""}${r.gap_pp.toFixed(1)}</strong></td>
                      <td class="num mono">${fmt.pVal(r.p_value)}</td>
                    </tr>`
                  )
                  .join("")}
              </tbody>
            </table>
          </div>
        </div>

        <div class="card">
          <div class="card-head">
            <h3 class="card-title">Channel Comparison by Previous Outcome</h3>
          </div>
          <div class="table-wrap">
            <table class="data-table">
              <thead>
                <tr>
                  <th>Prior Outcome</th>
                  <th class="num">Cellular</th>
                  <th class="num">Telephone</th>
                  <th class="num">Gap (pp)</th>
                </tr>
              </thead>
              <tbody>
                ${c.by_poutcome
                  .map(
                    (r) => `<tr>
                      <td><strong>${fmt.esc(r.poutcome)}</strong></td>
                      <td class="num">${r.cellular_rate_pct.toFixed(1)}%<br><span class="kpi-meta">n=${fmt.int(r.cellular_n)}</span></td>
                      <td class="num">${r.telephone_rate_pct.toFixed(1)}%<br><span class="kpi-meta">n=${fmt.int(r.telephone_n)}</span></td>
                      <td class="num"><strong>${r.gap_pp > 0 ? "+" : ""}${r.gap_pp.toFixed(1)}</strong></td>
                    </tr>`
                  )
                  .join("")}
              </tbody>
            </table>
          </div>
          <div class="callout" style="margin-top:12px;margin-bottom:0;">
            ${fmt.esc(mh.summary)}
          </div>
        </div>
      </div>

      <div class="card">
        <div class="card-head">
          <div>
            <h3 class="card-title">Interactive Cross-Tab Interaction Heatmap</h3>
            <p id="ctInsight" class="card-sub"></p>
          </div>
        </div>
        <div class="toolbar">
          <div class="pill-group" id="ctPills">
            ${DATA.crosstabs.map((ct) => `<button type="button" class="pill ${ct.id === activeCt ? "active" : ""}" data-ct="${ct.id}">${fmt.esc(ct.title)}</button>`).join("")}
          </div>
        </div>
        <div id="ctGrid" class="heatmap-scroll"></div>
      </div>
    `;

    function drawHeatmap() {
      const ct = DATA.crosstabs.find((x) => x.id === activeCt);
      document.getElementById("ctInsight").textContent = ct.insight;
      const flatRates = ct.cells.flat().filter(Boolean).map((x) => x.rate_pct);
      const maxRate = Math.max(...flatRates, 1);

      const header = `<tr><th></th>${ct.col_labels.map((cLbl) => `<th>${fmt.esc(cLbl)}</th>`).join("")}</tr>`;
      const body = ct.row_labels
        .map((rLbl, i) => {
          const tds = ct.cells[i]
            .map((cell) => {
              if (!cell) return `<td class="hm-cell" style="background:var(--surface-subtle);color:var(--text-muted)">—</td>`;
              const clr = heatColor(cell.rate_pct, maxRate);
              const tip = `<strong>${fmt.esc(cell.row)} × ${fmt.esc(cell.col)}</strong><br>Rate: ${cell.rate_pct.toFixed(2)}%<br>Subscriptions: ${fmt.int(cell.subscriptions)} / ${fmt.int(cell.count)}`;
              return `<td class="hm-cell" style="background:${clr.bg};color:${clr.fg}" data-tip="${fmt.esc(tip)}">
                <span class="hm-rate">${cell.rate_pct.toFixed(1)}%</span>
                <span class="hm-n">n=${fmt.int(cell.count)}</span>
              </td>`;
            })
            .join("");
          return `<tr><th class="row-h">${fmt.esc(rLbl)}</th>${tds}</tr>`;
        })
        .join("");

      const gridEl = document.getElementById("ctGrid");
      gridEl.innerHTML = `<table class="heatmap-table"><thead>${header}</thead><tbody>${body}</tbody></table>`;
      bindTooltips(gridEl);
    }

    host.querySelectorAll("#ctPills .pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeCt = btn.dataset.ct;
        host.querySelectorAll("#ctPills .pill").forEach((b) => b.classList.toggle("active", b === btn));
        drawHeatmap();
      });
    });

    bindTooltips(host);
    drawHeatmap();
  }

  document.addEventListener("DOMContentLoaded", renderConfounding);
})();
