"""v1.60 回归测试：G7 全量原创核心内容、来源台账、SDK 完整内容与审计报告。"""

from __future__ import annotations

import csv
import json
import re
import unittest
from collections import Counter
from pathlib import Path

from cijie import __version__, sdk
from cijie.core_content import CORE_BY_WORD, CORE_ENTRIES
from cijie.core_content_v160 import CORE_V160_ENTRIES

ROOT = Path(__file__).resolve().parents[1]


def _tsv(rel: str):
    with (ROOT / rel).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class TestV160CoreCoverage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = _tsv("data/cijie_lexicon.tsv")
        cls.prov = _tsv("data/cijie_core_provenance.tsv")

    def test_version(self):
        self.assertRegex(__version__, r"^\d+\.\d+\.\d+$")

    def test_full_core_coverage_all_bands(self):
        self.assertEqual(len(self.rows), 15753)
        self.assertEqual(len(CORE_ENTRIES), 15753)
        self.assertEqual(len(CORE_BY_WORD), 15753)
        words = {r["word"] for r in self.rows}
        self.assertEqual(words - set(CORE_BY_WORD), set())
        self.assertEqual(set(CORE_BY_WORD) - words, set())
        counts = Counter(r["grade_band"] for r in self.rows)
        covered = Counter(CORE_BY_WORD[r["word"]]["grade_band"] for r in self.rows)
        self.assertEqual(dict(counts), dict(covered))
        self.assertEqual(counts["G7"], 5487)
        self.assertEqual(counts["G6"], 3788)

    def test_new_g7_entries_quality(self):
        self.assertEqual(len(CORE_V160_ENTRIES), 1846)
        self.assertEqual(len({e["word"] for e in CORE_V160_ENTRIES}), 1846)
        seen = set()
        for e in CORE_V160_ENTRIES:
            self.assertEqual(e["grade_band"], "G7", e["word"])
            self.assertNotIn(e["word"], seen, e["word"])
            seen.add(e["word"])
            self.assertTrue(e["meaning_zh"].strip(), e["word"])
            self.assertRegex(e["meaning_zh"], r"[\u4e00-\u9fff]", e["word"])
            self.assertNotRegex(e["meaning_zh"], r"[A-Za-z]", e["word"])
            self.assertIn(e["word"].lower(), e["example_original"].lower(), e["word"])
            self.assertTrue(5 <= len(e["example_original"].split()) <= 12, e["word"])

    def test_examples_unique_across_whole_core(self):
        examples = Counter(e["example_original"].strip().lower() for e in CORE_ENTRIES)
        self.assertEqual([k for k, v in examples.items() if v > 1], [])
        for e in CORE_ENTRIES:
            self.assertIn(e["word"].lower(), e["example_original"].lower(), e["word"])
            self.assertRegex(e["meaning_zh"], r"[\u4e00-\u9fff]", e["word"])

    def test_provenance_complete_and_honest(self):
        self.assertEqual(len(self.prov), 15753)
        self.assertEqual({r["word"] for r in self.prov}, {r["word"] for r in self.rows})
        self.assertTrue(all(r["ai_assisted"] == "true" for r in self.prov))
        self.assertTrue(all(r["human_review"] == "false" for r in self.prov))
        self.assertTrue(all(r["license"] == "CiJie-Original-Content-1.0" for r in self.prov))
        new_rows = [r for r in self.prov if r["word"] in {e["word"] for e in CORE_V160_ENTRIES}]
        self.assertEqual(len(new_rows), 1846)
        self.assertTrue(all(r["batch_version"] == "1.60" for r in new_rows))
        self.assertTrue(all(r["source_module"].startswith("core_content_v160_g7") for r in new_rows))


class TestV160SDKAndAudit(unittest.TestCase):
    def test_sdk_returns_full_content_for_new_g7_words(self):
        for word in ("aardvark", "abbreviate", "zoologist", "wheelchair"):
            rec = sdk.lookup_word(word, include_content=True)
            self.assertIsNotNone(rec, word)
            self.assertEqual(rec["content_status"], "available", word)
            self.assertNotIn("missing_content", rec, word)
            self.assertTrue(rec["meaning_zh"], word)
            self.assertTrue(rec["example_original"], word)

    def test_audit_report_passed(self):
        q = json.loads((ROOT / "reports" / "v1.18" / "quality_audit_v160.json").read_text(encoding="utf-8"))
        self.assertTrue(q["passed"])
        self.assertEqual(q["version"], "1.60.0")
        self.assertEqual(q["core"]["entries"], 15753)
        self.assertEqual(q["core"]["missing"], 0)
        self.assertEqual(set(q["core"]["coverage_by_band"].values()), {1.0})
        self.assertEqual(q["core"]["duplicate_examples"], [])
        rv = json.loads((ROOT / "reports" / "v1.18" / "ai_simulated_review_v160.json").read_text(encoding="utf-8"))
        self.assertTrue(rv["synthetic"])
        self.assertFalse(rv["human_review"])
        self.assertEqual(rv["sample_size"], 384)
        self.assertEqual(rv["failed"], 0)


if __name__ == "__main__":
    unittest.main()
