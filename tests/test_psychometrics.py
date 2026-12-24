import math
import random
import unittest

import context  # noqa: F401

from cijie.calibration import spearman
from cijie.psychometrics import (
    fit_rasch,
    fit_ridge_regression,
    learn_dimension_weights,
    mantel_haenszel_dif,
    predict_linear,
    r_squared,
    solve_linear_system,
)


class TestLinearAlgebraAndRidge(unittest.TestCase):
    def test_solve_linear_system(self):
        sol = solve_linear_system([[2.0, 1.0], [1.0, 3.0]], [5.0, 10.0])
        self.assertAlmostEqual(sol[0], 1.0, places=6)
        self.assertAlmostEqual(sol[1], 3.0, places=6)
        with self.assertRaises(ValueError):
            solve_linear_system([[1.0, 2.0], [2.0, 4.0]], [1.0, 2.0])

    def test_ridge_linear_fit_and_intercept(self):
        X = [[0.0, 0.0], [1.0, 0.0], [0.0, 1.0], [1.0, 1.0], [2.0, 1.0]]
        y = [1.0 + 2.0 * a - 0.5 * b for a, b in X]
        model = fit_ridge_regression(X, y, ridge=1e-9)
        self.assertAlmostEqual(model["coefficients"][0], 2.0, places=3)
        self.assertAlmostEqual(model["coefficients"][1], -0.5, places=3)
        self.assertAlmostEqual(model["intercept"], 1.0, places=3)
        self.assertAlmostEqual(predict_linear(model, [1.0, 1.0]), 2.5, places=3)
        self.assertEqual(model["n_samples"], 5)

        # 更大的 ridge 会收缩系数
        shrunk = fit_ridge_regression(X, y, ridge=10.0)
        self.assertLess(abs(shrunk["coefficients"][0]), 2.0)

    def test_ridge_validation_and_r2(self):
        self.assertEqual(r_squared([1.0, 2.0, 3.0], [1.0, 2.0, 3.0]), 1.0)
        self.assertEqual(r_squared([2.0, 2.0, 2.0], [1.0, 2.0, 3.0]), 0.0)
        with self.assertRaises(ValueError):
            fit_ridge_regression([[1.0], [2.0]], [1.0])
        with self.assertRaises(ValueError):
            fit_ridge_regression([[1.0]], [1.0], ridge=-1)

    def test_learn_dimension_weights_recovers_signal(self):
        rng = random.Random(1)
        records = []
        for _ in range(80):
            dims = {
                k: round(rng.random(), 4) for k in ("F", "P", "O", "M", "C", "X")
            }
            target = 3.0 * dims["F"] + 1.5 * dims["X"] + 0.5 * dims["C"] + rng.gauss(0, 0.01)
            records.append({"expect_level": target, "dim_scores": dims})
        res = learn_dimension_weights(records, ridge=0.1)
        w = res["normalized_weights"]
        self.assertAlmostEqual(sum(w.values()), 1.0, places=4)
        self.assertGreater(w["F"], w["X"])
        self.assertGreater(w["X"], w["P"])
        self.assertGreater(res["loo_spearman"], 0.95)
        self.assertGreater(res["loo_r2"], 0.9)

    def test_learn_dimension_weights_rejects_bad_data(self):
        with self.assertRaises(ValueError):
            learn_dimension_weights([{"expect_level": 1, "dim_scores": {}}])
        dims = {"F": 0.1, "P": 0.2, "O": 0.3, "M": 0.4, "C": 0.5, "X": 0.6}
        recs = [{"expect_level": 1, "dim_scores": dims} for _ in range(10)]
        with self.assertRaises(ValueError):
            learn_dimension_weights(recs)


