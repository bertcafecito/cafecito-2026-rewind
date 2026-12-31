"""Validate the versioned snapshot against JSON Schema and cross-file invariants."""
import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from archive_time import ROOT, timestamp
from validate_capsule import validate_capsule

NAMES = ("github", "repositories", "metadata", "milestones")


def require(condition, message):
    """Raise a descriptive validation error when an invariant is not satisfied."""
    if not condition:
        raise ValueError(message)


def validate_snapshot(data, *, require_complete_year=False):
    """Validate the four archive datasets together before they are used.

    Check each file against its JSON Schema, then ensure that the coverage
    dates, monthly totals, repository counts, language bytes, release links,
    and milestone dates agree across files. Optionally require the full UTC
    year for a final release. Raise ValueError on invalid or incomplete data."""
    # Check file structure and formats before reading values for cross-file checks.
    for name in NAMES:
        schema = json.loads((ROOT / "schemas" / f"{name}.schema.json").read_text())
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        errors = list(validator.iter_errors(data[name]))
        if errors:
            raise ValueError(f"{name}: {errors[0].message}")
    github, repos, meta, milestones = (data[name] for name in NAMES)
    rows = repos["repositories"]
    monthly = github["monthly"]
    totals = github["totals"]
    start, end, collected = map(timestamp, (meta["window_start"], meta["window_end_exclusive"], meta["collected_at"]))
    year = github["year"]
    year_end = datetime(year + 1, 1, 1, tzinfo=timezone.utc)
    require(start == datetime(year, 1, 1, tzinfo=timezone.utc) and start < end <= year_end, "Invalid archive window")
    require(end == min(collected, year_end) and meta["complete_year"] == (collected >= year_end), "Invalid cutoff metadata")
    if require_complete_year:
        require(meta["complete_year"], "Final archive requires a complete-year snapshot; refresh after the UTC cutoff")
    expected = [f"{year}-{m:02}" for m in range(1, 13)
                if datetime(year, m, 1, tzinfo=timezone.utc) < end]
    require([row["month"] for row in monthly] == expected, "Month coverage must match cutoff")
    require(len({r["name"] for r in rows}) == len(rows) == totals["repositories"], "Repository count mismatch")
    for metric in ("commits", "pull_requests", "releases"):
        require(sum(m[metric] for m in monthly) == totals[metric], f"{metric} monthly mismatch")
    # Repository counts can overlap; the summary deduplicates commit SHAs.
    require(sum(r["commits"] for r in rows) >= totals["commits"], "Commit deduplication mismatch")
    require(sum(r["pull_requests"] for r in rows) == totals["pull_requests"], "PR count mismatch")
    require(sum(len(r["releases"]) for r in rows) == totals["releases"], "Release count mismatch")
    langs = Counter()
    for row in rows:
        require(row["url"] == "https://github.com/" + row["name"], "Repository URL mismatch")
        langs.update(row["languages"])
        for release in row["releases"]:
            require(start <= timestamp(release["published_at"]) < end, "Release outside window")
            require(release["url"].startswith(row["url"] + "/releases/"), "Release URL mismatch")
    require(dict(langs) == github["language_bytes"], "Language byte mismatch")
    dates = [m["date"] for m in milestones["milestones"]]
    require(dates == sorted(dates) and all(d.startswith(f"{year}-") for d in dates), "Milestones must be ordered and within year")


def main():
    """Read the snapshot directory, validate all files, and exit nonzero on failure."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data/2026")
    parser.add_argument("--require-complete-year", action="store_true",
                        help="Reject a partial-year snapshot for the final archive")
    args = parser.parse_args()
    try:
        snapshot = {name: json.loads((args.data / f"{name}.json").read_text()) for name in NAMES}
        validate_snapshot(snapshot, require_complete_year=args.require_complete_year)
        validate_capsule(json.loads((args.data / "time_capsule.json").read_text()))
    except (ValueError, OSError) as error:
        parser.exit(1, f"Data validation failed: {error}\n")
    print("Archive data validated")


if __name__ == "__main__":
    main()
