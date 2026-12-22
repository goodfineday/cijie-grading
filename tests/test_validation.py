import unittest

import context  # noqa: F401

from cijie.calibration import classify_with_boundaries
from cijie.validation import (
    bootstrap_confidence_intervals,
    classification_metrics,
    cross_validate_boundaries,
    stratified_kfold_indices,
)


class TestValidation(unittest.TestCase):
    def test_stratified_kfold_balanced_and_disjoint(self):
        levels = [lv for lv in range(1, 7) for _ in range(25)]
        folds = stratified_kfold_indices(levels, k=5, seed=42)
        self.assertEqual(len(folds), 5)
        seen = []
        for fold in folds:
            self.assertEqual(len(fold), 30)  # 每折每阶 5 个
            counts = {}
            for idx in fold:
                counts[levels[idx]] = counts.get(levels[idx], 0) + 1
            self.assertEqual(set(counts), {1, 2, 3, 4, 5, 6})
            self.assertTrue(all(v == 5 for v in counts.values()))
            seen.extend(fold)
        self.assertEqual(sorted(seen), list(range(150)))

    def test_stratified_kfold_invalid(self):
        with self.assertRaises(ValueError):
            stratified_kfold_indices([1] * 30, k=2)
        with self.assertRaises(ValueError):
            stratified_kfold_indices([1, 2, 3], k=1)
        with self.assertRaises(ValueError):
            stratified_kfold_indices([1, 1, 2, 2], k=3)

    def test_classification_metrics(self):
        metrics = classification_metrics(
            [1, 1, 2, 3, 4], [5, 8, 12, 17, 30], [10.0, 15.0, 20.0, 25.0, 40.0]
        )
        # pred: S1, S1, S2, S2, S5
        self.assertEqual(metrics["exact_correct"], 4)
        self.assertEqual(metrics["exact_accuracy"], 0.8)
        self.assertEqual(metrics["adjacent_correct"], 5)
        self.assertEqual(metrics["confusion"][1][1], 2)

    def test_cross_validate_boundaries_perfect_separation(self):
        levels = []
        scores = []
        for lv in range(1, 7):
            for i in range(10):
                levels.append(lv)
                scores.append(10.0 * lv + round(i * 0.1, 3))
        cv = cross_validate_boundaries(levels, scores, k=5, seed=42)
        self.assertEqual(cv["in_sample_exact_accuracy"], 1.0)
        self.assertEqual(cv["pooled_exact_accuracy"], 1.0)
        self.assertEqual(cv["mean_adjacent"], 1.0)
        self.assertEqual(cv["mean_exact"], 1.0)
        self.assertEqual(cv["sd_exact"], 0.0)
        self.assertEqual(len(cv["folds"]), 5)

    def test_cross_validate_rejects_bad_lengths(self):
        with self.assertRaises(ValueError):
            cross_validate_boundaries([1, 2, 3], [1.0, 2.0])

    def test_bootstrap_reproducible_and_ordered(self):
        levels = [lv for lv in range(1, 7) for _ in range(10)]
        scores = [10.0 * lv + (i % 3) for lv in range(1, 7) for i in range(10)]
        boundaries = [15, 25, 35, 45, 55]
        a = bootstrap_confidence_intervals(levels, scores, boundaries, n_boot=80, seed=7)
        b = bootstrap_confidence_intervals(levels, scores, boundaries, n_boot=80, seed=7)
        self.assertEqual(a, b)
        for key in ("spearman", "exact_accuracy", "adjacent_accuracy"):
            entry = a[key]
            self.assertLessEqual(entry["low"], entry["high"])
            self.assertLessEqual(entry["low"], entry["point"] + 0.05)
            self.assertGreaterEqual(entry["high"], entry["point"] - 0.05)
        self.assertGreater(a["spearman"]["point"], 0.98)

    def test_bootstrap_invalid(self):
        with self.assertRaises(ValueError):
            bootstrap_confidence_intervals([1, 2], [1.0, 2.0], [10] * 5, n_boot=50)
        with self.assertRaises(ValueError):
            bootstrap_confidence_intervals([1, 2, 3], [1.0, 2.0, 3.0], [10] * 5, n_boot=5)

    def test_classify_helper_consistency(self):
        self.assertEqual(classify_with_boundaries(15, [15, 25, 35, 45, 55]), 2)


if __name__ == "__main__":
    unittest.main()