"""Zero-dependency static site builder for 1749.io.

Optimised for Core Web Vitals (zero third-party requests, self-hosted OFL fonts,
inlined minified CSS), human SEO (interconnected Schema.org JSON-LD graph), and
Agent SEO (llms.txt, llms-full.txt, Markdown mirrors, /.well-known/mcp.json,
/.well-known/agent-card.json, explicit AI search crawler directives).

Usage:
    python tools/build_site.py _site [--base-url https://1749.io]
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import shutil
from datetime import date
from pathlib import Path

from charts import (
    generate_apple_touch_png,
    generate_favicon_ico,
    generate_og_png,
    render_favicon_svg,
    render_hero_laplace_fallback_svg,
    render_roombyroom_plan_svg,
    render_simba_curve_svg,
)

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "site.json"
ASSETS_SRC = ROOT / "site" / "assets"

AI_CRAWLERS = [
    "OAI-SearchBot",
    "GPTBot",
    "ChatGPT-User",
    "ClaudeBot",
    "Claude-Web",
    "anthropic-ai",
    "PerplexityBot",
    "Google-Extended",
    "Googlebot",
    "Bingbot",
    "Applebot-Extended",
    "DuckAssistBot",
]


def esc(value: str) -> str:
    return html.escape(str(value), quote=True)


def label_with_arrow(text: str) -> str:
    """Bind the final word and external arrow inside a nowrap span so arrows never orphan."""
    parts = text.rsplit(" ", 1)
    arrow = '<span class="ext-arrow" aria-hidden="true">&#8599;</span>'
    if len(parts) == 2:
        return f'{esc(parts[0])} <span class="nowrap">{esc(parts[1])}&#160;{arrow}</span>'
    return f'<span class="nowrap">{esc(text)}&#160;{arrow}</span>'


def asset_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:10]


def png_dimensions(path: Path) -> tuple[int, int]:
    header = path.read_bytes()[:24]
    if len(header) < 24 or not header.startswith(b"\x89PNG\r\n\x1a\n"):
        return (1200, 630)
    return (int.from_bytes(header[16:20], "big"), int.from_bytes(header[20:24], "big"))


def minify_css(raw: str) -> str:
    """Safe zero-dependency CSS minifier preserving calc() operators and media queries."""
    no_comments = re.sub(r"/\*[\s\S]*?\*/", "", raw)
    collapsed = re.sub(r"\s+", " ", no_comments)
    collapsed = re.sub(r"\s*([{};:,>~])\s*", r"\1", collapsed)
    collapsed = collapsed.replace(";}", "}")
    # Trim redundant leading zeros on decimal CSS values (e.g. 0.45 -> .45) and 0px/0rem -> 0
    collapsed = re.sub(r"([:,(\s])0\.(\d+)", r"\1.\2", collapsed)
    collapsed = re.sub(r"([:,\s])0(?:px|rem)\b", r"\g<1>0", collapsed)
    # Restore required space after 'and' / 'not' in @media queries
    collapsed = re.sub(r"@media\s*([a-z]+)\(", r"@media \1 (", collapsed)
    collapsed = re.sub(r"\)and\(", ") and (", collapsed)
    return collapsed.strip()


def minify_html(raw: str) -> str:
    """Trim redundant inter-tag and multi-line attribute whitespace safely."""
    protected: list[str] = []

    def stash(match: re.Match[str]) -> str:
        protected.append(match.group(0))
        return f"__PROTECTED_{len(protected) - 1}__"

    text = re.sub(r"<(script|style)\b[^>]*>[\s\S]*?</\1>", stash, raw)
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r">\s+<", "><", text)
    for idx, block in enumerate(protected):
        text = text.replace(f"__PROTECTED_{idx}__", block)
    return text.strip() + "\n"


def minify_js(raw: str) -> str:
    """Strip comments and safe non-string whitespace while preserving ASI newlines."""
    no_blocks = re.sub(r"/\*[\s\S]*?\*/", "", raw)
    # Tokenise double/single/template strings so we never touch spaces inside literals
    str_re = re.compile(r'("(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|`(?:\\.|[^`\\])*`)')
    op_re = re.compile(r"\s*([,;(){}\[\]=?:<>]|===|!==|<=|>=|&&|\|\||\+=|-=|\*=|=>)\s*")

    def compact_code(segment: str) -> str:
        seg = re.sub(r"[ \t]+", " ", segment)
        seg = op_re.sub(r"\1", seg)
        return seg

    out: list[str] = []
    for raw_line in no_blocks.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("//"):
            continue
        parts = str_re.split(line)
        rebuilt = "".join(p if i % 2 == 1 else compact_code(p) for i, p in enumerate(parts)).strip()
        if rebuilt:
            out.append(rebuilt)
    # Join lines that safely end with ; { or , (zero ASI risk)
    joined: list[str] = []
    for ln in out:
        if joined and joined[-1][-1] in ";{,":
            joined[-1] += ln
        else:
            joined.append(ln)
    return "\n".join(joined) + "\n"


def brand_mark_svg(width: int = 62, height: int = 40, css_class: str = "brand-mark", *, use_ref: bool = False) -> str:
    """Modernised 5x3 SVNTN FORTY NINE + vertical brass 1749 architectural monogram."""
    cls_attr = f' class="{css_class}"' if css_class else ""
    if use_ref:
        return f'<svg{cls_attr} viewBox="0 0 120 78" width="{width}" height="{height}" aria-hidden="true"><use href="#m1749"/></svg>'
    cols = (18, 39, 60, 81, 102)
    rows = (
        (24.5, ("S", "V", "N", "T", "N")),
        (45.5, ("F", "O", "R", "T", "Y")),
        (66.5, ("N", "I", "N", "E")),
    )
    glyphs = "".join(
        f'<text x="{cols[ci]}" y="{ry}">{ch}</text>'
        for ry, letters in rows
        for ci, ch in enumerate(letters)
    )
    return (
        f'<svg{cls_attr} viewBox="0 0 120 78" width="{width}" height="{height}" aria-hidden="true">'
        '<g id="m1749">'
        '<rect x="1" y="1" width="118" height="76" rx="10" fill="#10161e" stroke="#d8a66c" stroke-opacity="0.28" stroke-width="1.4"/>'
        '<g fill="#eef2f4" font-family="Space Grotesk,Plus Jakarta Sans,system-ui,sans-serif" font-size="16.5" font-weight="600" text-anchor="middle">'
        f"{glyphs}"
        "</g>"
        '<text x="102" y="60.4" transform="rotate(-90 102 60.4)" fill="#e7bc89" '
        'font-family="Space Grotesk,ui-monospace,sans-serif" font-size="6.4" font-weight="700" '
        'letter-spacing="0.06em" text-anchor="middle" dominant-baseline="central">1749</text>'
        "</g></svg>"
    )


def render_head(
    data: dict,
    *,
    title: str,
    description: str,
    canonical_url: str,
    inline_css: str,
    base_url: str,
    og_dims: tuple[int, int] = (1024, 538),
    og_image_path: str | None = None,
    og_image_alt: str | None = None,
    markdown_href: str | None = None,
    robots: str = "index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1",
    json_ld: dict | None = None,
    extra_head: str = "",
) -> str:
    site = data["site"]
    og_image_url = f"{base_url.rstrip('/')}{og_image_path or site['og_image']}"
    og_alt_text = og_image_alt or site["og_image_alt"]
    og_w, og_h = og_dims
    ld_block = ""
    if json_ld is not None:
        ld_json = json.dumps(json_ld, ensure_ascii=False, separators=(",", ":"))
        ld_block = f'\n  <script type="application/ld+json">{ld_json}</script>'

    md_link = ""
    if markdown_href:
        md_link = f'\n  <link rel="alternate" type="text/markdown" title="{esc(title)} (Markdown)" href="{esc(markdown_href)}">'

    verify_metas = ""
    if site.get("google_verification"):
        verify_metas += f'\n  <meta name="google-site-verification" content="{esc(site["google_verification"])}">'
    if site.get("bing_verification"):
        verify_metas += f'\n  <meta name="msvalidate.01" content="{esc(site["bing_verification"])}">'

    return f"""<!DOCTYPE html>
