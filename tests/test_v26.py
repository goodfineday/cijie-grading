"""v1.23 回归测试：G5 60% 覆盖、G6/G7 试点、CGF-1.5 影子分与模拟验证产物。"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from cijie.core_content import CORE_BY_WORD, CORE_ENTRIES
from cijie.scoring import analyze
from cijie.scoring_v15 import cgf15_from_result, legacy_linear_map

ROOT = Path(__file__).resolve().parent.parent


class V123Test(unittest.TestCase):
    def test_core_content_total_and_bands(self) -> None:
        self.assertEqual(len(CORE_ENTRIES), 11387)
        for g in ("G5", "G6", "G7"):
            n = sum(1 for e in CORE_ENTRIES if e["grade_band"] == g)
            self.assertGreater(n, 0)
        self.assertIn("considerably", CORE_BY_WORD)
        self.assertIn("delicious", CORE_BY_WORD)

    def test_shadow_model_range_and_order(self) -> None:
        easy = analyze("cat", ipa="kæt", zipf=6.0, pos="n", concreteness=4.8, opacity=1.0)
        hard = analyze("epistemology", ipa="ɪˌpɪstɪˈmɒlədʒi", zipf=2.0, pos="n", concreteness=1.2, opacity=0.8)
        s1 = cgf15_from_result(easy)
        s2 = cgf15_from_result(hard)
        self.assertGreaterEqual(s1["cji_v15"], 0.0)
        self.assertLessEqual(s1["cji_v15"], 100.0)
        self.assertLess(s1["cji_v15"], s2["cji_v15"])
        self.assertEqual(s1["version"], "CGF-1.5-shadow")
        self.assertEqual(legacy_linear_map(60.0, -0.8931, 1.0155), 60.0)

    def test_v123_reports_exist_and_are_honest(self) -> None:
        shadow = json.loads((ROOT / "reports/v1.18/cgf15_shadow.json").read_text(encoding="utf-8"))
        self.assertEqual(shadow["n_words"], 15753)
        self.assertIn("caveats", shadow)
        sim = json.loads((ROOT / "reports/v1.18/ai_human_sim_v123.json").read_text(encoding="utf-8"))
        self.assertTrue(sim["teacher_blind"]["synthetic"])
        self.assertTrue(sim["retest_4week"]["synthetic"])
        self.assertTrue(sim["twopl_and_dif"]["synthetic"])
        corpus = json.loads((ROOT / "reports/v1.18/own_corpus_zipf_report.json").read_text(encoding="utf-8"))
        self.assertGreater(corpus["total_tokens"], 10000)
        self.assertIn("caveats", corpus)


if __name__ == "__main__":
    unittest.main()




