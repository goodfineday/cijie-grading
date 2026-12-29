# -*- coding: utf-8 -*-
"""v1.89.0 回归测试：六学段词量重排、课程包与累计预设对齐、可变周词数读本与学习应用 5.0。"""
from __future__ import annotations

import unittest
from pathlib import Path

import cijie
from cijie import learning_loop_v189 as v189

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "reports" / "v1.18"


def _j(name: str):
    import json
    return json.loads((R / name).read_text(encoding="utf-8"))


class V189Tests(unittest.TestCase):
    def test_version_and_exports(self):
        self.assertEqual(cijie.__version__, "1.95.0")
        for name in ("STAGE_SPECS_V189", "CUMULATIVE_TARGETS_V189", "STORAGE_POLICY_V189", "PWA_POLICY_V189",
                     "build_course_packs_v189", "build_advanced_packs_v189", "build_course_map_v189",
                     "preset_words_v189", "eligible_preset_words_v189", "build_learning_pack_v189",
                     "new_learning_state_v189", "record_practice_v189", "build_learning_insights_v189"):
            self.assertTrue(hasattr(cijie, name), name)

    def test_stage_targets_and_cumulative(self):
        self.assertEqual({k: v["total_words"] for k, v in v189.STAGE_SPECS_V189.items()},
                         {"primary_low": 150, "primary_mid": 240, "primary_high": 250, "bridge": 140, "junior": 1020, "senior": 1400})
        self.assertEqual(sum(v["total_words"] for v in v189.STAGE_SPECS_V189.values()), 3200)
        self.assertEqual(v189.CUMULATIVE_TARGETS_V189,
                         {"primary_low": 150, "primary_mid": 390, "primary_high": 640, "bridge": 780, "junior": 1800, "senior": 3200})
        self.assertEqual(sum(v["weeks"] for v in v189.STAGE_SPECS_V189.values()), 181)
        self.assertEqual({k: v["week_words"] for k, v in v189.STAGE_SPECS_V189.items()},
                         {"primary_low": 10, "primary_mid": 12, "primary_high": 10, "bridge": 10, "junior": 20, "senior": 25})

    def test_curriculum_benchmarks(self):
        ranges = {b["key"]: tuple(b["range"]) for b in v189.CURRICULUM_BENCHMARKS_V189}
        self.assertEqual(ranges["primary_2"], (500, 800))
        self.assertEqual(ranges["junior_3plus"], (1600, 2000))
        self.assertEqual(ranges["senior_selective"], (3000, 3200))
        self.assertEqual(ranges["senior_elective"], (4000, 4200))

    def test_pack_volume_and_alignment(self):
        p = _j("learning_pack_v189.json")
        self.assertEqual((p["version"], p["schema"], p["app_schema"]), ("1.89.0", "cijie-learning-pack-v189-1.0", "cijie-learning-app-v189-1.0"))
        cs = p["course_summary"]
        self.assertEqual((cs["core_words_total"], cs["advanced_words_total"], cs["total_course_words"]), (1774, 1426, 3200))
        self.assertEqual((cs["total_weeks"], cs["weekly_reader_rows"], cs["anchor_stories_unique"], cs["anchor_story_assignments"]),
                         (181, 181, 12, 24))
        pa = p["curriculum_volume_v189"]["preset_alignment"]
        self.assertEqual(pa["primary_high_vs_primary_core"]["overlap_all_pct"], 95.0)
        self.assertEqual(pa["primary_high_vs_primary_core"]["eligible_coverage_pct"], 100.0)
        self.assertEqual(pa["junior_vs_junior_core"]["eligible_coverage_pct"], 100.0)
        self.assertEqual(pa["senior_vs_senior_core"]["overlap_all_pct"], 99.1)
        self.assertEqual(pa["senior_vs_senior_elective"]["overlap_all_pct"], 100.0)
        self.assertEqual(p["curriculum_volume_v189"]["excluded_word_checks"], {})
        self.assertEqual(p["reader_precheck_summary"]["flagged"], 0)

    def test_band_and_pos_balance(self):
        v = _j("curriculum_volume_v189.json")
        rows = {x["stage"]: x for x in v["stages"]}
        self.assertEqual(rows["primary_low"]["bands"], {"G1": 150})
        self.assertEqual(rows["primary_mid"]["bands"], {"G2": 240})
        self.assertTrue(set(rows["primary_high"]["bands"]) <= {"G1", "G2", "G3"})
        self.assertGreaterEqual(rows["primary_low"]["pos"]["verb"], 12)
        self.assertGreaterEqual(rows["primary_high"]["pos"]["verb"], 20)
        self.assertLessEqual(rows["senior"]["bands"].get("G7", 0), 100)
        self.assertGreaterEqual(rows["senior"]["bands"].get("G3", 0), 400)

    def test_weekly_loads_and_reader_ids(self):
        p = _j("learning_pack_v189.json")
        for s, pack in p["stage_course_packs"].items():
            self.assertTrue(all(len(w["target_words"]) == pack["week_words"] for w in pack["weeks"]), s)
            self.assertTrue(all(str(w["passage"]["id"]).startswith("wr189_") for w in pack["weeks"]), s)
        for s, pack in p["stage_advanced_packs"].items():
            self.assertTrue(all(len(w["target_words"]) == pack["week_words"] for w in pack["weeks"]), s)

    def test_audio_and_anchor(self):
        p = _j("learning_pack_v189.json")
        am = p["audio_manifest_summary"]
        self.assertEqual((am["version"], am["rows"], am["bundled_audio_files"]), ("1.89.0", 6593, 0))
        self.assertEqual((am["word_rows"], am["sentence_rows"], am["passage_rows"], am["anchor_story_rows"]), (3200, 3200, 181, 12))
        for s in v189.STAGE_ORDER_V189:
            self.assertEqual(p["stage_course_packs"][s]["anchor_story_count"], 2)

    def test_state_and_insights(self):
        st = v189.new_learning_state_v189()
        self.assertEqual((st["schema"], st["version"], st["rev"]), (v189.STATE_SCHEMA_V189, "1.95.0", 0))
        a = v189.record_practice_v189(st, "like", True, mode="dictation", date="2026-12-28")
        self.assertEqual((a["rev"], a["schema"]), (1, v189.STATE_SCHEMA_V189))
        ins = v189.build_learning_insights_v189(a, "2026-12-28")
        self.assertEqual(ins["schema"], v189.INSIGHTS_SCHEMA_V189)
        self.assertTrue(ins["rule_based"] and ins["not_assessment"])
        self.assertEqual(v189.normalize_state_v189({"schema": "cijie-learning-state-v188-1.0", "stage": "primary_mid"})["schema"], v189.STATE_SCHEMA_V189)

    def test_audit_e2e_and_contracts(self):
        a = _j("learning_app_audit_v189.json")
        self.assertTrue(a["all_passed"])
        self.assertEqual((a["passed"], a["failed"]), (57, 0))
        e = _j("pwa_e2e_v189.json")
        self.assertEqual((e["passed"], e["failed"], e["all_passed"]), (18, 0, True))
        b = _j("learning_app_build_v189.json")
        self.assertEqual(b["pwa_contract"]["cache_name"], "cijie-pwa-v1.89.0")
        self.assertEqual(b["storage_contract"]["local_storage_prefix"], "cijie_learning_loop_v189_state_")


if __name__ == "__main__":
    unittest.main()