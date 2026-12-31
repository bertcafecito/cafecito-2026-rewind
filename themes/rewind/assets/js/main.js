import { RewindCapsulePrint } from "./components/capsule-print.js";
import { RewindMemoryExplorer } from "./components/memory-explorer.js";
import { RewindActivityChart } from "./components/activity-chart.js";
import { RewindLanguageChart } from "./components/language-chart.js";
import { RewindProjectExplorer } from "./components/project-explorer.js";
import { RewindRepositoryChart } from "./components/repository-chart.js";
import { RewindTimelineFilter } from "./components/timeline-filter.js";

/** Register each native component once; all content already exists in the HTML. */
function registerComponents() {
    const components = [
        ["rewind-activity-chart", RewindActivityChart],
        ["rewind-language-chart", RewindLanguageChart],
        ["rewind-repository-chart", RewindRepositoryChart],
        ["rewind-project-explorer", RewindProjectExplorer],
        ["rewind-timeline-filter", RewindTimelineFilter],
        ["rewind-memory-explorer", RewindMemoryExplorer],
        ["rewind-capsule-print", RewindCapsulePrint]
    ];
    for (const [name, component] of components) {
        if (!customElements.get(name)) customElements.define(name, component);
    }
}

registerComponents();
