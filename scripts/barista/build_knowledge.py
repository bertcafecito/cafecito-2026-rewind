"""Build a source-linked knowledge base from public, approved archive records."""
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
    """Include only published archive facts and explicitly approved editorial text."""
    documents = []

    def add(identifier: str, title: str, url: str, text: str) -> None:
        """Add one stable citation record to the knowledge base."""
        documents.append({"id": identifier, "title": title, "url": url, "text": text})

    github = read_json("github.json")
    metadata = read_json("metadata.json")
    scope = f"Archive cutoff (exclusive): {metadata['window_end_exclusive']}. Complete year: {metadata['complete_year']}. {metadata['scope']}"
    numbers = BASE + "2026/numbers/"
    add("totals", "Public GitHub activity", numbers,
        f"{scope}\nTotals: {json.dumps(github['totals'])}. Monthly counts: {json.dumps(github['monthly'])}")
    add("languages", "Coding DNA", numbers,
        f"{scope}\nRepository language bytes (not code written in 2026): {json.dumps(github['language_bytes'])}")
    for repository in read_json("repositories.json")["repositories"]:
        add("repository:" + repository["name"], repository["name"], repository["url"],
            f"{scope}\nRepository counts may overlap. {json.dumps(repository, ensure_ascii=False)}")
    for path in sorted((ROOT / "content/2026/projects").glob("*.md")):
        if path.name == "_index.md":
            continue
        fields, body = markdown(path)
        add("project:" + path.stem, fields["title"], BASE + "2026/projects/" + path.stem + "/",
            f"{fields.get('description', '')}\nTechnologies: {fields.get('technologies', '')}\n{body}")
    for index, item in enumerate(read_json("milestones.json")["milestones"]):
        add(f"milestone:{index}", item["title"], item["url"], f"{item['date']}: {item['description']}")
    editorial = read_json("time_capsule.json")
    stories = {}
    for path in (ROOT / "content/2026").glob("story-*.md"):
        fields, _ = markdown(path)
        stories[fields["title"]] = BASE + fields["url"].lstrip("/")
    lessons = BASE + "2026/lessons/"
    for section in ("reflections", "favorites", "outlook", "memories", "letter"):
        entries = editorial[section]
        if section == "letter":
            entries = [entries] if entries else []
        for index, item in enumerate(entries):
            if item.get("approved") is True:
                add(f"{section}:{index}", item["title"], stories.get(item["title"], lessons), item["body"])
    _, body = markdown(ROOT / "content/2026/lessons.md")
    add("technical-lessons", "Technical lessons", lessons, body)
    version = hashlib.sha256(json.dumps(documents, sort_keys=True).encode()).hexdigest()
    return {"version": version, "scope": scope, "documents": documents}


def main() -> None:
    """Write derived data only to the ignored Worker build directory."""
    knowledge = build_knowledge()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(knowledge, ensure_ascii=False, indent=2) + "\n")
    print(f"Prepared {len(knowledge['documents'])} public citation records.")


if __name__ == "__main__":
    main()
