# 1749.io Website Repository Rules

This repository owns the static company hub website at `https://1749.io`, operated by 1749 Ltd.

## Editorial and writing standards

- Use British English across all public copy, metadata, alt text, documentation, and comments (`modelling`, `optimisation`, `licence`, `programme`, `modernisation`).
- Never use em dashes anywhere in prose, copy, metadata, comments, or documentation.
- Keep headings and copy direct and descriptive. Name the subject, capability, or next step cleanly. Avoid slogans, teasers, clickbait, and paired sentence fragments.
- Keep `1749.io` intentionally minimal: it is a calm company directory pointing to dedicated product sites (`getsimba.ai`, `roombyroom.1749.io`) and summarising direct consultancy and engineering capabilities. Do not rebuild a multi-page blog or legacy tool catalogue here.

## Scope and privacy boundaries

- Never publish client names, confidential client work, private internal repositories, or unpublished private packages on `1749.io`.
- Keep PyMC Labs projects and intellectual property distinct from 1749 Ltd.'s own offerings.
- Keep all factual claims (legal entity, company number, registered office, product capabilities, licences, and links) aligned with verified sources.

## Build, preview, and verification

The site uses zero external runtime dependencies (Python 3.12 standard library only).

```powershell
python tools/build_site.py _site
python -m unittest discover -s tests -p "test_*.py" -v
python tools/preview.py
```

Always run both the build and the full test suite before committing changes. Keep all GitHub Actions pinned to full commit SHAs.
