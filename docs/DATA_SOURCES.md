# Data sources and limitations

The archive is reproducible from the GitHub REST API and a small manually curated milestone file. It contains no commit messages, email addresses, credentials, or private repository data.

## Coverage

- The year window is January 1, 2026 (UTC) through the recorded exclusive cutoff, never later than January 1, 2027 (UTC). An initial snapshot during the year is not the final annual total.
- The collector discovers public non-fork repositories owned by `bertcafecito` and checks the five public Cafecito Software repositories explicitly listed in `config/archive.json`. It skips repositories with no push in the window's year, and includes those with qualifying activity, releases or creation dates. It does not discover contributions to arbitrary external repositories or private work.
- Commits: GitHub's commits endpoint, filtered by linked author login, default branch and UTC committer date; unique commit SHAs across included repositories. Per-repository counts may overlap. This is not the contributions graph.
- Pull requests: opened by the profile in included repositories during the window, regardless of state, using the pulls endpoint.
- Releases: all non-draft published releases (including prereleases) in included repositories, not necessarily authored by the profile.
- Languages: GitHub's language endpoint reports current repository bytes, not code written in 2026.
- Milestones: repository creation dates verified against GitHub repository metadata; the foundation release date is the local New York publication date. These do not imply launch dates or personal achievements.
- API visibility, renamed/deleted repositories, rewritten branches, unlinked email addresses or later GitHub changes can affect future results. No private or forked data is used.

## Refresh

Install dependencies with `python -m pip install -r requirements.txt` in a virtual environment.

```sh
python scripts/collect_github.py
python scripts/validate_data.py
```

The public API works without authentication subject to rate limits. For larger collections, set a read-only `GITHUB_TOKEN` in the environment (never commit it). A failed request aborts collection before validated files are written. See metadata for the exact cutoff and collection time.

Alternatively, run **Collect Archive Data** manually under Actions on main. It produces a validated JSON artifact with no write access. Download that artifact, review changes and copy the JSON files to a separate branch, then open a pull request. This avoids bypassing protections and avoids the GitHub Actions token restriction on triggering subsequent PR checks. The site never calls GitHub at runtime.

After the UTC year closes (January 1, 2027 at 00:00 UTC), refresh the snapshot once more to capture the remainder of 2026. For the final submission, run `python scripts/validate_data.py --require-complete-year` after copying the reviewed candidate files into the repository. A partial snapshot is still valid for development, but this explicit check rejects it for the final archive. Keep a meaningful milestone's source URL and verified date when editing the manually curated dataset.

## Time capsule

The separate `data/2026/time_capsule.json` editorial dataset is validated by `schemas/time_capsule.schema.json`. It contains only Bert-approved content; the GitHub collector never writes it. The time capsule combines it with existing sourced milestones at build time, including static JSON and Markdown downloads. See [time capsule content and privacy](TIME_CAPSULE.md).
