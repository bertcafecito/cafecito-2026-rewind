"""Collect a bounded, public-only GitHub snapshot (no messages, emails or tokens)."""
import argparse
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from archive_time import ROOT, iso, timestamp
from github_client import API, GitHub
from validate_data import validate_snapshot

def fetch_repository_activity(client, repo, user, start, cutoff):
    """Collect one repository's activity within the UTC archive window.

    Return a tuple of commit SHA-to-date mappings, authored pull request dates,
    and published release records. The start date is inclusive and the cutoff
    is exclusive. Releases include all publishers in the selected repository."""
    name = repo["full_name"]

    def within(date):
        """Return whether a nonempty timestamp falls inside the archive window."""
        return bool(date) and start <= timestamp(date) < cutoff

    path = f"/repos/{name}"
    # Request the default branch and linked author, then verify both the date and
    # login locally so the snapshot does not count unlinked or out-of-window commits.
    commits = {}
    for commit in client.pages(path + "/commits", author=user, sha=repo["default_branch"],
                               since=iso(start), until=iso(cutoff)):
        date = commit["commit"]["committer"]["date"]
        if within(date) and (commit.get("author") or {}).get("login", "").lower() == user.lower():
            commits[commit["sha"]] = date
    prs = []
    for pr in client.pages(path + "/pulls", state="all", sort="created", direction="desc"):
        date = pr["created_at"]
        # Pull requests arrive newest first, so older pages cannot contain
        # activity in the archive window once we reach a pre-year creation date.
        if timestamp(date) < start:
            break
        if within(date) and (pr.get("user") or {}).get("login", "").lower() == user.lower():
            prs.append(date)
    releases = []
    for release in client.pages(path + "/releases"):
        date = release.get("published_at")
        if not release.get("draft") and within(date):
            releases.append({"tag": release["tag_name"], "published_at": date,
                             "url": release["html_url"], "prerelease": release["prerelease"]})
    return commits, prs, releases


def collect(client, config, now):
    """Build a candidate snapshot for the configured GitHub profile and year.

    Discover public, non-fork repositories, collect activity from each eligible
    repository, deduplicate commit SHAs, and aggregate totals by month.
    Return GitHub totals, repository details, and coverage metadata without
    writing to disk. The caller is responsible for validation and persistence."""
    user, year = config["username"], config["year"]
    start = datetime(year, 1, 1, tzinfo=timezone.utc)
    end = datetime(year + 1, 1, 1, tzinfo=timezone.utc)
    # A collection before year-end is partial; a later refresh must never
    # include activity from the following year.
    cutoff = min(now, end)
    if cutoff <= start:
        raise ValueError("Archive year has not started")
    def within(date):
        """Return whether a nonempty timestamp falls inside the archive window."""
        return bool(date) and start <= timestamp(date) < cutoff

    # Include elapsed months even when their counts are zero; future months
    # are omitted so a partial snapshot does not imply a full year's coverage.
    months = {f"{year}-{month:02}": {"commits": 0, "pull_requests": 0, "releases": 0}
              for month in range(1, 13) if datetime(year, month, 1, tzinfo=timezone.utc) < cutoff}
    repos = {r["full_name"]: r for r in client.pages(f"/users/{user}/repos", type="owner")}
    for name in config["additional_repositories"]:
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", name):
            raise ValueError("Invalid repository name")
        repos[name] = client.get(f"/repos/{name}")
    included, seen_commits = [], set()
    languages = Counter()
    for name, repo in sorted(repos.items()):
        # Do not query activity or persist any metadata for private or forked repositories.
        if repo.get("private") is not False or repo.get("visibility") != "public" or repo.get("fork"):
            continue
        if not repo.get("pushed_at") or timestamp(repo["pushed_at"]) < start:
            continue
        path = f"/repos/{name}"
        commits, prs, releases = fetch_repository_activity(client, repo, user, start, cutoff)
        if not (commits or prs or releases or within(repo["created_at"])):
            continue
        repo_languages = client.get(path + "/languages")
        languages.update(repo_languages)
        # A commit can appear in multiple repositories. Count each SHA once in
        # the annual/monthly totals but preserve each repository's own count.
        for sha, date in commits.items():
            if sha not in seen_commits:
                months[date[:7]]["commits"] += 1
                seen_commits.add(sha)
        for date in prs:
            months[date[:7]]["pull_requests"] += 1
        for release in releases:
            months[release["published_at"][:7]]["releases"] += 1
        included.append({"name": name, "url": repo["html_url"], "created_at": repo["created_at"],
                         "default_branch": repo["default_branch"], "commits": len(commits),
                         "pull_requests": len(prs), "releases": sorted(releases, key=lambda r: r["published_at"]),
                         "languages": dict(sorted(repo_languages.items()))})
    totals = {metric: sum(m[metric] for m in months.values()) for metric in ("commits", "pull_requests", "releases")}
    totals["repositories"] = len(included)
    github = {"year": year, "username": user, "totals": totals,
              "monthly": [{"month": month, **counts} for month, counts in months.items()],
              "language_bytes": dict(sorted(languages.items()))}
    metadata = {"year": year, "source": API, "collected_at": iso(now), "window_start": iso(start),
                "window_end_exclusive": iso(cutoff), "complete_year": now >= end,
                "scope": "Public non-fork repositories owned by the profile and explicitly configured organization repositories; default-branch linked-author commits, authored PRs, and all published releases in scope. Language bytes are a current snapshot, not yearly activity."}
    return {"github": github, "repositories": {"year": year, "repositories": included}, "metadata": metadata}


def main():
    """Run the collection command and save only a validated snapshot.

    Read the archive configuration, use an optional environment token, and
    combine collected records with existing curated milestones for validation.
    Return zero on success and one if collection or validation fails."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "data/2026")
    args = parser.parse_args()
    config = json.loads((ROOT / "config/archive.json").read_text())
    try:
        data = collect(GitHub(os.getenv("GITHUB_TOKEN")), config, datetime.now(timezone.utc).replace(microsecond=0))
        # Validate the complete candidate, including existing curated milestones, before writing.
        data["milestones"] = json.loads((ROOT / "data/2026/milestones.json").read_text())
        validate_snapshot(data)
        args.output.mkdir(parents=True, exist_ok=True)
        for name in ("github", "repositories", "metadata"):
            path = args.output / f"{name}.json"
            # Write to a sibling temporary file and replace it atomically,
            # preventing readers from seeing an incomplete JSON file.
            temp = path.with_suffix(".tmp")
            temp.write_text(json.dumps(data[name], indent=2, sort_keys=True) + "\n")
            temp.replace(path)
        print(json.dumps(data["github"]["totals"], sort_keys=True))
    except (RuntimeError, ValueError, OSError) as error:
        print(f"Collection failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
