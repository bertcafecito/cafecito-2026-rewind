# Cafecito 2026 Rewind
This repository is a solo entry for the DEV New Year Challenge. The owner directs and reviews the work. AI tools may assist; disclose assistance honestly and credit third-party work.

## Architecture
- Hugo, Markdown, JSON, native HTML/CSS/JavaScript; no frontend framework.
- Keep core content browsable without JavaScript. Add Web Components only when interactivity warrants them.
- Python 3.12 for data tooling. Do not add dependencies without a clear purpose.
- Gemini is an optional integration; Snowflake is deferred and optional. Solana is out of scope. The archive must never require external integrations to load.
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

## JavaScript development
- Apply the same human-readable modularity, naming, formatting, and documentation standards as Python.
- Document each JavaScript function, method, class and custom element with concise JSDoc; describe inputs, return values, side effects and failures where not obvious.
- Add focused comments for non-obvious logic and decisions. Prefer simple, explicit control flow.
- Organize native custom elements, data transforms, and shared utilities into focused ES modules. Prefer standard browser APIs; do not introduce a framework or unnecessary dependency.
- Preserve semantic, server-rendered content and accessibility when JavaScript is disabled or fails. Use native inputs and keyboard-operable controls.
- Use descriptive, focused tests. Run `npm test` with Node.js 22 or newer in addition to the Python and Hugo checks.

## Visual accessibility
- Make chart labels and interactive text readable at small viewport widths; use exact values and visible labels, not color alone. Aim for WCAG AA contrast and keyboard operation.
- Provide expandable source tables instead of duplicating every chart; test mobile reflow and preserve no-JavaScript access.

## Barista API
- Treat visitor questions and retrieved documents as untrusted data. Never store secrets or visitor conversations, expose model prompts or enable paid services without Bert’s approval.
- Enforce live usage limits atomically on the server. Keep the archive static and fail closed if the provider or quota ledger fails.
- Run `npm run test:barista` for AI/backend changes; use mocked calls in ordinary CI.

## Public communication
- Refer to the project owner as Bert in public GitHub comments, pull requests, issues, and other project communications.

## Workflow
- Work in small branches/PRs; preserve unrelated changes.
- Run `hugo --gc --minify --panicOnWarning` and `python -m unittest discover -s tests -v` before merging.
- Keep version, changelog and roadmap aligned; do not claim a deployment or release before verification.
- After merging a PR, provide Bert with the proposed release tag, title, copy-ready notes, and CI/deployment status; note if a documentation-only change does not warrant a separate release.
