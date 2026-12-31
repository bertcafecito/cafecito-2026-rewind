"""Ensure the subject expert only receives reviewed technical facts."""
import unittest
from scripts.barista.build_knowledge import build_knowledge, read_json


class BaristaKnowledgeTests(unittest.TestCase):
    def test_public_sources_without_personal_editorial(self):
        """Exclude full personal stories and preserve only explicit fact topics."""
        knowledge = build_knowledge()
        records = knowledge["documents"]
        self.assertEqual(len(records), len({record["id"] for record in records}))
        self.assertTrue(all(record["url"].startswith("https://bertcafecito.github.io/") for record in records))
        self.assertTrue(all(record["topic"] in {"activity", "languages", "projects", "milestones",
                                              "lessons", "goals", "archive"} for record in records))
        editorial = read_json("time_capsule.json")
        bodies = "\n".join(record["text"] for record in records)
        for section in ("reflections", "outlook", "memories", "favorites"):
            for entry in editorial[section]:
                self.assertNotIn(entry["body"], bodies)
        if editorial["letter"]:
            self.assertNotIn(editorial["letter"]["body"], bodies)
        self.assertIn(read_json("metadata.json")["window_end_exclusive"], knowledge["scope"])
        self.assertNotIn("LEGOLAND", bodies)
        self.assertNotIn("my partner", bodies.lower())
