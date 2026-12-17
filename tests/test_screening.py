import json
import tempfile
import unittest
from pathlib import Path

from scripts.screen_world_models import ROOT, control_query, read_feed, signals, validate_screening


class ScreeningTests(unittest.TestCase):
    def test_independent_control_signals(self):
        for text, signal, term in [
            ("General-purpose humanoid autonomy", "humanoid", "humanoid"),
            ("An embodied agent harness for tool use", "harness", "agent harness"),
            ("Whole‑body control with motor experts", "motor", "motor experts"),
            ("World-model planning for robots", "world-control", "world-model"),
        ]:
            with self.subTest(text=text):
                self.assertEqual(signals(text), [signal])
                self.assertIn(f'all:"{term}"', control_query())
        self.assertFalse(signals("A test harness for financial planning with world models"))

    def test_bodyharness_replay_requires_decision(self):
        text = ("BodyHarness: An Efficient Path Toward General-Purpose Humanoid Autonomy. "
                "A two-level framework uses motor experts for whole-body tasks and "
                "a world model for planning.")
        key = "arxiv:2612.16041"
        ledger = json.loads((ROOT / "screening/2026-12-17.json").read_text())
        self.assertEqual(set(signals(text)), {"humanoid", "harness", "motor", "world-control"})
        self.assertEqual(sorted(signals(text)), ledger["review"][key]["signals"])
        self.assertIn(key, ledger["scans"]["RO-rolling"]["flagged"])
        record = json.loads((ROOT / "discovery/2026-12-17.json").read_text())
        validate_screening(record, ledger)
        record["candidates"] = [c for c in record["candidates"] if c["work_id"] != key]
        with self.assertRaisesRegex(ValueError, key):
            validate_screening(record, ledger)

    def setUp(self):
        self.record, self.ledger = [
            json.loads((ROOT / name / "2026-12-13.json").read_text(encoding="utf-8"))
            for name in ("discovery", "screening")
        ]
        self.key = "arxiv:2612.13701"

    def test_replay(self):
        self.assertIn(self.key, self.ledger["scans"]["CV-rolling"]["flagged"])
        self.assertIn("twin", signals(self.ledger["review"][self.key]["title"]))
        self.assertIn("multi", signals("A multi‑agent video world model"))
        self.assertIn("state", signals("Persistent 3D memory"))
        self.assertFalse(signals("A study of twins"))
        validate_screening(self.record, self.ledger)

    def test_missing_decision_even_if_absent_from_edition(self):
        self.record["candidates"] = [
            c for c in self.record["candidates"] if c["work_id"] != self.key
        ]
        with self.assertRaisesRegex(ValueError, self.key):
            validate_screening(self.record, self.ledger)

    def test_reader_cannot_mask_missing_cv_channel(self):
        next(c for c in self.record["candidates"] if c["work_id"] == self.key)["channels"] = ["reader"]
        with self.assertRaisesRegex(ValueError, self.key):
            validate_screening(self.record, self.ledger)

    def test_lost_review_row(self):
        del self.ledger["review"][self.key]
        with self.assertRaisesRegex(ValueError, "flagged"):
            validate_screening(self.record, self.ledger)

    def test_full_abstract_pagination_and_beijing_time(self):
        with tempfile.TemporaryDirectory() as directory:
            page = Path(directory) / "CV-rolling-000.xml"
            xml = """<feed xmlns="http://www.w3.org/2005/Atom">
              <title>cat:cs.CV</title><totalResults>1</totalResults><startIndex>0</startIndex>
              <entry><id>https://arxiv.org/abs/2612.13701v2</id><title>Other</title>
              <summary>""" + "word " * 120 + """shared object state</summary>
              <published>2026-12-08T18:59:59Z</published></entry></feed>"""
            page.write_text(xml)
            self.assertEqual(read_feed([page], "CV")[self.key], ("Other", "2026-12-09", ["state"]))
            page.write_text(xml.replace("1</totalResults>", "2</totalResults>"))
            with self.assertRaisesRegex(ValueError, "Expected 2"):
                read_feed([page], "CV")
