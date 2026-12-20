"""Mathematically computed SVG illustrations and pure-Python OG PNG generator for 1749.io.

Zero external dependencies: Python 3.12 standard library only.
"""

from __future__ import annotations

import math
import struct
import zlib
from pathlib import Path


def _normal_pdf(x: float, mu: float, sigma: float) -> float:
    z = (x - mu) / sigma
    return math.exp(-0.5 * z * z) / (sigma * math.sqrt(2.0 * math.pi))


def _hill(x: float, alpha: float, k: float, gamma: float) -> float:
    if x <= 0.0:
        return 0.0
    xg = x**gamma
    return alpha * xg / (k**gamma + xg)


def _render_icon_pixels(size: int) -> bytearray:
    """Render the 2x2 Swiss-grid 17/49 obsidian-and-brass icon as an RGB bytearray."""
    pixels = bytearray(size * size * 3)

    def blend(px: int, py: int, cr: int, cg: int, cb: int, alpha: float) -> None:
        if 0 <= px < size and 0 <= py < size:
            idx = (py * size + px) * 3
            inv = 1.0 - alpha
            pixels[idx] = int(pixels[idx] * inv + cr * alpha)
            pixels[idx + 1] = int(pixels[idx + 1] * inv + cg * alpha)
            pixels[idx + 2] = int(pixels[idx + 2] * inv + cb * alpha)

    # Background obsidian slate (#0a0e12)
    for y in range(size):
        for x in range(size):
            idx = (y * size + x) * 3
            pixels[idx] = 10
            pixels[idx + 1] = 14
            pixels[idx + 2] = 18

    # Subtle brass inner border frame
    pad = max(1, size // 18)
    for x in range(pad, size - pad):
        blend(x, pad, 216, 166, 108, 0.38)
        blend(x, size - 1 - pad, 216, 166, 108, 0.38)
    for y in range(pad, size - pad):
        blend(pad, y, 216, 166, 108, 0.38)
        blend(size - 1 - pad, y, 216, 166, 108, 0.38)

    # Subtle internal crosshairs dividing the 2x2 grid
    mid = size // 2
    for i in range(pad + 2, size - pad - 2):
        blend(mid, i, 218, 229, 236, 0.08)
        blend(i, mid, 218, 229, 236, 0.08)

    def draw_glyph(ch: str, ox: int, oy: int, sc: int, color: tuple[int, int, int]) -> None:
        cr, cg, cb = color
        glyph = _FONT_5X7[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    for dy in range(sc):
                        for dx in range(sc):
                            blend(ox + gx * sc + dx, oy + gy * sc + dy, cr, cg, cb, 1.0)

    # Crisp 2x2 grid: 1 7 (ivory) over 4 9 (warm brass)
    sc = max(1, int(round(size / 22.0)))
    gw = 5 * sc
    gh = 7 * sc
    c1 = int(size * 0.30) - gw // 2
    c2 = int(size * 0.70) - gw // 2
    r1 = int(size * 0.29) - gh // 2
    r2 = int(size * 0.71) - gh // 2
    ivory = (238, 242, 244)
    brass = (231, 188, 137)
    draw_glyph("1", c1, r1, sc, ivory)
    draw_glyph("7", c2, r1, sc, ivory)
    draw_glyph("4", c1, r2, sc, brass)
    draw_glyph("9", c2, r2, sc, brass)
    return pixels


def generate_apple_touch_png(dest: Path) -> None:
    """Generate a crisp 180x180 PNG apple-touch-icon using Python stdlib."""
    size = 180
    dest.parent.mkdir(parents=True, exist_ok=True)
    _write_png_rgb(dest, size, size, _render_icon_pixels(size))


def generate_favicon_ico(dest: Path) -> None:
    """Generate a standards-compliant 32x32 PNG-in-ICO /favicon.ico using stdlib only."""
    size = 32
    pixels = _render_icon_pixels(size)

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    raw_rows = bytearray()
    stride = size * 3
    for y in range(size):
        raw_rows.append(0)
        raw_rows.extend(pixels[y * stride : (y + 1) * stride])

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    png_bytes = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(bytes(raw_rows), level=9))
        + chunk(b"IEND", b"")
    )

    # ICONDIR (6 bytes) + ICONDIRENTRY (16 bytes) + PNG payload
    ico_header = struct.pack("<HHH", 0, 1, 1)
    ico_entry = struct.pack("<BBBBHHII", size, size, 0, 0, 1, 24, len(png_bytes), 22)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(ico_header + ico_entry + png_bytes)


