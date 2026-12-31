"""Measure representative pages with Lighthouse; report targets without flaky score gates."""
import json
import os
import subprocess
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

from browser_fixture import ROOT, fixture_url, launch_fixture

REPORTS = ROOT / "reports"
PAGES = {"home": "", "numbers": "2026/numbers/", "lessons": "2026/lessons/", "projects": "2026/projects/"}
TARGETS = {"performance": 95, "accessibility": 100, "best-practices": 100, "seo": 100}


def audit_page(base_url, name, slug, chrome):
    """Run a mobile Lighthouse audit against the local minified production build."""
    output = REPORTS / f"lighthouse-{name}.json"
    command = [
        "node", str(ROOT / "node_modules/lighthouse/cli/index.js"), base_url + slug,
        "--quiet", "--only-categories=performance,accessibility,best-practices,seo",
        "--output=json", f"--output-path={output}",
        "--chrome-flags=--headless --no-sandbox --disable-dev-shm-usage",
        "--no-enable-error-reporting",
    ]
    subprocess.run(command, check=True, env={**os.environ, "CHROME_PATH": chrome}, timeout=120)
    report = json.loads(output.read_text())
    if report.get("runtimeError"):
        raise RuntimeError(f"Lighthouse failed for {name}: {report['runtimeError']}")
    return {category: round(report["categories"][category]["score"] * 100) for category in TARGETS}


def main():
    """Write Lighthouse reports and a compact summary; thresholds are review targets."""
    REPORTS.mkdir(exist_ok=True)
    chrome = os.getenv("CHROMIUM_EXECUTABLE")
    if not chrome:
        with sync_playwright() as playwright:
            chrome = playwright.chromium.executable_path
    with TemporaryDirectory() as fixture:
        server = launch_fixture(fixture)
        try:
            scores = {name: audit_page(fixture_url(server), name, slug, chrome)
                      for name, slug in PAGES.items()}
        finally:
            server.shutdown()
            server.server_close()
    (REPORTS / "lighthouse-summary.json").write_text(json.dumps(scores, indent=2) + "\n")
    for name, result in scores.items():
        print(f"{name}: {result}")
        for category, target in TARGETS.items():
            if result[category] < target:
                print(f"Review {name} {category}: {result[category]} / target {target}")


if __name__ == "__main__":
    main()
