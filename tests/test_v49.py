"""v1.48 回归测试：重复例句清零、G6/G7 核心 15,753 条、覆盖率与原创性台账。"""

from __future__ import annotations

import csv
import json
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

from cijie import __version__
from cijie.core_content import CORE_BY_WORD, CORE_ENTRIES
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES


class TestV49(unittest.TestCase):
    def test_version(self):
        self.assertRegex(__version__, r"^\d+\.\d+\.\d+$")

    def test_core_content_15753(self):
        self.assertEqual(len(CORE_ENTRIES), 15753)
        self.assertEqual(len(CORE_BY_WORD), 15753)
        words = {e["word"] for e in CORE_ENTRIES}
        for w in ("anomaly", "certify", "demolish", "dwindle", "ingredient", "biologist", "implication", "ubiquitous"):
            self.assertIn(w, words)
        grades = Counter(e["grade_band"] for e in CORE_ENTRIES)
        self.assertEqual(grades["G6"], 3788)
        self.assertEqual(grades["G7"], 5487)
        with (ROOT / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline="") as fh:
            lex = {r["word"].strip().lower() for r in csv.DictReader(fh, delimiter="\t")}
        self.assertEqual({w.lower() for w in words} - lex, set())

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
        self.assertEqual(q["duplicate_sense_ids"], [])
        self.assertEqual(q["duplicate_phrase_texts"], [])
        self.assertLess(q["ngram8_repeated_instance_ratio"], 0.005)
        self.assertEqual(q["coverage_by_band"]["G6"]["core"], 3788)
        self.assertEqual(q["coverage_by_band"]["G7"]["core"], 5487)
        self.assertGreaterEqual(q["topn_coverage"]["1750"]["G6"]["coverage"], 1.0)
        self.assertGreaterEqual(q["topn_coverage"]["1750"]["G7"]["coverage"], 1.0)
        self.assertGreaterEqual(q["topn_coverage"]["2000"]["G6"]["coverage"], 0.98)
        self.assertGreaterEqual(q["topn_coverage"]["2000"]["G7"]["coverage"], 0.99)

    def test_health_and_editorial_v151(self):
        health = json.loads((ROOT / "reports" / "v1.18" / "project_health_v154.json").read_text(encoding="utf-8"))
        self.assertEqual(health["version"], "1.54.0")
        self.assertEqual(health["core_content"]["n_entries"], 15753)
        self.assertEqual(health["core_content"]["g6_coverage"], 1.0)
        self.assertEqual(health["core_content"]["g7_coverage"], 1.0)
        self.assertEqual(health["senses_phrases"]["n_entries"], 3046)
        ed = json.loads((ROOT / "reports" / "v1.18" / "ai_editorial_review_v133.json").read_text(encoding="utf-8"))
        self.assertEqual(ed["core_checked"], 15753)
        self.assertEqual(ed["core_issues"], 0)
        self.assertEqual(ed["senses_phrases_checked"], 3046)
        self.assertEqual(ed["senses_phrases_issues"], 0)
        self.assertFalse(ed["human_review"])
        self.assertTrue((ROOT / "docs" / "COMPLIANCE_AND_CONTENT_v1.48.md").exists())
        self.assertTrue((ROOT / "docs" / "CONTENT_QUALITY_v1.48.md").exists())
        self.assertTrue((ROOT / "docs" / "PROJECT_HEALTH_v1.48.md").exists())


if __name__ == "__main__":
    unittest.main()
