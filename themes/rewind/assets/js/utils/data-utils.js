/** Normalize text for consistent, case-insensitive filtering.
 * @param {string} value - Text from a user or a rendered record.
 * @returns {string} Trimmed lower-case text.
 */
export function normalizeText(value) {
    return String(value ?? "").trim().toLocaleLowerCase("en");
}

/** Return distinct, nonempty options in alphabetical order.
 * @param {string[]} values - Candidate labels from archive records.
 * @returns {string[]} Sorted, unique labels.
 */
export function uniqueOptions(values) {
    return [...new Set(values.filter(Boolean))].sort((left, right) =>
        left.localeCompare(right, "en")
    );
}

/** Test a project against search text, category, and technology filters.
 * @param {Object} project - Name, description, category and technologies.
 * @param {Object} filters - Optional search, category and technology.
 * @returns {boolean} Whether every selected filter matches.
 */
export function matchesProject(project, filters) {
    const searchableText = normalizeText([
        project.name,
        project.description,
        project.category,
        ...project.technologies
    ].join(" "));

    // Combine filters rather than letting one selection override another.
    return searchableText.includes(normalizeText(filters.search))
        && (!filters.category || project.category === filters.category)
        && (!filters.technology || project.technologies.includes(filters.technology));
}

/** Test a milestone against independent month and category filters.
 * @param {Object} milestone - A sourced date and category.
 * @param {Object} filters - Optional YYYY-MM month and category.
 * @returns {boolean} True for matching milestones.
 */
export function matchesMilestone(milestone, filters) {
    return (!filters.month || milestone.date.slice(0, 7) === filters.month)
        && (!filters.category || milestone.category === filters.category);
}

/** Build chronological month options with stable UTC display labels.
 * @param {string[]} dates - ISO date-only archive records.
 * @returns {Array<{label: string, value: string}>} Native select choices.
 */
export function monthOptions(dates) {
    const formatter = new Intl.DateTimeFormat("en", { month: "long", year: "numeric", timeZone: "UTC" });
    return [
        { label: "All months", value: "" },
        ...uniqueOptions(dates.map(date => date.slice(0, 7))).map(value => ({
            label: formatter.format(new Date(`${value}-01T00:00:00Z`)),
            value
        }))
    ];
}

/** Build distinct category options with human-readable labels.
 * @param {string[]} categories - Machine-readable category slugs.
 * @returns {Array<{label: string, value: string}>} Native select choices.
 */
export function categoryOptions(categories) {
    return [
        { label: "All categories", value: "" },
        ...uniqueOptions(categories).map(value => ({ label: value.replaceAll("-", " "), value }))
    ];
}
