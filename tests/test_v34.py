"""v1.31 回归测试：NOTICE/打包、zipf_source 透明度、学段迁移、内容扩充与复现脚本。"""

from __future__ import annotations

import csv
import json
import unittest
from collections import Counter
from pathlib import Path

import cijie
from cijie.core_content import CORE_BY_WORD, CORE_ENTRIES
from cijie.provenance import audit_lexicon
from cijie.senses_phrases import PHRASE_BY_TEXT, SENSE_ENTRIES, PHRASE_ENTRIES, senses_for_word

ROOT = Path(__file__).resolve().parent.parent


def _lex(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class V131Test(unittest.TestCase):
    def test_version(self):
        self.assertEqual(cijie.__version__, "1.32.0")
        self.assertEqual(cijie.__algorithm_version__, "CGF-1.4")

    def test_zipf_source_column_and_values(self):
        rows = _lex(ROOT / "data" / "cijie_lexicon.tsv")
        pkg = _lex(ROOT / "src" / "cijie" / "data" / "cijie_lexicon.tsv")
        self.assertEqual(len(rows), 15753)
        self.assertEqual(len(rows[0]), 60)
        self.assertIn("zipf_source", rows[0])
        self.assertEqual(
            [(r["word"], r["zipf"], r["zipf_source"], r["cji"], r["grade_band"]) for r in rows],
            [(r["word"], r["zipf"], r["zipf_source"], r["cji"], r["grade_band"]) for r in pkg],
        )
        src = Counter(r["zipf_source"] for r in rows)
        self.assertEqual(src, {"own_profile": 14743, "own_modern_supplement": 222, "own_morph_backoff": 526, "fallback_1": 262})
        for r in rows:
            if r["zipf_source"] == "fallback_1":
                self.assertEqual(r["zipf"], "1.00")
        self.assertFalse(any("wordfreq" in k.lower() for k in rows[0]))

    def test_notice_file_and_audit(self):
        root_notice = ROOT / "NOTICE"
        pkg_notice = ROOT / "src" / "cijie" / "NOTICE"
        self.assertTrue(root_notice.exists())
        self.assertTrue(pkg_notice.exists())
        self.assertEqual(root_notice.read_bytes(), pkg_notice.read_bytes())
        text = root_notice.read_text(encoding="utf-8")
        for needle in ("CiJie-Original-Content-1.0", "CiJie-Original-Frequency-1.1", "Carnegie Mellon", "Apache License", "CC BY 4.0"):
            self.assertIn(needle, text)
        audit = audit_lexicon(ROOT / "data" / "cijie_lexicon.tsv")
        self.assertTrue(audit["ok"])
        self.assertTrue(audit["notice_present"])
        self.assertEqual(audit["zipf_sources"], {"own_profile": 14743, "own_modern_supplement": 222, "own_morph_backoff": 526, "fallback_1": 262})

    def test_core_content_v131_expansion(self):
        self.assertEqual(len(CORE_ENTRIES), 8855)
        self.assertEqual(len({e["word"] for e in CORE_ENTRIES}), 8855)
        counts = Counter(e["grade_band"] for e in CORE_ENTRIES)
        self.assertEqual(counts["G5"], 2151)
        self.assertEqual(counts["G6"], 1524)
        self.assertEqual(counts["G7"], 1047)
        for w, band in (("evidently", "G5"), ("accompany", "G6"), ("picturesque", "G7")):
            e = CORE_BY_WORD[w]
            self.assertEqual(e["grade_band"], band)
            self.assertTrue(e["meaning_zh"])
            self.assertIn(w, e["example_original"].lower())

    def test_senses_and_phrases_v131(self):
        self.assertEqual(len(SENSE_ENTRIES), 236)
        self.assertEqual(len(PHRASE_ENTRIES), 309)
        self.assertEqual(len({e["sense_id"] for e in SENSE_ENTRIES}), 236)
        self.assertEqual(len({e["phrase"] for e in PHRASE_ENTRIES}), 309)
        self.assertEqual({e["meaning_zh"] for e in senses_for_word("bark")}, {"树皮", "（狗）叫"})
        self.assertIn("account for", PHRASE_BY_TEXT)
        self.assertIn("make up for", PHRASE_BY_TEXT)
        for w in ("fan", "match", "spring", "fly"):
            self.assertEqual(len(senses_for_word(w)), 2, w)

    def test_migration_and_v131_reports(self):
        mig = json.loads((ROOT / "reports" / "v1.18" / "grade_migration_v129_to_v130.json").read_text(encoding="utf-8"))
        self.assertEqual(mig["changed_n"], 5176)
        with (ROOT / "reports" / "v1.18" / "grade_migration_v129_to_v130.tsv").open("r", encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        self.assertEqual(len(rows), 5176)
        self.assertEqual(list(rows[0].keys()), ["word", "old_grade", "new_grade", "changed"])
        rep = json.loads((ROOT / "reports" / "v1.18" / "own_default_v131.json").read_text(encoding="utf-8"))
        self.assertEqual(rep["release"], "v1.31.0")
        self.assertTrue(rep["license_audit"]["notice_present"])
        self.assertEqual(rep["frequency"]["lexicon_columns"], 57)
        self.assertAlmostEqual(rep["core_content"]["coverage_by_current_band"]["G5"], 0.8232, places=3)
        self.assertEqual(rep["senses_phrases"]["sense_rows"], 132)

    def test_reproducibility_inputs(self):
        self.assertTrue((ROOT / "scripts" / "download_pd_corpus_v131.py").exists())
        kids = (ROOT / "data" / "own_corpus" / "own_pd_kids_ids_v129.txt").read_text(encoding="ascii").splitlines()
        self.assertEqual(len([k for k in kids if k.strip()]), 419)
        audit = json.loads((ROOT / "reports" / "v1.18" / "license_audit_v131.json").read_text(encoding="utf-8"))
        self.assertTrue(audit["notice_present"])


if __name__ == "__main__":
    unittest.main()