"""Verify capsule page, printable memories, and downloaded files share one public source."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = Path(os.getenv("SITE_OUTPUT", "public"))
DATA = ROOT / "data/2026"
DOWNLOAD = "downloads/cafecito-2026-time-capsule"


class CapsuleSiteTests(unittest.TestCase):
    def setUp(self):
        """Read the committed data and the corresponding generated outputs."""
        self.editorial = json.loads((DATA / "time_capsule.json").read_text())
        self.milestones = json.loads((DATA / "milestones.json").read_text())["milestones"]
        self.html = (PUBLIC / "2026/time-capsule/index.html").read_text()
        self.export = json.loads((PUBLIC / f"{DOWNLOAD}.json").read_text())
        self.markdown = (PUBLIC / f"{DOWNLOAD}.md").read_text()

    def test_memory_exports_match_sources(self):
        """Preserve all published dates, categories, text and public provenance without duplication."""
        expected = [
            {"date": item["date"], "title": item["title"], "body": item["description"],
             "category": item["category"], "source": item["url"]}
            for item in self.milestones
        ]
        expected.extend(
            {"date": item["date"], "title": item["title"], "body": item["body"],
             "category": item["category"], "source": "Bert-approved personal memory"}
            for item in self.editorial["memories"] if item["approved"]
        )
        self.assertEqual(self.export["year"], 2026)
        self.assertEqual(self.export["memories"], sorted(expected, key=lambda item: item["date"]))
        self.assertEqual(self.html.count("data-memory"), len(expected))
        for item in expected:
            self.assertIn(escape(item["title"]), self.html)
            self.assertIn(item["title"], self.markdown)
            self.assertIn(item["body"], self.markdown)
            self.assertIn(item["source"], self.markdown)

    def test_editorial_exports_match_public_entries(self):
        """Only approved editorial entries are included in both exports."""
        for section in self.export["sections"]:
            entries = [{"title": item["title"], "body": item["body"]}
                       for item in self.editorial[section["id"]] if item["approved"]]
            self.assertEqual(section["entries"], entries)
            for item in entries:
                self.assertIn(item["title"], self.markdown)
                self.assertIn(item["body"], self.markdown)
        letter = self.editorial["letter"]
        expected = {"title": letter["title"], "body": letter["body"]} if letter and letter["approved"] else None
        self.assertEqual(self.export["letter"], expected)
        if expected:
            self.assertIn(expected["body"], self.markdown)
        else:
            self.assertIn("Letter not yet published", self.html)

    def test_static_controls_and_print_content_exist(self):
        """Native letter, complete print view and static downloads are available without scripts."""
        self.assertIn("<rewind-memory-explorer>", self.html)
        self.assertIn("capsule-envelope", self.html)
        self.assertIn("capsule-print", self.html)
        self.assertEqual(self.html.count(" download>"), 2)
        self.assertIn(f"{DOWNLOAD}.json", self.html)
        self.assertIn(f"{DOWNLOAD}.md", self.html)
        self.assertIn("/js/rewind.", self.html)
        self.assertEqual(self.html.count("print-memory"), len(self.export["memories"]))


class CapsuleEditorialBuildTests(unittest.TestCase):
    def test_approved_and_unapproved_content_in_isolated_build(self):
        """Exercise populated Hugo templates with synthetic data, never real unpublished drafts."""
        with tempfile.TemporaryDirectory() as directory:
            site = Path(directory)
            for name in ("content", "data", "themes"):
                shutil.copytree(ROOT / name, site / name)
            shutil.copy2(ROOT / "hugo.toml", site / "hugo.toml")
            data_path = site / "data/2026/time_capsule.json"
            approved = {"title": "Synthetic approved title", "body": "Synthetic approved text.\n\nSecond paragraph.", "approved": True}
            unapproved = {"title": "Synthetic draft title", "body": "Synthetic draft marker.", "approved": False}
            data = {"year": 2026,
                    "memories": [{**approved, "date": "2026-05-02", "category": "personal"},
                                 {**unapproved, "date": "2026-05-03", "category": "personal"}],
                    "reflections": [approved, unapproved], "favorites": [approved], "outlook": [approved],
                    "letter": approved}
            data_path.write_text(json.dumps(data))
            # The production validation rejects unapproved entries before Hugo runs.
            # Rendering also checks approval, so a direct local Hugo build is defensive.
            subprocess.run(["hugo", "--source", str(site), "--gc", "--minify", "--panicOnWarning"],
                           check=True, capture_output=True, text=True)
            output = site / "public"
            html = (output / "2026/time-capsule/index.html").read_text()
            exported = json.loads((output / f"{DOWNLOAD}.json").read_text())
            markdown = (output / f"{DOWNLOAD}.md").read_text()
            self.assertEqual(exported["letter"]["body"], approved["body"])
            self.assertIn("Open the letter", html)
            self.assertEqual(sum(item["source"] == "Bert-approved personal memory"
                                 for item in exported["memories"]), 1)
            self.assertTrue(all(len(section["entries"]) == 1 for section in exported["sections"]))
            # Separate paragraph elements survive HTML minification in both screen and print views.
            self.assertIn("<p class=capsule-body>Synthetic approved text.</p>"
                          "<p class=capsule-body>Second paragraph.</p>", html)
            self.assertIn(approved["body"], markdown)
            self.assertEqual(exported["letter"]["body"], approved["body"])
            for text in (html, json.dumps(exported), markdown):
                self.assertNotIn(unapproved["body"], text)
