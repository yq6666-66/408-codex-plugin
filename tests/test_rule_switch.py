"""Offline structural checks: not an actual model/host behavior test."""
import json
import unittest
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "plugins/kaoyan-408/references"
BANK = REF / "rule-switch"

class RuleSwitchTests(unittest.TestCase):
    def setUp(self):
        self.questions = json.loads((BANK / "questions.json").read_text(encoding="utf-8"))
        self.answers = json.loads((BANK / "answers.json").read_text(encoding="utf-8"))

    def test_complete_unique_bank(self):
        self.assertEqual(len(self.questions), 32)
        self.assertEqual(len(self.answers), 32)
        self.assertEqual(len({q["id"] for q in self.questions}), 32)
        self.assertEqual({q["id"] for q in self.questions}, {a["id"] for a in self.answers})
        self.assertEqual(Counter(q["scope"] for q in self.questions), {"math-common":12,"math-i":4,"408":16})
        self.assertEqual(Counter(q["subject"] for q in self.questions), {"math":16,"ds":4,"co":4,"os":4,"cn":4})

    def test_separated_prompts_and_answers(self):
        texts = []
        for item in self.questions:
            self.assertEqual(set(item), {"id","scope","subject","topic","a","b","transfer"})
            for mode in ("a","b","transfer"):
                self.assertIsInstance(item[mode], str)
                self.assertTrue(item[mode].strip())
                texts.append(item[mode])
        self.assertEqual(len(texts),len(set(texts)))
        for item in self.answers:
            self.assertEqual(set(item), {"id","fixed","changed","source","a","b","transfer"})
            self.assertTrue(item["fixed"])
            self.assertTrue(item["changed"])
            self.assertTrue(item["source"]["url"].startswith("https://"))
            for mode in ("a","b","transfer"):
                self.assertEqual(set(item[mode]), {"method","condition","explanation"})
                self.assertTrue(all(item[mode].values()))

    def test_mode_contract_and_old_route(self):
        mode = (REF / "modes/rule-switch.md").read_text(encoding="utf-8")
        skill = (REF.parent / "skills/kaoyan-variant-lab/SKILL.md").read_text(encoding="utf-8")
        route = (REF / "capability-routing-contract.md").read_text(encoding="utf-8")
        for phrase in ("第一题答后只确认收到","两题均独立作答","冻结模考","即时迁移不等于掌握","数学二不纳入 math-i"):
            self.assertIn(phrase,mode)
        self.assertIn("普通 A/B 流程保持",skill)
        self.assertIn("首次淘汰差异",skill)
        self.assertIn("普通单道出题仍由学科教练",route)

if __name__ == "__main__":
    unittest.main()
