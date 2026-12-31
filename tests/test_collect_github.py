"""Collector tests never access the network."""
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from collect_github import collect
from github_client import GitHub

DATE = "2026-02-02T12:00:00Z"


def repository(name, **overrides):
    """Build a realistic repository fixture with optional field overrides."""
    return {"full_name": name, "private": False, "visibility": "public", "fork": False,
            "created_at": DATE, "pushed_at": DATE, "default_branch": "main",
            "html_url": f"https://github.com/{name}", **overrides}


class FakeClient:
    def __init__(self):
        """Initialize the recorded endpoint calls for privacy and scope assertions."""
        self.calls = []

    def pages(self, path, **params):
        """Return deterministic paginated fixtures for known endpoints without network access."""
        self.calls.append(path)
        if path.startswith("/users/"):
            return iter([repository("bertcafecito/a"), repository("bertcafecito/b"),
                         repository("bertcafecito/secret", private=True),
                         repository("bertcafecito/fork", fork=True)])
        if path.endswith("/commits"):
            return iter([
                {"sha": "shared", "author": {"login": "bertcafecito"},
                 "commit": {"committer": {"date": DATE}}},
                {"sha": "future", "author": {"login": "bertcafecito"},
                 "commit": {"committer": {"date": "2026-12-31T23:59:59Z"}}},
                {"sha": "other", "author": {"login": "someone-else"},
                 "commit": {"committer": {"date": DATE}}},
            ])
        if path.endswith("/pulls"):
            return iter([{"created_at": DATE, "user": {"login": "bertcafecito"}},
                         {"created_at": DATE, "user": {"login": "other"}}])
        if path.endswith("/releases"):
            return iter([])
        raise AssertionError(path)

    def get(self, path):
        """Return the language fixture and reject unexpected single-response endpoints."""
        self.calls.append(path)
        if path.endswith("/languages"):
            return {"Python": 123}
        raise AssertionError(path)


class CollectorTests(unittest.TestCase):
    def test_filters_private_forks_and_future_activity_and_deduplicates_commits(self):
        """Verify public scope, author and date filtering, and cross-repository commit deduplication."""
        client = FakeClient()
        snapshot = collect(client, {"username": "bertcafecito", "year": 2026,
                                    "additional_repositories": []},
                           datetime(2026, 3, 1, tzinfo=timezone.utc))
        self.assertEqual(snapshot["github"]["totals"],
                         {"commits": 1, "pull_requests": 2, "releases": 0, "repositories": 2})
        self.assertEqual(snapshot["github"]["language_bytes"], {"Python": 246})
        self.assertEqual([m["month"] for m in snapshot["github"]["monthly"]],
                         ["2026-01", "2026-02"])
        self.assertFalse(snapshot["metadata"]["complete_year"])
        self.assertFalse(any("secret" in p or "fork" in p for p in client.calls))

    def test_year_end_cutoff(self):
        """Verify a post-year collection stops at the start of the following year."""
        snapshot = collect(FakeClient(), {"username": "bertcafecito", "year": 2026,
                                          "additional_repositories": []},
                           datetime(2027, 1, 2, tzinfo=timezone.utc))
        self.assertTrue(snapshot["metadata"]["complete_year"])
        self.assertEqual(snapshot["metadata"]["window_end_exclusive"], "2027-01-01T00:00:00Z")
        self.assertEqual(len(snapshot["github"]["monthly"]), 12)

    def test_pagination_requests_next_page(self):
        """Verify a full first page triggers an additional request for the remaining record."""
        client = GitHub()
        calls = []

        def get(path, **params):
            """Simulate a full first page and a short final page while recording requested page numbers."""
            calls.append(params["page"])
            return list(range(100)) if params["page"] == 1 else [100]

        client.get = get
        self.assertEqual(list(client.pages("/example")), list(range(101)))
        self.assertEqual(calls, [1, 2])


if __name__ == "__main__":
    unittest.main()
