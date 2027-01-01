<div align="center">

<img src="themes/rewind/static/images/coffee-workspace.webp" alt="An espresso, open notebook and warm winter light on a desk" width="640">

# ☕ Cafecito 2026 Rewind

### A year in code, coffee, community & curiosity.

A personal time capsule of the things Bert built, the lessons learned, and the moments that made 2026 worth remembering. Part developer recap, part journal, and home to an AI barista that actually takes coffee breaks.

[![CI](https://github.com/bertcafecito/cafecito-2026-rewind/actions/workflows/ci.yml/badge.svg)](https://github.com/bertcafecito/cafecito-2026-rewind/actions/workflows/ci.yml)
[![Deploy Pages](https://github.com/bertcafecito/cafecito-2026-rewind/actions/workflows/deploy.yml/badge.svg)](https://github.com/bertcafecito/cafecito-2026-rewind/actions/workflows/deploy.yml)
[![Release](https://img.shields.io/github/v/release/bertcafecito/cafecito-2026-rewind?color=9b603d)](https://github.com/bertcafecito/cafecito-2026-rewind/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-6f4e37)](LICENSE)

**[Explore the archive](https://bertcafecito.github.io/cafecito-2026-rewind/) · [Meet the Barista](https://bertcafecito.github.io/cafecito-2026-rewind/2026/barista/) · [Read the DEV submission](https://dev.to/bertcafecito/cafecito-2026-rewind-a-year-in-code-coffee-and-curiosity-19d1)**

Built for the [DEV New Year Challenge: Build Your 2026 Archive](https://dev.to/challenges/new-year-2026-12-30)  
Submitted for **Best Use of Google AI** and the overall challenge.

</div>

---

## A year is more than a commit graph

Cafecito Rewind combines a reproducible snapshot of public GitHub activity with the stories behind the software. From a family-inspired Oreo flavor checklist to a community calendar for Bayonne, this archive is about why projects exist, not just how many commits they contain.

The goal: keep the year discoverable, personal, and readable long after the challenge ends.

## Explore the archive

| Experience | What's inside |
| --- | --- |
| 🏠 [Home](https://bertcafecito.github.io/cafecito-2026-rewind/) | The year in one number, personal developer awards, and featured stories |
| 📊 [Numbers](https://bertcafecito.github.io/cafecito-2026-rewind/2026/numbers/) | Coding DNA, Coding Seasons, Project Universe, and interactive public GitHub statistics |
| 🚀 [Projects](https://bertcafecito.github.io/cafecito-2026-rewind/2026/projects/) | Searchable projects, source repositories, and a milestone journey |
| 📖 [Lessons](https://bertcafecito.github.io/cafecito-2026-rewind/2026/lessons/) | Personal stories, technical reflections, 2027 goals, and a letter to the future |
| ☕ [2026 Barista](https://bertcafecito.github.io/cafecito-2026-rewind/2026/barista/) | An optional, Gemini-powered guide to the public archive |
| 🔎 [About](https://bertcafecito.github.io/cafecito-2026-rewind/2026/about/) | Data provenance, methodology, limitations, privacy, and AI disclosure |

Downloadable recap cards and time-capsule keepsakes make the archive something to save, not just scroll through.

## Meet the 2026 Barista

<table>
  <tr>
    <th>Open for orders</th>
    <th>Taking a coffee break / closed</th>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/barista-open.webp" alt="Desktop Barista storefront with an open sign, coffee menu, supported questions and order form" width="440"></td>
    <td align="center"><img src="docs/screenshots/barista-closed.webp" alt="Mobile Barista storefront with a closed sign and no order form" width="200"></td>
  </tr>
</table>

*Screenshots from the v0.7.3 mocked browser tests; they illustrate interface states, not live Gemini responses.*

The Barista is **not** a general-purpose chatbot. It is a small, archive-only guide powered by Google's Gemini API and a Cloudflare Worker. Think of it as a café employee who knows the menu, sticks to it, and closes the counter when the shop is closed.

- **Grounded answers:** Gemini receives a canonical topic and reviewed candidate facts, and returns fact IDs. The Worker verifies the IDs and renders approved text with archive source links.
- **Privacy boundaries:** unsupported, unrelated, and personal-information requests are declined; raw visitor questions and conversation history are not sent to Gemini.
- **Business hours:** clear open/closed signs, scheduled breaks, a limited daily special, and no ordering when closed.
- **Usage controls:** server-side visitor and shared limits, cooldowns, and atomic reservations coordinated through a Cloudflare Durable Object.
- **Graceful degradation:** a static self-service menu remains available when AI is disabled, closed, or unavailable.

The narrow design intentionally trades conversational flexibility for predictability. It is not a guarantee against incorrect fact selection or service failure.

[Read the Barista architecture, privacy model, setup and testing guide →](docs/BARISTA.md)

## Behind the counter

[![Hugo](https://img.shields.io/badge/Hugo-FF4088?logo=hugo&logoColor=white)](https://gohugo.io/)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![JavaScript](https://img.shields.io/badge/JavaScript-Native-F7DF1E?logo=javascript&logoColor=black)](docs/INTERACTIVITY.md)
[![Google Gemini](https://img.shields.io/badge/Google-Gemini-4285F4?logo=googlegemini&logoColor=white)](docs/BARISTA.md)
[![Cloudflare Workers](https://img.shields.io/badge/Cloudflare-Workers-F38020?logo=cloudflare&logoColor=white)](docs/BARISTA.md)
[![GitHub Pages](https://img.shields.io/badge/GitHub-Pages-24292F?logo=github&logoColor=white)](https://bertcafecito.github.io/cafecito-2026-rewind/)

**Static first. Progressive enhancement. Optional AI.** There is no frontend framework, mandatory backend, or runtime build tool. Hugo renders the core archive; native Web Components enhance it; Python handles data collection and validation.

```mermaid
flowchart TD
    GitHub[Public GitHub activity] --> Python[Python collection and validation]
    Python --> JSON[Versioned JSON snapshot]
    Stories[Curated Markdown and milestones] --> Hugo[Hugo static build]
    JSON --> Hugo
    Hugo --> Pages[GitHub Pages]
    Pages --> Browser[Browser and native Web Components]
    Browser -. Optional Barista requests .-> Worker[Cloudflare Worker]
    Worker --> Ledger[Durable Object quota ledger]
    Worker --> Facts[Reviewed public fact catalog]
    Facts --> Gemini[Google Gemini fact selection]
    Gemini --> Worker
    Worker --> Browser
```

The architecture deliberately keeps the website independent of live Gemini and Cloudflare availability.

### Data you can trust

- Public, in-scope repository activity, collected into versioned JSON and validated before building.
- Commits deduplicated by SHA; language breakdown based on repository language bytes rather than annual lines written.
- Complete 2026 UTC activity window with a published collection cutoff and coverage. Language-byte figures reflect the collection-time snapshot.
- Curated, approved personal stories kept distinct from collected statistics and the Barista's technical fact catalog.

See [data sources and refresh instructions](docs/DATA_SOURCES.md), [snapshot details](docs/DATA_SNAPSHOT.md), and the [year-end release procedure](docs/PRODUCTION_READINESS.md).

## Run it locally

The archive can be built and explored without any API key or cloud account.

**Requirements:** Hugo 0.147.9, Python 3.12, and Node.js 22.19+ (JavaScript tests and development-only audit tooling). Exact pins are in [.hugo-version](.hugo-version), [.python-version](.python-version) and [.node-version](.node-version). VS Code Dev Containers with Docker is also supported.

```sh
git clone https://github.com/bertcafecito/cafecito-2026-rewind.git
cd cafecito-2026-rewind

python -m venv .venv
# Activate the virtual environment for your operating system.
python -m pip install -r requirements.txt

hugo server --bind 0.0.0.0
```

Open [http://localhost:1313/cafecito-2026-rewind/](http://localhost:1313/cafecito-2026-rewind/) or the URL printed by Hugo. On Linux, [scripts/install-hugo.sh](scripts/install-hugo.sh) installs the pinned Hugo binary to `~/.local/bin`; add the directory to PATH.

### Tests and production checks

```sh
npm ci --ignore-scripts
python scripts/validate_data.py --require-complete-year
hugo --gc --minify --panicOnWarning
python -m unittest discover -s tests -v
npm test
npm run test:barista
```

Browser and quality checks (development/CI only):

```sh
python -m pip install -r requirements-browser.txt
python -m playwright install chromium
python tests/browser/check_interactions.py
python tests/browser/check_barista.py
python tests/browser/check_accessibility.py
python tests/browser/check_lighthouse.py
```

On Linux CI, use `python -m playwright install --with-deps chromium`. Reports are saved under the ignored `reports/` directory. CI runs mocked backend tests, browser checks, accessibility audits and asset budgets without live AI credentials; Lighthouse scores are review targets, not accessibility certification. See [production readiness](docs/PRODUCTION_READINESS.md).

### Deployment

GitHub Pages publishes the static build using the independent [Deploy Pages workflow](.github/workflows/deploy.yml). In repository Settings → Pages, choose **GitHub Actions** as the source. CI validates pull requests and main; generated output is not committed. Require the CI `validate` check and a pull request for the protected main branch; avoid requiring another human's approval for a solo project.

The Barista is deployed separately and **disabled by default**. Follow [the Worker deployment guide](docs/BARISTA.md) to configure encrypted secrets, opt in to live Gemini requests, and verify health. Never commit API keys or secrets.

## Repository map

```text
content/2026/          Archive pages, projects and personal stories
data/                  Versioned archive data and Barista hours
config/                Collector configuration
schemas/               Data contracts
scripts/               Python collection, validation and knowledge tooling
themes/rewind/         Hugo layouts, CSS and native Web Components
services/barista-api/  Optional Cloudflare Worker and its tests
tests/                 Python, JavaScript and browser tests
docs/                  Architecture, methodology and release guides
.github/workflows/     Collection, CI and independent deployment workflows
```

## Project handbook

| Document | Purpose |
| --- | --- |
| [Roadmap](docs/ROADMAP.md) · [Changelog](CHANGELOG.md) | Milestones and release history |
| [Data sources](docs/DATA_SOURCES.md) · [Snapshot](docs/DATA_SNAPSHOT.md) | Collection scope, provenance and refreshing the archive |
| [Interactive components](docs/INTERACTIVITY.md) | Progressive enhancement and static fallbacks |
| [Time capsule](docs/TIME_CAPSULE.md) | Editorial content, keepsakes and privacy |
| [Barista](docs/BARISTA.md) | Gemini, cost controls, deployment and security boundaries |
| [Production readiness](docs/PRODUCTION_READINESS.md) | Quality gates, accessibility and year-end release |
| [AGENTS.md](AGENTS.md) · [Contributing](CONTRIBUTING.md) | Readable, modular code and contribution guidelines |

## Built in public, with AI assistance

Bert directed the project, chose the milestones, reviewed the implementation and approved the personal stories. ChatGPT assisted with planning, implementation, testing, documentation, visual design, the illustrative hero image, and editorial organization and editing, including the DEV submission. The Gemini Barista is a separate product feature.

During the challenge, this is an individual, owner-directed entry. Feedback, suggestions and bug reports are welcome through [GitHub Issues](https://github.com/bertcafecito/cafecito-2026-rewind/issues). Please do not include private information or credentials. Implementation contributions can be reviewed after the challenge under the [contribution guidelines](CONTRIBUTING.md).

## License

[MIT](LICENSE). The software is open source; the license does not authorize redistribution of private information.

---

<div align="center">

**A little code. A little coffee. A lot to remember.**

[Visit the archive](https://bertcafecito.github.io/cafecito-2026-rewind/) · [Read the DEV post](https://dev.to/bertcafecito/cafecito-2026-rewind-a-year-in-code-coffee-and-curiosity-19d1) · [Give feedback](https://github.com/bertcafecito/cafecito-2026-rewind/issues)

If the project inspires you to make your own year-in-review, a ⭐ is always appreciated.

</div>
