import csv
import json
import math
import random
import tempfile
import unittest
from pathlib import Path

from cijie.ai_validation import EXTERNAL_VALIDITY, LABEL, run_ai_validation
from cijie.feedback import analyze_feedback, validate_response_log, write_feedback_report
from cijie.core_content import CORE_ENTRIES, core_for_word
from cijie.grade_alignment import assign_grade_bands
from cijie.lemmatize import candidate_lemmas, lemma_form
from cijie.materials import select_rows, write_materials
from cijie.maturity import sensitivity_flag
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES, phrase_for_text, senses_for_word
from cijie.text_profile import profile_text
from cijie.themes import THEME_WORDS


def _row(word, band, cji=50.0, gai=50.0, stage="S3"):
    return {
        "word": word,
        "ipa": "kæt",
        "ipa_source": "cmudict_ipa",
        "pos": "noun",
        "register": "everyday",
        "concreteness": "4.0",
        "opacity": "0.1",
        "zipf": "5.0",
        "stage_code": stage,
        "stage_name_zh": "发展阶",
        "cji": str(cji),
        "gai": str(gai),
        "grade_band": band,
        "grade_band_zh": "测试学段",
        "gai_ease": "0.5",
        "l2_zh_load": "20.0",
        "theme": "general",
        "confidence": "中",
        "evidence_ratio": "0.8",
        "review_status": "auto_assisted_unreviewed",
        "source": "test",
    }


class TestLemmatize(unittest.TestCase):
    def test_irregular_and_regular(self):
        self.assertEqual(lemma_form("children"), "child")
        self.assertEqual(lemma_form("went"), "go")
        self.assertEqual(lemma_form("running"), "run")
        self.assertEqual(lemma_form("making"), "make")
        self.assertEqual(lemma_form("studies"), "study")
        self.assertIn("like", candidate_lemmas("likes"))

    def test_profile_uses_lemmas(self):
        rows = [
            _row("like", "G1", cji=30, stage="S1"),
            _row("child", "G2", cji=40, stage="S2"),
            _row("run", "G2", cji=42, stage="S2"),
        ]
        result = profile_text("Children like running.", rows)
        self.assertEqual(result["unknown_words"], [])
        self.assertEqual(result["n_known_tokens"], 3)
        self.assertGreaterEqual(result["n_lemmatized_tokens"], 2)


class TestCoreContent(unittest.TestCase):
    def test_core_and_senses(self):
        self.assertGreaterEqual(len(CORE_ENTRIES), 150)
        self.assertEqual(core_for_word("apple")["meaning_zh"], "苹果")
        self.assertEqual(len(senses_for_word("bank")), 2)
        self.assertEqual(phrase_for_text("look after")["meaning_zh"], "照看；照顾")
        self.assertGreaterEqual(len(SENSE_ENTRIES), 30)
        self.assertGreaterEqual(len(PHRASE_ENTRIES), 30)
        self.assertGreaterEqual(len(THEME_WORDS), 20)

    def test_materials_fill_original_gloss_and_example(self):
        rows = [_row("cat", "G1", cji=29, stage="S1")]
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "materials"
            manifest = write_materials(rows, out, band="G1")
            self.assertTrue(manifest["checks"]["ok"])
            self.assertEqual(manifest["n_core_glossed"], 1)
            self.assertEqual(manifest["n_original_examples"], 1)
            cards = (out / "word_cards.md").read_text(encoding="utf-8")
            self.assertIn("中文释义：猫", cards)
            self.assertIn("原创例句：The cat sleeps", cards)

    def test_materials_exclude_filters(self):
        rows = [
            _row("cat", "G1", stage="S1"),
            {**_row("rareword", "G7", stage="S6"), "ipa_source": "espeak_ng_ipa", "content_flag": "none"},
            {**_row("dead", "G7", stage="S6"), "content_flag": "high"},
        ]
        self.assertEqual([r["word"] for r in select_rows(rows, exclude_espeak=True)], ["cat", "dead"])
        self.assertEqual([r["word"] for r in select_rows(rows, exclude_flagged=True)], ["cat", "rareword"])
        self.assertEqual([r["word"] for r in select_rows(rows, exclude_espeak=True, exclude_flagged=True)], ["cat"])


class TestMaturityAndGrades(unittest.TestCase):
    def test_sensitive_word_deferred(self):
        self.assertEqual(sensitivity_flag("death"), "high")
        self.assertEqual(sensitivity_flag("cat"), "none")
        rows = [
            {"word": "apple", "gai": "50.0", "zipf": "5.0", "content_flag": "none"},
            {"word": "death", "gai": "10.0", "zipf": "6.0", "content_flag": "high"},
        ]
        out = assign_grade_bands(rows, quotas=[1, 1, 0, 0, 0, 0, 0])
        by_word = {r["word"]: r["grade_band"] for r in out}
        self.assertEqual(by_word["apple"], "G1")
        self.assertEqual(by_word["death"], "G2")


