"""Audit generated pages with axe-core and verify no third-party runtime requests."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

from browser_fixture import ROOT, PUBLIC, chromium_options, fixture_url, launch_fixture

AXE = ROOT / "node_modules/axe-core/axe.min.js"
REPORT = ROOT / "reports/axe.json"
TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]
MOBILE_PAGES = ("", "2026/numbers/", "2026/projects/", "2026/lessons/", "2026/about/", "2026/barista/")


def page_slugs():
    """List generated HTML destinations with directory-style URLs."""
    slugs = []
    for path in sorted(PUBLIC.rglob("*.html")):
        relative = path.relative_to(PUBLIC).as_posix()
        slug = relative.removesuffix("index.html") if relative.endswith("index.html") else relative
        if slug not in ("2026/", "2026/timeline/", "2026/time-capsule/"):
            slugs.append(slug)
    return slugs


def audit_page(browser, base_url, slug, width):
    """Collect WCAG-tagged axe violations and manual-review items for one viewport."""
    page = browser.new_page(viewport={"width": width, "height": 900})
    external = []
    page.on("request", lambda request: external.append(request.url)
            if not request.url.startswith(base_url) and not request.url.startswith("data:") else None)
    try:
        response = page.goto(base_url + slug, wait_until="load")
        assert response and response.ok, slug
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), slug
        page.add_script_tag(path=str(AXE))
        result = page.evaluate("(tags) => axe.run({runOnly: {type: 'tag', values: tags}})", TAGS)
        return {"page": slug or "/", "width": width, "violations": result["violations"],
                "incomplete": result["incomplete"], "external_requests": external}
    finally:
        page.close()


def main():
    """Audit desktop pages and representative mobile views; write results and fail on violations."""
    with TemporaryDirectory() as fixture, sync_playwright() as playwright:
        server = launch_fixture(fixture)
        browser = playwright.chromium.launch(**chromium_options())
        try:
            base = fixture_url(server)
            results = [audit_page(browser, base, slug, 1440) for slug in page_slugs()]
            results.extend(audit_page(browser, base, slug, 390) for slug in MOBILE_PAGES)
        finally:
            browser.close()
            server.shutdown()
            server.server_close()

    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text(json.dumps(results, indent=2) + "\n")
    failures = []
    for result in results:
        location = f"{result['page']} ({result['width']}px)"
        for violation in result["violations"]:
            nodes = [node["target"] for node in violation["nodes"]]
            failures.append(f"{location}: {violation['id']} — {nodes}")
        if result["external_requests"]:
            failures.append(f"{location}: unexpected external requests {result['external_requests']}")
    if failures:
        raise SystemExit("\n".join(failures))
    manual = sum(len(result["incomplete"]) for result in results)
    print(f"{len(results)} automated accessibility audits passed; {manual} rule results need manual review.")


if __name__ == "__main__":
    main()
