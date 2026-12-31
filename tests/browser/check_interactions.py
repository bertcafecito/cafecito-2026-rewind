"""Optional real-browser interaction and progressive enhancement regression checks."""
import json
import os
from mimetypes import guess_type
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[2]
PUBLIC = ROOT / "public"
PREFIX = "/cafecito-2026-rewind/"
ORIGIN = "http://preview.test"


def serve_fixture(route):
    """Serve built HTML and fingerprinted assets directly, without external network requests."""
    url = urlsplit(route.request.url)
    if url.hostname != "preview.test" or not url.path.startswith(PREFIX):
        route.abort()
        return
    path = (PUBLIC / url.path.removeprefix(PREFIX)).resolve()
    if not path.is_relative_to(PUBLIC):
        route.fulfill(status=403, body="Forbidden")
        return
    if path.is_dir():
        path /= "index.html"
    if path.is_file():
        route.fulfill(status=200, content_type=guess_type(str(path))[0] or "application/octet-stream",
                      body=path.read_bytes())
    else:
        route.fulfill(status=404, body="Not found")


def navigate(page, slug):
    """Open one archive page and verify it fits the viewport."""
    response = page.goto(ORIGIN + PREFIX + slug, wait_until="load")
    assert response.status == 200, slug
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), slug
    expect(page.locator("h1")).to_have_count(1)


def check_numbers(page, snapshot):
    """Switch chart metrics, check exact values, and exercise top-five language sorting."""
    navigate(page, "2026/numbers/")
    activity = page.locator("rewind-activity-chart")
    expect(activity.locator(".bar-row")).to_have_count(len(snapshot["monthly"]))
    activity.get_by_label("Activity metric").select_option("pull_requests")
    expect(activity.get_by_role("status")).to_contain_text(str(snapshot["totals"]["pull_requests"]) + " total")
    activity.get_by_label("Activity metric").select_option("releases")
    expect(activity.get_by_role("status")).to_contain_text(str(snapshot["totals"]["releases"]) + " total")
    repository = page.locator("rewind-repository-chart")
    repository.get_by_label("Repository metric").select_option("pull_requests")
    expect(repository.locator(".bar-row")).to_have_count(snapshot["totals"]["repositories"])
    expect(repository.get_by_role("status")).not_to_contain_text(" total")
    language = page.locator("rewind-language-chart")
    language.get_by_label("Languages shown").select_option("5")
    expect(language.locator(".bar-row")).to_have_count(min(5, len(snapshot["language_bytes"])))
    language.get_by_label("Languages shown").select_option("all")
    expect(language.locator(".bar-row")).to_have_count(len(snapshot["language_bytes"]))
    expect(page.locator("table")).to_have_count(3)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def check_projects(page):
    """Exercise search, combined filters, empty states and reset."""
    navigate(page, "2026/projects/")
    explorer = page.locator("rewind-project-explorer")
    total = explorer.locator("[data-project]").count()
    expect(explorer.get_by_role("status")).to_contain_text(f"{total} of {total}")
    explorer.get_by_label("Search projects").fill("Oreo")
    expect(explorer.locator("[data-project]:visible")).to_have_count(1)
    explorer.get_by_label("Technology").select_option("Scrapy")
    expect(explorer.locator("[data-project]:visible")).to_have_count(0)
    expect(explorer.get_by_role("status")).to_contain_text("No matching projects")
    explorer.get_by_role("button", name="Reset filters").click()
    expect(explorer.locator("[data-project]:visible")).to_have_count(total)
    explorer.get_by_label("Category").select_option("Data engineering")
    expect(explorer.locator("[data-project]:visible")).to_have_count(1)
    explorer.get_by_role("button", name="Reset filters").click()
    expect(explorer.get_by_label("Search projects")).to_be_focused()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def check_timeline(page, milestones):
    """Filter by month and category, verify details state and reset."""
    navigate(page, "2026/timeline/")
    timeline = page.locator("rewind-timeline-filter")
    expect(timeline.locator("[data-milestone]:visible")).to_have_count(len(milestones))
    selected = milestones[0]
    month = selected["date"][:7]
    expected = sum(item["date"].startswith(month) and item["category"] == selected["category"]
                   for item in milestones)
    timeline.get_by_label("Month").select_option(month)
    timeline.get_by_label("Category").select_option(selected["category"])
    expect(timeline.locator("[data-milestone]:visible")).to_have_count(expected)
    timeline.get_by_role("button", name="Collapse visible details").click()
    expect(timeline.locator("[data-milestone]:visible details[open]")).to_have_count(0)
    timeline.get_by_role("button", name="Expand visible details").click()
    expect(timeline.locator("[data-milestone]:visible details[open]")).to_have_count(expected)
    timeline.get_by_role("button", name="Reset filters").click()
    expect(timeline.locator("[data-milestone]:visible")).to_have_count(len(milestones))


def check_fallback(browser, milestones):
    """Confirm the full server-rendered content remains available with scripts disabled."""
    page = browser.new_page(viewport={"width": 390, "height": 844}, java_script_enabled=False)
    page.route("**/*", serve_fixture)
    navigate(page, "2026/numbers/")
    expect(page.locator("table")).to_have_count(3)
    expect(page.locator(".chart-enhancement")).to_have_count(0)
    navigate(page, "2026/projects/")
    expect(page.locator("[data-project]")).to_have_count(5)
    expect(page.locator(".filter-enhancement")).to_have_count(0)
    navigate(page, "2026/timeline/")
    expect(page.locator("[data-milestone] details[open]")).to_have_count(len(milestones))
    page.close()


def main():
    """Run desktop and mobile interactions plus no-JavaScript coverage."""
    snapshot = json.loads((ROOT / "data/2026/github.json").read_text())
    milestones = json.loads((ROOT / "data/2026/milestones.json").read_text())["milestones"]
    with sync_playwright() as playwright:
        executable = os.getenv("CHROMIUM_EXECUTABLE")
        launch = {"args": ["--no-sandbox", "--disable-gpu", "--disable-software-rasterizer",
                           "--disable-webgl", "--no-zygote"]}
        if executable:
            launch["executable_path"] = executable
        browser = playwright.chromium.launch(**launch)
        for width in (1440, 390, 320):
            page = browser.new_page(viewport={"width": width, "height": 900})
            page.route("**/*", serve_fixture)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            check_numbers(page, snapshot)
            check_projects(page)
            check_timeline(page, milestones)
            assert not errors, errors
            print(f"{width}px: chart, project and timeline interactions passed.")
            if os.getenv("REWIND_SCREENSHOTS"):
                navigate(page, "2026/numbers/")
                page.screenshot(path=f"/tmp/rewind-v4-numbers-{width}.png", full_page=True)
                navigate(page, "2026/projects/")
                page.screenshot(path=f"/tmp/rewind-v4-projects-{width}.png", full_page=True)
            page.close()
        check_fallback(browser, milestones)
        print("No-JavaScript fallback passed.")
        browser.close()


if __name__ == "__main__":
    main()
