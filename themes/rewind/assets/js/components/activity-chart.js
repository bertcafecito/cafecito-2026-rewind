import { RewindBarChart } from "./bar-chart.js";

/** Monthly archive activity chart with a selectable metric. */
export class RewindActivityChart extends RewindBarChart {
    /** @returns {Object} Chronological series configuration and summary policy. */
    get configuration() {
        return {
            metricLabel: "Activity metric",
            metrics: [
                { label: "Commits", value: "commits" },
                { label: "Pull requests opened", value: "pull_requests" },
                { label: "Published releases", value: "releases" }
            ],
            rank: false,
            showTotal: true
        };
    }
}
