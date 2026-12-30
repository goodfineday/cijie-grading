# -*- coding: utf-8 -*-
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import cijie
from cijie.learning_loop_v199 import (
    BRIDGE_DELIVERY_MODES_POLICY_v199,
    CONDITIONAL_SCHEDULE_POLICY_v199,
    COURSE_DEPTH_POLICY_v199,
    EARLY_READER_PRE_TEACH_POLICY_v199,
    SENIOR_EXAM_MODE_POLICY_v199,
    build_learning_pack_v199,
)

class TestV199Governance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = build_learning_pack_v199()
        cls.vol = cls.pack["curriculum_volume_v199"]

    def test_version(self):
        self.assertEqual(cijie.__version__, "1.99.0")
        self.assertEqual(self.pack["version"], "1.99.0")

    def test_total_frozen(self):
        self.assertEqual(self.vol["total_words"], 5600)
        self.assertEqual(self.vol["total_word_families"], 5083)
        self.assertEqual(self.vol["total_equivalent_words"], 5858)
        self.assertEqual(self.vol["total_family_equivalent_words"], 5341)

    def test_conditional_schedule(self):
        cs = self.vol["conditional_schedule_v199"]
        self.assertEqual(cs["by_profile"]["school_baseline"]["week_schedule"], 522)
        self.assertEqual(cs["by_profile"]["strong_self_learner"]["week_schedule"], 522)
        self.assertEqual(cs["by_profile"]["zero_prior"]["week_schedule"], 604)
        self.assertEqual(set(cs["by_profile"]["zero_prior"]["stages_requiring_extension"]), {"cet4", "cet6"})

    def test_senior_exam_mode(self):
        sem = self.vol["senior_exam_mode_v199"]["by_profile"]
        self.assertTrue(sem["school_baseline"]["fits_exam_mode"])
        self.assertTrue(sem["strong_self_learner"]["fits_exam_mode"])
        self.assertFalse(sem["zero_prior"]["fits_exam_mode"])
        self.assertEqual(sem["school_baseline"]["new_learning_weeks"], 90)
        self.assertEqual(sem["school_baseline"]["exam_review_weeks"], 18)

    def test_bridge_modes(self):
        bd = self.vol["bridge_delivery_modes_v199"]
        by = {m["mode"]: m for m in bd["modes"]}
        self.assertAlmostEqual(by["summer_18w"]["weekly_engaged_words"], 7.78, places=2)
        self.assertAlmostEqual(by["extended_24w"]["weekly_engaged_words"], 5.83, places=2)
        self.assertTrue(by["embedded_spread_junior"]["fits_combined_junior_cap"])
        self.assertEqual(bd["default_standalone_mode"], "extended_24w")
        self.assertEqual(bd["default_school_mode"], "embedded_spread_junior")

    def test_pre_teach_layers(self):
        ep = self.vol["early_reader_pre_teach_v199"]["by_stage"]
        self.assertEqual(ep["primary_low"]["pre_teach_cap"], 5)
        self.assertEqual(ep["primary_mid"]["pre_teach_cap"], 6)
        self.assertEqual(ep["primary_high"]["pre_teach_cap"], 8)
        self.assertEqual(ep["primary_low"]["avg_pre_teach_per_week"], 5.0)
        self.assertFalse(self.vol["early_reader_pre_teach_v199"]["stages_with_overload"])

    def test_primary_high_deferred_tagged(self):
        pa = self.vol["primary_high_tier_application_v199"]
        self.assertEqual(pa["productive_core_count"], 218)
        self.assertEqual(pa["deferred_preview_count"], 5)
        self.assertEqual(pa["production_required_share_pct"], 87.2)
        self.assertGreaterEqual(pa["weeks_marked_deferred_preview"], 4)
        for item in pa["deferred_preview_assignments"]:
            self.assertTrue(item["primary_high_weeks"] or item["word"] == "however")

    def test_cet_review_packs(self):
        cr = {x["after_stage"]: x for x in self.vol["cet_optional_review_packs_v199"]}
        self.assertEqual(cr["cet4"]["review_family_count"], 111)
        self.assertEqual(cr["cet6"]["review_family_count"], 77)
        self.assertEqual(cr["cet4"]["new_core_words_added"], 0)
        self.assertEqual(cr["cet6"]["target_line_gap_after_bridge"], 70)

    def test_depth_audit(self):
        cd = self.vol["course_depth_coverage_v199"]
        self.assertEqual(cd["summary"]["basic_fields_complete_pct"], 100.0)
        self.assertEqual(cd["summary"]["words"], 5600)
        self.assertAlmostEqual(cd["summary"]["three_layer_complete_pct"], 8.1, places=1)
        self.assertEqual(cd["depth_priority_stages"][0], "cet4")

    def test_boundary_flags(self):
        self.assertTrue(self.vol["synthetic"])
        self.assertFalse(self.vol["human_review"])
        self.assertFalse(self.vol["real_student_data"])
        self.assertTrue(CONDITIONAL_SCHEDULE_POLICY_v199["synthetic"])
        self.assertTrue(SENIOR_EXAM_MODE_POLICY_v199["human_review"] is False)
        self.assertTrue(BRIDGE_DELIVERY_MODES_POLICY_v199["synthetic"])
        self.assertTrue(EARLY_READER_PRE_TEACH_POLICY_v199["synthetic"])
        self.assertTrue(COURSE_DEPTH_POLICY_v199["synthetic"])

if __name__ == "__main__":
    unittest.main()
