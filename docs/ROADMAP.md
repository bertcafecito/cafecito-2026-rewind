# Roadmap
| Version | Scope |
| --- | --- |
| v0.1.0 | Hugo foundation, development environment, tests, CI/CD |
| v0.2.0 | Python collection, verified JSON contracts |
| v0.3.0 | Archive pages and project stories |
| v0.4.0 | Progressive enhancement, native Web Components, charts |
| v0.5.0 | Reflections and time capsule |
| v0.5.1 | Personal storytelling: Bert outlines, writes, and edits stories with AI assistance |
| v0.6.0 | Production readiness: accessibility, SEO, browser/audit CI, navigation, asset budgets and year-end refresh procedure |
| v0.6.1 | Cafecito Reimagined: five-page redesign, six recap graphics, story reading pages and readability |
| v0.7.0 | Meet the 2026 Barista: Gemini, source-linked chat, operating hours and budget controls |
| v0.7.1 | Responsible AI and coffee shop experience; About redesign and security tests |
| v0.7.2 | Follow-up hardening based on live testing: safe question aliases, provider diagnostics and accessibility refinements |
| v0.7.3 | Barista storefront redesign and launch polish |
| v0.8.0 | Optional Snowflake — deferred; not a launch requirement |
| v1.0.0 | Final DEV submission |

Challenge deadline: January 17, 2027 at 11:59 PM Pacific. Prioritize core archive; integrations must not block submission. Target public launch December 31, 2026–January 1, 2027 (Eastern time), subject to Bert’s review. Solana integration is out of scope; do not implement it. Snowflake may be revisited separately without delaying the launch.

## v0.5.1 — Personal Storytelling & AI-Assisted Editorial Review

This is an editorial/content-only release between the time capsule and production readiness. It is not the Google Gemini integration phase. Bert remains the author and final editor.

- Outline selected stories, lessons, reflections and meaningful moments together, using only verified facts or details Bert supplies.
- Draft stories from Bert's notes and personal perspective; use AI for prompts, structure, grammar, clarity and editing without inventing experiences, quotations or achievements.
- Review each story for accuracy, voice, privacy and consent. Keep unpublished drafts and sensitive details out of the public repository unless Bert explicitly approves publication.
- Record source links where appropriate and disclose AI assistance in the archive and submission article.
- Publish only Bert-approved stories, run existing validation and site checks, and submit a content-only PR for review before merging.

**Exit criteria:** Bert has approved all final stories and their publication; the archive renders the stories correctly, preserves personal voice and privacy, and includes an accurate AI disclosure.

## v0.6.0 — Production readiness

- Ship a standalone static archive with keyboard and mobile browser coverage, accessible navigation, social metadata, structured data, a missing-page fallback and internal link/asset validation.
- Run browser interaction tests and axe WCAG-tagged audits as part of CI. Record mobile Lighthouse scores for representative pages; scores are review targets rather than unstable build gates.
- Preserve approved personal prose and avoid runtime dependencies, third-party requests and stored workflow credentials.
- Review [production checks and limitations](PRODUCTION_READINESS.md). The current snapshot is partial; collect again after the UTC year closes. The final submission must pass the explicit complete-year data check.

## v0.7.0 — Meet the 2026 Barista

See [architecture, security and manual deployment](BARISTA.md). The phase is complete only after a live, source-linked response has been verified by Bert.

## v0.7.1 — Responsible AI and coffee shop experience

- Strict allowlisted complete questions; reviewed technical fact selection rather than model-written answers. Public personal prose stays on the archive, outside the AI catalog.
- Show storefront signs and authoritative visitor cooldown/allowance; hide ordering whenever service is unavailable.
- After Bert reviews and merges: manually deploy the Worker with live enabled, verify the policy version and check a valid project question plus privacy, unrelated, mixed-topic, injection and follow-up refusals. Do not exhaust the shared quota or test real private information.

## v0.7.2 — Follow-up recommendations (not part of v0.7.1)

- Expand reviewed aliases only where real testing demonstrates safe archive questions are rejected. Do not reopen arbitrary free-form model output.
- Add privacy-safe provider failure categories, operational readiness checks and a repeatable synthetic post-deployment smoke checklist; no prompt or conversation logging.
- Refine mobile sign layout and keyboard focus based on actual visitor feedback, and maintain an explicit reviewed catalog as year-end data changes.

## v0.7.3 — Barista Storefront & Launch Polish

**Target:** prepare and review December 31, 2026; publish by January 1, 2027 if approved and checks pass.

- Inspect the deployed page on desktop and mobile; refine it as a cohesive Cafecito storefront with readable typography, hierarchy, spacing, contrast and responsive navigation.
- Integrate a clear open/closed/break/unavailable sign. Display the ordering form only when ordering is permitted; make suggested questions, answers and archive source links readable and keyboard-accessible.
- Preserve existing Gemini security, private-information and off-topic refusals, reviewed archive-only facts, rate and spending limits, operating hours, and secure Cloudflare deployment. Do not broaden the agent’s remit.
- Verify status states, responsive layout, keyboard accessibility, regressions and safe approved/refused questions using synthetic inputs; provide screenshots and a reviewable PR.
- Prepare the launch checklist: confirm data refresh after year-end, site build, deployment, links and DEV submission materials. Obtain Bert’s approval before merging and supply release title and notes after merge.

**Not in scope:** Solana, mandatory Snowflake, new paid services or additional features that delay publication.
