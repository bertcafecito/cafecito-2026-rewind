import { readMetric, rankRows, scaleBars } from "../utils/chart-utils.js";
import { labeledSelect, liveStatus, makeElement } from "../utils/dom-utils.js";

/** Render a native HTML bar chart from an existing accessible HTML table.
 * Subclasses supply a chart configuration; the data table is never replaced.
 */
export class RewindBarChart extends HTMLElement {
    /** Initialize only after the server-rendered table becomes available. */
    connectedCallback() {
        if (this.enhanced) return;
        this.table = this.querySelector("table");
        if (!this.table || !this.table.tBodies[0]?.rows.length) return;

        const config = this.configuration;
        const controls = makeElement("div", "enhancement-controls");
        const metric = labeledSelect(config.metricLabel, config.metrics);
        this.metric = metric.input;
        if (config.metrics.length > 1) controls.append(metric.field);

        if (config.allowLimit) {
            const limit = labeledSelect("Languages shown", [
                { label: "All languages", value: "all" },
                { label: "Top five", value: "5" }
            ]);
            this.limit = limit.input;
            controls.append(limit.field);
            this.limit.addEventListener("change", this.update);
        }

        this.status = liveStatus();
        this.chart = makeElement("div", "archive-bars");
        // Every value is also present in the semantic table below. Hide the
        // visual duplicate from assistive technology, but expose the summary.
        this.chart.setAttribute("aria-hidden", "true");
        this.metric.addEventListener("change", this.update);

        const enhancement = makeElement("div", "chart-enhancement");
        if (controls.childElementCount) enhancement.append(controls);
        enhancement.append(this.status, this.chart);
        this.prepend(enhancement);
        this.enhanced = true;
        this.update();
    }

    /** Update the selected series and summary, preserving the static table. */
    update = () => {
        try {
            const config = this.configuration;
            let rows = readMetric(this.table, this.metric.value);
            if (config.rank) rows = rankRows(rows);
            if (this.limit?.value === "5") rows = rows.slice(0, 5);
            const metricLabel = this.metric.selectedOptions[0].textContent;
            this.renderBars(rows);
            // Keep the underlying table available without duplicating the visible chart.
            const details = this.table.closest("details");
            if (details && !this.tableCollapsed) { details.open = false; this.tableCollapsed = true; }
            const largest = rankRows(rows)[0];
            const total = config.showTotal
                ? `${rows.reduce((sum, row) => sum + row.value, 0).toLocaleString("en-US")} total; `
                : "";
            this.status.textContent = largest
                ? `${metricLabel}: ${total}highest: ${largest.label} (${largest.value.toLocaleString("en-US")}).`
                : `${metricLabel}: no recorded data.`;
        } catch {
            // The table remains usable if enhancement fails or markup changes.
            this.chart.replaceChildren();
            this.status.textContent = "Chart unavailable. Use the data table below.";
        }
    };

    /** Create horizontal bars with visible labels and exact values.
     * @param {Array<{label: string, value: number}>} rows - Series to visualize.
     */
    renderBars(rows) {
        const list = makeElement("ol", "bar-list");
        for (const row of scaleBars(rows)) {
            const item = makeElement("li", "bar-row");
            const label = makeElement("span", "bar-label", row.label);
            const track = makeElement("div", "bar-track");
            const fill = makeElement("span", "bar-fill");
            fill.style.width = `${row.percentage}%`;
            track.append(fill);
            const value = makeElement("span", "bar-value", row.value.toLocaleString("en-US"));
            item.append(label, track, value);
            list.append(item);
        }
        this.chart.replaceChildren(list);
    }
}
