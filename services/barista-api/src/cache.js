import { suggestions } from "./config.js";

/** Cache only exact, public suggested questions with no previous turns. */
export function cacheKey(body, version, model, origin = "https://barista-cache.invalid") {
    if (body.history.length || !suggestions.includes(body.question)) return null;
    const index = suggestions.indexOf(body.question);
    return new Request(`${origin}/_barista_cache/${version}/${model}/${body.menu}/${index}`);
}

/** Store only source-linked successful answers, not personal visitor prompts. */
export async function remember(cache, key, answer) {
    if (key && answer.sources.length && cache) {
        await cache.put(key, Response.json(answer, { headers: { "Cache-Control": "public, max-age=86400" } }));
    }
}
