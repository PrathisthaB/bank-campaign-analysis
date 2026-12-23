/* Interactive A/B Test Power Calculator & Data Quality Audit tabs */
(function () {
  "use strict";

  function normInv(p) {
    // Rational approximation (Acklam) for standard normal inverse CDF
    const a = [-39.69683028665376, 220.9460984245205, -275.9285104469687, 138.357751867269, -30.66479806614716, 2.506628277459239];
    const b = [-54.47609879822406, 161.5858368580409, -155.6989798598866, 66.80131188771972, -13.28068155288572];
    const c = [-0.007784894002430293, -0.3223964580411365, -2.400758277161838, -2.549732539343734, 4.374664141464968, 2.938163982698783];
    const d = [0.007784695709041462, 0.3224671290700398, 2.445134137142996, 3.754408661907416];
    const pl = 0.02425, ph = 1 - pl;
    let q, r;
    if (p < pl) {
      q = Math.sqrt(-2 * Math.log(p));
      return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1);
    }
    if (p <= ph) {
      q = p - 0.5;
      r = q * q;
      return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1);
    }
    q = Math.sqrt(-2 * Math.log(1 - p));
    return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1);
  }

  function calcSampleSize(basePct, mdePp, alpha, power, capacity) {
    const p1 = Math.max(0.001, Math.min(0.99, basePct / 100));
    const p2 = Math.max(0.001, Math.min(0.99, (basePct + mdePp) / 100));
    const za = normInv(1 - alpha / 2);
    const zb = normInv(power);
    const pbar = (p1 + p2) / 2;
    const num = za * Math.sqrt(2 * pbar * (1 - pbar)) + zb * Math.sqrt(p1 * (1 - p1) + p2 * (1 - p2));
    const nPerArm = Math.ceil(Math.pow(num / (p2 - p1), 2));
    const total = nPerArm * 2;
    const days = Math.ceil(total / Math.max(1, capacity));
    return { nPerArm, total, days, weeks: (days / 5).toFixed(1), p2Pct: (p2 * 100).toFixed(2) };
  }

  function renderExperiment() {
    const { DATA, fmt } = window.BC;
    const host = document.getElementById("tab-experiment");
    let base = Number(DATA.meta.baseline_rate_pct.toFixed(1));
    let mde = 2.0;
    let power = 0.80;
    let alpha = 0.05;
    let cap = 300;

    host.innerHTML = `
      <div class="section-head">
        <div>
          <h2>A/B Test Power &amp; Sample-Size Planner</h2>
          <p>Turn observational findings into properly powered, macro-stratified field experiments before scaling changes.</p>
        </div>
      </div>
      <div class="card" style="margin-bottom:16px;">
        <div class="slider-grid">
          <div class="slider-box">
            <div class="slider-label"><span>Baseline conversion rate</span><span id="abBase">${base.toFixed(1)}%</span></div>
            <input id="slAbBase" type="range" min="2" max="40" step="0.5" value="${base}">
          </div>
          <div class="slider-box">
            <div class="slider-label"><span>Min. detectable effect (MDE)</span><span id="abMde">+${mde.toFixed(1)} pp</span></div>
            <input id="slAbMde" type="range" min="0.5" max="8" step="0.5" value="${mde}">
          </div>
          <div class="slider-box">
            <div class="slider-label"><span>Statistical power (1 - β)</span><span id="abPow">${(power * 100).toFixed(0)}%</span></div>
            <input id="slAbPow" type="range" min="70" max="95" step="5" value="${power * 100}">
          </div>
          <div class="slider-box">
            <div class="slider-label"><span>Daily call capacity</span><span id="abCap">${cap}/day</span></div>
            <input id="slAbCap" type="range" min="100" max="1000" step="50" value="${cap}">
          </div>
        </div>
        <div id="abKpis" class="kpi-grid" style="margin-bottom:0;"></div>
      </div>
      <div class="card">
        <div class="card-head"><h3 class="card-title">Recommended Experiment Scenarios</h3></div>
        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr><th>Experiment</th><th class="num">MDE (pp)</th><th class="num">Power</th><th class="num">Per Arm</th><th class="num">Total Sample</th><th class="num">Est. Duration</th></tr>
            </thead>
            <tbody>
              ${DATA.experiments
                .map(
                  (e) => `<tr>
                    <td><strong>${fmt.esc(e.name)}</strong></td>
                    <td class="num">+${e.mde_pp.toFixed(1)}</td>
                    <td class="num">${(e.power * 100).toFixed(0)}%</td>
                    <td class="num">${fmt.int(e.n_per_arm)}</td>
                    <td class="num">${fmt.int(e.total_sample_size)}</td>
                    <td class="num">${e.estimated_weeks} wks</td>
                  </tr>`
                )
                .join("")}
            </tbody>
          </table>
        </div>
      </div>
    `;

    function update() {
      document.getElementById("abBase").textContent = `${base.toFixed(1)}%`;
      document.getElementById("abMde").textContent = `+${mde.toFixed(1)} pp`;
      document.getElementById("abPow").textContent = `${(power * 100).toFixed(0)}%`;
      document.getElementById("abCap").textContent = `${cap}/day`;
      const r = calcSampleSize(base, mde, alpha, power, cap);
      document.getElementById("abKpis").innerHTML = `
        <div class="kpi-card accent"><span class="kpi-label">Required Per Arm</span><span class="kpi-value">${fmt.int(r.nPerArm)}</span><span class="kpi-meta">Target treatment: ${r.p2Pct}%</span></div>
        <div class="kpi-card"><span class="kpi-label">Total Contacts Needed</span><span class="kpi-value">${fmt.int(r.total)}</span><span class="kpi-meta">Two-sided α = ${alpha}</span></div>
        <div class="kpi-card"><span class="kpi-label">Estimated Calling Days</span><span class="kpi-value">${r.days} days</span><span class="kpi-meta">At ${cap} calls / business day</span></div>
        <div class="kpi-card"><span class="kpi-label">Estimated Calendar Run</span><span class="kpi-value">${r.weeks} wks</span><span class="kpi-meta">5 calling days/week</span></div>
      `;
    }

    document.getElementById("slAbBase").addEventListener("input", (e) => { base = Number(e.target.value); update(); });
    document.getElementById("slAbMde").addEventListener("input", (e) => { mde = Number(e.target.value); update(); });
    document.getElementById("slAbPow").addEventListener("input", (e) => { power = Number(e.target.value) / 100; update(); });
    document.getElementById("slAbCap").addEventListener("input", (e) => { cap = Number(e.target.value); update(); });
    update();
  }

  function renderQuality() {
    const { DATA, fmt } = window.BC;
    const host = document.getElementById("tab-quality");
    const q = DATA.quality;

    host.innerHTML = `
      <div class="section-head">
        <div>
          <h2>Data Quality Audit &amp; Leakage Governance</h2>
          <p>Transparent profiling of duplicates, sentinel values, unknown categories, class imbalance, and excluded post-call features.</p>
        </div>
      </div>
      <div class="kpi-grid">
        <div class="kpi-card"><span class="kpi-label">Raw Rows</span><span class="kpi-value">${fmt.int(q.raw_rows)}</span><span class="kpi-meta">${q.raw_columns} columns</span></div>
        <div class="kpi-card accent"><span class="kpi-label">Clean Rows</span><span class="kpi-value">${fmt.int(q.clean_rows)}</span><span class="kpi-meta">${q.duplicates_removed} exact duplicates dropped</span></div>
        <div class="kpi-card"><span class="kpi-label">Class Imbalance</span><span class="kpi-value">${q.imbalance_ratio}:1</span><span class="kpi-meta">${q.positive_class_rate}% positive rate</span></div>
        <div class="kpi-card"><span class="kpi-label">pdays = 999 Sentinel</span><span class="kpi-value">${q.pdays_sentinel_pct}%</span><span class="kpi-meta">${fmt.int(q.pdays_sentinel_count)} never contacted before</span></div>
      </div>
      <div class="callout warn">
        <strong>Target Leakage Safeguard:</strong> Column(s) <code>${fmt.esc(q.leakage_columns_excluded.join(", "))}</code> are strictly excluded from all predictive models and ROI simulations. ${fmt.esc(q.leakage_rationale)}
      </div>
      <div class="grid-2">
        <div class="card">
          <div class="card-head"><h3 class="card-title">"Unknown" Category Prevalence</h3></div>
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>Column</th><th class="num">Unknown Rows</th><th class="num">% of Dataset</th></tr></thead>
              <tbody>
                ${q.unknown_categories
                  .map(
                    (u) => `<tr><td><code>${fmt.esc(u.column)}</code></td><td class="num">${fmt.int(u.unknown_count)}</td><td class="num">${u.unknown_pct.toFixed(2)}%</td></tr>`
                  )
                  .join("")}
              </tbody>
            </table>
          </div>
        </div>
        <div class="card">
          <div class="card-head"><h3 class="card-title">Outlier &amp; Integrity Checks</h3></div>
          <ul class="insight-list">
            <li class="insight-item"><strong>Missing / Null Cells</strong>${fmt.int(q.missing_null_cells)} explicit NaN cells detected (missingness encoded as <code>"unknown"</code> strings).</li>
            <li class="insight-item"><strong>Age Range</strong>${q.age_range[0]} to ${q.age_range[1]} years — no impossible ages.</li>
            <li class="insight-item"><strong>Repeat-Call Outliers (<code>campaign</code>)</strong>Max ${q.campaign_max} attempts (99th percentile = ${q.campaign_p99}; ${fmt.int(q.campaign_over_10_count)} clients contacted &gt;10 times).</li>
            <li class="insight-item"><strong>Sentinel Encoding (<code>pdays</code>)</strong>Value <code>${q.pdays_sentinel_value}</code> denotes "never previously contacted" — split into binary indicator <code>was_previously_contacted</code> to avoid distorting linear models.</li>
          </ul>
        </div>
      </div>
    `;
  }

  document.addEventListener("DOMContentLoaded", () => {
    renderExperiment();
    renderQuality();
  });
})();
