# -*- coding: utf-8 -*-
"""v1.94.0 回归测试：学段词量合理性治理（四层口径、词族、功能词螺旋、拼写变体、短语补充、主题初筛、负荷模拟、初中双轨、三年级起点补强、选修提高四层口径、路径估算器与 AI 模拟教研面板）。"""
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


class V194Tests(unittest.TestCase):
    def test_version_and_metadata(self):
        self.assertEqual(cijie.__version__, "1.95.0")
        self.assertIn('version = "1.95.0"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertIn("version: 1.95.0", (ROOT / "CITATION.cff").read_text(encoding="utf-8"))
        self.assertEqual(json.loads((ROOT / ".zenodo.json").read_text(encoding="utf-8"))["version"], "1.95.0")

    def test_four_layer_targets(self):
        self.assertEqual(cijie.CUMULATIVE_TARGETS_V194["cet6"], 5600)
        self.assertEqual(cijie.CUMULATIVE_TOTAL_EQUIVALENT_TARGETS_V194["cet6"], 5858)
        self.assertEqual(cijie.CUMULATIVE_WORD_FAMILY_TARGETS_V194["cet6"], 5084)
        self.assertEqual(cijie.CUMULATIVE_FAMILY_EQUIVALENT_TARGETS_V194["cet6"], 5342)
        self.assertEqual([cijie.CUMULATIVE_TOTAL_EQUIVALENT_TARGETS_V194[s] for s in cijie.STAGE_ORDER_V194], [205, 490, 777, 935, 2005, 3425, 4343, 5858])
        self.assertEqual([cijie.CUMULATIVE_FAMILY_EQUIVALENT_TARGETS_V194[s] for s in cijie.STAGE_ORDER_V194], [205, 487, 769, 922, 1933, 3204, 4036, 5342])
        self.assertEqual([cijie.CUMULATIVE_WORD_FAMILY_TARGETS_V194[s] for s in cijie.STAGE_ORDER_V194], [150, 387, 632, 767, 1728, 2979, 3793, 5084])

    def test_word_family_accounting(self):
        self.assertEqual(cijie.CUMULATIVE_TARGETS_V194["primary_low"], 150)
        wp = cijie.WORD_FAMILY_POLICY_V194
        self.assertTrue(wp.get("method") and wp.get("boundary"))
        self.assertTrue(wp["synthetic"] and not wp["human_review"])

    def test_function_word_spiral_and_phrase_quota(self):
        sp = cijie.FUNCTION_WORD_SPIRAL_V194
        self.assertEqual(sp["total_unique_words"], 258)
        self.assertEqual([sp["introduce_quota_by_stage"][s] for s in cijie.STAGE_ORDER_V194], [55, 45, 37, 18, 50, 20, 18, 15])
        acc = 0
        cum = []
        for s in cijie.STAGE_ORDER_V194:
            acc += sp["introduce_quota_by_stage"][s]
            cum.append(acc)
        self.assertEqual(cum, [55, 100, 137, 155, 205, 225, 243, 258])
        pq = cijie.PHRASE_QUOTA_POLICY_V194
        self.assertEqual(sum(pq["required_target_by_stage"].values()), 1000)
        self.assertTrue(pq["synthetic"] and not pq["human_review"])

    def test_spelling_variants(self):
        sp = cijie.SPELLING_VARIANT_POLICY_V194
        self.assertEqual(sp["groups_count"], 23)
        self.assertTrue(sp["synthetic"] and not sp["human_review"])
        vmap = {g["variant"]: g["preferred"] for g in cijie.SPELLING_VARIANT_GROUPS_V194}
        self.assertEqual(len(cijie.SPELLING_VARIANT_GROUPS_V194), 23)
        self.assertEqual(vmap["colour"], "color")
        self.assertEqual(vmap["theatre"], "theater")

    def test_reference_targets(self):
        ts = cijie.REFERENCE_TARGETS_V194
        self.assertEqual(len(ts), 10)
        self.assertEqual(ts[0]["target"], 605)
        self.assertIn("到达周次不同", cijie.REFERENCE_ATTAINMENT_POLICY_V194["layer_warning"])

    def test_dual_load_age(self):
        self.assertEqual(cijie.DUAL_TARGET_POLICY_V194["stage_targets"]["cet6"]["production_range"], [2800, 3200])
        self.assertEqual(cijie.LEARNING_LOAD_CAP_V194["accelerated_mode_default"], False)
        self.assertEqual(cijie.AGE_GATE_POLICY_V194["recommended_min_age_by_stage"]["cet4"], 16)
        self.assertEqual(cijie.AGE_GATE_POLICY_V194["recommended_min_age_by_stage"]["cet6"], 18)
        self.assertIn("general", cijie.THEME_AND_CULTURE_POLICY_V194["matrix_fields"])

    def test_pack_contract(self):
        p = _j("learning_pack_v194.json")
        self.assertEqual((p["version"], p["schema"], p["app_schema"]), ("1.94.0", "cijie-learning-pack-v194-1.0", "cijie-learning-app-v194-1.0"))
        self.assertEqual(p["course_summary"]["total_course_words"], 5600)
        self.assertEqual(p["course_summary"]["total_weeks"], 267)
        self.assertEqual(p["course_summary"]["total_equivalent_words"], 5858)
        v = p["curriculum_volume_v194"]
        self.assertEqual(v["total_word_families"], 5084)
        self.assertEqual(v["total_family_equivalent_words"], 5342)
        self.assertEqual(v["function_word_spiral"]["total_unique_words"], 258)
        self.assertEqual(v["phrase_quota_policy"]["total_required_target"], 1000)
        self.assertEqual(v["phrase_supplement_v194"]["total_supplement_added"], 441)
        self.assertEqual(v["spelling_variant_accounting_v194"]["variants_removed_from_course_pools"], 23)
        self.assertTrue(v["load_simulation_v194"]["all_fit_daily_cap"])
        self.assertTrue(v["load_simulation_v194"]["all_fit_weekly_cap"])
        self.assertEqual(v["theme_matrix_v194"]["lexicon_general_share_pct"], 72.5)
        self.assertTrue(p["synthetic"] and not p["human_review"] and not p["real_student_data"])

    def test_volume_governance(self):
        p = _j("learning_pack_v194.json")
        v = p["curriculum_volume_v194"]
        fo = v["family_ordering_v194"]
        self.assertEqual((fo["families_reordered"], fo["within_stage_position_fixes"], fo["remaining_violations"], fo["cross_stage_deferred_count"]), (42, 42, 36, 35))
        self.assertEqual(len(fo["cross_stage_deferred_examples"]), 12)
        self.assertEqual(fo["whole_word_first_only_family_count"], 78)
        jd = v["junior_exit_dual_track_v194"]["enriched_exit"]
        self.assertEqual((jd["content_words"], jd["word_families"], jd["headword_equivalent"], jd["family_equivalent"]), (1800, 1728, 2005, 1933))
        bp = v["primary_start_bridge_pack_v194"]
        self.assertEqual(bp["word_count"], 40)
        self.assertEqual((bp["before_bridge"]["headword_equivalent"], bp["before_bridge"]["family_equivalent"]), (627, 621))
        self.assertEqual((bp["after_bridge"]["headword_equivalent"], bp["after_bridge"]["family_equivalent"]), (667, 661))
        ob = v["optional_branches"][0]
        self.assertEqual((ob["additional_words"], ob["weeks"]), (647, 26))
        fl = ob["four_layer"]
        self.assertEqual((fl["content_words"]["target"], fl["word_families"]["target"], fl["headword_equivalent"]["target"], fl["family_equivalent"]["target"]), (3847, 3566, 4072, 3791))
        weighted = sum(x["general_or_unlabeled"] for x in v["theme_matrix_v194"]["by_stage"].values()) / 5600 * 100
        self.assertAlmostEqual(weighted, 60.4, places=1)
        sb = {x["code"]: x["grade_bands"] for x in p["stage_paths"]}
        self.assertEqual(sb["primary_low"], ["1–2 年级（预备/启航）"])
        self.assertEqual(sb["primary_mid"], ["3–4 年级"])
        self.assertEqual(sb["primary_high"], ["5–6 年级"])

    def test_pack_too(self):
        p = _j("learning_pack_v194.json")
        for k in ("dual_target_policy", "learning_load_policy", "age_gate_policy", "pathway_planner", "synthetic_teacher_panel", "reference_attainment_v194"):
            self.assertIn(k, p["curriculum_volume_v194"])

    def test_pathway_planner(self):
        plan = cijie.compute_pathway_plan_v194("primary_low", "cet6", 0, "accelerated", None)
        self.assertIn("total_weeks", plan)
        self.assertIn("stages", plan)
        self.assertEqual(plan.get("total_weeks"), 267)
        p = _j("learning_pack_v194.json")["curriculum_volume_v194"]["pathway_planner"]["sample_plans"]
        self.assertEqual(set(p), {"six_three_first_grade_to_cet6_accelerated", "six_three_third_grade_to_cet6_accelerated", "junior_to_cet6_with_300_known_words", "senior_to_cet6_school_sync_with_800_known_words"})
        for v in p.values():
            self.assertGreater(v["total_weeks"], 0)

    def test_synthetic_panel(self):
        sp = _j("learning_pack_v194.json")["curriculum_volume_v194"]["synthetic_teacher_panel"]
        self.assertEqual(sp["schema"], "cijie-synthetic-teacher-panel-v194-1.0")
        self.assertEqual(sp["reviewer_count"], 6)
        self.assertTrue(sp["synthetic"] and not sp["human_review"] and not sp["real_student_data"] and sp["not_human_review"])
        self.assertEqual(len(sp["reviewers"]), 6)
        self.assertTrue(sp["not_human_review"])
        self.assertIn("not_human_review", sp)
        self.assertGreater(len(sp["open_items_requiring_human_review"]), 0)

    def test_state_and_migration(self):
        self.assertEqual(cijie.STATE_SCHEMA_V194, "cijie-learning-state-v194-1.0")
        self.assertEqual(cijie.STORAGE_POLICY_V194["local_storage_prefix"], "cijie_learning_loop_v194_state_")
        self.assertEqual(cijie.STORAGE_POLICY_V194["profiles_key"], "cijie_learning_loop_v192_profiles")
        st = cijie.new_learning_state_v194()
        self.assertEqual(st["stage"], "primary_high")
        self.assertEqual(st["schema"], cijie.STATE_SCHEMA_V194)

    def test_static_contracts_and_docs(self):
        import hashlib
        b = _j("learning_app_build_v194.json")
        self.assertEqual(b["html_sha256"], "c16b83187f8ef375f15f1c6143dba3bd1569ee9b9201d84e90a1a816764cc30f")
        self.assertEqual(b["html_bytes"], 6057975)
        self.assertEqual(len(b["stages"]), 8)
        self.assertEqual(b["curriculum_volume"]["total_family_equivalent_words"], 5342)
        self.assertEqual(hashlib.sha256((ROOT / "dist" / "cijie-learning-loop-v1.94.html").read_bytes()).hexdigest(), b["html_sha256"])
        self.assertEqual(_j("learning_app_audit_v194.json")["passed"], 113)
        self.assertEqual(_j("pwa_e2e_v194.json")["passed"], 19)
        self.assertEqual(_j("doc_consistency_v194.json")["passed"], _j("doc_consistency_v194.json")["total"])
        self.assertTrue((ROOT / "docs" / "LEARNING_LOOP_v1.94.md").is_file())
        self.assertTrue((ROOT / "docs" / "UPGRADE_NOTES_v1.94.md").is_file())
        html = (ROOT / "dist" / "cijie-learning-loop-v1.94.html").read_text(encoding="utf-8")
        self.assertIn("cijie_learning_state_v194", html)
        self.assertIn("四层口径", html)
        self.assertNotIn("共 175 周", html)


if __name__ == "__main__":
    unittest.main()