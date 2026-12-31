import { RewindProjectUniverse } from "./components/project-universe.js";
import { RewindRecapExport } from "./components/recap-export.js";
import { RewindCapsulePrint } from "./components/capsule-print.js";
import { RewindActivityChart } from "./components/activity-chart.js";
import { RewindProjectExplorer } from "./components/project-explorer.js";
import { RewindTimelineFilter } from "./components/timeline-filter.js";

/** Register each native component once; all content already exists in the HTML. */
function registerComponents() {
    const components = [
        ["rewind-project-universe", RewindProjectUniverse],
        ["rewind-recap-export", RewindRecapExport],
        ["rewind-activity-chart", RewindActivityChart],
        ["rewind-project-explorer", RewindProjectExplorer],
        ["rewind-timeline-filter", RewindTimelineFilter],
        ["rewind-capsule-print", RewindCapsulePrint]
    ];
    for (const [name, component] of components) {
        if (!customElements.get(name)) customElements.define(name, component);
    }
}

registerComponents();
