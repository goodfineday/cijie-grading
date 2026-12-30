"""v1.50 回归测试：G7 再扩充 400 条、学段预设候选池扩展到 G3–G7、探针覆盖提升。"""

from __future__ import annotations

import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

from cijie import __version__
from cijie.core_content import CORE_BY_WORD, CORE_ENTRIES
from cijie.grade_alignment import select_school_preset
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES


class TestV50(unittest.TestCase):
    def test_version(self):
        self.assertRegex(__version__, r"^\d+\.\d+\.\d+$")

    def test_core_content_15753(self):
        self.assertEqual(len(CORE_ENTRIES), 15753)
        self.assertEqual(len(CORE_BY_WORD), 15753)
        words = {e["word"] for e in CORE_ENTRIES}
        for w in ("compassionate", "questionnaire", "seismograph", "elucidate", "microphone", "breakwater"):
            self.assertIn(w, words)
        grades = {}
        for e in CORE_ENTRIES:
            grades[e["grade_band"]] = grades.get(e["grade_band"], 0) + 1
        self.assertEqual(grades["G6"], 3788)
        self.assertEqual(grades["G7"], 5487)
        with (ROOT / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline="") as fh:
            lex = {r["word"].strip().lower(): r for r in csv.DictReader(fh, delimiter="\t")}
        self.assertEqual({w.lower() for w in words} - set(lex), set())

    def test_examples_unique(self):
        core_examples = [e["example_original"] for e in CORE_ENTRIES]
        self.assertEqual(len(set(core_examples)), len(core_examples))
        combined = (
            core_examples
            + [e["example_original"] for e in SENSE_ENTRIES]
            + [e["example_original"] for e in PHRASE_ENTRIES]
        )
        self.assertEqual(len(set(combined)), len(combined))

    def test_quality_report_v151(self):
        q = json.loads((ROOT / "reports" / "v1.18" / "content_quality_v154.json").read_text(encoding="utf-8"))
        self.assertEqual(q["version"], "1.54.0")
        self.assertEqual(q["core_entries"], 15753)
        self.assertEqual(q["core_examples_unique"], 15753)
        self.assertEqual(q["core_duplicate_examples"], 0)
        self.assertEqual(q["exact_duplicate_examples_all"], 0)
        self.assertEqual(q["core_grade_mismatch_n"], 0)
        self.assertEqual(q["coverage_by_band"]["G7"]["core"], 5487)
        self.assertEqual(q["coverage_by_band"]["G7"]["coverage"], 1.0)
        self.assertLess(q["ngram8_repeated_instance_ratio"], 0.005)

    def test_school_preset_pool_expanded(self):
        with (ROOT / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        junior = select_school_preset(rows, "junior_core")
        senior = select_school_preset(rows, "senior_core")
        cet6 = select_school_preset(rows, "cet6_core")
        self.assertIn("especially", {r["word"] for r in junior})
        self.assertIn("especially", {r["word"] for r in senior})
        self.assertIn("experience", {r["word"] for r in senior})
        self.assertIn("environment", {r["word"] for r in senior})
        self.assertGreater(sum(1 for r in senior if r["grade_band"] == "G6"), 0)
        self.assertGreater(sum(1 for r in cet6 if r["grade_band"] == "G7"), 0)
        self.assertGreater(sum(1 for r in cet6 if r["grade_band"] == "G6"), 0)

    def test_alignment_and_health_v151(self):
        rep = json.loads((ROOT / "reports" / "v1.18" / "curriculum_alignment_v154.json").read_text(encoding="utf-8"))
        self.assertTrue(rep["ok"])
        self.assertEqual(rep["presets"]["cet6_core"]["selected"], 6000)
        self.assertEqual(rep["presets"]["junior_core"]["grade_counts"]["G5"], 110)
        self.assertEqual(rep["presets"]["senior_core"]["grade_counts"]["G6"], 320)
        self.assertEqual(rep["presets"]["cet6_core"]["grade_counts"]["G7"], 591)
        self.assertEqual(rep["probes"]["sets"]["junior"]["relevant_preset_coverage"], 0.6209)
        self.assertEqual(rep["probes"]["sets"]["senior"]["relevant_preset_coverage"], 0.8396)
        self.assertEqual(rep["probes"]["sets"]["senior_advanced"]["relevant_preset_coverage"], 0.6797)
        health = json.loads((ROOT / "reports" / "v1.18" / "project_health_v154.json").read_text(encoding="utf-8"))
        self.assertEqual(health["version"], "1.54.0")
        self.assertEqual(health["core_content"]["n_entries"], 15753)
        self.assertEqual(health["core_content"]["g7_coverage"], 1.0)
        self.assertEqual(health["curriculum_alignment"]["probe_coverage"]["senior"], 0.8396)
        self.assertEqual(health["curriculum_alignment"]["probe_coverage"]["senior_advanced"], 0.6797)


if __name__ == "__main__":
    unittest.main()
