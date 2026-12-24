"""v1.14 回归验收：GAI 学段对齐、中文迁移画像、文本画像、资料生成与许可审计。"""

from __future__ import annotations

import contextlib
import csv
import io
import json
import tempfile
import unittest
from pathlib import Path

import context  # noqa: F401

from cijie.cli import main
from cijie.grade_alignment import DEFAULT_GRADE_QUOTAS, GRADE_BANDS, compute_gai, enrich_rows, grade_summary
from cijie.l2_profile import zh_l2_load
from cijie.materials import select_rows, validate_materials, write_materials
from cijie.provenance import CONTENT_LICENSE, audit_lexicon
from cijie.text_profile import profile_text

ROOT = Path(__file__).resolve().parents[1]


def _row(word, cji, zipf="5.0", concreteness="4", pos="noun", register="everyday", **extra):
    r = {
        "word": word,
        "ipa": extra.pop("ipa", "kæt"),
        "ipa_source": "cmudict_ipa",
        "pos": pos,
        "register": register,
        "concreteness": concreteness,
        "opacity": "",
        "zipf": zipf,
        "stage_code": extra.pop("stage_code", "S1"),
        "stage_name_zh": "萌发阶",
        "cji": str(cji),
        "confidence": "中",
        "evidence_ratio": "0.8",
        "review_status": "auto_assisted_unreviewed",
        "source": "original_curated_v1",
    }
    r.update(extra)
    return r


