# Cafecito 2026 Rewind
This repository is a solo entry for the DEV New Year Challenge. The owner directs and reviews the work. AI tools may assist; disclose assistance honestly and credit third-party work.

## Architecture
- Hugo, Markdown, JSON, native HTML/CSS/JavaScript; no frontend framework.
- Keep core content browsable without JavaScript. Add Web Components only when interactivity warrants them.
- Python 3.12 for data tooling. Do not add dependencies without a clear purpose.
- Sponsor integrations (Gemini, Snowflake, Solana) are separate later phases; the archive must never require them to load.
- Use project-relative links with Hugo URL helpers; support GitHub Pages subpaths.
- Public data only; verify dates and statistics, never invent milestones. No secrets or personal/private data without owner approval.

## Workflow
- Work in small branches/PRs; preserve unrelated changes.
- Run `hugo --gc --minify --panicOnWarning` and `python -m unittest discover -s tests -v` before merging.
- Keep version, changelog and roadmap aligned; do not claim a deployment or release before verification.
