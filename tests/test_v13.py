import unittest

import context  # noqa: F401

from pathlib import Path

from test_cli import run_cli
from cijie.diagnostics import (
    ablation_analysis,
    cross_validated_probability_calibration,
    dimension_correlations,
    evaluate_stage_probabilities,
    temperature_uniform_transform,
)
from cijie.lexicon import load_anchor_lexicon
from cijie.reliability import calibrate_reliability
from cijie.scoring import analyze, estimate_uncertainty
from cijie.simulation import run_simulation_suite
from cijie.validation import (
    bootstrap_boundary_samples,
    paired_bootstrap_comparison,
    repeated_nested_cv,
)

ROOT = Path(__file__).resolve().parents[1]


def _synthetic_records(n: int = 36):
    recs = []
    for i in range(n):
        level = (i % 6) + 1
        base = level / 6.0
        recs.append(
            {
                "expect_level": level,
                "dim_scores": {
                    "F": max(0.0, min(1.0, 1.0 - base + 0.02 * (i % 3))),
                    "P": round(base, 4),
                    "O": round(base, 4),
                    "M": round(0.5 * base, 4),
                    "C": round(base, 4),
                    "X": round(base, 4),
                },
                "reliability": {k: 1.0 for k in ("F", "P", "O", "M", "C", "X")},
            }
        )
    return recs


