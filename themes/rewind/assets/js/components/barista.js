import { makeElement } from "../utils/dom-utils.js";

const signs = {
    open: "OPEN", break: "ON BREAK", closed: "CLOSED", "sold-out": "SOLD OUT",
    "visitor-limit": "OUT OF COFFEES", unavailable: "OFFLINE"
};

const messages = {
    open: "Open for business — coffee is brewing!",
    break: "On break — even baristas need a little coffee time.",
    closed: "Closed — the archive itself is always open.",
    "sold-out": "We're out of beans today! Come back tomorrow.",
    "visitor-limit": "You've used your daily coffee allowance. Come back tomorrow!",
    "special-limit": "You've already enjoyed today's Cafecito Special. Try another drink.",
    "slow-down": "Let your coffee cool for a minute before ordering again.",
    busy: "The counter is busy. Try again in a minute.",
    unavailable: "The barista is temporarily unavailable. The archive is still open.",
    invalid: "Please ask a question of 500 characters or fewer.",
    refused: "That is outside the 2026 archive menu."
};

/** Render a chat message using text nodes and verified HTTPS source links. */
function addMessage(log, name, text, sources = [], visitor = false) {
    const article = makeElement("article", `barista-message${visitor ? " visitor" : ""}`);
    article.append(makeElement("strong", "", name), makeElement("p", "", text));
    if (sources.length) {
        article.append(makeElement("strong", "", "Archive sources"));
        const list = makeElement("ul");
        for (const source of sources) {
            let url;
            try { url = new URL(source.url); } catch { continue; }
            if (url.protocol !== "https:") continue;
            const link = makeElement("a", "", source.title);
            link.href = url.href;
            const item = makeElement("li");
            item.append(link);
            list.append(item);
        }
        article.append(list);
    }
    log.append(article);
}

/** Native component: browser-session history, no persistent visitor chat storage. */
export class RewindBarista extends HTMLElement {
    /** Initialize only on the Barista page and only when an endpoint is configured. */
    connectedCallback() {
        if (this.initialized || !this.dataset.endpoint) return;
        this.initialized = true;
        this.endpoint = this.dataset.endpoint.replace(/\/$/, "");
        this.history = [];
        this.form = this.querySelector("form");
        this.log = this.querySelector("[role=log]");
        this.question = this.querySelector("textarea");
        this.statusText = this.querySelector(".barista-status");
        this.sign = this.querySelector(".barista-sign");
        this.signLabel = this.querySelector(".barista-sign-label");
        this.allowance = this.querySelector(".barista-allowance");
        this.cooldown = this.querySelector(".barista-cooldown");
        this.countdown = this.querySelector(".barista-countdown");
        this.submit = this.form.querySelector("[type=submit]");
        this.form.addEventListener("submit", event => {
            event.preventDefault();
            this.ask();
        });
        this.querySelectorAll(".barista-suggestion").forEach(button => button.addEventListener("click", () => {
            this.question.value = button.textContent;
            this.question.focus();
        }));
        this.querySelector(".barista-clear").addEventListener("click", () => {
            this.history = [];
            this.log.replaceChildren();
            this.question.value = "";
            this.question.focus();
        });
        this.refresh();
        this.poll = setInterval(() => this.refresh(), 60000);
        this.clock = setInterval(() => this.updateCountdown(), 1000);
    }

    /** Stop timers if the component is detached. */
    disconnectedCallback() {
        clearInterval(this.poll);
        clearInterval(this.clock);
    }

    /** Use only the configured server URL and a bounded request timeout. */
    async request(path, options = {}) {
        const response = await fetch(this.endpoint + path, { ...options, signal: AbortSignal.timeout(25000) });
        return response.json();
    }

