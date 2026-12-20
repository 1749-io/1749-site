"""Render a 1200x630 HTML Open Graph card using self-hosted fonts for screenshot capture into site/assets/og-1749.png."""

from __future__ import annotations

import sys
from pathlib import Path

from build_site import ROOT, brand_mark_svg
from charts import render_hero_bayesian_svg


def main() -> None:
    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_site" / "_og-card.html"
    svg = render_hero_bayesian_svg(24)
    mark = brand_mark_svg().replace('width="30" height="30"', 'width="54" height="54"').replace('class="brand-mark" ', "")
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
      padding: 58px 66px;
      display: grid;
      grid-template-columns: 1.04fr 0.96fr;
      gap: 44px;
      align-items: center;
      background:
        radial-gradient(ellipse 680px 480px at 80% 42%, rgba(100,197,190,0.13) 0%, rgba(216,166,108,0.08) 45%, transparent 72%),
        linear-gradient(180deg, #0d1319 0%, #090d11 100%);
    }}
    .frame::after {{
      content: "";
      position: absolute;
      inset: 22px;
      border: 1px solid rgba(216, 166, 108, 0.24);
      border-radius: 18px;
      pointer-events: none;
    }}
    .brand {{
      display: flex;
      align-items: center;
      gap: 16px;
      margin-bottom: 30px;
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
      font-size: 15px;
      color: #d8a66c;
      letter-spacing: 0.1em;
      margin-top: 6px;
    }}
    h1 {{
      font-family: 'Space Grotesk', sans-serif;
      font-size: 41px;
      font-weight: 500;
      line-height: 1.13;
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
      background: linear-gradient(165deg, rgba(20, 29, 37, 0.94) 0%, rgba(12, 18, 24, 0.96) 100%);
      border: 1px solid rgba(218, 229, 236, 0.12);
      border-radius: 18px;
      padding: 20px 22px 18px;
      box-shadow: 0 24px 60px rgba(0, 0, 0, 0.42);
    }}
    .card-head {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 10px;
      font-family: ui-monospace, Consolas, monospace;
      font-size: 12px;
      letter-spacing: 0.09em;
      color: #d8a66c;
    }}
    .pill {{
      color: #d2dce2;
      background: rgba(255,255,255,0.05);
      border: 1px solid rgba(218,229,236,0.1);
      padding: 3px 10px;
      border-radius: 999px;
      letter-spacing: 0;
    }}
    .card svg {{
      width: 100%;
      height: auto;
      display: block;
    }}
  </style>
</head>
<body>
  <div class="frame">
    <div>
      <div class="brand">
        {mark}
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
        <span>LAPLACE &middot; 1749 &middot; PRIOR TO POSTERIOR</span>
        <span class="pill">94% HDI</span>
      </div>
      {svg}
    </div>
  </div>
</body>
</html>
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_doc, encoding="utf-8")
    print(f"Wrote OG preview HTML to {out_path}")


if __name__ == "__main__":
    main()
