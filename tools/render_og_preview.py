"""Render a 1200x630 HTML Open Graph card using self-hosted fonts and the 3D Laplace spire for screenshot capture into site/assets/og-1749.png."""

from __future__ import annotations

import sys
from pathlib import Path

from build_site import ROOT, brand_mark_svg


def main() -> None:
    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_site" / "_og-card.html"
    mark = brand_mark_svg(132, 86, "")
    html_doc = f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
  <meta charset="utf-8">
  <title>1749 Open Graph Card</title>
  <style>
    @font-face {{
      font-family: "Plus Jakarta Sans";
      src: url("/assets/fonts/plus-jakarta-sans.woff2") format("woff2");
      font-weight: 300 700;
      font-display: block;
    }}
    @font-face {{
      font-family: "Space Grotesk";
      src: url("/assets/fonts/space-grotesk.woff2") format("woff2");
      font-weight: 400 700;
      font-display: block;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: 1200px;
      height: 630px;
      overflow: hidden;
      background: #0a0e12;
      color: #eef2f4;
      font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
      -webkit-font-smoothing: antialiased;
    }}
    .frame {{
      position: relative;
      width: 1200px;
      height: 630px;
      padding: 54px 62px;
      display: grid;
      grid-template-columns: 1.05fr 0.95fr;
      gap: 40px;
      align-items: center;
      background:
        radial-gradient(ellipse 680px 500px at 78% 48%, rgba(216,166,108,0.14) 0%, rgba(100,197,190,0.08) 45%, transparent 74%),
        linear-gradient(180deg, #0d1319 0%, #090d11 100%);
    }}
    .frame::after {{
      content: "";
      position: absolute;
      inset: 20px;
      border: 1px solid rgba(216, 166, 108, 0.24);
      border-radius: 18px;
      pointer-events: none;
    }}
    .brand {{
      display: flex;
      align-items: center;
      gap: 20px;
      margin-bottom: 28px;
    }}
    .brand-sep {{
      width: 1px;
      height: 54px;
      background: rgba(218, 229, 236, 0.2);
    }}
    .brand-name {{
      font-family: 'Space Grotesk', sans-serif;
      font-size: 46px;
      font-weight: 600;
      letter-spacing: -0.03em;
      line-height: 1;
    }}
    .domain {{
      font-family: ui-monospace, Consolas, monospace;
      font-size: 14px;
      color: #d8a66c;
      letter-spacing: 0.12em;
      margin-top: 8px;
    }}
    h1 {{
      font-family: 'Space Grotesk', sans-serif;
      font-size: 40px;
      font-weight: 500;
      line-height: 1.14;
      letter-spacing: -0.03em;
      color: #eef2f4;
      margin-bottom: 24px;
    }}
    .sub {{
      font-family: ui-monospace, Consolas, monospace;
      font-size: 14px;
      color: #8fa3b1;
      letter-spacing: 0.06em;
    }}
    .card {{
      position: relative;
      height: 492px;
      background: radial-gradient(ellipse 80% 70% at 50% 50%, rgba(216,166,108,0.14) 0%, rgba(11,16,22,0.94) 68%, #080c10 100%);
      border: 1px solid rgba(218, 229, 236, 0.12);
      border-radius: 20px;
      overflow: hidden;
      box-shadow: 0 24px 60px rgba(0, 0, 0, 0.48);
    }}
    .card-head {{
      position: absolute;
      top: 20px;
      left: 24px;
      right: 24px;
      z-index: 2;
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
    }}
    .kicker {{
      font-family: ui-monospace, Consolas, monospace;
      font-size: 11px;
      letter-spacing: 0.11em;
      text-transform: uppercase;
      color: #e7bc89;
      margin-bottom: 4px;
    }}
    .title {{
      font-family: 'Space Grotesk', sans-serif;
      font-size: 19px;
      font-weight: 500;
      color: #eef2f4;
    }}
    .formula {{
      font-family: ui-monospace, Consolas, monospace;
      font-size: 12px;
      color: #8598a6;
      margin-top: 3px;
    }}
    canvas {{
      width: 100%;
      height: 100%;
      display: block;
    }}
  </style>
</head>
<body>
  <div class="frame">
    <div>
      <div class="brand">
        {mark}
        <span class="brand-sep"></span>
        <div>
          <div class="brand-name">1749</div>
          <div class="domain">1749.IO</div>
        </div>
      </div>
      <h1>Bayesian marketing science, custom analytical software, and grounded AI agents.</h1>
      <div class="sub">SIMBA &middot; ROOM BY ROOM &middot; 1749 LTD.</div>
    </div>
    <div class="card">
      <div class="card-head">
        <div>
          <div class="kicker">01 / 05 &middot; MANIFOLD</div>
          <div class="title">Laplace (1749)</div>
          <div class="formula">p(r) &prop; exp(-r / b) &middot; Cusp spire</div>
        </div>
      </div>
      <canvas id="og-canvas" width="980" height="984"></canvas>
    </div>
  </div>
  <script>
    (function () {{
      const c = document.getElementById("og-canvas");
      const ctx = c.getContext("2d");
      const W = 490, H = 492;
      ctx.scale(2, 2);
      const sprites = [
        ["#fff8ea", "#f3cd92", "rgba(231,188,137,0.22)"],
        ["#f5d29c", "#d8a66c", "rgba(216,166,108,0.20)"],
        ["#c4faf5", "#64c5be", "rgba(100,197,190,0.22)"],
        ["#a8cde0", "#4d859c", "rgba(77,133,156,0.18)"]
      ].map(([c0, c1, c2]) => {{
        const s = document.createElement("canvas");
        s.width = s.height = 48;
        const g = s.getContext("2d");
        const gr = g.createRadialGradient(24, 24, 0, 24, 24, 24);
        gr.addColorStop(0, c0);
        gr.addColorStop(0.14, c1);
        gr.addColorStop(0.4, c2);
        gr.addColorStop(1, "rgba(0,0,0,0)");
        g.fillStyle = gr;
        g.fillRect(0, 0, 48, 48);
        return s;
      }});
      let seed = 17490323;
      const rand = () => {{
        seed = (seed + 0x6d2b79f5) | 0;
        let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
        t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
      }};
      const yaw = 0.46, pitch = 0.44, cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
      const cx = W * 0.5, cyS = H * 0.61, cam = 5.05, foc = W * 1.38, FY = -0.52;
      const prj = (x, y, z) => {{
        const x1 = x * cy - z * sy, z1 = x * sy + z * cy;
        const dep = cam - y * sp + z1 * cp;
        const sc = foc / dep;
        return [cx + x1 * sc, cyS - (y * cp + z1 * sp) * sc, sc, -y * sp + z1 * cp];
      }};
      const ring = (mr, col) => {{
        ctx.beginPath();
        for (let i = 0; i <= 64; i++) {{
          const a = (i / 64) * Math.PI * 2;
          const p = prj(mr * Math.cos(a), FY, mr * Math.sin(a));
          if (i === 0) ctx.moveTo(p[0], p[1]); else ctx.lineTo(p[0], p[1]);
        }}
        ctx.closePath();
        ctx.strokeStyle = col;
        ctx.stroke();
      }};
      ring(1.68, "rgba(218,229,236,0.13)");
      ring(0.94, "rgba(216,166,108,0.14)");
      const p0 = prj(0, FY, 0), p1 = prj(0, 1.24, 0);
      const gr = ctx.createLinearGradient(p0[0], p0[1], p1[0], p1[1]);
      gr.addColorStop(0, "rgba(238,242,244,0)");
      gr.addColorStop(0.55, "rgba(238,242,244,0.16)");
      gr.addColorStop(1, "rgba(245,210,156,0.36)");
      ctx.beginPath(); ctx.moveTo(p0[0], p0[1]); ctx.lineTo(p1[0], p1[1]); ctx.strokeStyle = gr; ctx.stroke();
      ctx.globalCompositeOperation = "lighter";
      const drawPt = (x, y, z, ci, sz, al) => {{
        const [px, py, sc, z2] = prj(x, y, z);
        const df = Math.max(0.34, Math.min(1.22, (cam - z2 * 0.42) / cam));
        const dr = Math.max(1.6, sz * (sc / 132) * 3.5);
        ctx.globalAlpha = Math.max(0.08, Math.min(0.9, al * df * (df * 0.85 + 0.15)));
        ctx.drawImage(sprites[ci], px - dr, py - dr, dr * 2, dr * 2);
      }};
      drawPt(0, FY + 1.72, 0, 0, 1.5, 0.94);
      for (let ri = 0; ri < 32; ri++) {{
        const rf = (ri + 1) / 32, segs = 6 + ri * 3, r = 1.68 * Math.pow(rf, 1.08), h = 1.72 * Math.exp(-2.1 * r);
        for (let si = 0; si < segs; si++) {{
          const ang = (si / segs) * Math.PI * 2 + (ri % 2) * (Math.PI / segs);
          const rd = Math.abs(Math.cos(2 * ang)) > 0.955;
          const col = rf < 0.2 ? 0 : rf < 0.56 || (rd && rf < 0.82) ? (rd ? 0 : 1) : rf < 0.8 ? 2 : 3;
          drawPt(r * Math.cos(ang), FY + h, r * Math.sin(ang), col, rf < 0.2 ? 1.2 : rd ? 1.14 : 0.92, rf < 0.2 ? 0.86 : rd ? 0.82 : 0.74 - rf * 0.34);
        }}
      }}
      for (let k = 0; k < 340; k++) {{
        const r = Math.min(1.85, -0.45 * Math.log(Math.max(0.015, rand()))), ang = rand() * Math.PI * 2;
        drawPt(r * Math.cos(ang), FY + 1.72 * Math.exp(-2.1 * r) * (0.28 + 0.92 * rand()) + 0.05, r * Math.sin(ang), r < 0.55 ? 0 : r < 1.1 ? 1 : 2, 0.7 + rand() * 0.65, 0.38 + rand() * 0.42);
      }}
    }})();
  </script>
</body>
</html>
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_doc, encoding="utf-8")
    print(f"Wrote OG preview HTML to {out_path}")


if __name__ == "__main__":
    main()
