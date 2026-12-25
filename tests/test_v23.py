"""v1.20 词性误标修复、原创内容扩展与义项短语扩展的回归测试。"""

from __future__ import annotations

import csv
import unittest
from pathlib import Path

from cijie.autolabel import guess_pos
from cijie.core_content import CORE_ENTRIES, core_coverage, core_for_word
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES

ROOT = Path(__file__).resolve().parent.parent


def _lexicon_rows():
    with (ROOT / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class V120Test(unittest.TestCase):
    def test_core_entries_extended_to_1595(self):
        self.assertEqual(len(CORE_ENTRIES), 11387)

    def test_g1_g2_full_core_coverage(self):
        rows = _lexicon_rows()
        stats = core_coverage(rows)
        self.assertEqual(stats["core_in_lexicon"], len(CORE_ENTRIES))
        for band in ("G1", "G2"):
            for row in rows:
                if row["grade_band"] == band:
                    self.assertIsNotNone(core_for_word(row["word"]), row["word"])

    def test_g3_g4_original_coverage_thresholds(self):
        rows = _lexicon_rows()
        for band, minimum in (("G3", 0.40), ("G4", 0.07)):
            subset = [r for r in rows if r["grade_band"] == band]
            covered = sum(1 for r in subset if core_for_word(r["word"]))
            self.assertGreaterEqual(covered / len(subset), minimum, band)

    def test_pos_suffix_fixes(self):
        for word in ("president", "attorney", "valley", "writing", "learning", "content"):
            self.assertEqual(guess_pos(word), "noun", word)
        self.assertEqual(guess_pos("gay"), "adj")
        self.assertEqual(guess_pos("according"), "prep")

    def test_phrase_and_sense_growth(self):
        self.assertGreaterEqual(len(PHRASE_ENTRIES), 80)
        self.assertGreaterEqual(len(SENSE_ENTRIES), 52)
        phrases = [e["phrase"] for e in PHRASE_ENTRIES]
        self.assertEqual(len(phrases), len(set(phrases)))
        sense_ids = [e["sense_id"] for e in SENSE_ENTRIES]
        self.assertEqual(len(sense_ids), len(set(sense_ids)))


if __name__ == "__main__":
    unittest.main()




