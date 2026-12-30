"""v1.33 回归测试：clean-room 版、GAI 软后验、学习计划、词频收缩、来源矩阵。"""

from __future__ import annotations

import csv
import hashlib
import json
import unittest
from pathlib import Path

import cijie
from cijie import build_study_plan, gai_level_posterior
from cijie.grade_alignment import LEVEL_CUTS

ROOT = Path(__file__).resolve().parent.parent


def read_tsv(p: Path):
    with p.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class V133Test(unittest.TestCase):
    def test_version(self):
        self.assertRegex(cijie.__version__, r"^\d+\.\d+\.\d+$")
        self.assertEqual(cijie.__algorithm_version__, "CGF-1.4")

    def test_clean_room_lexicon(self):
        clean = read_tsv(ROOT / "data" / "cijie_lexicon_clean.tsv")
        default = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
        self.assertEqual(len(clean), 15753)
        self.assertEqual({r["word"] for r in clean}, {r["word"] for r in default})
        self.assertTrue(all(r["ipa"] == "" for r in clean))
        self.assertTrue(all(r["ipa_source"] == "clean_room_none" for r in clean))
        self.assertTrue(all(r["zipf_source"] in {"own_profile", "own_modern_supplement", "own_morph_backoff", "fallback_1"} for r in clean))

    def test_gai_level_posterior(self):
        for gai in (10.0, 32.0, 43.5, 60.0, 80.0, 95.0):
            p = gai_level_posterior(gai, sigma=2.0)
            self.assertEqual(set(p), {f"L{i}" for i in range(1, 8)})
            self.assertTrue(all(v >= 0 for v in p.values()))
            self.assertAlmostEqual(sum(p.values()), 1.0, places=4)
        self.assertEqual(sum(gai_level_posterior(32.0, sigma=0.0).values()), 1.0)
        self.assertEqual(len(LEVEL_CUTS), 6)

    def test_frequency_shrinkage_applied(self):
        rows = {r["word"]: r for r in read_tsv(ROOT / "data" / "cijie_lexicon.tsv")}
        r = rows["absorbance"]
        # v1.35：absorbance 出现在原创现代语料中，由形态回退转为缩证实测补充词
        self.assertEqual(r["frequency_evidence"], "supplemental_corpus")
        self.assertEqual(r["zipf_confidence"], "medium")
        self.assertFalse(any(x["frequency_evidence"] == "morphological_backoff" for x in rows.values()))
        self.assertEqual(len(rows), 15753)

    def test_study_plan(self):
        rows = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
        plan = build_study_plan(rows, band="G5", days=10, daily_new=10, known=["apple"])
        self.assertEqual(plan["schema"], "cijie-study-plan-1.0")
        self.assertEqual(plan["days"], 10)
        self.assertLessEqual(plan["new_total"], 100)
        self.assertNotIn("apple", plan["words"])
        self.assertEqual(len(plan["schedule"]), 10)
        self.assertTrue(any(d["review"] for d in plan["schedule"]))
        self.assertTrue(all(d["new_count"] == len(d["new"]) for d in plan["schedule"]))
        # 确定性：同一输入输出稳定
        plan2 = build_study_plan(rows, band="G5", days=10, daily_new=10, known=["apple"])
        self.assertEqual(plan, plan2)

    def test_provenance_report(self):
        rep = json.loads((ROOT / "reports" / "v1.18" / "provenance_v133.json").read_text(encoding="utf-8"))
        self.assertTrue(rep["all_ok"])
        self.assertIn("no_wordfreq_runtime_import", [c["name"] for c in rep["checks"] if c["ok"]])
        self.assertTrue((ROOT / "data" / "provenance_matrix.json").exists())

    def test_new_content_and_review(self):
        core = read_tsv(ROOT / "data" / "cijie_core_content.tsv")
        self.assertEqual(len(core), 15753)
        self.assertEqual(len({r["word"] for r in core}), 15753)
        words = {r["word"] for r in core}
        for w in ("overconfidence", "driverless", "midsection", "catastrophe", "foolishness"):
            self.assertIn(w, words)
        rep = json.loads((ROOT / "reports" / "v1.18" / "ai_editorial_review_v133.json").read_text(encoding="utf-8"))
        self.assertEqual(rep["core_checked"], 15753)
        self.assertEqual(rep["core_issues"], 0)
        self.assertFalse(rep["human_review"])

    def test_data_contract_v133(self):
        out = ROOT / "dist_data" / "cijie-1.33.0"
        if not (out / "manifest.json").exists():
            self.skipTest("historical v1.33 data contract is a local build artifact; build it with export_data_contract_v140.py")
        manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["schema_version"], "cijie-data-contract-1.1")
        self.assertEqual(manifest["lexicon_version"], "1.33.0")
        for name, meta in manifest["files"].items():
            self.assertEqual(hashlib.sha256((out / name).read_bytes()).hexdigest(), meta["sha256"], name)
        with (out / "lexicon.jsonl").open("r", encoding="utf-8") as fh:
            first = json.loads(fh.readline())
        self.assertIn("gai_level_posterior", first)
        self.assertAlmostEqual(sum(first["gai_level_posterior"].values()), 1.0, places=3)


if __name__ == "__main__":
    unittest.main()

