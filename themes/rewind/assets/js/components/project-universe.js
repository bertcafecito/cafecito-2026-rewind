import { labeledSelect } from "../utils/dom-utils.js";

const metrics = [
    { label: "Repository commits", value: "commits" },
    { label: "Pull requests", value: "pull_requests" },
    { label: "Releases", value: "releases" }
];

/** Scale bubble area by the selected metric, keeping exact numbers visible. */
export class RewindProjectUniverse extends HTMLElement {
    /** Add a native metric selector once when the component is connected. */
    connectedCallback() {
        if (this.querySelector("select")) return;
        const { field, input } = labeledSelect("Universe metric", metrics);
        input.addEventListener("change", () => this.render(input.value));
        this.prepend(field);
    }

    /** Update exact counts and area-proportional circles for a selected metric. */
    render(metric) {
        const rows = [...this.querySelectorAll("[data-universe-row]")];
        const counts = rows.map(row => Number(row.getAttribute(`data-${metric}`)));
        const maximum = Math.max(0, ...counts);
        const label = metrics.find(option => option.value === metric).label.toLowerCase();
        this.querySelector("ul").setAttribute("aria-label", label);
        rows.forEach((row, index) => {
            const count = counts[index];
            const width = maximum ? Math.sqrt(count / maximum) * 100 : 0;
            row.querySelector(".universe-bubble").style.width = `${width}%`;
            row.querySelector(".universe-value").textContent = count;
            row.dataset.value = `${count} ${label}`;
        });
    }
}
