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
| v0.7.2 | Deployment credential durability and verified Worker readiness |
| v0.7.3 | Remaining follow-up hardening: safe question aliases, provider diagnostics and accessibility refinements |
| v0.8.0 | Optional Snowflake |
| v0.9.0 | Optional Solana verification |
| v1.0.0 | Final DEV submission |

Challenge deadline: January 17, 2027 at 11:59 PM Pacific. Prioritize core archive; integrations must not block submission.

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

## v0.7.2 — Credential durability

- Provide the encrypted Gemini binding atomically from a repository Actions secret and validate Worker health after every deployment.
- Keep normal deployment manual and never call Gemini during readiness checks.

## v0.7.3 — Remaining follow-up recommendations

- Expand reviewed aliases only where real testing demonstrates safe archive questions are rejected. Do not reopen arbitrary free-form model output.
- Add privacy-safe provider failure categories, operational readiness checks and a repeatable synthetic post-deployment smoke checklist; no prompt or conversation logging.
- Refine mobile sign layout and keyboard focus based on actual visitor feedback, and maintain an explicit reviewed catalog as year-end data changes.
