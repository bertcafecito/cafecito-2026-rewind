/** Create an element with optional class and text without interpreting HTML.
 * @param {string} tag - HTML tag name.
 * @param {string} [className] - Optional CSS class.
 * @param {string} [text] - Plain text content.
 * @returns {HTMLElement} A detached element.
 */
export function makeElement(tag, className = "", text = "") {
    const element = document.createElement(tag);
    if (className) element.className = className;
    if (text) element.textContent = text;
    return element;
}

/** Build a native, visibly labeled select with display labels and values.
 * @param {string} labelText - Accessible control label.
 * @param {Array<{label: string, value: string}>} options - Select choices.
 * @returns {{field: HTMLLabelElement, input: HTMLSelectElement}} Control and wrapper.
 */
export function labeledSelect(labelText, options) {
    const field = makeElement("label", "filter-field");
    const input = makeElement("select");
    // Give the select the visible label itself rather than including option text
    // in its accessible name on browsers that resolve wrapping labels broadly.
    input.setAttribute("aria-label", labelText);
    field.append(makeElement("span", "", labelText), input);
    for (const option of options) {
        const item = makeElement("option", "", option.label);
        item.value = option.value;
        input.append(item);
    }
    return { field, input };
}

/** Build a native button that never submits an enclosing form.
 * @param {string} text - Button label.
 * @returns {HTMLButtonElement} The button.
 */
export function actionButton(text) {
    const button = makeElement("button", "filter-button", text);
    button.type = "button";
    return button;
}

/** Create a status message announced politely when its contents change.
 * @returns {HTMLElement} A status paragraph.
 */
export function liveStatus() {
    const status = makeElement("p", "enhancement-status");
    status.setAttribute("role", "status");
    status.setAttribute("aria-live", "polite");
    return status;
}

/** Hide nonmatching records without removing their content from the DOM.
 * @param {Array<{element: HTMLElement, info: Object}>} entries - Rendered records.
 * @param {Function} predicate - Match function taking one record.
 * @returns {number} Number of visible records.
 */
export function showMatches(entries, predicate) {
    let visible = 0;
    for (const entry of entries) {
        const matches = predicate(entry.info);
        entry.element.hidden = !matches;
        if (matches) visible += 1;
    }
    return visible;
}
