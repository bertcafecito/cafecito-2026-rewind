# Changelog
## 1.0.0
- Freeze the verified complete 2026 UTC snapshot: 152 unique linked-author commits, 111 authored pull requests, 12 published releases and eight included public repositories.
- Render the final totals throughout the archive, interactive visualizations and downloadable recap cards; preserve approved personal writing and curated milestones.
- Require complete-year data validation in CI and document the collection provenance and deployment checklist.
- Include the launch-ready README, DEV Challenge submission link, architecture diagram and Barista storefront screenshots.
- Rebuild the optional Barista fact catalog from the final snapshot when deploying the Worker separately; keep existing privacy, scope, availability and quota controls unchanged.

## 0.7.3
- Redesign the Barista as a responsive storefront with a readable status sign, coffee counter, hours and static self-service menu.
- Improve chat, keyboard focus and countdown resilience while preserving archive-only scope and server-authoritative limits.
- Add screenshots and status, privacy and failure regression tests to the launch checks.

## 0.7.2
- Supply GEMINI_API_KEY as an encrypted Worker secret on every manual deployment, using a repository Actions secret and temporary JSON file.
- Require the binding and verify the active Worker health reports the requested live mode and credential presence; no Gemini generation in deployment checks.
- Document credential recovery and add regression tests for missing keys, both deployment modes, and runtime readiness.

## 0.7.1
- Add storefront signs, hide ordering during closures, display server cooldown and remaining allowance.
- Restrict AI to complete allowlisted archive questions and reviewed technical facts; Gemini selects IDs rather than returning visitor-visible prose. Raw questions, history and personal prose are never sent.
- Redesign About and document the responsible AI exercise.
- Add negative tests for unrelated and personal questions, prompt manipulation and unsafe model output.

## 0.7.0
- Add the 2026 Barista, a native AI archive guide with a coffee menu, status, hours and source-linked answers.
- Add a Cloudflare Worker, Google Gemini integration, deterministic public knowledge generation and retrieval.
- Enforce server-side opening hours, SQLite usage reservations, bounded input/output, private credentials and an emergency shutoff.
- Add a manual deployment workflow and preserve the static archive when AI is disabled. Live deployment requires owner configuration and verification.

## 0.6.1
- Redesign the archive around Home, Numbers, Projects, Lessons and About. Redirect legacy archive, timeline and time capsule routes.
- Add six recap cards with local PNG downloads, a metric-switchable project universe, coding seasons and coding DNA. Remove duplicate chart presentations while preserving expandable source tables.
- Combine project exploration and milestone filters; organize approved personal stories into a journal and standalone reading pages with the existing keepsake exports.
- Improve contrast, responsive layout and readable labels; extend browser and static checks.

## 0.6.0
- Improve keyboard navigation, project context, story jump links, technical-to-personal navigation, headings and responsive reading.
- Add structured data, complete social metadata, sitemap discovery, noindex 404 fallback and a privacy-preserving referrer policy.
- Enforce local asset integrity, size budgets, internal anchors, and metadata checks. Automate browser interactions, axe accessibility audits and Lighthouse reports in CI.
- Keep workflow credentials read-only and unpersisted, pin development audit tools, and publish CI audit results as artifacts.
- Add a complete-year validation option and year-end refresh checklist without changing the partial-year source data.

## 0.5.1
- Publish seven Bert-approved personal stories: five reflections, a future-self letter, and a 2027 outlook.
- Add three favorite things and preserve the approved writing in the existing printable archive and Markdown/JSON keepsakes.
- Preserve long-form paragraph breaks and readable line lengths in the time capsule and print layout.
- Disclose AI-assisted drafting and editing, link related public project sources, and keep private notes and drafts out of the repository.

## 0.5.0
- Add a digital time capsule using verified public milestones and a separate approval-only editorial data contract.
- Add filterable memory cards, a native expandable future-self letter, reflection and favorites sections, and a 2027 outlook.
- Generate JSON and Markdown keepsakes from the same published content at build time; support printing and browsing without JavaScript.
- Keep unpublished personal stories outside the public repository for the v0.5.1 editorial phase.

## 0.4.0
- Add five native Web Components: monthly activity, language and repository charts, project explorer and timeline filter.
- Support metric switching, language ranking, project search/category/technology facets, and milestone month/category filtering with expandable details.
- Keep semantic tables, project cards and open milestone details fully browsable without JavaScript; use Hugo-rendered data as the single source of truth.
- Add modular ES modules, JSDoc, accessible native controls, Node unit tests and browser interaction checks. No runtime dependency or frontend framework.
- Update repository guidelines and CI to validate JavaScript.

## 0.3.0
- Refresh the site with a coffee-inspired, responsive editorial design and illustrative hero image.
- Add archive overview, numbers, featured project profiles, sourced timeline, technical takeaways and about/methodology pages.
- Split CSS and Hugo partials into focused, reusable modules; improve navigation, keyboard focus and sharing metadata.
- Keep statistics linked to the validated snapshot and reserve first-person stories for the v0.5.1 editorial phase.

## 0.2.0
- Collect real public GitHub activity using a modular Python REST client and explicit repository scope.
- Add versioned JSON schemas, cross-file validation, and sourced milestones.
- Render a static activity summary with clear snapshot coverage and methodology.
- Add a read-only manual Actions collection workflow that produces validated artifacts for PR review.
- Add focused collector, validation, and site tests; document human-readable modular code standards.

## 0.1.0
- Establish static Hugo theme, home and 2026 archive placeholder.
- Pin tool versions, configure dev container and Python project.
- Add repository guidance, issue/PR templates, smoke tests, CI and GitHub Pages workflow.
