"""Exercise the capsule's explicit publication contract with synthetic fixtures."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_capsule import validate_capsule


class CapsuleValidationTests(unittest.TestCase):
    def setUp(self):
        """Create an independent copy of the current public data for each test."""
        self.capsule = json.loads((ROOT / "data/2026/time_capsule.json").read_text())
        self.entry = {"title": "Synthetic test title", "body": "Synthetic test text.", "approved": True}

    def test_committed_capsule(self):
        """The committed publication-only contract must be valid."""
        validate_capsule(self.capsule)

    def test_approved_editorial_entries(self):
        """Approved plain-text entries and a valid dated memory satisfy the schema."""
        self.capsule["letter"] = self.entry
        self.capsule["reflections"] = [self.entry]
        self.capsule["favorites"] = [self.entry]
        self.capsule["outlook"] = [self.entry]
        self.capsule["memories"] = [{**self.entry, "date": "2026-04-01", "category": "personal"}]
        validate_capsule(self.capsule)

    def test_unapproved_entries_rejected(self):
        """Every editorial section rejects entries without explicit approval."""
        for section in ("memories", "reflections", "favorites", "outlook", "letter"):
            with self.subTest(section=section):
                draft = {**self.entry, "approved": False}
                if section == "memories":
                    draft.update(date="2026-04-01", category="personal")
                self.capsule[section] = draft if section == "letter" else [draft]
                with self.assertRaises(ValueError):
                    validate_capsule(self.capsule)
                self.capsule[section] = None if section == "letter" else []

    def test_invalid_dates_and_categories_rejected(self):
        """A memory must use a real calendar date in 2026 and a known category."""
        for date, category in (("2026-02-30", "personal"), ("2027-01-01", "personal"),
                               ("2026-02-01", "unknown")):
            with self.subTest(date=date, category=category):
                self.capsule["memories"] = [{**self.entry, "date": date, "category": category}]
                with self.assertRaises(ValueError):
                    validate_capsule(self.capsule)

    def test_extra_fields_and_blank_text_rejected(self):
        """Do not accept additional fields, missing approval or whitespace-only content."""
        for entry in ({**self.entry, "draft": "test"}, {**self.entry, "body": "  "},
                      {"title": "Test", "body": "Test"}):
            with self.subTest(entry=entry):
                self.capsule["letter"] = entry
                with self.assertRaises(ValueError):
                    validate_capsule(self.capsule)
