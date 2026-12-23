"""v1.28 回归测试：MIT FrequencyWords 干净词频 profile 与评估。"""

from __future__ import annotations

import csv
import json
import unittest
from pathlib import Path

import cijie

ROOT = Path(__file__).resolve().parent.parent


class V128Test(unittest.TestCase):
    def test_version(self) -> None:
        self.assertEqual(cijie.__version__, "1.28.0")
        self.assertEqual(cijie.__algorithm_version__, "CGF-1.4")

    def test_mit_profile_files(self) -> None:
        rows = list(csv.DictReader((ROOT / "data" / "cijie_lexicon_mit.tsv").open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
        self.assertEqual(len(rows), 15753)
        self.assertEqual(len(rows[0]), 56)
        zmap = list(csv.DictReader((ROOT / "data" / "external" / "frequencywords_en_zipf.tsv").open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
        self.assertEqual(len(zmap), 15753)

    def test_mit_profile_report(self) -> None:
        r = json.loads((ROOT / "reports/v1.18/mit_frequency_profile_v128.json").read_text(encoding="utf-8"))
        self.assertFalse(r["uses_wordfreq"])
        self.assertEqual(r["verdict"], "candidate_ready_not_default")
        self.assertGreaterEqual(r["vocabulary"]["coverage_ratio"], 0.99)
        self.assertGreaterEqual(r["consistency_vs_default"]["cji_spearman"], 0.97)
        self.assertGreater(r["external_aoa"]["mit_profile_spearman"], r["external_aoa"]["default_spearman"])
        self.assertGreater(r["external_aoa"]["mit_profile_spearman"], 0.5)
        self.assertEqual(r["core_content_under_mit"]["retag_coverage_by_band"]["G1"], 1.0)


if __name__ == "__main__":
    unittest.main()