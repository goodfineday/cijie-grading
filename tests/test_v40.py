"""v1.37 回归测试：8 档学段量级预设、补充词证据地板、G1–G4 核心 100% 与词性修正。"""

from __future__ import annotations

import csv
import json
import unittest
from collections import Counter
from pathlib import Path

import cijie
from cijie.grade_alignment import SCHOOL_PRESETS, evidence_band_floor

ROOT = Path(__file__).resolve().parent.parent


def read_tsv(p: Path):
    with p.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class V137Test(unittest.TestCase):
    def test_version(self):
        self.assertEqual(cijie.__version__, "1.46.0")
        self.assertEqual(cijie.__algorithm_version__, "CGF-1.4")

    def test_grade_bands_and_evidence_floor(self):
        rows = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
        self.assertEqual(
            Counter(r["grade_band"] for r in rows),
            {"G1": 400, "G2": 400, "G3": 1579, "G4": 1608, "G5": 2496, "G6": 3783, "G7": 5487},
        )
        self.assertEqual(evidence_band_floor({"frequency_evidence": "supplemental_corpus"}), 6)
        self.assertEqual(evidence_band_floor({"frequency_evidence": "corpus_measured"}), 1)
        bad = [r["word"] for r in rows if r["frequency_evidence"] == "supplemental_corpus" and r["grade_band"] in ("G3", "G4", "G5")]
        self.assertEqual(bad, [])
        # v1.39 起 G1/G2 只取显式儿童清单（不再使用自动主题猜测），因此没有补充词进入 G1/G2
        child_supp = [r["word"] for r in rows if r["frequency_evidence"] == "supplemental_corpus" and r["grade_band"] in ("G1", "G2")]
        self.assertEqual(child_supp, [])

    def test_pos_corrections(self):
        rows = {r["word"]: r for r in read_tsv(ROOT / "data" / "cijie_lexicon.tsv")}
        for w, p in {"furnish": "verb", "cunning": "adj", "aglow": "adj", "bleat": "verb", "jeer": "verb", "abrade": "verb"}.items():
            self.assertEqual(rows[w]["pos"], p, w)

    def test_core_coverage_g1_to_g4_full(self):
        lex = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
        core = read_tsv(ROOT / "data" / "cijie_core_content.tsv")
        core_words = {r["word"] for r in core}
        self.assertEqual(len(core), 11387)
        self.assertEqual(len(core_words), 11387)
        for g in ("G1", "G2", "G3", "G4"):
            words = [r["word"] for r in lex if r["grade_band"] == g]
            self.assertTrue(all(w in core_words for w in words), g)
        by_band = Counter(r["grade_band"] for r in core)
        self.assertEqual(by_band["G3"], 1579)
        self.assertEqual(by_band["G4"], 1608)
        for w in ("furnish", "gallant", "mallow", "aglow", "inquire", "wigwam"):
            self.assertIn(w, core_words)

    def test_curriculum_alignment_v137(self):
        rep = json.loads((ROOT / "reports" / "v1.18" / "curriculum_alignment_v137.json").read_text(encoding="utf-8"))
        self.assertTrue(rep["ok"])
        self.assertEqual(len(SCHOOL_PRESETS), 11)
        p = rep["presets"]
        self.assertEqual(p["primary_basic"]["selected"], 500)
        self.assertEqual(p["primary_basic"]["grade_counts"], {"G1": 400, "G2": 100})
        self.assertEqual(p["primary_basic"]["core_coverage"], 1.0)
        self.assertEqual(p["primary_core"]["selected"], 800)
        self.assertEqual(p["primary_core"]["grade_counts"], {"G1": 400, "G2": 400})
        self.assertEqual(p["junior_basic"]["selected"], 1600)
        self.assertEqual(p["junior_basic"]["core_coverage"], 1.0)
        self.assertEqual(p["junior_core"]["selected"], 1800)
        self.assertEqual(p["senior_basic"]["selected"], 3000)
        self.assertEqual(p["senior_core"]["selected"], 3500)
        self.assertEqual(p["cet4_core"]["selected"], 4500)
        self.assertEqual(p["cet6_core"]["selected"], 6000)
        self.assertTrue(rep["checks"]["core_full_g1_to_g4"])
        self.assertTrue(rep["checks"]["difficulty_monotonic_g3_to_g7"])
        self.assertEqual(rep["checks"]["supplemental_in_g3_to_g5"], 0)

    def test_migration_v136_to_v137(self):
        rep = json.loads((ROOT / "reports" / "v1.18" / "grade_migration_v136_to_v137.json").read_text(encoding="utf-8"))
        self.assertEqual(rep["shared_n"], 15753)
        self.assertEqual(rep["changed_n"], 171)
        self.assertEqual(rep["net_change_by_grade"], {"G3": 0, "G4": -45, "G5": -121, "G6": 166})


if __name__ == "__main__":
    unittest.main()

