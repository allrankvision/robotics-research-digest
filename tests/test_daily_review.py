import json
import tempfile
import unittest
from pathlib import Path

from scripts.daily_review import ROOT, canonical, read, reconcile, title_key, validate_review
from scripts.screen_world_models import validate_screening
from scripts.track_labs import matching_labs, registry


class DailyReviewTests(unittest.TestCase):
    def setUp(self):
        self.day = "2026-12-17"
        self.edition, self.record, self.ledger = [
            read(ROOT / folder / (self.day + ".json")) for folder in ("editions", "discovery", "screening")
        ]
        self.pool = {c["id"]: c for c in self.record["candidates"] if "rating" in c}

    def test_replay(self):
        validate_screening(self.record, self.ledger)
        validate_review(self.record, self.edition)
        self.assertEqual(len(self.pool), 23)
        self.assertEqual(self.pool["arxiv:2612.16041"]["decision"], "selected")
        self.assertEqual(self.pool["arxiv:2612.24939"]["decision"], "lower_priority")
        apexio = [c for c in self.record["candidates"] if c["work_id"] == "arxiv:2612.13810"]
        self.assertEqual([c["decision"] for c in apexio], ["already_covered"])
        self.assertEqual(len(self.edition["items"]), 20)
        self.assertEqual(sum(len(c["origins"]) == 2 for c in self.pool.values()), 4)

    def test_missing_decision(self):
        self.record["candidates"].remove(self.pool["arxiv:2612.23083"])
        with self.assertRaisesRegex(ValueError, "shortlisted"):
            validate_review(self.record, self.edition)

    def test_wrong_score(self):
        self.pool["arxiv:2612.23083"]["rating"]["total"] += 1
        with self.assertRaisesRegex(ValueError, "weighted"):
            validate_review(self.record, self.edition)

    def test_cutoff(self):
        self.pool["arxiv:2612.23083"]["rating"].update(evidence=5, contribution=5, relevance=5, total=100)
        with self.assertRaisesRegex(ValueError, "top 20"):
            validate_review(self.record, self.edition)

    def test_work_identity(self):
        self.assertEqual(canonical("https://arxiv.org/html/2612.24933v2#S4"), "arxiv:2612.24933")
        self.assertEqual(title_key("A longer title for testing"), title_key("A Longer Title — for testing"))
        self.assertFalse(title_key("4.2.0"))
        self.pool["arxiv:2612.23083"]["work_id"] = "arxiv:2612.24864v1"
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            validate_review(self.record, self.edition)

    def test_supplement_counts_only_on_later_days(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "editions").mkdir()
            (root / "guides").mkdir()
            item = {"id": "arxiv:2612.14377", "title": {"en": "A sample supplement paper"}}
            guide = {"items": [item], "supplement_to": "2026-12-18"}
            (root / "guides/supplement.json").write_text(json.dumps(guide))
            for day in ("2026-12-18", "2026-12-19"):
                (root / f"editions/{day}.json").write_text(json.dumps({"items": [item]}))
                prior = reconcile(day, {"current": root})[item["id"]]["previous"]
                self.assertEqual(prior, None if day == "2026-12-18" else "supplement")

    def test_unacknowledged_repeat(self):
        previous = reconcile(self.day, {"current": ROOT})
        key = "release:horizonrobotics:hwm-0-robotwin"
        previous[key]["previous"] = "2026-12-11"
        del self.pool["arxiv:2612.24933"]["previous_issue"]
        with self.assertRaisesRegex(ValueError, "previous coverage"):
            validate_review(self.record, self.edition, previous)

    def test_lab_gaps(self):
        self.record["review"]["labs"].pop("mit")
        with self.assertRaisesRegex(ValueError, "lab coverage"):
            validate_review(self.record, self.edition)
        self.assertEqual(matching_labs([{"en": "MIT", "zh": "清华大学"}], registry()), ["mit", "tsinghua"])
        self.assertFalse(matching_labs([{"en": "Summit Research"}], registry()))

    def test_lost_world_model(self):
        missing = next(iter(self.ledger["review"]))
        self.record["candidates"] = [c for c in self.record["candidates"] if c["work_id"] != missing]
        with self.assertRaisesRegex(ValueError, "Missing decision"):
            validate_screening(self.record, self.ledger)
