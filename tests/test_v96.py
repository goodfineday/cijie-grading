# -*- coding: utf-8 -*-
"""v1.97.0 回归测试：CET 数值修正、功能词/短语可学化、CET 补强包、三年级起点 150 词、拼写变体 30 组、词族锚点、排序诊断与完整学习日负荷模拟。"""
import hashlib
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))
import cijie  # noqa: E402

R = ROOT / "reports" / "v1.18"


def _j(name):
    return json.loads((R / name).read_text(encoding="utf-8"))


class V196Tests(unittest.TestCase):
    def test_version_and_metadata(self):
        self.assertEqual(cijie.__version__, "1.97.0")
        self.assertIn('version = "1.97.0"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertIn("version: 1.97.0", (ROOT / "CITATION.cff").read_text(encoding="utf-8"))
        self.assertEqual(json.loads((ROOT / ".zenodo.json").read_text(encoding="utf-8"))["version"], "1.97.0")

    def test_four_layer_targets(self):
        self.assertEqual(cijie.CUMULATIVE_TARGETS_v196["cet6"], 5600)
        self.assertEqual(cijie.CUMULATIVE_TOTAL_EQUIVALENT_TARGETS_v196["cet6"], 5858)
        self.assertEqual(cijie.CUMULATIVE_WORD_FAMILY_TARGETS_v196["cet6"], 5083)
        self.assertEqual(cijie.CUMULATIVE_FAMILY_EQUIVALENT_TARGETS_v196["cet6"], 5341)
        self.assertEqual([cijie.CUMULATIVE_TOTAL_EQUIVALENT_TARGETS_v196[s] for s in cijie.STAGE_ORDER_v196], [205, 490, 777, 935, 2005, 3425, 4343, 5858])
        self.assertEqual([cijie.CUMULATIVE_FAMILY_EQUIVALENT_TARGETS_v196[s] for s in cijie.STAGE_ORDER_v196], [205, 487, 769, 922, 1933, 3204, 4036, 5341])
        self.assertEqual([cijie.CUMULATIVE_WORD_FAMILY_TARGETS_v196[s] for s in cijie.STAGE_ORDER_v196], [150, 387, 632, 767, 1728, 2979, 3793, 5083])

    def test_function_word_and_phrase_quota(self):
        sp = cijie.FUNCTION_WORD_SPIRAL_v196
        self.assertEqual(sp["total_unique_words"], 258)
        self.assertEqual([sp["introduce_quota_by_stage"][s] for s in cijie.STAGE_ORDER_v196], [55, 45, 37, 18, 50, 20, 18, 15])
        pq = cijie.PHRASE_QUOTA_POLICY_v196
        self.assertEqual(sum(pq["required_target_by_stage"].values()), 1000)
        self.assertTrue(pq["synthetic"] and not pq["human_review"])

    def test_spelling_variants_30(self):
        sp = cijie.SPELLING_VARIANT_POLICY_v196
        self.assertEqual(sp["groups_count"], 30)
        self.assertEqual(len(cijie.SPELLING_VARIANT_GROUPS_v196), 30)
        vmap = {g["variant"]: g["preferred"] for g in cijie.SPELLING_VARIANT_GROUPS_v196}
        self.assertEqual(vmap["colour"], "color")
        self.assertEqual(vmap["mould"], "mold")
        self.assertEqual(vmap["plough"], "plow")
        self.assertEqual(vmap["catalogue"], "catalog")
        self.assertEqual(vmap["tyre"], "tire")

    def test_reference_and_policy(self):
        self.assertEqual(len(cijie.REFERENCE_TARGETS_v196), 10)
        self.assertEqual(cijie.REFERENCE_TARGETS_v196[0]["target"], 605)
        self.assertEqual(cijie.DUAL_TARGET_POLICY_v196["stage_targets"]["cet6"]["production_range"], [2800, 3200])
        self.assertEqual(cijie.LEARNING_LOAD_CAP_v196["accelerated_mode_default"], False)
        self.assertEqual(cijie.AGE_GATE_POLICY_v196["recommended_min_age_by_stage"]["cet4"], 16)

    def test_pack_contract(self):
        p = _j("learning_pack_v196.json")
        self.assertEqual((p["version"], p["schema"], p["app_schema"]), ("1.96.0", "cijie-learning-pack-v196-1.0", "cijie-learning-app-v196-1.0"))
        self.assertEqual(p["course_summary"]["total_course_words"], 5600)
        self.assertEqual(p["course_summary"]["total_weeks"], 267)
        self.assertEqual(p["course_summary"]["total_equivalent_words"], 5858)
        v = p["curriculum_volume_v196"]
        self.assertEqual(v["total_word_families"], 5083)
        self.assertEqual(v["total_family_equivalent_words"], 5341)
        self.assertEqual(v["function_word_spiral"]["total_unique_words"], 258)
        self.assertEqual(v["phrase_quota_policy"]["total_required_target"], 1000)
        self.assertEqual(v["phrase_supplement_v196"]["total_supplement_added"], 441)
        self.assertEqual(v["spelling_variant_accounting_v196"]["groups_total"], 30)
        self.assertEqual(v["spelling_variant_accounting_v196"]["variants_removed_from_course_pools"], 26)
        self.assertTrue(v["load_simulation_v196"]["all_fit_daily_cap"])
        self.assertTrue(v["load_simulation_v196"]["all_fit_weekly_cap"])
        self.assertFalse(v["load_simulation_v196"]["all_fit_full_daily_cap"])
        self.assertEqual(v["theme_matrix_v196"]["by_stage"]["primary_low"]["general_share_pct"], 31.3)
        self.assertTrue(p["synthetic"] and not p["human_review"] and not p["real_student_data"])

    def test_support_content_is_learnable(self):
        p = _j("learning_pack_v196.json")
        sp = p["stage_course_packs"]
        adv = p["stage_advanced_packs"]
        fw = sum(len(w.get("function_words") or []) for pack in (sp, adv) for s in pack for w in pack[s]["weeks"])
        ph = sum(len(w.get("phrase_supplement") or []) for pack in (sp, adv) for s in pack for w in pack[s]["weeks"])
        self.assertEqual(fw, 258)
        self.assertEqual(ph, 441)
        card = next(x for pack in (sp, adv) for s in pack for w in pack[s]["weeks"] for x in (w.get("function_words") or []))
        self.assertTrue(card.get("word") and card.get("zh") is not None and card.get("example") is not None)
        ph_card = next(x for pack in (sp, adv) for s in pack for w in pack[s]["weeks"] for x in (w.get("phrase_supplement") or []))
        self.assertTrue(ph_card.get("p") and ph_card.get("zh") and ph_card.get("ex"))
        for s in sp:
            self.assertTrue(sp[s].get("function_word_pack"))
            self.assertTrue(sp[s].get("phrase_supplement_pack"))
        self.assertEqual(sum(sp[s]["function_word_pack"]["count"] for s in sp), 258)
        self.assertEqual(sum(sp[s]["phrase_supplement_pack"]["count"] for s in sp), 441)
        html = (ROOT / "dist" / "cijie-learning-loop-v1.96.html").read_text(encoding="utf-8")
        self.assertIn("本周功能词螺旋", html)
        self.assertIn("本周必学短语", html)

    def test_cet_bridge_and_start_bridge(self):
        p = _j("learning_pack_v196.json")
        v = p["curriculum_volume_v196"]
        bp = {b["code"]: b for b in v["cet_bridge_packs_v196"]}
        self.assertEqual(set(bp), {"cet4_bridge_optional", "cet6_bridge_optional"})
        c4, c6 = bp["cet4_bridge_optional"], bp["cet6_bridge_optional"]
        self.assertEqual((c4["new_word_count"], c4["family_review_count"]), (9, 111))
        self.assertEqual(c4.get("reference_line_positioning"), "near_reference_line_not_full_coverage")
        self.assertEqual((c4["after_bridge"]["family_equivalent"], c4["after_bridge"]["residual_family_gap"]), (4044, 103))
        self.assertEqual((c6["new_word_count"], c6["family_review_count"]), (8, 77))
        self.assertEqual((c6["after_bridge"]["family_equivalent"], c6["after_bridge"]["residual_family_gap"]), (5348, 70))
        b = v["primary_start_bridge_pack_v196"]
        self.assertEqual(b["word_count"], 150)
        self.assertEqual((b["after_bridge"]["content_words"], b["after_bridge"]["word_families"], b["after_bridge"]["headword_equivalent"], b["after_bridge"]["family_equivalent"]), (640, 632, 777, 769))

    def test_volume_governance_and_ordering(self):
        v = _j("learning_pack_v196.json")["curriculum_volume_v196"]
        fo = v["family_ordering_v196"]
        self.assertEqual((fo["families_reordered"], fo["within_stage_position_fixes"], fo["remaining_violations"], fo["cross_stage_deferred_count"]), (44, 44, 36, 35))
        self.assertEqual(fo["whole_word_first_only_family_count"], 78)
        self.assertGreater(fo.get("anchor_preview_count", 0), 0)
        od = v["ordering_policy"]["diagnostics"]
        self.assertEqual(len(od["by_stage"]), 8)
        self.assertTrue(all(x["first_week_below_stage_avg"] is False for x in od["by_stage"].values()))
        self.assertEqual(od["total_adjacent_later_easier_pairs"], 0)
        ls = v["load_simulation_v196"]
        self.assertTrue(all("full_learning" in x and "recommended_weekly_new_words_for_full_cap" in x["full_learning"] for x in ls["by_stage"].values()))
        jd = v["junior_exit_dual_track_v196"]["enriched_exit"]
        self.assertEqual((jd["content_words"], jd["word_families"], jd["headword_equivalent"], jd["family_equivalent"]), (1800, 1728, 2005, 1933))
        ob = v["optional_branches"][0]
        self.assertEqual((ob["additional_words"], ob["weeks"]), (647, 50))
        self.assertEqual((ob["accelerated_week_words"], ob["accelerated_weeks"]), (25, 26))
        weighted = sum(x["general_or_unlabeled"] for x in v["theme_matrix_v196"]["by_stage"].values()) / 5600 * 100
        self.assertAlmostEqual(weighted, 60.4, places=1)

    def test_pathway_planner(self):
        plan = cijie.compute_pathway_plan_v196("primary_low", "cet6", 0, "accelerated", None)
        self.assertEqual(plan.get("total_weeks"), 267)
        self.assertIn("stages", plan)
        p = _j("learning_pack_v196.json")["curriculum_volume_v196"]["pathway_planner"]["sample_plans"]
        self.assertEqual(set(p), {"six_three_first_grade_to_cet6_accelerated", "six_three_third_grade_to_cet6_accelerated",
            "junior_to_cet6_with_300_known_words", "senior_to_cet6_school_sync_with_800_known_words",
            "six_three_first_grade_to_cet6_standard_sustainable", "six_three_third_grade_to_cet6_standard_sustainable",
            "junior_to_cet6_with_300_known_words_standard_sustainable"})
        for v in p.values():
            self.assertGreater(v["total_weeks"], 0)

    def test_synthetic_panel(self):
        sp = _j("learning_pack_v196.json")["curriculum_volume_v196"]["synthetic_teacher_panel"]
        self.assertEqual(sp["schema"], "cijie-synthetic-teacher-panel-v196-1.0")
        self.assertEqual(sp["reviewer_count"], 6)
        self.assertTrue(sp["synthetic"] and not sp["human_review"] and not sp["real_student_data"])
        self.assertGreater(len(sp["open_items_requiring_human_review"]), 0)

    def test_state_and_migration(self):
        self.assertEqual(cijie.STATE_SCHEMA_v196, "cijie-learning-state-v196-1.0")
        self.assertEqual(cijie.STORAGE_POLICY_v196["local_storage_prefix"], "cijie_learning_loop_v196_state_")
        self.assertEqual(cijie.STORAGE_POLICY_v196["profiles_key"], "cijie_learning_loop_v192_profiles")
        st = cijie.new_learning_state_v196()
        self.assertEqual(st["stage"], "primary_high")
        self.assertEqual(st["schema"], cijie.STATE_SCHEMA_v196)

    def test_static_contracts_and_docs(self):
        b = _j("learning_app_build_v196.json")
        self.assertEqual(len(b["stages"]), 8)
        self.assertEqual(b["curriculum_volume"]["total_family_equivalent_words"], 5341)
        self.assertEqual(hashlib.sha256((ROOT / "dist" / "cijie-learning-loop-v1.96.html").read_bytes()).hexdigest(), b["html_sha256"])
        self.assertEqual(_j("learning_app_audit_v196.json")["passed"], 127)
        self.assertEqual(_j("pwa_e2e_v196.json")["passed"], 19)
        self.assertEqual(_j("doc_consistency_v196.json")["passed"], _j("doc_consistency_v196.json")["total"])
        self.assertTrue((ROOT / "docs" / "LEARNING_LOOP_v1.96.md").is_file())
        self.assertTrue((ROOT / "docs" / "UPGRADE_NOTES_v1.96.md").is_file())
        html = (ROOT / "dist" / "cijie-learning-loop-v1.96.html").read_text(encoding="utf-8")
        self.assertIn("cijie_learning_state_v196", html)
        self.assertIn("CET-4 衔接复习包", html)
        self.assertIn("CET-6 衔接复习包", html)
        self.assertNotIn("共 175 周", html)


if __name__ == "__main__":
    unittest.main()