def render_favicon_svg() -> str:
    """Crisp 2x2 Swiss-grid 17/49 vector monogram for browser tabs (pure paths, zero font dependency)."""
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="1749">
  <rect width="64" height="64" rx="14" fill="#0a0e12"/>
  <rect x="2" y="2" width="60" height="60" rx="12" fill="none" stroke="#d8a66c" stroke-opacity="0.38" stroke-width="1.5"/>
  <line x1="32" y1="10" x2="32" y2="54" stroke="#dbe6ed" stroke-opacity="0.08" stroke-width="1"/>
  <line x1="10" y1="32" x2="54" y2="32" stroke="#dbe6ed" stroke-opacity="0.08" stroke-width="1"/>
  <g fill="none" stroke="#eef2f4" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round">
    <path d="M16.5 18.2 L21.2 14.5 L21.2 28.5"/>
    <path d="M37.5 14.5 L48.2 14.5 L41.5 28.5"/>
  </g>
  <g fill="none" stroke="#e7bc89" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round">
    <path d="M23.5 49.5 L23.5 35.5 L15.5 45.2 L26.2 45.2"/>
    <circle cx="42.8" cy="39.8" r="4.3"/>
    <path d="M47.1 39.8 L47.1 44.6 C47.1 48.1 44.5 49.6 39.6 49.5"/>
  </g>
