import csv
import unittest
from pathlib import Path

import context  # noqa: F401

from cijie.autolabel import auto_annotate, guess_pos
from cijie.lexicon_review import review_priority

ROOT = Path(__file__).resolve().parents[1]


class TestV16(unittest.TestCase):
    def test_curated_core_pos_fixes_suffix_false_positives(self):
        expected = {
            "bed": "noun",
            "garden": "noun",
            "family": "noun",
            "red": "adj",
            "big": "adj",
            "get": "verb",
            "remember": "verb",
            "seven": "num",
            "together": "adv",
        }
        for word, pos in expected.items():
            self.assertEqual(guess_pos(word), pos, word)

    def test_curated_pos_does_not_change_register_abstention(self):
        ann = auto_annotate("garden", zipf=5.0)
        self.assertEqual(ann.pos, "noun")
        self.assertEqual(ann.register, "everyday")

    def test_review_priority_puts_weak_high_frequency_boundary_words_first(self):
        risky = {
            "word": "particular",
            "zipf": "5.0",
            "cji": "56.2",
            "confidence": "低",
            "evidence_ratio": "0.50",
            "pos": "",
            "register": "",
        }
        safe = {
            "word": "cat",
            "zipf": "4.8",
            "cji": "25.0",
            "confidence": "中",
            "evidence_ratio": "0.90",
            "pos": "noun",
            "register": "everyday",
        }
        self.assertGreater(review_priority(risky)["review_priority"], review_priority(safe)["review_priority"])
        self.assertIn("置信度低", review_priority(risky)["reasons"])

    def test_lexicon_has_full_curated_pos_coverage(self):
        path = ROOT / "data" / "cijie_lexicon.tsv"
        with path.open(encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        self.assertGreaterEqual(len(rows), 15000)
        pos_covered = sum(1 for r in rows if r["pos"].strip()) / len(rows)
        self.assertGreaterEqual(pos_covered, 0.85)
        statuses = {r["review_status"] for r in rows}
        self.assertTrue(statuses <= {"auto_assisted_unreviewed", "curated_overrides_unreviewed"})
        self.assertEqual(sum(r["review_status"] == "curated_overrides_unreviewed" for r in rows), 312)

    def test_review_queue_artifact(self):
        path = ROOT / "reports" / "lexicon_v1" / "review_queue.tsv"
        with path.open(encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        self.assertEqual(len(rows), 800)
        self.assertEqual(rows[0]["review_rank"], "1")


if __name__ == "__main__":
    unittest.main()

