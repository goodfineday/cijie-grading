import unittest

import context  # noqa: F401

from cijie.morphology import score_morphology


class TestMorphology(unittest.TestCase):
    def test_monomorphemic(self):
        r = score_morphology("cat")
        self.assertEqual(r.morphemes, 1)
        self.assertEqual(r.score, 0.0)

    def test_inflection(self):
        r = score_morphology("cats")
        self.assertEqual(r.morphemes, 2)
        self.assertAlmostEqual(r.score, 0.28, places=6)

    def test_prefix_suffix_chain(self):
        r = score_morphology("unhappiness")
        self.assertIn("un-", r.affixes)
        self.assertIn("-ness", r.affixes)
        self.assertEqual(r.morphemes, 3)
        self.assertEqual(r.deriv_depth, 2)
        self.assertAlmostEqual(r.score, 0.68, places=6)

    def test_prefix_guard_short_word(self):
        # uncle 不应被误切为 un- + cle
        r = score_morphology("uncle")
        self.assertNotIn("un-", r.affixes)
        self.assertEqual(r.morphemes, 1)

    def test_rewrite(self):
        r = score_morphology("rewrite")
        self.assertEqual(r.morphemes, 2)
        self.assertIn("re-", r.affixes)

    def test_complex_word_is_clipped(self):
        r = score_morphology("internationalization")
        self.assertLessEqual(r.score, 1.0)
        self.assertGreaterEqual(r.morphemes, 3)

    def test_opaque_words_not_over_stripped(self):
        for w in ("happy", "water", "family", "library"):
            r = score_morphology(w)
            self.assertTrue(r.opaque, w)
            self.assertEqual(r.morphemes, 1, w)
            self.assertEqual(r.affixes, [], w)
        self.assertFalse(score_morphology("unhappiness").opaque)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            score_morphology("!!!")


if __name__ == "__main__":
    unittest.main()

