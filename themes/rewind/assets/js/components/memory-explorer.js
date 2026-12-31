import { categoryOptions, matchesMilestone, monthOptions } from "../utils/data-utils.js";
import { actionButton, labeledSelect, liveStatus, makeElement, showMatches } from "../utils/dom-utils.js";

/** Enhance the published memory cards with independent month and category filters. */
export class RewindMemoryExplorer extends HTMLElement {
    /** Add controls only when the static memory cards are available. */
    connectedCallback() {
        if (this.enhanced) return;
        this.entries = [...this.querySelectorAll("[data-memory]")].map(element => ({
            element,
            info: { date: element.dataset.date, category: element.dataset.category }
        }));
        if (!this.entries.length) return;

        const month = labeledSelect("Memory month", monthOptions(this.entries.map(entry => entry.info.date)));
        const category = labeledSelect("Memory category", categoryOptions(this.entries.map(entry => entry.info.category)));
        this.month = month.input;
        this.category = category.input;
        this.status = liveStatus();
        const reset = actionButton("Reset memory filters");
        const controls = makeElement("div", "enhancement-controls");
        controls.append(month.field, category.field, reset);
        const enhancement = makeElement("div", "filter-enhancement");
        enhancement.append(controls, this.status);
        this.prepend(enhancement);

        this.month.addEventListener("change", this.applyFilters);
        this.category.addEventListener("change", this.applyFilters);
        reset.addEventListener("click", this.resetFilters);
        this.enhanced = true;
        this.applyFilters();
    }

    /** Filter the existing cards and announce a count or useful empty state. */
    applyFilters = () => {
        const count = showMatches(this.entries, entry => matchesMilestone(entry, {
            month: this.month.value,
            category: this.category.value
        }));
        this.status.textContent = count
            ? `Showing ${count} of ${this.entries.length} memories.`
            : "No matching memories. Try changing or resetting your filters.";
    };

    /** Restore every memory and return focus to the first filter. */
    resetFilters = () => {
        this.month.value = "";
        this.category.value = "";
        this.applyFilters();
        this.month.focus();
    };
}
