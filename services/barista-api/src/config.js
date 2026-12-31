import schedule from "../../../data/barista/hours.json" with { type: "json" };

/** Public settings; secrets are injected by Cloudflare, never stored here. */
export const hours = {
    timeZone: schedule.timeZone,
    shifts: schedule.periods.filter(period => period.open).map(period => [period.start, period.end])
};

export const menu = {
    espresso: { label: "Espresso", maxTokens: 320 },
    cappuccino: { label: "Cappuccino", maxTokens: 640 },
    special: { label: "Cafecito Special", maxTokens: 960 }
};

export const suggestions = [
    "What projects did Bert build in 2026?",
    "What was Bert's most active coding month?",
    "What did Bert learn about software engineering?",
    "What are Bert's goals for 2027?",
    "What programming languages did Bert use in 2026?",
    "What were Bert's milestones in 2026?",
    "How was Cafecito 2026 Rewind built?"
];

/** Parse positive integer configuration, keeping a conservative ceiling. */
export function cappedInteger(value, fallback, ceiling) {
    const parsed = Number(value);
    return Number.isSafeInteger(parsed) && parsed > 0 ? Math.min(parsed, ceiling) : fallback;
}

/** Limit all live attempts, including failed or timed-out provider requests. */
export function limits(env) {
    return {
        daily: cappedInteger(env.DAILY_LIMIT, 50, 50),
        visitor: cappedInteger(env.VISITOR_LIMIT, 5, 5),
        minute: cappedInteger(env.MINUTE_LIMIT, 2, 2)
    };
}
