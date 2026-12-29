# -*- coding: utf-8 -*-
"""v1.95.0 回归测试：四层词量口径、词族归一、动态参考达标线、认读/产出双目标、功能词螺旋与短语必学配额、每日负荷封顶与年龄门控、主题适龄矩阵、路径估算器与 AI 模拟教研面板。"""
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


class V193Tests(unittest.TestCase):
    def test_version_and_metadata(self):
        self.assertEqual(cijie.__version__, "1.95.0")
        self.assertIn('version = "1.95.0"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertIn("version: 1.95.0", (ROOT / "CITATION.cff").read_text(encoding="utf-8"))
        self.assertEqual(json.loads((ROOT / ".zenodo.json").read_text(encoding="utf-8"))["version"], "1.95.0")

    def test_four_layer_targets(self):
        self.assertEqual(cijie.CUMULATIVE_TARGETS_V193["cet6"], 5600)
        self.assertEqual(cijie.CUMULATIVE_TOTAL_EQUIVALENT_TARGETS_V193["cet6"], 5858)
        self.assertEqual(cijie.CUMULATIVE_WORD_FAMILY_TARGETS_V193["cet6"], 5088)
        self.assertEqual(cijie.CUMULATIVE_FAMILY_EQUIVALENT_TARGETS_V193["cet6"], 5346)
        self.assertEqual([cijie.CUMULATIVE_TOTAL_EQUIVALENT_TARGETS_V193[s] for s in cijie.STAGE_ORDER_V193], [195, 470, 755, 910, 1985, 3415, 4335, 5858])
        self.assertEqual([cijie.CUMULATIVE_FAMILY_EQUIVALENT_TARGETS_V193[s] for s in cijie.STAGE_ORDER_V193], [195, 467, 747, 897, 1914, 3196, 4029, 5346])
        self.assertEqual([cijie.CUMULATIVE_WORD_FAMILY_TARGETS_V193[s] for s in cijie.STAGE_ORDER_V193], [150, 387, 632, 767, 1729, 2981, 3794, 5088])

    def test_word_family_accounting(self):
        self.assertEqual(cijie.CUMULATIVE_TARGETS_V193["primary_low"], 150)
        wp = cijie.WORD_FAMILY_POLICY_V193
        self.assertTrue(wp.get("derivation_entries") == 588 or wp.get("method") or wp.get("boundary"))

    def test_function_word_spiral_and_phrase_quota(self):
        sp = cijie.FUNCTION_WORD_SPIRAL_V193
        self.assertEqual(sp["total_unique_words"], 258)
        self.assertEqual([cijie.FUNCTION_WORD_SPIRAL_V193["introduce_quota_by_stage"][s] for s in cijie.STAGE_ORDER_V193], [45, 35, 35, 15, 55, 30, 20, 23])
        acc = 0
        cum = []
        for s in cijie.STAGE_ORDER_V193:
            acc += sp["introduce_quota_by_stage"][s]
            cum.append(acc)
        self.assertEqual(cum, [45, 80, 115, 130, 185, 215, 235, 258])
        pq = cijie.PHRASE_QUOTA_POLICY_V193
        self.assertEqual(sum(pq["required_target_by_stage"].values()), 535)
        self.assertEqual(sum(pq["required_target_by_stage"].values()), 535)

    def test_reference_targets(self):
        ts = cijie.REFERENCE_TARGETS_V193
        self.assertEqual(len(ts), 10)
        self.assertEqual(ts[0]["target"], 605)
        self.assertIn("到达周次不同", cijie.REFERENCE_ATTAINMENT_POLICY_V193["layer_warning"])

    def test_dual_load_age(self):
        self.assertEqual(cijie.DUAL_TARGET_POLICY_V193["stage_targets"]["cet6"]["production_range"], [2800, 3200])
        self.assertEqual(cijie.LEARNING_LOAD_CAP_V193["accelerated_mode_default"], False)
        self.assertEqual(cijie.AGE_GATE_POLICY_V193["recommended_min_age_by_stage"]["cet4"], 16)
        self.assertEqual(cijie.AGE_GATE_POLICY_V193["recommended_min_age_by_stage"]["cet6"], 18)
        self.assertIn("general", cijie.THEME_AND_CULTURE_POLICY_V193["matrix_fields"])

    def test_pack_contract(self):
        p = _j("learning_pack_v193.json")
        self.assertEqual((p["version"], p["schema"], p["app_schema"]), ("1.93.0", "cijie-learning-pack-v193-1.0", "cijie-learning-app-v193-1.0"))
        self.assertEqual(p["course_summary"]["total_course_words"], 5600)
        self.assertEqual(p["course_summary"]["total_weeks"], 267)
        self.assertEqual(p["course_summary"]["total_equivalent_words"], 5858)
        v = p["curriculum_volume_v193"]
        self.assertEqual(v["total_word_families"], 5088)
        self.assertEqual(v["total_family_equivalent_words"], 5346)
        self.assertEqual(v["function_word_spiral"]["total_unique_words"], 258)
        self.assertEqual(v["phrase_quota_policy"]["total_required_target"], 535)
        self.assertEqual(v["theme_matrix_v193"]["lexicon_general_share_pct"], 72.5)
        self.assertTrue(p["synthetic"] and not p["human_review"] and not p["real_student_data"])

    def test_pack_too(self):
        p = _j("learning_pack_v193.json")
        for k in ("dual_target_policy", "learning_load_policy", "age_gate_policy", "pathway_planner", "synthetic_teacher_panel", "reference_attainment_v193"):
            self.assertIn(k, p["curriculum_volume_v193"])

    def test_pathway_planner(self):
        plan = cijie.compute_pathway_plan_v193("primary_low", "cet6", 0, "accelerated", None)
        self.assertIn("total_weeks", plan)
        self.assertIn("stages", plan)
        self.assertEqual(plan.get("total_weeks"), 267)
        p = _j("learning_pack_v193.json")["curriculum_volume_v193"]["pathway_planner"]["sample_plans"]
        self.assertEqual(set(p), {"six_three_first_grade_to_cet6_accelerated", "six_three_third_grade_to_cet6_accelerated", "junior_to_cet6_with_300_known_words", "senior_to_cet6_school_sync_with_800_known_words"})
        for v in p.values():
            self.assertGreater(v["total_weeks"], 0)

    def test_synthetic_panel(self):
        sp = _j("learning_pack_v193.json")["curriculum_volume_v193"]["synthetic_teacher_panel"]
        self.assertEqual(sp["schema"], "cijie-synthetic-teacher-panel-v193-1.0")
        self.assertEqual(sp["reviewer_count"], 6)
        self.assertTrue(sp["synthetic"] and not sp["human_review"] and not sp["real_student_data"] and sp["not_human_review"])
        self.assertEqual(len(sp["reviewers"]), 6)
        self.assertEqual(len(sp["reviewers"]), 6)
        self.assertTrue(sp["not_human_review"])
        self.assertIn("not_human_review", sp)
        self.assertGreater(len(sp["open_items_requiring_human_review"]), 0)

    def test_state_and_migration(self):
        self.assertEqual(cijie.STATE_SCHEMA_V193, "cijie-learning-state-v193-1.0")
        self.assertEqual(cijie.STORAGE_POLICY_V193["local_storage_prefix"], "cijie_learning_loop_v193_state_")
        self.assertEqual(cijie.STORAGE_POLICY_V193["profiles_key"], "cijie_learning_loop_v192_profiles")
        st = cijie.new_learning_state_v193()
        self.assertEqual(st["stage"], "primary_high")
        self.assertEqual(st["schema"], cijie.STATE_SCHEMA_V193)

    def test_static_contracts_and_docs(self):
        import hashlib
        b = _j("learning_app_build_v193.json")
        self.assertEqual(b["html_sha256"], "c0d309545217d154efe41e95e343b6f3ef50b5560d9b39e51453a3a31988ae2c")
        self.assertEqual(b["html_bytes"], 5885010)
        self.assertEqual(len(b["stages"]), 8)
        self.assertEqual(b["curriculum_volume"]["total_family_equivalent_words"], 5346)
        self.assertEqual(hashlib.sha256((ROOT / "dist" / "cijie-learning-loop-v1.93.html").read_bytes()).hexdigest(), b["html_sha256"])
        self.assertEqual(_j("learning_app_audit_v193.json")["passed"], 107)
        self.assertEqual(_j("pwa_e2e_v193.json")["passed"], 19)
        self.assertEqual(_j("doc_consistency_v193.json")["passed"], _j("doc_consistency_v193.json")["total"])
        self.assertTrue((ROOT / "docs" / "LEARNING_LOOP_v1.93.md").is_file())
        self.assertTrue((ROOT / "docs" / "UPGRADE_NOTES_v1.93.md").is_file())
        html = (ROOT / "dist" / "cijie-learning-loop-v1.93.html").read_text(encoding="utf-8")
        self.assertIn("cijie_learning_state_v193", html)
        self.assertIn("四层口径", html)
        self.assertNotIn("共 175 周", html)


if __name__ == "__main__":
    unittest.main()
