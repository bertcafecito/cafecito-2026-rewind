# Cafecito 2026 Rewind
This repository is a solo entry for the DEV New Year Challenge. The owner directs and reviews the work. AI tools may assist; disclose assistance honestly and credit third-party work.

## Architecture
- Hugo, Markdown, JSON, native HTML/CSS/JavaScript; no frontend framework.
- Keep core content browsable without JavaScript. Add Web Components only when interactivity warrants them.
- Python 3.12 for data tooling. Do not add dependencies without a clear purpose.
- Sponsor integrations (Gemini, Snowflake, Solana) are separate later phases; the archive must never require them to load.
- Use project-relative links with Hugo URL helpers; support GitHub Pages subpaths.
- Public data only; verify dates and statistics, never invent milestones. No secrets or personal/private data without owner approval.

## Readability and modularity
- Write for the next human reader. Prefer clarity and maintainability over clever, terse code.
- Organize code into small modules with clear responsibilities and explicit interfaces. Keep fetching, transformation, validation, and presentation separate.
- Prefer small, focused functions, descriptive names, and straightforward control flow. Avoid unnecessary abstraction, deeply nested logic, and duplication.
- Use consistent formatting and type hints where they improve clarity. Give every Python function and method a concise docstring explaining its purpose; document inputs, return values, side effects, and errors where they are not obvious.
- Add focused inline or block comments before non-obvious Python logic to explain why it works that way. Avoid comments that merely restate simple code.
- Keep configuration separate from business logic. Avoid hidden side effects and hard-coded values when configuration is appropriate.
- Write readable tests using descriptive test names and small, realistic fixtures. Make errors actionable.
- When changing existing code, preserve behavior, split overly large modules when helpful, and review the diff for human readability.

## Public communication
- Refer to the project owner as Bert in public GitHub comments, pull requests, issues, and other project communications.

## Workflow
- Work in small branches/PRs; preserve unrelated changes.
- Run `hugo --gc --minify --panicOnWarning` and `python -m unittest discover -s tests -v` before merging.
- Keep version, changelog and roadmap aligned; do not claim a deployment or release before verification.
