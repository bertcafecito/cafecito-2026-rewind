import { makeElement } from "../utils/dom-utils.js";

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
    invalid: "Please ask a question of 500 characters or fewer."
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
        this.statusText.textContent = messages[state] || messages.unavailable;
        this.open = state === "open";
        this.nextOpening = result.nextOpening;
        this.form.hidden = false;
        this.submit.disabled = !this.open || this.pending;
        this.updateCountdown();
    }

    /** Refresh availability without requesting Gemini. */
    async refresh() {
        if (this.pending) return;
        try { this.displayStatus(await this.request("/api/status")); }
        catch { this.displayStatus({ state: "unavailable" }); }
    }

    /** Countdown is visual only; the server remains the time authority. */
    updateCountdown() {
        if (!this.nextOpening) { this.countdown.textContent = ""; return; }
        const seconds = Math.max(0, Math.ceil((Date.parse(this.nextOpening) - Date.now()) / 1000));
        const hours = Math.floor(seconds / 3600);
        const minutes = Math.floor(seconds % 3600 / 60);
        this.countdown.textContent = `Next service in ${hours}h ${minutes}m ${seconds % 60}s (Eastern Time).`;
    }

    /** Submit one order, preserving a bounded in-memory question history. */
    async ask() {
        const question = this.question.value.trim();
        if (!question || !this.open || this.pending) return;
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
            if (result.state === "answered") {
                addMessage(this.log, "2026 Barista · Gemini-assisted", result.answer, result.sources);
                this.history = [...this.history, question].slice(-3);
            } else {
                addMessage(this.log, "2026 Barista", messages[result.state] || messages.unavailable);
            }
        } catch {
            addMessage(this.log, "2026 Barista", messages.unavailable);
        } finally {
            this.pending = false;
            this.querySelector(".barista-clear").disabled = false;
            await this.refresh();
            this.question.focus();
        }
    }
}

if (!customElements.get("rewind-barista")) customElements.define("rewind-barista", RewindBarista);