def run_cli(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


class TestGradeAlignment(unittest.TestCase):
    def test_gai_orders_known_easy_and_hard_words(self):
        easy = compute_gai(_row("cat", 29, zipf="5.5", concreteness="5"))
        hard = compute_gai(_row("ambiguous", 75, zipf="3.5", concreteness="1", pos="adj", register="formal"))
        self.assertLess(easy["gai"], hard["gai"])
        self.assertTrue(0.0 <= easy["gai"] <= 100.0)
        self.assertTrue(0.0 <= hard["gai"] <= 100.0)

    def test_missing_fields_are_reported_not_hidden(self):
        info = compute_gai({"word": "test", "cji": "50"})
        self.assertIn("zipf", info["missing"])
        self.assertIn("concreteness", info["missing"])
        self.assertIn("pos", info["missing"])
        self.assertIn("register", info["missing"])

    def test_quota_assignment_is_complete_and_deterministic(self):
        rows = [
            _row("the", 20, zipf="7.0", pos="art"),
            _row("cat", 30, zipf="5.0", concreteness="5"),
            _row("library", 50, zipf="4.0", concreteness="4"),
            _row("ambiguous", 75, zipf="3.5", concreteness="1", pos="adj", register="formal"),
            _row("ubiquitous", 85, zipf="2.5", concreteness="1", pos="adj", register="academic"),
        ]
        quotas = {"G1": 1, "G2": 1, "G3": 1, "G4": 1, "G5": 1, "G6": 0, "G7": 0}
        a = enrich_rows(rows, quotas=quotas)
        b = enrich_rows(rows, quotas=quotas)
        self.assertEqual([r["grade_band"] for r in a], [r["grade_band"] for r in b])
        self.assertEqual([r["grade_rank"] for r in a], [r["grade_rank"] for r in b])
        self.assertEqual(sum(grade_summary(a)["grade_counts"].values()), len(rows))
        self.assertEqual(a[0]["grade_band"], "G1")  # the
        self.assertEqual(a[-1]["grade_band"], "G5")  # ubiquitous

    def test_default_quotas_match_declared_total(self):
        self.assertEqual(len(GRADE_BANDS), 7)
        self.assertEqual(sum(DEFAULT_GRADE_QUOTAS.values()), 15753)


class TestL2Profile(unittest.TestCase):
    def test_zh_load_phoneme_contrast(self):
        self.assertGreater(zh_l2_load("θriː", "three")["zh_load"], zh_l2_load("kæt", "cat")["zh_load"])
        self.assertGreater(zh_l2_load("vɛri", "very")["zh_load"], zh_l2_load("kæt", "cat")["zh_load"])

    def test_spelling_fallback(self):
        result = zh_l2_load("", "strength")
        self.assertTrue(result["estimated"])
        self.assertGreater(result["zh_load"], 0)


class TestTextProfile(unittest.TestCase):
    def setUp(self):
        self.rows = [
            _row("cat", 29, stage_code="S1", grade_band="G1"),
            _row("library", 50, stage_code="S3", grade_band="G3"),
            _row("ambiguous", 75, stage_code="S5", grade_band="G6"),
        ]

    def test_profile_and_new_words(self):
        result = profile_text(
            "A cat likes the library. An ambiguous idea.", self.rows, known_band="G2"
        )
        self.assertEqual(result["n_tokens"], 8)
        self.assertGreater(result["lexicon_coverage"], 0.0)
        self.assertIn("library", result["new_words"])
        self.assertIn("ambiguous", result["new_words"])
        self.assertIn("likes", result["unknown_words"])

    def test_invalid_known_band(self):
        with self.assertRaises(ValueError):
            profile_text("cat", self.rows, known_band="G9")


class TestMaterials(unittest.TestCase):
    def setUp(self):
        self.rows = [
            _row("cat", 29, stage_code="S1", stage_name_zh="萌发阶", grade_band="G1", grade_band_zh="小学低段", gai="25.0", l2_zh_load="10.0", theme="animals", ipa="kæt"),
            _row("three", 25, stage_code="S1", stage_name_zh="萌发阶", grade_band="G1", grade_band_zh="小学低段", gai="25.4", l2_zh_load="48.0", theme="general", ipa="θriː"),
            _row("ambiguous", 75, stage_code="S5", stage_name_zh="概念阶", grade_band="G7", grade_band_zh="学术与专业拓展", gai="73.0", l2_zh_load="15.0", theme="general", ipa="æmˈbɪɡjuəs"),
        ]

    def test_selection_by_band_and_theme(self):
        band = select_rows(self.rows, band="G1", limit=10)
        self.assertEqual([r["word"] for r in band], ["cat", "three"])
        animal = select_rows(self.rows, theme="animals", limit=10)
        self.assertEqual([r["word"] for r in animal], ["cat"])

    def test_write_and_validate_materials(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "materials"
            manifest = write_materials(self.rows, out, band="G1", title="测试资料")
            self.assertTrue(manifest["checks"]["ok"])
            self.assertEqual(manifest["n_words"], 3)
            self.assertIn(CONTENT_LICENSE, manifest["source_license"])
            self.assertTrue((out / "word_cards.md").exists())
            self.assertTrue((out / "worksheet.md").exists())
            self.assertTrue((out / "answer_key.md").exists())
            checks = validate_materials(out, ["cat", "three", "ambiguous"])
            self.assertTrue(checks["ok"])
            cards = (out / "word_cards.md").read_text(encoding="utf-8")
            self.assertIn("中文母语迁移负荷", cards)
            self.assertIn("θ", cards)


class TestCliAndProvenance(unittest.TestCase):
    def test_grade_map_and_materials_cli(self):
        with tempfile.TemporaryDirectory() as td:
            inp = Path(td) / "lex.tsv"
            rows = [
                _row("cat", 29, stage_code="S1", ipa="kæt"),
                _row("ambiguous", 75, stage_code="S5", pos="adj", register="formal", concreteness="1", ipa="æmˈbɪɡjuəs"),
            ]
            with inp.open("w", encoding="utf-8-sig", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), delimiter="\t")
                w.writeheader()
                w.writerows(rows)
            aligned = Path(td) / "aligned.tsv"
            summary = Path(td) / "summary.json"
            code, out, _ = run_cli("grade-map", "--input", str(inp), "--out", str(aligned), "--summary", str(summary), "--json")
            self.assertEqual(code, 0)
            data = json.loads(out)
            self.assertEqual(data["framework"], "GAI-1.2")
            self.assertEqual(data["n_words"], 2)
            code, _, _ = run_cli("make-materials", "--input", str(aligned), "--out", str(Path(td) / "mat"), "--band", "G1", "--limit", "2", "--json")
            self.assertEqual(code, 0)

    def test_license_audit_actual_lexicon(self):
        report = audit_lexicon(ROOT / "data" / "cijie_lexicon.tsv")
        self.assertTrue(report["ok"])
        self.assertEqual(report["content_license"], CONTENT_LICENSE)
        self.assertEqual(report["n_rows"], 15753)
        self.assertIn("grade_counts", report)
        self.assertFalse(any("espeak_ng_ipa" in w for w in report["warnings"]))
        self.assertIn("misaki_lexicon_ipa", report["ipa_sources"])


if __name__ == "__main__":
    unittest.main()

