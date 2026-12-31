# -*- coding: utf-8 -*-
"""v2.2.0 回归测试：读本覆盖双口径、功能词需求前移、CET 四本账、拓展候选清洗、高学段深度样批、默认节奏与试点协议。"""
from __future__ import annotations

import json
import unittest
from pathlib import Path

import cijie
from cijie import depth_supplement_v220 as ds
from cijie import governance_v220 as gv
from cijie.learning_loop_v220 import (
    STORAGE_POLICY_v220,
    TEXT_COVERAGE_POLICY_v220,
    build_learning_pack_v220,
)

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "reports" / "v1.18"


def _j(name: str):
    return json.loads((R / name).read_text(encoding="utf-8"))


class TestV220Polish(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = build_learning_pack_v220()
        cls.vol = cls.pack["curriculum_volume_v220"]

    def test_version_metadata_and_storage(self):
        self.assertEqual(cijie.__version__, "2.2.0")
        for rel, needle in (("pyproject.toml", 'version = "2.2.0"'), ("CITATION.cff", "version: 2.2.0"),
                            (".zenodo.json", '"version": "2.2.0"')):
            self.assertIn(needle, (ROOT / rel).read_text(encoding="utf-8"))
        self.assertEqual(STORAGE_POLICY_v220["local_storage_prefix"], "cijie_learning_loop_v220_state_")
        self.assertEqual(self.pack["version"], "2.2.0")

    def test_coverage_double_targets_all_met(self):
        cov = self.vol["coverage_report_v220"]
        self.assertEqual(cov["schema"], "cijie-coverage-report-v220-1.0")
        self.assertEqual(len(cov["by_stage"]), 8)
        for stage, row in cov["by_stage"].items():
            self.assertTrue(row["meets_target"], stage)
            self.assertTrue(row["meets_instructional_target"], stage)
            self.assertGreaterEqual(row["coverage_pct"], row["target_pct"], stage)
            self.assertGreaterEqual(row["instructional_coverage_pct"], row["instructional_target_pct"], stage)
        self.assertEqual(cov["stages_below_bare_target"], [])
        self.assertEqual(cov["stages_below_instructional_target"], [])
        self.assertEqual(TEXT_COVERAGE_POLICY_v220["bare_target_by_stage"]["primary_low"], 69.0)
        self.assertEqual(TEXT_COVERAGE_POLICY_v220["instructional_target_by_stage"]["primary_low"], 85.0)

    def test_function_word_spiral_and_low_stage_frontload(self):
        fs = self.vol["function_word_spiral"]
        self.assertEqual(fs["total_unique_words"], 258)
        STAGES = ["primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior", "cet4", "cet6"]
        self.assertEqual([fs["by_stage"][s]["quota"] for s in STAGES],
                         [55, 45, 37, 18, 50, 20, 18, 15])
        low = [str(w).lower() for w in fs["by_stage"]["primary_low"]["word_list"]]
        head = low[:12]
        for tok in ("hello", "hi", "goodbye", "please", "thank", "thanks", "yes", "no", "am", "is", "are"):
            self.assertIn(tok, low, tok)
        self.assertEqual(len(head), 12)
        self.assertEqual(fs["grade_band_alignment"]["late_beyond_window_count"], 0)

    def test_cet_four_books_accounting(self):
        si = self.vol["stage_increment_accounting_v220"]["by_stage"]
        cet6 = si["cet6"]
        self.assertEqual(cet6["stage_course_words"], 1500)
        self.assertEqual(cet6["band_new_words"], 387)
        self.assertEqual(cet6["below_band_words"], 1113)
        self.assertEqual(cet6["effective_new_words_school_baseline"], 515)
        self.assertEqual(cet6["effective_engaged_words_school_baseline"], 674)
        cet4 = si["cet4"]
        self.assertEqual((cet4["stage_course_words"], cet4["band_new_words"], cet4["below_band_words"]), (900, 280, 620))
        self.assertEqual(cet4["effective_new_words_school_baseline"], 387)

    def test_exam_extension_cleaning(self):
        ex = self.vol["exam_extension_v220"]
        cs = ex["cleaning_summary_v220"]
        self.assertEqual(cs["rejected"], {"spelling_variant_of_core_word": 35, "sensitive_or_inappropriate": 1})
        self.assertEqual(cs["pool_before_cleaning"] - cs["pool_after_cleaning"], 36)
        self.assertEqual(ex["cet4_extension"]["candidate_count"], 400)
        self.assertEqual(ex["cet6_extension"]["candidate_count"], 700)
        self.assertEqual(ex["policy"]["in_core_total"], 5600)

    def test_depth_supplement_injected_as_synthetic(self):
        self.assertEqual(len(ds.DEPTH_SUPPLEMENT_V220), 24)
        by_stage = {"senior": 8, "cet4": 8, "cet6": 8}
        self.assertEqual(gv.depth_phrase_report_v220.__name__, "depth_phrase_report_v220")
        hits = 0
        for coll in ("stage_course_packs", "stage_advanced_packs"):
            for pack in self.pack[coll].values():
                for card in pack["cards"]:
                    if card.get("depth_supplement_source_v220") == "authored_depth_batch_v220_synthetic":
                        hits += 1
                        self.assertTrue(card["has_depth"])
                        self.assertTrue(card["senses"] and card["phrases"] and card["usage"])
        self.assertEqual(hits, 24)
        rep = self.vol["depth_phrase_report_v220"]["authored_depth_batch_v220"]
        self.assertEqual(rep["size"], 24)
        self.assertEqual(rep["by_stage"], by_stage)
        self.assertEqual(rep["status"], "synthetic_ai_authored_pending_human_review")

    def test_default_pacing_and_pilot_protocol(self):
        pg = self.vol["pacing_guard_v220"]
        self.assertEqual(pg["total_weeks_by_mode"], {"school_sync": 522, "standard_sustainable": 466, "accelerated_sprint": 267})
        self.assertEqual(pg["default_mode"], "school_sync")
        self.assertEqual(pg["self_study_default_mode"], "standard_sustainable")
        self.assertFalse(pg["accelerated_mode_default"])
        self.assertEqual(pg["cet6_weekly_reconciliation"]["effective_new_per_week"], 9.5)
        self.assertEqual(pg["cet6_weekly_reconciliation"]["effective_engaged_per_week"], 12.5)
        pp = self.vol["pilot_protocol_v220"]
        self.assertEqual(pp["status"], "protocol_defined_not_collected")
        self.assertEqual(pp["real_teacher_reviewed"], 0)
        self.assertEqual(pp["real_student_trials"], 0)
        self.assertFalse(pp["real_student_data"])
        self.assertEqual(pp["design"]["duration_weeks"], 12)
        self.assertEqual((pp["design"]["min_sample"], pp["design"]["target_sample"]), (30, 60))

    def test_build_artifact_and_reports(self):
        b = _j("learning_app_build_v220.json")
        self.assertEqual((b["version"], b["html_bytes"]), ("2.2.0", 7229018))
        html = (ROOT / "dist" / "cijie-learning-loop-v2.2.html").read_text(encoding="utf-8")
        for tok in ("学习闭环 7.2", "cijie_learning_loop_v220_state_", "522", "466", "教学后覆盖"):
            self.assertIn(tok, html, tok)
        au = _j("learning_app_audit_v220.json")
        self.assertTrue(au["passed"])
        self.assertEqual((au["passed"], au["total"], au["all_passed"]), (144, 144, True))
        e2e = _j("pwa_e2e_v220.json")
        self.assertEqual((e2e["passed"], e2e["total"], e2e["all_passed"]), (20, 20, True))
        h = _j("project_health_v220.json")
        self.assertTrue(h["ok"])
        dc = _j("doc_consistency_v220.json")
        self.assertTrue(dc["ok"], dc.get("issues"))
        self.assertEqual(dc["passed"], dc["total"])


if __name__ == "__main__":
    unittest.main()
