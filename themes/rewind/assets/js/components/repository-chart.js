import { RewindBarChart } from "./bar-chart.js";

/** Compare activity per repository, retaining the underlying scoped table. */
export class RewindRepositoryChart extends RewindBarChart {
    /** @returns {Object} Ranked series configuration without a misleading aggregate total. */
    get configuration() {
        return {
            metricLabel: "Repository metric",
            metrics: [
                { label: "Commits per repository", value: "commits" },
                { label: "Pull requests per repository", value: "pull_requests" },
                { label: "Releases per repository", value: "releases" }
            ],
            rank: true,
            showTotal: false
        };
    }
}
