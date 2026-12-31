import { test } from "node:test";
import { DatabaseSync } from "node:sqlite";
import assert from "node:assert/strict";
import { shopStatus, localTime, tomorrowOpening } from "../src/hours.js";
import { reserve, BaristaLedger } from "../src/quota.js";
import { retrieve } from "../src/retrieval.js";
import { generateAnswer, validateAnswer } from "../src/gemini.js";
import { readChat, visitorId } from "../src/utils/security.js";
import { cacheKey } from "../src/cache.js";
import { suggestions, limits } from "../src/config.js";
import worker, { createHandler } from "../src/worker.js";
import knowledge from "../src/generated/knowledge.json" with { type: "json" };

test("Eastern hours and break boundaries apply through both standard and daylight time", () => {
    assert.equal(shopStatus(new Date("2027-01-02T13:00:00Z")).state, "open");
    assert.equal(shopStatus(new Date("2027-01-02T15:30:00Z")).state, "break");
    assert.equal(shopStatus(new Date("2027-01-02T16:00:00Z")).state, "open");
    assert.equal(shopStatus(new Date("2027-07-02T17:00:00Z")).state, "break");
    assert.equal(shopStatus(new Date("2027-01-03T01:00:00Z")).state, "closed");
    assert.equal(shopStatus(new Date("2027-03-14T04:00:00Z")).nextOpening, "2027-03-14T12:00:00.000Z");
    assert.equal(localTime(new Date("2027-01-02T03:00:00Z")).day, "2027-01-01");
    assert.equal(shopStatus(new Date(), false).state, "unavailable");
    assert.equal(tomorrowOpening(new Date("2027-03-14T04:00:00Z")), "2027-03-14T12:00:00.000Z");
});

test("quota rejects daily, per-visitor, special, cooldown and burst exhaustion", () => {
    const policy = limits({});
    const visitor = { count: 0, last: 0, special: 0 };
    const context = { now: 120000, menu: "espresso", policy, total: 0, minuteCount: 0 };
    assert.equal(reserve(visitor, context), "allowed");
    assert.equal(reserve(visitor, { ...context, total: 50 }), "sold-out");
    assert.equal(reserve({ ...visitor, count: 5 }, context), "visitor-limit");
    assert.equal(reserve({ ...visitor, last: 110000 }, context), "slow-down");
    assert.equal(reserve(visitor, { ...context, minuteCount: 2 }), "busy");
    assert.equal(reserve({ ...visitor, special: 1 }, { ...context, menu: "special" }), "special-limit");
    assert.equal(limits({ DAILY_LIMIT: "999" }).daily, 50);
});

test("retrieval uses the actual archive and keeps follow-up topic context", () => {
    const records = retrieve(knowledge.documents, "Tell me about Oreo Flavors");
    assert.ok(records.some(record => record.title.includes("Oreo Flavors")));
    assert.ok(records.length <= 7);
    assert.ok(retrieve(knowledge.documents, "And what about that?", ["Oreo Flavors"]).some(record => record.title.includes("Oreo Flavors")));
    assert.equal(retrieve(knowledge.documents, "zxqwxv").length, 0);
});

test("Gemini answers are grounded in matching public source identifiers", async () => {
    const records = [{ id: "test", title: "Public source", url: "https://example.com/", text: "A verified fact." }];
    const fetcher = async (url, options) => {
        assert.match(url, /gemini-3\.5-flash-lite:generateContent$/);
        assert.equal(options.headers["x-goog-api-key"], "fake");
        assert.equal(JSON.parse(options.body).generationConfig.maxOutputTokens, 320);
        return Response.json({ candidates: [{ finishReason: "STOP", content: { parts: [
            { text: JSON.stringify({ answer: "A verified fact.", sourceIds: ["test"], grounded: true }) }
        ] } }] });
    };
    const result = await generateAnswer({ question: "A question", history: [], records, scope: "2026", maxTokens: 320, env: { GEMINI_API_KEY: "fake" } }, fetcher);
    assert.deepEqual(result.sources, [{ title: "Public source", url: "https://example.com/" }]);
    assert.throws(() => validateAnswer({ answer: "fake", sourceIds: ["unknown"], grounded: true }, records));
    assert.equal(validateAnswer({ answer: "guess", sourceIds: [], grounded: false }, records).sources.length, 0);
});

