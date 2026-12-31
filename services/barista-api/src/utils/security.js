/** Reject oversized requests before reading or allocating their full payload. */
export async function readChat(request) {
    if (!request.headers.get("Content-Type")?.startsWith("application/json")) throw new Error("JSON required.");
    const reader = request.body?.getReader();
    if (!reader) throw new Error("Body required.");
    const decoder = new TextDecoder();
    let size = 0;
    let text = "";
    for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        size += value.byteLength;
        if (size > 8000) {
            await reader.cancel();
            throw new Error("Request too large.");
        }
        text += decoder.decode(value, { stream: true });
    }
    const body = JSON.parse(text + decoder.decode());
    const { question, menu, history = [] } = body;
    if (typeof question !== "string" || !question.trim() || question.length > 500
        || !["espresso", "cappuccino", "special"].includes(menu)
        || !Array.isArray(history) || history.length > 3
        || history.some(item => typeof item !== "string" || item.length > 500)) throw new Error("Invalid question.");
    return { question: question.trim(), menu, history };
}

/** Compute a rotating keyed visitor identifier without persisting a raw IP. */
export async function visitorId(ip, secret, day) {
    if (!ip || !secret) throw new Error("Visitor identification unavailable.");
    const encoder = new TextEncoder();
    const key = await crypto.subtle.importKey("raw", encoder.encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
    const digest = await crypto.subtle.sign("HMAC", key, encoder.encode(`barista-visitor:${day}:${ip}`));
    return [...new Uint8Array(digest)].map(byte => byte.toString(16).padStart(2, "0")).join("");
}

/** Build a small CORS policy; CORS is not authentication or abuse prevention. */
export function cors(origin, allowed) {
    return {
        "Access-Control-Allow-Origin": origin === allowed ? origin : "null",
        "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
        "Cache-Control": "no-store",
        "Vary": "Origin",
        "X-Content-Type-Options": "nosniff"
    };
}
