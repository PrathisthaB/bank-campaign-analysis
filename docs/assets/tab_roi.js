/* Live ROI & Repeat-Call Cap Simulator tab */
(function () {
  "use strict";

  function profitBarsSvg(curve, selectedBudgetPct, optimalDecile) {
    const W = 720, H = 260, padL = 56, padR = 16, padT = 18, padB = 34;
    const iw = W - padL - padR;
    const ih = H - padT - padB;
    const vals = curve.map((c) => c.net_profit);
    const maxV = Math.max(...vals, 100);
    const minV = Math.min(...vals, 0);
    const span = Math.max(1, maxV - minV);
    const yPos = (v) => padT + ih - ((v - minV) / span) * ih;
    const zeroY = yPos(0);
    const bw = (iw / curve.length) * 0.66;

    const bars = curve
      .map((c, i) => {
        const x = padL + i * (iw / curve.length) + (iw / curve.length - bw) / 2;
        const yTop = c.net_profit >= 0 ? yPos(c.net_profit) : zeroY;
        const h = Math.max(2, Math.abs(yPos(c.net_profit) - zeroY));
        const isSel = c.budget_pct <= selectedBudgetPct + 0.1 && c.budget_pct > selectedBudgetPct - 10;
        const isOpt = c.decile === optimalDecile;
        const fill = isOpt ? "var(--accent)" : isSel ? "var(--indigo)" : c.net_profit >= 0 ? "var(--bar-muted)" : "var(--coral)";
        return `<rect x="${x.toFixed(1)}" y="${yTop.toFixed(1)}" width="${bw.toFixed(1)}" height="${h.toFixed(1)}" rx="4" fill="${fill}" opacity="${isSel || isOpt ? "1" : "0.65"}"/>
          <text x="${(x + bw / 2).toFixed(1)}" y="${H - 12}" text-anchor="middle" font-size="10.5" fill="var(--text-secondary)" font-weight="${isOpt ? "700" : "500"}">${c.budget_pct.toFixed(0)}%</text>
          <text x="${(x + bw / 2).toFixed(1)}" y="${Math.max(12, yTop - 5).toFixed(1)}" text-anchor="middle" font-size="9.5" fill="var(--text-muted)">${(c.net_profit / 1000).toFixed(0)}k</text>`;
      })
      .join("");

    return `<svg class="chart-svg" viewBox="0 0 ${W} ${H}">
      <line x1="${padL}" x2="${W - padR}" y1="${zeroY.toFixed(1)}" y2="${zeroY.toFixed(1)}" stroke="var(--text)" stroke-width="1"/>
      ${bars}
    </svg>`;
  }

  function renderRoi() {
    const { DATA, fmt } = window.BC;
    const host = document.getElementById("tab-roi");
    const deciles = DATA.modeling.deciles;
    const totalContacts = DATA.meta.clean_rows;
    const holdoutTotal = deciles[deciles.length - 1].cum_contacts;
    const scale = totalContacts / holdoutTotal;

    let costPerCall = DATA.roi.assumptions.cost_per_call;
    let revPerSub = DATA.roi.assumptions.revenue_per_subscription;
    let budgetPct = 30;
    let callCap = 3;

    host.innerHTML = `
      <div class="section-head">
        <div>
          <h2>Interactive ROI &amp; Call-Cap Simulator</h2>
          <p>Adjust unit economics, dialing budget, and maximum repeat attempts to model expected campaign profit using real holdout propensity deciles.</p>
        </div>
      </div>
      <div class="card" style="margin-bottom:16px;">
        <div class="slider-grid">
          <div class="slider-box">
            <div class="slider-label"><span>Cost per call</span><span id="valCost">$${costPerCall.toFixed(2)}</span></div>
            <input id="slCost" type="range" min="0.5" max="15" step="0.5" value="${costPerCall}">
          </div>
          <div class="slider-box">
            <div class="slider-label"><span>Revenue per subscription</span><span id="valRev">$${revPerSub.toFixed(0)}</span></div>
            <input id="slRev" type="range" min="30" max="400" step="10" value="${revPerSub}">
          </div>
          <div class="slider-box">
            <div class="slider-label"><span>Audience targeted (budget)</span><span id="valBudget">${budgetPct}%</span></div>
            <input id="slBudget" type="range" min="10" max="100" step="10" value="${budgetPct}">
          </div>
          <div class="slider-box">
            <div class="slider-label"><span>Repeat-call cap per client</span><span id="valCap">${callCap} calls</span></div>
            <input id="slCap" type="range" min="1" max="8" step="1" value="${callCap}">
          </div>
        </div>
        <div id="roiKpis" class="kpi-grid" style="margin-bottom:0;"></div>
      </div>
      <div class="grid-2">
        <div class="card">
          <div class="card-head">
            <div>
              <h3 class="card-title">Net Profit Curve by Audience Share</h3>
              <p class="card-sub">Emerald bar marks peak-profit decile under your current economics.</p>
            </div>
          </div>
          <div id="roiSvg" class="svg-wrap"></div>
          <div id="roiRec" class="callout" style="margin-top:12px;margin-bottom:0;"></div>
        </div>
        <div class="card">
          <div class="card-head">
            <div>
              <h3 class="card-title">Repeat-Call Cap Sensitivity</h3>
              <p class="card-sub">Actual calls saved vs subscriptions retained across historical attempts.</p>
            </div>
          </div>
          <div class="table-wrap" id="capTable"></div>
        </div>
      </div>
    `;

    function update() {
      document.getElementById("valCost").textContent = `$${costPerCall.toFixed(2)}`;
      document.getElementById("valRev").textContent = `$${revPerSub.toFixed(0)}`;
      document.getElementById("valBudget").textContent = `${budgetPct}%`;
      document.getElementById("valCap").textContent = `${callCap} call${callCap > 1 ? "s" : ""}`;

      const curve = deciles.map((d) => {
        const calls = Math.round(d.cum_contacts * scale);
        const subs = Math.round(d.cum_subscriptions * scale);
        const cost = calls * costPerCall;
        const rev = subs * revPerSub;
        const profit = rev - cost;
        return {
          decile: d.decile,
          budget_pct: d.cum_contact_pct,
          calls,
          subs,
          capture_pct: d.cum_capture_pct,
          cost,
          rev,
          net_profit: profit,
          roi_pct: cost > 0 ? (profit / cost) * 100 : 0,
        };
      });

      const opt = curve.reduce((a, b) => (b.net_profit > a.net_profit ? b : a), curve[0]);
      const chosen = curve.find((c) => c.decile === Math.round(budgetPct / 10)) || curve[0];
      const all = curve[curve.length - 1];
      const capRow = DATA.call_caps.find((r) => r.cap === callCap);

      document.getElementById("roiKpis").innerHTML = `
        <div class="kpi-card accent"><span class="kpi-label">Net Profit (@ ${budgetPct}%)</span><span class="kpi-value">${fmt.money(chosen.net_profit)}</span><span class="kpi-meta">${fmt.pct(chosen.roi_pct, 0)} ROI · vs ${fmt.money(all.net_profit)} calling all</span></div>
        <div class="kpi-card"><span class="kpi-label">Subscriptions Captured</span><span class="kpi-value">${fmt.int(chosen.subs)}</span><span class="kpi-meta">${chosen.capture_pct.toFixed(1)}% of all subscriptions</span></div>
        <div class="kpi-card"><span class="kpi-label">Targeted Contacts</span><span class="kpi-value">${fmt.int(chosen.calls)}</span><span class="kpi-meta">Cost: ${fmt.money(chosen.cost)}</span></div>
        <div class="kpi-card"><span class="kpi-label">Call-Cap Impact (${callCap})</span><span class="kpi-value">${capRow.calls_saved_pct.toFixed(1)}% saved</span><span class="kpi-meta">Retains ${capRow.subs_retained_pct.toFixed(1)}% of subs</span></div>
      `;

      document.getElementById("roiSvg").innerHTML = profitBarsSvg(curve, budgetPct, opt.decile);
      document.getElementById("roiRec").innerHTML = `<strong>Peak-profit target:</strong> Calling the top <strong>${opt.budget_pct.toFixed(0)}%</strong> of scored leads generates <strong>${fmt.money(opt.net_profit)}</strong> net profit (${fmt.pct(opt.roi_pct, 0)} ROI) — <strong>${fmt.money(opt.net_profit - all.net_profit)}</strong> more than dialing 100% of the list.`;

      document.getElementById("capTable").innerHTML = `
        <table class="data-table">
          <thead><tr><th>Cap</th><th class="num">Calls Saved</th><th class="num">Subs Retained</th><th class="num">Attempt Conv.</th><th class="num">Calls/Sub</th></tr></thead>
          <tbody>
            ${DATA.call_caps
              .map(
                (r) => `<tr class="${r.cap === callCap ? "highlight" : ""}">
                  <td>${fmt.esc(r.label)}</td>
                  <td class="num">${r.calls_saved_pct.toFixed(1)}%</td>
                  <td class="num">${r.subs_retained_pct.toFixed(1)}%</td>
                  <td class="num">${r.marginal_conv_rate_pct.toFixed(1)}%</td>
                  <td class="num">${r.calls_per_sub.toFixed(1)}</td>
                </tr>`
              )
              .join("")}
          </tbody>
        </table>
      `;
    }

    document.getElementById("slCost").addEventListener("input", (e) => { costPerCall = Number(e.target.value); update(); });
    document.getElementById("slRev").addEventListener("input", (e) => { revPerSub = Number(e.target.value); update(); });
    document.getElementById("slBudget").addEventListener("input", (e) => { budgetPct = Number(e.target.value); update(); });
    document.getElementById("slCap").addEventListener("input", (e) => { callCap = Number(e.target.value); update(); });
    update();
  }

  document.addEventListener("DOMContentLoaded", renderRoi);
})();
