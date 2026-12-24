import random
import unittest

import context  # noqa: F401

from cijie.calibration import classify_with_boundaries
from cijie.validation import (
    bootstrap_confidence_intervals,
    classification_metrics,
    cross_validate_boundaries,
    nested_cross_validate,
    paired_bootstrap_comparison,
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

    def _synthetic_records(self, n_per_stage=8, seed=3):
        rng = random.Random(seed)
        records = []
        for lv in range(1, 7):
            base = (lv - 1) / 5.0
            for _ in range(n_per_stage):
                def noisy(scale):
                    return round(max(0.0, min(1.0, base + rng.uniform(-scale, scale))), 4)
                dims = {
                    "F": noisy(0.12),
                    "P": noisy(0.15),
                    "O": noisy(0.15),
                    "M": noisy(0.30),
                    "C": noisy(0.12),
                    "X": noisy(0.12),
                }
                records.append(
                    {
                        "expect_level": lv,
                        "dim_scores": dims,
                        "reliability": {"F": 1.0, "P": 1.0, "O": 1.0, "M": 0.4, "C": 1.0, "X": 1.0},
                    }
                )
        return records

    def test_nested_cross_validation_structure(self):
        records = self._synthetic_records()
        res = nested_cross_validate(
            records, k=5, inner_k=3, lambdas=(0.0, 0.25, 0.5), seed=42
        )
        self.assertEqual(len(res["folds"]), 5)
        for fold in res["folds"]:
            self.assertIn(fold["selected_lambda"], (0.0, 0.25, 0.5))
            self.assertEqual(set(fold["learned_weights"]), {"F", "P", "O", "M", "C", "X"})
            self.assertAlmostEqual(sum(fold["learned_weights"].values()), 1.0, places=2)
            self.assertIn("nested_exact_accuracy", fold)
            self.assertIn("fixed_exact_accuracy", fold)
        self.assertGreater(res["nested"]["pooled_exact_accuracy"], 0.5)
        self.assertIn("delta_pooled_exact", res)
        self.assertIn("fixed_prior", res)

    def test_nested_cross_validation_rejects_missing_dim(self):
        records = self._synthetic_records(n_per_stage=3)
        records[0]["dim_scores"]["M"] = None
        with self.assertRaises(ValueError):
            nested_cross_validate(records, k=3, inner_k=3, lambdas=(0.25,))
        with self.assertRaises(ValueError):
            nested_cross_validate([], k=3)

    def test_paired_bootstrap_comparison(self):
        levels = [lv for lv in range(1, 7) for _ in range(10)]
        good = [10.0 * lv + (i % 3) for lv in range(1, 7) for i in range(10)]
        bad = list(good)
        # 破坏排序：把后三阶整体压低
        bad = [v - 25 if i >= 30 else v for i, v in enumerate(bad)]
        boundaries = [15, 25, 35, 45, 55]
        res = paired_bootstrap_comparison(
            levels, bad, good, boundaries, n_boot=120, seed=7
        )
        self.assertIn("exact_accuracy", res)
        self.assertGreater(res["exact_accuracy"]["diff_b_minus_a"], 0.0)
        self.assertLess(res["exact_accuracy"]["diff_low"], res["exact_accuracy"]["diff_high"] + 1e-9)
        self.assertTrue(0.0 <= res["exact_accuracy"]["p_two_sided"] <= 1.0)
        res2 = paired_bootstrap_comparison(levels, good, good, boundaries, n_boot=30, seed=1)
        self.assertEqual(res2["spearman"]["diff_b_minus_a"], 0.0)
        with self.assertRaises(ValueError):
            paired_bootstrap_comparison([1, 2, 3], [1.0], [1.0, 2.0, 3.0], boundaries)


if __name__ == "__main__":
    unittest.main()

