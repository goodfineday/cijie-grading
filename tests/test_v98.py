# -*- coding: utf-8 -*-
"""v1.98.0 回归测试：学段结构四本账、学年折算与学校同步审计、小学高适龄清理清单、主题多标签初筛，以及 v1.96 保留能力。"""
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


class V198Tests(unittest.TestCase):
    def test_version_and_metadata(self):
        self.assertEqual(cijie.__version__, "1.99.0")
        self.assertIn('version = "1.99.0"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertIn("version: 1.99.0", (ROOT / "CITATION.cff").read_text(encoding="utf-8"))
        self.assertEqual(json.loads((ROOT / ".zenodo.json").read_text(encoding="utf-8"))["version"], "1.99.0")

    def test_four_layer_targets(self):
        self.assertEqual(cijie.CUMULATIVE_TARGETS_v198["cet6"], 5600)
        self.assertEqual(cijie.CUMULATIVE_TOTAL_EQUIVALENT_TARGETS_v198["cet6"], 5858)
        self.assertEqual(cijie.CUMULATIVE_WORD_FAMILY_TARGETS_v198["cet6"], 5083)
        self.assertEqual(cijie.CUMULATIVE_FAMILY_EQUIVALENT_TARGETS_v198["cet6"], 5341)
        self.assertEqual([cijie.CUMULATIVE_TOTAL_EQUIVALENT_TARGETS_v198[s] for s in cijie.STAGE_ORDER_v198], [205, 490, 777, 935, 2005, 3425, 4343, 5858])
        self.assertEqual([cijie.CUMULATIVE_FAMILY_EQUIVALENT_TARGETS_v198[s] for s in cijie.STAGE_ORDER_v198], [205, 487, 769, 922, 1933, 3204, 4036, 5341])
        self.assertEqual([cijie.CUMULATIVE_WORD_FAMILY_TARGETS_v198[s] for s in cijie.STAGE_ORDER_v198], [150, 387, 632, 767, 1728, 2979, 3793, 5083])

    def test_function_word_and_phrase_quota(self):
        sp = cijie.FUNCTION_WORD_SPIRAL_v198
        self.assertEqual(sp["total_unique_words"], 258)
        self.assertEqual([sp["introduce_quota_by_stage"][s] for s in cijie.STAGE_ORDER_v198], [55, 45, 37, 18, 50, 20, 18, 15])
        pq = cijie.PHRASE_QUOTA_POLICY_v198
        self.assertEqual(sum(pq["required_target_by_stage"].values()), 1000)
        self.assertTrue(pq["synthetic"] and not pq["human_review"])

    def test_spelling_variants_30(self):
        sp = cijie.SPELLING_VARIANT_POLICY_v198
        self.assertEqual(sp["groups_count"], 30)
        self.assertEqual(len(cijie.SPELLING_VARIANT_GROUPS_v198), 30)
        vmap = {g["variant"]: g["preferred"] for g in cijie.SPELLING_VARIANT_GROUPS_v198}
        self.assertEqual(vmap["colour"], "color")
        self.assertEqual(vmap["mould"], "mold")
        self.assertEqual(vmap["plough"], "plow")
        self.assertEqual(vmap["catalogue"], "catalog")
        self.assertEqual(vmap["tyre"], "tire")

    def test_reference_and_policy(self):
        self.assertEqual(len(cijie.REFERENCE_TARGETS_v198), 10)
        self.assertEqual(cijie.REFERENCE_TARGETS_v198[0]["target"], 605)
        self.assertEqual(cijie.DUAL_TARGET_POLICY_v198["stage_targets"]["cet6"]["production_range"], [2800, 3200])
        self.assertEqual(cijie.LEARNING_LOAD_CAP_v198["accelerated_mode_default"], False)
        self.assertEqual(cijie.AGE_GATE_POLICY_v198["recommended_min_age_by_stage"]["cet4"], 16)

    def test_pack_contract(self):
        p = _j("learning_pack_v198.json")
        self.assertEqual((p["version"], p["schema"], p["app_schema"]), ("1.98.0", "cijie-learning-pack-v198-1.0", "cijie-learning-app-v198-1.0"))
        self.assertEqual(p["course_summary"]["total_course_words"], 5600)
        self.assertEqual(p["course_summary"]["total_weeks"], 267)
        self.assertEqual(p["course_summary"]["total_equivalent_words"], 5858)
        v = p["curriculum_volume_v198"]
        self.assertEqual(v["total_word_families"], 5083)
        self.assertEqual(v["total_family_equivalent_words"], 5341)
        self.assertEqual(v["function_word_spiral"]["total_unique_words"], 258)
        self.assertEqual(v["phrase_quota_policy"]["total_required_target"], 1000)
        self.assertEqual(v["phrase_supplement_v198"]["total_supplement_added"], 441)
        self.assertEqual(v["spelling_variant_accounting_v198"]["groups_total"], 30)
        self.assertEqual(v["spelling_variant_accounting_v198"]["variants_removed_from_course_pools"], 26)
        self.assertTrue(v["load_simulation_v198"]["all_fit_daily_cap"])
        self.assertTrue(v["load_simulation_v198"]["all_fit_weekly_cap"])
        self.assertFalse(v["load_simulation_v198"]["all_fit_full_daily_cap"])
        self.assertEqual(v["theme_matrix_v198"]["by_stage"]["primary_low"]["general_share_pct"], 31.3)
        self.assertTrue(p["synthetic"] and not p["human_review"] and not p["real_student_data"])

    def test_support_content_is_learnable(self):
        p = _j("learning_pack_v198.json")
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
        html = (ROOT / "dist" / "cijie-learning-loop-v1.98.html").read_text(encoding="utf-8")
        self.assertIn("本周功能词螺旋", html)
        self.assertIn("本周必学短语", html)

    def test_cet_bridge_and_start_bridge(self):
        p = _j("learning_pack_v198.json")
        v = p["curriculum_volume_v198"]
        bp = {b["code"]: b for b in v["cet_bridge_packs_v198"]}
        self.assertEqual(set(bp), {"cet4_bridge_optional", "cet6_bridge_optional"})
        c4, c6 = bp["cet4_bridge_optional"], bp["cet6_bridge_optional"]
        self.assertEqual((c4["new_word_count"], c4["family_review_count"]), (9, 111))
        self.assertEqual(c4.get("reference_line_positioning"), "near_reference_line_not_full_coverage")
        self.assertEqual((c4["after_bridge"]["family_equivalent"], c4["after_bridge"]["residual_family_gap"]), (4044, 103))
        self.assertEqual((c6["new_word_count"], c6["family_review_count"]), (8, 77))
        self.assertEqual((c6["after_bridge"]["family_equivalent"], c6["after_bridge"]["residual_family_gap"]), (5348, 70))
        b = v["primary_start_bridge_pack_v198"]
        self.assertEqual(b["word_count"], 150)
        self.assertEqual((b["after_bridge"]["content_words"], b["after_bridge"]["word_families"], b["after_bridge"]["headword_equivalent"], b["after_bridge"]["family_equivalent"]), (640, 632, 777, 769))

    def test_volume_governance_and_ordering(self):
        v = _j("learning_pack_v198.json")["curriculum_volume_v198"]
        fo = v["family_ordering_v198"]
        self.assertEqual((fo["families_reordered"], fo["within_stage_position_fixes"], fo["remaining_violations"], fo["cross_stage_deferred_count"]), (44, 44, 36, 35))
        self.assertEqual(fo["whole_word_first_only_family_count"], 78)
        self.assertGreater(fo.get("anchor_preview_count", 0), 0)
        od = v["ordering_policy"]["diagnostics"]
        self.assertEqual(len(od["by_stage"]), 8)
        self.assertTrue(all(x["first_week_below_stage_avg"] is False for x in od["by_stage"].values()))
        self.assertEqual(od["total_adjacent_later_easier_pairs"], 0)
        ls = v["load_simulation_v198"]
        self.assertTrue(all("full_learning" in x and "recommended_weekly_new_words_for_full_cap" in x["full_learning"] for x in ls["by_stage"].values()))
        jd = v["junior_exit_dual_track_v198"]["enriched_exit"]
        self.assertEqual((jd["content_words"], jd["word_families"], jd["headword_equivalent"], jd["family_equivalent"]), (1800, 1728, 2005, 1933))
        ob = v["optional_branches"][0]
        self.assertEqual((ob["additional_words"], ob["weeks"]), (647, 50))
        self.assertEqual((ob["accelerated_week_words"], ob["accelerated_weeks"]), (25, 26))
        weighted = sum(x["general_or_unlabeled"] for x in v["theme_matrix_v198"]["by_stage"].values()) / 5600 * 100
        self.assertAlmostEqual(weighted, 60.4, places=1)

    def test_pathway_planner(self):
        plan = cijie.compute_pathway_plan_v198("primary_low", "cet6", 0, "accelerated", None)
        self.assertEqual(plan.get("total_weeks"), 267)
        self.assertIn("stages", plan)
        p = _j("learning_pack_v198.json")["curriculum_volume_v198"]["pathway_planner"]["sample_plans"]
        self.assertEqual(set(p), {"six_three_first_grade_to_cet6_accelerated", "six_three_third_grade_to_cet6_accelerated",
            "junior_to_cet6_with_300_known_words", "senior_to_cet6_school_sync_with_800_known_words",
            "six_three_first_grade_to_cet6_standard_sustainable", "six_three_third_grade_to_cet6_standard_sustainable",
            "junior_to_cet6_with_300_known_words_standard_sustainable", "six_three_first_grade_to_cet6_school_sync"})
        self.assertEqual(p["six_three_first_grade_to_cet6_school_sync"]["total_weeks"], 522)
        for v in p.values():
            self.assertGreater(v["total_weeks"], 0)

    def test_synthetic_panel(self):
        sp = _j("learning_pack_v198.json")["curriculum_volume_v198"]["synthetic_teacher_panel"]
        self.assertEqual(sp["schema"], "cijie-synthetic-teacher-panel-v198-1.0")
        self.assertEqual(sp["reviewer_count"], 6)
        self.assertTrue(sp["synthetic"] and not sp["human_review"] and not sp["real_student_data"])
        self.assertGreater(len(sp["open_items_requiring_human_review"]), 0)

    def test_state_and_migration(self):
        self.assertEqual(cijie.STATE_SCHEMA_v198, "cijie-learning-state-v198-1.0")
        self.assertEqual(cijie.STORAGE_POLICY_v198["local_storage_prefix"], "cijie_learning_loop_v198_state_")
        self.assertEqual(cijie.STORAGE_POLICY_v198["profiles_key"], "cijie_learning_loop_v192_profiles")
        st = cijie.new_learning_state_v198()
        self.assertEqual(st["stage"], "primary_high")
        self.assertEqual(st["schema"], cijie.STATE_SCHEMA_v198)

    def test_stage_structure_four_books(self):
        v = _j("learning_pack_v198.json")["curriculum_volume_v198"]
        ss = v["stage_structure_report_v198"]
        t = ss["totals"]
        self.assertEqual((t["course_covered_words"], t["band_new_words"], t["gap_fill_words"], t["review_words"], t["band_new_pct"]), (5600, 2428, 1526, 1646, 43.4))
        self.assertEqual(set(t["stages_below_kpi"]), {"junior", "senior", "cet4", "cet6"})
        by = {x["stage"]: x["stage_structure_v198"] for x in v["stages"]}
        self.assertEqual(by["junior"]["kpi_band_new_words_needed"], 612)
        self.assertEqual(by["senior"]["kpi_band_new_words_needed"], 770)
        self.assertEqual(by["cet4"]["kpi_band_new_words_needed"], 450)
        self.assertEqual(by["cet6"]["kpi_band_new_words_needed"], 750)
        self.assertEqual(by["junior"]["kpi_band_new_words_needed"] - by["junior"]["band_new_words"], 248)
        self.assertEqual(by["senior"]["kpi_band_new_words_needed"] - by["senior"]["band_new_words"], 153)
        self.assertEqual(by["cet4"]["kpi_band_new_words_needed"] - by["cet4"]["band_new_words"], 170)
        self.assertEqual(by["cet6"]["kpi_band_new_words_needed"] - by["cet6"]["band_new_words"], 363)
        self.assertEqual(by["junior"]["kpi_status"], "descriptive_only")
        self.assertEqual(by["primary_low"]["kpi_status"], "descriptive_only")
        self.assertEqual(by["junior"]["legacy_kpi_status"], "below_legacy_target")
        self.assertEqual(by["primary_low"]["legacy_kpi_status"], "meets_legacy_target")
        self.assertEqual(by["junior"]["display_aliases"]["gap_fill"], "below_band_1")
        self.assertEqual(by["junior"]["display_aliases"]["review"], "below_band_2plus")
        self.assertEqual(len(by["junior"]["remediation_pack"]["sample_words"]), 24)
        self.assertEqual(len(by["senior"]["review_pack"]["sample_words"]), 24)

    def test_calendar_topic_and_primary_cleanup(self):
        v = _j("learning_pack_v198.json")["curriculum_volume_v198"]
        cal = v["calendar_normalization_v198"]
        self.assertEqual(cal["modes"]["school_sync"]["total_weeks"], 522)
        self.assertEqual(cal["modes"]["school_sync"]["years_by_base"], {"school_calendar_36": 14.5, "self_study_48": 10.88, "all_year_52": 10.04})
        self.assertEqual(cal["modes"]["standard_sustainable"]["total_weeks"], 466)
        self.assertEqual(cal["modes"]["standard_sustainable"]["years_by_base"]["self_study_48"], 9.71)
        self.assertEqual(cal["modes"]["accelerated_sprint"]["total_weeks"], 267)
        self.assertEqual(cal["modes"]["accelerated_sprint"]["years_by_base"]["all_year_52"], 5.13)
        ca = cal["school_sync_calendar_audit"]
        self.assertEqual((ca["real_school_college_weeks_reference"], ca["excess_weeks_vs_reference"], ca["exceeds_real_school_calendar"], ca["aligned_with_real_school_calendar"]), (522, 0, False, True))
        self.assertEqual(ca["breakdown"], {"primary": 216, "bridge_optional_not_counted": 0, "junior": 108, "senior": 108, "cet4": 36, "cet6": 54, "total": 522})
        self.assertIn("522 周校准版", ca["label_recommended"])
        tm = v["topic_multilabel_v198"]
        self.assertEqual(tm["policy"]["general_share_target_pct"], 50.0)
        self.assertEqual(tm["by_stage"]["junior"]["general_primary_share_pct"], 58.2)
        self.assertEqual(tm["by_stage"]["junior"]["general_target_status"], "needs_manual_review")
        self.assertGreater(tm["by_stage"]["junior"]["multi_label_word_count"], 0)
        ph = v["primary_high_cleanup_v198"]
        self.assertEqual((ph["child_eligible_pct"], ph["child_eligible_target_pct"], ph["minimum_replacements_for_95pct"], len(ph["words_for_review"])), (87.2, 95.0, 20, 32))
        self.assertIn("however", ph["words_for_review"])
        html = (ROOT / "dist" / "cijie-learning-loop-v1.98.html").read_text(encoding="utf-8")
        for k in ("v1.98 诊断入口 / 校历校准 / 带位纯度天花板 / 文本覆盖率", "读前支撑词"):
            self.assertIn(k, html)

    def test_v198_diagnostic_and_feasibility(self):
        v = _j("learning_pack_v198.json")["curriculum_volume_v198"]
        d = v["diagnostic_entry_plans_v198"]
        self.assertEqual(d["schema"], "cijie-diagnostic-entry-v198-1.0")
        self.assertTrue(d["synthetic"] and not d["human_review"])
        sb = {st: d["by_stage"][st]["profiles"]["school_baseline"] for st in cijie.STAGE_ORDER_v198}
        self.assertEqual(sb["junior"]["effective_new_words"], 626)
        self.assertEqual(sb["junior"]["known_skip_words"], 394)
        self.assertEqual(sb["senior"]["effective_new_words"], 730)
        self.assertEqual(sb["senior"]["effective_engaged_words"], 830)
        self.assertEqual(sb["cet4"]["effective_engaged_words"], 458)
        self.assertEqual(sb["cet6"]["effective_engaged_words"], 674)
        self.assertEqual(sb["cet4"]["effective_new_words"], 387)
        self.assertEqual(sb["cet6"]["effective_new_words"], 515)
        self.assertEqual(sb["primary_low"]["effective_new_words"], 150)
        bp = v["band_purity_feasibility_v198"]
        self.assertEqual(bp["policy"]["mode"], "descriptive_only")
        self.assertFalse(bp["policy"]["hard_kpi_active"])
        self.assertEqual(bp["band_distribution_in_5600"], {"G1": 256, "G2": 349, "G3": 1467, "G4": 1101, "G5": 1051, "G6": 788, "G7": 588})
        self.assertEqual((bp["total_ceiling_band_new_words"], bp["total_capacity_words"], bp["total_ceiling_pct"]), (4227, 5600, 75.5))
        self.assertEqual(bp["by_stage"]["cet6"]["ceiling_band_purity_pct"], 39.2)
        self.assertEqual(bp["by_stage"]["senior"]["ceiling_band_purity_pct"], 75.1)
        self.assertIn("cet6", bp["infeasible_legacy_kpis"])

    def test_v198_primary_tier_and_text_coverage(self):
        v = _j("learning_pack_v198.json")["curriculum_volume_v198"]
        ph = v["primary_high_tier_v198"]
        self.assertEqual((ph["words_total"], ph["productive_core_count"], ph["receptive_only_count"], ph["defer_to_bridge_count"], ph["register_override_count"]), (250, 218, 27, 5, 10))
        self.assertEqual(ph["academic_or_formal_effective_pct"], 0.0)
        self.assertEqual(ph["productive_age_eligible_pct"], 100.0)
        self.assertEqual(ph["recognition_age_appropriate_pct"], 98.0)
        self.assertTrue(ph["meets_productive_target"] and ph["meets_recognition_target"] and ph["meets_academic_target"])
        self.assertEqual(set(ph["defer_to_bridge_words"]), {"quite", "whole", "perhaps", "rather", "however"})
        tc = v["text_coverage_v198"]
        got = {s: tc["by_stage"][s]["coverage_pct"] for s in cijie.STAGE_ORDER_v198}
        self.assertEqual(got, {"primary_low": 65.2, "primary_mid": 80.0, "primary_high": 90.6, "bridge": 91.9, "junior": 96.5, "senior": 97.2, "cet4": 97.7, "cet6": 98.0})
        self.assertEqual(set(tc["stages_below_target"]), {"primary_low", "primary_mid", "primary_high", "bridge", "cet4"})
        build = _j("learning_app_build_v198.json")
        self.assertTrue(build["curriculum_volume"]["text_coverage_v198"]["by_stage"]["primary_low"]["avg_support_words_per_week"] > 0)

    def test_static_contracts_and_docs(self):
        b = _j("learning_app_build_v198.json")
        self.assertEqual(len(b["stages"]), 8)
        self.assertEqual(b["curriculum_volume"]["total_family_equivalent_words"], 5341)
        self.assertEqual(hashlib.sha256((ROOT / "dist" / "cijie-learning-loop-v1.98.html").read_bytes()).hexdigest(), b["html_sha256"])
        self.assertEqual(_j("learning_app_audit_v198.json")["passed"], 137)
        self.assertEqual(_j("pwa_e2e_v198.json")["passed"], 19)
        self.assertEqual(_j("doc_consistency_v198.json")["passed"], _j("doc_consistency_v198.json")["total"])
        self.assertTrue((ROOT / "docs" / "LEARNING_LOOP_v1.98.md").is_file())
        self.assertTrue((ROOT / "docs" / "UPGRADE_NOTES_v1.98.md").is_file())
        html = (ROOT / "dist" / "cijie-learning-loop-v1.98.html").read_text(encoding="utf-8")
        self.assertIn("cijie_learning_state_v198", html)
        self.assertIn("CET-4 衔接复习包", html)
        self.assertIn("CET-6 衔接复习包", html)
        self.assertNotIn("共 175 周", html)


if __name__ == "__main__":
    unittest.main()