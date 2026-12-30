# -*- coding: utf-8 -*-
"""v1.91.0 回归测试：八学段词量治理、基础段/提升段口径、高中里程碑、CET-6 覆盖修复与学习应用 6.1。"""
from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path

import cijie
from cijie import learning_loop_v191 as v191

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "reports" / "v1.18"


def _j(name: str):
    return json.loads((R / name).read_text(encoding="utf-8"))


class V191Tests(unittest.TestCase):
    def test_version_and_exports(self):
        self.assertEqual(cijie.__version__, "1.99.0")
        for name in ("STAGE_ORDER_V191", "STAGE_SPECS_V191", "CUMULATIVE_TARGETS_V191", "CURRICULUM_BENCHMARKS_V191",
                     "STORAGE_POLICY_V191", "PWA_POLICY_V191", "build_course_packs_v191", "build_advanced_packs_v191",
                     "build_course_map_v191", "preset_words_v191", "eligible_preset_words_v191", "build_learning_pack_v191",
                     "new_learning_state_v191", "record_practice_v191", "build_learning_insights_v191",
                     "load_anchor_stories_v191", "audit_anchor_stories_v191", "build_placement_test_v191"):
            self.assertTrue(hasattr(cijie, name), name)

    def test_stage_targets_and_cumulative(self):
        self.assertEqual(tuple(v191.STAGE_ORDER_V191), ("primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior", "cet4", "cet6"))
        self.assertEqual({k: v["total_words"] for k, v in v191.STAGE_SPECS_V191.items()},
                         {"primary_low": 150, "primary_mid": 240, "primary_high": 250, "bridge": 140, "junior": 1020, "senior": 1400, "cet4": 900, "cet6": 1500})
        self.assertEqual(sum(v["total_words"] for v in v191.STAGE_SPECS_V191.values()), 5600)
        self.assertEqual(v191.CUMULATIVE_TARGETS_V191,
                         {"primary_low": 150, "primary_mid": 390, "primary_high": 640, "bridge": 780, "junior": 1800, "senior": 3200, "cet4": 4100, "cet6": 5600})
        self.assertEqual(sum(v["weeks"] for v in v191.STAGE_SPECS_V191.values()), 267)
        self.assertEqual({k: v["week_words"] for k, v in v191.STAGE_SPECS_V191.items()},
                         {"primary_low": 10, "primary_mid": 12, "primary_high": 10, "bridge": 10, "junior": 20, "senior": 25, "cet4": 25, "cet6": 30})
        self.assertEqual((v191.STAGE_SPECS_V191["cet4"]["core_words"], v191.STAGE_SPECS_V191["cet4"]["advanced_words"], v191.STAGE_SPECS_V191["cet4"]["daily_minutes"]), (500, 400, 25))
        self.assertEqual((v191.STAGE_SPECS_V191["cet6"]["core_words"], v191.STAGE_SPECS_V191["cet6"]["advanced_words"], v191.STAGE_SPECS_V191["cet6"]["daily_minutes"]), (750, 750, 30))

    def test_curriculum_benchmarks(self):
        ranges = {b["key"]: tuple(b["range"]) for b in v191.CURRICULUM_BENCHMARKS_V191}
        for key, val in {"primary_2": (500, 800), "junior_3plus": (1600, 2000), "senior_selective": (3000, 3200),
                         "senior_elective": (4000, 4200), "cet4": (4000, 4500), "cet6": (5500, 6000)}.items():
            self.assertEqual(ranges[key], val, key)

    def test_pack_volume_and_alignment(self):
        p = _j("learning_pack_v191.json")
        self.assertEqual((p["version"], p["schema"], p["app_schema"]), ("1.91.0", "cijie-learning-pack-v191-1.0", "cijie-learning-app-v191-1.0"))
        cs = p["course_summary"]
        self.assertEqual((cs["core_words_total"], cs["advanced_words_total"], cs["total_course_words"]), (3024, 2576, 5600))
        self.assertEqual((cs["total_weeks"], cs["weekly_reader_rows"], cs["anchor_stories_unique"], cs["anchor_story_assignments"]),
                         (267, 267, 16, 32))
        self.assertEqual(cs["placement_items"], 54)
        pa = p["curriculum_volume_v191"]["preset_alignment"]
        self.assertEqual(pa["primary_high_vs_primary_core"]["overlap_all_pct"], 95.0)
        self.assertEqual(pa["primary_high_vs_primary_core"]["eligible_coverage_pct"], 100.0)
        self.assertEqual(pa["junior_vs_junior_core"]["eligible_coverage_pct"], 100.0)
        self.assertEqual(pa["senior_vs_senior_core"]["overlap_all_pct"], 99.1)
        self.assertEqual(pa["senior_vs_senior_elective"]["overlap_all_pct"], 100.0)
        self.assertEqual(pa["senior_vs_cet4_core"]["overlap_all_pct"], 100.0)
        self.assertEqual(pa["cet4_vs_cet4_core"]["overlap_all_pct"], 100.0)
        self.assertEqual(pa["cet4_vs_cet4_core"]["eligible_coverage_pct"], 98.5)
        self.assertEqual(pa["cet6_vs_cet6_core"]["overlap_all_pct"], 100.0)
        self.assertEqual(pa["cet6_vs_cet6_core"]["eligible_coverage_pct"], 99.1)
        self.assertEqual(pa["cet6_vs_cet4_core"]["eligible_coverage_pct"], 100.0)
        self.assertEqual(pa["cet6_vs_cet4_core"]["overlap_all"], 4163)
        self.assertEqual(p["curriculum_volume_v191"]["excluded_word_checks"], {})
        self.assertEqual(p["reader_precheck_summary"]["flagged"], 0)
        self.assertIs(p["not_official_curriculum"], True)

    def test_volume_governance_fields(self):
        p = _j("learning_pack_v191.json")
        v = p["curriculum_volume_v191"]
        self.assertEqual(v["track_labels"]["core"]["name_zh"], "基础段")
        self.assertEqual(v["track_labels"]["advanced"]["name_zh"], "提升段")
        self.assertEqual([x["cumulative_words_if_core_only"] for x in v["cumulative"]],
                         [100, 244, 394, 474, 1074, 1774, 2274, 3024])
        self.assertEqual(p["course_summary"]["core_only_cumulative_by_stage"],
                         {"primary_low": 100, "primary_mid": 244, "primary_high": 394, "bridge": 474,
                          "junior": 1074, "senior": 1774, "cet4": 2274, "cet6": 3024})
        self.assertEqual([x["school_weeks_reference"] for x in v["stages"]], [72, 72, 72, 18, 108, 108, 36, 50])
        self.assertEqual([x["sync_week_words"] for x in v["stages"]], [2.1, 3.3, 3.5, 7.8, 9.4, 13.0, 25.0, 30.0])
        self.assertTrue(v["pace_policy"]["weeks_are_course_weeks"])
        self.assertEqual(v["placement_policy"]["title"], "54 题起点诊断")
        self.assertTrue(v["placement_policy"]["not_vocabulary_size_estimate"])
        self.assertIn("5,418", v["official_cet_note"])
        self.assertIn("未复制", v["official_cet_note"])
        self.assertEqual(len(v["optional_branches"]), 1)
        br = v["optional_branches"][0]
        self.assertEqual((br["after_stage"], br["additional_words"], br["weeks"], br["target_cumulative_words"]), ("senior", 665, 27, 3865))
        self.assertEqual(v["optional_branches"][0]["approx_benchmark_total_words"], 4200)
        ms = [m["cumulative_words"] for m in v["stages"][5]["milestones"]]
        self.assertIn(2100, ms)
        self.assertIn(3200, ms)
        self.assertEqual(len(v["preset_accounting"]), 11)
        self.assertEqual((v["preset_accounting"][-2]["preset_total_words"], v["preset_accounting"][-2]["eligible_content_words"]), (4500, 4163))
        self.assertEqual((v["preset_accounting"][-1]["preset_total_words"], v["preset_accounting"][-1]["eligible_content_words"]), (6000, 5651))
        self.assertEqual([x["code"] for x in p["entry_routes"]],
                         ["primary_low_start", "primary_mid_start", "bridge_start", "junior_start", "senior_start", "cet4_start", "cet6_start"])
        self.assertTrue(all("prerequisite_expected_words" in x and x.get("prerequisite_note") for x in p["entry_routes"]))
        for s in v191.STAGE_ORDER_V191:
            sp = next(x for x in p["stage_paths"] if x["code"] == s)
            self.assertIn("基础段 + 提升段", sp["completion_note"])
            self.assertEqual(sp["school_weeks_reference"], v191.STAGE_SCHOOL_WEEKS_V191[s])
            self.assertEqual(sp["foundation_words"], v191.STAGE_SPECS_V191[s]["core_words"])
            self.assertEqual(sp["elevation_words"], v191.STAGE_SPECS_V191[s]["advanced_words"])

    def test_band_and_pos_balance(self):
        v = _j("curriculum_volume_v191.json")
        rows = {x["stage"]: x for x in v["stages"]}
        self.assertEqual(rows["primary_low"]["bands"], {"G1": 150})
        self.assertEqual(rows["primary_mid"]["bands"], {"G2": 240})
        self.assertTrue(set(rows["primary_high"]["bands"]) <= {"G1", "G2", "G3"})
        self.assertGreaterEqual(rows["primary_low"]["pos"]["verb"], 12)
        self.assertGreaterEqual(rows["primary_high"]["pos"]["verb"], 20)
        self.assertLessEqual(rows["senior"]["bands"].get("G7", 0), 100)
        self.assertGreaterEqual(rows["senior"]["bands"].get("G3", 0), 400)
        self.assertEqual(sum(rows["cet4"]["bands"].values()), 900)
        self.assertEqual(sum(rows["cet6"]["bands"].values()), 1500)
        self.assertGreaterEqual(rows["cet6"]["pos"]["noun"], 800)
        self.assertLess(rows["cet6"]["avg_zipf"], rows["cet4"]["avg_zipf"])

    def test_weekly_loads_and_reader_ids(self):
        p = _j("learning_pack_v191.json")
        for s, pack in p["stage_course_packs"].items():
            self.assertTrue(all(len(w["target_words"]) == pack["week_words"] for w in pack["weeks"]), s)
            self.assertTrue(all(str(w["passage"]["id"]).startswith("wr190_") for w in pack["weeks"]), s)
        for s, pack in p["stage_advanced_packs"].items():
            self.assertTrue(all(len(w["target_words"]) == pack["week_words"] for w in pack["weeks"]), s)
            self.assertTrue(all(str(w["passage"]["id"]).startswith("wr190_") for w in pack["weeks"]), s)

    def test_audio_and_anchor(self):
        p = _j("learning_pack_v191.json")
        am = p["audio_manifest_summary"]
        self.assertEqual((am["version"], am["rows"], am["bundled_audio_files"]), ("1.91.0", 11483, 0))
        self.assertEqual((am["word_rows"], am["sentence_rows"], am["passage_rows"], am["anchor_story_rows"]), (5600, 5600, 267, 16))
        for s in v191.STAGE_ORDER_V191:
            self.assertEqual(p["stage_course_packs"][s]["anchor_story_count"], 2)
        self.assertEqual(p["anchor_story_audit_summary"]["stories"], 16)
        self.assertTrue(p["anchor_story_audit_summary"]["passed"])

    def test_placement_and_paths(self):
        p = _j("learning_pack_v191.json")
        pl = p["placement"]
        self.assertEqual((pl["schema"], pl["item_count"], len(pl["items"])), ("cijie-placement-v191-1.0", 54, 54))
        self.assertEqual((pl["scoring_thresholds"]["cet4"], pl["scoring_thresholds"]["cet6"]), (44, 50))
        for b in ("CET4", "CET6"):
            self.assertEqual(sum(1 for x in pl["items"] if x.get("band") == b), 6)
        self.assertEqual([x["code"] for x in p["stage_paths"]], list(v191.STAGE_ORDER_V191))
        self.assertEqual({x["code"]: x["entry_stage"] for x in p["entry_routes"]}["cet6_start"], "cet6")
        self.assertEqual([x["stage"] for x in p["capability_map"]], list(v191.STAGE_ORDER_V191))

    def test_state_and_insights(self):
        st = v191.new_learning_state_v191()
        self.assertEqual((st["schema"], st["version"], st["rev"]), (v191.STATE_SCHEMA_V191, "1.99.0", 0))
        a = v191.record_practice_v191(st, "campus", True, mode="dictation", date="2026-12-28")
        self.assertEqual((a["rev"], a["schema"]), (1, v191.STATE_SCHEMA_V191))
        ins = v191.build_learning_insights_v191(a, "2026-12-28")
        self.assertEqual(ins["schema"], v191.INSIGHTS_SCHEMA_V191)
        self.assertTrue(ins["rule_based"] and ins["not_assessment"])
        self.assertEqual(v191.normalize_state_v191({"schema": "cijie-learning-state-v189-1.0", "stage": "senior"})["schema"], v191.STATE_SCHEMA_V191)

    def test_audit_e2e_and_contracts(self):
        a = _j("learning_app_audit_v191.json")
        self.assertTrue(a["all_passed"])
        self.assertEqual((a["passed"], a["failed"]), (86, 0))
        e = _j("pwa_e2e_v191.json")
        self.assertEqual((e["passed"], e["failed"], e["all_passed"]), (18, 0, True))
        b = _j("learning_app_build_v191.json")
        self.assertEqual(b["pwa_contract"]["cache_name"], "cijie-pwa-v1.91.0")
        self.assertEqual(b["storage_contract"]["local_storage_prefix"], "cijie_learning_loop_v191_state_")
        h = ROOT / "dist" / "cijie-learning-loop-v1.91.html"
        self.assertEqual(hashlib.sha256(h.read_bytes()).hexdigest(), b["html_sha256"])


if __name__ == "__main__":
    unittest.main()