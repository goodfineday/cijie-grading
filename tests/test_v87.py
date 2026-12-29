# -*- coding: utf-8 -*-
"""v1.91.0 回归测试：学习闭环 3.1（四维间隔复习、三档强度、12 篇连续叙事锚定故事、写作反馈 2.0、6,540 行音频清单与分层计划、IndexedDB 双存储离线应用）。"""
from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path

import cijie

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "reports" / "v1.18"


def _j(name: str):
    return json.loads((R / name).read_text(encoding="utf-8"))


class VersionMetadataTests(unittest.TestCase):
    def test_current_version_and_metadata(self):
        self.assertEqual(cijie.__version__, "1.92.0")
        for rel, needle in (("pyproject.toml", 'version = "1.92.0"'), ("CITATION.cff", "version: 1.92.0"),
                            (".zenodo.json", '"version": "1.92.0"')):
            self.assertIn(needle, (ROOT / rel).read_text(encoding="utf-8"))
        py = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn('data/*.json', py)
        self.assertIn("11,483", py)
        self.assertIn("锚定故事", py)

    def test_notice_and_readme_current_history(self):
        nt = (ROOT / "NOTICE").read_text(encoding="utf-8")
        for tok in ("当前发行版：v1.92.0", "dist_data/cijie-1.92.0", "学习端 v1.88 产物", "学习端 v1.86 产物", "6,540 行", "110/110", "synthetic=true / human_review=false", "真实学生数据 0"):
            self.assertIn(tok, nt)
        self.assertEqual((ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n"), (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        self.assertEqual((ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n"), (ROOT / "dist_data" / "cijie-1.92.0" / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        rd = (ROOT / "README.md").read_text(encoding="utf-8")
        for tok in ("> **v1.92 当前版本", "> **v1.86 历史版本", "四维间隔掌握", "12 篇项目原创连续叙事锚定故事", "6,540", "IndexedDB", "不是自动评分"):
            self.assertIn(tok, rd)

    def test_exports_and_legacy_preserved(self):
        for name in ("load_anchor_stories_v187", "audit_anchor_stories_v187", "build_course_packs_v187", "build_advanced_packs_v187",
                     "build_stage_course_pack_v187", "build_course_map_v187", "new_learning_state_v187", "set_load_level_v187",
                     "record_practice_v187", "build_skill_review_queue_v187", "build_mastery_profile_v187", "summarize_learning_state_v187",
                     "build_daily_plan_v187", "build_next_steps_v187", "build_parent_summary_v187", "build_teacher_class_report_v187",
                     "render_teacher_class_report_markdown_v187", "evaluate_writing_v187", "build_weekly_check_v187",
                     "build_audio_manifest_v187", "build_audio_production_plan_v187", "build_learning_pack_v187", "learning_pack_v187_public"):
            self.assertTrue(callable(getattr(cijie, name, None)), name)
        self.assertIsNot(cijie.build_daily_plan, cijie.build_daily_plan_v187)
        self.assertIsNot(cijie.build_daily_plan, cijie.build_daily_plan_v186)
        st = cijie.new_learning_state_v187("primary_high", 1, "core", "standard")
        self.assertEqual((st["schema"], st["version"], st["load_level"]), ("cijie-learning-state-v187-1.0", "1.92.0", "standard"))


class AnchorStoryTests(unittest.TestCase):
    def test_story_corpus_and_audit(self):
        stories = cijie.load_anchor_stories_v187()
        self.assertEqual(len(stories), 12)
        self.assertEqual(len({s["id"] for s in stories}), 12)
        by_stage = {}
        for s in stories:
            by_stage[s["stage"]] = by_stage.get(s["stage"], 0) + 1
            self.assertTrue(s.get("text") and s.get("zh"))
            self.assertTrue(s.get("title"))
            self.assertEqual(s.get("synthetic"), True)
            self.assertEqual(s.get("human_review"), False)
        self.assertEqual(by_stage, {"primary_low": 2, "primary_mid": 2, "primary_high": 2, "bridge": 2, "junior": 2, "senior": 2})
        a = cijie.audit_anchor_stories_v187()
        self.assertTrue(a["passed"])
        self.assertEqual(a["stories"], 12)
        self.assertEqual(a["flagged"], 0)
        self.assertEqual(a["avg_word_count"], 123.8)
        self.assertEqual(a["avg_known_word_coverage"], 0.995)
        self.assertGreaterEqual(a["min_known_word_coverage"], 0.95)
        self.assertGreaterEqual(a["min_focus_words"], 3)
        rep = _j("anchor_story_audit_v187.json")
        self.assertEqual((rep["stories"], rep["flagged"], rep["passed"]), (12, 0, True))

    def test_course_mounting_and_three_reading_layers(self):
        core = cijie.build_course_packs_v187()
        adv = cijie.build_advanced_packs_v187()
        ids = []
        assignments = 0
        for packs in (core, adv):
            for pack in packs.values():
                weeks_expected = (1, 9) if len(pack["weeks"]) >= 12 else (1,)
                for wk in pack["weeks"]:
                    self.assertTrue(wk.get("passage"))
                    if wk["week"] in weeks_expected and wk.get("anchor_story"):
                        self.assertIn("reading_tracks", wk)
                        self.assertEqual(len(wk["reading_tracks"]), 3)
                        assignments += 1
                        ids.append(wk["anchor_story"]["id"])
                        self.assertTrue(wk.get("anchor_story_role"))
                    else:
                        self.assertIsNone(wk.get("anchor_story"))
        self.assertEqual(assignments, 12 + 10)
        self.assertEqual(len(set(ids)), 12)
        self.assertEqual(len(ids), 22)
        w9 = adv["senior"]["weeks"][8]
        self.assertEqual(w9["week"], 9)
        self.assertTrue(w9.get("anchor_story"))
        cm = cijie.build_course_map_v187(core, adv)
        self.assertEqual((cm["anchor_stories_unique"], cm["anchor_story_assignments"]), (12, 22))
        self.assertEqual((cm["totals"]["total_weeks"], cm["totals"]["weekly_reader_rows"], cm["totals"]["unique_weekly_readers"]), (128, 128, 128))

    def test_weekly_check_carries_anchor_story(self):
        wc = cijie.build_weekly_check_v187("primary_high", "core", 1)
        self.assertEqual(wc["version"], "1.92.0")
        self.assertIn("anchor_story", wc)


class MasterySpacedTests(unittest.TestCase):
    def setUp(self):
        pack = cijie.build_learning_pack_v187()
        self.w = pack["stage_course_packs"]["primary_high"]["weeks"][0]["target_words"][0]
        self.pack = pack

    def _state(self, load="standard"):
        return cijie.new_learning_state_v187("primary_high", 1, "core", load)

    def test_same_day_cap_and_cross_day_levels(self):
        s = self._state()
        for _ in range(4):
            s = cijie.record_practice_v187(s, self.w, True, mode="dictation", date="2026-12-01")
        p = cijie.build_mastery_profile_v187(s, "2026-12-01")
        row = next(x for x in p["words"] if x["word"] == self.w)
        self.assertEqual(row["levels"]["spell"], 2)
        self.assertEqual(row["spaced_success"]["spell"], 1)
        self.assertFalse(row["stable"])
        self.assertFalse(row["mastered"])
        self.assertEqual(row["next_due"]["spell"], "2026-12-04")
        s = cijie.record_practice_v187(s, self.w, True, mode="dictation", date="2026-12-02")
        row = next(x for x in cijie.build_mastery_profile_v187(s, "2026-12-02")["words"] if x["word"] == self.w)
        self.assertEqual((row["levels"]["spell"], row["spaced_success"]["spell"]), (3, 2))
        s = cijie.record_practice_v187(s, self.w, True, mode="dictation", date="2026-12-03")
        row = next(x for x in cijie.build_mastery_profile_v187(s, "2026-12-03")["words"] if x["word"] == self.w)
        self.assertEqual((row["levels"]["spell"], row["spaced_success"]["spell"]), (4, 3))
        self.assertEqual(row["next_due"]["spell"], "2026-12-17")

    def test_wrong_resets_due_tomorrow(self):
        s = self._state()
        for _ in range(4):
            s = cijie.record_practice_v187(s, self.w, True, mode="dictation", date="2026-12-01")
        s = cijie.record_practice_v187(s, self.w, False, mode="dictation", date="2026-12-01")
        row = next(x for x in cijie.build_mastery_profile_v187(s, "2026-12-01")["words"] if x["word"] == self.w)
        self.assertEqual(row["levels"]["spell"], 2)  # 连对被打断：不能到 3 级，且次日到期
        self.assertEqual(row["next_due"]["spell"], "2026-12-02")
        s2 = cijie.record_practice_v187(self._state(), self.w, False, mode="dictation", date="2026-12-01")
        row2 = next(x for x in cijie.build_mastery_profile_v187(s2, "2026-12-01")["words"] if x["word"] == self.w)
        self.assertEqual((row2["levels"]["spell"], row2["spaced_success"]["spell"], row2["next_due"]["spell"]), (1, 0, "2026-12-02"))

    def test_four_dimensions_and_stable_mastered_definitions(self):
        s = self._state()
        modes = {"recognize": "word_to_meaning", "listen": "listen_word", "spell": "dictation", "use": "translation"}
        for dim, mode in modes.items():
            for d in ("2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04"):
                s = cijie.record_practice_v187(s, self.w, True, mode=mode, date=d)
        p = cijie.build_mastery_profile_v187(s, "2026-12-04")
        row = next(x for x in p["words"] if x["word"] == self.w)
        self.assertEqual(row["levels"], {"recognize": 4, "listen": 4, "spell": 4, "use": 4})
        self.assertTrue(row["stable"])
        self.assertTrue(row["mastered"])
        self.assertEqual(p["stable_words"], 1)
        self.assertEqual(p["mastered_words"], 1)
        self.assertIn("dimension_due_counts", p)

    def test_review_queue_due_and_overdue(self):
        s = self._state()
        for d in ("2026-12-01", "2026-12-02", "2026-12-03"):
            s = cijie.record_practice_v187(s, self.w, True, mode="dictation", date=d)
        q = cijie.build_skill_review_queue_v187(s, "2026-12-18", limit=10)
        self.assertTrue(q)
        item = q[0]
        self.assertEqual((item["word"], item["dim"], item["next_due"]), (self.w, "spell", "2026-12-10"))
        self.assertEqual(item["overdue_days"], 8)
        self.assertEqual(cijie.build_skill_review_queue_v187(s, "2026-12-05", limit=10), [])

    def test_summary_parent_teacher_and_next_steps(self):
        s = self._state("challenge")
        for d in ("2026-12-01", "2026-12-02", "2026-12-03"):
            s = cijie.record_practice_v187(s, self.w, True, mode="dictation", date=d)
        sm = cijie.summarize_learning_state_v187(s, "2026-12-03")
        self.assertEqual(sm["version"], "1.92.0")
        self.assertIn("four_dimensional", sm)
        self.assertEqual(sm["load_level"], "challenge")
        self.assertIn("skill_review_due", sm)
        ns = cijie.build_next_steps_v187(s, "2026-12-03")
        self.assertEqual(len(ns), 3)
        self.assertTrue(all(isinstance(x, str) and x for x in ns))
        parent = cijie.build_parent_summary_v187(s, "2026-12-03")
        self.assertEqual(parent["version"], "1.92.0")
        self.assertIn("mastery_v187", parent)
        self.assertIn("load_level", parent)
        self.assertFalse(parent["real_student_data"])
        tea = cijie.build_teacher_class_report_v187([s, self._state()], "2026-12-03")
        self.assertEqual((tea["version"], tea["student_count"], tea["active_count"]), ("1.92.0", 2, 1))
        self.assertTrue(tea["synthetic"])
        self.assertFalse(tea["human_review"])
        md = cijie.render_teacher_class_report_markdown_v187(tea)
        self.assertIn("v1.87", md)
        self.assertIn("synthetic=true / human_review=false", md)


class LoadLevelTests(unittest.TestCase):
    def _plan(self, load):
        return cijie.build_daily_plan_v187(cijie.new_learning_state_v187("primary_high", 1, "core", load), "2026-12-03")

    def test_support_standard_challenge_limits(self):
        p = self._plan("support")
        self.assertEqual((p["load_level"], p["optional_limit"], len(p["optional_tasks"]), p["time_budget_minutes"]), ("support", 2, 2, 15))
        self.assertNotIn("extension_reading", [t["type"] for t in p["optional_tasks"]])
        p = self._plan("standard")
        self.assertEqual((p["load_level"], p["optional_limit"], len(p["optional_tasks"]), p["time_budget_minutes"]), ("standard", 3, 3, 15))
        self.assertNotIn("extension_reading", [t["type"] for t in p["optional_tasks"]])
        p = self._plan("challenge")
        types = [t["type"] for t in p["optional_tasks"]]
        self.assertEqual((p["load_level"], p["optional_limit"], len(p["optional_tasks"]), p["time_budget_minutes"]), ("challenge", 5, 5, 20))
        self.assertLessEqual(len(p["optional_tasks"]), 5)
        self.assertEqual(types[0], "extension_reading")
        ext = p["optional_tasks"][0]
        self.assertTrue(ext.get("title") and ext.get("body"))

    def test_set_load_level_validation(self):
        s = cijie.new_learning_state_v187("primary_high", 1, "core", "support")
        s2 = cijie.set_load_level_v187(s, "challenge")
        self.assertEqual(s2["load_level"], "challenge")
        s3 = cijie.set_load_level_v187(s2, "bogus")
        self.assertEqual(s3["load_level"], "standard")

    def test_challenge_advanced_also_bounded(self):
        p = cijie.build_daily_plan_v187(cijie.new_learning_state_v187("senior", 1, "advanced", "challenge"), "2026-12-03")
        self.assertEqual(p["load_level"], "challenge")
        self.assertLessEqual(len(p["optional_tasks"]), 5)
        self.assertEqual(sum(1 for t in p["optional_tasks"] if t["type"] == "extension_reading"), 1)


class WritingFeedbackTests(unittest.TestCase):
    def test_rule_feedback_2_detects_surface_issues(self):
        fb = cijie.evaluate_writing_v187("i go to school today. The dog run fast and the dog bark and the dog jump", ["school", "run"], "primary_high")
        self.assertEqual(fb["schema"], "cijie-writing-feedback-v187-1.0")
        self.assertEqual(fb["version"], "1.92.0")
        self.assertTrue(fb["rule_feedback_only"])
        self.assertTrue(fb["not_a_grade"])
        self.assertTrue(fb["missing_end_punctuation"])
        self.assertEqual(fb["lowercase_i_count"], 1)
        self.assertIn("dog", [x["word"] for x in fb["repeated_words"]])
        self.assertEqual(fb["repeated_words"][0]["count"], 3)
        self.assertIn("and", fb["connectors_used"])
        self.assertEqual(fb["target_words_used"], 2)
        self.assertEqual(len(fb["revision_checklist"]), 4)
        self.assertGreaterEqual(len(fb["next_steps"]), 1)
        self.assertLessEqual(len(fb["next_steps"]), 3)
        self.assertIn("不是自动评分", fb["boundary"])

    def test_clean_writing_has_no_surface_flags(self):
        fb = cijie.evaluate_writing_v187("My mother grows herbs in the garden because she likes fresh food. I help her every day and we talk about school.", ["garden", "fresh"], "primary_high")
        self.assertFalse(fb["missing_end_punctuation"])
        self.assertEqual(fb["lowercase_i_count"], 0)
        self.assertEqual(fb["repeated_words"], [])
        self.assertEqual(fb["target_words_used"], 2)
        self.assertGreaterEqual(fb["sentence_starter_variety"], 2)


class AudioAndPackTests(unittest.TestCase):
    def test_audio_manifest_and_plan(self):
        m = cijie.build_audio_manifest_v187()
        self.assertEqual((m["schema"], m["version"]), ("cijie-audio-manifest-v187-1.0", "1.92.0"))
        self.assertEqual((m["rows"], m["word_rows"], m["sentence_rows"], m["passage_rows"], m["anchor_story_rows"], m["bundled_audio_files"]), (6540, 3200, 3200, 128, 12, 0))
        self.assertEqual(len(m["items"]), 6540)
        self.assertTrue(all(it["status"] == "pending_own_recording_or_buyout_license" and it["bundled"] is False for it in m["items"]))
        anchors = [it for it in m["items"] if it["kind"] == "anchor_story"]
        self.assertEqual(len(anchors), 12)
        self.assertTrue(all(it["rights_required"] == "original_recording_or_written_buyout_license" for it in anchors))
        plan = cijie.build_audio_production_plan_v187()
        self.assertEqual((plan["schema"], plan["rows"], plan["bundled_audio_files"], plan["total_estimated_minutes"]), ("cijie-audio-production-plan-v187-1.0", 6540, 0, 553.7))
        self.assertEqual([v["items"] for v in plan["tiers"].values()], [940, 3200, 2400])
        self.assertGreaterEqual(len(plan["batches"]), 7)
        self.assertGreaterEqual(len(plan["qc_checklist"]), 6)
        self.assertGreaterEqual(len(plan["rights_record_template"]), 8)

    def test_learning_pack_public_shape(self):
        p = cijie.learning_pack_v187_public()
        self.assertEqual((p["schema"], p["app_schema"], p["version"]), ("cijie-learning-pack-v187-1.0", "cijie-learning-app-v187-1.0", "1.92.0"))
        self.assertTrue(p["synthetic"])
        self.assertFalse(p["human_review"])
        self.assertFalse(p["calibrated"])
        self.assertFalse(p["real_student_data"])
        self.assertTrue(p["not_official_curriculum"])
        cs = p["course_summary"]
        self.assertEqual((cs["stage_count"], cs["core_words_total"], cs["advanced_words_total"], cs["total_course_words"], cs["total_weeks"]),
                         (6, 1800, 1400, 3200, 128))
        self.assertEqual((cs["unique_weekly_readers"], cs["anchor_stories_unique"], cs["anchor_story_assignments"]), (128, 12, 22))
        ams = p["audio_manifest_summary"]
        self.assertEqual((ams["rows"], ams["anchor_story_rows"], ams["bundled_audio_files"]), (6540, 12, 0))
        lp = p["load_level_policy"]
        self.assertEqual((lp["support"]["optional_limit"], lp["standard"]["optional_limit"], lp["challenge"]["optional_limit"], lp["challenge"]["minutes_delta"]), (2, 3, 5, 5))
        self.assertIn("真实学生数据 0", p["boundary"])
        self.assertIn("写作规则反馈", p["boundary"])
        self.assertIn("6,540", p["boundary"])


class ArtifactTests(unittest.TestCase):
    def test_html_hash_and_boundary_tokens(self):
        html = (ROOT / "dist" / "cijie-learning-loop-v1.88.html").read_bytes()
        b = _j("learning_app_build_v188.json")
        self.assertEqual(b["html_bytes"], len(html))
        self.assertEqual(b["html_sha256"], hashlib.sha256(html).hexdigest())
        self.assertGreater(len(html), 3_200_000)
        txt = html.decode("utf-8")
        for tok in ("cijie_learning_loop_v188_state_", "cijie_learning_state_v188", "cijie_learning_loop_v187_state_", "load_level", "extension_reading", "indexedDB", "idbPut", "cijie_quarantine_", "__snapshots__", "manifest.webmanifest", "serviceWorker", "14 天学习洞察", "6,540", "synthetic=true / human_review=false", "真实学生数据 0", "不是自动评分"):
            self.assertIn(tok, txt)
        self.assertIn("cijie_learning_loop_v186_state_", txt)  # 兼容读取旧键
        self.assertIn("cijie_learning_loop_v185_state_", txt)

    def test_reports_and_guards(self):
        au = _j("learning_app_audit_v188.json")
        self.assertEqual((au["passed"], au["total"], au["failed"], au["all_passed"]), (88, 88, 0, True))
        hg = _j("history_guard_v188.json")
        self.assertTrue(hg["ok"])
        self.assertEqual((hg["passed"], hg["total"]), (104, 104))
        dc = _j("doc_consistency_v188.json")
        self.assertTrue(dc["ok"])
        self.assertEqual((dc["passed"], dc["total"]), (95, 95))
        hs = _j("project_health_v188.json")
        self.assertEqual((hs["ok"], hs["total"], hs["passed"], hs["failed"]), (True, 29, 29, 0))
        cq = _j("content_quality_v187.json")
        self.assertEqual((cq["cards"], cq["issue_cards"], cq["blockers"], cq["passed"]), (3200, 0, 0, True))
        rc = _j("review_calibration_v187.json")
        self.assertEqual((rc["reviewed_hint_rows"], rc["classification_counts"]), (33, {"likely_false_positive": 26, "needs_human_spotcheck": 7}))
        self.assertTrue(all(r["human_review"] is False for r in rc["rows"]))
        sp = _j("semantic_precheck_v187.json")
        self.assertEqual((sp["cards"], sp["flagged_cards"]), (3200, 0))
        rb = _j("readability_v187.json")
        self.assertEqual((rb["passages"], rb["unique_passage_ids"], rb["avg_target_word_coverage"], rb["low_target_coverage_rows"]), (128, 128, 1.0, 0))
        ra = _j("reader_audit_v187.json")
        self.assertEqual((ra["readers"], ra["flagged"], ra["passed"]), (128, 0, True))

    def test_dist_data_v187_manifest_and_notice(self):
        dd = ROOT / "dist_data" / "cijie-1.92.0"
        self.assertTrue((dd / "manifest.json").is_file())
        m = json.loads((dd / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual((m["lexicon_version"], m["algorithm_version"]), ("1.92.0", "CGF-1.4"))
        c = m["counts"]
        self.assertEqual((c["lexicon"], c["usage_notes"], c["senses_phrases"], c["word_topics"]), (15753, 3145, 4535, 9314))
        sp = json.loads((dd / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual((sp["version"], sp["totals"]["rows"], sp["totals"]["presets"], len(sp["files"])), ("1.92.0", 31100, 11, 22))
        self.assertFalse(m["evidence_profile"]["human_reviewed"])

    def test_ci_workflow(self):
        y = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        self.assertIn("v189_learning_app_rebalance", y)
        self.assertIn("scripts/rebuild_v189.py", y)
        self.assertIn("tests.test_v89", y)
        self.assertIn("doc_consistency_v189.py", y)
        self.assertIn("v186_frozen_artifacts", y)
        self.assertNotIn("rebuild_v186.py", y)


if __name__ == "__main__":
    unittest.main()