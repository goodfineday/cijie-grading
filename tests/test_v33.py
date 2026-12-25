"""v1.30 回归测试：默认词库切换为完全自有的词频画像（摆脱 wordfreq）。"""

from __future__ import annotations

import csv
import json
import sys
import unittest
from pathlib import Path

import cijie
from cijie.core_content import CORE_BY_WORD, CORE_ENTRIES
from cijie.frequency import OWN_FREQUENCY_PROFILE, own_zipf_frequency

ROOT = Path(__file__).resolve().parent.parent


def _lex(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class V130Test(unittest.TestCase):
    def test_version(self):
        self.assertEqual(cijie.__version__, "1.46.0")
        self.assertEqual(cijie.__algorithm_version__, "CGF-1.4")

    def test_default_lexicon_uses_own_frequency(self):
        rows = _lex(ROOT / "data" / "cijie_lexicon.tsv")
        pkg = _lex(ROOT / "src" / "cijie" / "data" / "cijie_lexicon.tsv")
        self.assertEqual(len(rows), 15753)
        self.assertEqual(
            [(r["word"], r["zipf"], r["cji"], r["grade_band"]) for r in rows],
            [(r["word"], r["zipf"], r["cji"], r["grade_band"]) for r in pkg],
        )
        counts = {}
        for r in rows:
            counts[r["grade_band"]] = counts.get(r["grade_band"], 0) + 1
        self.assertEqual(
            counts,
            {"G1": 400, "G2": 400, "G3": 1579, "G4": 1608, "G5": 2496, "G6": 3783, "G7": 5487},
        )
        s = json.loads((ROOT / "reports" / "lexicon_v1" / "summary.json").read_text(encoding="utf-8"))
        self.assertIn("CiJie-Original-Frequency-1.4", s["zipf_source"])
        self.assertNotIn("wordfreq", s["zipf_source"].lower())
        self.assertEqual(s["zipf_map_covered"], 15753)
        self.assertEqual(s["zipf_fallback"], 1.0)
        self.assertEqual(s["n_words"], 15753)

    def test_own_default_report(self):
        r = json.loads((ROOT / "reports" / "v1.18" / "own_default_v130.json").read_text(encoding="utf-8"))
        self.assertEqual(r["decision"], "adopted_as_default")
        f = r["frequency"]
        self.assertEqual(f["name"], "CiJie-Original-Frequency-1.0")  # v1.30 历史快照，保持原样
        self.assertFalse(f["uses_wordfreq"])
        self.assertFalse(f["uses_third_party_frequency_table"])
        self.assertEqual(f["covered_words"], 14743)
        self.assertAlmostEqual(f["coverage_ratio"], 0.9359, places=3)
        self.assertTrue(f["lexicon_root_equals_package"])
        self.assertFalse(f["lexicon_has_wordfreq_column"])
        core = r["core_content"]
        self.assertEqual(core["n_entries"], 8315)  # v1.30 历史审计快照，保持原样
        self.assertEqual(core["coverage_by_current_band"]["G1"], 1.0)
        self.assertEqual(core["coverage_by_current_band"]["G2"], 1.0)
        aoa = r["external_aoa"]
        self.assertGreaterEqual(aoa["own_frequency_spearman"], 0.40)
        self.assertLess(aoa["delta_vs_archived_baseline"], 0)
        self.assertTrue(r["known_limitations"])

    def test_frequency_module_reads_own_lexicon(self):
        self.assertAlmostEqual(own_zipf_frequency("apple"), 4.54, places=2)
        self.assertIsNone(own_zipf_frequency("zzzznotaword"))

    def test_build_requires_own_zipf_map(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        import build_lexicon  # noqa: E402

        with self.assertRaises(RuntimeError):
            build_lexicon.build_lexicon(["cat"], samples=1, seed=1, zipf_map={})

    def test_core_g1_g2_full_after_switch(self):
        self.assertEqual(len(CORE_ENTRIES), 11387)
        rows = _lex(ROOT / "data" / "cijie_lexicon.tsv")
        for band in ("G1", "G2"):
            for row in rows:
                if row["grade_band"] == band:
                    self.assertIn(row["word"], CORE_BY_WORD, row["word"])
        for w in ("beach", "canteen"):
            e = CORE_BY_WORD[w]
            self.assertEqual(e["grade_band"], "G2")
            self.assertTrue(e["meaning_zh"])
            self.assertIn(w, e["example_original"].lower())


if __name__ == "__main__":
    unittest.main()

