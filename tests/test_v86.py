# -*- coding: utf-8 -*-
"""v1.91.0 回归测试：词境读本、四维掌握、学段限时计划、语法板块、写作规则反馈、音频清单与离线应用。"""
from __future__ import annotations

import hashlib
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import cijie  # noqa: E402


def _json(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


class TestV186Engine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.core = cijie.build_course_packs_v186()
        cls.adv = cijie.build_advanced_packs_v186()
        cls.pack = cijie.build_learning_pack_v186()

    def test_version_metadata_and_exports(self):
        self.assertEqual(cijie.__version__, "1.94.0")
        self.assertEqual((cijie.__algorithm_version__, cijie.__framework_version__), ("CGF-1.4", "CiJie-2.2"))
        for rel, needle in (("pyproject.toml", 'version = "1.94.0"'), ("CITATION.cff", "version: 1.94.0"),
                            (".zenodo.json", '"version": "1.94.0"')):
            self.assertIn(needle, (ROOT / rel).read_text(encoding="utf-8"), rel)
        names = ["PACK_SCHEMA_V186", "APP_SCHEMA_V186", "COURSE_SCHEMA_V186", "READING_SCHEMA_V186",
                 "READABILITY_SCHEMA_V186", "MASTERY_SCHEMA_V186", "LEARNER_SCHEMA_V186", "DAILY_PLAN_SCHEMA_V186",
                 "AUDIO_MANIFEST_SCHEMA_V186", "WRITING_RUBRIC_SCHEMA_V186", "SPEAKING_RUBRIC_SCHEMA_V186",
                 "GRAMMAR_SCOPE_SCHEMA_V186", "SKILL_DIMENSIONS_V186", "STAGE_TASK_PLAN_V186", "GRAMMAR_SCOPE_V186",
                 "build_course_packs_v186", "build_advanced_packs_v186", "build_stage_course_pack_v186",
                 "build_course_map_v186", "build_grammar_scope_v186", "audit_readability_v186",
                 "precheck_weekly_readers_v186", "build_audio_manifest_v186", "new_learning_state_v186",
                 "record_practice_v186", "build_mastery_profile_v186", "summarize_learning_state_v186",
                 "build_daily_plan_v186", "build_parent_summary_v186", "build_teacher_class_report_v186",
                 "render_teacher_class_report_markdown_v186", "build_writing_rubric_v186", "evaluate_writing_v186",
                 "build_speaking_rubric_v186", "build_weekly_check_v186", "build_learning_pack_v186"]
        for n in names:
            self.assertTrue(hasattr(cijie, n), n)
        self.assertEqual(cijie.TRACK_ORDER_V186, ("core", "advanced"))
        self.assertEqual(cijie.SKILL_DIMENSIONS_V186, ("recognize", "listen", "spell", "use"))
        self.assertIsNot(cijie.build_daily_plan, cijie.build_daily_plan_v186)
        self.assertTrue(callable(cijie.build_learning_pack_v185))

    def test_weekly_readers_alignment(self):
        total = 0
        ids = set()
        for track, packs in (("core", self.core), ("advanced", self.adv)):
            for code, p in packs.items():
                for w in p["weeks"]:
                    total += 1
                    rd = w["passage"]
                    ids.add(rd["id"])
                    self.assertEqual(w["reading_mode"], "word_scenes_reader")
                    self.assertEqual(rd["genre"], "word_scenes_reader")
                    self.assertIn("wr186_", rd["id"])
                    self.assertEqual(rd["schema"], "cijie-weekly-reader-v186-1.0")
                    self.assertEqual(len(rd["questions"]), 5)
                    self.assertIn("不是连续叙事故事", rd["cohesion_note"])
                    self.assertNotEqual(rd["id"], w["extension_passage"]["id"])
                    self.assertTrue(w["extension_passage"].get("text"))
                    tgt = w["target_words"]
                    m = w["readability"]
                    self.assertEqual((m["target_word_count"], m["target_word_hits"], m["target_word_coverage"]), (25, 25, 1.0), (code, track, w["week"]))
                    self.assertGreaterEqual(m["known_word_coverage"], 0.95)
                    self.assertFalse(m["low_target_coverage"])
                    self.assertFalse(m["low_known_coverage"])
                    # 读本首段 5 句 = 前 5 个目标词例句
                    cards = {c["w"]: c for c in p["cards"]}
                    paras = rd["text"].split("\n\n")
                    self.assertEqual(len(paras), 5)
                    for i, word in enumerate(tgt[:5]):
                        self.assertIn(cards[word]["ex"], paras[0])
        self.assertEqual((total, len(ids)), (128, 128))

    def test_word_tiers_and_grammar_scope(self):
        for track, packs in (("core", self.core), ("advanced", self.adv)):
            for code, p in packs.items():
                cards = {c["w"]: c for c in p["cards"]}
                for w in p["weeks"]:
                    tiers = w["word_tiers"]
                    expect = 12 if code in ("primary_low", "primary_mid") else 15
                    self.assertEqual(len(tiers["productive"]), expect)
                    self.assertEqual(len(tiers["receptive"]), 25 - expect)
                    self.assertEqual(sorted(tiers["productive"] + tiers["receptive"]), sorted(w["target_words"]))
                    for x in tiers["productive"]:
                        self.assertEqual(cards[x]["tier"], "productive")
                    gs = w["grammar_scope"]
                    self.assertIn("patterns", gs)
                    self.assertIn("pattern_task", gs)
                    self.assertEqual(gs["schema"], "cijie-grammar-scope-v186-1.0")
        scope = cijie.build_grammar_scope_v186()
        self.assertEqual(scope["total_blocks"], 24)
        self.assertEqual(sum(len(v) for v in scope["stages"].values()), 24)

    def test_readability_and_reader_precheck(self):
        rd = cijie.audit_readability_v186(self.core, self.adv)
        self.assertEqual((rd["schema"], rd["version"], rd["passages"], rd["core_passages"], rd["advanced_passages"], rd["unique_passage_ids"]),
                         ("cijie-readability-v186-1.0", "1.94.0", 128, 72, 56, 128))
        self.assertEqual((rd["avg_target_word_coverage"], rd["min_target_word_coverage"], rd["low_target_coverage_rows"]), (1.0, 1.0, 0))
        self.assertGreaterEqual(rd["avg_known_word_coverage"], 0.99)
        self.assertGreaterEqual(rd["min_known_word_coverage"], 0.95)
        self.assertEqual(rd["low_known_coverage_rows"], 0)
        self.assertTrue(0.10 <= rd["avg_target_token_density"] <= 0.25)
        self.assertTrue(160 <= rd["avg_word_count"] <= 200)
        self.assertTrue(rd["synthetic"] and not rd["human_review"] and not rd["real_student_data"])
        pre = cijie.precheck_weekly_readers_v186(self.core, self.adv)
        self.assertEqual((pre["schema"], pre["readers"], pre["unique_ids"], pre["flagged"], pre["passed"]),
                         ("cijie-reader-audit-v186-1.0", 128, 128, 0, True))

    def test_audio_manifest_6528(self):
        am = cijie.build_audio_manifest_v186(self.core, self.adv)
        self.assertEqual((am["schema"], am["version"], am["rows"], am["word_rows"], am["sentence_rows"], am["passage_rows"], am["bundled_audio_files"]),
                         ("cijie-audio-manifest-v186-1.0", "1.94.0", 6528, 3200, 3200, 128, 0))
        self.assertEqual(len(am["items"]), 6528)
        self.assertTrue(all(x["bundled"] is False and x["status"] == "pending_own_recording_or_buyout_license" for x in am["items"]))
        passages = [x for x in am["items"] if x["kind"] == "passage"]
        self.assertEqual(len(passages), 128)
        self.assertTrue(all(x["asset_id"].startswith("P") and x["planned_filename"].endswith(".mp3") for x in passages))

    def test_four_dimensional_mastery(self):
        st = cijie.new_learning_state_v186("primary_high", 1, "core")
        self.assertEqual((st["schema"], st["version"], st["track"], st["week"]), ("cijie-learning-state-v186-1.0", "1.94.0", "core", 1))
        self.assertEqual(st["skill_mastery"], {})
        st = cijie.record_practice_v186(st, "course", True, "word_to_meaning", "2026-12-28")
        st = cijie.record_practice_v186(st, "course", True, "listen_word", "2026-12-28")
        for _ in range(4):
            st = cijie.record_practice_v186(st, "course", True, "dictation", "2026-12-28")
        st = cijie.record_practice_v186(st, "course", True, "translation", "2026-12-28")
        prof = {r["word"]: r for r in cijie.build_mastery_profile_v186(st)["words"]}["course"]
        self.assertEqual(prof["levels"], {"recognize": 1, "listen": 1, "spell": 4, "use": 1})
        self.assertEqual(prof["weakest"], "recognize")
        self.assertEqual(st["cards"]["course"]["skill_levels"]["spell"], 4)
        s = cijie.summarize_learning_state_v186(st, "2026-12-28")
        self.assertEqual((s["schema"], s["four_dimensional"]["words_profiled"]), ("cijie-learner-summary-v186-1.0", 1))
        self.assertEqual(s["four_dimensional"]["weakest_counts"]["recognize"], 1)
        # 答错会重置该维连续答对
        st = cijie.record_practice_v186(st, "course", False, "dictation", "2026-12-29")
        self.assertEqual(st["skill_mastery"]["course"]["spell"]["streak"], 0)
        self.assertLess(st["skill_mastery"]["course"]["spell"]["level"], 4)

    def test_stage_time_budgeted_daily_plans(self):
        expect = {"primary_low": (10, 4), "primary_mid": (12, 5), "primary_high": (15, 5), "bridge": (18, 6), "junior": (20, 7), "senior": (25, 7)}
        for code, (minutes, n_core) in expect.items():
            st = cijie.new_learning_state_v186(code, 1, "core")
            plan = cijie.build_daily_plan_v186(st, "2026-12-28")
            self.assertEqual((plan["schema"], plan["version"]), ("cijie-daily-plan-v186-1.0", "1.94.0"))
            self.assertEqual((plan["time_budget_minutes"], len(plan["tasks"])), (minutes, n_core), code)
            self.assertEqual([t["type"] for t in plan["tasks"]], cijie.STAGE_TASK_PLAN_V186[code]["core"])
            self.assertLessEqual(plan["estimated_core_minutes"], minutes)
            self.assertTrue(all(t["slot"] == "core" for t in plan["tasks"]))
            self.assertTrue(all(t["slot"] == "optional" for t in plan["optional_tasks"]))
            self.assertGreaterEqual(len(plan["optional_tasks"]), 1)
            self.assertEqual([t["order"] for t in plan["tasks"]], list(range(1, n_core + 1)))
            self.assertEqual(plan["passage"]["genre"], "word_scenes_reader")
            self.assertEqual(len(plan["sentence_practice"]), 5)
        adv = cijie.build_daily_plan_v186(cijie.new_learning_state_v186("senior", 1, "advanced"), "2026-12-28")
        self.assertEqual((adv["track"], adv["track_name"]), ("advanced", "进阶课程包"))
        self.assertEqual(len(adv["tasks"]), 7)

    def test_writing_and_speaking_feedback(self):
        wr = cijie.build_writing_rubric_v186("primary_low")
        self.assertEqual((wr["schema"], wr["min_words"], len(wr["dimensions"]), wr["rule_feedback_only"]), ("cijie-writing-rubric-v186-1.0", 15, 4, True))
        fb = cijie.evaluate_writing_v186("My mother grows herbs. I like her herbs because they smell good.",
                                         ["mother", "grow", "herb", "like", "smell"], "primary_low")
        self.assertEqual((fb["word_count"], fb["sentence_count"], fb["target_words_used"], fb["target_word_use_ratio"]), (12, 2, 5, 1.0))
        self.assertEqual(fb["target_words_used_list"], ["mother", "grow", "herb", "like", "smell"])
        self.assertTrue(fb["rule_feedback_only"] and fb["not_a_grade"] and fb["synthetic"] and not fb["human_review"])
        self.assertIn("task", fb["rule_scores_0_to_4"])
        self.assertTrue(any("词数" in x for x in fb["suggestions"]))
        good = cijie.evaluate_writing_v186("My mother grows herbs in the garden because she likes fresh food. I help her every day and we talk about school.",
                                           ["mother", "grow", "herb", "like", "help", "talk", "school"], "primary_low")
        self.assertGreater(good["rule_scores_0_to_4"]["vocabulary"], fb["rule_scores_0_to_4"]["vocabulary"])
        sr = cijie.build_speaking_rubric_v186("senior")
        self.assertEqual((sr["schema"], len(sr["dimensions"]), sr["not_pronunciation_assessment"]), ("cijie-speaking-rubric-v186-1.0", 4, True))
        wc = cijie.build_weekly_check_v186("junior", "advanced", 2)
        self.assertEqual((wc["schema"], wc["stage"], wc["track"], wc["week"], len(wc["spelling"]), len(wc["sentence_cloze"])),
                         ("cijie-weekly-check-v186-1.0", "junior", "advanced", 2, 5, 5))

    def test_parent_teacher_and_pack_contract(self):
        st = cijie.new_learning_state_v186("senior", 1, "core")
        st = cijie.record_practice_v186(st, "consequently", True, "dictation", "2026-12-28")
        p = cijie.build_parent_summary_v186(st, "2026-12-28")
        self.assertEqual((p["schema"], p["stage_plan"]["time_budget_minutes"]), ("cijie-parent-summary-v186-1.0", 25))
        self.assertIn("four_dimensional", p)
        tea = cijie.build_teacher_class_report_v186([
            {"student_id": "SYN-V186-A", "state": st},
            {"student_id": "SYN-V186-B", "state": cijie.new_learning_state_v186("primary_mid", 1, "advanced")},
        ], "2026-12-28")
        self.assertEqual((tea["schema"], tea["version"], tea["student_count"], tea["active_count"], tea["course_version"]),
                         ("cijie-teacher-class-report-v186-1.0", "1.94.0", 2, 1, "v1.86"))
        md = cijie.render_teacher_class_report_markdown_v186(tea)
        self.assertIn("v1.86", md)
        self.assertIn("不排名", md)

        pk = self.pack
        self.assertEqual((pk["schema"], pk["app_schema"], pk["version"], pk["kind"]),
                         ("cijie-learning-pack-v186-1.0", "cijie-learning-app-v186-1.0", "1.94.0", "learning_engine_v186"))
        self.assertEqual(pk["course_summary"]["total_weeks"], 128)
        self.assertEqual(pk["course_summary"]["unique_weekly_readers"], 128)
        self.assertEqual(pk["audio_manifest_summary"], {"rows": 6528, "word_rows": 3200, "sentence_rows": 3200, "passage_rows": 128, "bundled_audio_files": 0})
        self.assertEqual(pk["readability_summary"]["avg_target_word_coverage"], 1.0)
        self.assertEqual(pk["readability_summary"]["low_target_coverage_rows"], 0)
        self.assertEqual(pk["mastery_model"]["dimensions"], ["recognize", "listen", "spell", "use"])
        self.assertIn("不是连续叙事故事", pk["boundary"])
        self.assertTrue(pk["synthetic"] and not pk["human_review"] and not pk["real_student_data"] and not pk["calibrated"])


class TestV186ArtifactsAndDocs(unittest.TestCase):
    def test_app_html_hash_offline_and_markers(self):
        build = _json("reports/v1.18/learning_app_build_v186.json")
        audit = _json("reports/v1.18/learning_app_audit_v186.json")
        path = ROOT / build["html_path"]
        raw = path.read_bytes()
        self.assertEqual(len(raw), build["html_bytes"])
        self.assertEqual(hashlib.sha256(raw).hexdigest(), build["html_sha256"])
        self.assertEqual((build["version"], build["schema"], build["app_schema"]),
                         ("1.86.0", "cijie-learning-pack-v186-1.0", "cijie-learning-app-v186-1.0"))
        self.assertTrue(audit["all_passed"] and audit["issues"] == [] and len(audit["checks"]) == 77)
        html = raw.decode("utf-8")
        for bad in ("__CIJIE_DATA__", "__VERSION__", "<script src=", '<link rel="stylesheet"', "@import url(", 'src="http', 'href="http'):
            self.assertNotIn(bad, html)
        for claim in ("经真实学生验证", "保证提分", "官方课标同步", "配套教材", "同步教材", "真人教师审校通过", "自动评分系统"):
            self.assertNotIn(claim, html)
        for marker in ("词境读本", "四维掌握度", "认读", "听辨", "拼写", "运用", "规则检查", "不是自动评分",
                       "10 分钟", "25 分钟", "不是连续叙事故事", "cijie_learning_loop_v186_state_",
                       "cijie_learning_loop_v185_state", "synthetic=true / human_review=false", "0 个随包音频",
                       "不是官方课标", "不是标准化测评", "不排名", "MediaRecorder", "speechSynthesis", "window.print"):
            self.assertIn(marker, html, marker)
        start = html.index('<script id="cijie-data" type="application/json">') + len('<script id="cijie-data" type="application/json">')
        end = html.index("</script>", start)
        data = json.loads(html[start:end])
        self.assertEqual(data["version"], "1.86.0")
        self.assertEqual(len(data["stage_course_packs"]), 6)
        self.assertEqual(len(data["stage_advanced_packs"]), 6)
        self.assertEqual(data["readability_summary"]["avg_target_word_coverage"], 1.0)
        self.assertEqual(data["audio_manifest_summary"]["rows"], 6528)
        self.assertEqual(len(data["grammar_scope"]["stages"]), 6)
        self.assertEqual(data["course_map"]["totals"]["weekly_reader_rows"], 128)
        w = data["stage_course_packs"]["primary_low"]["weeks"][0]
        self.assertEqual(w["passage"]["genre"], "word_scenes_reader")
        self.assertEqual(len(w["passage"]["questions"]), 5)
        self.assertTrue(w["extension_passage"]["text"])

    def test_reports_guards_and_docs(self):
        sem = _json("reports/v1.18/semantic_precheck_v186.json")
        self.assertEqual((sem["cards"], sem["flagged_cards"]), (3200, 0))
        read = _json("reports/v1.18/readability_v186.json")
        self.assertEqual((read["passages"], read["low_target_coverage_rows"], read["avg_target_word_coverage"]), (128, 0, 1.0))
        pre = _json("reports/v1.18/reader_audit_v186.json")
        self.assertTrue(pre["passed"] and pre["flagged"] == 0)
        am = _json("reports/v1.18/audio_manifest_v186.json")
        self.assertEqual((am["rows"], am["passage_rows"], am["bundled_audio_files"]), (6528, 128, 0))
        tea = _json("reports/v1.18/teacher_class_report_sample_v186.json")
        self.assertEqual((tea["version"], tea["student_count"], tea["synthetic"], tea["real_student_data"]), ("1.86.0", 3, True, False))
        health = _json("reports/v1.18/project_health_v186.json")
        self.assertTrue(health["ok"])
        self.assertEqual((health["version"], health["summary"]["core_words"], health["summary"]["advanced_words"], health["summary"]["total_words"], health["summary"]["weeks"]),
                         ("1.86.0", 1800, 1400, 3200, 128))
        self.assertEqual(health["summary"]["weekly_readers"], 128)
        self.assertEqual(health["summary"]["avg_target_word_coverage"], 1.0)
        self.assertEqual(health["summary"]["audio_manifest_rows"], 6528)
        self.assertEqual(health["summary"]["grammar_blocks"], 24)
        self.assertEqual(health["summary"]["stage_minutes"], [10, 12, 15, 18, 20, 25])
        dc = _json("reports/v1.18/doc_consistency_v186.json")
        self.assertTrue(dc["ok"] and dc["issues"] == [])
        from scripts.doc_consistency_v186 import check as check186
        out = check186()
        self.assertTrue(out["ok"], out["issues"])
        hg = _json("reports/v1.18/history_guard_v186.json")
        self.assertTrue(hg["ok"])
        self.assertTrue((ROOT / "scripts" / "rebuild_v186.py").exists())
        for rel in ("docs/UPGRADE_NOTES_v1.86.md", "docs/LEARNING_LOOP_v1.86.md", "docs/SEMANTIC_QA_v1.86.md",
                    "docs/READABILITY_v1.86.md", "docs/AUDIO_MANIFEST_v1.86.md", "docs/GRAMMAR_SCOPE_v1.86.md",
                    "docs/MASTERY_v1.86.md", "docs/TEACHER_CLASS_REPORT_v1.86.md", "docs/PROJECT_HEALTH_v1.86.md",
                    "dist/cijie-learning-loop-guide-v1.86.md", "dist/cijie-teacher-class-sample-v1.86.md"):
            self.assertTrue((ROOT / rel).exists(), rel)
        # 历史产物保持冻结
        for rel, sha, size in (
            ("dist/cijie-learning-loop-v1.85.html", "00f10ae3e70629416dd448ef63d70a9995278d907807a335487a514f301e120f", 2726763),
            ("dist/cijie-learning-loop-v1.84.html", "145e4db3028aee63ff8ae19a7925181ca4d905dd143b8bd1f8af7145cd9cff97", 1475768),
            ("dist/cijie-learning-loop-v1.83.html", "ef40640d7f5acbc5059b11708d50047d6e5f8e69d7904a641d9f0c0910f68bf7", 343858),
        ):
            raw = (ROOT / rel).read_bytes()
            self.assertEqual((hashlib.sha256(raw).hexdigest(), len(raw)), (sha, size), rel)
        nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(nr, (ROOT / "src/cijie/NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        self.assertEqual(nr, (ROOT / "dist_data/cijie-1.94.0/NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        nt = nr.decode("utf-8")
        for tok in ("当前发行版：v1.94.0", "dist_data/cijie-1.94.0", "学习端 v1.86 产物", "学习端 v1.85 产物", "6,528 行", "3,200", "42 题", "synthetic=true / human_review=false", "真实学生数据 0"):
            self.assertIn(tok, nt)
        m = _json("dist_data/cijie-1.94.0/manifest.json")
        self.assertEqual(m["lexicon_version"], "1.94.0")
        spm = _json("dist_data/cijie-1.94.0/stage_packs/manifest.json")
        self.assertEqual((spm["version"], spm["totals"]["rows"], spm["totals"]["presets"]), ("1.94.0", 31100, 11))


if __name__ == "__main__":
    unittest.main()