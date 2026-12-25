"""v1.24 回归测试：G5 80% 覆盖、G6/G7 各 300 条、模拟真人研究 v2 与自有语料门槛。"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from cijie.core_content import CORE_BY_WORD, CORE_ENTRIES

ROOT = Path(__file__).resolve().parent.parent


class V124Test(unittest.TestCase):
    def test_core_content_total_and_bands(self) -> None:
        self.assertEqual(len(CORE_ENTRIES), 11387)
        counts = {}
        for e in CORE_ENTRIES:
            counts[e["grade_band"]] = counts.get(e["grade_band"], 0) + 1
        self.assertEqual(counts["G5"], 2496)
        self.assertEqual(counts["G6"], 2682)
        self.assertEqual(counts["G7"], 2222)
        self.assertIn("gondola", CORE_BY_WORD)
        self.assertIn("correspondence", CORE_BY_WORD)

    def test_study_v2_is_synthetic_and_complete(self) -> None:
        data = json.loads((ROOT / "reports/v1.18/ai_human_study_v124.json").read_text(encoding="utf-8"))
        self.assertTrue(data["teacher_blind_6dim"]["synthetic"])
        self.assertEqual(data["teacher_blind_6dim"]["n_items"], 300)
        self.assertEqual(set(data["teacher_blind_6dim"]["dimensions"]),
                         {"semantic", "collocation", "grammar", "grade_fit", "neutrality", "ip_safety"})
        self.assertTrue(data["retest_class_4week"]["synthetic"])
        self.assertEqual(data["retest_class_4week"]["n_students"], 45)
        self.assertEqual(data["retest_class_4week"]["n_words"], 200)

    def test_own_corpus_gate_blocks_external_replacement(self) -> None:
        gate = json.loads((ROOT / "reports/v1.18/own_corpus_gate.json").read_text(encoding="utf-8"))
        self.assertFalse(gate["passed"])
        self.assertFalse(gate["can_replace_external_frequency"])
        self.assertIn("外部", gate["decision"])


if __name__ == "__main__":
    unittest.main()



