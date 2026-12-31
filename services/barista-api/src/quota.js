import { localTime } from "./hours.js";
import { limits } from "./config.js";

/** Atomically decide whether to reserve a single live generation attempt. */
export function reserve(current, { now, menu, policy, total, minuteCount }) {
    if (total >= policy.daily) return "sold-out";
    if (current.count >= policy.visitor) return "visitor-limit";
    if (current.last && now - current.last < 60000) return "slow-down";
    if (minuteCount >= policy.minute) return "busy";
    if (menu === "special" && current.special >= 1) return "special-limit";
    return "allowed";
}

/** Shared SQLite ledger. No messages or raw IP addresses are stored. */
export class BaristaLedger {
    constructor(state, env) {
        this.storage = state.storage;
        this.sql = state.storage.sql;
        this.env = env;
        this.sql.exec("CREATE TABLE IF NOT EXISTS counters (id TEXT PRIMARY KEY, count INTEGER, last INTEGER, special INTEGER)");
        this.sql.exec("CREATE TABLE IF NOT EXISTS metadata (day TEXT PRIMARY KEY)");
    }

    /** Reset counters at Eastern midnight; retain at most one day's pseudonyms. */
    reset(day) {
        const current = this.sql.exec("SELECT day FROM metadata").toArray()[0]?.day;
        if (current === day) return;
        this.sql.exec("DELETE FROM counters");
        this.sql.exec("DELETE FROM metadata");
        this.sql.exec("INSERT INTO metadata VALUES (?)", day);
    }

    /** Read one counter with a zero default. */
    counter(id) {
        return this.sql.exec("SELECT count, last, special FROM counters WHERE id = ?", id).toArray()[0]
            ?? { count: 0, last: 0, special: 0 };
    }

    /** Upsert a counter synchronously inside the same storage transaction. */
    write(id, count, last, special) {
        this.sql.exec("INSERT OR REPLACE INTO counters VALUES (?, ?, ?, ?)", id, count, last, special);
    }

    /** Report only this visitor's remaining allowance and server cooldown, never identifiers. */
    visitorStatus(current, policy, now) {
        return {
            visitorRemaining: Math.max(0, policy.visitor - current.count),
            cooldownUntil: current.last && current.last + 60000 > now
                ? new Date(current.last + 60000).toISOString() : null
        };
    }

    /** Expose only internal status and atomic reserve operations. */
    async fetch(request) {
        const path = new URL(request.url).pathname;
        const body = await request.json();
        const now = Date.now();
        const day = localTime(new Date(now)).day;
        const policy = limits(this.env);
        const result = this.storage.transactionSync(() => {
            this.reset(day);
            const total = this.counter("total").count;
            if (path === "/status") {
                const visitor = /^[a-f0-9]{64}$/.test(body.visitor) ? this.counter(body.visitor) : null;
                return { remaining: Math.max(0, policy.daily - total),
                    ...(visitor ? this.visitorStatus(visitor, policy, now) : {}) };
            }
            if (path !== "/reserve" || !/^[a-f0-9]{64}$/.test(body.visitor)) return { state: "unavailable" };
            const current = this.counter(body.visitor);
            const minute = this.counter("minute");
            const minuteCount = minute.last === Math.floor(now / 60000) ? minute.count : 0;
            const state = reserve(current, { now, menu: body.menu, policy, total, minuteCount });
            if (state !== "allowed") return { state, ...this.visitorStatus(current, policy, now) };
            this.write("total", total + 1, now, 0);
            this.write("minute", minuteCount + 1, Math.floor(now / 60000), 0);
            this.write(body.visitor, current.count + 1, now, current.special + (body.menu === "special" ? 1 : 0));
            return { state, remaining: policy.daily - total - 1,
                ...this.visitorStatus({ count: current.count + 1, last: now }, policy, now) };
        });
        return Response.json(result);
    }
}
