import json
import unittest

from render_digest import ROOT, card_review_notes


class CardTextTests(unittest.TestCase):
    def setUp(self):
        edition = json.loads((ROOT / "editions/2026-12-18.json").read_text(encoding="utf-8"))
        self.card = next(item for item in edition["items"] if item["id"] == "arxiv:2612.26920")

    def test_complete_bilingual_example(self):
        self.assertEqual(list(card_review_notes(self.card)), [])

    def test_compressed_chinese_fields(self):
        self.card["problem"]["zh"] = "如何让智能体分担纠错工作，同时减少错误介入？"
        self.card["method"]["zh"] = "系统先观察。然后行动。"
        self.card["outcome"]["zh"] = "相较 UniIntervene，成功率提升 4.2 个百分点，人工介入率下降 9.0 个百分点。"
        self.card["caveat"]["zh"] = "步数占比无法衡量操作员实际耗时，也不能证明新任务中的安全性。"
        self.assertEqual(list(card_review_notes(self.card)), [
            "problem.zh looks brief", "method.zh looks brief",
            "outcome.zh looks brief", "caveat.zh looks brief",
        ])

    def test_english_results_and_repetition(self):
        self.card["problem"]["en"] = self.card["summary"]["en"]
        self.card["method"]["en"] = self.card["caveat"]["en"]
        self.card["outcome"]["en"] = (
            "The authors report higher average success across the physical tasks. "
            "The share of training actions performed by an operator also fell."
        )
        self.assertEqual(list(card_review_notes(self.card)), [
            "problem.en repeats summary", "outcome.en has no numeric result",
            "caveat.en repeats method",
        ])