<html lang="{esc(site['lang'])}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <meta name="robots" content="{esc(robots)}">{verify_metas}
  <meta name="theme-color" content="{esc(site['theme_color'])}">
  <link rel="canonical" href="{esc(canonical_url)}">
  <link rel="icon" href="/favicon.ico" sizes="32x32">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">
  <link rel="preload" href="/assets/fonts/plus-jakarta-sans.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/space-grotesk.woff2" as="font" type="font/woff2" crossorigin>{md_link}
  <link rel="alternate" type="text/plain" title="LLMs.txt index" href="/llms.txt">
  <link rel="alternate" type="application/rss+xml" title="Simba &amp; 1749 Marketing Science Blog" href="{esc(data['writing_section']['rss_url'])}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{esc(site['name'])}">
  <meta property="og:locale" content="{esc(site['locale'])}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:url" content="{esc(canonical_url)}">
  <meta property="og:image" content="{esc(og_image_url)}">
  <meta property="og:image:alt" content="{esc(og_alt_text)}">
  <meta property="og:image:width" content="{og_w}">
  <meta property="og:image:height" content="{og_h}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(description)}">
  <meta name="twitter:image" content="{esc(og_image_url)}">
  <meta name="twitter:image:alt" content="{esc(og_alt_text)}">
  <style>{inline_css}</style>{ld_block}{extra_head}
