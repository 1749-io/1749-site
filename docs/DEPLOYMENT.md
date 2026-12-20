# Deploying 1749.io to GitHub Pages

This runbook covers publishing `1749-site` to GitHub Pages and cutting `1749.io` over from GoDaddy Website Builder without disrupting `roombyroom.1749.io` or company email.

## 1. Create the GitHub repository and enable Pages

1. Create `1749-io/1749-site` on GitHub and push the `main` branch.
2. In repository **Settings -> Pages**:
   - Set **Source** to **GitHub Actions**.
   - Confirm the custom domain is `1749.io` (also emitted via `_site/CNAME`).
3. Confirm `.github/workflows/pages.yml` finishes green on `main`.

## 2. GoDaddy DNS cutover checklist

Before changing any DNS records in GoDaddy, export or screenshot the existing zone file.

### Records to PRESERVE untouched

- **Email (`MX`, `TXT` SPF/DKIM/DMARC, Autodiscover `CNAME`)**: Do not alter or delete any mail records for `1749.io`.
- **Subdomains**: Preserve the `CNAME` for `roombyroom.1749.io` (and any other active `*.1749.io` subdomains).

### Apex and `www` records to update for GitHub Pages

Remove the old GoDaddy Website Builder `A` record(s) for `@` and replace them with GitHub Pages apex records:

| Type | Name | Value | TTL |
| --- | --- | --- | --- |
| `A` | `@` | `185.199.108.153` | 600 |
| `A` | `@` | `185.199.109.153` | 600 |
| `A` | `@` | `185.199.110.153` | 600 |
| `A` | `@` | `185.199.111.153` | 600 |
| `AAAA` | `@` | `2606:50c0:8000::153` | 600 |
| `AAAA` | `@` | `2606:50c0:8001::153` | 600 |
| `AAAA` | `@` | `2606:50c0:8002::153` | 600 |
| `AAAA` | `@` | `2606:50c0:8003::153` | 600 |
| `CNAME` | `www` | `1749-io.github.io` | 600 |

## 3. Enforce HTTPS and verify cutover

1. Wait for DNS propagation, then enable **Enforce HTTPS** in GitHub Pages settings.
2. Verify all checks after cutover:
   - `https://1749.io/` returns HTTP 200 with the new landing page.
   - `https://www.1749.io/` redirects cleanly to `https://1749.io/`.
   - `https://1749.io/privacy/` loads the 1749 Ltd. privacy notice.
   - `https://1749.io/learn/f/measuring-marketing-effectiveness-over-the-long-term/` redirects cleanly to `https://getsimba.ai/blog/long-term-marketing-effects-pymc-marketing/`.
   - `https://1749.io/privacy-policy/` redirects to `https://1749.io/privacy/`.
   - `https://roombyroom.1749.io/` still resolves and loads cleanly.
   - Send a test email to `info@1749.io` and confirm normal delivery.
3. Once verified for 48 hours, cancel the legacy GoDaddy Websites + Marketing subscription.
