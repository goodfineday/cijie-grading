import unittest

import context  # noqa: F401

from cijie.autolabel import (
    AutoAnnotation,
    auto_annotate,
    guess_concreteness,
    guess_pos,
    guess_register,
)
from cijie.benchmark import evaluate_autolabel


class TestAutolabel(unittest.TestCase):
    def test_function_words_and_suffixes(self):
        self.assertEqual(guess_pos("the"), "art")
        self.assertEqual(guess_pos("because"), "conj")
        self.assertEqual(guess_pos("quickly"), "adv")
        self.assertEqual(guess_pos("movement"), "noun")
        self.assertEqual(guess_pos(""), None)

    def test_register_uses_frequency_when_given(self):
        # 低频拉丁词缀长词 → 学术；高频短词 → 日常
        self.assertEqual(guess_register("methodology", zipf=3.0), "academic")
        self.assertEqual(guess_register("cat", zipf=6.0), "everyday")
        # 无语频证据时保守弃权，不再猜测语域
        self.assertIsNone(guess_register("book"))
        # 中频短词不足以区分 school/formal，同样弃权
        self.assertIsNone(guess_register("movement", zipf=4.2))

    def test_concreteness_range_and_convention(self):
        self.assertEqual(guess_concreteness("the", pos="art"), 1.5)
        self.assertEqual(guess_concreteness("beautiful", pos="adj"), 2.0)
        self.assertIsNotNone(guess_concreteness("mountain", pos="noun", zipf=4.7))
        for w in ("cat", "analysis", "develop", "quickly"):
            val = guess_concreteness(w)
            self.assertTrue(val is None or 1.0 <= val <= 5.0)

    def test_auto_annotate_structure(self):
        a = auto_annotate("movement", zipf=4.2)
        self.assertIsInstance(a, AutoAnnotation)
        self.assertEqual(a.pos, "noun")
        self.assertIn(a.register, ("everyday", "school", "formal", "academic", None))
        self.assertIsNotNone(a.concreteness)
        b = auto_annotate("cat", zipf=5.9)
        self.assertEqual(b.register, "everyday")

    def test_evaluate_autolabel_on_anchor(self):
        res = evaluate_autolabel(use_wordfreq=False)
        self.assertEqual(res["n"], 150)
        self.assertGreater(res["pos"]["coverage"], 0.5)
        self.assertGreater(res["pos"]["accuracy"], 0.5)
        self.assertGreater(res["concreteness"]["coverage"], 0.5)
        self.assertIsNotNone(res["concreteness"]["mae"])
        self.assertTrue(0 <= res["register"]["accuracy"] <= 1)


if __name__ == "__main__":
    unittest.main()

