"""Real-browser interaction and progressive enhancement regression checks."""
import json
import os
from tempfile import TemporaryDirectory
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from browser_fixture import ROOT, PUBLIC, PREFIX, chromium_options, launch_fixture

ORIGIN = ""


def navigate(page, slug):
    """Open one archive page and verify it fits the viewport."""
    response = page.goto(ORIGIN + PREFIX + slug, wait_until="load")
    assert response.status == 200, slug
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), slug
    expect(page.locator("h1")).to_have_count(1)
    # The skip link must move keyboard focus rather than only scroll the viewport.
    page.keyboard.press("Tab")
    expect(page.locator(".skip-link")).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.locator("main")).to_be_focused()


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


def check_capsule(page, memories):
    """Exercise memory filters, complete downloads, letter details, and unfiltered print."""
    navigate(page, "2026/time-capsule/")
    page.get_by_role("navigation", name="Time capsule sections").get_by_role("link", name="Reflections").click()
    assert page.evaluate("location.hash") == "#capsule-reflections"
    explorer = page.locator("rewind-memory-explorer")
    total = explorer.locator("[data-memory]").count()
    expect(explorer.get_by_role("status")).to_contain_text(f"{total} of {total}")
    selected = memories[0]
    month = selected["date"][:7]
    explorer.get_by_label("Memory month").select_option(month)
    explorer.get_by_label("Memory category").select_option(selected["category"])
    expected = explorer.locator(f'[data-memory][data-date^="{month}"][data-category="{selected["category"]}"]').count()
    expect(explorer.locator("[data-memory]:visible")).to_have_count(expected)
    categories = {item["category"] for item in memories}
    missing = categories - {item["category"] for item in memories if item["date"].startswith(month)}
    if missing:
        explorer.get_by_label("Memory category").select_option(sorted(missing)[0])
        expect(explorer.get_by_role("status")).to_contain_text("No matching memories")
    with page.expect_download() as download:
        page.get_by_role("link", name="Download JSON").click()
    export = json.loads(Path(download.value.path()).read_text())
    assert len(export["memories"]) == total
    with page.expect_download() as download:
        page.get_by_role("link", name="Download Markdown").click()
    assert "# Cafecito 2026 Time Capsule" in Path(download.value.path()).read_text()
    page.emulate_media(media="print")
    expect(page.locator(".capsule-print .print-memory:visible")).to_have_count(total)
    expect(page.locator(".capsule-screen")).not_to_be_visible()
    page.emulate_media(media="screen")
    explorer.get_by_role("button", name="Reset memory filters").click()
    expect(explorer.locator("[data-memory]:visible")).to_have_count(total)
    expect(explorer.get_by_label("Memory month")).to_be_focused()
    page.locator(".capsule-envelope summary").click()
    expect(page.locator(".capsule-envelope")).to_have_attribute("open", "")
    expect(page.locator(".letter-paper")).to_be_visible()
    # Stub only the system dialog, which Playwright cannot automate in headless mode.
    page.evaluate("window.print = () => { window.printRequested = true; }")
    page.get_by_role("button", name="Print / save PDF").click()
    assert page.evaluate("window.printRequested")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def check_fallback(browser, milestones, memories):
    """Confirm the full server-rendered content remains available with scripts disabled."""
    page = browser.new_page(viewport={"width": 390, "height": 844}, java_script_enabled=False)
    navigate(page, "2026/numbers/")
    expect(page.locator("table")).to_have_count(3)
    expect(page.locator(".chart-enhancement")).to_have_count(0)
    navigate(page, "2026/projects/")
    expect(page.locator("[data-project]")).to_have_count(5)
    expect(page.locator(".filter-enhancement")).to_have_count(0)
    navigate(page, "2026/timeline/")
    expect(page.locator("[data-milestone] details[open]")).to_have_count(len(milestones))
    navigate(page, "2026/time-capsule/")
    expect(page.locator("[data-memory]")).to_have_count(len(memories))
    expect(page.locator(".filter-enhancement")).to_have_count(0)
    expect(page.get_by_role("link", name="Download Markdown")).to_be_visible()
    expect(page.get_by_role("link", name="Download JSON")).to_be_visible()
    page.locator(".capsule-envelope summary").click()
    expect(page.locator(".letter-paper")).to_be_visible()
    page.close()


def main():
    """Run desktop and mobile interactions plus no-JavaScript coverage."""
    snapshot = json.loads((ROOT / "data/2026/github.json").read_text())
    milestones = json.loads((ROOT / "data/2026/milestones.json").read_text())["milestones"]
    memories = json.loads((PUBLIC / "downloads/cafecito-2026-time-capsule.json").read_text())["memories"]
    with TemporaryDirectory() as fixture, sync_playwright() as playwright:
        server = launch_fixture(fixture)
        global ORIGIN
        ORIGIN = f"http://127.0.0.1:{server.server_port}"
        browser = playwright.chromium.launch(**chromium_options())
        for width in (1440, 390, 320):
            page = browser.new_page(viewport={"width": width, "height": 900})
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            check_numbers(page, snapshot)
            check_projects(page)
            check_timeline(page, milestones)
            check_capsule(page, memories)
            assert not errors, errors
            print(f"{width}px: chart, project, timeline and time capsule interactions passed.")
            if os.getenv("REWIND_SCREENSHOTS"):
                navigate(page, "2026/time-capsule/")
                page.screenshot(path=f"/tmp/rewind-v5-capsule-{width}.png", full_page=True)
                navigate(page, "2026/numbers/")
                page.screenshot(path=f"/tmp/rewind-v4-numbers-{width}.png", full_page=True)
                navigate(page, "2026/projects/")
                page.screenshot(path=f"/tmp/rewind-v4-projects-{width}.png", full_page=True)
            page.close()
        check_fallback(browser, milestones, memories)
        print("No-JavaScript fallback passed.")
        browser.close()
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
