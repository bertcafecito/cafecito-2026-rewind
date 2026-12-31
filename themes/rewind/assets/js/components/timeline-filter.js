import { matchesMilestone, uniqueOptions } from "../utils/data-utils.js";
import { actionButton, labeledSelect, liveStatus, makeElement, showMatches } from "../utils/dom-utils.js";

/** Filter sourced milestone entries and expand or collapse visible details. */
export class RewindTimelineFilter extends HTMLElement {
    /** Read milestone dates and categories and initialize accessible controls. */
    connectedCallback() {
        if (this.enhanced) return;
        this.entries = [...this.querySelectorAll("[data-milestone]")].map(element => ({
            element,
            info: { date: element.dataset.date, category: element.dataset.category }
        }));
        if (!this.entries.length) return;

        const months = uniqueOptions(this.entries.map(entry => entry.info.date.slice(0, 7)));
        const month = labeledSelect("Month", [
            { label: "All months", value: "" },
            ...months.map(value => ({
                label: new Intl.DateTimeFormat("en", { month: "long", year: "numeric", timeZone: "UTC" })
                    .format(new Date(`${value}-01T00:00:00Z`)),
                value
            }))
        ]);
        const category = labeledSelect("Category", [
            { label: "All categories", value: "" },
            ...uniqueOptions(this.entries.map(entry => entry.info.category)).map(value => ({
                label: value.replaceAll("-", " "), value
            }))
        ]);
        this.month = month.input;
        this.category = category.input;
        const reset = actionButton("Reset filters");
        const expand = actionButton("Expand visible details");
        const collapse = actionButton("Collapse visible details");
        const controls = makeElement("div", "enhancement-controls");
        controls.append(month.field, category.field, reset, expand, collapse);
        this.status = liveStatus();
        const enhancement = makeElement("div", "filter-enhancement");
        enhancement.append(controls, this.status);
        this.prepend(enhancement);

        this.month.addEventListener("change", this.applyFilters);
        this.category.addEventListener("change", this.applyFilters);
        reset.addEventListener("click", this.resetFilters);
        expand.addEventListener("click", () => this.setVisibleDetails(true));
        collapse.addEventListener("click", () => this.setVisibleDetails(false));
        this.enhanced = true;
        this.applyFilters();
    }

    /** Apply month and category together and announce the matching count. */
    applyFilters = () => {
        const visible = showMatches(this.entries, record => matchesMilestone(record, {
            month: this.month.value,
            category: this.category.value
        }));
        this.status.textContent = visible
            ? `Showing ${visible} of ${this.entries.length} milestones.`
            : "No matching milestones. Try changing or resetting your filters.";
    };

    /** Restore every milestone without modifying the original dates or links. */
    resetFilters = () => {
        this.month.value = "";
        this.category.value = "";
        this.applyFilters();
        this.month.focus();
    };

    /** Expand or collapse only the details that are currently visible.
     * @param {boolean} open - Desired native details state.
     */
    setVisibleDetails(open) {
        for (const entry of this.entries) {
            const details = entry.element.querySelector("details");
            if (!entry.element.hidden && details) details.open = open;
        }
    }
}
