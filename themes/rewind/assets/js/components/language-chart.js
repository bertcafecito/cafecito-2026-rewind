import { RewindBarChart } from "./bar-chart.js";

/** Language byte comparison with an optional top-five view. */
export class RewindLanguageChart extends RewindBarChart {
    /** @returns {Object} Ranked language series configuration. */
    get configuration() {
        return {
            metricLabel: "Language metric",
            metrics: [{ label: "Repository language bytes", value: "bytes" }],
            rank: true,
            allowLimit: true,
            showTotal: false
        };
    }
}