</head>"""


def render_header(data: dict, *, is_home: bool) -> str:
    prefix = "" if is_home else "/"
    nav_items = "\n        ".join(
        f'<a class="nav-link" href="{esc(prefix + item["href"])}">{esc(item["label"])}</a>'
        for item in data["nav"]
    )
    return f"""  <a class="skip-link" href="#main-content">Skip to main content</a>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand-link" href="/" aria-label="1749 home">
        {brand_mark_svg()}
        <span class="brand-divider" aria-hidden="true"></span>
        <span class="brand-wordmark">1749</span>
      </a>
      <nav class="site-nav" aria-label="Primary navigation">
        {nav_items}
      </nav>
    </div>
  </header>"""


def render_footer(data: dict) -> str:
    site = data["site"]
    company = data["company"]
    return f"""  <footer class="site-footer">
    <div class="container footer-grid">
      <div class="footer-entity">
        <div class="footer-brand">
          {brand_mark_svg(56, 36, "footer-mark", use_ref=True)}
          <strong>&copy; {site['copyright_year']} {esc(company['legal_name'])}</strong>
        </div>
        <span>
          Registered in {esc(company['jurisdiction'])} · Company No.
          <a href="{esc(company['companies_house_url'])}" target="_blank" rel="noopener noreferrer">{esc(company['company_number'])}</a>
        </span>
        <span>{esc(company['registered_office'])}</span>
      </div>
      <ul class="footer-links" aria-label="Footer links">
        <li><a href="https://getsimba.ai/" target="_blank" rel="noopener noreferrer">Simba</a></li>
        <li><a href="https://roombyroom.1749.io/" target="_blank" rel="noopener noreferrer">Room by Room</a></li>
        <li><a href="https://docs.simba-mmm.com/" target="_blank" rel="noopener noreferrer">Simba Docs</a></li>
        <li><a href="{esc(company['github_org'])}" target="_blank" rel="noopener noreferrer">GitHub</a></li>
        <li><a href="{esc(company['founder_linkedin'])}" target="_blank" rel="noopener noreferrer">LinkedIn</a></li>
        <li><a href="/privacy/">Privacy notice</a></li>
        <li><button id="cookie-settings-btn" class="footer-btn" type="button">Cookie settings</button></li>
        <li><a href="/llms.txt">llms.txt</a></li>
        <li><a href="/.well-known/mcp.json">MCP index</a></li>
      </ul>
    </div>
  </footer>"""


def render_consent_banner(data: dict) -> str:
    ga_id = data["site"].get("ga4_measurement_id", "")
    return f"""  <div id="consent-banner" class="consent-banner" role="dialog" aria-label="Cookie consent" data-ga4="{esc(ga_id)}" hidden>
    <p class="consent-copy">We use Google Analytics to see which pages and links bring visitors to 1749.io. It sets an analytics cookie, so it stays off unless you accept. No advertising cookies are set either way. <a href="/privacy/">Privacy notice</a>.</p>
    <div class="consent-actions">
      <button id="consent-decline" class="btn btn-secondary btn-sm" type="button">Decline</button>
      <button id="consent-accept" class="btn btn-primary btn-sm" type="button">Accept</button>
    </div>
  </div>"""


def render_project_card(project: dict) -> str:
    chart_svg = render_simba_curve_svg() if project["chart"] == "simba" else render_roombyroom_plan_svg()
    facts_html = "\n              ".join(f"<li>{esc(f)}</li>" for f in project["facts"])
    sec_links_html = "\n              ".join(
        f'<a class="project-sublink" href="{esc(link["href"])}" target="_blank" rel="noopener noreferrer">'
        f'{esc(link["label"])} <span class="ext-arrow" aria-hidden="true">&#8599;</span></a>'
        for link in project["secondary_links"]
    )
    return f"""          <article class="project-card project-card--{esc(project['accent'])}">
            <div class="project-art" aria-label="{esc(project['chart_alt'])}">
              {chart_svg}
            </div>
            <div class="project-body">
              <p class="project-eyebrow">{esc(project['eyebrow'])}</p>
              <h3 class="project-title">
                <a class="project-primary-link" href="{esc(project['primary_url'])}" target="_blank" rel="noopener noreferrer">
                  {esc(project['name'])}
                </a>
              </h3>
              <p class="project-summary">{esc(project['summary'])}</p>
              <ul class="project-facts">
              {facts_html}
              </ul>
              <div class="project-actions">
                <span class="project-cta-label" aria-hidden="true">
                  {esc(project['primary_label'])} <span class="ext-arrow">&#8599;</span>
                </span>
                <div class="project-secondary-links">
              {sec_links_html}
                </div>
              </div>
            </div>
          </article>"""


def render_discipline_content(d: dict) -> str:
    items_html = "\n                ".join(
        f"""<li class="deliverable-row">
                  <span class="deliverable-code">{esc(item['code'])}</span>
                  <h4 class="deliverable-title">{esc(item['title'])}</h4>
                  <p class="deliverable-detail">{esc(item['detail'])}</p>
                </li>"""
        for item in d["items"]
    )
    links_html = ""
    if d.get("related_links"):
        ref_links = "\n                  ".join(
            f'<a class="discipline-ref-link" href="{esc(link["href"])}" target="_blank" rel="noopener noreferrer">'
            f'{esc(link["label"])} <span class="ext-arrow" aria-hidden="true">&#8599;</span></a>'
            for link in d["related_links"]
        )
        links_html = f'\n                <div class="discipline-links">\n                  {ref_links}\n                </div>'

    return f"""            <div class="discipline-grid">
              <div class="discipline-narrative">
                <p class="discipline-kicker">{esc(d['kicker'])}</p>
                <h3 class="discipline-heading">{esc(d['heading'])}</h3>
                <p class="discipline-body">{esc(d['body'])}</p>
                <p class="discipline-note">{esc(d['note'])}</p>{links_html}
              </div>
              <div class="discipline-deliverables">
                <div class="deliverables-head">
                  <p class="deliverables-label">{esc(d['list_heading'])}</p>
                  <span class="deliverables-count">{len(d['items'])} focus areas</span>
                </div>
                <ul class="deliverable-list">
                {items_html}
                </ul>
              </div>
            </div>"""


def build_json_ld_graph(data: dict, *, base_url: str) -> dict:
    base = base_url.rstrip("/")
    site = data["site"]
    company = data["company"]

    org_id = f"{base}/#organization"
    founder_id = f"{base}/#founder"
    website_id = f"{base}/#website"

    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": org_id,
                "name": company["legal_name"],
                "alternateName": "1749",
                "legalName": company["legal_name"],
                "url": f"{base}/",
                "logo": f"{base}/assets/apple-touch-icon.png",
                "description": site["description"],
                "foundingDate": company["founding_date"],
                "email": company["contact_email"],
                "identifier": company["company_number"],
                "founder": {"@id": founder_id},
                "address": {
                    "@type": "PostalAddress",
                    "streetAddress": "6 Swale Drive",
                    "addressLocality": "Altrincham",
                    "postalCode": "WA14 4UD",
                    "addressCountry": "GB",
                },
                "contactPoint": {
                    "@type": "ContactPoint",
                    "email": company["contact_email"],
                    "contactType": "sales and enquiries",
                    "url": company["booking_url"],
                },
                "knowsAbout": [
                    "Bayesian statistics",
                    "Marketing Mix Modelling",
                    "PyMC",
                    "PyMC-Marketing",
                    "CausalPy",
                    "Geo-experiment and lift test design",
                    "Incrementality testing platforms",
                    "Model Context Protocol (MCP)",
                    "AI Agents",
                    "Browser-native analytical software",
                    "IFC4 BIM verification",
                ],
                "sameAs": [
                    company["github_org"],
                    company["founder_linkedin"],
                    "https://getsimba.ai/",
                    "https://roombyroom.1749.io/",
                    "https://docs.simba-mmm.com/",
                    "https://pypi.org/project/simba-mcp/",
                    "https://pypi.org/project/room-by-room/",
                    company["companies_house_url"],
                ],
            },
            {
                "@type": "Person",
                "@id": founder_id,
                "name": company["founder"],
                "jobTitle": "Founder, 1749 Ltd.; Simba Lead; Vice President, PyMC Labs",
                "worksFor": {"@id": org_id},
                "affiliation": [
                    {
                        "@type": "Organization",
                        "name": "PyMC Labs",
                        "url": "https://www.pymc-labs.com/",
                    },
                    {
                        "@type": "Organization",
                        "name": "Institute of Practitioners in Advertising (IPA)",
                        "url": "https://ipa.co.uk/",
                    },
                ],
                "award": "Technical Judge, 2026 IPA Effectiveness Awards",
                "url": company["founder_people_url"],
                "sameAs": [
                    company["founder_linkedin"],
                    company["founder_github"],
                    company["founder_people_url"],
                    "https://ipa.co.uk/news/ipa-effectiveness-awards-2026-technical-and-industry-judges/",
                ],
                "knowsAbout": [
                    "Bayesian Marketing Mix Modelling",
                    "PyMC-Marketing",
                    "CausalPy",
                    "Geo-experiment and lift test design",
                    "Marketing Science",
                    "Model Context Protocol",
                    "AI Engineering",
                ],
            },
            {
                "@type": "WebSite",
                "@id": website_id,
                "name": "1749",
                "url": f"{base}/",
                "inLanguage": site["lang"],
                "description": site["description"],
                "publisher": {"@id": org_id},
            },
            {
                "@type": "SoftwareApplication",
                "@id": f"{base}/#simba",
                "name": "Simba",
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "Web",
                "url": "https://getsimba.ai/",
                "softwareHelp": "https://docs.simba-mmm.com/",
                "creator": {"@id": org_id},
                "description": data["projects"][0]["summary"],
            },
            {
                "@type": "SoftwareSourceCode",
                "@id": f"{base}/#simba-mcp",
                "name": "simba-mcp",
                "codeRepository": "https://github.com/1749-io/simba-mcp",
                "url": "https://getsimba.ai/mcp-server/",
                "license": "https://opensource.org/licenses/MIT",
                "programmingLanguage": "Python",
                "author": {"@id": org_id},
                "description": data["mcp_servers"][0]["description"],
            },
            {
                "@type": ["SoftwareApplication", "SoftwareSourceCode"],
                "@id": f"{base}/#room-by-room",
                "name": "Room by Room",
                "applicationCategory": "DesignApplication",
                "operatingSystem": "Cross-platform",
                "url": "https://roombyroom.1749.io/",
                "codeRepository": "https://github.com/1749-io/room-by-room",
                "license": "https://opensource.org/licenses/MIT",
                "programmingLanguage": "Python",
                "creator": {"@id": org_id},
                "description": data["projects"][1]["summary"],
            },
            {
                "@type": "ItemList",
                "@id": f"{base}/#services",
                "name": "1749 Ltd. Consultancy and Engineering Services",
                "itemListElement": [
                    {
                        "@type": "Service",
                        "position": idx + 1,
                        "name": d["short_label"],
                        "description": d["body"],
                        "provider": {"@id": org_id},
                    }
                    for idx, d in enumerate(data["disciplines"])
                ],
            },
            {
                "@type": "FAQPage",
                "@id": f"{base}/#faq",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": item["question"],
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": item["answer"],
                        },
                    }
                    for item in data["faq_section"]["items"]
                ],
            },
        ],
    }


def build_home_html(
    data: dict,
    *,
    base_url: str,
    inline_css: str,
    js_href: str,
    og_dims: tuple[int, int],
) -> str:
    site = data["site"]
    company = data["company"]
    hero = data["hero"]
    projects_section = data["projects_section"]
    eco_section = data["ecosystem_section"]
    work_section = data["work_section"]
    disciplines = data["disciplines"]
    writing_section = data["writing_section"]
    about = data["about"]
    faq_section = data["faq_section"]
    contact = data["contact"]

    head = render_head(
        data,
        title=site["title"],
        description=site["description"],
        canonical_url=f"{base_url.rstrip('/')}/",
        inline_css=inline_css,
        base_url=base_url,
        og_dims=og_dims,
        markdown_href="/index.md",
        json_ld=build_json_ld_graph(data, base_url=base_url),
    )

    project_cards_html = "\n".join(render_project_card(p) for p in data["projects"])

    eco_groups_html = []
    for group in data["ecosystem_groups"]:
        rows = "\n                ".join(
            f"""<li class="eco-item">
                  <a class="eco-link" href="{esc(link['href'])}" target="_blank" rel="noopener noreferrer">
                    <div class="eco-link-top">
                      <span class="eco-label">{label_with_arrow(link['label'])}</span>
                      <span class="eco-host">{esc(link['meta'])}</span>
                    </div>
                    <p class="eco-detail">{esc(link['detail'])}</p>
                  </a>
                </li>"""
            for link in group["links"]
        )
        eco_groups_html.append(
            f"""            <div class="eco-group">
              <h3 class="eco-group-title">{esc(group['title'])}</h3>
              <ul class="eco-list">
                {rows}
              </ul>
            </div>"""
        )

    agent_chips = "\n              ".join(
        (
            f'<a class="agent-chip" href="{esc(ep["href"])}" target="_blank" rel="noopener noreferrer">'
            f'{esc(ep["label"])} <span class="ext-arrow" aria-hidden="true">&#8599;</span></a>'
            if ep["external"]
            else f'<a class="agent-chip" href="{esc(ep["href"])}">{esc(ep["label"])}</a>'
        )
        for ep in data["agent_endpoints"]
    )

    tabs_html = "\n          ".join(
        f"""<button
            type="button"
            class="discipline-tab"
            role="tab"
            id="tab-{esc(d['id'])}"
            aria-selected="{'true' if idx == 0 else 'false'}"
            aria-controls="panel-{esc(d['id'])}"
            tabindex="{'0' if idx == 0 else '-1'}"
            data-discipline="{esc(d['id'])}"
          >
            <span class="discipline-tab-index">{esc(d['index'])}</span>
            <span class="discipline-tab-label">{esc(d['short_label'])}</span>
          </button>"""
        for idx, d in enumerate(disciplines)
    )

    discipline_panels_html = "\n          ".join(
        f"""<div
            id="panel-{esc(d['id'])}"
            class="discipline-panel"
            role="tabpanel"
            aria-labelledby="tab-{esc(d['id'])}"
            tabindex="0"
            data-discipline="{esc(d['id'])}"{' hidden' if idx > 0 else ''}
          >
{render_discipline_content(d)}
          </div>"""
        for idx, d in enumerate(disciplines)
    )

    writing_cards = "\n          ".join(
        f"""<a class="writing-card" href="{esc(post['href'])}" target="_blank" rel="noopener noreferrer">
            <div class="writing-meta">
              <span class="writing-topic">{esc(post['topic'])}</span>
              <span>{esc(post['date'])}</span>
            </div>
            <h3 class="writing-title">{esc(post['title'])}</h3>
            <p class="writing-summary">{esc(post['summary'])}</p>
            <span class="writing-source">{esc(post['source'])} <span class="ext-arrow" aria-hidden="true">&#8599;</span></span>
          </a>"""
        for post in data["featured_writing"]
    )

    founder_profile = about["founder_profile"]
    founder_bio_html = "\n                ".join(f"<p>{esc(p)}</p>" for p in founder_profile["bio"])
    founder_links_html = "\n                ".join(
        f'<a class="founder-link" href="{esc(lk["href"])}" target="_blank" rel="noopener noreferrer">'
        f'{esc(lk["label"])} <span class="ext-arrow" aria-hidden="true">&#8599;</span></a>'
        for lk in founder_profile["links"]
    )
    founder_creds_html = "\n                ".join(
        (
            f'<li class="cred-row"><span class="cred-label">{esc(cr["label"])}</span>'
            f'<a class="cred-value cred-value--link" href="{esc(cr["href"])}" target="_blank" rel="noopener noreferrer">'
            f'{esc(cr["value"])} <span class="ext-arrow" aria-hidden="true">&#8599;</span></a></li>'
            if cr.get("href")
            else f'<li class="cred-row"><span class="cred-label">{esc(cr["label"])}</span>'
            f'<span class="cred-value">{esc(cr["value"])}</span></li>'
        )
        for cr in founder_profile["credentials"]
    )
    about_paragraphs_html = "\n          ".join(f"<p>{esc(p)}</p>" for p in about["paragraphs"])
    principles_html = "\n          ".join(
        f"""<li class="principle-item">
            <h3 class="principle-title">{esc(item['title'])}</h3>
            <p class="principle-detail">{esc(item['detail'])}</p>
          </li>"""
        for item in about["principles"]
    )

    faq_items_html = "\n          ".join(
        f"""<details class="faq-item">
            <summary>{esc(item['question'])}</summary>
            <p class="faq-answer">{esc(item['answer'])}</p>
          </details>"""
        for item in faq_section["items"]
    )

    return f"""{head}