class TestAIValidation(unittest.TestCase):
    def _rows(self):
        out = []
        for b_idx, band in enumerate(("G1", "G2", "G3", "G4", "G5", "G6", "G7"), start=1):
            for j in range(12):
                word = f"word{b_idx}{j:02d}"
                out.append(
                    {
                        "word": word,
                        "stage_code": f"S{min(6, max(1, b_idx))}",
                        "cji": str(20 + b_idx * 9 + j * 0.3),
                        "gai": str(15 + b_idx * 9 + j * 0.2),
                        "grade_band": band,
                        "zipf": str(7.0 - b_idx * 0.5 - j * 0.05),
                        "concreteness": str(5.0 - b_idx * 0.3 - j * 0.02),
                        "pos": "noun" if j % 3 else "adj",
                        "register": "everyday" if b_idx <= 3 else "academic",
                        "l2_zh_load": str(20 + b_idx * 4 + j),
                    }
                )
        return out

    def test_run_ai_validation_outputs_and_labels(self):
        rows = self._rows()
        with tempfile.TemporaryDirectory() as td:
            report = run_ai_validation(
                rows, td, seed=7, n_words=70, n_raters=3, items_per_band=3, students_per_band=8
            )
            self.assertEqual(report["label"], LABEL)
            self.assertFalse(report["external_validity"])
            self.assertFalse(EXTERNAL_VALIDITY)
            self.assertTrue((Path(td) / "ai_validation.json").exists())
            with (Path(td) / "ai_teacher_ratings.csv").open(encoding="utf-8-sig") as fh:
                teacher_rows = list(csv.DictReader(fh))
            self.assertEqual(len(teacher_rows), 70)
            with (Path(td) / "ai_student_responses.csv").open(encoding="utf-8-sig") as fh:
                student_rows = list(csv.DictReader(fh))
            self.assertEqual(len(student_rows), 56)
            self.assertIn("rater1_stage", teacher_rows[0])
            self.assertGreater(len(student_rows[0]), 4)
            self.assertIn("converged", report["student_pilot"])

    def test_deterministic(self):
        rows = self._rows()
        with tempfile.TemporaryDirectory() as td:
            a = run_ai_validation(rows, Path(td) / "a", seed=11, n_words=35, items_per_band=3, students_per_band=8)
            b = run_ai_validation(rows, Path(td) / "b", seed=11, n_words=35, items_per_band=3, students_per_band=8)
            self.assertEqual(a["teacher_blind_rating"], b["teacher_blind_rating"])
            self.assertEqual(a["student_pilot"], b["student_pilot"])


class TestFeedbackLoop(unittest.TestCase):
    def _log(self):
        rng = random.Random(7)
        rows = []
        items = ("apple", "book", "river", "science", "theory", "ambiguous")
        for p in range(24):
            ability = -1.2 + 2.4 * p / 23.0
            for j, item in enumerate(items):
                difficulty = -1.0 + 2.0 * j / 5.0
                prob = 1.0 / (1.0 + math.exp(-(ability - difficulty)))
                correct = 1 if rng.random() < prob else 0
                rows.append({"participant_id": f"anon_{p:02d}", "item_id": item, "correct": str(correct)})
        return rows

    def test_validation_and_report(self):
        rows = self._log()
        self.assertTrue(validate_response_log(rows)["ok"])
        report = analyze_feedback(rows)
        self.assertTrue(report["ok"])
        self.assertEqual(report["n_participants"], 24)
        self.assertEqual(report["n_items"], 6)
        self.assertGreaterEqual(report["n_fitted_items"], 4)

    def test_pii_rejected(self):
        rows = [{"participant_id": "13800138000", "item_id": "apple", "correct": "1"}]
        result = validate_response_log(rows)
        self.assertFalse(result["ok"])
        self.assertTrue(any("疑似" in e for e in result["errors"]))

    def test_write_report(self):
        with tempfile.TemporaryDirectory() as td:
            log = Path(td) / "responses.csv"
            with log.open("w", encoding="utf-8", newline="") as fh:
                writer = csv.DictWriter(fh, fieldnames=["participant_id", "item_id", "correct"])
                writer.writeheader()
                writer.writerows(self._log())
            report = write_feedback_report(log, Path(td) / "out")
            self.assertTrue(report["ok"])
            self.assertTrue((Path(td) / "out" / "feedback_report.json").exists())
            self.assertTrue((Path(td) / "out" / "item_calibration.tsv").exists())


if __name__ == "__main__":
    unittest.main()

