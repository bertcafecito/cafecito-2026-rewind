# Cafecito 2026 Rewind

[![CI](https://github.com/bertcafecito/cafecito-2026-rewind/actions/workflows/ci.yml/badge.svg)](https://github.com/bertcafecito/cafecito-2026-rewind/actions/workflows/ci.yml)

A personal digital time capsule of code, coffee, community and curiosity, built for the [DEV New Year Challenge](https://dev.to/challenges/new-year-2026-12-30).

**Website:** [Cafecito 2026 Rewind](https://bertcafecito.github.io/cafecito-2026-rewind/) (requires GitHub Pages deployment).

## Stack
Hugo 0.147.9, HTML, CSS, native JavaScript/Web Components, Python 3.12 for data collection, and Node.js 22.19+ for tests and development-only audit tooling. No frontend framework or mandatory backend.

## Getting started
Open in VS Code Dev Containers (Docker required), or install the versions specified in `.hugo-version`, `.python-version`, and `.node-version`. On Linux, `bash scripts/install-hugo.sh` installs the pinned Hugo binary to `~/.local/bin`; add that directory to PATH.

```sh
python -m venv .venv
# Activate the virtual environment, then install dependencies.
python -m pip install -r requirements.txt
hugo server --bind 0.0.0.0
```

Open http://localhost:1313/cafecito-2026-rewind/ (or the URL printed by Hugo).

Build and validate:
```sh
python scripts/validate_data.py
hugo --gc --minify --panicOnWarning
python -m unittest discover -s tests -v
npm test
```

Run production browser and quality checks (development/CI only):

```sh
npm ci --ignore-scripts
python -m pip install -r requirements-browser.txt
python -m playwright install chromium
python tests/browser/check_interactions.py
python tests/browser/check_accessibility.py
python tests/browser/check_lighthouse.py
```

On Linux CI, use `python -m playwright install --with-deps chromium` to install browser system dependencies. Reports are saved under the ignored `reports/` directory. See [production readiness](docs/PRODUCTION_READINESS.md) for review targets, accessibility limitations, budgets and the year-end release procedure.

## Deployment
In repository Settings → Pages select **GitHub Actions** as the source. CI validates pull requests and main; the independent Deploy Pages workflow builds and publishes main. Generated output is not committed. Configure branch protection to require the CI `validate` check and a pull request; do not require another human's approval for a solo project.

## Roadmap
See [planned releases](docs/ROADMAP.md). v0.5.0 adds the digital time capsule, filterable memories, and downloadable keepsakes. See [time capsule content and privacy](docs/TIME_CAPSULE.md). The archive also includes progressively enhanced charts, search and filters. The existing static data tables and content remain available without JavaScript. See [interactive components](docs/INTERACTIVITY.md). v0.5.1 publishes seven Bert-approved personal stories, three favorites, and the AI-writing disclosure in the time capsule. v0.6.0 adds automated production checks, improved navigation and SEO metadata. v0.6.1 consolidates projects and milestones, turns Lessons into the personal journal, and introduces six downloadable recap cards. See [data sources and refresh instructions](docs/DATA_SOURCES.md).

## AI assistance
ChatGPT assisted with planning, implementation, testing, documentation, visual design and an illustrative workspace image. The project is intended as an individual, owner-directed entry; the owner should review and verify code and personal content before submission. ChatGPT also helped organize Bert’s notes, develop drafts, and edit the personal stories for clarity, structure and grammar. Bert reviewed and approved the final writing and its publication. See the archive’s About page and time capsule for the full disclosure.

## License
MIT. Personal archive content is not a license to redistribute private data.

## The 2026 Barista

The optional Google Gemini guide uses a separate, disabled-by-default Worker. See [Barista setup, usage controls, privacy and testing](docs/BARISTA.md). The existing Hugo archive never depends on the API.
