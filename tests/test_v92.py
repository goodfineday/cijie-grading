# -*- coding: utf-8 -*-
"""v1.92.0 回归测试：三层词量口径、三线定位、学制/起点路径、里程碑修正、词性/词序治理与学习应用 6.2。"""
from __future__ import annotations

import hashlib
import json
import re
import unittest
from pathlib import Path

import cijie
from cijie import learning_loop_v192 as v192

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "reports" / "v1.18"


def _j(name: str):
    return json.loads((R / name).read_text(encoding="utf-8"))


class V192Tests(unittest.TestCase):
    def test_version_and_exports(self):
        self.assertEqual(cijie.__version__, "1.98.0")
        for name in ("COUNTING_NOTE_V192", "SCHOOL_SYSTEM_POLICIES_V192", "GRADE_PATHWAYS_V192",
                     "ATTAINMENT_POSITION_POLICY_V192", "MASTERY_POLICY_V192", "POS_BALANCE_POLICY_V192",
                     "WEEKLY_LOAD_POLICY_V192", "STAGE_ORDER_V192", "STAGE_SPECS_V192", "STAGE_MILESTONES_V192",
                     "CUMULATIVE_TARGETS_V192", "CUMULATIVE_TOTAL_EQUIVALENT_TARGETS_V192",
                     "build_learning_pack_v192", "build_course_map_v192", "new_learning_state_v192",
                     "record_practice_v192", "build_learning_insights_v192", "build_placement_test_v192"):
            self.assertTrue(hasattr(cijie, name), name)

    def test_three_layers(self):
        self.assertEqual(tuple(v192.STAGE_ORDER_V192), ("primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior", "cet4", "cet6"))
        self.assertEqual({k: v["total_words"] for k, v in v192.STAGE_SPECS_V192.items()},
                         {"primary_low": 150, "primary_mid": 240, "primary_high": 250, "bridge": 140,
                          "junior": 1020, "senior": 1400, "cet4": 900, "cet6": 1500})
        self.assertEqual(sum(v["total_words"] for v in v192.STAGE_SPECS_V192.values()), 5600)
        self.assertEqual(v192.CUMULATIVE_TARGETS_V192,
                         {"primary_low": 150, "primary_mid": 390, "primary_high": 640, "bridge": 780,
                          "junior": 1800, "senior": 3200, "cet4": 4100, "cet6": 5600})
        self.assertEqual(v192.CUMULATIVE_TOTAL_EQUIVALENT_TARGETS_V192,
                         {"primary_low": 320, "primary_mid": 560, "primary_high": 810, "bridge": 1019,
                          "junior": 2054, "senior": 3455, "cet4": 4355, "cet6": 5858})
        self.assertEqual(v192.MASTERY_POLICY_V192["retention_assumption"], 0.85)

    def test_pathways_and_school_systems(self):
        self.assertEqual(len(v192.GRADE_PATHWAYS_V192), 4)
        by = {p["code"]: p for p in v192.GRADE_PATHWAYS_V192}
        self.assertEqual(set(by), {"six_three_first_grade", "six_three_third_grade", "five_four_first_grade", "five_four_third_grade"})
        self.assertEqual((by["six_three_first_grade"]["primary_exit_content_words"], by["six_three_first_grade"]["primary_exit_total_equivalent_words"]), (640, 810))
        self.assertEqual((by["six_three_third_grade"]["primary_exit_content_words"], by["six_three_third_grade"]["primary_exit_total_equivalent_words"]), (490, 660))
        self.assertEqual((by["five_four_third_grade"]["primary_exit_content_words"], by["five_four_third_grade"]["primary_exit_total_equivalent_words"]), (490, 660))
        self.assertEqual(v192.SCHOOL_SYSTEM_POLICIES_V192["5-4"]["school_weeks"]["primary_low"], 60)
        self.assertEqual(v192.SCHOOL_SYSTEM_POLICIES_V192["5-4"]["school_weeks"]["junior"], 144)
        self.assertEqual(v192.WEEKLY_LOAD_POLICY_V192["default_mode"], "school_sync")
        self.assertIn("20–25", v192.WEEKLY_LOAD_POLICY_V192["cet6_note"])

    def test_milestones(self):
        junior = v192.STAGE_MILESTONES_V192["junior"]
        self.assertTrue(any(m["stage_week"] == 29 and m["cumulative_words"] == 1360 and m["cumulative_total_equivalent_words"] == 1614 for m in junior))
        self.assertTrue(any(m["stage_week"] == 38 and m["cumulative_words"] == 1540 and m["cumulative_total_equivalent_words"] == 1794 for m in junior))
        senior = v192.STAGE_MILESTONES_V192["senior"]
        self.assertFalse(any(m["cumulative_words"] == 2100 for m in senior))
        self.assertTrue(any(m["stage_week"] == 38 and m["cumulative_words"] == 2750 and m["cumulative_total_equivalent_words"] == 3005 for m in senior))
        self.assertTrue(any(m["stage_week"] == 46 and m["cumulative_words"] == 2950 and m["cumulative_total_equivalent_words"] == 3205 for m in senior))
        self.assertTrue(any(m["stage_week"] == 56 and m["cumulative_words"] == 3200 and m["cumulative_total_equivalent_words"] == 3455 for m in senior))

    def test_volume_report_and_positions(self):
        vol = _j("curriculum_volume_v192.json")
        self.assertEqual(vol["schema"], "cijie-curriculum-volume-v192-1.0")
        self.assertEqual(vol["total_words"], 5600)
        self.assertEqual(vol["total_equivalent_words"], 5858)
        self.assertEqual([s["total_equivalent_words"] for s in vol["stages"]], [320, 560, 810, 1019, 2054, 3455, 4355, 5858])
        self.assertEqual([s["function_words_cumulative"] for s in vol["stages"]], [170, 170, 170, 239, 254, 255, 255, 258])
        self.assertEqual(vol["function_word_inventory"]["total_unique_words"], 258)
        self.assertEqual(len(vol["function_word_inventory"]["words"]), 258)
        self.assertEqual(vol["phrase_inventory"]["total_phrase_entries"], 1031)
        self.assertEqual(len(vol["attainment_positions"]), 5)
        self.assertIn("满配上限", vol["stages"][2]["position_label"] + str(vol["stages"][2]["attainment_position"]))
        self.assertEqual([s["mastery_adjusted_target"]["stable_content_words_target"] for s in vol["stages"]],
                         [128, 332, 544, 663, 1530, 2720, 3485, 4760])

    def test_pos_and_ordering(self):
        vol = _j("curriculum_volume_v192.json")
        low, mid, high = vol["stages"][0], vol["stages"][1], vol["stages"][2]
        self.assertEqual((low["pos"]["verb"], low["pos"]["adj"], low["pos"]["noun"]), (28, 28, 94))
        self.assertEqual((mid["pos"]["verb"], mid["pos"]["adj"], mid["pos"]["noun"]), (42, 43, 155))
        self.assertEqual(high["pos"]["verb"], 39)
        self.assertGreaterEqual(high["pos"]["noun"], 160)
        self.assertLessEqual(high["pos"]["noun"], 175)
        self.assertTrue(all(s["first_week_pos_count"] >= 3 for s in vol["stages"]))
        preview = vol["ordering_policy"]["first_week_preview"]
        self.assertFalse(set(preview["cet4"][:10]) & {"sheriff", "dashing", "vanity", "victor", "specimen"})
        self.assertTrue(set(preview["cet6"][:10]) & {"resident", "collapse", "reliable", "simultaneously"})

    def test_pack_reader_and_audio(self):
        p = _j("learning_pack_v192.json")
        self.assertEqual((p["version"], p["schema"], p["app_schema"]), ("1.92.0", "cijie-learning-pack-v192-1.0", "cijie-learning-app-v192-1.0"))
        cs = p["course_summary"]
        self.assertEqual((cs["core_words_total"], cs["advanced_words_total"], cs["total_course_words"]), (3024, 2576, 5600))
        self.assertEqual((cs["total_weeks"], cs["weekly_reader_rows"], cs["anchor_stories_unique"], cs["anchor_story_assignments"]), (267, 267, 16, 32))
        self.assertEqual(cs["placement_items"], 54)
        self.assertEqual(cs["total_equivalent_words"], 5858)
        pre = p["reader_precheck_summary"]
        self.assertEqual((pre["readers"], pre["flagged"]), (267, 0))
        self.assertEqual(p["audio_manifest_summary"]["rows"], 11483)
        self.assertEqual(p["audio_manifest_summary"]["bundled_audio_files"], 0)
        self.assertTrue(p["synthetic"] and not p["human_review"] and not p["real_student_data"])

    def test_insights_mastery_adjusted(self):
        st = v192.new_learning_state_v192()
        st2 = v192.record_practice_v192(st, "resident", True, "dictation", "2026-12-28")
        ins = v192.build_learning_insights_v192(st2)
        ma = ins["mastery_adjusted"]
        self.assertEqual(ma["coverage_content_words_target"], 640)
        self.assertEqual(ma["coverage_total_equivalent_words_target"], 810)
        self.assertEqual(ma["retention_assumption"], 0.85)
        self.assertEqual(ma["stable_content_words_target"], 544)
        self.assertEqual(ma["current_stable_words"], 0)
        self.assertEqual(ma["stable_gap_words"], 544)
        self.assertTrue(ma["not_assessment"])
        self.assertEqual(st2["schema"], "cijie-learning-state-v192-1.0")

    def test_build_audit_e2e(self):
        b = _j("learning_app_build_v192.json")
        a = _j("learning_app_audit_v192.json")
        e = _j("pwa_e2e_v192.json")
        self.assertTrue(a["all_passed"] and a["passed"] == 95 and a["failed"] == 0)
        self.assertTrue(e["all_passed"] and e["passed"] == 18 and e["failed"] == 0)
        html = ROOT / "dist" / "cijie-learning-loop-v1.92.html"
        self.assertEqual(html.stat().st_size, b["html_bytes"])
        self.assertEqual(hashlib.sha256(html.read_bytes()).hexdigest(), b["html_sha256"])
        text = html.read_text(encoding="utf-8")
        for token in ("三层词量口径", "等效总词目", "三线定位", "六三制", "五四制", "稳定掌握目标", "5,858"):
            self.assertIn(token, text)
        self.assertEqual(b["pwa_contract"]["cache_name"], "cijie-pwa-v1.92.0")  # 冻结 v1.92 构建契约


if __name__ == "__main__":
    unittest.main()