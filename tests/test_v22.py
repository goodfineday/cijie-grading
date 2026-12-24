"""v1.18 回归测试：儿童适龄、词性修正、敏感词派生、绝对 level 与学段预设。"""

import csv
import json
import tempfile
import unittest
from pathlib import Path

from cijie.child_language import CHILD_CORE_WORDS, EARLY_CORE_WORDS, child_suitability
from cijie.cli import main
from cijie.grade_alignment import (
    DEFAULT_GRADE_QUOTAS,
    FRAMEWORK,
    LEVEL_CUTS,
    SCHOOL_PRESETS,
    difficulty_level,
    select_school_preset,
)
from cijie.maturity import sensitivity_flag
from cijie.pos_review_v118 import POS_FIXES

ROOT = Path(__file__).resolve().parent.parent
LEX = ROOT / "data" / "cijie_lexicon.tsv"


def _rows():
    with LEX.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class TestChildBandsV118(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = _rows()
        cls.by_word = {r["word"]: r for r in cls.rows}

    def test_g1_is_child_appropriate(self):
        g1 = [r for r in self.rows if r["grade_band"] == "G1"]
        self.assertEqual(len(g1), 400)
        words = {r["word"] for r in g1}
        for w in ("red", "blue", "green", "yellow", "black", "pink", "apple", "egg", "rice", "bread", "sister", "brother", "read", "write", "draw", "run", "jump", "swim"):
            self.assertIn(w, words)
        for w in ("beer", "access", "debt", "attack", "battle", "evil", "career", "market", "region", "growth"):
            self.assertNotIn(w, words)
        self.assertTrue(all(r["content_flag"] == "none" for r in g1))
        self.assertTrue(all(r["child_eligible"] == "1" for r in g1))

    def test_g2_is_child_pool_only(self):
        g2 = [r for r in self.rows if r["grade_band"] == "G2"]
        self.assertGreaterEqual(len(g2), 250)
        self.assertLessEqual(len(g2), 400)
        self.assertTrue(all(r["child_tier"] in {"0", "1", "2"} for r in g2))
        self.assertTrue(all(r["content_flag"] == "none" for r in g2))

    def test_g1_g2_original_core_full(self):
        from cijie.core_content import core_for_word

        for code in ("G1", "G2"):
            sub = [r for r in self.rows if r["grade_band"] == code]
            self.assertEqual([r["word"] for r in sub if core_for_word(r["word"]) is None], [])

    def test_child_pool_layers(self):
        self.assertGreaterEqual(len(EARLY_CORE_WORDS), 200)
        self.assertGreaterEqual(len(CHILD_CORE_WORDS), 400)
        bad = child_suitability({"word": "beer", "pos": "noun", "theme": "food", "concreteness": "5", "zipf": "5", "content_flag": "high"})
        self.assertFalse(bad["eligible"])


class TestPosAndMaturityV118(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.by_word = {r["word"]: r for r in _rows()}

    def test_known_pos_fixes(self):
        expected = {
            "children": "noun", "grandchildren": "noun", "moment": "noun", "awful": "adj",
            "naive": "adj", "pious": "adj", "waive": "verb", "lily": "noun", "abdomen": "noun",
            "oxygen": "noun", "attack": "verb", "grandma": "noun", "glasses": "noun", "rainy": "adj",
        }
        for w, pos in expected.items():
            self.assertEqual(self.by_word[w]["pos"], pos, w)
        self.assertIn("noun", self.by_word["attack"]["pos_secondary"])

    def test_content_flags_with_inflections(self):
        for w in ("beer", "cigarette", "cigarettes", "smoking", "killers", "deaths", "guns", "wars", "drugs"):
            self.assertIn(sensitivity_flag(w), {"medium", "high"}, w)
        for w in ("attack", "battle", "pregnant", "pregnancy", "gamble", "gambling", "smoke", "gun"):
            self.assertIn(sensitivity_flag(w), {"medium", "high"}, w)
        self.assertEqual(sensitivity_flag("bar"), "none")

    def test_high_bands_floor(self):
        flags = {r["grade_band"]: r["content_flag"] for r in self.by_word.values()}
        for r in self.by_word.values():
            if r["content_flag"] == "high":
                self.assertIn(r["grade_band"], {"G5", "G6", "G7"}, r["word"])
            elif r["content_flag"] == "medium":
                self.assertIn(r["grade_band"], {"G4", "G5", "G6", "G7"}, r["word"])


class TestLevelsAndPresetsV118(unittest.TestCase):
    def test_level_cuts(self):
        self.assertEqual(FRAMEWORK, "GAI-1.2")
        self.assertEqual(difficulty_level(31.9), 1)
        self.assertEqual(difficulty_level(32.0), 2)
        self.assertEqual(difficulty_level(99.0), 7)
        self.assertEqual(len(LEVEL_CUTS), 6)

    def test_quota_total(self):
        self.assertEqual(sum(DEFAULT_GRADE_QUOTAS.values()), 15753)

    def test_school_presets(self):
        rows = _rows()
        for key, cfg in SCHOOL_PRESETS.items():
            picked = select_school_preset(rows, key)
            self.assertLessEqual(len(picked), cfg["target"])
            self.assertGreater(len(picked), 0)
            self.assertTrue(all(r["content_flag"] not in cfg["exclude_flags"] for r in picked))
        primary = select_school_preset(rows, "primary_core")
        self.assertEqual(len(primary), 800)
        self.assertTrue(all(r["grade_band"] in {"G1", "G2", "G3"} for r in primary))

    def test_school_presets_cli(self):
        with tempfile.TemporaryDirectory() as td:
            inp = Path(td) / "in.tsv"
            rows = _rows()[:120]
            with inp.open("w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), delimiter="\t")
                w.writeheader()
                w.writerows(rows)
            outdir = Path(td) / "presets"
            code = main(["school-presets", "--input", str(inp), "--preset", "primary_core", "--out-dir", str(outdir)])
            self.assertEqual(code, 0)
            self.assertTrue((outdir / "primary_core.tsv").exists())


if __name__ == "__main__":
    unittest.main()

