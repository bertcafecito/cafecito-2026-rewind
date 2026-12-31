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
        self.snapshot = {name: json.loads((ROOT / "data/2026" / f"{name}.json").read_text())
                         for name in NAMES}

    def test_committed_snapshot(self):
        validate_snapshot(self.snapshot)

    def test_reject_inconsistent_totals(self):
        self.snapshot["github"]["totals"]["commits"] += 1
        with self.assertRaisesRegex(ValueError, "monthly mismatch"):
            validate_snapshot(self.snapshot)

    def test_reject_extra_fields_and_invalid_dates(self):
        bad = copy.deepcopy(self.snapshot)
        bad["repositories"]["repositories"][0]["private_email"] = "not allowed"
        with self.assertRaises(ValueError):
            validate_snapshot(bad)
        bad = copy.deepcopy(self.snapshot)
        bad["milestones"]["milestones"][0]["date"] = "2026-02-31"
        with self.assertRaises(ValueError):
            validate_snapshot(bad)

    def test_reject_false_complete_year(self):
        self.snapshot["metadata"]["complete_year"] = not self.snapshot["metadata"]["complete_year"]
        with self.assertRaisesRegex(ValueError, "Invalid cutoff metadata"):
            validate_snapshot(self.snapshot)
