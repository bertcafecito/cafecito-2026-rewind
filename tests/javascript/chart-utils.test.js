import test from "node:test";
import assert from "node:assert/strict";
import { rankRows, readMetric, scaleBars } from "../../themes/rewind/assets/js/utils/chart-utils.js";

/** Create a minimal DOM-like table fixture for a metric reader test.
 * @param {Array<{label: string, metrics: Object}>} records - Fake table rows.
 * @returns {Object} Table matching the reader's DOM interface.
 */
function makeTable(records) {
    return {
        querySelectorAll() {
            return records.map(record => ({
                querySelector() { return { textContent: record.label }; },
                querySelectorAll() {
                    return Object.entries(record.metrics).map(([metric, value]) => ({
                        dataset: { metric, value }
                    }));
                }
            }));
        }
    };
}

test("bar percentages are normalized relative to the largest value", () => {
    assert.deepEqual(scaleBars([
        { label: "Jan", value: 0 },
        { label: "Feb", value: 5 },
        { label: "Mar", value: 10 }
    ]).map(row => row.percentage), [0, 50, 100]);
});

test("empty series and all-zero series are safe", () => {
    assert.deepEqual(scaleBars([]), []);
    assert.equal(scaleBars([{ label: "Jan", value: 0 }])[0].percentage, 0);
});

test("ranking keeps the input unchanged and breaks ties alphabetically", () => {
    const rows = [{ label: "Z", value: 2 }, { label: "B", value: 3 }, { label: "A", value: 3 }];
    assert.deepEqual(rankRows(rows).map(row => row.label), ["A", "B", "Z"]);
    assert.deepEqual(rows.map(row => row.label), ["Z", "B", "A"]);
});

test("metric reader uses raw data rather than formatted text", () => {
    const table = makeTable([
        { label: "December", metrics: { commits: "100", pull_requests: "91" } },
        { label: "January", metrics: { commits: "0", pull_requests: "0" } }
    ]);
    assert.deepEqual(readMetric(table, "pull_requests"), [
        { label: "December", value: 91 }, { label: "January", value: 0 }
    ]);
});

test("metric reader rejects incomplete and invalid values", () => {
    for (const metrics of [{}, { commits: "" }, { commits: "bad" }, { commits: "-1" }]) {
        assert.throws(() => readMetric(makeTable([{ label: "January", metrics }]), "commits"),
            /Invalid table value/);
    }
});
