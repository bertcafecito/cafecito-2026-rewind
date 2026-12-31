"""Build a small, reviewable public fact catalog for the archive subject expert."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "data/2026"
BASE = "https://bertcafecito.github.io/cafecito-2026-rewind/"
OUTPUT = ROOT / "services/barista-api/src/generated/knowledge.json"


def read_json(name: str) -> dict:
    """Read a validated archive JSON file."""
    return json.loads((ARCHIVE / name).read_text())


def markdown(path: Path) -> tuple[dict, str]:
    """Read the simple, known YAML front matter and public Markdown body."""
    _, header, body = path.read_text().split("---", 2)
    fields = {}
    for line in header.strip().splitlines():
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip().strip('"')
    return fields, body.strip()


def build_knowledge() -> dict:
    """Include reviewed technical summaries and numeric facts, never personal prose."""
    documents = []

    def add(identifier: str, topic: str, title: str, url: str, text: str) -> None:
        """Add a stable, display-ready public technical fact."""
        documents.append({"id": identifier, "topic": topic, "title": title, "url": url, "text": text})

    github = read_json("github.json")
    metadata = read_json("metadata.json")
    scope = f"Public GitHub snapshot through {metadata['window_end_exclusive']} (exclusive). Complete year: {metadata['complete_year']}."
    numbers = BASE + "2026/numbers/"
    totals = github["totals"]
    peak = max(github["monthly"], key=lambda month: month["commits"])
    add("totals", "activity", "Public GitHub activity", numbers,
        f"The snapshot covers {totals['repositories']} repositories, {totals['commits']} commits, "
        f"{totals['pull_requests']} pull requests and {totals['releases']} releases. "
        f"The most active month by commits was {peak['month']} with {peak['commits']} commits. {scope}")
    ranked = sorted(github["language_bytes"].items(), key=lambda item: -item[1])
    add("languages", "languages", "Coding DNA", numbers,
        "Largest repository language totals by bytes: " + ", ".join(f"{name}: {count:,}" for name, count in ranked)
        + ". These are snapshot language bytes, not code written in 2026. " + scope)

    # Explicitly reviewed technical summaries; do not ingest arbitrary repository metadata,
    # personal stories, free-form milestones, or future Markdown changes into model output.
    catalog = [
        ("project:bayonne-community-portal", "Bayonne Community Portal", "projects/bayonne-community-portal/",
         "An independent Vue and Vite community portal for discovering public events and resources in Bayonne."),
        ("project:bayonne-events", "Bayonne Events Scraper", "projects/bayonne-events/",
         "A Python Scrapy data collector that normalizes public events into a shared JSON contract."),
        ("project:cafecito-rewind", "Cafecito 2026 Rewind", "projects/cafecito-rewind/",
         "A static Hugo year-in-review archive with a validated Python data pipeline, native JavaScript and GitHub Pages."),
        ("project:cafecito-software", "Cafecito Software website", "projects/cafecito-software/",
         "A static Hugo website for software projects, technical articles and developer resources."),
        ("project:oreo-flavors", "Oreo Flavors", "projects/oreo-flavors/",
         "A public collaborative checklist for discovering and tracking Oreo varieties, with community contributions.")
    ]
    for identifier, title, path, summary in catalog:
        add(identifier, "projects", title, BASE + "2026/" + path, summary)

    milestone_titles = {
        "Bayonne Community Portal repository created",
        "Oreo Flavors repository created",
        "Cafecito Software website repository created",
        "Bayonne events scraper repository created",
        "Cafecito 2026 Rewind foundation released"
    }
    for index, item in enumerate(read_json("milestones.json")["milestones"]):
        if item["title"] in milestone_titles:
            add(f"milestone:{index}", "milestones", item["title"], BASE + "2026/projects/",
                f"{item['date']}: {item['title']}.")

    lessons = BASE + "2026/lessons/"
    add("lesson:contracts", "lessons", "Keep data and presentation separate", lessons,
        "A defined data contract lets a presentation layer change independently of the collector.")
    add("lesson:contributions", "lessons", "Make projects approachable", lessons,
        "Clear documentation and small contributions make focused open-source projects easier to participate in.")
    add("lesson:complexity", "lessons", "Choose tools for the requirements", lessons,
        "Static site generation suits content-first sites; interactive applications may benefit from a richer frontend.")
    add("goals:professional", "goals", "Published professional goals for 2027", lessons,
        "The published professional outlook includes AWS certifications, responsible AI learning and continued open-source development.")
    add("archive:architecture", "archive", "Archive architecture", BASE + "2026/about/",
        "The archive uses Python for data collection, Hugo for static pages, native JavaScript for interactions, "
        "and Google Gemini through a separate Cloudflare Worker. The static archive remains available without AI.")
    version = hashlib.sha256(json.dumps(documents, sort_keys=True).encode()).hexdigest()
    return {"version": version, "scope": scope, "documents": documents}


def main() -> None:
    """Write derived data only to the ignored Worker build directory."""
    knowledge = build_knowledge()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(knowledge, ensure_ascii=False, indent=2) + "\n")
    print(f"Prepared {len(knowledge['documents'])} reviewed technical facts.")


if __name__ == "__main__":
    main()
