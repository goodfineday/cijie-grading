"""v1.38 回归测试：G5 核心内容 100%、8 档预设核心 100% 且无敏感标记、预设同带由易到难、词性修正。"""

from __future__ import annotations

import csv
import json
import unittest
from collections import Counter
from pathlib import Path

import cijie
from cijie.grade_alignment import SCHOOL_PRESETS, curriculum_priority, select_school_preset

ROOT = Path(__file__).resolve().parent.parent


def read_tsv(p: Path):
    with p.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class V138Test(unittest.TestCase):
    def test_version(self):
        self.assertRegex(cijie.__version__, r"^\d+\.\d+\.\d+$")
        self.assertEqual(cijie.__algorithm_version__, "CGF-1.4")

    def test_grade_bands(self):
        rows = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
        self.assertEqual(
            Counter(r["grade_band"] for r in rows),
            {"G1": 400, "G2": 400, "G3": 1579, "G4": 1608, "G5": 2491, "G6": 3788, "G7": 5487},
        )

    def test_core_g1_to_g5_full(self):
        lex = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
        core = read_tsv(ROOT / "data" / "cijie_core_content.tsv")
        core_words = {r["word"] for r in core}
        self.assertEqual(len(core), 15753)
        self.assertEqual(len(core_words), 15753)
        for g in ("G1", "G2", "G3", "G4", "G5"):
            words = [r["word"] for r in lex if r["grade_band"] == g]
            self.assertTrue(all(w in core_words for w in words), g)
        by_band = Counter(r["grade_band"] for r in core)
        self.assertEqual(by_band["G5"], 2491)

    def test_presets_core_full_and_content_safe(self):
        rows = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
        core = {r["word"] for r in read_tsv(ROOT / "data" / "cijie_core_content.tsv")}
        self.assertEqual(len(SCHOOL_PRESETS), 11)
        for key in SCHOOL_PRESETS:
            sel = select_school_preset(rows, key)
            self.assertEqual(len(sel), SCHOOL_PRESETS[key]["target"], key)
            self.assertTrue(all(r["word"] in core for r in sel), key)
            if key in ("primary_basic", "primary_core", "junior_basic", "junior_core"):
                self.assertTrue(all(r.get("content_flag", "none") == "none" for r in sel), key)

    def test_preset_curriculum_priority_and_common_words(self):
        rows = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
        sel = select_school_preset(rows, "senior_core", policy="v1.59")
        self.assertEqual(
            Counter(r["grade_band"] for r in sel),
            {"G1": 400, "G2": 400, "G3": 1430, "G4": 461, "G5": 440, "G6": 320, "G7": 49},
        )
        pool = [r for r in sel if r["grade_band"] in ("G3", "G4", "G5", "G6", "G7")]
        scores = [curriculum_priority(r) for r in pool]
        self.assertTrue(all(a >= b - 1e-9 for a, b in zip(scores, scores[1:])))
        words = {r["word"] for r in sel}
        self.assertIn("explain", words)
        self.assertIn("damage", words)
        self.assertNotIn("hovel", words)

    def test_pos_corrections(self):
        rows = {r["word"]: r for r in read_tsv(ROOT / "data" / "cijie_lexicon.tsv")}
        for w, p in {
            "accurate": "adj", "adequate": "adj", "climate": "noun", "delicate": "adj",
            "desperate": "adj", "fortunate": "adj", "frigate": "noun", "immediate": "adj",
            "ultimate": "adj", "heal": "verb", "dual": "adj", "oral": "adj",
        }.items():
            self.assertEqual(rows[w]["pos"], p, w)

    def test_curriculum_alignment_v138(self):
        rep = json.loads((ROOT / "reports" / "v1.18" / "curriculum_alignment_v138.json").read_text(encoding="utf-8"))
        self.assertTrue(rep["ok"])
        self.assertTrue(rep["checks"]["core_full_g1_to_g5"])
        self.assertTrue(rep["checks"]["all_presets_core_100"])
        self.assertTrue(rep["checks"]["all_presets_no_flagged"])
        for v in rep["presets"].values():
            self.assertEqual(v["core_coverage"], 1.0)
            self.assertEqual(v["content_flag_counts"], {"none": v["selected"]})

    def test_migration_v137_to_v138(self):
        rep = json.loads((ROOT / "reports" / "v1.18" / "grade_migration_v137_to_v138.json").read_text(encoding="utf-8"))
        self.assertEqual(rep["shared_n"], 15753)
        self.assertEqual(rep["changed_n"], 6)
        self.assertEqual(rep["net_change_by_grade"], {"G4": 0, "G5": -1, "G6": 1})


if __name__ == "__main__":
    unittest.main()

