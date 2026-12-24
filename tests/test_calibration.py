import math
import unittest

import context  # noqa: F401

from cijie.benchmark import evaluate_anchor, wordfreq_available
from cijie.calibration import (
    bradley_terry_abilities,
    bradley_terry_bootstrap_ci,
    classify_with_boundaries,
    fit_bradley_terry,
    midpoint_boundaries,
    spearman,
)
from cijie.corpus import build_frequency_table


class TestCalibration(unittest.TestCase):
    def test_spearman(self):
        self.assertAlmostEqual(spearman([1, 2, 3, 4], [10, 20, 30, 40]), 1.0)
        self.assertAlmostEqual(spearman([1, 2, 3, 4], [40, 30, 20, 10]), -1.0)

    def test_midpoint_boundaries(self):
        by = {1: [10, 10], 2: [20, 20], 3: [30, 40], 4: [50, 50], 5: [60, 70], 6: [80, 80]}
        # 中位数: 10, 20, 35, 50, 65, 80 → 中点: 15, 27.5, 42.5, 57.5, 72.5
        self.assertEqual(midpoint_boundaries(by), [15.0, 27.5, 42.5, 57.5, 72.5])

    def test_midpoint_requires_six_stages(self):
        with self.assertRaises(ValueError):
            midpoint_boundaries({1: [1], 2: [2]})

    def test_classify_with_boundaries(self):
        b = [10, 20, 30, 40, 50]
        self.assertEqual(classify_with_boundaries(9.9, b), 1)
        self.assertEqual(classify_with_boundaries(10, b), 2)
        self.assertEqual(classify_with_boundaries(50, b), 6)

    def test_bradley_terry_order(self):
        pairs = []
        for _ in range(5):
            pairs += [("hard", "medium"), ("hard", "easy"), ("medium", "easy")]
        pi = fit_bradley_terry(pairs)
        self.assertGreater(pi["hard"], pi["medium"])
        self.assertGreater(pi["medium"], pi["easy"])
        ab = bradley_terry_abilities(pi)
        self.assertGreater(ab["hard"], 0)
        self.assertLess(ab["easy"], 0)

    def test_bradley_terry_no_data(self):
        with self.assertRaises(ValueError):
            fit_bradley_terry([])

    def test_bradley_terry_bootstrap_ci(self):
        # 构造带轻微随机的成对比较
        import random

        rng = random.Random(5)
        pairs = []
        strength = {"hard": 0.85, "medium": 0.55, "easy": 0.2}
        names = list(strength)
        for a in names:
            for b in names:
                if a == b:
                    continue
                for _ in range(12):
                    if strength[a] > strength[b] or rng.random() < 0.15:
                        pairs.append((a, b))
                    else:
                        pairs.append((b, a))
        res = bradley_terry_bootstrap_ci(pairs, n_boot=25, seed=3)
        ab = res["abilities"]
        self.assertGreater(ab["hard"]["point"], ab["easy"]["point"])
        for name in names:
            self.assertLessEqual(ab[name]["low"], ab[name]["high"])
            self.assertGreaterEqual(ab[name]["bootstrap_se"], 0.0)
        with self.assertRaises(ValueError):
            bradley_terry_bootstrap_ci([("a", "b")], n_boot=20)

    def test_corpus_frequency(self):
        rows = build_frequency_table(["The cat saw a cat!"])
        table = {r["word"]: r for r in rows}
        self.assertEqual(table["cat"]["count"], 2)
        self.assertEqual(table["the"]["count"], 1)
        self.assertAlmostEqual(
            table["cat"]["zipf"], round(math.log10(2 / 5 * 1e9), 3), places=3
        )
        self.assertEqual(build_frequency_table([""]), [])


class TestAnchorBenchmark(unittest.TestCase):
    def test_anchor_without_wordfreq(self):
        res = evaluate_anchor(use_wordfreq=False)
        self.assertEqual(res["n"], 150)
        self.assertTrue(res["stage_means_strictly_increasing"])
        self.assertTrue(res["boundary_consistent"])
        self.assertGreaterEqual(res["spearman_rho"], 0.90)
        self.assertGreaterEqual(res["adjacent_accuracy"], 0.90)
        self.assertGreaterEqual(res["exact_accuracy"], 0.55)

    @unittest.skipUnless(wordfreq_available(), "未安装 wordfreq")
    def test_anchor_with_wordfreq(self):
        res = evaluate_anchor(use_wordfreq=True)
        self.assertTrue(res["stage_means_strictly_increasing"])
        self.assertGreaterEqual(res["spearman_rho"], 0.92)
        self.assertGreaterEqual(res["adjacent_accuracy"], 0.95)
        self.assertGreaterEqual(res["exact_accuracy"], 0.65)


if __name__ == "__main__":
    unittest.main()

