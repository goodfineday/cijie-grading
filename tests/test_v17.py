"""v1.12 回归验收：全 IPA 覆盖、高阶词性/语域修正、专八对齐检查集与低置信度控制。"""

from __future__ import annotations

import csv
import sys
import unittest
from pathlib import Path

import context  # noqa: F401

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from audit_ipa import audit  # noqa: E402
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
        self.assertEqual(ipa_cov, 1.0)
        allowed = {
            "cmudict_ipa",
            "cmudict_spelling_variant",
            "misaki_lexicon_ipa",
            "cijie_morph_ipa",
            "cijie_rule_ipa",
            "affix_composed_approx",
        }
        self.assertTrue(all(r["ipa_source"] in allowed for r in self.rows))
        for r in self.rows:
            self.assertTrue(r["ipa"].strip(), r["word"])
            self.assertTrue(r["ipa_source"], r["word"])
        misaki = sum(1 for r in self.rows if r["ipa_source"] == "misaki_lexicon_ipa")
        variant = sum(
            1 for r in self.rows if r["ipa_source"] == "cmudict_spelling_variant"
        )
        cijie_rule = sum(
            1
            for r in self.rows
            if r["ipa_source"] in {"cijie_morph_ipa", "cijie_rule_ipa"}
        )
        self.assertGreaterEqual(misaki, 1000)
        self.assertLessEqual(misaki, 1100)
        self.assertGreaterEqual(variant, 30)
        self.assertLessEqual(variant, 60)
        self.assertGreaterEqual(cijie_rule, 40)
        self.assertLessEqual(cijie_rule, 60)
        self.assertFalse(any(r["ipa_source"] == "espeak_ng_ipa" for r in self.rows))

    def test_ipa_audit_has_no_structural_errors(self):
        result = audit(ROOT / "data" / "cijie_lexicon.tsv")
        self.assertEqual(result["missing_ipa"], 0)
        self.assertEqual(result["bad_source_words"], [])
        self.assertEqual(result["bad_char_words"], [])
        self.assertEqual(result["no_vowel_words"], [])

    def test_derived_word_spot_check_fix(self):
        self.assertEqual(self.by_word["accrual"]["pos"], "noun")
        self.assertEqual(self.by_word["antithesis"]["pos"], "noun")
        self.assertEqual(self.by_word["abstractly"]["pos"], "adv")

    def test_advanced_word_pos_and_register_fixes(self):
        expected_pos = {
            "arcane": "adj",
            "daunting": "adj",
            "inveterate": "adj",
            "rhapsody": "noun",
            "torrid": "adj",
            "bellicose": "adj",
            "conundrum": "noun",
            "iconoclast": "noun",
        }
        for word, pos in expected_pos.items():
            self.assertEqual(self.by_word[word]["pos"], pos, word)
        self.assertEqual(self.by_word["paradigm"]["register"], "academic")
        self.assertEqual(self.by_word["pragmatic"]["register"], "academic")
        self.assertEqual(self.by_word["bellicose"]["register"], "formal")

    def test_advanced_humanities_check_set(self):
        report = evaluate(ROOT / "data" / "cijie_lexicon.tsv")
        adv = report["advanced"]
        self.assertEqual(adv["coverage"], 1.0)
        self.assertGreaterEqual(adv["meets_min_share"], 0.85)
        self.assertGreaterEqual(adv["s5_s6_share"], 0.65)
        self.assertGreaterEqual(adv["mean_cji"], 65.0)

    def test_polysemy_collocation_not_inflated(self):
        report = evaluate(ROOT / "data" / "cijie_lexicon.tsv")
        poly = report["polysemy_collocation"]
        self.assertEqual(poly["coverage"], 1.0)
        self.assertGreaterEqual(poly["meets_max_share"], 0.98)
        self.assertLessEqual(poly["mean_cji"], 40.0)


if __name__ == "__main__":
    unittest.main()