<body>
{render_header(data, is_home=True)}

  <main id="main-content">
    <section class="hero" aria-labelledby="hero-heading">
      <div class="container hero-grid">
        <div class="hero-copy">
          <p class="eyebrow">{esc(hero['eyebrow'])}</p>
          <h1 id="hero-heading" class="hero-headline">{esc(hero['headline'])}</h1>
          <p class="hero-lede">{esc(hero['lede'])}</p>
          <div class="btn-row">
            <a class="btn btn-primary" href="{esc(hero['primary_cta']['href'])}">{esc(hero['primary_cta']['label'])}</a>
            <a class="btn btn-secondary" href="{esc(hero['secondary_cta']['href'])}">{esc(hero['secondary_cta']['label'])}</a>
          </div>
          <div class="hero-meta" aria-label="Company summary">
            <span>Company No. {esc(company['company_number'])}</span>
            <span>Founded by {esc(company['founder'])}</span>
            <span>Open-source &amp; commercial</span>
          </div>
        </div>

        <aside id="dist-observatory" class="dist-observatory" data-dist="laplace" aria-label="Interactive three-dimensional probability distribution particle sculpture starting from a Laplace (1749) spire">
          <div id="dist-stage" class="dist-stage">
            {render_hero_laplace_fallback_svg()}
            <canvas id="dist-canvas" class="dist-canvas" aria-hidden="true"></canvas>
            <span class="dist-hint" aria-hidden="true">Drag to orbit · Click to morph</span>
          </div>
          <div class="dist-progress" aria-hidden="true"><span id="dist-progress-bar" class="dist-progress-bar"></span></div>
        </aside>
      </div>
    </section>

    <section id="projects" class="chapter" aria-labelledby="projects-heading">
      <div class="container">
        <div class="chapter-surface">
          <div class="chapter-head">
            <p class="eyebrow">{esc(projects_section['eyebrow'])}</p>
            <h2 id="projects-heading" class="section-heading">{esc(projects_section['heading'])}</h2>
            <p class="section-intro">{esc(projects_section['intro'])}</p>
          </div>
          <div class="projects-grid">
{project_cards_html}
          </div>
        </div>
      </div>
    </section>

    <section id="work" class="chapter" aria-labelledby="work-heading">
      <div class="container">
        <div class="chapter-surface work-surface">
          <div class="chapter-head">
            <p class="eyebrow">{esc(work_section['eyebrow'])}</p>
            <h2 id="work-heading" class="section-heading">{esc(work_section['heading'])}</h2>
            <p class="section-intro">{esc(work_section['intro'])}</p>
          </div>

          <div class="discipline-tabs" role="tablist" aria-label="Practice areas">
          {tabs_html}
          </div>

          <div id="discipline-stage" class="discipline-stage">
          {discipline_panels_html}
          </div>
          <noscript><style>.discipline-panel[hidden]{{display:block!important;margin-top:2.25rem;padding-top:2rem;border-top:1px solid rgba(218,229,236,.09)}}</style></noscript>
        </div>
      </div>
    </section>

    <section id="writing" class="chapter chapter--deferred" aria-labelledby="writing-heading">
      <div class="container">
        <div class="chapter-surface">
          <div class="chapter-head chapter-head-row">
            <div>
              <p class="eyebrow">{esc(writing_section['eyebrow'])}</p>
              <h2 id="writing-heading" class="section-heading">{esc(writing_section['heading'])}</h2>
              <p class="section-intro">{esc(writing_section['intro'])}</p>
            </div>
            <div class="writing-actions">
              <a href="{esc(writing_section['all_posts_url'])}" target="_blank" rel="noopener noreferrer">All articles on getsimba.ai <span class="ext-arrow" aria-hidden="true">&#8599;</span></a>
              <a href="{esc(writing_section['rss_url'])}" target="_blank" rel="noopener noreferrer">RSS feed <span class="ext-arrow" aria-hidden="true">&#8599;</span></a>
            </div>
          </div>
          <div class="writing-grid">
          {writing_cards}
          </div>
        </div>
      </div>
    </section>

    <section id="ecosystem" class="chapter chapter--deferred" aria-labelledby="ecosystem-heading">
      <div class="container">
        <div class="chapter-surface">
          <div class="chapter-head">
            <p class="eyebrow">{esc(eco_section['eyebrow'])}</p>
            <h2 id="ecosystem-heading" class="section-heading">{esc(eco_section['heading'])}</h2>
            <p class="section-intro">{esc(eco_section['intro'])}</p>
          </div>
          <div class="ecosystem-grid">
{"".join(eco_groups_html)}
          </div>
          <div class="agent-bar" aria-label="Machine-readable AI and MCP discovery endpoints">
            <span class="agent-bar-label">For AI agents &amp; developers</span>
            <div class="agent-bar-links">
              {agent_chips}
            </div>
          </div>
        </div>
      </div>
    </section>

    <section id="about" class="chapter chapter--deferred" aria-labelledby="about-heading">
      <div class="container">
        <div class="chapter-surface">
          <div class="chapter-head">
            <p class="eyebrow">{esc(about['eyebrow'])}</p>
            <h2 id="about-heading" class="section-heading">{esc(about['heading'])}</h2>
          </div>

          <div class="founder-card">
            <div class="founder-main">
              <div class="founder-header">
                <div class="founder-badge" aria-hidden="true">{esc(founder_profile['initials'])}</div>
                <div>
                  <p class="founder-kicker">{esc(founder_profile['kicker'])}</p>
                  <h3 class="founder-name">{esc(founder_profile['name'])}</h3>
                  <p class="founder-role">{esc(founder_profile['role_line'])}</p>
                </div>
              </div>
              <div class="founder-bio">
                {founder_bio_html}
              </div>
              <div class="founder-links">
                {founder_links_html}
              </div>
            </div>

            <div class="founder-ledger">
              <p class="deliverables-label">Credentials &amp; affiliations</p>
              <ul class="cred-list">
                {founder_creds_html}
              </ul>
            </div>
          </div>

          <div class="about-grid">
            <div class="about-copy">
              <p class="deliverables-label">Origin &amp; company</p>
              {about_paragraphs_html}
            </div>
            <ul class="principles-list" aria-label="Operating principles">
              {principles_html}
            </ul>
          </div>
        </div>
      </div>
    </section>

    <section id="faq" class="chapter chapter--deferred" aria-labelledby="faq-heading">
      <div class="container">
        <div class="chapter-head">
          <p class="eyebrow">{esc(faq_section['eyebrow'])}</p>
          <h2 id="faq-heading" class="section-heading">{esc(faq_section['heading'])}</h2>
        </div>
        <div class="faq-list">
          {faq_items_html}
        </div>
      </div>
    </section>

    <section id="contact" class="chapter chapter--deferred closing-chapter" aria-labelledby="contact-heading">
      <div class="container">
        <div class="closing-surface">
          <div class="closing-inner">
            <p class="eyebrow">{esc(contact['eyebrow'])}</p>
            <h2 id="contact-heading" class="section-heading">{esc(contact['heading'])}</h2>
            <p class="closing-body">{esc(contact['body'])}</p>
            <div class="btn-row">
              <a class="btn btn-primary" href="{esc(company['booking_url'])}" target="_blank" rel="noopener noreferrer">
                {esc(contact['primary_cta'])} <span class="ext-arrow" aria-hidden="true">&#8599;</span>
              </a>
              <a class="btn btn-secondary" href="mailto:{esc(company['contact_email'])}">
                {esc(contact['secondary_cta'])}
              </a>
              <button
                id="copy-email-btn"
                class="copy-email-btn"
                type="button"
                data-email="{esc(company['contact_email'])}"
                data-copied="false"
              >
                Copy email
              </button>
            </div>
            <p class="closing-secondary">
              Looking for Simba trials or product demos?
              <a href="https://getsimba.ai/" target="_blank" rel="noopener noreferrer">{esc(contact['simba_cta'])} <span class="ext-arrow" aria-hidden="true">&#8599;</span></a>
            </p>
            <p id="copy-email-status" class="sr-only" role="status" aria-live="polite"></p>
          </div>
        </div>
      </div>
    </section>
  </main>

