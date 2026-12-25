"""v1.50 回归测试：G6/G7 高频缺口各补 250 条、核心 13,407 条、词频前 2,750 覆盖 100%。"""

from __future__ import annotations

import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

from cijie import __version__
from cijie.core_content import CORE_BY_WORD, CORE_ENTRIES


class TestV51(unittest.TestCase):
    def test_version(self):
        self.assertEqual(__version__, "1.50.0")

    def test_core_content_13407(self):
        self.assertEqual(len(CORE_ENTRIES), 13407)
        self.assertEqual(len(CORE_BY_WORD), 13407)
        words = {e["word"] for e in CORE_ENTRIES}
        for w in ("epilepsy", "tally", "underwood", "hungarian", "dismissing", "reparation"):
            self.assertIn(w, words)
        grades = {}
        for e in CORE_ENTRIES:
            grades[e["grade_band"]] = grades.get(e["grade_band"], 0) + 1
        self.assertEqual(grades["G6"], 3395)
        self.assertEqual(grades["G7"], 3529)
        with (ROOT / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline="") as fh:
            lex = {r["word"].strip().lower(): r for r in csv.DictReader(fh, delimiter="\t")}
        self.assertEqual({w.lower() for w in words} - set(lex), set())

    def test_quality_and_topn_v150(self):
        q = json.loads((ROOT / "reports" / "v1.18" / "content_quality_v150.json").read_text(encoding="utf-8"))
        self.assertEqual(q["version"], "1.50.0")
        self.assertEqual(q["coverage_by_band"]["G6"]["core"], 3395)
        self.assertEqual(q["coverage_by_band"]["G6"]["coverage"], 0.8974)
        self.assertEqual(q["coverage_by_band"]["G7"]["core"], 3529)
        self.assertEqual(q["coverage_by_band"]["G7"]["coverage"], 0.6432)
        self.assertEqual(q["core_examples_unique"], 13407)
        self.assertEqual(q["core_duplicate_examples"], 0)
        self.assertEqual(q["exact_duplicate_examples_all"], 0)
        self.assertEqual(q["core_grade_mismatch_n"], 0)
        for n in ("1750", "2000", "2250", "2500"):
            self.assertEqual(q["topn_coverage"][n]["G6"]["coverage"], 1.0)
            self.assertEqual(q["topn_coverage"][n]["G7"]["coverage"], 1.0)
        self.assertEqual(q["topn_coverage"]["3000"]["G6"]["coverage"], 0.9543)
        self.assertEqual(q["topn_coverage"]["3000"]["G7"]["coverage"], 1.0)
        self.assertLess(q["ngram8_repeated_instance_ratio"], 0.005)

    def test_alignment_and_health_v150(self):
        rep = json.loads((ROOT / "reports" / "v1.18" / "curriculum_alignment_v150.json").read_text(encoding="utf-8"))
        self.assertTrue(rep["ok"])
        self.assertEqual(rep["presets"]["cet6_core"]["selected"], 6000)
        self.assertEqual(rep["presets"]["junior_core"]["grade_counts"]["G5"], 106)
        self.assertEqual(rep["presets"]["senior_core"]["grade_counts"]["G6"], 320)
        self.assertEqual(rep["presets"]["cet6_core"]["grade_counts"]["G7"], 591)
        self.assertEqual(rep["probes"]["sets"]["junior"]["relevant_preset_coverage"], 0.5817)
        self.assertEqual(rep["probes"]["sets"]["senior"]["relevant_preset_coverage"], 0.8113)
        self.assertEqual(rep["probes"]["sets"]["senior_advanced"]["relevant_preset_coverage"], 0.7229)
        health = json.loads((ROOT / "reports" / "v1.18" / "project_health_v150.json").read_text(encoding="utf-8"))
        self.assertEqual(health["version"], "1.50.0")
        self.assertEqual(health["core_content"]["n_entries"], 13407)
        self.assertEqual(health["core_content"]["g6_coverage"], 0.8974)
        self.assertEqual(health["core_content"]["g7_coverage"], 0.6432)
        hf = health["core_content"]["high_frequency_core_coverage_top2750"]
        self.assertEqual(hf["G6"], 1.0)
        self.assertEqual(hf["G7"], 1.0)


if __name__ == "__main__":
    unittest.main()