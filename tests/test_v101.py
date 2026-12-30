# -*- coding: utf-8 -*-
"""v2.1.0 治理层测试：五层能力目标、CET 拓展候选包、证据状态、审查清单与对外口径。"""
from __future__ import annotations

import unittest
from pathlib import Path

import cijie
from cijie.learning_loop_v210 import STORAGE_POLICY_v210, build_learning_pack_v210

ROOT = Path(__file__).resolve().parents[1]


class TestV210AbilityAndEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = build_learning_pack_v210()
        cls.vol = cls.pack["curriculum_volume_v210"]

    def test_version_and_storage_migration(self):
        self.assertEqual(cijie.__version__, "2.1.0")
        self.assertEqual(STORAGE_POLICY_v210["local_storage_prefix"], "cijie_learning_loop_v210_state_")
        self.assertIn("cijie_learning_loop_v200_state_", STORAGE_POLICY_v210["legacy_prefixes"])

    def test_ability_tiers_are_planning_targets(self):
        at = self.vol["ability_tiers_v210"]
        self.assertEqual(at["schema"], "cijie-ability-tiers-v210-1.0")
        fin = at["summary"]["final_tier_targets"]
        self.assertEqual(fin["recognition"]["target_words"], 5600)
        self.assertEqual(fin["listening"]["target_words"], 5320)
        self.assertEqual(fin["phonics"]["target_words"], 5040)
        self.assertEqual(fin["spelling"]["target_words"], 5040)
        self.assertEqual(fin["production"]["target_words"], 4480)
        self.assertEqual(at["by_stage"]["cet6"]["evidence_status"], "planning_target_not_measured")
        self.assertTrue(at["synthetic"])
        self.assertFalse(at["human_review"])

    def test_exam_extension_not_in_core(self):
        ex = self.vol["exam_extension_v210"]
        self.assertEqual(ex["cet4_extension"]["candidate_count"], 400)
        self.assertEqual(ex["cet6_extension"]["candidate_count"], 700)
        in_core = set()
        for stage_packs in (self.pack["stage_course_packs"], self.pack["stage_advanced_packs"]):
            for stage in stage_packs.values():
                for week in stage.get("weeks", []):
                    for w in week.get("new_words", []):
                        in_core.add(str(w).lower())
        for bucket in ("cet4_extension", "cet6_extension"):
            for item in ex[bucket]["candidates"]:
                self.assertNotIn(item["w"], in_core)
        self.assertEqual(ex["adult_induction"]["family_equivalent_after_bridge"], 922)
        self.assertEqual(ex["adult_induction"]["status"], "design_only_not_authored")

    def test_evidence_status_is_honest(self):
        ev = self.vol["evidence_status_v210"]
        self.assertTrue(ev["synthetic_content"])
        self.assertEqual(ev["human_reviewed_content"], 0)
        self.assertEqual(ev["real_teacher_reviewed"], 0)
        self.assertEqual(ev["real_student_trials"], 0)
        self.assertFalse(ev["real_mobile_browser_matrix"])
        self.assertFalse(ev["audio_production_completed"])
        self.assertFalse(ev["audio_licensing_completed"])
        self.assertFalse(ev["minor_data_compliance_completed"])
        self.assertFalse(ev["trademark_copyright_registration_completed"])
        self.assertTrue(any(x["status"] == "not_started" for x in ev["levels"]))

    def test_review_checklists(self):
        rc = self.vol["review_checklists_v210"]
        self.assertEqual(rc["age_appropriateness"]["primary_ineligible_word_count"], 32)
        self.assertEqual(rc["primary_bridge"]["compact_bridge_word_count"], 84)
        self.assertEqual(rc["depth_first_batch"]["planned_count"], 200)
        self.assertEqual(rc["reader_rewrite"]["tokens_to_convert"], 689)
        self.assertEqual(rc["age_appropriateness"]["status"], "pending_human_review")

    def test_volume_communication(self):
        vc = self.vol["volume_communication_v210"]
        fm = vc["four_layer_metrics"]
        self.assertEqual((fm["core_content_words"], fm["word_families"], fm["content_equivalent_words"], fm["family_equivalent_words"]),
                         (5600, 5083, 5858, 5341))
        self.assertTrue(any("配套" in x for x in vc["forbidden_wording"]))
        self.assertTrue(any("提分" in x for x in vc["forbidden_wording"]))

    def test_html_contains_new_panels(self):
        html = (ROOT / "dist" / "cijie-learning-loop-v2.1.html").read_text(encoding="utf-8")
        for token in ("五层词汇能力目标", "CET-4 / CET-6 考试拓展候选包与成人先导包",
                      "真实证据状态看板", "适龄、衔接与内容深度人工复核清单",
                      "对外词汇量说明书"):
            self.assertIn(token, html)


if __name__ == "__main__":
    unittest.main()