{render_footer(data)}
{render_consent_banner(data)}

  <script src="{esc(js_href)}" defer></script>
</body>
</html>
"""


def build_privacy_html(data: dict, *, base_url: str, inline_css: str, js_href: str, og_dims: tuple[int, int]) -> str:
    company = data["company"]
    head = render_head(
        data,
        title="Privacy Notice | 1749 Ltd.",
        description="Privacy notice for 1749.io, operated by 1749 Ltd. (England and Wales, Company No. 14604901).",
        canonical_url=f"{base_url.rstrip('/')}/privacy/",
        inline_css=inline_css,
        base_url=base_url,
        og_dims=og_dims,
        markdown_href="/privacy/index.md",
    )
    return f"""{head}
<body>
{render_header(data, is_home=False)}

  <main id="main-content" class="prose-page">
    <div class="container">
      <article class="prose-article">
        <p class="eyebrow">Legal &amp; privacy</p>
        <h1>Privacy notice</h1>
        <p>This notice explains how {esc(company['legal_name'])} handles information when you visit <strong>1749.io</strong> or contact us directly.</p>

        <div class="meta-card">
          <dl>
            <dt>Data controller</dt>
            <dd>{esc(company['legal_name'])} (registered in {esc(company['jurisdiction'])}, Company No. {esc(company['company_number'])})</dd>
            <dt>Registered office</dt>
            <dd>{esc(company['registered_office'])}</dd>
            <dt>Contact email</dt>
            <dd><a href="mailto:{esc(company['contact_email'])}">{esc(company['contact_email'])}</a></dd>
            <dt>Last updated</dt>
            <dd>{esc(company['privacy_effective_date'])}</dd>
          </dl>
        </div>

        <h2>Cookies, analytics, and third-party requests</h2>
        <p>1749.io is a static informational website with self-hosted typography and zero third-party embeds on initial page load before consent. We do not set advertising cookies or cross-site ad trackers.</p>
        <p>With your consent, we load <strong>Google Analytics 4</strong> (property <code>{esc(data['site']['ga4_measurement_id'])}</code>) to understand which pages and outbound links visitors use. Analytics stays off unless you click Accept on the cookie notice, and stays off automatically if your browser sends a Global Privacy Control (GPC) or Do Not Track signal. You can change or withdraw your consent at any time via <strong>Cookie settings</strong> in the footer.</p>
        <p>The site is served statically via GitHub Pages. That hosting provider processes standard HTTP request metadata (such as IP address and user agent) strictly as needed to deliver pages securely.</p>

        <h2>Direct emails and introductory calls</h2>
        <p>If you email <a href="mailto:{esc(company['contact_email'])}">{esc(company['contact_email'])}</a> or book an introductory call via <a href="{esc(company['booking_url'])}" target="_blank" rel="noopener noreferrer">Calendly</a>, we use the details you send solely to respond to your enquiry, discuss potential work, or manage an active engagement. We do not sell your contact details or add you to unsolicited marketing lists.</p>

        <h2>Separate product sites</h2>
        <p>Our dedicated product sites have their own policies reflecting the services they operate:</p>
        <ul>
          <li>For the Simba marketing site and platform, see <a href="https://getsimba.ai/privacy/" target="_blank" rel="noopener noreferrer">getsimba.ai/privacy/</a>.</li>
          <li>For Room by Room documentation and interactive tools, see <a href="https://roombyroom.1749.io/" target="_blank" rel="noopener noreferrer">roombyroom.1749.io</a>.</li>
        </ul>

        <h2>Your UK GDPR rights</h2>
        <p>Under UK data protection law, you may request access to, correction of, or deletion of personal data we hold about you from direct correspondence, or raise a concern with the UK Information Commissioner's Office (ICO). Email <a href="mailto:{esc(company['contact_email'])}">{esc(company['contact_email'])}</a> and we will respond promptly.</p>

        <p style="margin-top: 2.5rem;"><a href="/">Return to 1749.io homepage</a></p>
      </article>
    </div>
  </main>

