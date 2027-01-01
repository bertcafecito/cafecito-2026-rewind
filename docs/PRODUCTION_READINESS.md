# Production readiness

The published archive is a static Hugo build and needs no runtime services. Audit libraries are development-only; no npm or Python audit packages are deployed. The final-year GitHub snapshot covers the full 2026 UTC window; the approved writing is unchanged.

## Review checklist

- Validate source data, the minified Hugo build, Python unit/site tests and native JavaScript unit tests.
- Review home, archive, numbers, projects, timeline, lessons, about and time capsule at desktop and mobile widths. The browser suite checks keyboard skip links, search, filters, expandable details, downloads, print and no-JavaScript fallback at 1440, 390 and 320 pixels.
- Automated axe checks cover generated pages at desktop width plus representative mobile views, using WCAG 2.0/2.1 A and AA and available WCAG 2.2 AA rules. They detect violations but do not certify WCAG conformance. Review incomplete results in the report, inspect contrast, run keyboard and screen-reader checks, and confirm understandable labels and reading order.
- Review page-specific metadata, valid JSON-LD, canonical URLs, the sitemap, project-subpath robots.txt, 404 noindex, link fragments and asset integrity. On project-hosted Pages, only the hosting origin controls the authoritative domain-root robots.txt.
- Verify that approved writing, not private notes or drafts, is present. Browser audits reject off-project runtime requests. CI retains read-only contents permission; the Pages deploy job retains only the required pages and ID-token permissions. Checkout credentials are not persisted.
- Review the GitHub Pages deployment workflow after merging; confirm live pages, links, both downloads, and the release version in the footer. Do not claim a successful deployment until the workflow succeeds.

## Repeatable checks

From the repository root with the pinned tools installed:

```sh
python scripts/validate_data.py
hugo --gc --minify --panicOnWarning
python -m unittest discover -s tests -v
npm ci --ignore-scripts
npm test
python -m pip install -r requirements-browser.txt
python -m playwright install chromium
python tests/browser/check_interactions.py
python tests/browser/check_accessibility.py
python tests/browser/check_lighthouse.py
```

CI installs Chromium with system dependencies and has a 20-minute limit. Browser scripts use Playwright's installed Chromium by default; set `CHROMIUM_EXECUTABLE` for an alternate local Chromium executable. Tests use a loopback-only HTTP server with the actual Pages project subpath.

## Audit targets and budgets

| Metric | Target / budget |
| --- | --- |
| Lighthouse performance | 95 |
| Lighthouse accessibility, best practices, SEO | 100 each |
| CSS resource | 25 KB |
| JavaScript resource | 20 KB |
| Image resource | 100 KB |
| Total HTML + referenced CSS, JS, images (per page, raw bytes) | 175 KB |

The resource budgets and automated accessibility violations are deterministic test gates. Lighthouse's mobile scores for home, numbers and time capsule are review targets, not flaky score assertions: CPU, browser, throttling and hosting can influence scores. Reports are written into the ignored `reports/` directory and uploaded as `production-audits` by CI even when a check fails. Inspect the numeric scores and actionable audit findings rather than treating a report as certification.

## Final annual snapshot

1. Wait until January 1, 2027 at 00:00 UTC (December 31, 2026 at 7 PM Eastern). Collect the following morning if convenient.
2. Run the read-only **Collect Archive Data** GitHub Actions workflow on main and download its validated JSON artifact.
3. Review the scope, release dates and counts before copying only `github.json`, `repositories.json` and `metadata.json` into a dedicated refresh branch. Do not overwrite editorial stories.
4. Run `python scripts/validate_data.py --require-complete-year`, then the production checks above. Confirm the rendered snapshot no longer says partial-year.
5. Submit a PR for Bert's review. After the merge and successful deployment, verify the website and downloadable archive.
6. Manually run **Deploy Barista Worker** on main with the same intended live mode to rebuild its generated public fact catalog from the final data. Verify health and one supported activity question when open. Never change quota limits or expose credentials.
7. Verify the stable release and tag; release only once the deployed surfaces agree with the final snapshot.

The source snapshot is intentionally not fabricated or advanced before the end of the year. The final snapshot remains a scoped public GitHub history, not a complete record of all work.