</svg>
"""


def render_hero_laplace_fallback_svg() -> str:
    """Ultra-light SSR/no-JS fallback showing isometric Laplace contours before Canvas paints."""
    w, h = 560, 442
    cx, cy = 280.0, 272.0
    rings: list[str] = []
    for ri in range(1, 11):
        r = ri / 10.0
        rx = 204.0 * (r ** 1.12)
        ry = rx * 0.40
        lift = 196.0 * math.exp(-2.15 * r * 1.48)
        col = "#e7bc89" if r < 0.52 else "#64c5be"
        op = max(0.16, 0.72 - 0.50 * r)
        rings.append(
            f'<ellipse cx="{cx:.0f}" cy="{cy - lift:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'fill="none" stroke="{col}" stroke-opacity="{op:.2f}" stroke-dasharray="2 5"/>'
        )
    return (
        f'<svg class="dist-fallback" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="Three-dimensional dotted Laplace probability distribution spire">'
        f'{"".join(rings)}'
        f'<circle cx="{cx:.0f}" cy="{cy - 196.0:.0f}" r="3" fill="#fff5e2"/>'
        f"</svg>"
    )


def render_hero_bayesian_svg(n_obs: int = 24) -> str:
    """Exact conjugate Normal-Normal prior-to-posterior SVG (also upgraded live by app.js)."""
    w, h = 560, 320
    pad_l, pad_r, pad_t, pad_b = 42, 24, 34, 48
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b

    x_min, x_max = 0.0, 4.4
    mu0, sigma0 = 1.60, 0.72
    true_theta, sigma_obs = 2.42, 0.86

    # Deterministic synthetic observations whose sample mean converges smoothly to true_theta
    tau0 = 1.0 / (sigma0 * sigma0)
    tau_obs = n_obs / (sigma_obs * sigma_obs)
    # Use slight realistic finite-sample offset for smaller n
    sample_mean = true_theta - 0.14 * math.exp(-n_obs / 18.0) if n_obs > 0 else mu0
    tau_n = tau0 + tau_obs
    sigma_n = 1.0 / math.sqrt(tau_n)
    mu_n = (tau0 * mu0 + tau_obs * sample_mean) / tau_n

    hdi_lo = max(x_min, mu_n - 1.8808 * sigma_n)
    hdi_hi = min(x_max, mu_n + 1.8808 * sigma_n)

    # Fixed vertical scale so narrowing posterior visually rises smoothly as n grows
    y_max = 3.9

    def sx(x: float) -> float:
        return pad_l + (x - x_min) / (x_max - x_min) * plot_w

    def sy(y: float) -> float:
        return pad_t + plot_h - min(y, y_max) / y_max * plot_h

    steps = 56
    prior_pts = []
    post_pts = []
    hdi_pts = []

    for i in range(steps + 1):
        x = x_min + (x_max - x_min) * i / steps
        px = sx(x)
        prior_pts.append(f"{px:.1f},{sy(_normal_pdf(x, mu0, sigma0)):.1f}")
        py = sy(_normal_pdf(x, mu_n, sigma_n))
        post_pts.append(f"{px:.1f},{py:.1f}")
        if hdi_lo <= x <= hdi_hi:
            hdi_pts.append((px, py))

    # Build closed HDI polygon
    hdi_poly_parts = [f"M{sx(hdi_lo):.1f} {sy(0.0):.1f}", f"L{sx(hdi_lo):.1f} {sy(_normal_pdf(hdi_lo, mu_n, sigma_n)):.1f}"]
    for px, py in hdi_pts:
        hdi_poly_parts.append(f"L{px:.1f} {py:.1f}")
    hdi_poly_parts.append(f"L{sx(hdi_hi):.1f} {sy(_normal_pdf(hdi_hi, mu_n, sigma_n)):.1f}")
    hdi_poly_parts.append(f"L{sx(hdi_hi):.1f} {sy(0.0):.1f}Z")
    hdi_path = " ".join(hdi_poly_parts)

    prior_path = "M" + " L".join(prior_pts)
    post_path = "M" + " L".join(post_pts)
    post_area = f"{post_path} L{sx(x_max):.1f},{sy(0.0):.1f} L{sx(x_min):.1f},{sy(0.0):.1f}Z"

    mean_x = sx(mu_n)
    mean_top = sy(_normal_pdf(mu_n, mu_n, sigma_n))
    base_y = sy(0.0)

    # Subtle horizontal gridlines
    grid_lines = []
    for frac in (0.25, 0.5, 0.75, 1.0):
        gy = pad_t + plot_h * (1.0 - frac)
        grid_lines.append(
            f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{w - pad_r}" y2="{gy:.1f}" '
            f'stroke="#dbe6ed" stroke-opacity="0.06"/>'
        )

    # X axis ticks (incremental ROAS / effect size scale)
    x_ticks = []
    for tick in (0.0, 1.0, 2.0, 3.0, 4.0):
        tx = sx(tick)
        x_ticks.append(
            f'<line x1="{tx:.1f}" y1="{base_y:.1f}" x2="{tx:.1f}" y2="{base_y + 5:.1f}" '
            f'stroke="#8496a3" stroke-opacity="0.45"/>'
            f'<text x="{tx:.1f}" y="{base_y + 20:.1f}" text-anchor="middle" '
            f'fill="#8496a3" font-size="10.5">{tick:.1f}x</text>'
        )

    return f"""<svg id="bayes-svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="ui-monospace,Consolas,monospace" role="img" aria-labelledby="bayes-svg-title bayes-svg-desc">
  <title id="bayes-svg-title">Illustrative Bayesian prior to posterior updating diagram</title>
  <desc id="bayes-svg-desc">A dashed prior distribution narrowing into a sharper posterior density with a shaded 94% highest density interval as observations accumulate.</desc>
  <defs>
    <linearGradient id="bayes-post-fill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#d8a66c" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#d8a66c" stop-opacity="0.02"/>
    </linearGradient>
    <linearGradient id="bayes-hdi-fill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#64c5be" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="#64c5be" stop-opacity="0.06"/>
    </linearGradient>
  </defs>
  <g class="bayes-grid">
    {"".join(grid_lines)}
    <line x1="{pad_l}" y1="{base_y:.1f}" x2="{w - pad_r}" y2="{base_y:.1f}" stroke="#8496a3" stroke-opacity="0.32"/>
  </g>
  <path id="bayes-prior-path" d="{prior_path}" fill="none" stroke="#8496a3" stroke-opacity="0.58" stroke-width="1.6" stroke-dasharray="5 5"/>
  <path id="bayes-post-area" d="{post_area}" fill="url(#bayes-post-fill)"/>
  <path id="bayes-hdi-area" d="{hdi_path}" fill="url(#bayes-hdi-fill)"/>
  <line id="bayes-hdi-lo" x1="{sx(hdi_lo):.1f}" y1="{base_y:.1f}" x2="{sx(hdi_lo):.1f}" y2="{sy(_normal_pdf(hdi_lo, mu_n, sigma_n)):.1f}" stroke="#64c5be" stroke-opacity="0.55"/>
  <line id="bayes-hdi-hi" x1="{sx(hdi_hi):.1f}" y1="{base_y:.1f}" x2="{sx(hdi_hi):.1f}" y2="{sy(_normal_pdf(hdi_hi, mu_n, sigma_n)):.1f}" stroke="#64c5be" stroke-opacity="0.55"/>
  <line id="bayes-mean-line" x1="{mean_x:.1f}" y1="{mean_top:.1f}" x2="{mean_x:.1f}" y2="{base_y:.1f}" stroke="#eef2f4" stroke-opacity="0.65" stroke-width="1.2" stroke-dasharray="3 3"/>
  <path id="bayes-post-path" d="{post_path}" fill="none" stroke="#e5bc8a" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
  <circle id="bayes-mean-dot" cx="{mean_x:.1f}" cy="{mean_top:.1f}" r="3.8" fill="#eef2f4" stroke="#0a0e12" stroke-width="1.5"/>
  <g id="bayes-hdi-bracket">
    <line id="bayes-hdi-bar" x1="{sx(hdi_lo):.1f}" y1="{base_y + 34:.1f}" x2="{sx(hdi_hi):.1f}" y2="{base_y + 34:.1f}" stroke="#64c5be" stroke-width="2" stroke-linecap="round"/>
    <text id="bayes-hdi-caption" x="{mean_x:.1f}" y="{base_y + 45:.1f}" text-anchor="middle" fill="#64c5be" font-size="9.5">94% HDI</text>
  </g>
  <g class="bayes-axes">{"".join(x_ticks)}</g>
  <g font-size="10" fill="#8496a3">
    <line x1="{pad_l}" y1="16" x2="{pad_l + 18}" y2="16" stroke="#8496a3" stroke-opacity="0.65" stroke-width="1.6" stroke-dasharray="4 4"/>
    <text x="{pad_l + 24}" y="19.5">Prior</text>
    <line x1="{pad_l + 78}" y1="16" x2="{pad_l + 96}" y2="16" stroke="#e5bc8a" stroke-width="2.4"/>
    <text x="{pad_l + 102}" y="19.5" fill="#d4dee4">Posterior</text>
    <rect x="{pad_l + 178}" y="11.5" width="12" height="8" rx="1.5" fill="#64c5be" fill-opacity="0.38" stroke="#64c5be" stroke-opacity="0.65" stroke-width="0.8"/>
    <text x="{pad_l + 196}" y="19.5" fill="#9bc9c6">94% HDI</text>
    <text x="{w - pad_r}" y="19.5" text-anchor="end" fill="#8496a3">Illustrative update</text>
  </g>