{render_footer(data)}
{render_consent_banner(data)}

  <script src="{esc(js_href)}" defer></script>
</body>
</html>
"""


def build_404_html(data: dict, *, base_url: str, inline_css: str, og_dims: tuple[int, int]) -> str:
    company = data["company"]
    head = render_head(
        data,
        title="Page not found | 1749",
        description="The requested page on 1749.io could not be found.",
        canonical_url=f"{base_url.rstrip('/')}/",
        inline_css=inline_css,
        base_url=base_url,
        og_dims=og_dims,
        robots="noindex, follow",
    )
    return f"""{head}
<body>
{render_header(data, is_home=False)}

  <main id="main-content" class="prose-page">
    <div class="container">
      <article class="prose-article">
        <p class="eyebrow">404 · Page not found</p>
        <h1>This page has moved or no longer exists.</h1>
        <p>We simplified 1749.io into a single company hub pointing to our active products and direct engineering work.</p>
        <div class="btn-row" style="margin-top: 1.75rem;">
          <a class="btn btn-primary" href="/">Go to 1749.io</a>
          <a class="btn btn-secondary" href="https://getsimba.ai/" target="_blank" rel="noopener noreferrer">Visit Simba</a>
          <a class="btn btn-secondary" href="https://roombyroom.1749.io/" target="_blank" rel="noopener noreferrer">Visit Room by Room</a>
          <a class="btn btn-ghost" href="mailto:{esc(company['contact_email'])}">Email {esc(company['contact_email'])}</a>
        </div>
      </article>
    </div>
  </main>

{render_footer(data)}
</body>
</html>
"""


def build_redirect_html(
    data: dict, redirect: dict, *, base_url: str, inline_css: str, og_dims: tuple[int, int]
) -> str:
    target = redirect["to"]
    canonical = target if target.startswith("http") else f"{base_url.rstrip('/')}{target}"
    extra_head = f'\n  <meta http-equiv="refresh" content="0; url={esc(target)}">'
    head = render_head(
        data,
        title=redirect["title"],
        description=redirect["note"],
        canonical_url=canonical,
        inline_css=inline_css,
        base_url=base_url,
        og_dims=og_dims,
        robots="noindex, follow",
        extra_head=extra_head,
    )
    return f"""{head}
<body>
{render_header(data, is_home=False)}

  <main id="main-content" class="prose-page">
    <div class="container">
      <article class="prose-article">
        <p class="eyebrow">Redirecting</p>
        <h1>{esc(redirect['title'])}</h1>
        <p>{esc(redirect['note'])}</p>
        <div class="btn-row" style="margin-top: 1.5rem;">
          <a class="btn btn-primary" href="{esc(target)}">Continue to destination</a>
          <a class="btn btn-secondary" href="/">Return to 1749.io</a>
        </div>
      </article>
    </div>
  </main>

