# 1749.io (`1749-site`)

Fast, zero-bloat static company hub for **1749 Ltd.** (`https://1749.io`), built with zero external runtime dependencies (Python 3.12 standard library) and deployed to GitHub Pages.

## Architecture highlights

- **Instant page load**: Zero third-party network requests, self-hosted OFL fonts (`Plus Jakarta Sans` + `Space Grotesk`), inlined minified CSS, deferred vanilla JavaScript, and `content-visibility: auto` on below-the-fold chapters.
- **Human SEO**: Interconnected Schema.org `@graph` JSON-LD (`Organization`, `Person`, `WebSite`, `SoftwareApplication`, `SoftwareSourceCode`, `ItemList` of `Service`s, `FAQPage`), semantic HTML5, canonical URLs, `sitemap.xml`, crisp Open Graph image, and 74 legacy redirect stubs preserving every historical page and blog inbound link.
- **Agent SEO (GEO & MCP discovery)**:
  - `/llms.txt` (`llmstxt.org` concise index) and `/llms-full.txt` (single-fetch technical reference)
  - `/index.md` and `/privacy/index.md` (Markdown mirrors advertised via `rel="alternate" type="text/markdown"`)
  - `/.well-known/mcp.json` (structured index of public `simba-mcp` and `room-by-room` MCP servers)
  - `/.well-known/agent-card.json` (machine-readable company, capability, and human-approval metadata)
  - Explicit AI search crawler allow rules in `/robots.txt` and bidirectional cross-links to `getsimba.ai/llms.txt` and `roombyroom.1749.io/llms.txt`.
- **Ecosystem cross-linking**: Cleanly connects `1749.io` to **Simba** (`getsimba.ai`, `docs.simba-mmm.com`, `simba-mcp` on GitHub and PyPI), **Room by Room** (`roombyroom.1749.io`, 3D & IFC4 gallery, browser playgrounds, GitHub, PyPI, walkthrough film), **`pymc-marketing-sweep`**, selected 2026 technical essays, and direct consultancy services.

## Local development

Requires Python 3.11+ (tested on Python 3.12). No `npm install` or virtual environment is required.

```powershell
# Build the complete static site into _site/
python tools/build_site.py _site --base-url https://1749.io

# Run all link, redirect, SEO, Agent SEO, performance-budget, and copy-hygiene checks
python -m unittest discover -s tests -p "test_*.py" -v

# Build and serve locally on http://127.0.0.1:4174
python tools/preview.py
```

## Updating content

All copy, flagship projects, ecosystem cross-links, consultancy disciplines, featured writing, FAQ items, MCP server entries, company details, and legacy redirects live in [`data/site.json`](data/site.json).

## Deployment

See [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) for the GitHub Pages setup and GoDaddy DNS cutover checklist, including rules to protect `roombyroom.1749.io` and `1749.io` email MX records.