</svg>"""


def render_simba_curve_svg() -> str:
    """Mathematically exact Hill saturation response curve with 94% HDI band for Simba card."""
    w, h = 800, 360
    pad_l, pad_r, pad_t, pad_b = 64, 42, 48, 56
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b

    x_max = 120.0  # Spend (£k / week)
    y_max = 360.0  # Incremental contribution (£k / week)

    # Median & 94% HDI Hill parameters
    alpha_med, k_med, g_med = 310.0, 46.0, 1.85
    alpha_hi, k_hi, g_hi = 342.0, 41.0, 1.75
    alpha_lo, k_lo, g_lo = 278.0, 52.0, 1.95

    def sx(x: float) -> float:
        return pad_l + (x / x_max) * plot_w

    def sy(y: float) -> float:
        return pad_t + plot_h - (y / y_max) * plot_h

    steps = 44
    med_pts = []
    hi_pts = []
    lo_pts = []
    for i in range(steps + 1):
        x = x_max * i / steps
        px = sx(x)
        med_pts.append((px, sy(_hill(x, alpha_med, k_med, g_med))))
        hi_pts.append((px, sy(_hill(x, alpha_hi, k_hi, g_hi))))
        lo_pts.append((px, sy(_hill(x, alpha_lo, k_lo, g_lo))))

    med_d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in med_pts)
    band_d = (
        "M"
        + " L".join(f"{x:.1f},{y:.1f}" for x, y in hi_pts)
        + " L"
        + " L".join(f"{x:.1f},{y:.1f}" for x, y in reversed(lo_pts))
        + "Z"
    )

    # Exact 50% saturation intersection at x = k_med -> y = alpha_med / 2
    kx = sx(k_med)
    ky = sy(alpha_med * 0.5)

    # Operating spend point at x = 68
    op_x = 68.0
    op_y = _hill(op_x, alpha_med, k_med, g_med)
    op_px, op_py = sx(op_x), sy(op_y)

    # Gridlines
    grid = []
    for yv in (90, 180, 270, 360):
        gy = sy(yv)
        grid.append(
            f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{w - pad_r}" y2="{gy:.1f}" stroke="#80d3cc" stroke-opacity="0.09"/>'
        )
    for xv in (0, 30, 60, 90, 120):
        gx = sx(xv)
        grid.append(
            f'<line x1="{gx:.1f}" y1="{pad_t}" x2="{gx:.1f}" y2="{h - pad_b}" stroke="#80d3cc" stroke-opacity="0.06"/>'
            f'<text x="{gx:.1f}" y="{h - pad_b + 22}" text-anchor="middle" fill="#8ba7ad" font-size="11">{xv}k</text>'
        )

    return f"""<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" class="project-art-svg" font-family="ui-monospace,Consolas,monospace" role="img" aria-label="Illustrative Bayesian Hill saturation response curve with 94% highest density interval">
  <defs>
    <linearGradient id="simba-bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0f262e"/>
      <stop offset="100%" stop-color="#0a181e"/>
    </linearGradient>
    <linearGradient id="simba-band" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#64c5be" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#64c5be" stop-opacity="0.06"/>
    </linearGradient>
  </defs>
  <rect width="{w}" height="{h}" fill="url(#simba-bg)"/>
  {"".join(grid)}
  <line x1="{pad_l}" y1="{h - pad_b}" x2="{w - pad_r}" y2="{h - pad_b}" stroke="#80d3cc" stroke-opacity="0.32" stroke-width="1.2"/>
  <line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{h - pad_b}" stroke="#80d3cc" stroke-opacity="0.22" stroke-width="1.2"/>
  <path d="{band_d}" fill="url(#simba-band)"/>
  <path d="{med_d}" fill="none" stroke="#6ad1c9" stroke-width="2.6" stroke-linecap="round"/>
  <line x1="{pad_l}" y1="{ky:.1f}" x2="{kx:.1f}" y2="{ky:.1f}" stroke="#9bc4c7" stroke-opacity="0.48" stroke-width="1.1" stroke-dasharray="4 4"/>
  <line x1="{kx:.1f}" y1="{ky:.1f}" x2="{kx:.1f}" y2="{h - pad_b}" stroke="#9bc4c7" stroke-opacity="0.48" stroke-width="1.1" stroke-dasharray="4 4"/>
  <circle cx="{kx:.1f}" cy="{ky:.1f}" r="4" fill="#0f262e" stroke="#9bc4c7" stroke-width="1.8"/>
  <text x="{kx + 12:.1f}" y="{ky + 18:.1f}" fill="#b9d6da" font-size="12.5">50% saturation (K)</text>
  <line x1="{op_px:.1f}" y1="{op_py:.1f}" x2="{op_px:.1f}" y2="{h - pad_b}" stroke="#d8a66c" stroke-opacity="0.58" stroke-width="1.2" stroke-dasharray="3 3"/>
  <circle cx="{op_px:.1f}" cy="{op_py:.1f}" r="5.5" fill="#d8a66c" stroke="#0c1e24" stroke-width="2"/>
  <rect x="{op_px + 12:.1f}" y="{op_py - 32:.1f}" width="176" height="44" rx="6" fill="#132d36" fill-opacity="0.94" stroke="#64c5be" stroke-opacity="0.32"/>
  <text x="{op_px + 22:.1f}" y="{op_py - 13:.1f}" fill="#eaf5f6" font-size="12">Optimal spend band</text>
  <text x="{op_px + 22:.1f}" y="{op_py + 4:.1f}" fill="#84d2cc" font-size="11.5">94% HDI calibrated</text>
  <text x="{pad_l}" y="28" fill="#d3e8e9" font-size="12.5" letter-spacing="0.06em">BAYESIAN RESPONSE CURVE · ILLUSTRATIVE</text>
  <text x="{w - pad_r}" y="28" text-anchor="end" fill="#99b6bc" font-size="12">PyMC-Marketing · 94% HDI</text>
  <text x="{w - pad_r}" y="{h - 14}" text-anchor="end" fill="#99b6bc" font-size="11.5">Weekly channel spend</text>
  <text x="{pad_l - 12}" y="{pad_t + 6}" text-anchor="end" fill="#99b6bc" font-size="11.5">Return</text>
