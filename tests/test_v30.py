"""v1.27 回归测试：G6/G7 各 560、干净词频实验、多评分者与 Bootstrap CI。"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

import cijie
from cijie.core_content import CORE_BY_WORD, CORE_ENTRIES

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import human_study_real_analyze as real  # noqa: E402


class V127Test(unittest.TestCase):
    def test_version_and_core(self) -> None:
        self.assertEqual(cijie.__version__, "1.46.0")
        self.assertEqual(cijie.__algorithm_version__, "CGF-1.4")
        self.assertEqual(len(CORE_ENTRIES), 11387)
        counts = {}
        for e in CORE_ENTRIES:
            counts[e["grade_band"]] = counts.get(e["grade_band"], 0) + 1
        self.assertEqual(counts["G5"], 2496)
        self.assertEqual(counts["G6"], 2682)
        self.assertEqual(counts["G7"], 2222)
        for w in ("enabling", "stressful", "alternatively", "incompetent"):
            self.assertIn(w, CORE_BY_WORD)

    def test_clean_frequency_experiment_not_adopted(self) -> None:
        r = json.loads((ROOT / "reports/v1.18/clean_frequency_experiment_v127.json").read_text(encoding="utf-8"))
        self.assertFalse(r["uses_wordfreq"])
        self.assertEqual(r["decision"], "not_adopted")
        self.assertGreaterEqual(r["lexicon_coverage"]["ratio"], 0.5)
        self.assertLess(r["external_aoa"]["spearman_clean_cji_vs_l2aoa"],
                        r["external_aoa"]["baseline_spearman_wordfreq_cji_vs_l2aoa"])

    def test_pilot_v127_multi_rater_and_bootstrap(self) -> None:
        p = json.loads((ROOT / "reports/v1.18/human_study_pilot_v127.json").read_text(encoding="utf-8"))
        self.assertTrue(p["synthetic_pilot"])
        self.assertFalse(p["is_real_data"])
        self.assertEqual(len(p["teacher"]["raters"]), 3)
        self.assertEqual(p["teacher"]["n_items"], 300)
        self.assertEqual(p["student"]["n_students"], 45)
        self.assertIn("icc_2_1_ci95", p["teacher"]["bootstrap"])
        self.assertIn("sem_total_score_ci95", p["student"]["bootstrap"])
        self.assertGreater(p["teacher"]["overall"]["icc_2_1"], 0.8)
        self.assertGreater(p["student"]["total_score_icc_2_1"], 0.8)

    def test_analyzer_rejects_single_rater(self) -> None:
        with self.assertRaises(ValueError):
            # 只有 1 名评分者时必须拒绝
            import csv, tempfile
            with tempfile.TemporaryDirectory() as td:
                p = Path(td) / "one.csv"
                with p.open("w", encoding="utf-8", newline="") as fh:
                    w = csv.writer(fh)
                    w.writerow(["item_id", "rater_id", "semantic", "collocation", "grammar", "grade_fit", "neutrality", "ip_safety"])
                    for i in range(12):
                        w.writerow([f"I{i}", "R1", 4, 4, 4, 4, 4, 4])
                real.analyze_teacher(p)


if __name__ == "__main__":
    unittest.main()

