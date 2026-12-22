"""v1.11 回归验收：质量修复、专八对齐检查集与低置信度控制。"""

from __future__ import annotations

import csv
import sys
import unittest
from pathlib import Path

import context  # noqa: F401

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from validate_advanced import evaluate  # noqa: E402


def load_lexicon():
    path = ROOT / "data" / "cijie_lexicon.tsv"
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class TestV17(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load_lexicon()
        cls.n = len(cls.rows)
        cls.by_word = {r["word"]: r for r in cls.rows}

    def test_scale_and_pos_coverage(self):
        self.assertGreaterEqual(self.n, 15300)
        pos_cov = sum(1 for r in self.rows if r["pos"].strip()) / self.n
        self.assertGreaterEqual(pos_cov, 0.95)

    def test_low_confidence_is_controlled(self):
        low = [r for r in self.rows if r["confidence"] == "低"]
        self.assertLessEqual(len(low) / self.n, 0.005)
        for r in low:
            self.assertTrue(r["pos"].strip(), r["word"])

    def test_ipa_coverage_and_source_transparency(self):
        ipa_cov = sum(1 for r in self.rows if r["ipa"].strip()) / self.n
        self.assertGreaterEqual(ipa_cov, 0.935)
        allowed = {"cmudict_ipa", "affix_composed_approx", ""}
        self.assertTrue(all(r["ipa_source"] in allowed for r in self.rows))
        for r in self.rows:
            if r["ipa"].strip():
                self.assertTrue(r["ipa_source"])
            else:
                self.assertFalse(r["ipa_source"])
        composed = sum(
            1 for r in self.rows if r["ipa_source"] == "affix_composed_approx"
        )
        self.assertGreaterEqual(composed, 100)
        self.assertLessEqual(composed, 400)

    def test_derived_word_spot_check_fix(self):
        self.assertEqual(self.by_word["accrual"]["pos"], "noun")
        self.assertEqual(self.by_word["antithesis"]["pos"], "noun")
        self.assertEqual(self.by_word["abstractly"]["pos"], "adv")

    def test_advanced_humanities_check_set(self):
        report = evaluate(ROOT / "data" / "cijie_lexicon.tsv")
        adv = report["advanced"]
        self.assertEqual(adv["coverage"], 1.0)
        self.assertGreaterEqual(adv["meets_min_share"], 0.85)
        self.assertGreaterEqual(adv["s5_s6_share"], 0.60)
        self.assertGreaterEqual(adv["mean_cji"], 65.0)

    def test_polysemy_collocation_not_inflated(self):
        report = evaluate(ROOT / "data" / "cijie_lexicon.tsv")
        poly = report["polysemy_collocation"]
        self.assertEqual(poly["coverage"], 1.0)
        self.assertGreaterEqual(poly["meets_max_share"], 0.98)
        self.assertLessEqual(poly["mean_cji"], 40.0)


if __name__ == "__main__":
    unittest.main()