test("bounded input, rotating visitor identifier and public-only cache keys", async () => {
    const req = body => new Request("https://example.com", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    assert.equal((await readChat(req({ question: "A question", menu: "espresso" }))).question, "A question");
    await assert.rejects(readChat(req({ question: "a".repeat(501), menu: "espresso" })));
    await assert.rejects(readChat(req({ question: "a", menu: "espresso", history: ["a","b","c","d"] })));
    const first = await visitorId("192.0.2.1", "test", "2026-12-31");
    assert.match(first, /^[a-f0-9]{64}$/);
    assert.notEqual(first, await visitorId("192.0.2.1", "test", "2027-01-01"));
    assert.ok(cacheKey({ question: suggestions[0], menu: "espresso", history: [] }, "version", "model"));
    assert.equal(cacheKey({ question: "my private question", menu: "espresso", history: [] }, "version", "model"), null);
});

test("Worker fails closed without credentials; rejects disallowed origins and unknown paths", async () => {
    const req = (path, origin = "https://bertcafecito.github.io", method = "GET") => new Request("https://worker.example" + path, { method, headers: { Origin: origin } });
    const disabled = await worker.fetch(req("/api/status"), { BARISTA_ENABLED: "false" });
    assert.equal((await disabled.json()).state, "unavailable");
    assert.equal((await worker.fetch(req("/api/status", "https://other.example"), {})).status, 403);
    assert.equal((await worker.fetch(req("/api/unknown"), {})).status, 404);
    assert.equal((await worker.fetch(req("/api/chat", "https://bertcafecito.github.io", "OPTIONS"), {})).status, 204);
});

test("SQLite-backed ledger atomically reserves the shared quota and resets by date", async () => {
    const database = new DatabaseSync(":memory:");
    // Mirror Cloudflare's synchronous SQLite adapter with actual SQLite SQL.
    const storage = {
        sql: { exec(statement, ...args) {
            const query = database.prepare(statement);
            if (statement.startsWith("SELECT")) return { toArray: () => query.all(...args) };
            query.run(...args);
            return { toArray: () => [] };
        } },
        transactionSync(callback) {
            database.exec("BEGIN");
            try {
                const result = callback();
                database.exec("COMMIT");
                return result;
            } catch (error) {
                database.exec("ROLLBACK");
                throw error;
            }
        }
    };
    const ledger = new BaristaLedger({ storage }, { DAILY_LIMIT: "2" });
    const call = async (action, body = {}) => {
        const result = await ledger.fetch(new Request("https://internal/" + action, {
            method: "POST", body: JSON.stringify(body)
        }));
        return result.json();
    };
    try {
        assert.equal((await call("status")).remaining, 2);
        const results = await Promise.all(["a", "b", "c"].map(value =>
            call("reserve", { visitor: value.repeat(64), menu: "espresso" })));
        assert.equal(results.filter(result => result.state === "allowed").length, 2);
        assert.equal(results.filter(result => result.state === "sold-out").length, 1);
        assert.equal((await call("status")).remaining, 0);
        storage.transactionSync(() => ledger.reset("2999-01-01"));
        assert.equal(ledger.counter("total").count, 0);
    } finally {
        database.close();
    }
});

test("open, break, sold-out and quota refusal gate real chat routing before generation", async () => {
    let now = new Date("2027-01-02T13:00:00Z");
    let remaining = 50;
    let calls = 0;
    let permission = "allowed";
    let reservations = 0;
    const handler = createHandler({
        clock: () => now,
        generate: async ({ records, maxTokens }) => {
            calls++;
            assert.ok(records.length);
            assert.equal(maxTokens, 320);
            return { answer: "Verified answer.", sources: [{ title: records[0].title, url: records[0].url }] };
        }
    });
    const env = {
        BARISTA_ENABLED: "true", GEMINI_API_KEY: "test-only",
        BARISTA_LEDGER: {
            idFromName: name => name,
            get: () => ({ fetch: async url => {
                if (url.endsWith("/status")) return Response.json({ remaining });
                reservations++;
                return Response.json({ state: permission, remaining: remaining - 1 });
            } })
        }
    };
    const send = async () => {
        const response = await handler.fetch(new Request("https://worker.example/api/chat", {
            method: "POST", headers: { Origin: "https://bertcafecito.github.io", "CF-Connecting-IP": "192.0.2.1", "Content-Type": "application/json" },
            body: JSON.stringify({ question: "Tell me about Oreo Flavors", menu: "espresso" })
        }), env);
        return response.json();
    };
    assert.equal((await send()).state, "answered");
    assert.equal(calls, 1);
    now = new Date("2027-01-02T15:30:00Z");
    assert.equal((await send()).state, "break");
    now = new Date("2027-01-02T16:00:00Z");
    remaining = 0;
    assert.equal((await send()).state, "sold-out");
    remaining = 49;
    permission = "visitor-limit";
    assert.equal((await send()).state, "visitor-limit");
    assert.equal(calls, 1);
    assert.equal(reservations, 2);
});
