import json
import tempfile
import unittest
from pathlib import Path

from scripts.daily_review import ROOT, read
from scripts.review_pending import pending_queue, validate_pending
from scripts.screen_world_models import control_query, signals

DAY = "2026-12-18"
WORK = "arxiv:2612.13193"
URL = "https://arxiv.org/html/2612.13193v1#S4.T2"


def row(work=WORK, decision="pending_verification"):
    return dict(id=work, work_id=work, title="Robota-RSI", primary_url=URL,
                channels=["arxiv"], decision=decision)


class PendingReviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.local, self.peer = [Path(temp.name) / s for s in ("local", "peer")]
        for root in (self.local, self.peer):
            (root / "discovery").mkdir(parents=True)
        self.ledger = {"review": {}, "pending_ids": []}
        self.candidate = row(decision="lower_priority")
        self.candidate["verification"] = dict(checked_on=DAY, source=URL,
                                              level="full_text", evidence="168/340")
        self.record = dict(date=DAY, candidates=[self.candidate], review=dict(pending_ids=[WORK]))

    def write(self, root, day, *rows):
        path = root / "discovery" / (day + ".json")
        path.write_text(json.dumps(dict(date=day, candidates=rows)), encoding="utf-8")

    def check(self):
        validate_pending(self.record, self.ledger, [self.local])

    def test_old_work_outside_window_and_peer_alias_are_one_fresh_review(self):
        self.write(self.local, "2026-10-01", row())
        self.write(self.peer, "2026-12-17", dict(row(URL), channels=["reader"]))
        self.write(self.local, "2026-12-19", row("future"))
        queue = pending_queue(DAY, [self.local, self.peer])
        self.assertEqual(list(queue), [WORK])
        self.assertEqual(queue[WORK]["channels"], ["arxiv", "reader"])
        self.assertNotIn("decision", queue[WORK])
        self.record["review"]["pending_ids"].clear()
        with self.assertRaisesRegex(ValueError, WORK):
            self.check()

    def test_peer_snapshot_cannot_disappear_in_a_clean_checkout(self):
        self.ledger["pending_ids"] = [WORK]
        self.record["review"]["pending_ids"].clear()
        with self.assertRaisesRegex(ValueError, WORK):
            self.check()

    def test_new_signal_requires_review_even_without_a_prior_record(self):
        self.assertIn('all:"recursive self-improvement"', control_query())
        self.assertIn("robot-rsi", signals("Recursive self-improvement of an embodied agent"))
        self.assertIn("robot-rsi", signals("Robota-RSI for Robot-Use Agents"))
        self.assertNotIn("robot-rsi", signals("RSI trading signals for finance"))
        self.ledger["review"][WORK] = {"signals": ["robot-rsi"]}
        self.record["review"]["pending_ids"].clear()
        with self.assertRaisesRegex(ValueError, WORK):
            self.check()

    def test_carry_without_check_stale_check_duplicate_and_wrong_source(self):
        self.check()
        for changes in [dict(checked_on="2026-12-17"), dict(source="https://arxiv.org/abs/2612.00001"),
                        dict(evidence=" "), dict(level="unresolved")]:
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError, WORK):
                self.record["candidates"] = [dict(self.candidate, verification={
                    **self.candidate["verification"], **changes})]
                self.check()
        for rows in [[], [row()], [self.candidate, row(URL)]]:
            self.record["candidates"] = rows
            with self.assertRaisesRegex(ValueError, WORK):
                self.check()

    def test_only_checked_resolutions_close_leads(self):
        self.write(self.local, "2026-12-01", row())
        self.write(self.local, "2026-12-17", row(decision="lower_priority"))
        self.assertIn(WORK, pending_queue(DAY, [self.local]))
        self.write(self.local, DAY, self.candidate)
        self.assertIn(WORK, pending_queue(DAY, [self.local]))
        self.assertFalse(pending_queue("2026-12-19", [self.local]))
        self.write(self.peer, DAY, row())
        self.assertIn(WORK, pending_queue("2026-12-19", [self.local, self.peer]))

    def test_pending_requires_blocker_and_promotions_require_primary_results(self):
        self.candidate["decision"] = "pending_verification"
        with self.assertRaisesRegex(ValueError, "blocker"):
            self.check()
        self.candidate["verification"]["blocker"] = "Missing matched trial counts"
        self.check()
        self.candidate["decision"] = "selected"
        self.candidate["verification"]["level"] = "abstract"
        with self.assertRaisesRegex(ValueError, "primary"):
            self.check()

    def test_december_replay_and_next_day(self):
        record, ledger = [read(ROOT / f / (DAY + ".json")) for f in ("discovery", "screening")]
        validate_pending(record, ledger, [ROOT])
        robota = next(c for c in record["candidates"] if c["work_id"] == WORK)
        self.assertEqual(robota["decision"], "selected")
        self.assertIn("robot-rsi", ledger["review"][WORK]["signals"])
        self.assertEqual(robota["verification"]["source"], URL)
        # Replay the queue before the next scan freezes its own mandatory IDs.
        for path in (ROOT / "discovery").glob("????-??-??.json"):
            if path.stem <= DAY:
                (self.local / "discovery" / path.name).write_bytes(path.read_bytes())
        self.assertNotIn(WORK, pending_queue("2026-12-19", [self.local]))
        next_day = ROOT / "discovery" / "2026-12-19.json"
        if next_day.exists():
            self.assertIn(WORK, pending_queue("2026-12-19", [ROOT]))
            recheck = next(c for c in read(next_day)["candidates"] if c["work_id"] == WORK)
            self.assertEqual(recheck["decision"], "already_covered")
            self.assertEqual(recheck["verification"]["checked_on"], "2026-12-19")
            (self.local / "discovery" / next_day.name).write_bytes(next_day.read_bytes())
            self.assertNotIn(WORK, pending_queue("2026-12-20", [self.local]))
        robota.pop("verification")
        with self.assertRaisesRegex(ValueError, WORK):
            validate_pending(record, ledger, [ROOT])
