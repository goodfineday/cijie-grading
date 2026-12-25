"""v1.47 回归测试：内容深度扩充（核心 12,057、义项 1,071、短语 1,294）、学段缺口台账与内部原创性自检。"""

from __future__ import annotations

import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

from cijie import __version__
from cijie.core_content import CORE_BY_WORD, CORE_ENTRIES
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES


class TestV48(unittest.TestCase):
    def test_version(self):
        self.assertEqual(__version__, "1.48.0")

    def test_core_content_12507(self):
        self.assertEqual(len(CORE_ENTRIES), 12507)
        self.assertEqual(len(CORE_BY_WORD), 12507)
        words = {e["word"] for e in CORE_ENTRIES}
        for w in ("discreetly", "detestable", "disperse", "applaud"):
            self.assertIn(w, words)
        # 全部核心词必须存在于主词库
        with (ROOT / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline="") as fh:
            lex = {r["word"].strip().lower() for r in csv.DictReader(fh, delimiter="\t")}
        self.assertFalse({w.lower() for w in words} - lex)

    def test_senses_phrases_2365(self):
        self.assertEqual(len(SENSE_ENTRIES), 1071)
        self.assertEqual(len(PHRASE_ENTRIES), 1294)
        self.assertEqual(len(SENSE_ENTRIES) + len(PHRASE_ENTRIES), 2365)
        self.assertEqual(len({e["sense_id"] for e in SENSE_ENTRIES}), 1071)
        self.assertEqual(len({e["phrase"] for e in PHRASE_ENTRIES}), 1294)
        senses = {e["sense_id"]: e for e in SENSE_ENTRIES}
        self.assertIn("account.v147.", "".join(senses))
        phrases = {e["phrase"] for e in PHRASE_ENTRIES}
        for p in ("above all", "make up", "look after", "take part in"):
            self.assertIn(p, phrases)

    def test_quality_report(self):
        q = json.loads((ROOT / "reports" / "v1.18" / "content_quality_v148.json").read_text(encoding="utf-8"))
        self.assertEqual(q["version"], "1.48.0")
        self.assertEqual(q["core_grade_mismatch_n"], 0)
        self.assertEqual(q["duplicate_sense_ids"], [])
        self.assertEqual(q["duplicate_phrase_texts"], [])
        self.assertLess(q["ngram8_repeated_instance_ratio"], 0.01)
        self.assertEqual(q["coverage_by_band"]["G6"]["core"], 3145)
        self.assertEqual(q["coverage_by_band"]["G7"]["core"], 2879)
        self.assertGreaterEqual(q["topn_coverage"]["2000"]["G6"]["coverage"], 0.98)
        self.assertGreaterEqual(q["topn_coverage"]["2000"]["G7"]["coverage"], 0.99)

    def test_health_and_editorial(self):
        health = json.loads((ROOT / "reports" / "v1.18" / "project_health_v148.json").read_text(encoding="utf-8"))
        self.assertEqual(health["core_content"]["n_entries"], 12507)
        self.assertEqual(health["core_content"]["g6_coverage"], 0.8314)
        self.assertEqual(health["core_content"]["g7_coverage"], 0.5247)
        self.assertEqual(health["senses_phrases"]["n_entries"], 2365)
        ed = json.loads((ROOT / "reports" / "v1.18" / "ai_editorial_review_v133.json").read_text(encoding="utf-8"))
        self.assertEqual(ed["core_checked"], 12507)
        self.assertEqual(ed["core_issues"], 0)
        self.assertEqual(ed["senses_phrases_checked"], 2365)
        self.assertEqual(ed["senses_phrases_issues"], 0)
        self.assertFalse(ed["human_review"])


if __name__ == "__main__":
    unittest.main()