</svg>"""


def render_roombyroom_plan_svg() -> str:
    """True-to-scale millimetre architectural floorplan schematic for Room by Room card."""
    w, h = 800, 360
    # Room envelope: 4200 mm x 3000 mm at 0.088 px/mm -> 369.6 px x 264 px? Keep clean margin
    scale = 0.072  # 1 mm = 0.072 px -> 4600 mm = 331.2 px, 3100 mm = 223.2 px
    room_w_mm = 4600
    room_h_mm = 3100
    ox, oy = 112.0, 68.0
    rw = room_w_mm * scale
    rh = room_h_mm * scale
    wall = 11.0

    # Door on left wall near bottom: 826 mm leaf opening inward right
    door_w = 826 * scale
    door_hinge_x = ox
    door_hinge_y = oy + rh - 240 * scale
    door_open_x = door_hinge_x + door_w
    door_top_y = door_hinge_y - door_w

    # Furniture footprints (exact mm)
    # Dining / work table: 1800 x 900 mm placed cleanly with >= 950 mm walk clearance around
    tbl_x = ox + 1720 * scale
    tbl_y = oy + 960 * scale
    tbl_w = 1750 * scale
    tbl_h = 900 * scale

    # Built-in shelving along north wall: 2800 x 380 mm
    sh_x = ox + 1400 * scale
    sh_y = oy + 40 * scale
    sh_w = 2750 * scale
    sh_h = 360 * scale

    # South window reveal (2000 mm wide)
    win_x = ox + 1500 * scale
    win_w = 2100 * scale

    # Clear walking path (900 mm clearance corridor verified)
    path_x1 = ox + 520 * scale
    path_y1 = door_hinge_y - 360 * scale
    path_x2 = ox + 1120 * scale
    path_y2 = oy + 1410 * scale
    path_x3 = ox + 1120 * scale
    path_y3 = oy + 2520 * scale
    path_x4 = ox + 3650 * scale
    path_y4 = oy + 2520 * scale

    # Right-hand verification checklist panel
    px = 496
    py = 68

    return f"""<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" class="project-art-svg" font-family="ui-monospace,Consolas,monospace" role="img" aria-label="Illustrative millimetre architectural floorplan with verified door swing and walking clearance">
  <defs>
    <linearGradient id="rbr-bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#11241f"/>
      <stop offset="100%" stop-color="#0b1714"/>
    </linearGradient>
    <pattern id="rbr-grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M32 0H0V32" fill="none" stroke="#7ac4a2" stroke-opacity="0.045"/>
    </pattern>
  </defs>
  <rect width="{w}" height="{h}" fill="url(#rbr-bg)"/>
  <rect width="{w}" height="{h}" fill="url(#rbr-grid)"/>
  <text x="44" y="30" fill="#d8eadf" font-size="12.5" letter-spacing="0.06em">VERIFIED FLOORPLAN · MILLIMETRE GEOMETRY</text>
  <text x="{w - 42}" y="30" text-anchor="end" fill="#9ab9ab" font-size="12">FreeCAD · Shapely · IFC4</text>
  <rect x="{ox - wall:.1f}" y="{oy - wall:.1f}" width="{rw + 2 * wall:.1f}" height="{rh + 2 * wall:.1f}" fill="#17342b" stroke="#7ac4a2" stroke-opacity="0.45" stroke-width="1.2"/>
  <rect x="{ox:.1f}" y="{oy:.1f}" width="{rw:.1f}" height="{rh:.1f}" fill="#0d1d18" stroke="#7ac4a2" stroke-opacity="0.72" stroke-width="1.4"/>
  <rect x="{win_x:.1f}" y="{oy + rh:.1f}" width="{win_w:.1f}" height="{wall:.1f}" fill="#0b1714"/>
  <line x1="{win_x:.1f}" y1="{oy + rh + 3.5:.1f}" x2="{win_x + win_w:.1f}" y2="{oy + rh + 3.5:.1f}" stroke="#d8a66c" stroke-width="1.8"/>
  <line x1="{win_x:.1f}" y1="{oy + rh + 7.5:.1f}" x2="{win_x + win_w:.1f}" y2="{oy + rh + 7.5:.1f}" stroke="#d8a66c" stroke-opacity="0.65" stroke-width="1.2"/>
  <line x1="{win_x + win_w * 0.25:.1f}" y1="{oy + rh + 24:.1f}" x2="{win_x + win_w * 0.25:.1f}" y2="{oy + rh - 18:.1f}" stroke="#d8a66c" stroke-opacity="0.55" stroke-width="1.2" stroke-dasharray="3 3"/>
  <line x1="{win_x + win_w * 0.75:.1f}" y1="{oy + rh + 24:.1f}" x2="{win_x + win_w * 0.75:.1f}" y2="{oy + rh - 18:.1f}" stroke="#d8a66c" stroke-opacity="0.55" stroke-width="1.2" stroke-dasharray="3 3"/>
  <rect x="{ox - wall:.1f}" y="{door_top_y:.1f}" width="{wall + 1:.1f}" height="{door_w:.1f}" fill="#0d1d18"/>
  <path d="M{door_hinge_x:.1f} {door_top_y:.1f} A{door_w:.1f} {door_w:.1f} 0 0 1 {door_open_x:.1f} {door_hinge_y:.1f}" fill="#7ac4a2" fill-opacity="0.09" stroke="#7ac4a2" stroke-opacity="0.72" stroke-width="1.3" stroke-dasharray="4 3"/>
  <line x1="{door_hinge_x:.1f}" y1="{door_hinge_y:.1f}" x2="{door_open_x:.1f}" y2="{door_hinge_y:.1f}" stroke="#d8eadf" stroke-width="2.2" stroke-linecap="round"/>
  <rect x="{sh_x:.1f}" y="{sh_y:.1f}" width="{sh_w:.1f}" height="{sh_h:.1f}" rx="2" fill="#17372d" stroke="#7ac4a2" stroke-opacity="0.5" stroke-width="1.1"/>
  <rect x="{tbl_x:.1f}" y="{tbl_y:.1f}" width="{tbl_w:.1f}" height="{tbl_h:.1f}" rx="4" fill="#1b3a30" stroke="#9ad6ba" stroke-opacity="0.65" stroke-width="1.2"/>
  <text x="{tbl_x + tbl_w * 0.5:.1f}" y="{tbl_y + tbl_h * 0.5 + 3.5:.1f}" text-anchor="middle" fill="#b4d5c6" font-size="9.5">1750 x 900</text>
  <path d="M{path_x1:.1f} {path_y1:.1f} L{path_x2:.1f} {path_y1:.1f} L{path_x2:.1f} {path_y2:.1f} L{path_x3:.1f} {path_y3:.1f} L{path_x4:.1f} {path_y4:.1f}" fill="none" stroke="#d8a66c" stroke-width="1.8" stroke-dasharray="5 4" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="{path_x1:.1f}" cy="{path_y1:.1f}" r="3.2" fill="#d8a66c"/>
  <circle cx="{path_x4:.1f}" cy="{path_y4:.1f}" r="3.2" fill="#d8a66c"/>
  <line x1="{ox:.1f}" y1="{oy - 22:.1f}" x2="{ox + rw:.1f}" y2="{oy - 22:.1f}" stroke="#89a89a" stroke-opacity="0.65"/>
  <line x1="{ox:.1f}" y1="{oy - 27:.1f}" x2="{ox:.1f}" y2="{oy - 17:.1f}" stroke="#89a89a" stroke-opacity="0.65"/>
  <line x1="{ox + rw:.1f}" y1="{oy - 27:.1f}" x2="{ox + rw:.1f}" y2="{oy - 17:.1f}" stroke="#89a89a" stroke-opacity="0.65"/>
  <text x="{ox + rw * 0.5:.1f}" y="{oy - 27:.1f}" text-anchor="middle" fill="#a8c7b8" font-size="10.5">4600 mm</text>
  <line x1="{ox - 28:.1f}" y1="{oy:.1f}" x2="{ox - 28:.1f}" y2="{oy + rh:.1f}" stroke="#89a89a" stroke-opacity="0.65"/>
  <line x1="{ox - 33:.1f}" y1="{oy:.1f}" x2="{ox - 23:.1f}" y2="{oy:.1f}" stroke="#89a89a" stroke-opacity="0.65"/>
  <line x1="{ox - 33:.1f}" y1="{oy + rh:.1f}" x2="{ox - 23:.1f}" y2="{oy + rh:.1f}" stroke="#89a89a" stroke-opacity="0.65"/>
  <text x="{ox - 36:.1f}" y="{oy + rh * 0.5:.1f}" text-anchor="middle" fill="#a8c7b8" font-size="10.5" transform="rotate(-90 {ox - 36:.1f} {oy + rh * 0.5:.1f})">3100 mm</text>
  <text x="{win_x + win_w * 0.5:.1f}" y="{oy + rh + 37:.1f}" text-anchor="middle" fill="#d8a66c" font-size="10">South daylight · 2100 mm glazing</text>
  <rect x="{px - 10}" y="{py}" width="278" height="223" rx="10" fill="#132923" fill-opacity="0.92" stroke="#7ac4a2" stroke-opacity="0.26"/>
  <text x="{px + 10}" y="{py + 30}" fill="#9ab9ab" font-size="11" letter-spacing="0.07em">PHYSICS &amp; CLEARANCE GATE</text>
  <text x="{px + 10}" y="{py + 64}" fill="#e2f2e8" font-size="12.5">Door swing (826 mm)</text>
  <rect x="{px + 204}" y="{py + 48}" width="50" height="22" rx="4" fill="#1c5c43"/>
  <text x="{px + 229}" y="{py + 63}" text-anchor="middle" fill="#c7f5de" font-size="11">PASS</text>
  <line x1="{px + 10}" y1="{py + 82}" x2="{px + 254}" y2="{py + 82}" stroke="#7ac4a2" stroke-opacity="0.14"/>
  <text x="{px + 10}" y="{py + 108}" fill="#e2f2e8" font-size="12.5">Walk route &gt;= 900 mm</text>
  <rect x="{px + 204}" y="{py + 92}" width="50" height="22" rx="4" fill="#1c5c43"/>
  <text x="{px + 229}" y="{py + 107}" text-anchor="middle" fill="#c7f5de" font-size="11">PASS</text>
  <line x1="{px + 10}" y1="{py + 126}" x2="{px + 254}" y2="{py + 126}" stroke="#7ac4a2" stroke-opacity="0.14"/>
  <text x="{px + 10}" y="{py + 152}" fill="#e2f2e8" font-size="12.5">Thermal &amp; daylight</text>
  <rect x="{px + 204}" y="{py + 136}" width="50" height="22" rx="4" fill="#1c5c43"/>
  <text x="{px + 229}" y="{py + 151}" text-anchor="middle" fill="#c7f5de" font-size="11">PASS</text>
  <line x1="{px + 10}" y1="{py + 170}" x2="{px + 254}" y2="{py + 170}" stroke="#7ac4a2" stroke-opacity="0.14"/>
  <text x="{px + 10}" y="{py + 196}" fill="#e2f2e8" font-size="12.5">ISO IFC4 BIM export</text>
  <rect x="{px + 204}" y="{py + 180}" width="50" height="22" rx="4" fill="#2a473d"/>
  <text x="{px + 229}" y="{py + 195}" text-anchor="middle" fill="#e5bc89" font-size="10.5">READY</text>
