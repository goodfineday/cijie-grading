import csv
import json
import tempfile
import unittest
from pathlib import Path

from cijie.cli import build_parser
from cijie.core_content import CORE_ENTRIES, core_coverage, core_for_word
from cijie.external_validation import evaluate_l2aoa_external, spearman
from cijie.passages import TEXTS, build_passages
from cijie.provenance import audit_lexicon
from cijie.themes import THEME_WORDS, theme_counts, theme_for_word

ROOT = Path(__file__).resolve().parent.parent
LEX = ROOT / "data" / "cijie_lexicon.tsv"


def _lex_rows():
    with LEX.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class TestCoreContentV116(unittest.TestCase):
    def test_g1_full_coverage(self):
        rows = _lex_rows()
        g1 = {r["word"] for r in rows if r["grade_band"] == "G1"}
        self.assertEqual(len(g1), 400)
        missing = sorted(w for w in g1 if core_for_word(w) is None)
        self.assertEqual(missing, [])
        self.assertEqual(len(CORE_ENTRIES), 8233)
        g2 = {r["word"] for r in rows if r["grade_band"] == "G2"}
        self.assertGreaterEqual(len(g2), 250)
        self.assertEqual(sorted(w for w in g2 if core_for_word(w) is None), [])

    def test_core_entries_original_fields(self):
        for entry in CORE_ENTRIES:
            self.assertTrue(entry["meaning_zh"].strip())
            self.assertTrue(entry["example_original"].strip())
            self.assertGreaterEqual(len(entry["example_original"].split()), 4)
            self.assertIn(entry["grade_band"], {"G1", "G2", "G3", "G4", "G5", "G6", "G7"})

    def test_core_summary(self):
        stats = core_coverage(_lex_rows())
        self.assertEqual(stats["core_entries"], len(CORE_ENTRIES))
        self.assertEqual(stats["core_in_lexicon"], len(CORE_ENTRIES))


class TestThemesV116(unittest.TestCase):
    def test_theme_count_and_coverage(self):
        self.assertGreaterEqual(len(THEME_WORDS), 41)
        rows = _lex_rows()
        counts = theme_counts([r["word"] for r in rows])
        covered = sum(v for k, v in counts.items() if k != "general")
        self.assertGreaterEqual(covered, 4000)
        self.assertGreaterEqual(covered / len(rows), 0.25)

    def test_education_not_collapsed(self):
        rows = _lex_rows()
        counts = theme_counts([r["word"] for r in rows])
        self.assertGreaterEqual(counts.get("education", 0), 20)
        self.assertEqual(theme_for_word("educational"), "education")
        self.assertEqual(theme_for_word("school"), "school")
        self.assertEqual(theme_for_word("teacher"), "school")

    def test_stored_theme_matches_function(self):
        rows = _lex_rows()
        # 抽样检查词库 theme 列已刷新，而不是旧版 general 残留。
        sample = [r for r in rows if r["word"] in ("educational", "school", "photosynthesis", "harvest")]
        for row in sample:
            self.assertEqual(row["theme"], theme_for_word(row["word"]))


class TestPassagesV116(unittest.TestCase):
    def test_library_shape(self):
        self.assertEqual(len(TEXTS), 18)
        bands = {t["grade_band"] for t in TEXTS}
        kinds = {t["kind"] for t in TEXTS}
        self.assertEqual(bands, {"G1", "G2", "G3", "G4", "G5", "G6"})
        self.assertEqual(kinds, {"passage", "dialogue", "listening"})
        for t in TEXTS:
            self.assertTrue(t["text"].strip())
            self.assertGreaterEqual(len(t["questions"]), 2)
            for q in t["questions"]:
                self.assertTrue(q["q"].strip() and q["answer"].strip())

    def test_build_passages(self):
        with tempfile.TemporaryDirectory() as td:
            manifest = build_passages(td, LEX, grade_band="G1")
            self.assertEqual(manifest["n_texts"], 3)
            self.assertEqual(manifest["content_license"], "CiJie-Original-Content-1.0")
            self.assertTrue((Path(td) / "manifest.json").exists())
            for item in manifest["items"]:
                self.assertTrue((Path(td) / item["file"]).exists())
                self.assertGreater(item["stats"]["word_tokens"], 20)
                self.assertGreaterEqual(item["stats"]["lexicon_coverage"], 0.7)

    def test_cli_parser_has_v116_commands(self):
        parser = build_parser()
        for cmd in ("make-passages", "external-validation"):
            args = parser.parse_args([cmd, *([] if cmd != "external-validation" else ["--aoa-xlsx", "x.xlsx"])])
            self.assertEqual(args.command, cmd)


class TestG2PAndProvenanceV116(unittest.TestCase):
    def test_no_espeak_and_ipa_complete(self):
        rows = _lex_rows()
        self.assertTrue(all((r["ipa"] or "").strip() for r in rows))
        self.assertFalse(any("espeak" in (r["ipa_source"] or "").lower() for r in rows))
        sources = {r["ipa_source"] for r in rows}
        self.assertIn("misaki_lexicon_ipa", sources)
        self.assertIn("cijie_morph_ipa", sources)
        self.assertIn("cijie_rule_ipa", sources)

    def test_license_audit_no_espeak_warning(self):
        report = audit_lexicon(LEX)
        self.assertTrue(report["ok"])
        self.assertFalse(any("espeak" in w.lower() for w in report["warnings"]))
        self.assertNotIn("espeak_ng_ipa", report["ipa_sources"])
        self.assertIn("misaki_lexicon_ipa", report["ipa_sources"])
        ledger_ids = {x["id"] for x in report["source_ledger"]}
        self.assertIn("external_l2aoa_norm", ledger_ids)
        self.assertIn("original_passages", ledger_ids)


class TestExternalCriterionV116(unittest.TestCase):
    def test_spearman_direction(self):
        self.assertAlmostEqual(spearman([1, 2, 3, 4], [1, 2, 3, 4]), 1.0)
        self.assertAlmostEqual(spearman([1, 2, 3, 4], [4, 3, 2, 1]), -1.0)

    def test_evaluate_on_synthetic_subset(self):
        rows = sorted(_lex_rows(), key=lambda r: float(r["cji"]))[:24]
        records = []
        for i, row in enumerate(rows):
            records.append(
                {
                    "word": row["word"],
                    "l2_aoa": 10.0 + i * 0.2,
                    "l2_familiarity": 7.0 - i * 0.1,
                    "l2_concreteness": 4.0,
                }
            )
        report = evaluate_l2aoa_external(rows, records, n_boot=50, seed=7)
        self.assertEqual(report["n_matched"], 24)
        self.assertTrue(report["is_real_human_data"])
        self.assertTrue(report["aggregation_only"])
        self.assertFalse(report["raw_data_redistributed"])
        self.assertGreater(report["spearman_l2aoa_vs_cji"], 0.8)

    def test_report_if_present(self):
        p = ROOT / "reports" / "v1.16" / "external_aoa_validation.json"
        if not p.exists():
            self.skipTest("外部效标报告尚未生成")
        report = json.loads(p.read_text(encoding="utf-8"))
        self.assertEqual(report["n_matched"], 1714)
        self.assertLess(report["sanity_check_spearman_aoa_vs_familiarity"], -0.7)
        self.assertEqual(report["evidence_type"], "human_external_criterion_l2_aoa")
        self.assertFalse(report["official_curriculum_alignment"])
        self.assertFalse(report["raw_data_redistributed"])


if __name__ == "__main__":
    unittest.main()


