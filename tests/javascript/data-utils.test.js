import test from "node:test";
import assert from "node:assert/strict";
import { categoryOptions, monthOptions, matchesMilestone, matchesProject, normalizeText, uniqueOptions } from "../../themes/rewind/assets/js/utils/data-utils.js";

const project = {
    name: "Bayonne Events",
    description: "Collect public community events",
    category: "Data engineering",
    technologies: ["Python", "Scrapy"]
};

test("normalization trims text and ignores case", () => {
    assert.equal(normalizeText("  PYTHON "), "python");
    assert.equal(normalizeText(null), "");
});

test("facet options are unique, nonempty and sorted", () => {
    assert.deepEqual(uniqueOptions(["Python", "", "CSS", "Python"]), ["CSS", "Python"]);
});

test("project search includes technologies and descriptions", () => {
    assert.equal(matchesProject(project, { search: "  SCRAPY  " }), true);
    assert.equal(matchesProject(project, { search: "community" }), true);
    assert.equal(matchesProject(project, { search: "missing" }), false);
});

test("project filters combine all selected facets", () => {
    assert.equal(matchesProject(project, {
        search: "bayonne", category: "Data engineering", technology: "Python"
    }), true);
    assert.equal(matchesProject(project, { search: "bayonne", technology: "CSS" }), false);
    assert.equal(matchesProject(project, { category: "Other", technology: "Python" }), false);
    assert.equal(matchesProject(project, {}), true);
});

test("timeline filters intersect category and month", () => {
    const milestone = { date: "2026-12-03", category: "community" };
    assert.equal(matchesMilestone(milestone, { month: "2026-12", category: "community" }), true);
    assert.equal(matchesMilestone(milestone, { month: "2026-11" }), false);
    assert.equal(matchesMilestone(milestone, { category: "release" }), false);
    assert.equal(matchesMilestone(milestone, {}), true);
});

test("month options deduplicate dates and use chronological UTC labels", () => {
    assert.deepEqual(monthOptions(["2026-12-05", "2026-04-27", "2026-12-03"]), [
        { label: "All months", value: "" },
        { label: "April 2026", value: "2026-04" },
        { label: "December 2026", value: "2026-12" }
    ]);
    assert.deepEqual(monthOptions([]), [{ label: "All months", value: "" }]);
});

test("category options retain filter values while humanizing labels", () => {
    assert.deepEqual(categoryOptions(["open-source", "community", "open-source"]), [
        { label: "All categories", value: "" },
        { label: "community", value: "community" },
        { label: "open source", value: "open-source" }
    ]);
});
