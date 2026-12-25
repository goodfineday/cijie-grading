"""v1.22 回归测试：词族结构、元数据补强、内容覆盖与版本号。"""

from __future__ import annotations

import csv
import unittest
from pathlib import Path

import cijie
from cijie.entry_structure import classify_lexicon, structure_summary
from cijie.metadata_v122 import estimate_opacity, infer_register, infer_themes

ROOT = Path(__file__).resolve().parent.parent
LEX = ROOT / "data" / "cijie_lexicon.tsv"


class V122Test(unittest.TestCase):
    def test_version(self):
        self.assertEqual(cijie.__version__, "1.46.0")
        self.assertEqual(cijie.__algorithm_version__, "CGF-1.4")

    def test_entry_structure_basic(self):
        rows = [
            {"word": "teach", "pos": "verb"},
            {"word": "teacher", "pos": "noun"},
            {"word": "walk", "pos": "verb"},
            {"word": "walked", "pos": "verb"},
            {"word": "paris", "pos": "noun"},
        ]
        st = classify_lexicon(rows)
        self.assertEqual(st["teacher"]["entry_type"], "derived")
        self.assertEqual(st["teacher"]["word_family_id"], "teach")
        self.assertEqual(st["walked"]["entry_type"], "inflected")
        self.assertEqual(st["walked"]["lemma"], "walk")
        self.assertEqual(st["paris"]["entry_type"], "proper_name")
        summary = structure_summary(rows)
        self.assertEqual(summary["n_entries"], 5)
        self.assertGreaterEqual(summary["n_word_families"], 2)

    def test_metadata_inference(self):
        reg = infer_register("although", "conj", 4.9, "general", "")
        self.assertEqual(reg["register_est"], "everyday")
        self.assertIn("register_method", reg)
        th = infer_themes("teacher", "school", "teach")
        self.assertIn("school", th["themes"])
        op = estimate_opacity("interesting", "adj", "school")
        self.assertIn("opacity_est", op)
        self.assertEqual(op["opacity_method"], "v122_morph_opaque")

    def test_new_lexicon_columns_and_coverage(self):
        self.assertTrue(LEX.exists())
        with LEX.open("r", encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        self.assertEqual(len(rows), 15753)
        for col in ("entry_type", "word_family_id", "family_method", "family_size", "register_est", "themes", "opacity_est"):
            self.assertIn(col, rows[0])
        g4 = [r for r in rows if r["grade_band"] == "G4"]
        g5 = [r for r in rows if r["grade_band"] == "G5"]
        self.assertEqual(len(g4), 1608)
        self.assertEqual(len(g5), 2496)
        from cijie.core_content import CORE_BY_WORD
        self.assertGreaterEqual(sum(1 for r in g4 if r["word"] in CORE_BY_WORD) / len(g4), 0.94)  # v1.32 学段迁移后 94.75%
        self.assertGreaterEqual(sum(1 for r in g5 if r["word"] in CORE_BY_WORD), 2000)
        self.assertTrue(all(r["register_est"] for r in rows))
        self.assertTrue(all(r["opacity_est"] for r in rows))
        # 词族 ID 示例：teach / teacher 同族
        by = {r["word"]: r for r in rows}
        if "teach" in by and "teacher" in by:
            self.assertEqual(by["teacher"]["word_family_id"], by["teach"]["word_family_id"])


if __name__ == "__main__":
    unittest.main()




