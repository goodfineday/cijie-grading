"""v1.29 回归测试：自有公版词频 profile、分布审计与资料样例。"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

import cijie

ROOT = Path(__file__).resolve().parent.parent


class V129Test(unittest.TestCase):
    def test_version(self) -> None:
        self.assertEqual(cijie.__version__, "1.46.0")
        self.assertEqual(cijie.__algorithm_version__, "CGF-1.4")

    def test_own_pd_frequency_files(self) -> None:
        self.assertTrue((ROOT / "data" / "own_corpus" / "own_pd_zipf_v129.tsv").exists())
        self.assertTrue((ROOT / "data" / "own_corpus" / "own_pd_sources_v129.tsv").exists())
        self.assertTrue((ROOT / "data" / "cijie_lexicon_pd.tsv").exists())
        # 默认词库保持 15,753 词不变
        lines = (ROOT / "data" / "cijie_lexicon.tsv").read_text(encoding="utf-8-sig").splitlines()
        self.assertEqual(len(lines) - 1, 15753)

    def test_own_pd_frequency_report(self) -> None:
        r = json.loads((ROOT / "reports/v1.18/own_pd_frequency_v129.json").read_text(encoding="utf-8"))
        self.assertFalse(r["uses_wordfreq"])
        self.assertFalse(r["uses_third_party_frequency_table"])
        self.assertGreaterEqual(r["corpus"]["total_tokens"], 1_000_000)
        self.assertGreaterEqual(r["corpus"]["n_types"], 30_000)
        self.assertGreaterEqual(r["lexicon_coverage"]["ratio"], 0.80)
        self.assertGreaterEqual(r["sources"]["n_pd_files"], 500)

    def test_own_pd_profile_report(self) -> None:
        r = json.loads((ROOT / "reports/v1.18/own_pd_profile_v129.json").read_text(encoding="utf-8"))
        self.assertFalse(r["uses_wordfreq"])
        self.assertEqual(r["verdict"], "not_adopted")
        self.assertGreaterEqual(r["vocabulary"]["coverage_ratio"], 0.90)
        self.assertGreaterEqual(r["consistency_vs_default"]["cji_spearman"], 0.85)
        self.assertGreater(r["external_aoa"]["pd_profile_spearman"], 0.40)
        self.assertLess(r["external_aoa"]["delta"], 0)

    def test_distribution_audit_and_samples(self) -> None:
        a = json.loads((ROOT / "reports/v1.18/lexicon_distribution_audit_v129.json").read_text(encoding="utf-8"))
        self.assertEqual(a["n_words"], 15753)
        self.assertEqual(a["core_content"]["n_entries"], 8313)  # v1.29 历史审计（v1.30 新增 2 条 G2 内容，见 test_v33）
        for band in ("g2", "g6"):
            d = ROOT / "reports/v1.18" / f"materials_sample_v129_{band}"
            self.assertTrue((d / "word_cards.md").exists())
            self.assertTrue((d / "worksheet.md").exists())
            manifest = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
            self.assertTrue(manifest)


if __name__ == "__main__":
    unittest.main()


