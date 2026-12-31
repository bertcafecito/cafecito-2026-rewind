import knowledge from "./generated/knowledge.json" with { type: "json" };
import { hours, menu, suggestions } from "./config.js";
import { shopStatus, localTime, tomorrowOpening } from "./hours.js";
import { candidateFacts, refusal, resolveQuestion } from "./scope.js";
import { generateAnswer } from "./gemini.js";
import { cacheKey, remember } from "./cache.js";
import { cors, readChat, visitorId } from "./utils/security.js";
export { BaristaLedger } from "./quota.js";

const defaultOrigin = "https://bertcafecito.github.io";

/** Read or reserve against the single shared, fail-closed SQLite ledger. */
async function ledger(env, action, body = {}) {
    const stub = env.BARISTA_LEDGER.get(env.BARISTA_LEDGER.idFromName("global"));
    const response = await stub.fetch(`https://internal/${action}`, { method: "POST", body: JSON.stringify(body) });
    if (!response.ok) throw new Error("Ledger unavailable.");
    return response.json();
}

/** Return shop status without ever calling Gemini. */
async function status(env, now, request) {
    const enabled = env.BARISTA_ENABLED === "true" && Boolean(env.GEMINI_API_KEY);
    const result = shopStatus(now, enabled);
    if (result.state !== "open") return result;
    const visitor = await visitorId(request.headers.get("CF-Connecting-IP"), env.GEMINI_API_KEY, localTime(now).day);
    const quota = await ledger(env, "status", { visitor });
    if (quota.remaining <= 0) return { state: "sold-out", remaining: 0, nextOpening: tomorrowOpening(now) };
    if (quota.visitorRemaining === 0) return { state: "visitor-limit", ...quota, nextOpening: tomorrowOpening(now) };
    return { ...result, ...quota };
}

/** Verify status again server-side and reserve quota before one provider call. */
async function chat(request, env, now, reply, generate) {
    let body;
    try { body = await readChat(request); }
    catch { return reply({ state: "invalid", message: "Please enter a question of 500 characters or fewer." }, 400); }
    // Refuse or handle local intents before the quota ledger or model is contacted.
    const intent = resolveQuestion(body.question, body.history, knowledge.documents);
    if (intent.type === "refused") return reply({ state: "refused", answer: refusal, sources: [] });
    if (intent.type === "local") return reply({ state: "local", answer: intent.answer, sources: [] });
    const records = candidateFacts(intent, knowledge.documents);
    if (!records.length) return reply({ state: "refused", answer: refusal, sources: [] });
    const current = await status(env, now, request);
    if (current.state !== "open") return reply(current, 429);
    const key = cacheKey(body, knowledge.version, env.GEMINI_MODEL || "gemini-3.5-flash-lite", new URL(request.url).origin);
    const cache = globalThis.caches?.default;
    const cached = key && cache ? await cache.match(key) : null;
    if (cached) return reply({ state: "answered", ...await cached.json(), cached: true, visitorRemaining: current.visitorRemaining, cooldownUntil: current.cooldownUntil });
    const visitor = await visitorId(request.headers.get("CF-Connecting-IP"), env.GEMINI_API_KEY, localTime(now).day);
    const permission = await ledger(env, "reserve", { visitor, menu: body.menu });
    if (permission.state !== "allowed") return reply(permission, 429);
    const answer = await generate({
        topic: intent.topic ?? intent.id, records,
        maxTokens: menu[body.menu].maxTokens, env
    });
    await remember(cache, key, answer).catch(() => {});
    return reply({ state: "answered", ...answer, remaining: permission.remaining, visitorRemaining: permission.visitorRemaining, cooldownUntil: permission.cooldownUntil });
}

/** Build a testable public API handler; production uses the real clock and Gemini. */
export function createHandler({ clock = () => new Date(), generate = generateAnswer } = {}) {
    return {
        async fetch(request, env) {
            const origin = request.headers.get("Origin");
            const allowed = env.ALLOWED_ORIGIN || defaultOrigin;
            const headers = cors(origin, allowed);
            const reply = (body, statusCode = 200) => Response.json(body, { status: statusCode, headers });
            const path = new URL(request.url).pathname;
            if (request.method === "OPTIONS") return new Response(null, { status: origin === allowed ? 204 : 403, headers });
            if (origin !== allowed && path !== "/api/health") return reply({ state: "forbidden" }, 403);
            try {
                if (request.method === "GET") {
                    if (path === "/api/health") return reply({
                        state: "healthy",
                        deploymentCheck: "credential-binding-v1",
                        credentialsReady: Boolean(env.GEMINI_API_KEY?.trim()),
                        liveEnabled: env.BARISTA_ENABLED === "true"
                    });
                    if (path === "/api/status") return reply({ ...await status(env, clock(), request), policyVersion: "archive-only-v1" });
                    if (path === "/api/hours") return reply(hours);
                    if (path === "/api/menu") return reply(menu);
                    if (path === "/api/suggestions") return reply(suggestions);
                }
                if (request.method === "POST" && path === "/api/chat") return await chat(request, env, clock(), reply, generate);
                return reply({ state: "not-found" }, 404);
            } catch {
                // Never return provider response bodies, errors, secrets or prompts.
                return reply({ state: "unavailable", message: "The barista is temporarily unavailable. The archive is still open." }, 503);
            }
        }
    };
}

export default createHandler();
