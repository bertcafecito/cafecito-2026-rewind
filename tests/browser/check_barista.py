"""Test the Barista UI against a mocked API, never a real Gemini endpoint."""
import json
from tempfile import TemporaryDirectory
from datetime import datetime, timedelta, timezone

from playwright.sync_api import expect, sync_playwright

from browser_fixture import ROOT, chromium_options, fixture_url, launch_fixture

REPORTS = ROOT / "reports"


def capture(page, width, state):
    """Save review screenshots of selected mocked states, never real visitor data."""
    if width in (1440, 390):
        REPORTS.mkdir(exist_ok=True)
        page.screenshot(path=str(REPORTS / f"barista-{state}-{width}.png"), full_page=True)


def check_chat(browser, base_url, width):
    """Exercise source-linked answers, menu, follow-up history, breaks and fallback."""
    page = browser.new_page(viewport={"width": width, "height": 900})
    state = {"policyVersion": "archive-only-v1", "state": "open", "remaining": 50, "visitorRemaining": 5}
    orders = []
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))

    def answer(route):
        """Serve deterministic mock responses, including preflight."""
        headers = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "Content-Type",
                   "Access-Control-Allow-Methods": "GET, POST, OPTIONS"}
        if route.request.method == "OPTIONS":
            route.fulfill(status=204, headers=headers)
        elif route.request.url.endswith("/api/status"):
            route.fulfill(status=200, headers=headers, json=state)
        else:
            orders.append(route.request.post_data_json)
            route.fulfill(status=200, headers=headers, json={"state": "answered", "answer": "Bert built Oreo Flavors.",
                          "sources": [{"title": "Oreo Flavors", "url": "https://github.com/cafecitosoftware/oreo-flavors"}]})

    page.route("https://barista.test/api/**", answer)
    page.goto(base_url + "2026/barista/")
    expect(page.get_by_role("heading", level=1)).to_have_count(1)
    expect(page.get_by_text("Live service is not connected yet.")).to_be_visible()
    # Configure the test component in memory; production CI never contacts Gemini.
    page.evaluate("""async () => {
        await customElements.whenDefined('rewind-barista');
        const barista = document.querySelector('rewind-barista');
        barista.dataset.endpoint = 'https://barista.test';
        barista.connectedCallback();
    }""")
    # An old Worker can be live while Pages has the new UI; don't enable it.
    state.pop("policyVersion")
    page.locator("rewind-barista").evaluate("element => element.refresh()")
    expect(page.locator("rewind-barista form")).not_to_be_visible()
    state["policyVersion"] = "archive-only-v1"
    page.locator("rewind-barista").evaluate("element => element.refresh()")
    expect(page.get_by_role("status")).to_contain_text("Open for business")
    expect(page.locator(".barista-sign-label")).to_have_text("OPEN")
    expect(page.locator(".barista-allowance")).to_contain_text("5 live coffees")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    capture(page, width, "open")
    page.get_by_role("button", name="What projects did Bert build in 2026?").click()
    page.get_by_role("radio", name="Cappuccino").check()
    page.get_by_role("button", name="Ask the barista").click()
    expect(page.locator(".barista-message").last).to_contain_text("Bert built Oreo Flavors.")
    expect(page.locator(".barista-message").last.get_by_role("link", name="Oreo Flavors")).to_have_attribute("href", "https://github.com/cafecitosoftware/oreo-flavors")
    assert orders[0]["menu"] == "cappuccino"
    capture(page, width, "answer")
    question = page.get_by_label("Your archive question")
    question.fill("What about that project?")
    page.get_by_role("button", name="Ask the barista").click()
    expect(page.locator(".barista-message")).to_have_count(4)
    assert orders[1]["history"] == ["What projects did Bert build in 2026?"]
    page.get_by_role("button", name="Clear conversation").click()
    expect(page.locator(".barista-message")).to_have_count(0)
    question.focus()
    state.update({"state": "break", "nextOpening": (datetime.now(timezone.utc) + timedelta(minutes=15)).isoformat()})
    page.locator("rewind-barista").evaluate("element => element.refresh()")
    expect(page.get_by_role("status")).to_contain_text("On break")
    expect(page.locator(".barista-sign-label")).to_have_text("ON BREAK")
    expect(page.locator(".barista-sign")).to_be_focused()
    expect(page.locator(".barista-countdown")).to_contain_text("Next service:")
    capture(page, width, "break")
    expect(page.locator("rewind-barista form")).not_to_be_visible()
    for status, label in (("closed", "CLOSED"), ("unavailable", "OFFLINE"), ("visitor-limit", "OUT OF COFFEES")):
        state.update({"state": status})
        page.locator("rewind-barista").evaluate("element => element.refresh()")
        expect(page.locator(".barista-sign-label")).to_have_text(label)
        expect(page.locator("rewind-barista form")).not_to_be_visible()
        assert not question.is_visible()
        if status == "closed":
            capture(page, width, "closed")
    state.update({"state": "sold-out", "nextOpening": None})
    page.locator("rewind-barista").evaluate("element => element.refresh()")
    expect(page.get_by_role("status")).to_contain_text("out of beans")
    expect(page.locator(".barista-sign-label")).to_have_text("SOLD OUT")
    expect(page.locator("rewind-barista form")).not_to_be_visible()
    capture(page, width, "sold-out")
    # An invalid or missing reopening timestamp must not crash or reveal ordering.
    state.update({"state": "closed", "nextOpening": "invalid-date"})
    page.locator("rewind-barista").evaluate("element => element.refresh()")
    expect(page.locator(".barista-countdown")).to_be_hidden()
    expect(page.locator("rewind-barista form")).not_to_be_visible()
    assert len(orders) == 2
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    # Audit actual open UI even though production CI has no live endpoint.
    state.update({"state": "open"})
    page.locator("rewind-barista").evaluate("element => element.refresh()")
    expect(page.locator("rewind-barista form")).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.locator("rewind-barista").evaluate("element => element.displayStatus({state:'open', visitorRemaining:4, cooldownUntil:new Date(Date.now()+60000).toISOString()})")
    expect(page.get_by_role("button", name="Ask the barista in", exact=False)).to_be_disabled()
    question.fill("A draft question")
    page.locator("rewind-barista").evaluate("element => element.displayStatus({state:'open', visitorRemaining:4})")
    expect(question).to_have_value("A draft question")
    expect(page.get_by_role("button", name="Ask the barista", exact=True)).to_be_enabled()
    page.add_script_tag(path=str(ROOT / "node_modules/axe-core/axe.min.js"))
    violations = page.evaluate("async () => (await axe.run({runOnly: {type:'tag',values:['wcag2a','wcag2aa','wcag21aa']}})).violations")
    assert not violations, json.dumps(violations)
    assert not errors, errors
    page.close()


def main():
    """Validate desktop, small mobile, and no-JavaScript states."""
    with TemporaryDirectory() as fixture, sync_playwright() as playwright:
        server = launch_fixture(fixture)
        browser = playwright.chromium.launch(**chromium_options())
        try:
            base_url = fixture_url(server)
            for width in (1440, 390, 320):
                check_chat(browser, base_url, width)
                print(f"{width}px: Barista chat, source links, quotas and accessibility passed.")
            page = browser.new_page(java_script_enabled=False)
            page.goto(base_url + "2026/barista/")
            expect(page.get_by_text("Live service is not connected yet.")).to_be_visible()
            expect(page.locator("rewind-barista form")).not_to_be_visible()
            expect(page.get_by_role("heading", name="Self-service menu")).to_be_visible()
            page.close()
        finally:
            browser.close()
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    main()