    /** Reflect authoritative backend status; the UI never grants usage. */
    displayStatus(result) {
        const state = result.state;
        const message = messages[state] || messages.unavailable;
        const label = signs[state] || signs.unavailable;
        // Keep the live region stable during routine polling.
        if (this.statusText.textContent !== message) this.statusText.textContent = message;
        if (this.signLabel.textContent !== label) this.signLabel.textContent = label;
        this.open = state === "open";
        this.nextOpening = result.nextOpening;
        this.sign.dataset.state = signs[state] ? state : "unavailable";
        if (!this.open && this.form.contains(document.activeElement)) this.sign.focus();
        this.form.hidden = !this.open;
        this.allowance.hidden = !this.open || !Number.isInteger(result.visitorRemaining);
        this.allowance.textContent = this.allowance.hidden ? "" : `${result.visitorRemaining} live coffees remaining today (cached and local answers are free).`;
        this.cooldownUntil = result.cooldownUntil;
        this.updateOrderControls();
        this.updateCountdown();
    }

    /** Refresh availability without requesting Gemini. */
    async refresh() {
        if (this.pending) return;
        try {
            const result = await this.request("/api/status");
            // Pages can deploy before the Worker; do not offer chat against an older policy.
            this.displayStatus(result.policyVersion === "archive-only-v1" ? result : { state: "unavailable" });
        }
        catch { this.displayStatus({ state: "unavailable" }); }
    }

    /** The server provides the cooldown deadline; the UI cannot grant an order. */
    updateOrderControls() {
        const seconds = Math.max(0, Math.ceil((Date.parse(this.cooldownUntil) - Date.now()) / 1000)) || 0;
        this.submit.disabled = !this.open || this.pending || seconds > 0;
        const submitLabel = seconds ? `Ask the barista in ${seconds}s` : "Ask the barista";
        if (this.submit.textContent !== submitLabel) this.submit.textContent = submitLabel;
        this.cooldown.textContent = seconds ? "Let your coffee cool before ordering again." : "";
    }

    /** Countdown is visual only; the server remains the time authority. */
    updateCountdown() {
        this.updateOrderControls();
        const openingTime = Date.parse(this.nextOpening);
        if (this.open || !Number.isFinite(openingTime)) { this.countdown.textContent = ""; return; }
        const seconds = Math.max(0, Math.ceil((openingTime - Date.now()) / 1000));
        const hours = Math.floor(seconds / 3600);
        const minutes = Math.floor(seconds % 3600 / 60);
        const opening = new Intl.DateTimeFormat("en-US", { timeZone: "America/New_York",
            weekday: "short", hour: "numeric", minute: "2-digit" }).format(new Date(openingTime));
        this.countdown.textContent = `Next service: ${opening} Eastern · ${hours}h ${minutes}m ${seconds % 60}s.`;
    }

    /** Submit one order, preserving a bounded in-memory question history. */
    async ask() {
        const question = this.question.value.trim();
        if (!question || !this.open || this.pending || this.submit.disabled) return;
        const coffee = new FormData(this.form).get("coffee");
        this.pending = true;
        this.submit.disabled = true;
        this.querySelector(".barista-clear").disabled = true;
        this.question.value = "";
        this.statusText.textContent = "Brewing your answer…";
        addMessage(this.log, "You", question, [], true);
        try {
            const result = await this.request("/api/chat", {
                method: "POST", headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ question, menu: coffee, history: this.history.slice(-3) })
            });
            if (["answered", "refused", "local"].includes(result.state)) {
                addMessage(this.log, result.state === "answered" ? "2026 Barista · Gemini-assisted" : "2026 Barista",
                    result.answer, result.sources);
                if (result.state === "answered") this.history = [...this.history, question].slice(-3);
            } else {
                addMessage(this.log, "2026 Barista", messages[result.state] || messages.unavailable);
                if (result.state === "slow-down" && !this.question.value) this.question.value = question;
            }
        } catch {
            addMessage(this.log, "2026 Barista", messages.unavailable);
        } finally {
            this.pending = false;
            this.querySelector(".barista-clear").disabled = false;
            await this.refresh();
            if (this.open && !this.question.value) this.question.focus();
        }
    }
}

if (!customElements.get("rewind-barista")) customElements.define("rewind-barista", RewindBarista);
