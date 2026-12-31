"""Test the Barista UI against a mocked API, never a real Gemini endpoint."""
import json
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from browser_fixture import ROOT, chromium_options, fixture_url, launch_fixture


def check_chat(browser, base_url, width):
    """Exercise source-linked answers, menu, follow-up history, breaks and fallback."""
    page = browser.new_page(viewport={"width": width, "height": 900})
    state = {"state": "open", "remaining": 50}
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
    expect(page.get_by_role("status")).to_contain_text("Open for business")
    page.get_by_role("button", name="What projects did Bert build in 2026?").click()
    page.get_by_role("radio", name="Cappuccino").check()
    page.get_by_role("button", name="Ask the barista").click()
    expect(page.locator(".barista-message").last).to_contain_text("Bert built Oreo Flavors.")
    expect(page.locator(".barista-message").last.get_by_role("link", name="Oreo Flavors")).to_have_attribute("href", "https://github.com/cafecitosoftware/oreo-flavors")
    assert orders[0]["menu"] == "cappuccino"
    question = page.get_by_label("Your question")
    question.fill("What about that project?")
    page.get_by_role("button", name="Ask the barista").click()
    expect(page.locator(".barista-message")).to_have_count(4)
    assert orders[1]["history"] == ["What projects did Bert build in 2026?"]
    page.get_by_role("button", name="Clear conversation").click()
    expect(page.locator(".barista-message")).to_have_count(0)
    state.update({"state": "break", "nextOpening": "2027-01-01T16:00:00Z"})
    page.locator("rewind-barista").evaluate("element => element.refresh()")
    expect(page.get_by_role("status")).to_contain_text("On break")
    expect(page.get_by_role("button", name="Ask the barista")).to_be_disabled()
    state.update({"state": "sold-out", "nextOpening": None})
    page.locator("rewind-barista").evaluate("element => element.refresh()")
    expect(page.get_by_role("status")).to_contain_text("out of beans")
    assert len(orders) == 2
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    # Audit actual open UI even though production CI has no live endpoint.
    state.update({"state": "open"})
    page.locator("rewind-barista").evaluate("element => element.refresh()")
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