{render_footer(data)}
</body>
</html>
"""


def build_llms_txt(data: dict, *, base_url: str) -> str:
    """Concise llmstxt.org compliant directory for fast agent routing."""
    company = data["company"]
    base = base_url.rstrip("/")
    lines = [
        "# 1749 Ltd.",
        "",
        f"> Applied Bayesian marketing science, custom browser-native analytical software, and tool-grounded AI agents. Operated by {company['legal_name']} ({company['jurisdiction']}, Company No. {company['company_number']}), founded by {company['founder']}.",
        "",
        "## Agent & machine-readable indexes",
        "",
        f"- [Full AI Ingestion Reference (llms-full.txt)]({base}/llms-full.txt): Complete single-file dossier covering products, MCP servers, consultancy scope, disambiguation, technical writing, and Q&A.",
        f"- [Homepage Markdown Mirror (index.md)]({base}/index.md): Clean Markdown rendering of 1749.io.",
        f"- [Public MCP Server Index (/.well-known/mcp.json)]({base}/.well-known/mcp.json): Structured JSON endpoints and quickstart commands for Simba MCP and Room by Room MCP.",
        f"- [Agent Discovery Card (/.well-known/agent-card.json)]({base}/.well-known/agent-card.json): Company metadata, capabilities, and human contact gates.",
        "- [Simba llms.txt](https://getsimba.ai/llms.txt): Complete product, pricing, trust, and blog index for Simba.",
        "- [Room by Room llms.txt](https://roombyroom.1749.io/llms.txt): Complete guides, MCP tools, and 3D/IFC4 gallery index for Room by Room.",
        "",
        "## Public products and open-source projects",
        "",
    ]
    for p in data["projects"]:
        lines.append(f"- [{p['name']}]({p['primary_url']}): {p['summary']}")
        for link in p["secondary_links"]:
            lines.append(f"  - [{link['label']}]({link['href']})")

    lines.extend(["", "## Public MCP servers", ""])
    for srv in data["mcp_servers"]:
        lines.append(
            f"- [{srv['name']}]({srv['homepage']}) (`{srv['quickstart_command']}`, {srv['license']}): {srv['description']}"
        )

    lines.extend(["", "## Direct consultancy and custom engineering", ""])
    for d in data["disciplines"]:
        lines.append(f"- **{d['short_label']}**: {d['body']}")

    lines.extend(["", "## Selected technical writing", ""])
    for post in data["featured_writing"]:
        lines.append(f"- [{post['title']}]({post['href']}) ({post['date']}, {post['topic']}): {post['summary']}")

    lines.extend(
        [
            "",
            "## Contact and legal entity",
            "",
            f"- Legal entity: {company['legal_name']} ({company['jurisdiction']}, Company No. {company['company_number']})",
            f"- Registered office: {company['registered_office']}",
            f"- Email: {company['contact_email']}",
            f"- Introductory calls: {company['booking_url']}",
            f"- Privacy notice: {base}/privacy/",
            f"- GitHub organisation: {company['github_org']}",
            f"- Founder: {company['founder']} ({data['about']['founder_profile']['role_line']} | Technical Judge, 2026 IPA Effectiveness Awards | {company['founder_linkedin']})",
            "",
        ]
    )
    return "\n".join(lines)


def build_llms_full_txt(data: dict, *, base_url: str) -> str:
    """Comprehensive single-file Markdown reference for deep single-fetch LLM context."""
    company = data["company"]
    base = base_url.rstrip("/")
    lines = [
        "# 1749 Ltd. (1749.io): Complete Technical & Company Reference",
        "",
        f"Canonical URL: {base}/",
        f"Concise index: {base}/llms.txt",
        f"MCP discovery JSON: {base}/.well-known/mcp.json",
        f"Agent card JSON: {base}/.well-known/agent-card.json",
        "",
        "## 1. Entity overview and disambiguation",
        "",
        f"- **Legal name**: {company['legal_name']}",
        f"- **Jurisdiction & registration**: {company['jurisdiction']}, Company No. {company['company_number']} ({company['companies_house_url']})",
        f"- **Registered office**: {company['registered_office']}",
        f"- **Founder**: {company['founder']} ({data['about']['founder_profile']['role_line']} | {company['founder_linkedin']} | {company['founder_people_url']})",
        "- **Founder credentials**: 15+ years in marketing analytics and Bayesian statistics; Vice President at PyMC Labs leading global client engagements and translating cutting-edge Bayesian research into production client work; Technical Judge for the 2026 IPA Effectiveness Awards (https://ipa.co.uk/news/ipa-effectiveness-awards-2026-technical-and-industry-judges/); contributor to PyMC-Marketing and CausalPy; co-lead of PyMC Labs' hands-on Bayesian Modelling Workshops (https://www.pymc-labs.com/courses/probabilistic-programming-bayesian-modeling-pymc).",
        f"- **Direct contact**: {company['contact_email']} | Introductory calls: {company['booking_url']}",
        "- **Naming origin**: Named after Pierre-Simon Laplace (1749 to 1827), pioneer of Bayesian probability.",
        "- **Scope disambiguation**: 1749 Ltd. operates Simba (commercial Bayesian MMM platform and MIT-licensed `simba-mcp`) and maintains open-source projects under `github.com/1749-io` (including `room-by-room` and `simba-mcp`). Upstream open-source libraries such as PyMC, PyMC-Marketing, and Daimon (https://github.com/pymc-labs/daimon) are separate projects governed by PyMC / PyMC Labs; 1749 builds on top of them transparently without claiming ownership of upstream PyMC Labs projects.",
        "",
        "## 2. Public products and MCP servers",
        "",
    ]

    for p in data["projects"]:
        lines.append(f"### {p['name']} ({p['primary_url']})")
        lines.append("")
        lines.append(p["summary"])
        lines.append("")
        for f in p["facts"]:
            lines.append(f"- {f}")
        for link in p["secondary_links"]:
            lines.append(f"- {link['label']}: {link['href']}")
        lines.append("")

    lines.append("### Quickstart MCP connections for AI assistants")
    lines.append("")
    for srv in data["mcp_servers"]:
        lines.append(f"- **{srv['name']}** (`{srv['id']}`, {srv['license']}):")
        lines.append(f"  - Command: `{srv['quickstart_command']}`")
        lines.append(f"  - PyPI: {srv['pypi']}")
        lines.append(f"  - Repository: {srv['repository']}")
        lines.append(f"  - Documentation: {srv['documentation']}")
        if srv.get("sandbox_endpoint"):
            lines.append(f"  - Read-only synthetic sandbox endpoint (no signup): {srv['sandbox_endpoint']}")
        lines.append("")

    lines.append("## 3. Complete ecosystem directory")
    lines.append("")
    for group in data["ecosystem_groups"]:
        lines.append(f"### {group['title']}")
        lines.append("")
        for link in group["links"]:
            lines.append(f"- [{link['label']}]({link['href']}): {link['detail']}")
        lines.append("")

    lines.append("## 4. Direct consultancy and custom engineering")
    lines.append("")
    for d in data["disciplines"]:
        lines.append(f"### {d['kicker']}: {d['heading']}")
        lines.append("")
        lines.append(d["body"])
        lines.append("")
        lines.append(f"*{d['note']}*")
        lines.append("")
        for item in d["items"]:
            lines.append(f"- **`{item['code']}` ({item['title']})**: {item['detail']}")
        for link in d.get("related_links", []):
            lines.append(f"- Related: [{link['label']}]({link['href']})")
        lines.append("")

    lines.append("## 5. Selected technical writing")
    lines.append("")
    for post in data["featured_writing"]:
        lines.append(f"- [{post['title']}]({post['href']}) ({post['date']} · {post['topic']} · {post['source']}): {post['summary']}")
    lines.append(f"- Full archive: {data['writing_section']['all_posts_url']}")
    lines.append(f"- RSS feed: {data['writing_section']['rss_url']}")
    lines.append("")

    lines.append("## 6. Frequently asked questions")
    lines.append("")
    for item in data["faq_section"]["items"]:
        lines.append(f"### {item['question']}")
        lines.append("")
        lines.append(item["answer"])
        lines.append("")

    return "\n".join(lines)


def build_index_md(data: dict, *, base_url: str) -> str:
    """Clean Markdown mirror of the homepage advertised via rel=alternate type=text/markdown."""
    return build_llms_full_txt(data, base_url=base_url)


def build_privacy_md(data: dict, *, base_url: str) -> str:
    company = data["company"]
    return "\n".join(
        [
            "# Privacy Notice | 1749 Ltd.",
            "",
            f"Canonical URL: {base_url.rstrip('/')}/privacy/",
            f"Last updated: {company['privacy_effective_date']}",
            "",
            f"- **Data controller**: {company['legal_name']} ({company['jurisdiction']}, Company No. {company['company_number']})",
            f"- **Registered office**: {company['registered_office']}",
            f"- **Contact email**: {company['contact_email']}",
            "",
            "## Cookies, analytics, and third-party requests",
            "",
            f"1749.io is a static informational website with self-hosted typography and zero third-party embeds on initial page load before consent. With your explicit consent via the cookie notice, we load Google Analytics 4 ({data['site']['ga4_measurement_id']}) to measure page visits and outbound links. Analytics remains off unless you click Accept, respects Global Privacy Control and Do Not Track signals automatically, and sets no advertising cookies. You can update your choice anytime via Cookie settings in the footer.",
            "",
            "## Direct emails and introductory calls",
            "",
            f"If you email {company['contact_email']} or book an introductory call via {company['booking_url']}, we use the details you send solely to respond to your enquiry, discuss potential work, or manage an active engagement.",
            "",
            "## Separate product sites",
            "",
            "- Simba privacy policy: https://getsimba.ai/privacy/",
            "- Room by Room website: https://roombyroom.1749.io/",
            "",
        ]
    )


def build_mcp_well_known(data: dict, *, base_url: str) -> str:
    payload = {
        "schema_version": "1.0",
        "publisher": {
            "name": data["company"]["legal_name"],
            "url": f"{base_url.rstrip('/')}/",
            "contact": data["company"]["contact_email"],
            "github": data["company"]["github_org"],
        },
        "llms_txt": f"{base_url.rstrip('/')}/llms.txt",
        "servers": data["mcp_servers"],
    }
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def build_agent_card_well_known(data: dict, *, base_url: str) -> str:
    base = base_url.rstrip("/")
    company = data["company"]
    payload = {
        "schema_version": "1.0",
        "name": "1749 Ltd.",
        "url": f"{base}/",
        "description": data["site"]["description"],
        "organization": {
            "legal_name": company["legal_name"],
            "company_number": company["company_number"],
            "jurisdiction": company["jurisdiction"],
            "founder": company["founder"],
        },
        "discovery": {
            "llms_txt": f"{base}/llms.txt",
            "llms_full_txt": f"{base}/llms-full.txt",
            "markdown_home": f"{base}/index.md",
            "mcp_index": f"{base}/.well-known/mcp.json",
            "sitemap": f"{base}/sitemap.xml",
            "sibling_llms_txt": [
                "https://getsimba.ai/llms.txt",
                "https://roombyroom.1749.io/llms.txt",
            ],
        },
        "products": [
            {
                "id": p["id"],
                "name": p["name"],
                "url": p["primary_url"],
                "summary": p["summary"],
            }
            for p in data["projects"]
        ],
        "capabilities": [
            {
                "id": d["id"],
                "name": d["short_label"],
                "summary": d["body"],
            }
            for d in data["disciplines"]
        ],
        "contact": {
            "email": company["contact_email"],
            "booking_url": company["booking_url"],
            "human_approval_required_for": [
                "commercial engagements",
                "order forms",
                "data sharing",
            ],
        },
    }
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def build_robots_txt(*, base_url: str) -> str:
    base = base_url.rstrip("/")
    lines = [
        f"# 1749.io robots & AI discovery policy",
        f"# LLMs: {base}/llms.txt",
        f"# LLMs-Full: {base}/llms-full.txt",
        f"# MCP Index: {base}/.well-known/mcp.json",
        f"# Agent Card: {base}/.well-known/agent-card.json",
        "",
        "User-agent: *",
        "Allow: /",
        "",
    ]
    for bot in AI_CRAWLERS:
        lines.extend([f"User-agent: {bot}", "Allow: /", ""])
    lines.append(f"Sitemap: {base}/sitemap.xml")
    lines.append("")
    return "\n".join(lines)


def build_site(out_dir: Path, *, base_url: str) -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    base_url = base_url.rstrip("/")

    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Copy static assets (CSS, JS, self-hosted OFL fonts)
    assets_out = out_dir / "assets"
    assets_out.mkdir(parents=True, exist_ok=True)

    css_src = ASSETS_SRC / "style.css"
    js_src = ASSETS_SRC / "app.js"
    raw_css = css_src.read_text(encoding="utf-8")
    inline_css = minify_css(raw_css)

    shutil.copy2(css_src, assets_out / "style.css")
    min_js = minify_js(js_src.read_text(encoding="utf-8"))
    js_out = assets_out / "app.js"
    js_out.write_text(min_js, encoding="utf-8", newline="\n")

    fonts_src = ASSETS_SRC / "fonts"
    if fonts_src.exists():
        shutil.copytree(fonts_src, assets_out / "fonts")

    # Icons: SVG favicon, /favicon.ico (zero 404s), 180x180 apple-touch-icon.png
    (assets_out / "favicon.svg").write_text(render_favicon_svg(), encoding="utf-8")
    generate_favicon_ico(out_dir / "favicon.ico")
    generate_apple_touch_png(assets_out / "apple-touch-icon.png")

    # OG PNG: copy curated committed asset if present, otherwise generate deterministically
    og_dest = assets_out / "og-1749.png"
    og_src = ASSETS_SRC / "og-1749.png"
    if og_src.exists():
        shutil.copy2(og_src, og_dest)
    else:
        generate_og_png(og_dest)
    og_dims = png_dimensions(og_dest)

    js_href = f"/assets/app.js?v={asset_hash(js_out)}"

    # Core pages (inter-tag whitespace trimmed for minimal first-flight payload)
    (out_dir / "index.html").write_text(
        minify_html(build_home_html(data, base_url=base_url, inline_css=inline_css, js_href=js_href, og_dims=og_dims)),
        encoding="utf-8",
        newline="\n",
    )

    privacy_dir = out_dir / "privacy"
    privacy_dir.mkdir(parents=True, exist_ok=True)
    (privacy_dir / "index.html").write_text(
        minify_html(build_privacy_html(data, base_url=base_url, inline_css=inline_css, js_href=js_href, og_dims=og_dims)),
        encoding="utf-8",
        newline="\n",
    )

    (out_dir / "404.html").write_text(
        minify_html(build_404_html(data, base_url=base_url, inline_css=inline_css, og_dims=og_dims)),
        encoding="utf-8",
        newline="\n",
    )

    # Legacy redirect stubs
    for redir in data["redirects"]:
        rel = redir["from"].strip("/")
        if not rel:
            continue
        target_dir = out_dir / rel
        target_dir.mkdir(parents=True, exist_ok=True)
        (target_dir / "index.html").write_text(
            minify_html(build_redirect_html(data, redir, base_url=base_url, inline_css=inline_css, og_dims=og_dims)),
            encoding="utf-8",
            newline="\n",
        )

    # Agent SEO & Machine-readable endpoints
    (out_dir / "llms.txt").write_text(build_llms_txt(data, base_url=base_url), encoding="utf-8", newline="\n")
    (out_dir / "llms-full.txt").write_text(build_llms_full_txt(data, base_url=base_url), encoding="utf-8", newline="\n")
    (out_dir / "index.md").write_text(build_index_md(data, base_url=base_url), encoding="utf-8", newline="\n")
    (privacy_dir / "index.md").write_text(build_privacy_md(data, base_url=base_url), encoding="utf-8", newline="\n")

    well_known = out_dir / ".well-known"
    well_known.mkdir(parents=True, exist_ok=True)
    (well_known / "mcp.json").write_text(build_mcp_well_known(data, base_url=base_url), encoding="utf-8", newline="\n")
    (well_known / "agent-card.json").write_text(
        build_agent_card_well_known(data, base_url=base_url), encoding="utf-8", newline="\n"
    )

    # CNAME, .nojekyll, robots.txt, sitemap.xml, site.webmanifest
    (out_dir / "CNAME").write_text(f"{data['site']['domain']}\n", encoding="utf-8")
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")
    (out_dir / "robots.txt").write_text(build_robots_txt(base_url=base_url), encoding="utf-8", newline="\n")

    today = date.today().isoformat()
    sitemap_entries = [
        (f"{base_url}/", "1.0"),
        (f"{base_url}/privacy/", "0.3"),
        (f"{base_url}/llms.txt", "0.7"),
        (f"{base_url}/llms-full.txt", "0.7"),
        (f"{base_url}/index.md", "0.6"),
    ]
    url_blocks = "\n".join(
        f"""  <url>
    <loc>{loc}</loc>
    <lastmod>{today}</lastmod>
    <priority>{prio}</priority>
  </url>"""
        for loc, prio in sitemap_entries
    )
    sitemap = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{url_blocks}
</urlset>
"""
    (out_dir / "sitemap.xml").write_text(sitemap, encoding="utf-8", newline="\n")

    manifest = {
        "name": "1749 Ltd.",
        "short_name": "1749",
        "start_url": "/",
        "display": "standalone",
        "background_color": data["site"]["theme_color"],
        "theme_color": data["site"]["theme_color"],
        "icons": [
            {"src": "/assets/favicon.svg", "sizes": "any", "type": "image/svg+xml"},
            {"src": "/assets/apple-touch-icon.png", "sizes": "180x180", "type": "image/png"},
        ],
    }
    (out_dir / "site.webmanifest").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the static 1749.io website.")
    parser.add_argument("out_dir", nargs="?", default="_site", help="Output directory (default: _site)")
    parser.add_argument("--base-url", default="https://1749.io", help="Canonical site base URL")
    args = parser.parse_args()

    out_path = Path(args.out_dir)
    if not out_path.is_absolute():
        out_path = ROOT / out_path
    build_site(out_path, base_url=args.base_url)
    print(f"Built 1749.io static site into {out_path}")


if __name__ == "__main__":
    main()
