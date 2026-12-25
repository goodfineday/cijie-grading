"""v1.39 回归测试：G1/G2 高频功能词 + 显式儿童清单、11 档课标量级预设、37 个词性修正。"""

from __future__ import annotations

import csv
import json
import unittest
from collections import Counter
from pathlib import Path

import cijie
from cijie.child_language import EARLY_FUNCTION_WORDS
from cijie.grade_alignment import SCHOOL_PRESETS, select_school_preset

ROOT = Path(__file__).resolve().parent.parent


def read_tsv(p: Path):
    with p.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class V139Test(unittest.TestCase):
    def test_version(self):
        self.assertEqual(cijie.__version__, "1.46.0")
        self.assertEqual(cijie.__algorithm_version__, "CGF-1.4")
        self.assertEqual(cijie.__framework_version__, "CiJie-2.2")

    def test_grade_bands(self):
        rows = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
        self.assertEqual(len(rows), 15753)
        self.assertEqual(
            Counter(r["grade_band"] for r in rows),
            {"G1": 400, "G2": 400, "G3": 1579, "G4": 1608, "G5": 2496, "G6": 3783, "G7": 5487},
        )

    def test_early_function_words_in_g1_and_no_auto_theme(self):
        rows = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
        g1 = {r["word"] for r in rows if r["grade_band"] == "G1"}
        self.assertEqual(len(EARLY_FUNCTION_WORDS), 122)
        self.assertEqual(sorted(EARLY_FUNCTION_WORDS - g1), [])
        for w in ("the", "a", "of", "to", "and", "because", "between", "can", "should"):
            self.assertIn(w, g1)
        g12 = [r for r in rows if r["grade_band"] in ("G1", "G2")]
        self.assertEqual([r["word"] for r in g12 if "child_theme" in str(r.get("child_reasons", ""))], [])
        # 自动主题猜测（旧误放 alight/ballad/breadth/boiler 等的来源）已不参与 G1/G2
        for w in ("alight", "ballad", "breadth", "boiler"):
            row = next(r for r in rows if r["word"] == w)
            self.assertNotIn(row["grade_band"], ("G1", "G2"), w)

    def test_core_g1_to_g5_full(self):
        rows = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
        core = read_tsv(ROOT / "data" / "cijie_core_content.tsv")
        core_words = {r["word"] for r in core}
        self.assertEqual(len(core), 11387)
        self.assertEqual(len(core_words), 11387)
        for g in ("G1", "G2", "G3", "G4", "G5"):
            words = [r["word"] for r in rows if r["grade_band"] == g]
            self.assertTrue(all(w in core_words for w in words), g)
        by_band = Counter(r["grade_band"] for r in core)
        self.assertEqual(by_band["G3"], 1579)
        self.assertEqual(by_band["G4"], 1608)
        self.assertEqual(by_band["G5"], 2496)
        self.assertEqual(by_band["G6"], 2682)
        self.assertEqual(by_band["G7"], 2222)

    def test_11_presets_full_core_and_safe(self):
        rows = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
        core = {r["word"] for r in read_tsv(ROOT / "data" / "cijie_core_content.tsv")}
        expected = {
            "primary_basic": 500, "primary_core": 800,
            "junior_basic": 1600, "junior_core": 1800,
            "senior_compulsory": 2100, "senior_basic": 3000,
            "senior_selective": 3100, "senior_core": 3500,
            "senior_elective": 4200, "cet4_core": 4500, "cet6_core": 6000,
        }
        self.assertEqual(len(SCHOOL_PRESETS), 11)
        for key, target in expected.items():
            sel = select_school_preset(rows, key)
            self.assertEqual(len(sel), target, key)
            self.assertTrue(all(r["word"] in core for r in sel), key)
            self.assertTrue(all(r.get("content_flag", "none") == "none" for r in sel), key)
        for key in ("senior_compulsory", "senior_selective", "senior_elective"):
            self.assertTrue(SCHOOL_PRESETS[key].get("reference"), key)

    def test_pos_corrections(self):
        rows = {r["word"]: r for r in read_tsv(ROOT / "data" / "cijie_lexicon.tsv")}
        fixes = {
            "bare": "adj", "blow": "verb", "boil": "verb", "brave": "adj",
            "bright": "adj", "bye": "interj", "chocolate": "noun", "climb": "verb",
            "cruel": "adj", "dirty": "adj", "dry": "adj", "hello": "interj",
            "hide": "verb", "laugh": "verb", "loud": "adj", "only": "adv",
            "paint": "verb", "play": "verb", "please": "interj", "polite": "adj",
            "pretty": "adj", "quiet": "adj", "rough": "adj", "sharp": "adj",
            "shine": "verb", "shout": "verb", "skate": "verb", "study": "verb",
            "swim": "verb", "talk": "verb", "tall": "adj", "thirsty": "adj",
            "wash": "verb", "watch": "verb", "alight": "verb", "incline": "verb",
            "thence": "adv",
        }
        self.assertEqual(len(fixes), 37)
        for w, p in fixes.items():
            self.assertEqual(rows[w]["pos"], p, w)

    def test_curriculum_alignment_v139(self):
        rep = json.loads((ROOT / "reports" / "v1.18" / "curriculum_alignment_v139.json").read_text(encoding="utf-8"))
        self.assertTrue(rep["ok"])
        self.assertEqual(rep["checks"]["presets_n"], 11)
        self.assertTrue(rep["checks"]["all_selected_equal_target"])
        self.assertTrue(rep["checks"]["core_full_g1_to_g5"])
        self.assertTrue(rep["checks"]["band_difficulty_monotonic_median"])
        self.assertTrue(rep["checks"]["all_presets_core_100"])
        self.assertTrue(rep["checks"]["all_presets_no_flagged"])
        self.assertEqual(rep["checks"]["early_function_words_missing_from_g1"], [])
        self.assertEqual(rep["checks"]["g1_g2_auto_theme_guesses_n"], 0)
        self.assertEqual(rep["checks"]["supplemental_in_g3_to_g5"], 0)
        self.assertEqual(rep["checks"]["core_coverage_by_band"]["G5"], 1.0)

    def test_migration_v138_to_v139(self):
        rep = json.loads((ROOT / "reports" / "v1.18" / "grade_migration_v138_to_v139.json").read_text(encoding="utf-8"))
        self.assertEqual(rep["shared_n"], 15753)
        self.assertEqual(rep["changed_n"], 436)
        self.assertEqual(rep["net_change_by_grade"], {"G3": -59, "G4": 46, "G5": 6, "G6": 2, "G7": 5})


if __name__ == "__main__":
    unittest.main()

