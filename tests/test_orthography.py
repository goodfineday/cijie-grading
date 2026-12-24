import unittest

from context import DATA_DIR  # noqa: F401

from cijie.orthography import score_orthography


class TestOrthography(unittest.TestCase):
    def test_short_word_low_load(self):
        r = score_orthography("cat")
        self.assertEqual(r.length, 3)
        self.assertAlmostEqual(r.score, 0.1, places=6)
        self.assertEqual(r.rare_letters, [])
        self.assertEqual(r.silent_patterns, [])

    def test_double_letters_and_length(self):
        r = score_orthography("butterfly")
        self.assertEqual(r.double_letters, ["tt"])
        # (9-2)/10 = 0.7 再 + 0.04
        self.assertAlmostEqual(r.score, 0.74, places=6)

    def test_rare_letters(self):
        r = score_orthography("quiz")
        self.assertEqual(r.rare_letters, ["q", "z"])
        # 0.2 + 2*0.05
        self.assertAlmostEqual(r.score, 0.3, places=6)

    def test_silent_pattern_and_punctuation(self):
        plain = score_orthography("night")
        self.assertIn("gh", plain.silent_patterns)
        hyphen = score_orthography("T-shirt")
        self.assertTrue(hyphen.has_punctuation)
        self.assertAlmostEqual(hyphen.components["punctuation"], 0.10, places=6)

    def test_score_is_clipped_to_one(self):
        r = score_orthography("electroencephalographically")
        self.assertEqual(r.score, 1.0)
        self.assertGreaterEqual(r.score, 0.0)

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            score_orthography("12345")


if __name__ == "__main__":
    unittest.main()

