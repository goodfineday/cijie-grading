# -*- coding: utf-8 -*-
"""v2.3.0 回归测试：深度第二批 36 词、全学段诊断精简路径、一页词量卡、CET 拓展展示结构与只读兼容修复。"""
from __future__ import annotations

import inspect
import json
import sys
import unittest
from pathlib import Path

import cijie
from cijie import depth_supplement_v230 as ds230
from cijie import governance_v230 as gv230
from cijie.learning_loop_v230 import STORAGE_POLICY_v230, build_learning_pack_v230

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "reports" / "v1.18"


def _j(name: str):
    return json.loads((R / name).read_text(encoding="utf-8"))


class TestV230Polish(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = build_learning_pack_v230()
        cls.vol = cls.pack["curriculum_volume_v230"]

    def test_version_metadata_and_storage(self):
        self.assertEqual(cijie.__version__, "2.3.0")
        self.assertEqual(cijie.__framework_version__, "CiJie-2.3")
        for rel, needle in (("pyproject.toml", 'version = "2.3.0"'), ("CITATION.cff", "version: 2.3.0"),
                            (".zenodo.json", '"version": "2.3.0"')):
            self.assertIn(needle, (ROOT / rel).read_text(encoding="utf-8"))
        self.assertEqual(STORAGE_POLICY_v230["local_storage_prefix"], "cijie_learning_loop_v230_state_")
        self.assertEqual(self.pack["version"], "2.3.0")

    def test_volume_unchanged_and_layers(self):
        self.assertEqual(self.vol["total_words"], 5600)
        self.assertEqual(self.vol["total_word_families"], 5083)
        self.assertEqual(self.vol["total_equivalent_words"], 5858)
        self.assertEqual(self.vol["total_family_equivalent_words"], 5341)
        self.assertEqual(self.vol["total_weeks"], 267)
        self.assertEqual([s["total_words"] for s in self.vol["stages"]],
                         [150, 240, 250, 140, 1020, 1400, 900, 1500])

    def test_depth_batch_v230_injected_and_cumulative_60(self):
        self.assertEqual(len(ds230.DEPTH_SUPPLEMENT_V230), 36)
        self.assertEqual(gv230.depth_phrase_report_v230.__name__, "depth_phrase_report_v230")
        hits230 = hits220 = 0
        for coll in ("stage_course_packs", "stage_advanced_packs"):
            for pack in self.pack[coll].values():
                for card in pack["cards"]:
                    src = card.get("depth_supplement_source_v230")
                    if src == "authored_depth_batch_v230_synthetic":
                        hits230 += 1
                        self.assertTrue(card["has_depth"])
                        self.assertTrue(card["senses"] and card["phrases"] and card["usage"])
                    elif src == "authored_depth_batch_v220_synthetic":
                        hits220 += 1
        self.assertEqual((hits230, hits220), (36, 24))
        rep = self.vol["depth_phrase_report_v230"]
        self.assertEqual(rep["authored_depth_batches_v230"]["total_authored_words"], 60)
        self.assertEqual(rep["authored_depth_batches_v230"]["by_stage_total"], {"senior": 20, "cet4": 20, "cet6": 20})
        by_stage = rep["by_stage"]
        self.assertEqual(by_stage["senior"]["three_layer_complete_count"], 71)
        self.assertEqual(by_stage["cet4"]["three_layer_complete_count"], 23)
        self.assertEqual(by_stage["cet6"]["three_layer_complete_count"], 23)
        self.assertEqual(self.vol["depth_priority_queue_v230"]["current"]["three_layer_complete_count"], 516)
        ph = self.vol["phrase_inventory"]
        self.assertEqual((ph["total_phrase_entries"], ph["supplement_phrases_added"]), (1094, 381))
        self.assertEqual(ph["total_phrase_entries"] + ph["supplement_phrases_added"], 1475)

    def test_diagnostic_compact_policy_all_stages(self):
        dcp = self.vol["diagnostic_compact_policy_v230"]
        self.assertEqual(dcp["status"], "policy_defined_not_validated")
        self.assertEqual(len(dcp["by_stage"]), 8)
        self.assertEqual(set(dcp["by_stage"]), {"primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior", "cet4", "cet6"})
        senior = dcp["by_stage"]["senior"]
        paths = {x["path"]: x for x in senior["paths"]}
        self.assertEqual(paths["standard"]["remaining_words"], 1400)
        self.assertEqual(paths["compact_30"]["remaining_words"], 980)
        self.assertEqual(paths["compact_50"]["remaining_words"], 700)
        self.assertEqual(paths["accelerated_70"]["remaining_words"], 420)
        self.assertEqual((paths["compact_30"]["estimated_weeks"], paths["compact_50"]["estimated_weeks"], paths["accelerated_70"]["estimated_weeks"]), (40, 28, 17))
        self.assertEqual(self.vol["total_words"], 5600)

    def test_volume_card_and_extension_display(self):
        vc = self.vol["volume_card_v230"]
        self.assertEqual(len(vc["rows"]), 8)
        self.assertEqual(vc["summary"]["core_content_words"], 5600)
        self.assertEqual(vc["summary"]["word_families"], 5083)
        self.assertEqual(vc["summary"]["equivalent_words"], 5858)
        self.assertEqual(vc["summary"]["family_equivalent_words"], 5341)
        self.assertEqual((vc["summary"]["weeks_school_sync_default"], vc["summary"]["weeks_self_study_default"], vc["summary"]["weeks_accelerated"]), (522, 466, 267))
        ext = self.vol["extension_display_v230"]["rows"]
        self.assertEqual((ext["cet4"]["core_cumulative_words"], ext["cet4"]["extension_candidates"], ext["cet4"]["combined_display_words"], ext["cet4"]["extension_authored_words"]), (4100, 400, 4500, 0))
        self.assertEqual((ext["cet6"]["core_cumulative_words"], ext["cet6"]["extension_candidates"], ext["cet6"]["combined_display_words"], ext["cet6"]["extension_authored_words"]), (5600, 700, 6300, 0))
        self.assertEqual(ext["cet4"]["extension_status"], "candidate_pool_not_authored")
        self.assertEqual(ext["cet6"]["extension_status"], "candidate_pool_not_authored")

    def test_pilot_protocol_mentions_second_batch(self):
        pp = self.vol["pilot_protocol_v230"]
        self.assertEqual(pp["status"], "protocol_defined_not_collected")
        self.assertEqual((pp["real_teacher_reviewed"], pp["real_student_trials"]), (0, 0))
        self.assertTrue(any("36 词高学段深度第二批" in x for x in pp["required_human_reviews_before_claim"]))

    def test_artifact_and_report_baseline(self):
        b = _j("learning_app_build_v230.json")
        self.assertEqual((b["version"], b["html_bytes"]), ("2.3.0", 7242234))
        html = (ROOT / "dist" / "cijie-learning-loop-v2.3.html").read_text(encoding="utf-8")
        for tok in ("学习闭环 7.3", "cijie_learning_loop_v230_state_", "全学段诊断后跳过/精简路径", "一页式八学段词量卡", "核心+拓展候选展示结构", "v2.3"):
            self.assertIn(tok, html, tok)
        au = _j("learning_app_audit_v230.json")
        self.assertEqual((au["passed"], au["total"], au["all_passed"]), (144, 144, True))
        e2e = _j("pwa_e2e_v230.json")
        self.assertEqual((e2e["passed"], e2e["total"], e2e["all_passed"]), (20, 20, True))
        h = _j("project_health_v230.json")
        self.assertEqual((h["passed"], h["total"], h["ok"]), (39, 39, True))
        hg = _j("history_guard_v230.json")
        self.assertEqual((hg["passed"], hg["total"], hg["ok"]), (187, 187, True))
        dc = _j("doc_consistency_v230.json")
        self.assertEqual((dc["passed"], dc["total"], dc["ok"]), (64, 64, True))

    def test_doc_consistency_wrapper_read_only(self):
        scripts = str(ROOT / "scripts")
        if scripts not in sys.path:
            sys.path.insert(0, scripts)
        import doc_consistency_v230 as dc230
        import doc_consistency_v210 as dc210
        sig = inspect.signature(dc230.check)
        self.assertFalse(sig.parameters["write"].default)
        self.assertFalse(inspect.signature(dc210.check).parameters["write"].default)
        self.assertIn("doc_consistency_v230 import check", (ROOT / "scripts" / "doc_consistency_v162.py").read_text(encoding="utf-8"))
        self.assertIn("doc_consistency_v230 import check", (ROOT / "scripts" / "doc_consistency_v193.py").read_text(encoding="utf-8"))
        # 只读调用不应改写历史报告
        p210 = R / "doc_consistency_v210.json"
        before = p210.stat().st_mtime_ns
        out = dc230.check()
        self.assertTrue(out["ok"], out.get("issues"))
        dc210.check()
        self.assertEqual(p210.stat().st_mtime_ns, before)


if __name__ == "__main__":
    unittest.main()
