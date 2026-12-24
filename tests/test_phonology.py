import unittest

import context  # noqa: F401

from cijie.phonology import (
    estimate_syllables,
    score_phonology,
    score_phonology_ipa,
    tokenize_ipa,
)


class TestPhonology(unittest.TestCase):
    def test_tokenizer_keeps_stress_and_affricates(self):
        toks = tokenize_ipa("tʃɜːtʃ")
        self.assertEqual(toks[0], "tʃ")
        self.assertIn("ɜː", toks)
        toks2 = tokenize_ipa("bəˈnænə")
        self.assertEqual(toks2[0], "b")
        self.assertEqual(toks2[1], "ə")
        self.assertEqual(toks2[2], "ˈ")

    def test_cat_has_zero_phonological_load(self):
        r = score_phonology_ipa("kæt")
        self.assertEqual(r.syllables, 1)
        self.assertFalse(r.stress_shift)
        self.assertAlmostEqual(r.score, 0.0, places=6)

    def test_banana_three_syllables_stress_shift(self):
        r = score_phonology_ipa("bəˈnænə")
        self.assertEqual(r.syllables, 3)
        self.assertTrue(r.stress_shift)
        # 0.45*0.5 + 0.10*1 = 0.325
        self.assertAlmostEqual(r.score, 0.325, places=6)

    def test_apple_stress_on_first_syllable(self):
        r = score_phonology_ipa("ˈæpəl")
        self.assertEqual(r.syllables, 2)
        self.assertFalse(r.stress_shift)
        self.assertAlmostEqual(r.score, 0.1125, places=6)

    def test_cluster_and_marked_phones(self):
        r = score_phonology_ipa("streŋθ")
        self.assertEqual(r.max_cluster, 3)
        self.assertIn("θ", r.marked_phones)
        self.assertGreater(r.score, 0.2)

    def test_spelling_fallback(self):
        for word, expected in [("cake", 1), ("apple", 2), ("banana", 3), ("beautiful", 3)]:
            self.assertEqual(estimate_syllables(word), expected, word)
        r = score_phonology("banana")
        self.assertTrue(r.estimated)
        r2 = score_phonology("banana", "bəˈnænə")
        self.assertFalse(r2.estimated)

    def test_invalid_ipa(self):
        with self.assertRaises(ValueError):
            score_phonology_ipa("xyz")


if __name__ == "__main__":
    unittest.main()

