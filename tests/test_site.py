"""Automated verification suite for 1749.io static site output, SEO, Agent SEO, and speed budgets."""

from __future__ import annotations

import gzip
import json
import re
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from build_site import AI_CRAWLERS, DATA_PATH, build_site  # noqa: E402


class HtmlInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.h1_count = 0
        self.ids: set[str] = set()
        self.links: list[dict[str, str]] = []
        self.head_links: list[dict[str, str]] = []
        self.has_main = False
        self.has_header = False
        self.has_footer = False
        self.has_inline_style = False
        self.lang = ""
        self.meta_refresh: list[str] = []
        self.canonical = ""
        self.robots = ""
        self.nested_anchors = 0
        self._in_anchor = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k: (v or "") for k, v in attrs}
        if "id" in attr_map and attr_map["id"]:
            self.ids.add(attr_map["id"])
        if tag == "html":
            self.lang = attr_map.get("lang", "")
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "main":
            self.has_main = True
        elif tag == "header":
            self.has_header = True
        elif tag == "footer":
            self.has_footer = True
        elif tag == "style":
            self.has_inline_style = True
        elif tag == "a":
            if self._in_anchor:
                self.nested_anchors += 1
            self._in_anchor = True
            self.links.append(attr_map)
        elif tag == "meta":
            if attr_map.get("http-equiv", "").lower() == "refresh":
                self.meta_refresh.append(attr_map.get("content", ""))
            if attr_map.get("name", "").lower() == "robots":
                self.robots = attr_map.get("content", "")
        elif tag == "link":
            self.head_links.append(attr_map)
            if attr_map.get("rel") == "canonical":
                self.canonical = attr_map.get("href", "")

    def handle_endtag(self, tag: str) -> None:
        if tag == "a":
            self._in_anchor = False


class TestSiteBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        cls.out_dir = Path(cls._tmp.name)
        cls.data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
        build_site(cls.out_dir, base_url="https://1749.io")

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def test_core_files_fonts_icons_and_og_dimensions(self) -> None:
        required = [
            "index.html",
            "index.md",
            "privacy/index.html",
            "privacy/index.md",
            "404.html",
            "CNAME",
            ".nojekyll",
            "robots.txt",
            "sitemap.xml",
            "llms.txt",
            "llms-full.txt",
            ".well-known/mcp.json",
            ".well-known/agent-card.json",
            "site.webmanifest",
            "favicon.ico",
            "assets/style.css",
            "assets/app.js",
            "assets/favicon.svg",
            "assets/apple-touch-icon.png",
            "assets/og-1749.png",
            "assets/fonts/plus-jakarta-sans.woff2",
            "assets/fonts/plus-jakarta-sans.OFL.txt",
            "assets/fonts/space-grotesk.woff2",
            "assets/fonts/space-grotesk.OFL.txt",
        ]
        for rel in required:
            path = self.out_dir / rel
            self.assertTrue(path.exists(), f"Missing built file: {rel}")

        self.assertEqual((self.out_dir / "CNAME").read_text(encoding="utf-8").strip(), "1749.io")

        ico_bytes = (self.out_dir / "favicon.ico").read_bytes()
        self.assertTrue(ico_bytes.startswith(b"\x00\x00\x01\x00"), "favicon.ico must have valid ICO header")

        touch_bytes = (self.out_dir / "assets/apple-touch-icon.png").read_bytes()
        self.assertTrue(touch_bytes.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertEqual(
            (int.from_bytes(touch_bytes[16:20], "big"), int.from_bytes(touch_bytes[20:24], "big")),
            (180, 180),
        )

        og_bytes = (self.out_dir / "assets/og-1749.png").read_bytes()
        self.assertTrue(og_bytes.startswith(b"\x89PNG\r\n\x1a\n"), "og-1749.png must be a valid PNG")
        og_w = int.from_bytes(og_bytes[16:20], "big")
        og_h = int.from_bytes(og_bytes[20:24], "big")
        self.assertGreaterEqual(og_w, 1024)
        self.assertAlmostEqual(og_w / og_h, 1.905, delta=0.05)

        home_html = (self.out_dir / "index.html").read_text(encoding="utf-8")
        self.assertIn(f'<meta property="og:image:width" content="{og_w}">', home_html)
        self.assertIn(f'<meta property="og:image:height" content="{og_h}">', home_html)
        self.assertIn('id="copy-email-status"', home_html)

    def test_performance_zero_third_party_and_inline_css_budget(self) -> None:
        html_path = self.out_dir / "index.html"
        js_path = self.out_dir / "assets/app.js"
        html_text = html_path.read_text(encoding="utf-8")

        inspector = HtmlInspector()
        inspector.feed(html_text)
        self.assertTrue(inspector.has_inline_style, "Homepage should inline minified CSS for zero render-blocking requests")

        # No external render-blocking stylesheets or third-party trackers/fonts
        for link in inspector.head_links:
            self.assertNotEqual(link.get("rel"), "stylesheet", "Homepage must not have render-blocking external stylesheet")
        for third_party in (
            "fonts.googleapis.com",
            "fonts.gstatic.com",
            "googletagmanager.com",
            "google-analytics.com",
            "cdnjs.cloudflare.com",
            "code.jquery.com",
        ):
            self.assertNotIn(third_party, html_text, f"Unexpected third-party asset in homepage: {third_party}")

        # Strict over-the-wire performance budget: gzipped HTML (inline CSS + SVGs + JSON-LD) + 3D particle JS < 30 KB
        html_raw = html_path.read_bytes()
        js_raw = js_path.read_bytes()
        gz_total = len(gzip.compress(html_raw, compresslevel=9)) + len(gzip.compress(js_raw, compresslevel=9))
        self.assertLess(gz_total, 30_000, f"Homepage + JS gzipped payload too large: {gz_total} bytes")
        self.assertLess(len(html_raw) + len(js_raw), 130_000, "Uncompressed homepage + JS exceeded 130 KB")

    def test_css_protects_buttons_and_scroll_margin(self) -> None:
        css = (self.out_dir / "assets/style.css").read_text(encoding="utf-8")
        self.assertIn(".prose-article a:not(.btn)", css)
        self.assertNotRegex(css, r"\.prose-article\s+a\s*\{")
        self.assertIn("scroll-margin-top: 96px;", css)
        self.assertIn("scroll-margin-top: 132px;", css)
        self.assertIn("content-visibility: auto;", css)
        home_html = (self.out_dir / "index.html").read_text(encoding="utf-8")
        self.assertIn("calc(100% - var(--gutter) * 2)", home_html)
        self.assertNotIn("var( -", home_html)

    def test_homepage_semantics_links_and_security(self) -> None:
        html_text = (self.out_dir / "index.html").read_text(encoding="utf-8")
        inspector = HtmlInspector()
        inspector.feed(html_text)

        self.assertEqual(inspector.lang, "en-GB")
        self.assertEqual(inspector.h1_count, 1)
        self.assertTrue(inspector.has_main)
        self.assertTrue(inspector.has_header)
        self.assertTrue(inspector.has_footer)
        self.assertEqual(inspector.nested_anchors, 0, "Nested <a> elements are invalid HTML")
        self.assertEqual(inspector.canonical, "https://1749.io/")
        self.assertIn("dist-observatory", inspector.ids)
        self.assertIn("dist-canvas", inspector.ids)
        self.assertIn("consent-banner", inspector.ids)
        self.assertIn("cookie-settings-btn", inspector.ids)
        self.assertIn('data-ga4="G-LWQ792G852"', html_text)
        self.assertIn("Laplace (1749)", html_text)
        js_text = (self.out_dir / "assets/app.js").read_text(encoding="utf-8")
        for dist_id in ("laplace", "normal", "mixture", "student-t", "dirichlet"):
            self.assertIn(dist_id, js_text, f"Missing hero distribution definition: {dist_id}")
        for gate_token in ("globalPrivacyControl", "doNotTrack", "analytics_storage", "site_1749_consent"):
            self.assertIn(gate_token, js_text, f"Missing consent gate token in app.js: {gate_token}")

        # Verify rich cross-linking across verified 1749 properties
        hrefs = {link.get("href", "") for link in inspector.links}
        for must_link in (
            "https://getsimba.ai/",
            "https://getsimba.ai/mcp-server/",
            "https://getsimba.ai/pymc-marketing/",
            "https://getsimba.ai/custom-models/",
            "https://getsimba.ai/blog/kestrel-powered-by-daimon/",
            "https://docs.simba-mmm.com/",
            "https://github.com/1749-io/simba-mcp",
            "https://pypi.org/project/simba-mcp/",
            "https://roombyroom.1749.io/",
            "https://roombyroom.1749.io/3d-gallery/",
            "https://roombyroom.1749.io/playground/",
            "https://github.com/1749-io/room-by-room",
            "https://pypi.org/project/room-by-room/",
            "https://github.com/1749-io",
            "https://getsimba.ai/blog/mmm-prior-sweep-pymc-marketing/",
            "/llms.txt",
            "/llms-full.txt",
            "/index.md",
            "/.well-known/mcp.json",
            "/.well-known/agent-card.json",
        ):
            self.assertIn(must_link, hrefs, f"Missing expected ecosystem cross-link: {must_link}")

        for link in inspector.links:
            href = link.get("href", "")
            if link.get("target") == "_blank":
                rel = link.get("rel", "")
                self.assertIn("noopener", rel, f"External link missing noopener: {href}")
                self.assertIn("noreferrer", rel, f"External link missing noreferrer: {href}")
            if href.startswith("#"):
                target_id = href[1:]
                self.assertIn(target_id, inspector.ids, f"Broken homepage anchor: {href}")
            elif href.startswith("/"):
                clean = href.split("#")[0].split("?")[0].lstrip("/")
                if clean == "":
                    target_path = self.out_dir / "index.html"
                elif (self.out_dir / clean).is_file():
                    target_path = self.out_dir / clean
                else:
                    target_path = self.out_dir / clean / "index.html"
                self.assertTrue(target_path.exists(), f"Broken internal link: {href}")

    def test_json_ld_knowledge_graph_and_faq_parity(self) -> None:
        html_text = (self.out_dir / "index.html").read_text(encoding="utf-8")
        match = re.search(
            r'<script type="application/ld\+json">(.*?)</script>', html_text, flags=re.DOTALL
        )
        self.assertIsNotNone(match, "Missing JSON-LD block")
        parsed = json.loads(match.group(1))
        graph = parsed.get("@graph", [])
        types: set[str] = set()
        for node in graph:
            t = node.get("@type")
            if isinstance(t, list):
                types.update(t)
            elif isinstance(t, str):
                types.add(t)

        for expected_type in (
            "Organization",
            "Person",
            "WebSite",
            "SoftwareApplication",
            "SoftwareSourceCode",
            "ItemList",
            "FAQPage",
        ):
            self.assertIn(expected_type, types, f"Missing Schema.org type: {expected_type}")

        faq_node = next(n for n in graph if n.get("@type") == "FAQPage")
        self.assertEqual(len(faq_node["mainEntity"]), len(self.data["faq_section"]["items"]))
        for q_node in faq_node["mainEntity"]:
            self.assertIn(q_node["name"], html_text)

    def test_agent_seo_endpoints_valid(self) -> None:
        robots = (self.out_dir / "robots.txt").read_text(encoding="utf-8")
        for bot in AI_CRAWLERS:
            self.assertIn(f"User-agent: {bot}", robots)
        self.assertIn("https://1749.io/llms.txt", robots)
        self.assertIn("https://1749.io/llms-full.txt", robots)
        self.assertIn("https://1749.io/.well-known/mcp.json", robots)

        mcp = json.loads((self.out_dir / ".well-known/mcp.json").read_text(encoding="utf-8"))
        server_ids = {s["id"] for s in mcp["servers"]}
        self.assertEqual(server_ids, {"simba-mcp", "room-by-room"})

        card = json.loads((self.out_dir / ".well-known/agent-card.json").read_text(encoding="utf-8"))
        self.assertEqual(card["organization"]["company_number"], "14604901")
        self.assertIn("https://getsimba.ai/llms.txt", card["discovery"]["sibling_llms_txt"])
        self.assertIn("https://roombyroom.1749.io/llms.txt", card["discovery"]["sibling_llms_txt"])

        llms_txt = (self.out_dir / "llms.txt").read_text(encoding="utf-8")
        llms_full = (self.out_dir / "llms-full.txt").read_text(encoding="utf-8")
        self.assertIn("https://1749.io/llms-full.txt", llms_txt)
        self.assertIn("uvx simba-mcp --demo", llms_full)
        self.assertIn("uvx room-by-room mcp", llms_full)
        self.assertGreater(len(llms_full), len(llms_txt))

    def test_all_legacy_redirects_built_and_valid(self) -> None:
        self.assertGreaterEqual(len(self.data["redirects"]), 74)
        for redir in self.data["redirects"]:
            rel = redir["from"].strip("/")
            stub = self.out_dir / rel / "index.html"
            self.assertTrue(stub.exists(), f"Missing redirect stub for {redir['from']}")
            content = stub.read_text(encoding="utf-8")
            inspector = HtmlInspector()
            inspector.feed(content)
            self.assertIn("noindex", inspector.robots)
            self.assertTrue(
                any(redir["to"] in m for m in inspector.meta_refresh),
                f"Redirect stub for {redir['from']} missing meta refresh to {redir['to']}",
            )

        lt_stub = (
            self.out_dir
            / "learn/f/measuring-marketing-effectiveness-over-the-long-term/index.html"
        )
        self.assertTrue(lt_stub.exists())
        self.assertIn(
            "https://getsimba.ai/blog/long-term-marketing-effects-pymc-marketing/",
            lt_stub.read_text(encoding="utf-8"),
        )

    def test_no_em_dashes_anywhere_in_repo_or_output(self) -> None:
        em_dash = "\u2014"
        text_suffixes = {".html", ".css", ".js", ".json", ".md", ".txt", ".xml", ".yml", ".py"}
        for base in (ROOT, self.out_dir):
            for path in base.rglob("*"):
                if not path.is_file() or path.suffix not in text_suffixes:
                    continue
                if ".git" in path.parts or ("_site" in path.parts and base == ROOT):
                    continue
                if path.name.endswith(".OFL.txt"):
                    continue
                text = path.read_text(encoding="utf-8")
                self.assertNotIn(em_dash, text, f"Found banned em dash in {path}")

    def test_no_stale_legacy_claims_or_private_leaks(self) -> None:
        banned_terms = [
            "Outlon",
            "GoDaddy",
            "Copyright \u00a9 2023",
            "GPT-4",
            "Auto-MMM",
            "MMM-GPT",
            "chat.openai.com",
            "Jellyfish Tech",
            "Frequently Answered Questions",
            "Get in Touch",
            "Goodstuff",
            "Launchpad",
            "Junction 37",
            "ty-stats",
            "simba-lite",
            "kestrel-core",
            "simba-reviewer",
            "1749-finance",
            "pymc-marketing-sweep",
        ]
        for path in self.out_dir.rglob("*"):
            if not path.is_file() or path.suffix not in {".html", ".txt", ".md", ".json", ".xml", ".css", ".js"}:
                continue
            if path.name.endswith(".OFL.txt"):
                continue
            text = path.read_text(encoding="utf-8")
            for term in banned_terms:
                self.assertNotIn(
                    term.lower(),
                    text.lower(),
                    f"Banned stale or private term '{term}' found in {path}",
                )

    def test_privacy_page_includes_required_company_details(self) -> None:
        text = (self.out_dir / "privacy/index.html").read_text(encoding="utf-8")
        for expected in (
            "1749 Ltd.",
            "14604901",
            "6 Swale Drive, Altrincham, England, WA14 4UD",
            "info@1749.io",
            "20 December 2026",
            "self-hosted typography",
            "Google Analytics 4",
            "G-LWQ792G852",
            "Cookie settings",
        ):
            self.assertIn(expected, text)


if __name__ == "__main__":
    unittest.main()