class TestV13(unittest.TestCase):
    def test_package_data_matches_root_and_resolves_from_other_cwd(self):
        for name in ("anchor_lexicon.tsv", "holdout_lexicon.tsv"):
            root = ROOT / "data" / name
            packed = ROOT / "src" / "cijie" / "data" / name
            self.assertTrue(packed.exists(), f"缺少包内数据副本：{packed}")
            self.assertEqual(root.read_bytes(), packed.read_bytes())

        import os
        import tempfile

        old = os.getcwd()
        with tempfile.TemporaryDirectory() as td:
            try:
                os.chdir(td)
                entries = load_anchor_lexicon()
                self.assertEqual(len(entries), 150)
            finally:
                os.chdir(old)

    def test_boundary_bootstrap_and_uncertainty_propagation(self):
        levels = [1, 2, 3, 4, 5, 6]
        scores = [10.0, 35.0, 50.0, 60.0, 70.0, 85.0]
        boot = bootstrap_boundary_samples(levels, scores, n_boot=60, seed=1)
        self.assertEqual(len(boot["samples"]), 60)
        self.assertEqual(len(boot["median_boundaries"]), 5)
        self.assertEqual(len(boot["low"]), 5)
        self.assertEqual(boot["low"][0] <= boot["median_boundaries"][0] <= boot["high"][0], True)

        res = analyze("cat")
        u0 = estimate_uncertainty(res, n_samples=200, seed=2)
        u1 = estimate_uncertainty(
            res, n_samples=200, seed=2, boundary_samples=boot["samples"]
        )
        self.assertEqual(u0["boundary_model"], "frozen_profile_boundaries")
        self.assertIn("bootstrap_samples", u1["boundary_model"])
        self.assertAlmostEqual(sum(u1["stage_probability"].values()), 1.0, places=5)

    def test_reliability_calibration_reports_empirical_estimates(self):
        out = calibrate_reliability()
        self.assertEqual(out["algorithm_version"], "CGF-1.4")
        est = out["estimates"]
        self.assertEqual(est["P_spelling"]["n"], 150)
        self.assertGreater(est["P_spelling"]["estimate"], 0.5)
        self.assertGreater(est["C_auto"]["estimate"], 0.3)
        self.assertEqual(est["M_heuristic"]["estimate"], 0.4)
        self.assertGreater(est["register_auto"]["coverage"], 0.4)
        self.assertAlmostEqual(est["register_auto"]["estimate"], est["register_auto"]["accuracy"], places=6)

    def test_diagnostics_dimensions_ablation_and_probabilities(self):
        recs = _synthetic_records()
        corr = dimension_correlations(recs)
        self.assertEqual(corr["n_complete"], 36)
        self.assertEqual(corr["spearman"]["F"]["F"], 1.0)
        self.assertTrue(all(v >= 1.0 for v in corr["vif"].values()))
        ab = ablation_analysis(recs, n_boot=20, seed=3)
        self.assertIn("full", ab)
        self.assertEqual(set(ab["ablation"]), {"F", "P", "O", "M", "C", "X"})
        self.assertIn("exact_diff_ci", ab["ablation"]["C"])

        pairs = [
            {"true_level": 1, "probs": {f"S{k}": (0.8 if k == 1 else 0.04) for k in range(1, 7)}},
            {"true_level": 2, "probs": {f"S{k}": (0.7 if k == 2 else 0.06) for k in range(1, 7)}},
        ]
        pc = evaluate_stage_probabilities(pairs, n_bins=2)
        self.assertEqual(pc["top_label_accuracy"], 1.0)
        self.assertGreater(pc["multiclass_brier"], 0.0)
        self.assertGreater(pc["top_label_ece"], 0.0)
        sm = temperature_uniform_transform(pairs[0]["probs"], temperature=2.0, uniform_mix=0.3)
        self.assertAlmostEqual(sum(sm.values()), 1.0, places=5)
        self.assertTrue(all(v >= 0.3 / 6 - 1e-9 for v in sm.values()))
        cv = cross_validated_probability_calibration(pairs, k=2, seed=1)
        self.assertIn("calibrated_oof", cv)
        self.assertEqual(cv["calibrated_oof"]["n"], 2)

    def test_repeated_nested_cv_and_paired_bootstrap(self):
        recs = _synthetic_records()
        out = repeated_nested_cv(
            recs, repeats=2, k=3, inner_k=2, ridge=0.1, seed=5, n_boot=20
        )
        self.assertEqual(out["repeats"], 2)
        self.assertEqual(len(out["runs"]), 2)
        self.assertIn("mean", out["summary"]["nested_pooled_exact"])
        levels = [r["expect_level"] for r in recs]
        scores = [sum(r["dim_scores"].values()) / 6.0 * 100 for r in recs]
        pb = paired_bootstrap_comparison(levels, scores, scores, [29.6, 42.2, 56.0, 64.8, 72.7], n_boot=20)
        self.assertAlmostEqual(pb["exact_accuracy"]["diff_b_minus_a"], 0.0)
        self.assertLessEqual(pb["spearman"]["diff_low"], 0.0)

    def test_simulation_suite_known_truth(self):
        out = run_simulation_suite(reps=2, rasch_persons=30, rasch_items=6, seed=11)
        self.assertEqual(out["algorithm_version"], "CGF-1.4")
        self.assertEqual(out["rasch"]["n_reps"], 2)
        self.assertGreaterEqual(out["rasch"]["converged_reps"], 1)
        self.assertIsNotNone(out["rasch"]["mean_difficulty_rho"])
        self.assertEqual(out["dif_signal"]["target_item_C_rate"], 1.0)
        self.assertIn("ci95_coverage", out["bt"])
        self.assertIn("mean_icc_2_1", out["irr"])

    def test_cli_new_commands(self):
        code, out, err = run_cli("calibrate-reliability", "--json")
        self.assertEqual(code, 0, err)
        self.assertIn("P_spelling", out)

        code, out, err = run_cli("diagnostics", "--no-wordfreq", "--no-probability", "--bootstrap", "20", "--json")
        self.assertEqual(code, 0, err)
        self.assertIn("dimension_structure", out)
        self.assertIn("ablation", out)

        code, out, err = run_cli("simulate", "--reps", "2", "--persons", "30", "--items", "6", "--json")
        self.assertEqual(code, 0, err)
        self.assertIn("rasch", out)
        self.assertIn("bt", out)


if __name__ == "__main__":
    unittest.main()


