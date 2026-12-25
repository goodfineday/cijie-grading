"""v1.28 回归测试：MIT FrequencyWords 干净词频 profile 评估记录与撤回决策。"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

import cijie

ROOT = Path(__file__).resolve().parent.parent


class V128Test(unittest.TestCase):
    def test_version(self) -> None:
        self.assertEqual(cijie.__version__, "1.46.0")
        self.assertEqual(cijie.__algorithm_version__, "CGF-1.4")

    def test_mit_profile_data_withdrawn(self) -> None:
        # 不引入新增第三方数据许可风险：MIT 派生数据不得留在仓库工作树中。
        self.assertFalse((ROOT / "data" / "cijie_lexicon_mit.tsv").exists())
        self.assertFalse((ROOT / "data" / "external" / "frequencywords_en_zipf.tsv").exists())
        self.assertTrue((ROOT / "data" / "cijie_lexicon.tsv").exists())

    def test_mit_profile_report(self) -> None:
        r = json.loads((ROOT / "reports/v1.18/mit_frequency_profile_v128.json").read_text(encoding="utf-8"))
        self.assertFalse(r["uses_wordfreq"])
        self.assertEqual(r["verdict"], "not_adopted_license_concern_withdrawn")
        self.assertGreaterEqual(r["vocabulary"]["coverage_ratio"], 0.99)
        self.assertGreaterEqual(r["consistency_vs_default"]["cji_spearman"], 0.97)
        self.assertGreater(r["external_aoa"]["mit_profile_spearman"], r["external_aoa"]["default_spearman"])
        self.assertGreater(r["external_aoa"]["mit_profile_spearman"], 0.5)
        self.assertEqual(r["core_content_under_mit"]["retag_coverage_by_band"]["G1"], 1.0)

    def test_decision_record(self) -> None:
        p = ROOT / "docs" / "DECISION_v1.28.1_MIT_PROFILE_NOT_ADOPTED.md"
        self.assertTrue(p.exists())
        text = p.read_text(encoding="utf-8")
        self.assertIn("不采用", text)


if __name__ == "__main__":
    unittest.main()


