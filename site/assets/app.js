/* 1749.io progressive enhancement script:
 * 1. Three-dimensional luminous particle probability manifold in the hero
 * 2. Accessible, rapid-click-safe capability selector in #work
 * 3. One-click email copy with live-region announcement
 * 4. Quiet active section indicator in the sticky header
 */

(function () {
  "use strict";

  const { cos, sin, exp, pow, sqrt, min, max, abs, hypot, log, round, floor, PI } = Math;
  const TAU = PI * 2;
  const byId = (id) => document.getElementById(id);
  const on = (el, ev, fn, opt) => el && el.addEventListener(ev, fn, opt);
  const rmq = window.matchMedia("(prefers-reduced-motion: reduce)");
  const noMotion = () => rmq.matches;

  /* ------------------------------------------------------------------
   * 1. Three-Dimensional Particle Distribution Observatory (starts: Laplace, 1749)
   * ------------------------------------------------------------------ */
  function initDistributionObservatory() {
    const root = byId("dist-observatory");
    const stage = byId("dist-stage");
    const canvas = byId("dist-canvas");
    const progBar = byId("dist-progress-bar");
    if (!root || !stage || !canvas) return;
    const ctx = canvas.getContext("2d", { alpha: true });
    if (!ctx) return;

    const DISTS = ["laplace", "normal", "mixture", "student-t", "dirichlet"];

    let seed = 17490323;
    const rand = () => {
      seed = (seed + 0x6d2b79f5) | 0;
      let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };

    const compact = window.innerWidth < 640;
    const RINGS = compact ? 26 : 32;
    const NS = 1 + 6 * RINGS + (3 * RINGS * (RINGS - 1)) / 2;
    const NH = compact ? 240 : 380;
    const N = NS + NH;
    const FY = -0.52;

    const sprites = [
      ["#fff8ea", "#f3cd92", "rgba(231,188,137,0.22)"],
      ["#f5d29c", "#d8a66c", "rgba(216,166,108,0.20)"],
      ["#c4faf5", "#64c5be", "rgba(100,197,190,0.22)"],
      ["#c9f8e2", "#7ac4a2", "rgba(122,196,162,0.22)"],
      ["#a8cde0", "#4d859c", "rgba(77,133,156,0.18)"],
    ].map(([c0, c1, c2]) => {
      const c = document.createElement("canvas");
      c.width = c.height = 48;
      const g = c.getContext("2d");
      const gr = g.createRadialGradient(24, 24, 0, 24, 24, 24);
      gr.addColorStop(0, c0);
      gr.addColorStop(0.14, c1);
      gr.addColorStop(0.4, c2);
      gr.addColorStop(1, "rgba(0,0,0,0)");
      g.fillStyle = gr;
      g.fillRect(0, 0, 48, 48);
      return c;
    });

    const pPhase = new Float32Array(N);
    const pHash = new Float32Array(N);
    const pWave = new Float32Array(N);
    for (let i = 0; i < N; i += 1) {
      pPhase[i] = rand() * TAU;
      pHash[i] = rand();
    }

    const mk = () => ({
      x: new Float32Array(N),
      y: new Float32Array(N),
      z: new Float32Array(N),
      s: new Float32Array(N),
      a: new Float32Array(N),
      c: new Uint8Array(N),
    });

    const put = (st, i, x, y, z, c, s, a) => {
      st.x[i] = x;
      st.y[i] = y;
      st.z[i] = z;
      st.c[i] = c;
      st.s[i] = s;
      st.a[i] = a;
    };

    const polar = (fn, hfn, wave) => {
      const st = mk();
      fn(st, 0, 0, 0, -1);
      if (wave) pWave[0] = 0;
      let i = 1;
      for (let ri = 0; ri < RINGS; ri += 1) {
        const rf = (ri + 1) / RINGS;
        const segs = 6 + ri * 3;
        for (let si = 0; si < segs; si += 1) {
          fn(st, i, rf, (si / segs) * TAU + (ri % 2) * (PI / segs), ri);
          if (wave) pWave[i] = rf;
          i += 1;
        }
      }
      for (let k = 0; k < NH; k += 1) {
        const w = hfn(st, i);
        if (wave) pWave[i] = w;
        i += 1;
      }
      return st;
    };

    /* 1. Laplace (1749) */
    const stLaplace = polar(
      (st, i, rf, ang, ri) => {
        if (ri < 0) return put(st, i, 0, FY + 1.72, 0, 0, 1.45, 0.92);
        const r = 1.68 * pow(rf, 1.08);
        const h = 1.72 * exp(-2.1 * r);
        const rd = abs(cos(2 * ang)) > 0.955;
        const col = rf < 0.2 ? 0 : rf < 0.56 || (rd && rf < 0.82) ? (rd ? 0 : 1) : rf < 0.8 ? 2 : 4;
        put(st, i, r * cos(ang), FY + h, r * sin(ang), col, rf < 0.2 ? 1.18 : rd ? 1.12 : rf < 0.65 ? 0.94 : 0.78, rf < 0.2 ? 0.84 : rd ? 0.8 : 0.74 - rf * 0.34);
      },
      (st, i) => {
        const r = min(1.85, -0.45 * log(max(0.015, rand())));
        const ang = rand() * TAU;
        put(st, i, r * cos(ang), FY + 1.72 * exp(-2.1 * r) * (0.28 + 0.92 * rand()) + 0.05, r * sin(ang), r < 0.55 ? 0 : r < 1.1 ? 1 : 2, 0.7 + rand() * 0.65, 0.38 + rand() * 0.42);
        return min(1, r / 1.7);
      },
      true
    );

    /* 2. Bivariate Normal + 94% HDI belt */
    const nRot = 0.54;
    const nCr = cos(nRot);
    const nSr = sin(nRot);
    const hdiR = round(RINGS * 0.58);
    const stNormal = polar(
      (st, i, rf, ang, ri) => {
        if (ri < 0) return put(st, i, 0, FY + 1.5, 0, 2, 1.32, 0.88);
        const u = 1.64 * rf * cos(ang);
        const v = 0.94 * rf * sin(ang);
        const h = 1.5 * exp(-2.45 * rf * rf);
        const hd = ri === hdiR;
        put(st, i, u * nCr - v * nSr, FY + h + (hd ? 0.025 : 0), u * nSr + v * nCr, hd ? 0 : rf < 0.74 ? 2 : 4, hd ? 1.36 : rf < 0.25 ? 1.06 : 0.9, hd ? 0.94 : 0.78 - rf * 0.36);
      },
      (st, i) => {
        const mag = min(2.5, sqrt(-2 * log(max(1e-4, rand()))));
        const ang = rand() * TAU;
        const u = 0.62 * mag * cos(ang);
        const v = 0.36 * mag * sin(ang);
        const h = 1.5 * exp(-2.45 * ((u / 1.64) ** 2 + (v / 0.94) ** 2));
        put(st, i, u * nCr - v * nSr, FY + h * (0.35 + 0.78 * rand()) + 0.04, u * nSr + v * nCr, mag > 1.72 && mag < 2.06 ? 1 : 2, 0.7 + rand() * 0.6, 0.38 + rand() * 0.42);
        return 0;
      },
      false
    );

    /* 3. Gaussian Mixture (bimodal saddle on phyllotaxis spiral) */
    const stMix = mk();
    const mixH = (x, z) => [
      1.5 * exp(-((x + 0.58) ** 2 + (z + 0.16) ** 2) / 0.28),
      1.24 * exp(-((x - 0.6) ** 2 + (z - 0.18) ** 2) / 0.24),
    ];
    for (let i = 0; i < NS; i += 1) {
      const r = 1.64 * sqrt((i + 0.5) / NS);
      const ang = i * 2.399963229728653;
      const x = r * cos(ang);
      const z = r * sin(ang);
      const [h1, h2] = mixH(x, z);
      const h = h1 + h2;
      const col = h > 0.2 ? (h1 >= h2 ? (h1 > 0.94 ? 0 : 1) : h2 > 0.76 ? 2 : 3) : 4;
      put(stMix, i, x, FY + h, z, col, h > 0.2 ? 0.86 + min(0.38, h * 0.24) : 0.74, h > 0.2 ? 0.5 + min(0.36, h * 0.26) : 0.36);
    }
    for (let k = 0; k < NH; k += 1) {
      const f = rand() < 0.58;
      const mag = min(2.2, sqrt(-2 * log(max(1e-4, rand()))));
      const ang = rand() * TAU;
      const x = (f ? -0.58 : 0.6) + (f ? 0.42 : 0.38) * mag * cos(ang);
      const z = (f ? -0.16 : 0.18) + (f ? 0.42 : 0.38) * mag * sin(ang);
      const [h1, h2] = mixH(x, z);
      put(stMix, NS + k, x, FY + (h1 + h2) * (0.4 + 0.76 * rand()) + 0.05, z, f ? 0 : 2, 0.72 + rand() * 0.6, 0.4 + rand() * 0.42);
    }

    /* 4. Student-t (nu = 2.4, heavy tails) */
    const stT = polar(
      (st, i, rf, ang, ri) => {
        if (ri < 0) return put(st, i, 0, FY + 1.68, 0, 0, 1.4, 0.9);
        const r = 2.06 * pow(rf, 1.38);
        const h = 1.68 * pow(1 + (r * r) / 0.48, -2.2);
        const a2 = ang + rf * 0.48;
        put(st, i, r * cos(a2), FY + h, r * sin(a2), rf < 0.22 ? 0 : rf < 0.48 ? 1 : rf < 0.74 ? 2 : 4, rf < 0.24 ? 1.14 : rf < 0.5 ? 0.98 : 0.82, rf < 0.24 ? 0.84 : rf < 0.5 ? 0.72 : 0.56 - rf * 0.16);
      },
      (st, i) => {
        const u = max(0.035, rand());
        const r = min(2.26, 0.36 * sqrt(2.4 * (pow(u, -2 / 2.4) - 1)));
        const ang = rand() * TAU;
        const h = 1.68 * pow(1 + (r * r) / 0.48, -2.2);
        put(st, i, r * cos(ang), FY + h * (0.35 + 0.82 * rand()) + (r > 1.3 ? 0.04 + rand() * 0.12 : 0.03), r * sin(ang), r < 0.52 ? 0 : r < 1.15 ? 2 : 4, r > 1.4 ? 1.02 + rand() * 0.45 : 0.74 + rand() * 0.55, r > 1.4 ? 0.52 + rand() * 0.34 : 0.42 + rand() * 0.4);
        return 0;
      },
      false
    );

    /* 5. Dirichlet Simplex */
    const stDir = mk();
    const sR = 1.74;
    const v0 = [0, -sR];
    const v1 = [sR * cos(PI / 6), sR * sin(PI / 6)];
    const v2 = [-v1[0], v1[1]];
    const pkD = pow(3.2 / 5.9, 3.2) * pow(1.7 / 5.9, 1.7) * (1 / 5.9);
    const evD = (a, b, c) => (a <= 0 || b <= 0 || c <= 0 ? 0 : (pow(a, 3.2) * pow(b, 1.7) * c) / pkD);
    const M = floor((sqrt(8 * NS + 1) - 1) / 2);
    let di = 0;
    for (let i = 0; i < M; i += 1) {
      for (let j = 0; j < M - i; j += 1) {
        const w1 = i / (M - 1);
        const w2 = j / (M - 1);
        const w3 = max(0, 1 - w1 - w2);
        const d = evD(w1, w2, w3);
        const ed = i === 0 || j === 0 || i + j === M - 1;
        put(stDir, di, w1 * v0[0] + w2 * v1[0] + w3 * v2[0], FY + 1.52 * d, w1 * v0[1] + w2 * v1[1] + w3 * v2[1], ed ? 3 : d > 0.62 ? 0 : d > 0.24 ? 1 : d > 0.05 ? 2 : 3, ed ? 1.05 : d > 0.4 ? 1.12 : 0.84, ed ? 0.82 : d > 0.4 ? 0.84 : 0.36 + d * 0.56);
        di += 1;
      }
    }
    const edg = [[v0, v1], [v1, v2], [v2, v0]];
    while (di < NS) {
      const [a, b] = edg[di % 3];
      const t = rand();
      put(stDir, di, a[0] + (b[0] - a[0]) * t, FY, a[1] + (b[1] - a[1]) * t, 3, 1.08, 0.84);
      di += 1;
    }
    for (let k = 0; k < NH; k += 1) {
      let u = rand();
      let v = rand();
      if (u + v > 1) {
        u = 1 - u;
        v = 1 - v;
      }
      const w3 = 1 - u - v;
      const d = evD(u, v, w3);
      put(stDir, NS + k, u * v0[0] + v * v1[0] + w3 * v2[0], FY + 1.52 * d * (0.45 + 0.72 * rand()) + 0.05, u * v0[1] + v * v1[1] + w3 * v2[1], d > 0.42 ? 0 : d > 0.12 ? 2 : 3, 0.72 + rand() * 0.6, 0.38 + d * 0.48);
    }

    const states = [stLaplace, stNormal, stMix, stT, stDir];
    const DWELL = 5400;
    const MORPH_SETTLE = 2200;
    const TRAIL_RGB = ["248,224,180", "224,174,114", "118,214,206", "134,212,178", "106,162,188"];

    /* Coherent spiral-ribbon target permutations so every transition flows visibly across 3D space */
    const perms = states.map((_, d) => {
      const p = new Uint16Array(N);
      const stride = [1, 79, 137, 211, 313][d];
      const offset = d * 193;
      for (let i = 0; i < NS; i += 1) {
        p[i] = d === 0 ? i : (i * stride + offset) % NS;
      }
      for (let k = 0; k < NH; k += 1) {
        p[NS + k] = NS + ((k * 37 + d * 89) % NH);
      }
      return p;
    });

    /* Live per-particle 3D physics state (position, velocity, colour/size/alpha, previous screen xy) */
    const pxA = new Float32Array(stLaplace.x);
    const pyA = new Float32Array(stLaplace.y);
    const pzA = new Float32Array(stLaplace.z);
    const vxA = new Float32Array(N);
    const vyA = new Float32Array(N);
    const vzA = new Float32Array(N);
    const psA = new Float32Array(stLaplace.s);
    const paA = new Float32Array(stLaplace.a);
    const pcFrom = new Uint8Array(stLaplace.c);
    const pcTo = new Uint8Array(stLaplace.c);
    const pDelay = new Float32Array(N);
    const pSpring = new Float32Array(N);
    const prevSX = new Float32Array(N);
    const prevSY = new Float32Array(N);
    const hasPrev = new Uint8Array(N);

    for (let i = 0; i < N; i += 1) {
      pSpring[i] = 11.5 + pHash[i] * 5.2;
    }

    let cur = 0, mElapsed = MORPH_SETTLE, dT = 2000, vis = true, raf = null, prevTs = 0, sim = 0;
    let yaw = 0.42, pitch = 0.44, hYaw = 0, hPitch = 0, dVel = 0, drag = false, moved = false, sx = 0, sy = 0, lx = 0, ly = 0;
    let vw = 560, vh = 442;
    let prevDist = 0;
    let swirlDir = 1;

    const resize = () => {
      const r = stage.getBoundingClientRect();
      if (r.width < 10 || r.height < 10) return;
      vw = r.width;
      vh = r.height;
      const dpr = min(window.devicePixelRatio || 1, 2);
      canvas.width = round(vw * dpr);
      canvas.height = round(vh * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      hasPrev.fill(0);
    };

    const setDistAttr = (i) => {
      root.dataset.dist = DISTS[i];
    };

    const morphTo = (t) => {
      const d = ((t % DISTS.length) + DISTS.length) % DISTS.length;
      if (d === cur && mElapsed >= MORPH_SETTLE * 0.6) {
        dT = 0;
        return;
      }
      prevDist = cur;
      cur = d;
      mElapsed = 0;
      dT = 0;
      swirlDir = -swirlDir;

      const gentle = noMotion() ? 0.45 : 1;
      const tgt = states[d];
      const pm = perms[d];
      for (let i = 0; i < N; i += 1) {
        const ti = pm[i];
        pcFrom[i] = pcTo[i];
        pcTo[i] = tgt.c[ti];
        /* Radially staggered launch wave + helical 3D impulse burst */
        pDelay[i] = pWave[i] * 0.34 + pHash[i] * 0.14;
        const x = pxA[i];
        const z = pzA[i];
        const rad = hypot(x, z) + 0.08;
        const tx = -z / rad;
        const tz = x / rad;
        const swirlKick = (2.1 + 1.6 * pHash[i]) * swirlDir * gentle;
        const outKick = (0.75 + 0.65 * pWave[i]) * gentle;
        vxA[i] += (tx * swirlKick + (x / rad) * outKick);
        vzA[i] += (tz * swirlKick + (z / rad) * outKick);
        vyA[i] += (0.85 + 1.15 * sin(pPhase[i])) * gentle;
      }

      setDistAttr(d);
    };

    const guides = (id, al, cy, syv, cp, sp, cx, cyS, foc, cam) => {
      if (al <= 0.01) return;
      const rgba = (rgb, a) => `rgba(${rgb},${(a * al).toFixed(3)})`;
      const prj = (x, y, z) => {
        const x1 = x * cy - z * syv;
        const z1 = x * syv + z * cy;
        const dep = cam - y * sp + z1 * cp;
        if (dep <= 0.4) return null;
        const sc = foc / dep;
        return [cx + x1 * sc, cyS - (y * cp + z1 * sp) * sc];
      };
      const line = (pts, col, cl) => {
        ctx.beginPath();
        let ok = false;
        for (let i = 0; i < pts.length; i += 1) {
          const p = prj(pts[i][0], FY, pts[i][1]);
          if (!p) continue;
          if (!ok) {
            ctx.moveTo(p[0], p[1]);
            ok = true;
          } else ctx.lineTo(p[0], p[1]);
        }
        if (cl) ctx.closePath();
        ctx.strokeStyle = col;
        ctx.stroke();
      };
      const ring = (rx, rz, rot, ox, oz, n) => {
        const cr = cos(rot), sr = sin(rot), o = [];
        for (let i = 0; i <= n; i += 1) {
          const a = (i / n) * TAU, u = rx * cos(a), v = rz * sin(a);
          o.push([ox + u * cr - v * sr, oz + u * sr + v * cr]);
        }
        return o;
      };
      ctx.save();
      ctx.lineWidth = 1;
      if (id === "dirichlet") {
        line([v0, v1, v2], rgba("122,196,162", 0.3), true);
        line([v0, [(v1[0] + v2[0]) * 0.5, (v1[1] + v2[1]) * 0.5]], rgba("122,196,162", 0.1), false);
        line([v1, [(v0[0] + v2[0]) * 0.5, (v0[1] + v2[1]) * 0.5]], rgba("122,196,162", 0.1), false);
        line([v2, [(v0[0] + v1[0]) * 0.5, (v0[1] + v1[1]) * 0.5]], rgba("122,196,162", 0.1), false);
      } else if (id === "normal") {
        line(ring(1.64, 0.94, nRot, 0, 0, 56), rgba("100,197,190", 0.16), true);
        line(ring(0.95, 0.55, nRot, 0, 0, 48), rgba("231,188,137", 0.3), true);
        line([[-1.8 * nCr, -1.8 * nSr], [1.8 * nCr, 1.8 * nSr]], rgba("218,229,236", 0.08), false);
      } else if (id === "mixture") {
        line(ring(0.92, 0.92, 0, -0.58, -0.16, 44), rgba("216,166,108", 0.18), true);
        line(ring(0.82, 0.82, 0, 0.6, 0.18, 44), rgba("100,197,190", 0.18), true);
        line([[-0.58, -0.16], [0.6, 0.18]], rgba("218,229,236", 0.11), false);
      } else {
        const mr = id === "student-t" ? 2.02 : 1.68;
        line(ring(mr, mr, 0, 0, 0, 64), rgba("218,229,236", 0.12), true);
        line(ring(mr * 0.56, mr * 0.56, 0, 0, 0, 52), rgba("216,166,108", 0.12), true);
        line([[-mr * 1.05, 0], [mr * 1.05, 0]], rgba("218,229,236", 0.07), false);
        line([[0, -mr * 1.05], [0, mr * 1.05]], rgba("218,229,236", 0.07), false);
      }
      if (id === "laplace" || id === "normal" || id === "student-t") {
        const p0 = prj(0, FY, 0);
        const p1 = prj(0, id === "normal" ? 0.98 : 1.22, 0);
        if (p0 && p1) {
          const gr = ctx.createLinearGradient(p0[0], p0[1], p1[0], p1[1]);
          gr.addColorStop(0, "rgba(238,242,244,0)");
          gr.addColorStop(0.55, rgba("238,242,244", 0.15));
          gr.addColorStop(1, rgba("245,210,156", 0.34));
          ctx.beginPath();
          ctx.moveTo(p0[0], p0[1]);
          ctx.lineTo(p1[0], p1[1]);
          ctx.strokeStyle = gr;
          ctx.stroke();
        }
      }
      ctx.restore();
    };

    function draw(dt) {
      sim += dt;
      const calm = noMotion();
      const inFlight = mElapsed < MORPH_SETTLE;
      if (inFlight) mElapsed += dt * 1000;

      if (!inFlight) {
        dT += dt * 1000;
        if (progBar) progBar.style.transform = `scaleX(${min(1, dT / DWELL).toFixed(3)})`;
        if (dT >= DWELL) morphTo(cur + 1);
      } else if (progBar) {
        progBar.style.transform = "scaleX(0)";
      }

      if (!drag) {
        yaw += ((calm ? 0.05 : 0.155) + dVel) * dt;
        dVel *= pow(0.06, dt);
        pitch += (0.44 + hPitch - pitch) * min(1, dt * 4.2);
      }
      const cy = cos(yaw + hYaw);
      const syv = sin(yaw + hYaw);
      const cp = cos(pitch);
      const sp = sin(pitch);
      const cx = vw * 0.5;
      const cyS = vh * 0.55;
      const cam = 5.05;
      const foc = min(vw, vh) * 1.34;

      ctx.clearRect(0, 0, vw, vh);
      const mt = min(1, mElapsed / MORPH_SETTLE);
      if (mt < 1 && prevDist !== cur) {
        guides(DISTS[prevDist], max(0, 1 - mt * 1.9), cy, syv, cp, sp, cx, cyS, foc, cam);
        guides(DISTS[cur], max(0, (mt - 0.3) / 0.7), cy, syv, cp, sp, cx, cyS, foc, cam);
      } else guides(DISTS[cur], 1, cy, syv, cp, sp, cx, cyS, foc, cam);

      const tgt = states[cur];
      const pm = perms[cur];
      const rip = sim * 1.45;
      const elapsedSec = mElapsed * 0.001;
      const stepDt = min(0.035, dt);
      const lerpAttr = min(1, stepDt * 3.8);

      ctx.save();
      ctx.globalCompositeOperation = "lighter";
      ctx.lineCap = "round";

      for (let i = 0; i < N; i += 1) {
        const ti = pm[i];
        let tx = tgt.x[ti];
        let ty = tgt.y[ti];
        let tz = tgt.z[ti];

        if (i >= NS) {
          ty += 0.032 * sin(sim * 0.9 + pPhase[i]);
        } else {
          ty += 0.015 * sin(hypot(tx, tz) * 3.6 - rip);
        }

        if (stepDt > 0) {
          const activeSec = elapsedSec - pDelay[i];
          if (activeSec > 0) {
            /* Critically-damped spring attraction pulls each dot cleanly along a curved 3D trajectory */
            const k = pSpring[i];
            const damp = 2 * sqrt(k) * 0.90;
            vxA[i] += ((tx - pxA[i]) * k - vxA[i] * damp) * stepDt;
            vyA[i] += ((ty - pyA[i]) * k - vyA[i] * damp) * stepDt;
            vzA[i] += ((tz - pzA[i]) * k - vzA[i] * damp) * stepDt;
            pxA[i] += vxA[i] * stepDt;
            pyA[i] += vyA[i] * stepDt;
            pzA[i] += vzA[i] * stepDt;
          } else {
            /* Gentle swirl drift right before this particle's launch wave hits */
            pxA[i] += vxA[i] * stepDt * 0.35;
            pyA[i] += vyA[i] * stepDt * 0.35;
            pzA[i] += vzA[i] * stepDt * 0.35;
            vxA[i] *= 0.95;
            vyA[i] *= 0.95;
            vzA[i] *= 0.95;
          }
          psA[i] += (tgt.s[ti] - psA[i]) * lerpAttr;
          paA[i] += (tgt.a[ti] - paA[i]) * lerpAttr;
        }

        const x1 = pxA[i] * cy - pzA[i] * syv;
        const z1 = pxA[i] * syv + pzA[i] * cy;
        const y2 = pyA[i] * cp + z1 * sp;
        const z2 = -pyA[i] * sp + z1 * cp;
        const dep = cam + z2;
        if (dep <= 0.5) {
          hasPrev[i] = 0;
          continue;
        }
        const sc = foc / dep;
        const sxP = cx + x1 * sc;
        const syP = cyS - y2 * sc;
        if (sxP < -24 || sxP > vw + 24 || syP < -24 || syP > vh + 24) {
          hasPrev[i] = 0;
          continue;
        }

        const df = max(0.34, min(1.22, (cam - z2 * 0.42) / cam));
        let al = paA[i] * df * (df * 0.85 + 0.15);
        if (i >= NS) al *= 0.68 + 0.32 * sin(sim * 1.9 + pPhase[i]);
        const spd3 = hypot(vxA[i], vyA[i], vzA[i]);
        al = max(0.08, min(0.92, al + min(0.22, spd3 * 0.045)));
        const dr = max(1.5, psA[i] * (sc / 132) * (3.35 + min(0.85, spd3 * 0.14)));

        /* Smooth colour cross-fade between source and destination sprite during flight */
        const cBlend = max(0, min(1, (elapsedSec - pDelay[i] - 0.12) / 0.72));
        const colTo = pcTo[i];
        const colFrom = pcFrom[i];

        /* Subtle optical comet-tail motion streaks when particles are flying across space */
        if (hasPrev[i] && spd3 > 0.55) {
          const dsx = sxP - prevSX[i];
          const dsy = syP - prevSY[i];
          const screenSpd = hypot(dsx, dsy);
          if (screenSpd > 1.8 && screenSpd < 95) {
            const tail = min(2.4, 1.15 + screenSpd * 0.06);
            ctx.globalAlpha = 1;
            ctx.lineWidth = max(0.8, dr * 0.24);
            ctx.strokeStyle = `rgba(${TRAIL_RGB[cBlend > 0.5 ? colTo : colFrom]},${min(0.42, al * 0.36).toFixed(3)})`;
            ctx.beginPath();
            ctx.moveTo(sxP - dsx * tail, syP - dsy * tail);
            ctx.lineTo(sxP, syP);
            ctx.stroke();
          }
        }
        prevSX[i] = sxP;
        prevSY[i] = syP;
        hasPrev[i] = 1;

        if (colFrom === colTo || cBlend >= 0.98) {
          ctx.globalAlpha = al;
          ctx.drawImage(sprites[colTo], sxP - dr, syP - dr, dr * 2, dr * 2);
        } else if (cBlend <= 0.02) {
          ctx.globalAlpha = al;
          ctx.drawImage(sprites[colFrom], sxP - dr, syP - dr, dr * 2, dr * 2);
        } else {
          ctx.globalAlpha = al * (1 - cBlend);
          ctx.drawImage(sprites[colFrom], sxP - dr, syP - dr, dr * 2, dr * 2);
          ctx.globalAlpha = al * cBlend;
          ctx.drawImage(sprites[colTo], sxP - dr, syP - dr, dr * 2, dr * 2);
        }
      }
      ctx.restore();
    }

    const tick = (ts) => {
      if (!vis) {
        raf = null;
        return;
      }
      const dt = prevTs ? min(0.05, (ts - prevTs) / 1000) : 0.016;
      prevTs = ts;
      draw(dt);
      raf = requestAnimationFrame(tick);
    };
    const start = () => {
      if (!raf && vis && !document.hidden) {
        prevTs = 0;
        raf = requestAnimationFrame(tick);
      }
    };
    const stop = () => {
      if (raf) {
        cancelAnimationFrame(raf);
        raf = null;
      }
    };

    on(stage, "pointerdown", (e) => {
      if (e.button !== 0 && e.pointerType === "mouse") return;
      drag = true;
      moved = false;
      sx = lx = e.clientX;
      sy = ly = e.clientY;
      stage.classList.add("is-dragging");
      root.classList.add("is-interacted");
      if (stage.setPointerCapture) stage.setPointerCapture(e.pointerId);
    });
    on(stage, "pointermove", (e) => {
      if (drag) {
        const dx = e.clientX - lx;
        const dy = e.clientY - ly;
        lx = e.clientX;
        ly = e.clientY;
        if (hypot(e.clientX - sx, e.clientY - sy) > 6) moved = true;
        yaw += dx * 0.0075;
        dVel = dx * 0.018;
        pitch = max(0.14, min(1.08, pitch + dy * 0.006));
        return;
      }
      const r = stage.getBoundingClientRect();
      if (r.width > 0 && r.height > 0) {
        hYaw = ((e.clientX - r.left) / r.width - 0.5) * 0.28;
        hPitch = ((e.clientY - r.top) / r.height - 0.5) * 0.16;
      }
    });
    const endDrag = () => {
      if (!drag) return;
      drag = false;
      stage.classList.remove("is-dragging");
      if (!moved) morphTo(cur + 1);
    };
    on(stage, "pointerup", endDrag);
    on(stage, "pointercancel", endDrag);
    on(stage, "pointerleave", () => {
      hYaw = hPitch = 0;
    });

    if ("IntersectionObserver" in window) {
      new IntersectionObserver(
        (es) => {
          vis = es[0]?.isIntersecting ?? true;
          if (vis) start();
          else stop();
        },
        { threshold: 0.05 }
      ).observe(root);
    }
    on(document, "visibilitychange", () => (document.hidden ? stop() : start()));
    if ("ResizeObserver" in window) new ResizeObserver(resize).observe(stage);
    else on(window, "resize", resize, { passive: true });

    setDistAttr(0);
    resize();
    draw(0);
    root.classList.add("is-ready");
    start();
  }

  /* ------------------------------------------------------------------
   * 2. Work We Do Discipline Selector (pre-rendered panels, rapid-click safe)
   * ------------------------------------------------------------------ */
  function initDisciplineSelector() {
    const stage = byId("discipline-stage");
    const tabs = Array.from(document.querySelectorAll(".discipline-tab"));
    const panels = Array.from(document.querySelectorAll(".discipline-panel"));
    if (!stage || !tabs.length || !panels.length) return;

    const byKey = new Map(panels.map((p) => [p.dataset.discipline, p]));
    let active = tabs.find((t) => t.getAttribute("aria-selected") === "true")?.dataset.discipline || tabs[0].dataset.discipline;
    let tmr = null, raf = null;

    const show = (id) => panels.forEach((p) => (p.hidden = p.dataset.discipline !== id));
    const pick = (id, focus) => {
      if (!byKey.has(id)) return;
      tabs.forEach((t) => {
        const sel = t.dataset.discipline === id;
        t.setAttribute("aria-selected", String(sel));
        t.tabIndex = sel ? 0 : -1;
        if (sel && focus) t.focus();
      });
      if (id === active && !tmr) return;
      active = id;
      if (tmr) {
        clearTimeout(tmr);
        tmr = null;
      }
      if (raf) {
        cancelAnimationFrame(raf);
        raf = null;
      }
      if (noMotion()) {
        stage.classList.remove("is-leaving", "is-entering");
        return show(id);
      }
      stage.classList.remove("is-entering");
      stage.classList.add("is-leaving");
      tmr = setTimeout(() => {
        tmr = null;
        show(id);
        raf = requestAnimationFrame(() => {
          raf = null;
          stage.classList.remove("is-leaving");
          stage.classList.add("is-entering");
        });
      }, 120);
    };

    tabs.forEach((t, i) => {
      on(t, "click", () => pick(t.dataset.discipline, false));
      on(t, "keydown", (e) => {
        const n = e.key === "ArrowRight" ? (i + 1) % tabs.length : e.key === "ArrowLeft" ? (i - 1 + tabs.length) % tabs.length : e.key === "Home" ? 0 : e.key === "End" ? tabs.length - 1 : null;
        if (n !== null) {
          e.preventDefault();
          pick(tabs[n].dataset.discipline, true);
        }
      });
    });
  }

  /* ------------------------------------------------------------------
   * 3. One-Click Email Copy
   * ------------------------------------------------------------------ */
  function initEmailCopy() {
    const btn = byId("copy-email-btn");
    const status = byId("copy-email-status");
    if (!btn) return;
    const email = btn.dataset.email || "info@1749.io";
    let tmr = null;
    on(btn, "click", async () => {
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
        const a = document.createElement("textarea");
        a.value = email;
        a.setAttribute("readonly", "");
        a.style.cssText = "position:fixed;opacity:0";
        document.body.appendChild(a);
        a.select();
        try {
          ok = document.execCommand("copy");
        } catch {
          ok = false;
        }
        document.body.removeChild(a);
      }
      if (tmr) clearTimeout(tmr);
      if (ok) {
        btn.dataset.copied = "true";
        btn.textContent = "Copied";
        if (status) status.textContent = "Copied info@1749.io to clipboard.";
        tmr = setTimeout(() => {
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
    const links = Array.from(document.querySelectorAll('.site-nav a[href^="#"]'));
    const secs = links
      .map((link) => {
        const id = link.getAttribute("href").slice(1);
        const el = byId(id);
        return el ? { id, el, link } : null;
      })
      .filter(Boolean);
    if (!secs.length) return;
    let tick = false;
    const upd = () => {
      tick = false;
      const atEnd = window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 40;
      const py = window.innerHeight * 0.34;
      let act = atEnd ? secs[secs.length - 1] : null;
      if (!act) {
        for (const s of secs) if (s.el.getBoundingClientRect().top <= py) act = s;
      }
      for (const s of secs) {
        if (act && s.id === act.id) s.link.setAttribute("aria-current", "location");
        else s.link.removeAttribute("aria-current");
      }
    };
    const req = () => {
      if (!tick) {
        tick = true;
        requestAnimationFrame(upd);
      }
    };
    on(window, "scroll", req, { passive: true });
    on(window, "resize", req, { passive: true });
    on(window, "hashchange", req);
    upd();
  }

  /* 5. Consent-Gated GA4 (UK PECR / GPC / DNT) */
  function initConsentAnalytics() {
    const b = byId("consent-banner");
    const acc = byId("consent-accept");
    const dec = byId("consent-decline");
    const cfg = byId("cookie-settings-btn");
    if (!b) return;
    const id = (b.dataset.ga4 || "").trim();
    const K = "site_1749_consent";
    const h = location.hostname;
    const prod = h === "1749.io" || h === "www.1749.io";
    const optOut = () =>
      navigator.globalPrivacyControl === true || navigator.doNotTrack === "1" || navigator.doNotTrack === "yes";
    let mem = null, go = false;
    const read = () => {
      if (optOut()) return "denied";
      if (mem) return mem;
      try {
        const v = localStorage.getItem(K);
        return v === "granted" || v === "denied" ? v : null;
      } catch {
        return null;
      }
    };
    const startGa = () => {
      if (!id || go || !prod || read() !== "granted") return;
      go = true;
      window.dataLayer = window.dataLayer || [];
      const g = (window.gtag = function () {
        window.dataLayer.push(arguments);
      });
      g("consent", "default", { analytics_storage: "denied", ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied" });
      g("consent", "update", { analytics_storage: "granted" });
      g("js", new Date());
      g("config", id, { anonymize_ip: true });
      const s = document.createElement("script");
      s.async = true;
      s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(id);
      document.head.appendChild(s);
    };
    const save = (v) => {
      try {
        localStorage.setItem(K, v);
        mem = null;
      } catch {
        mem = v;
      }
      b.hidden = true;
      if (window.gtag) window.gtag("consent", "update", { analytics_storage: v });
      if (v === "granted") startGa();
    };
    const cur = read();
    if (cur === null) b.hidden = false;
    else if (cur === "granted") startGa();
    on(acc, "click", () => save("granted"));
    on(dec, "click", () => save("denied"));
    on(cfg, "click", () => {
      b.hidden = false;
      if (dec) dec.focus();
    });
    on(document, "click", (e) => {
      if (!go || read() !== "granted" || !window.gtag) return;
      const a = e.target?.closest?.("a[href]");
      if (!a) return;
      const href = a.getAttribute("href") || "";
      const sec = a.closest("section,footer,header")?.id || "page";
      if (href.startsWith("mailto:")) return window.gtag("event", "email_click", { link_section: sec });
      if (!/^https?:/i.test(href)) return;
      try {
        const u = new URL(href);
        if (u.hostname !== h) window.gtag("event", "outbound_click", { link_domain: u.hostname, link_url: u.origin + u.pathname, link_section: sec });
      } catch {}
    });
  }

  initDistributionObservatory();
  initDisciplineSelector();
  initEmailCopy();
  initActiveNav();
  initConsentAnalytics();
})();
