import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import context  # noqa: F401

from test_cli import run_cli
from cijie.calibration import (
    PROBABILITY_CALIBRATION,
    transform_stage_probabilities,
)
from cijie.diagnostics import (
    model_variant_analysis,
    subgroup_diagnostics,
    uncertainty_attribution,
)
from cijie.scoring import analyze, estimate_uncertainty

ROOT = Path(__file__).resolve().parents[1]


def _records(n: int = 60):
    recs = []
    words = ["cat", "dog", "apple", "garden", "abstract", "ubiquitous", "a", "the"]
    for i in range(n):
        level = (i % 6) + 1
        base = level / 6.0
        word = words[i % len(words)] + ("x" * (i % 4))
        recs.append(
            {
                "word": word,
                "expect_level": level,
                "pred_level": level if i % 5 else max(1, level - 1),
                "cji": level * 15.0,
                "length": len(word),
                "zipf": 2.5 + (i % 4),
                "dim_scores": {
                    "F": max(0.0, min(1.0, 1.0 - base)),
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


class TestV14(unittest.TestCase):
    def test_probability_transform_is_monotone_and_normalized(self):
        raw = {"S1": 0.1, "S2": 0.1, "S3": 0.1, "S4": 0.1, "S5": 0.1, "S6": 0.5}
        out = transform_stage_probabilities(raw)
        self.assertAlmostEqual(sum(out.values()), 1.0, places=6)
        self.assertGreater(out["S6"], out["S1"])
        self.assertGreater(out["S1"], 0.0)
        self.assertEqual(PROBABILITY_CALIBRATION["temperature"], 2.0)

    def test_uncertainty_calibrated_probabilities_keep_raw(self):
        res = analyze("cat")
        raw = estimate_uncertainty(res, n_samples=300, seed=7)
        cal = estimate_uncertainty(
            res, n_samples=300, seed=7, calibrate_probabilities=True
        )
        self.assertEqual(raw["probability_model"], "raw_monte_carlo_sensitivity")
        self.assertEqual(cal["probability_model"], "temperature_uniform_calibrated")
        self.assertIn("stage_probability_raw", cal)
        self.assertAlmostEqual(sum(cal["stage_probability"].values()), 1.0, places=5)
        self.assertAlmostEqual(sum(cal["stage_probability_raw"].values()), 1.0, places=5)
        self.assertEqual(
            max(cal["stage_probability"], key=cal["stage_probability"].get),
            max(raw["stage_probability"], key=raw["stage_probability"].get),
        )

    def test_model_variants_and_subgroups(self):
        recs = _records()
        mv = model_variant_analysis(recs, n_boot=20, seed=1)
        self.assertIn("core_5d_no_M", mv["variants"])
        self.assertIn("merged_PO", mv["variants"])
        for name, item in mv["variants"].items():
            self.assertIn("exact_accuracy", item["metrics"])
            if name != "full_6d":
                self.assertIn("exact_diff_ci", item)

        sg = subgroup_diagnostics(recs)
        self.assertEqual(sg["n"], len(recs))
        self.assertIn("word_length", sg["groups"])
        self.assertIn("zipf_band", sg["groups"])
        self.assertGreaterEqual(sg["exact_accuracy_gap"]["word_length"], 0.0)

    def test_uncertainty_attribution(self):
        res = analyze("cat")
        out = uncertainty_attribution(res, n_samples=300, seed=4, weight_sd=0.1)
        self.assertAlmostEqual(sum(out["variance_share"].values()), 1.0, places=3)
        self.assertIn("boundary", out)
        self.assertIn("model_stage_probability", out)

    def test_cli_score_calibrated_and_decomposed(self):
        code, out, err = run_cli(
            "score",
            "cat",
            "--interval",
            "--samples",
            "200",
            "--calibrate-probabilities",
            "--decompose-uncertainty",
            "--json",
        )
        self.assertEqual(code, 0, err)
        data = json.loads(out)
        self.assertEqual(data["uncertainty"]["probability_model"], "temperature_uniform_calibrated")
        self.assertIn("stage_probability_raw", data["uncertainty"])
        self.assertIn("uncertainty_decomposition", data)
        self.assertIn("variance_share", data["uncertainty_decomposition"])

    def test_rating_sheet_kit_generation(self):
        with tempfile.TemporaryDirectory() as td:
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "make_rating_sheets.py"),
                    "--input",
                    str(ROOT / "data" / "holdout_lexicon.tsv"),
                    "--out",
                    td,
                    "--raters",
                    "2",
                    "--seed",
                    "1",
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            files = sorted(p.name for p in Path(td).iterdir())
            self.assertIn("blind_key.csv", files)
            self.assertIn("rater_1.csv", files)
            self.assertIn("rater_2.csv", files)
            with (Path(td) / "blind_key.csv").open(encoding="utf-8-sig") as fh:
                key_rows = list(csv.DictReader(fh))
            self.assertEqual(len(key_rows), 60)
            with (Path(td) / "rater_1.csv").open(encoding="utf-8-sig") as fh:
                rater_rows = list(csv.DictReader(fh))
            self.assertEqual(len(rater_rows), 60)
            self.assertNotIn("expect_stage", rater_rows[0])


if __name__ == "__main__":
    unittest.main()

