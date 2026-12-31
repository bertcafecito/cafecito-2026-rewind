"""Verify the generated Gemini evidence contains only approved source material."""
import unittest
from scripts.barista.build_knowledge import build_knowledge, read_json


class BaristaKnowledgeTests(unittest.TestCase):
    def test_public_sources_and_approved_editorial(self):
        """Each document uses a unique source ID and approved editorial contents."""
        knowledge = build_knowledge()
        records = knowledge["documents"]
        self.assertEqual(len(records), len({record["id"] for record in records}))
        self.assertTrue(all(record["url"].startswith("https://") for record in records))
        editorial = read_json("time_capsule.json")
        bodies = {record["text"] for record in records}
        for section in ("reflections", "outlook", "memories", "favorites"):
            for entry in editorial[section]:
                self.assertEqual(entry["body"] in bodies, entry.get("approved") is True)
        if editorial["letter"]:
            self.assertEqual(editorial["letter"]["body"] in bodies, editorial["letter"].get("approved") is True)
        self.assertIn(read_json("metadata.json")["window_end_exclusive"], knowledge["scope"])
