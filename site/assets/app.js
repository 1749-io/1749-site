/* 1749.io progressive enhancement script:
 * 1. Live conjugate Normal-Normal Bayesian updater in the hero
 * 2. Accessible, rapid-click-safe capability selector in #work
 * 3. One-click email copy with live-region announcement
 * 4. Quiet active section indicator in the sticky header
 */

(function () {
  "use strict";

  const reducedMotionQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
  const prefersReducedMotion = () => reducedMotionQuery.matches;

  /* ------------------------------------------------------------------
   * 1. Interactive Bayesian Prior-to-Posterior Explorer (Laplace, 1749)
   * ------------------------------------------------------------------ */
  function initBayesianExplorer() {
    const svg = document.getElementById("bayes-svg");
    const slider = document.getElementById("bayes-slider");
    const obsBadge = document.getElementById("bayes-obs-badge");
    const meanOut = document.getElementById("bayes-mean-val");
    const hdiOut = document.getElementById("bayes-hdi-val");
    const widthOut = document.getElementById("bayes-width-val");
    const presets = Array.from(document.querySelectorAll(".bayes-preset"));

    if (!svg || !slider) return;

    const postPathEl = document.getElementById("bayes-post-path");
    const postAreaEl = document.getElementById("bayes-post-area");
    const hdiAreaEl = document.getElementById("bayes-hdi-area");
    const hdiLoEl = document.getElementById("bayes-hdi-lo");
    const hdiHiEl = document.getElementById("bayes-hdi-hi");
    const meanLineEl = document.getElementById("bayes-mean-line");
    const meanDotEl = document.getElementById("bayes-mean-dot");
    const hdiBarEl = document.getElementById("bayes-hdi-bar");
    const hdiCaptionEl = document.getElementById("bayes-hdi-caption");

    if (!postPathEl || !hdiAreaEl || !meanDotEl) return;

    const W = 560;
    const H = 320;
    const PAD_L = 42;
    const PAD_R = 24;
    const PAD_T = 34;
    const PAD_B = 48;
    const PLOT_W = W - PAD_L - PAD_R;
    const PLOT_H = H - PAD_T - PAD_B;
    const X_MIN = 0.0;
    const X_MAX = 4.4;
    const Y_MAX = 3.9;
    const STEPS = 120;

    const MU0 = 1.6;
    const SIGMA0 = 0.72;
    const TRUE_THETA = 2.42;
    const SIGMA_OBS = 0.86;
    const TAU0 = 1.0 / (SIGMA0 * SIGMA0);
    const Z94 = 1.8808;
    const PRIOR_WIDTH = 2 * Z94 * SIGMA0;

    const sx = (x) => PAD_L + ((x - X_MIN) / (X_MAX - X_MIN)) * PLOT_W;
    const sy = (y) => PAD_T + PLOT_H - (Math.min(y, Y_MAX) / Y_MAX) * PLOT_H;
    const normalPdf = (x, mu, sigma) => {
      const z = (x - mu) / sigma;
      return Math.exp(-0.5 * z * z) / (sigma * Math.sqrt(2 * Math.PI));
    };

    let currentN = Number(slider.value) || 24;
    let targetN = currentN;
    let rafId = null;

    function render(n) {
      const tauObs = n / (SIGMA_OBS * SIGMA_OBS);
      const sampleMean = n > 0 ? TRUE_THETA - 0.14 * Math.exp(-n / 18.0) : MU0;
      const tauN = TAU0 + tauObs;
      const sigmaN = 1.0 / Math.sqrt(tauN);
      const muN = (TAU0 * MU0 + tauObs * sampleMean) / tauN;

      const hdiLo = Math.max(X_MIN, muN - Z94 * sigmaN);
      const hdiHi = Math.min(X_MAX, muN + Z94 * sigmaN);
      const baseY = sy(0);

      const postPts = [];
      const hdiPts = [];
      for (let i = 0; i <= STEPS; i += 1) {
        const x = X_MIN + ((X_MAX - X_MIN) * i) / STEPS;
        const px = sx(x);
        const py = sy(normalPdf(x, muN, sigmaN));
        postPts.push(`${px.toFixed(1)},${py.toFixed(1)}`);
        if (x >= hdiLo && x <= hdiHi) {
          hdiPts.push([px, py]);
        }
      }

      const postD = `M ${postPts.join(" L ")}`;
      const postAreaD = `${postD} L ${sx(X_MAX).toFixed(1)},${baseY.toFixed(1)} L ${sx(X_MIN).toFixed(1)},${baseY.toFixed(1)} Z`;

      const hdiParts = [
        `M ${sx(hdiLo).toFixed(1)} ${baseY.toFixed(1)}`,
        `L ${sx(hdiLo).toFixed(1)} ${sy(normalPdf(hdiLo, muN, sigmaN)).toFixed(1)}`,
      ];
      for (const [px, py] of hdiPts) {
        hdiParts.push(`L ${px.toFixed(1)} ${py.toFixed(1)}`);
      }
      hdiParts.push(`L ${sx(hdiHi).toFixed(1)} ${sy(normalPdf(hdiHi, muN, sigmaN)).toFixed(1)}`);
      hdiParts.push(`L ${sx(hdiHi).toFixed(1)} ${baseY.toFixed(1)} Z`);

      const meanX = sx(muN);
      const meanTop = sy(normalPdf(muN, muN, sigmaN));
      const loX = sx(hdiLo);
      const hiX = sx(hdiHi);

      postPathEl.setAttribute("d", postD);
      postAreaEl.setAttribute("d", postAreaD);
      hdiAreaEl.setAttribute("d", hdiParts.join(" "));

      hdiLoEl.setAttribute("x1", loX.toFixed(1));
      hdiLoEl.setAttribute("x2", loX.toFixed(1));
      hdiLoEl.setAttribute("y2", sy(normalPdf(hdiLo, muN, sigmaN)).toFixed(1));

      hdiHiEl.setAttribute("x1", hiX.toFixed(1));
      hdiHiEl.setAttribute("x2", hiX.toFixed(1));
      hdiHiEl.setAttribute("y2", sy(normalPdf(hdiHi, muN, sigmaN)).toFixed(1));

      meanLineEl.setAttribute("x1", meanX.toFixed(1));
      meanLineEl.setAttribute("x2", meanX.toFixed(1));
      meanLineEl.setAttribute("y1", meanTop.toFixed(1));

      meanDotEl.setAttribute("cx", meanX.toFixed(1));
      meanDotEl.setAttribute("cy", meanTop.toFixed(1));

      hdiBarEl.setAttribute("x1", loX.toFixed(1));
      hdiBarEl.setAttribute("x2", hiX.toFixed(1));
      hdiCaptionEl.setAttribute("x", meanX.toFixed(1));

      const roundedN = Math.round(n);
      const width = hdiHi - hdiLo;
      const reduction = Math.max(0, Math.round((1 - width / PRIOR_WIDTH) * 100));

      if (obsBadge) {
        obsBadge.textContent = roundedN === 1 ? "n = 1 observation" : `n = ${roundedN} observations`;
      }
      if (meanOut) meanOut.textContent = `${muN.toFixed(2)}x`;
      if (hdiOut) hdiOut.textContent = `${hdiLo.toFixed(2)}x to ${hdiHi.toFixed(2)}x`;
      if (widthOut) widthOut.textContent = roundedN === 0 ? "Baseline prior" : `${reduction}% narrower`;
    }

    function syncPresetState(n) {
      for (const btn of presets) {
        const presetVal = Number(btn.dataset.n);
        btn.setAttribute("aria-pressed", String(presetVal === Math.round(n)));
      }
    }

    function animateTo(nextN) {
      targetN = Math.max(0, Math.min(80, nextN));
      slider.value = String(Math.round(targetN));
      syncPresetState(targetN);

      if (prefersReducedMotion()) {
        if (rafId) cancelAnimationFrame(rafId);
        rafId = null;
        currentN = targetN;
        render(currentN);
        return;
      }

      if (rafId) cancelAnimationFrame(rafId);

      function step() {
        const diff = targetN - currentN;
        if (Math.abs(diff) < 0.08) {
          currentN = targetN;
          render(currentN);
          rafId = null;
          return;
        }
        currentN += diff * 0.22;
        render(currentN);
        rafId = requestAnimationFrame(step);
      }

      rafId = requestAnimationFrame(step);
    }

    slider.addEventListener("input", () => {
      if (rafId) {
        cancelAnimationFrame(rafId);
        rafId = null;
      }
      currentN = Number(slider.value);
      targetN = currentN;
      syncPresetState(currentN);
      render(currentN);
    });

    for (const btn of presets) {
      btn.addEventListener("click", () => {
        animateTo(Number(btn.dataset.n));
      });
    }

    syncPresetState(currentN);
    render(currentN);
  }

  /* ------------------------------------------------------------------
   * 2. Work We Do Discipline Selector (pre-rendered panels, rapid-click safe)
   * ------------------------------------------------------------------ */
  function initDisciplineSelector() {
    const stage = document.getElementById("discipline-stage");
    const tabs = Array.from(document.querySelectorAll(".discipline-tab"));
    const panels = Array.from(document.querySelectorAll(".discipline-panel"));

    if (!stage || tabs.length === 0 || panels.length === 0) return;

    const panelById = new Map(panels.map((p) => [p.dataset.discipline, p]));
    let activeId =
      tabs.find((t) => t.getAttribute("aria-selected") === "true")?.dataset.discipline ||
      tabs[0].dataset.discipline;
    let swapTimer = null;
    let rafTimer = null;

    function showPanel(id) {
      for (const panel of panels) {
        panel.hidden = panel.dataset.discipline !== id;
      }
    }

    function selectDiscipline(nextId, focusTab) {
      if (!panelById.has(nextId)) return;

      for (const tab of tabs) {
        const isSelected = tab.dataset.discipline === nextId;
        tab.setAttribute("aria-selected", String(isSelected));
        tab.tabIndex = isSelected ? 0 : -1;
        if (isSelected && focusTab) tab.focus();
      }

      if (nextId === activeId && !swapTimer) return;
      activeId = nextId;

      if (swapTimer) {
        window.clearTimeout(swapTimer);
        swapTimer = null;
      }
      if (rafTimer) {
        cancelAnimationFrame(rafTimer);
        rafTimer = null;
      }

      if (prefersReducedMotion()) {
        stage.classList.remove("is-leaving", "is-entering");
        showPanel(nextId);
        return;
      }

      stage.classList.remove("is-entering");
      stage.classList.add("is-leaving");

      swapTimer = window.setTimeout(() => {
        swapTimer = null;
        showPanel(nextId);
        rafTimer = requestAnimationFrame(() => {
          rafTimer = null;
          stage.classList.remove("is-leaving");
          stage.classList.add("is-entering");
        });
      }, 120);
    }

    tabs.forEach((tab, idx) => {
      tab.addEventListener("click", () => {
        selectDiscipline(tab.dataset.discipline, false);
      });

      tab.addEventListener("keydown", (event) => {
        let nextIdx = null;
        if (event.key === "ArrowRight") nextIdx = (idx + 1) % tabs.length;
        else if (event.key === "ArrowLeft") nextIdx = (idx - 1 + tabs.length) % tabs.length;
        else if (event.key === "Home") nextIdx = 0;
        else if (event.key === "End") nextIdx = tabs.length - 1;

        if (nextIdx !== null) {
          event.preventDefault();
          selectDiscipline(tabs[nextIdx].dataset.discipline, true);
        }
      });
    });
  }

  /* ------------------------------------------------------------------
   * 3. One-Click Email Copy
   * ------------------------------------------------------------------ */
  function initEmailCopy() {
    const btn = document.getElementById("copy-email-btn");
    const status = document.getElementById("copy-email-status");
    if (!btn) return;

    const email = btn.dataset.email || "info@1749.io";
    let resetTimer = null;

    btn.addEventListener("click", async () => {
      let ok = false;
      if (navigator.clipboard && window.isSecureContext) {
        try {
          await navigator.clipboard.writeText(email);
          ok = true;
        } catch {
          ok = false;
        }
      }
      if (!ok) {
        const area = document.createElement("textarea");
        area.value = email;
        area.setAttribute("readonly", "");
        area.style.position = "fixed";
        area.style.opacity = "0";
        document.body.appendChild(area);
        area.select();
        try {
          ok = document.execCommand("copy");
        } catch {
          ok = false;
        }
        document.body.removeChild(area);
      }

      if (resetTimer) window.clearTimeout(resetTimer);

      if (ok) {
        btn.dataset.copied = "true";
        btn.textContent = "Copied";
        if (status) {
          status.textContent = "Copied info@1749.io to clipboard.";
        }
        resetTimer = window.setTimeout(() => {
          btn.dataset.copied = "false";
          btn.textContent = "Copy email";
          if (status) status.textContent = "";
        }, 3500);
      }
    });
  }

  /* ------------------------------------------------------------------
   * 4. Quiet Active Section Highlight in Sticky Nav
   * ------------------------------------------------------------------ */
  function initActiveNav() {
    const navLinks = Array.from(document.querySelectorAll('.site-nav a[href^="#"]'));
    if (navLinks.length === 0) return;

    const sections = navLinks
      .map((link) => {
        const id = link.getAttribute("href").slice(1);
        const el = document.getElementById(id);
        return el ? { id, el, link } : null;
      })
      .filter(Boolean);

    if (sections.length === 0) return;

    let ticking = false;

    function updateActive() {
      ticking = false;
      const scrollY = window.scrollY;
      const docHeight = document.documentElement.scrollHeight;
      const atBottom = scrollY + window.innerHeight >= docHeight - 40;
      const probeY = window.innerHeight * 0.34;

      let active = null;
      if (atBottom) {
        active = sections[sections.length - 1];
      } else {
        for (const s of sections) {
          const rect = s.el.getBoundingClientRect();
          if (rect.top <= probeY) {
            active = s;
          }
        }
      }

      for (const s of sections) {
        if (active && s.id === active.id) {
          s.link.setAttribute("aria-current", "location");
        } else {
          s.link.removeAttribute("aria-current");
        }
      }
    }

    function requestUpdate() {
      if (!ticking) {
        ticking = true;
        window.requestAnimationFrame(updateActive);
      }
    }

    window.addEventListener("scroll", requestUpdate, { passive: true });
    window.addEventListener("resize", requestUpdate, { passive: true });
    window.addEventListener("hashchange", requestUpdate);
    updateActive();
  }

  initBayesianExplorer();
  initDisciplineSelector();
  initEmailCopy();
  initActiveNav();
})();
