# -*- coding: utf-8 -*-
"""v2.0.0（学习应用 7.0）治理层回归测试：三线目标、连续诊断、年级学期矩阵、深度队列、读本改写队列、成人路径。"""
from __future__ import annotations

import unittest

import cijie
from cijie.learning_loop_v200 import build_learning_pack_v200


class TestV200Governance(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pack = build_learning_pack_v200()
        cls.vol = cls.pack["curriculum_volume_v200"]

    def test_version(self) -> None:
        self.assertEqual(cijie.__version__, "2.2.0")
        self.assertEqual(self.pack["version"], "2.2.0")

    def test_six_governance_keys_present(self) -> None:
        for key in (
            "three_line_targets_v200",
            "continuous_diagnostic_v200",
            "grade_term_load_matrix_v200",
            "depth_priority_queue_v200",
            "reader_rewrite_queue_v200",
            "adult_path_v200",
        ):
            self.assertIn(key, self.vol, key)

    def test_three_line_targets(self) -> None:
        tl = self.vol["three_line_targets_v200"]
        by = tl["by_stage"]
        self.assertEqual(by["primary_high"]["floor"], 605)
        self.assertEqual(by["primary_high"]["standard"], 705)
        self.assertEqual(by["primary_high"]["extension"], 805)
        self.assertEqual(by["junior"]["standard"], 1800)
        self.assertEqual(by["senior"]["standard"], 3100)
        self.assertEqual(by["cet4"]["standard"], 4100)
        self.assertEqual(by["cet6"]["standard"], 5418)
        self.assertTrue(by["cet4"]["meets_standard_within_tolerance"])
        self.assertTrue(by["cet6"]["meets_standard_within_tolerance"])
        tg = tl["third_grade_start"]
        self.assertEqual(tg["default_exit_family_equivalent"], 621)
        self.assertEqual(tg["compact_bridge_word_count"], 84)
        self.assertEqual(tg["after_compact_bridge_family_equivalent"], 705)
        self.assertTrue(tg["compact_bridge_reaches_standard"])

    def test_continuous_diagnostic(self) -> None:
        c = self.vol["continuous_diagnostic_v200"]
        s = c["summary"]
        self.assertEqual(len(c["scenarios"]), 8)
        self.assertEqual(s["zero_prior_weeks"], 604)
        self.assertEqual(s["school_baseline_weeks"], 522)
        self.assertEqual(s["strong_self_weeks"], 522)
        self.assertEqual(s["rate_95_weeks"], 522)
        self.assertEqual(s["weeks_at_40_pct"], 538)
        for sc in c["scenarios"]:
            self.assertTrue(sc["synthetic"])
            self.assertFalse(sc["human_review"])

    def test_grade_term_load_matrix(self) -> None:
        g = self.vol["grade_term_load_matrix_v200"]
        sb = g["by_profile"]["school_baseline"]
        self.assertEqual(sb["total_terms"], 29)
        self.assertTrue(sb["all_school_terms_fit_cap"])
        self.assertEqual(sb["peak_weekly_engaged"], 12.72)
        self.assertIn("高三下", sb["review_only_terms"])
        self.assertTrue(g["by_profile"]["strong_self_learner"]["all_school_terms_fit_cap"])
        self.assertFalse(g["by_profile"]["zero_prior"]["all_school_terms_fit_cap"])
        self.assertEqual(g["by_profile"]["zero_prior"]["peak_weekly_engaged"], 27.78)

    def test_depth_priority_queue(self) -> None:
        d = self.vol["depth_priority_queue_v200"]
        self.assertEqual(d["current"]["words"], 5600)
        self.assertEqual(d["current"]["three_layer_complete_count"], 456)
        self.assertEqual(d["current"]["three_layer_complete_pct"], 8.1)
        self.assertEqual(list(d["by_stage"].keys()), ["cet4", "cet6", "senior", "junior"])
        bp = d["batch_plan"]
        self.assertEqual(bp["next_batch_size"], 200)
        self.assertEqual(bp["predicted_complete_after_batch"], 656)
        self.assertEqual(bp["predicted_pct_after_batch"], 11.7)
        self.assertEqual(bp["gap_to_30_pct_words"], 1224)
        self.assertEqual(bp["gap_to_50_pct_words"], 2344)
        self.assertEqual(sum(len(v) for v in bp["batch_words_by_stage"].values()), 200)
        self.assertEqual(set(bp["batch_words_by_stage"]), {"cet4", "cet6", "senior", "junior"})

    def test_reader_rewrite_queue(self) -> None:
        r = self.vol["reader_rewrite_queue_v200"]
        self.assertEqual(set(r["stages_below_target"]), {"primary_low", "primary_mid", "primary_high", "bridge"})
        self.assertNotIn("cet4", r["queue"])
        self.assertEqual(r["queue"]["primary_low"]["tokens_to_convert_to_known"], 321)
        self.assertEqual(r["queue"]["primary_mid"]["tokens_to_convert_to_known"], 259)
        self.assertEqual(r["queue"]["primary_high"]["tokens_to_convert_to_known"], 77)
        self.assertEqual(r["queue"]["bridge"]["tokens_to_convert_to_known"], 32)
        self.assertEqual(r["policy"]["target_pct"], 95.0)
        self.assertIn("不增加课程总量", r["policy"]["rule"])

    def test_adult_path(self) -> None:
        a = self.vol["adult_path_v200"]
        self.assertEqual(a["k12_full_path_weeks"], 604)
        self.assertEqual(a["adult_cet_path"]["school_baseline_weeks"], 90)
        self.assertEqual(a["adult_cet_path"]["zero_prior_cet_only_weeks"], 172)
        self.assertEqual(a["k12_full_path_weeks"], 522 + 82)

    def test_panels_embedded_in_built_html(self) -> None:
        from pathlib import Path

        html = (Path(__file__).resolve().parents[1] / "dist" / "cijie-learning-loop-v2.0.html").read_text(encoding="utf-8")
        for marker in ("三线目标：保底 / 标准 / 拓展", "连续已会率诊断敏感性", "年级—学期负荷矩阵",
                       "高学段内容深度补齐队列", "低龄读本改写队列", "K-12 与成人 CET 路径分离"):
            self.assertIn(marker, html)


if __name__ == "__main__":
    unittest.main()