</svg>"""


def _write_png_rgb(path: Path, width: int, height: int, pixels: bytearray) -> None:
    """Write an uncompressed RGB bytearray (row-major) as a valid PNG using stdlib zlib."""

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    raw_rows = bytearray()
    stride = width * 3
    for y in range(height):
        raw_rows.append(0)  # Filter type 0 (None)
        start = y * stride
        raw_rows.extend(pixels[start : start + stride])

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = bytearray(b"\x89PNG\r\n\x1a\n")
    png.extend(chunk(b"IHDR", ihdr))
    png.extend(chunk(b"IDAT", zlib.compress(bytes(raw_rows), level=9)))
    png.extend(chunk(b"IEND", b""))
    path.write_bytes(bytes(png))


# Minimal crisp 5x7 pixel bitmap font for clean deterministic PNG rendering without PIL
_FONT_5X7: dict[str, list[str]] = {
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "11110", "10001", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ",": ["00000", "00000", "00000", "00000", "00110", "00100", "01000"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}


def generate_og_png(dest: Path) -> None:
    """Generate a deterministic 1200x630 Open Graph PNG for 1749.io using stdlib only."""
    w, h = 1200, 630
    pixels = bytearray(w * h * 3)

    # Background gradient: obsidian slate (#0a0e12) with subtle upper-right radial teal/brass glow
    for y in range(h):
        ny = y / h
        row_off = y * w * 3
        for x in range(w):
            nx = x / w
            r = 10.0 + 7.0 * (1.0 - ny)
            g = 14.0 + 9.0 * (1.0 - ny)
            b = 18.0 + 11.0 * (1.0 - ny)

            # Subtle radial glow behind posterior curves on the right
            dx = (x - 860.0) / 380.0
            dy = (y - 310.0) / 260.0
            dist2 = dx * dx + dy * dy
            if dist2 < 1.8:
                glow = math.exp(-dist2 * 1.45)
                r += 16.0 * glow
                g += 32.0 * glow
                b += 34.0 * glow

            # Subtle grid every 48 px
            if x % 48 == 0 or y % 48 == 0:
                r += 4.0
                g += 5.0
                b += 6.0

            idx = row_off + x * 3
            pixels[idx] = min(255, int(r))
            pixels[idx + 1] = min(255, int(g))
            pixels[idx + 2] = min(255, int(b))

    def blend(px: int, py: int, cr: int, cg: int, cb: int, alpha: float) -> None:
        if 0 <= px < w and 0 <= py < h:
            idx = (py * w + px) * 3
            inv = 1.0 - alpha
            pixels[idx] = int(pixels[idx] * inv + cr * alpha)
            pixels[idx + 1] = int(pixels[idx + 1] * inv + cg * alpha)
            pixels[idx + 2] = int(pixels[idx + 2] * inv + cb * alpha)

    # Subtle outer frame border
    for x in range(36, w - 36):
        blend(x, 36, 216, 166, 108, 0.28)
        blend(x, h - 36, 216, 166, 108, 0.28)
    for y in range(36, h - 36):
        blend(36, y, 216, 166, 108, 0.28)
        blend(w - 36, y, 216, 166, 108, 0.28)

    # Plot prior & posterior curves on the right side (x from 580 to 1130, baseline y=500)
    base_y = 500
    x0, x1 = 580, 1130
    for px in range(x0, x1):
        t = (px - x0) / (x1 - x0) * 4.4
        y_prior = _normal_pdf(t, 1.60, 0.72)
        y_post = _normal_pdf(t, 2.42, 0.28)

        py_prior = int(base_y - y_prior * 190.0)
        py_post = int(base_y - y_post * 190.0)

        # Shaded 94% HDI band under posterior
        if 1.89 <= t <= 2.95:
            for py in range(max(90, py_post), base_y):
                frac = 1.0 - (py - py_post) / max(1, base_y - py_post)
                blend(px, py, 100, 197, 190, 0.08 + 0.24 * frac)

        # Posterior curve stroke (anti-aliased thickness)
        for dy in range(-2, 3):
            a = 1.0 - abs(dy) * 0.28
            blend(px, py_post + dy, 229, 188, 138, a)

        # Dashed prior curve
        if (px // 8) % 2 == 0:
            for dy in range(-1, 2):
                blend(px, py_prior + dy, 132, 150, 163, 0.55)

    # Baseline axis
    for px in range(x0, x1):
        blend(px, base_y, 132, 150, 163, 0.4)

    def draw_text(text: str, ox: int, oy: int, scale: int, color: tuple[int, int, int]) -> None:
        cr, cg, cb = color
        cursor = ox
        for ch in text.upper():
            glyph = _FONT_5X7.get(ch, _FONT_5X7[" "])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        for sy in range(scale):
                            for sx in range(scale):
                                blend(cursor + gx * scale + sx, oy + gy * scale + sy, cr, cg, cb, 1.0)
            cursor += 6 * scale

    draw_text("1749", 92, 124, 15, (238, 242, 244))
    draw_text("1749.IO", 96, 260, 4, (216, 166, 108))
    draw_text("BAYESIAN MARKETING SCIENCE", 96, 336, 3, (220, 230, 236))
    draw_text("CUSTOM ANALYTICAL SOFTWARE", 96, 378, 3, (168, 182, 192))
    draw_text("GROUNDED AI AGENTS", 96, 420, 3, (168, 182, 192))
    draw_text("SIMBA  /  ROOM BY ROOM  /  1749 LTD.", 96, 514, 2, (132, 150, 163))

    dest.parent.mkdir(parents=True, exist_ok=True)
    _write_png_rgb(dest, w, h, pixels)
