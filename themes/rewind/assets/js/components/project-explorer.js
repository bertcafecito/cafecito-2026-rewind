import { matchesProject, uniqueOptions } from "../utils/data-utils.js";
import { actionButton, labeledSelect, liveStatus, makeElement, showMatches } from "../utils/dom-utils.js";

/** Enhance server-rendered project cards with local text and facet filtering. */
export class RewindProjectExplorer extends HTMLElement {
    /** Read the rendered records and attach native search, selects and reset. */
    connectedCallback() {
        if (this.enhanced) return;
        this.entries = [...this.querySelectorAll("[data-project]")].map(element => ({
            element,
            info: {
                name: element.querySelector(".project-title").textContent,
                description: element.dataset.description,
                category: element.dataset.category,
                technologies: [...element.querySelectorAll(".technology-list li")].map(item => item.textContent)
            }
        }));
        if (!this.entries.length) return;

        const controls = makeElement("div", "enhancement-controls project-controls");
        const searchField = makeElement("label", "filter-field search-field");
        this.search = makeElement("input");
        this.search.type = "search";
        this.search.placeholder = "Search names or technologies";
        searchField.append(makeElement("span", "", "Search projects"), this.search);
        const categories = uniqueOptions(this.entries.map(entry => entry.info.category));
        const technologies = uniqueOptions(this.entries.flatMap(entry => entry.info.technologies));
        const category = labeledSelect("Category", [
            { label: "All categories", value: "" },
            ...categories.map(value => ({ label: value, value }))
        ]);
        const technology = labeledSelect("Technology", [
            { label: "All technologies", value: "" },
            ...technologies.map(value => ({ label: value, value }))
        ]);
        this.category = category.input;
        this.technology = technology.input;
        const reset = actionButton("Reset filters");
        this.status = liveStatus();
        controls.append(searchField, category.field, technology.field, reset);
        const enhancement = makeElement("div", "filter-enhancement");
        enhancement.append(controls, this.status);
        this.prepend(enhancement);

        this.search.addEventListener("input", this.applyFilters);
        this.category.addEventListener("change", this.applyFilters);
        this.technology.addEventListener("change", this.applyFilters);
        reset.addEventListener("click", this.resetFilters);
        this.enhanced = true;
        this.applyFilters();
    }

    /** Apply all selected filters and announce the number of visible projects. */
    applyFilters = () => {
        const filters = {
            search: this.search.value,
            category: this.category.value,
            technology: this.technology.value
        };
        const visible = showMatches(this.entries, record => matchesProject(record, filters));
        this.status.textContent = visible
            ? `Showing ${visible} of ${this.entries.length} projects.`
            : "No matching projects. Try changing or resetting your filters.";
    };

    /** Clear every facet and restore the complete project list. */
    resetFilters = () => {
        this.search.value = "";
        this.category.value = "";
        this.technology.value = "";
        this.applyFilters();
        this.search.focus();
    };
}
