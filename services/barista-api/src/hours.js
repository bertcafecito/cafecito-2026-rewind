import { hours } from "./config.js";

/** Use IANA timezone rules so opening hours follow Eastern daylight saving time. */
export function localTime(date, timeZone = hours.timeZone) {
    const parts = new Intl.DateTimeFormat("en-CA", {
        timeZone, year: "numeric", month: "2-digit", day: "2-digit",
        hour: "2-digit", minute: "2-digit", hourCycle: "h23"
    }).formatToParts(date);
    const values = Object.fromEntries(parts.map(part => [part.type, part.value]));
    return {
        day: `${values.year}-${values.month}-${values.day}`,
        minutes: Number(values.hour) * 60 + Number(values.minute)
    };
}

/** Determine the current opening state and find the next opening minute. */
export function shopStatus(now, enabled = true, schedule = hours) {
    if (!enabled) return { state: "unavailable", nextOpening: null };
    const current = localTime(now, schedule.timeZone);
    const open = minute => schedule.shifts.some(([start, end]) => minute >= start && minute < end);
    if (open(current.minutes)) return { state: "open", nextOpening: null };

    const first = schedule.shifts[0][0];
    const last = schedule.shifts.at(-1)[1];
    const state = current.minutes >= first && current.minutes < last ? "break" : "closed";
    const nextShift = schedule.shifts.find(([start]) => start > current.minutes);
    const nextMinute = nextShift ? nextShift[0] : first;
    const target = new Date(current.day + "T00:00:00Z");
    if (!nextShift) target.setUTCDate(target.getUTCDate() + 1);
    target.setUTCMinutes(nextMinute);
    return { state, nextOpening: wallClockToUtc(target, schedule.timeZone).toISOString() };
}

/** Convert an unambiguous daytime local opening time to UTC across DST boundaries. */
function wallClockToUtc(target, timeZone) {
    // Correct the nominal UTC timestamp to the target local wall clock. A
    // second correction accounts for an intervening DST boundary.
    let next = new Date(target);
    for (let attempt = 0; attempt < 3; attempt++) {
        const local = localTime(next, timeZone);
        const observed = Date.parse(local.day + "T00:00:00Z") + local.minutes * 60000;
        const difference = target.getTime() - observed;
        if (!difference) break;
        next = new Date(next.getTime() + difference);
    }
    return next;
}

/** Compute tomorrow’s first opening when today’s global allowance is exhausted. */
export function tomorrowOpening(now, schedule = hours) {
    const current = localTime(now, schedule.timeZone);
    const target = new Date(current.day + "T00:00:00Z");
    target.setUTCDate(target.getUTCDate() + 1);
    target.setUTCMinutes(schedule.shifts[0][0]);
    return wallClockToUtc(target, schedule.timeZone).toISOString();
}
