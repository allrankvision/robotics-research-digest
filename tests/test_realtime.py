"""Timing-specific review coverage and reader links, entirely offline."""
import json
from pathlib import Path
import tempfile
import unittest

from scripts.realtime import TOPIC, SYSTEM_CATEGORIES, systems_query
from scripts.review_pending import required_signals
from scripts.screen_world_models import (ROOT, CATEGORIES, WINDOWS, collect, control_query,
                                          signals, validate_screening)


class RealTimeTests(unittest.TestCase):
    def test_timing_requires_application(self):
        for title in (
            "Micro-ROS 2 control latency under load",
            "Age of Information for robotic feedback",
            "Maximum reaction time and data age for cause–effect chains",
            "Data refreshing in ROS 2",
            "Cross-layer priority scheduling for communication in ROS 2",
            "Inference latency for vision-based manipulation",
            "Learning fault-tolerant control of legged robots",
            "Asynchronous visuomotor policies on a robot",
        ):
            with self.subTest(title=title):
                self.assertIn(TOPIC, signals(title))
        for title in ("Age of information in stock feeds", "A low latency video codec",
                      "Robot assembly in the factory", "Real-time graphics on a phone"):
            self.assertNotIn(TOPIC, signals(title))
        self.assertIn("motor", signals("Whole-body robot control with jitter"))
        self.assertIn(TOPIC, signals("Whole-body robot control with jitter"))
        self.assertIn('all:"age of information"', control_query())
        for cat in SYSTEM_CATEGORIES:
            self.assertIn("cat:" + cat, systems_query())

    def test_extra_feed_pair_and_shared_decision(self):
        key = "arxiv:2612.01788"
        def feed(query, hit=False):
            section = """<entry><id>https://arxiv.org/abs/2612.01788v1</id>
            <title>Remote robotic applications</title>
            <summary>We use age of information for multi-robot coordination</summary>
            <published>2026-12-01T00:00:00Z</published></entry>""" if hit else ""
            return (f"<feed><title>{query}</title><totalResults>{int(hit)}</totalResults>"
                    f"<startIndex>0</startIndex>{section}</feed>")

        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for category in CATEGORIES:
                for window in WINDOWS:
                    (folder / f"{category}-{window}-000.xml").write_text(
                        feed(f"cat:cs.{category}", category == "RO" and window == "rolling"))
            day = "2026-12-19"
            self.assertEqual(len(collect(folder, day)["scans"]), 10)
            (folder / "systems-rolling-000.xml").write_text(feed(systems_query(), True))
            with self.assertRaisesRegex(ValueError, "systems-daily"):
                collect(folder, day)
            (folder / "systems-daily-000.xml").write_text(feed(systems_query()))
            ledger = collect(folder, day)
            self.assertEqual(len(ledger["scans"]), 12)
            self.assertEqual(required_signals(ledger), {key})
            record = dict(date=day, candidates=[dict(work_id=key, channels=["arxiv"])])
            with self.assertRaisesRegex(ValueError, key):
                validate_screening(record, ledger)
            record["candidates"][0]["channels"].append("arxiv-real-time-control")
            validate_screening(record, ledger)

    def test_public_reading_set(self):
        topic = json.loads((ROOT / "topics.json").read_text())[TOPIC]
        self.assertEqual(topic["zh"], "实时机器人与控制系统")
        ids = {paper["id"] for folder in ("editions", "guides")
               for path in (ROOT / folder).glob("*.json")
               for paper in json.loads(path.read_text())["items"] if TOPIC in paper.get("topics", [])}
        self.assertTrue({"arxiv:2612.17132", "arxiv:2612.25287", "arxiv:2612.24688"} <= ids)
