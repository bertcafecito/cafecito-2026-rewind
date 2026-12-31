/** Scale bar lengths relative to the largest nonnegative value.
 * @param {Array<{label: string, value: number}>} rows - Chart data.
 * @returns {Array<{label: string, value: number, percentage: number}>} Scaled rows.
 */
export function scaleBars(rows) {
    const maximum = Math.max(0, ...rows.map(row => row.value));
    return rows.map(row => ({
        ...row,
        percentage: maximum === 0 ? 0 : row.value / maximum * 100
    }));
}

/** Rank records by value, breaking ties alphabetically without mutating input.
 * @param {Array<{label: string, value: number}>} rows - Chart records.
 * @returns {Array<{label: string, value: number}>} Ranked records.
 */
export function rankRows(rows) {
    return [...rows].sort((left, right) =>
        right.value - left.value || left.label.localeCompare(right.label, "en")
    );
}

/** Read a numeric series directly from the server-rendered data table.
 * @param {HTMLTableElement} table - Table with data-metric and data-value cells.
 * @param {string} metric - Metric identifier matching table cell metadata.
 * @returns {Array<{label: string, value: number}>} Valid labeled values.
 * @throws {Error} If the rendered table contains invalid numeric data.
 */
export function readMetric(table, metric) {
    return Array.from(table.querySelectorAll("tbody tr"), row => {
        const label = row.querySelector("th")?.textContent.trim();
        const cell = [...row.querySelectorAll("[data-metric]")].find(
            candidate => candidate.dataset.metric === metric
        );
        const value = Number(cell?.dataset.value);
        // Reject incomplete data instead of silently treating it as zero.
        if (!label || !cell || cell.dataset.value === "" || !Number.isFinite(value) || value < 0) {
            throw new Error(`Invalid table value for metric "${metric}".`);
        }
        return { label, value };
    });
}
