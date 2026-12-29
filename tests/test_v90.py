# -*- coding: utf-8 -*-
"""v1.90.0 回归测试：八学段新增大学英语四级 CET-4 / 六级 CET-6、267 周课程与学习应用 6.0。"""
from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path

import cijie
from cijie import learning_loop_v190 as v190

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "reports" / "v1.18"


def _j(name: str):
    return json.loads((R / name).read_text(encoding="utf-8"))


class V190Tests(unittest.TestCase):
    def test_version_and_exports(self):
        self.assertEqual(cijie.__version__, "1.93.0")
        for name in ("STAGE_ORDER_V190", "STAGE_SPECS_V190", "CUMULATIVE_TARGETS_V190", "CURRICULUM_BENCHMARKS_V190",
                     "STORAGE_POLICY_V190", "PWA_POLICY_V190", "build_course_packs_v190", "build_advanced_packs_v190",
                     "build_course_map_v190", "preset_words_v190", "eligible_preset_words_v190", "build_learning_pack_v190",
                     "new_learning_state_v190", "record_practice_v190", "build_learning_insights_v190",
                     "load_anchor_stories_v190", "audit_anchor_stories_v190", "build_placement_test_v190"):
            self.assertTrue(hasattr(cijie, name), name)

    def test_stage_targets_and_cumulative(self):
        self.assertEqual(tuple(v190.STAGE_ORDER_V190), ("primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior", "cet4", "cet6"))
        self.assertEqual({k: v["total_words"] for k, v in v190.STAGE_SPECS_V190.items()},
                         {"primary_low": 150, "primary_mid": 240, "primary_high": 250, "bridge": 140, "junior": 1020, "senior": 1400, "cet4": 900, "cet6": 1500})
        self.assertEqual(sum(v["total_words"] for v in v190.STAGE_SPECS_V190.values()), 5600)
        self.assertEqual(v190.CUMULATIVE_TARGETS_V190,
                         {"primary_low": 150, "primary_mid": 390, "primary_high": 640, "bridge": 780, "junior": 1800, "senior": 3200, "cet4": 4100, "cet6": 5600})
        self.assertEqual(sum(v["weeks"] for v in v190.STAGE_SPECS_V190.values()), 267)
        self.assertEqual({k: v["week_words"] for k, v in v190.STAGE_SPECS_V190.items()},
                         {"primary_low": 10, "primary_mid": 12, "primary_high": 10, "bridge": 10, "junior": 20, "senior": 25, "cet4": 25, "cet6": 30})
        self.assertEqual((v190.STAGE_SPECS_V190["cet4"]["core_words"], v190.STAGE_SPECS_V190["cet4"]["advanced_words"], v190.STAGE_SPECS_V190["cet4"]["daily_minutes"]), (500, 400, 25))
        self.assertEqual((v190.STAGE_SPECS_V190["cet6"]["core_words"], v190.STAGE_SPECS_V190["cet6"]["advanced_words"], v190.STAGE_SPECS_V190["cet6"]["daily_minutes"]), (750, 750, 30))

    def test_curriculum_benchmarks(self):
        ranges = {b["key"]: tuple(b["range"]) for b in v190.CURRICULUM_BENCHMARKS_V190}
        for key, val in {"primary_2": (500, 800), "junior_3plus": (1600, 2000), "senior_selective": (3000, 3200),
                         "senior_elective": (4000, 4200), "cet4": (4000, 4500), "cet6": (5500, 6000)}.items():
            self.assertEqual(ranges[key], val, key)

    def test_pack_volume_and_alignment(self):
        p = _j("learning_pack_v190.json")
        self.assertEqual((p["version"], p["schema"], p["app_schema"]), ("1.90.0", "cijie-learning-pack-v190-1.0", "cijie-learning-app-v190-1.0"))
        cs = p["course_summary"]
        self.assertEqual((cs["core_words_total"], cs["advanced_words_total"], cs["total_course_words"]), (3024, 2576, 5600))
        self.assertEqual((cs["total_weeks"], cs["weekly_reader_rows"], cs["anchor_stories_unique"], cs["anchor_story_assignments"]),
                         (267, 267, 16, 32))
        self.assertEqual(cs["placement_items"], 54)
        pa = p["curriculum_volume_v190"]["preset_alignment"]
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
        self.assertEqual(p["curriculum_volume_v190"]["excluded_word_checks"], {})
        self.assertEqual(p["reader_precheck_summary"]["flagged"], 0)
        self.assertIs(p["not_official_curriculum"], True)

    def test_band_and_pos_balance(self):
        v = _j("curriculum_volume_v190.json")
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
        p = _j("learning_pack_v190.json")
        for s, pack in p["stage_course_packs"].items():
            self.assertTrue(all(len(w["target_words"]) == pack["week_words"] for w in pack["weeks"]), s)
            self.assertTrue(all(str(w["passage"]["id"]).startswith("wr190_") for w in pack["weeks"]), s)
        for s, pack in p["stage_advanced_packs"].items():
            self.assertTrue(all(len(w["target_words"]) == pack["week_words"] for w in pack["weeks"]), s)
            self.assertTrue(all(str(w["passage"]["id"]).startswith("wr190_") for w in pack["weeks"]), s)

    def test_audio_and_anchor(self):
        p = _j("learning_pack_v190.json")
        am = p["audio_manifest_summary"]
        self.assertEqual((am["version"], am["rows"], am["bundled_audio_files"]), ("1.90.0", 11483, 0))
        self.assertEqual((am["word_rows"], am["sentence_rows"], am["passage_rows"], am["anchor_story_rows"]), (5600, 5600, 267, 16))
        for s in v190.STAGE_ORDER_V190:
            self.assertEqual(p["stage_course_packs"][s]["anchor_story_count"], 2)
        self.assertEqual(p["anchor_story_audit_summary"]["stories"], 16)
        self.assertTrue(p["anchor_story_audit_summary"]["passed"])

    def test_placement_and_paths(self):
        p = _j("learning_pack_v190.json")
        pl = p["placement"]
        self.assertEqual((pl["schema"], pl["item_count"], len(pl["items"])), ("cijie-placement-v190-1.0", 54, 54))
        self.assertEqual((pl["scoring_thresholds"]["cet4"], pl["scoring_thresholds"]["cet6"]), (44, 50))
        for b in ("CET4", "CET6"):
            self.assertEqual(sum(1 for x in pl["items"] if x.get("band") == b), 6)
        self.assertEqual([x["code"] for x in p["stage_paths"]], list(v190.STAGE_ORDER_V190))
        self.assertEqual({x["code"]: x["entry_stage"] for x in p["entry_routes"]}["cet6_start"], "cet6")
        self.assertEqual([x["stage"] for x in p["capability_map"]], list(v190.STAGE_ORDER_V190))

    def test_state_and_insights(self):
        st = v190.new_learning_state_v190()
        self.assertEqual((st["schema"], st["version"], st["rev"]), (v190.STATE_SCHEMA_V190, "1.93.0", 0))
        a = v190.record_practice_v190(st, "campus", True, mode="dictation", date="2026-12-28")
        self.assertEqual((a["rev"], a["schema"]), (1, v190.STATE_SCHEMA_V190))
        ins = v190.build_learning_insights_v190(a, "2026-12-28")
        self.assertEqual(ins["schema"], v190.INSIGHTS_SCHEMA_V190)
        self.assertTrue(ins["rule_based"] and ins["not_assessment"])
        self.assertEqual(v190.normalize_state_v190({"schema": "cijie-learning-state-v189-1.0", "stage": "senior"})["schema"], v190.STATE_SCHEMA_V190)

    def test_audit_e2e_and_contracts(self):
        a = _j("learning_app_audit_v190.json")
        self.assertTrue(a["all_passed"])
        self.assertEqual((a["passed"], a["failed"]), (81, 0))
        e = _j("pwa_e2e_v190.json")
        self.assertEqual((e["passed"], e["failed"], e["all_passed"]), (18, 0, True))
        b = _j("learning_app_build_v190.json")
        self.assertEqual(b["pwa_contract"]["cache_name"], "cijie-pwa-v1.90.0")
        self.assertEqual(b["storage_contract"]["local_storage_prefix"], "cijie_learning_loop_v190_state_")
        h = ROOT / "dist" / "cijie-learning-loop-v1.90.html"
        self.assertEqual(hashlib.sha256(h.read_bytes()).hexdigest(), b["html_sha256"])


if __name__ == "__main__":
    unittest.main()