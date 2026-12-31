"""Validate the committed dataset and reject inconsistent snapshots."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_data import NAMES, validate_snapshot


class ValidationTests(unittest.TestCase):
    def setUp(self):
        """Load a fresh snapshot for each test so changes cannot leak between cases."""
        self.snapshot = {name: json.loads((ROOT / "data/2026" / f"{name}.json").read_text())
                         for name in NAMES}

    def test_committed_snapshot(self):
        """Verify the actual committed data meets every schema and cross-file invariant."""
        validate_snapshot(self.snapshot)

    def test_reject_inconsistent_totals(self):
        """Verify a changed annual commit count cannot contradict the monthly sum."""
        self.snapshot["github"]["totals"]["commits"] += 1
        with self.assertRaisesRegex(ValueError, "monthly mismatch"):
            validate_snapshot(self.snapshot)

    def test_reject_extra_fields_and_invalid_dates(self):
        """Verify schemas reject unexpected fields and impossible calendar dates."""
        bad = copy.deepcopy(self.snapshot)
        bad["repositories"]["repositories"][0]["private_email"] = "not allowed"
        with self.assertRaises(ValueError):
            validate_snapshot(bad)
        bad = copy.deepcopy(self.snapshot)
        bad["milestones"]["milestones"][0]["date"] = "2026-02-31"
        with self.assertRaises(ValueError):
            validate_snapshot(bad)

    def test_reject_false_complete_year(self):
        """Verify coverage metadata cannot misrepresent whether the annual window is complete."""
        self.snapshot["metadata"]["complete_year"] = not self.snapshot["metadata"]["complete_year"]
        with self.assertRaisesRegex(ValueError, "Invalid cutoff metadata"):
            validate_snapshot(self.snapshot)

    def test_final_archive_requires_full_utc_year(self):
        """Partial snapshots remain valid for development but not final publication."""
        github = self.snapshot["github"]
        github["totals"] = {"commits": 0, "pull_requests": 0, "releases": 0, "repositories": 0}
        github["language_bytes"] = {}
        github["monthly"] = [{"month": f"2026-{month:02}", "commits": 0, "pull_requests": 0, "releases": 0}
                             for month in range(1, 13)]
        self.snapshot["repositories"]["repositories"] = []
        metadata = self.snapshot["metadata"]
        metadata.update({"collected_at": "2026-12-31T12:00:00Z",
                         "window_end_exclusive": "2026-12-31T12:00:00Z",
                         "complete_year": False})
        # Synthetic zero-count data keeps this independent of the eventual year-end refresh.
        validate_snapshot(self.snapshot)
        with self.assertRaisesRegex(ValueError, "complete-year snapshot"):
            validate_snapshot(self.snapshot, require_complete_year=True)
        metadata.update({"collected_at": "2027-01-01T00:00:00Z",
                         "window_end_exclusive": "2027-01-01T00:00:00Z",
                         "complete_year": True})
        validate_snapshot(self.snapshot, require_complete_year=True)
