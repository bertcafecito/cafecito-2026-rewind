# Cafecito 2026 Rewind

[![CI](https://github.com/bertcafecito/cafecito-2026-rewind/actions/workflows/ci.yml/badge.svg)](https://github.com/bertcafecito/cafecito-2026-rewind/actions/workflows/ci.yml)

A personal digital time capsule of code, coffee, community and curiosity, built for the [DEV New Year Challenge](https://dev.to/challenges/new-year-2026-12-30).

**Website:** [Cafecito 2026 Rewind](https://bertcafecito.github.io/cafecito-2026-rewind/) (requires GitHub Pages deployment).

## Stack
Hugo 0.147.9, HTML, CSS, native JavaScript/Web Components when needed, and Python 3.12 for data collection. No frontend framework or mandatory backend.

## Getting started
Open in VS Code Dev Containers (Docker required), or install the versions specified in `.hugo-version` and `.python-version`. On Linux, `bash scripts/install-hugo.sh` installs the pinned Hugo binary to `~/.local/bin`; add that directory to PATH.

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
```

## Deployment
In repository Settings → Pages select **GitHub Actions** as the source. CI validates pull requests and main; the independent Deploy Pages workflow builds and publishes main. Generated output is not committed. Configure branch protection to require the CI `validate` check and a pull request; do not require another human's approval for a solo project.

## Roadmap
See [planned releases](docs/ROADMAP.md). v0.3.0 presents the validated public snapshot through an editorial home page, project profiles, monthly numbers, chronological milestones, lessons and methodology. Personal stories remain reserved for v0.5.1. See [data sources and refresh instructions](docs/DATA_SOURCES.md).

## AI assistance
ChatGPT assisted with planning, implementation, testing, documentation, visual design and an illustrative workspace image. The project is intended as an individual, owner-directed entry; the owner should review and verify code and personal content before submission. Further AI assistance and third-party sources will be disclosed as appropriate.

## License
MIT. Personal archive content is not a license to redistribute private data.
