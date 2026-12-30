"""v1.52 回归测试：G6 全部补齐、G7 高频缺口补 112 条、核心 15,753 条、G1–G6 覆盖 100%。"""

from __future__ import annotations

import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

from cijie import __version__
from cijie.core_content import CORE_BY_WORD, CORE_ENTRIES


class TestV52(unittest.TestCase):
    def test_version(self):
        self.assertRegex(__version__, r"^\d+\.\d+\.\d+$")

    def test_core_content_15753(self):
        self.assertEqual(len(CORE_ENTRIES), 15753)
        self.assertEqual(len(CORE_BY_WORD), 15753)
        words = {e["word"] for e in CORE_ENTRIES}
        for w in ("baseless", "hothouse", "gouache", "gannet", "conciliation", "unhygienic"):
            self.assertIn(w, words)
        grades = {}
        for e in CORE_ENTRIES:
            grades[e["grade_band"]] = grades.get(e["grade_band"], 0) + 1
        self.assertEqual(grades["G6"], 3788)
        self.assertEqual(grades["G7"], 5487)
        with (ROOT / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline="") as fh:
            lex = {r["word"].strip().lower(): r for r in csv.DictReader(fh, delimiter="\t")}
        self.assertEqual({w.lower() for w in words} - set(lex), set())

    def test_quality_and_topn_v151(self):
        q = json.loads((ROOT / "reports" / "v1.18" / "content_quality_v154.json").read_text(encoding="utf-8"))
        self.assertEqual(q["version"], "1.54.0")
        self.assertEqual(q["coverage_by_band"]["G6"]["core"], 3788)
        self.assertEqual(q["coverage_by_band"]["G6"]["coverage"], 1.0)
        self.assertEqual(q["coverage_by_band"]["G7"]["core"], 5487)
        self.assertEqual(q["coverage_by_band"]["G7"]["coverage"], 1.0)
        self.assertEqual(q["core_examples_unique"], 15753)
        self.assertEqual(q["core_duplicate_examples"], 0)
        self.assertEqual(q["exact_duplicate_examples_all"], 0)
        self.assertEqual(q["core_grade_mismatch_n"], 0)
        for n in ("1750", "2000", "2250", "2500"):
            self.assertEqual(q["topn_coverage"][n]["G6"]["coverage"], 1.0)
            self.assertEqual(q["topn_coverage"][n]["G7"]["coverage"], 1.0)
        self.assertEqual(q["topn_coverage"]["3000"]["G6"]["coverage"], 1.0)
        self.assertEqual(q["topn_coverage"]["3000"]["G7"]["coverage"], 1.0)
        self.assertLess(q["ngram8_repeated_instance_ratio"], 0.005)

    def test_alignment_and_health_v151(self):
        rep = json.loads((ROOT / "reports" / "v1.18" / "curriculum_alignment_v154.json").read_text(encoding="utf-8"))
        self.assertTrue(rep["ok"])
        self.assertEqual(rep["presets"]["cet6_core"]["selected"], 6000)
        self.assertEqual(rep["presets"]["junior_core"]["grade_counts"]["G5"], 110)
        self.assertEqual(rep["presets"]["senior_core"]["grade_counts"]["G6"], 320)
        self.assertEqual(rep["presets"]["cet6_core"]["grade_counts"]["G7"], 591)
        self.assertEqual(rep["probes"]["sets"]["primary"]["relevant_preset_coverage"], 1.0)
        self.assertEqual(rep["probes"]["sets"]["junior"]["relevant_preset_coverage"], 0.6209)
        self.assertEqual(rep["probes"]["sets"]["senior"]["relevant_preset_coverage"], 0.8396)
        self.assertEqual(rep["probes"]["sets"]["senior_advanced"]["relevant_preset_coverage"], 0.6797)
        health = json.loads((ROOT / "reports" / "v1.18" / "project_health_v154.json").read_text(encoding="utf-8"))
        self.assertEqual(health["version"], "1.54.0")
        self.assertEqual(health["core_content"]["n_entries"], 15753)
        self.assertTrue(health["core_content"]["g1_g6_full"])
        self.assertEqual(health["core_content"]["g6_coverage"], 1.0)
        self.assertEqual(health["core_content"]["g7_coverage"], 1.0)
        hf = health["core_content"]["high_frequency_core_coverage_top2750"]
        self.assertEqual(hf["G6"], 1.0)
        self.assertEqual(hf["G7"], 1.0)

    def test_editorial_and_provenance_reports(self):
        ed = json.loads((ROOT / "reports" / "v1.18" / "ai_editorial_review_v133.json").read_text(encoding="utf-8"))
        self.assertEqual(ed["core_checked"], 15753)
        self.assertEqual(ed["core_issues"], 0)
        self.assertFalse(ed["human_review"])
        ext = json.loads((ROOT / "reports" / "v1.18" / "external_validation_v154.json").read_text(encoding="utf-8"))
        self.assertTrue(ext["synthetic"])
        self.assertFalse(ext["human_review"])
        self.assertEqual(ext["version"], "1.54.0")


if __name__ == "__main__":
    unittest.main()
