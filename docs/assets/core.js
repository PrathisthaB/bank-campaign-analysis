/* Core dashboard state, theme toggle, tab router, formatters, and tooltips */
(function () {
  "use strict";

  const dataEl = document.getElementById("analytics-data");
  const DATA = JSON.parse(dataEl.textContent);

  const fmt = {
    int: (n) => Number(n || 0).toLocaleString("en-US"),
    pct: (n, d = 1) => `${Number(n || 0).toFixed(d)}%`,
    money: (n) => {
      const val = Number(n || 0);
      const sign = val < 0 ? "-" : "";
      return `${sign}$${Math.abs(val).toLocaleString("en-US", { maximumFractionDigits: 0 })}`;
    },
    pVal: (p) => {
      if (p < 0.0001) return "< 0.0001";
      if (p < 0.001) return "< 0.001";
      return Number(p).toFixed(4);
    },
    esc: (s) =>
      String(s ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;"),
  };

  function setupTheme() {
    const btn = document.getElementById("themeToggle");
    const saved = localStorage.getItem("bc-theme") || "light";
    document.documentElement.setAttribute("data-theme", saved);
    btn.textContent = saved === "dark" ? "Light mode" : "Dark mode";
    btn.addEventListener("click", () => {
      const curr = document.documentElement.getAttribute("data-theme");
      const next = curr === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      localStorage.setItem("bc-theme", next);
      btn.textContent = next === "dark" ? "Light mode" : "Dark mode";
    });
  }

  function setupTabs() {
    const buttons = Array.from(document.querySelectorAll(".tab-btn"));
    const panels = Array.from(document.querySelectorAll(".tab-panel"));
    function activate(tabId) {
      buttons.forEach((b) => {
        const active = b.dataset.tab === tabId;
        b.classList.toggle("active", active);
        b.setAttribute("aria-selected", active ? "true" : "false");
      });
      panels.forEach((p) => p.classList.toggle("active", p.id === `tab-${tabId}`));
      if (history.replaceState) {
        history.replaceState(null, "", `#${tabId}`);
      }
    }
    buttons.forEach((b) => b.addEventListener("click", () => activate(b.dataset.tab)));
    const initial = location.hash.replace("#", "");
    if (initial && document.getElementById(`tab-${initial}`)) {
      activate(initial);
    }
  }

  const tooltipEl = document.getElementById("tooltip");
  function showTip(evt, htmlText) {
    tooltipEl.innerHTML = htmlText;
    tooltipEl.classList.add("show");
    tooltipEl.setAttribute("aria-hidden", "false");
    const pad = 14;
    const x = Math.min(window.innerWidth - 270, evt.clientX + pad);
    const y = Math.max(12, evt.clientY - tooltipEl.offsetHeight - 10);
    tooltipEl.style.left = `${x}px`;
    tooltipEl.style.top = `${y}px`;
  }

  function hideTip() {
    tooltipEl.classList.remove("show");
    tooltipEl.setAttribute("aria-hidden", "true");
  }

  function bindTooltips(root) {
    root.querySelectorAll("[data-tip]").forEach((el) => {
      el.addEventListener("mousemove", (e) => showTip(e, el.getAttribute("data-tip")));
      el.addEventListener("mouseleave", hideTip);
      el.addEventListener("focus", (e) => showTip(e, el.getAttribute("data-tip")));
      el.addEventListener("blur", hideTip);
    });
  }

  window.BC = { DATA, fmt, bindTooltips };
  document.addEventListener("DOMContentLoaded", () => {
    setupTheme();
    setupTabs();
  });
})();