class TestRasch(unittest.TestCase):
    @staticmethod
    def _simulate(seed=7, n_persons=80, n_items=8):
        rng = random.Random(seed)
        true_b = [-1.8, -1.3, -0.9, -0.5, -0.1, 0.4, 0.9, 1.5][:n_items]
        true_t = [rng.uniform(-2.0, 2.0) for _ in range(n_persons)]

        def sig(x):
            return 1.0 / (1.0 + math.exp(-x))

        responses = [
            [1 if rng.random() < sig(true_t[j] - true_b[i]) else 0 for i in range(n_items)]
            for j in range(n_persons)
        ]
        return true_b, true_t, responses

    def test_rasch_recovers_parameters(self):
        true_b, true_t, responses = self._simulate()
        res = fit_rasch(responses)
        self.assertTrue(res["converged"])
        self.assertLessEqual(res["iterations"], 500)
        active_items = res["active_items"]
        est_b = [res["item_difficulties"][i] for i in active_items]
        self.assertGreaterEqual(spearman(est_b, [true_b[i] for i in active_items]), 0.85)
        active_persons = res["active_persons"]
        est_t = [res["person_abilities"][j] for j in active_persons]
        self.assertGreaterEqual(spearman(est_t, [true_t[j] for j in active_persons]), 0.7)
        # 难度中心化为均值 0
        self.assertAlmostEqual(sum(est_b) / len(est_b), 0.0, places=4)

    def test_rasch_drops_degenerate_items_and_handles_missing(self):
        _, _, responses = self._simulate(n_persons=40, n_items=5)
        with_missing = [row + [None] for row in responses]  # 第 6 题全缺失
        all_zero = [row + [0] for row in with_missing]  # 第 7 题全错
        res = fit_rasch(all_zero)
        self.assertIsNone(res["item_difficulties"][5])
        self.assertIsNone(res["item_difficulties"][6])
        self.assertIn("item5", res["dropped_items"])  # 5 号索引（0-based）→ item5
        self.assertIn("item6", res["dropped_items"])
        res_missing = fit_rasch(with_missing)
        self.assertIsNone(res_missing["item_difficulties"][5])

    def test_rasch_invalid_inputs(self):
        with self.assertRaises(ValueError):
            fit_rasch([])
        with self.assertRaises(ValueError):
            fit_rasch([[0, 1], [1]])
        with self.assertRaises(ValueError):
            fit_rasch([[0, 2], [1, 0]])
        with self.assertRaises(ValueError):
            fit_rasch([[1, 1], [1, 1]])
        with self.assertRaises(ValueError):
            fit_rasch([[0, 1], [1, 0]], item_names=["a"])

    def test_rasch_fit_statistics_and_reliability(self):
        _, _, responses = self._simulate(n_persons=120, n_items=8)
        res = fit_rasch(responses)
        self.assertTrue(res["converged"])
        for i in res["active_items"]:
            self.assertIsNotNone(res["item_standard_errors"][i])
            self.assertGreater(res["item_standard_errors"][i], 0.0)
            self.assertIsNotNone(res["item_infit"][i])
            self.assertGreater(res["item_outfit"][i], 0.3)
            self.assertLess(res["item_outfit"][i], 2.0)
        for j in res["active_persons"]:
            self.assertIsNotNone(res["person_standard_errors"][j])
            self.assertGreater(res["person_standard_errors"][j], 0.0)
        self.assertIsNotNone(res["item_separation_reliability"])
        self.assertGreater(res["item_separation_reliability"], 0.7)
        self.assertGreater(res["person_separation_reliability"], 0.5)
        # 被剔除题项对应统计量为 None
        with_drop = [row + [0] for row in responses]
        res_drop = fit_rasch(with_drop)
        self.assertIsNone(res_drop["item_standard_errors"][8])
        self.assertIsNone(res_drop["item_infit"][8])


class TestDIF(unittest.TestCase):
    def test_mantel_haenszel_detects_uniform_dif(self):
        rng = random.Random(11)
        n_ref = n_focal = 80
        b = [-1.0, -0.5, 0.0, 0.5, 1.0, -0.3]
        rows = []
        groups = []
        # 两组使用同一能力网格，避免抽样能力差异伪装成 DIF
        thetas = [rng.uniform(-1.8, 1.8) for _ in range(n_ref)]
        for g in (0, 1):
            for theta in thetas:
                row = []
                for i, bi in enumerate(b):
                    diff = 1.8 if (g == 1 and i == 0) else 0.0
                    p = 1.0 / (1.0 + math.exp(-(theta - bi - diff)))
                    row.append(1 if rng.random() < p else 0)
                rows.append(row)
                groups.append(g)
        res = mantel_haenszel_dif(rows, groups)
        self.assertEqual(res["n_items"], 6)
        target = res["items"][0]
        self.assertEqual(target["ets_class"], "C")
        self.assertLess(target["delta_mh"], -1.5)  # 焦点组在该题更难 → delta 为负
        self.assertGreater(target["odds_ratio_reference_vs_focal"], 2.0)
        # 其余题不应出现显著 C 类
        self.assertFalse(any(it["ets_class"] == "C" for it in res["items"][1:]))

    def test_dif_invalid_and_missing(self):
        with self.assertRaises(ValueError):
            mantel_haenszel_dif([], [])
        with self.assertRaises(ValueError):
            mantel_haenszel_dif([[0, 1], [0, 1]], [0])
        with self.assertRaises(ValueError):
            mantel_haenszel_dif([[0, 1], [1, 0]], [0, 2])
        res = mantel_haenszel_dif([[1, None, 0], [0, 1, None], [1, 0, 1], [0, 1, 0]], [0, 0, 1, 1])
        self.assertEqual(len(res["items"]), 3)


if __name__ == "__main__":
    unittest.main()

