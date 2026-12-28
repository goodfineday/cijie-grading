# -*- coding: utf-8 -*-
"""v1.88.0 回归测试：课程连续性、G7 深度补强、学习闭环 2.0、可解码性画像、AI 模拟评审团、离线应用与守卫。"""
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


class TestV185Engine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.core = cijie.build_course_packs_v185()
        cls.adv = cijie.build_advanced_packs_v185()
        cls.pack = cijie.build_learning_pack_v185()

    def test_version_metadata_and_exports(self):
        self.assertEqual(cijie.__version__, "1.88.0")
        self.assertEqual((cijie.__algorithm_version__, cijie.__framework_version__), ("CGF-1.4", "CiJie-2.2"))
        for rel, needle in (("pyproject.toml", 'version = "1.88.0"'), ("CITATION.cff", "version: 1.88.0"),
                            (".zenodo.json", '"version": "1.88.0"')):
            self.assertIn(needle, (ROOT / rel).read_text(encoding="utf-8"), rel)
        names = ["COURSE_SCHEMA_V185", "COURSE_PACK_SCHEMA_V185", "APP_SCHEMA_V185", "PACK_SCHEMA_V185",
                 "COURSE_MAP_SCHEMA_V185", "READABILITY_SCHEMA_V185", "AI_PANEL_SCHEMA_V185",
                 "TRACK_ORDER_V185", "REVIEW_RATINGS_V185", "REVIEW_INTERVALS_V185", "MISTAKE_LABELS_V185",
                 "load_course_depth_supplement_v185", "depth_supplement_stats_v185", "build_course_packs_v185",
                 "build_advanced_packs_v185", "build_stage_course_pack_v185", "build_course_map_v185",
                 "build_placement_test_v185", "score_placement_v185", "new_learning_state_v185",
                 "record_practice_v185", "due_cards_v185", "record_self_assessment_v185",
                 "summarize_learning_state_v185", "build_daily_plan_v185", "build_parent_summary_v185",
                 "build_teacher_class_report_v185", "render_teacher_class_report_markdown_v185",
                 "build_audio_manifest_v185", "audit_readability_v185", "precheck_course_semantics_v185",
                 "build_ai_panel_review_v185", "build_learning_pack_v185"]
        for n in names:
            self.assertTrue(hasattr(cijie, n), n)
        self.assertEqual(cijie.TRACK_ORDER_V185, ("core", "advanced"))
        self.assertEqual(cijie.REVIEW_RATINGS_V185, ("easy", "ok", "hard"))
        self.assertEqual(cijie.REVIEW_INTERVALS_V185, (1, 3, 7, 14))
        self.assertIsNot(cijie.build_daily_plan, cijie.build_daily_plan_v185)
        # v1.84 API 仍可用
        self.assertTrue(callable(cijie.build_learning_pack_v184))

    def test_depth_supplement_layer_210(self):
        sup = cijie.load_course_depth_supplement_v185()
        self.assertEqual(len(sup), 210)
        for word, row in sup.items():
            for k in ("collocation", "collocation_zh", "l1_pitfall_zh", "example_original", "example_zh"):
                self.assertTrue(row.get(k), f"{word}:{k}")
            self.assertIn(word, (row["example_original"] + " " + row["collocation"]).lower())
        for w in ("constitute", "regardless", "contradict", "congratulate"):
            self.assertIn(w, sup)
        stats = cijie.depth_supplement_stats_v185()
        self.assertEqual((stats["rows"], stats["all_have_six_fields"], stats["synthetic"], stats["human_review"]), (210, True, True, False))

    def test_core_and_advanced_packs(self):
        self.assertEqual(list(self.core.keys()), list(cijie.STAGE_ORDER_V184))
        self.assertEqual(list(self.adv.keys()), list(cijie.STAGE_ORDER_V184))
        core_total, adv_total, adv_weeks = 0, 0, 0
        for code in self.core:
            p = self.core[code]
            self.assertEqual((p["word_count"], len(p["cards"]), len(p["weeks"])), (300, 300, 12))
            a = self.adv[code]
            expect = 100 if code in ("primary_low", "primary_mid") else 300
            self.assertEqual((a["word_count"], len(a["cards"]), len(a["weeks"])), (expect, expect, 4 if expect == 100 else 12), code)
            self.assertEqual(a["track"], "advanced")
            self.assertTrue(all(w["reading_mode"] == "revisit_core_passage" for w in a["weeks"]))
            for w in a["weeks"]:
                self.assertEqual(w["reading_mode"], "revisit_core_passage")
                self.assertEqual(len(w["target_words"]), 25)
                self.assertEqual(len(w["daily_words"]), 5)
                self.assertEqual(len(w["sentence_practice"]), 5)
                self.assertGreaterEqual(len(w["passage"].get("questions") or []), 2)
            core_total += p["word_count"]
            adv_total += a["word_count"]
            adv_weeks += len(a["weeks"])
        self.assertEqual((core_total, adv_total, adv_weeks), (1800, 1400, 56))
        # 核心包不因进阶包而被改写
        self.assertEqual(self.core["senior"]["stats"]["with_depth"], 300)
        self.assertEqual(self.core["senior"]["stats"]["with_usage"], 300)
        self.assertEqual(self.core["senior"]["stats"]["with_phrases"], 225)
        self.assertEqual(self.core["senior"]["stats"]["with_senses"], 15)
        # 各学段核心与进阶词不重叠（同一学段）
        for code in self.core:
            cw = {c["w"] for c in self.core[code]["cards"]}
            aw = {x["w"] for x in self.adv[code]["cards"]}
            self.assertFalse(cw & aw, code)

    def test_weeks_sentence_practice_and_reading_questions(self):
        for track, packs in (("core", self.core), ("advanced", self.adv)):
            for code, p in packs.items():
                covered = []
                for i, w in enumerate(p["weeks"], 1):
                    self.assertEqual(w["week"], i)
                    self.assertEqual(w["track"], track)
                    target = w["target_words"]
                    covered.extend(target)
                    self.assertEqual(len(set(target)), 25)
                    self.assertEqual(sorted(x for d in w["daily_words"] for x in d), sorted(target))
                    sp = w["sentence_practice"]
                    self.assertEqual(len(sp), 5, (code, track, i))
                    for item in sp:
                        self.assertIn(item["word"], target)
                        self.assertEqual(len(item["options"]), 4)
                        self.assertEqual(len(set(item["options"])), 4)
                        self.assertIn(item["answer_text"], item["options"])
                        self.assertEqual(item["options"][item["answer"]], item["answer_text"])
                        self.assertNotIn("___", item["options"][item["answer"]])
                    qs = w["passage"].get("questions") or []
                    self.assertGreaterEqual(len(qs), 2)
                    for q in qs:
                        self.assertTrue(q.get("q") and q.get("answer"))
                self.assertEqual(sorted(covered), sorted({c["w"] for c in p["cards"]}), (code, track))

    def test_course_map_continuity(self):
        cm = cijie.build_course_map_v185(self.core, self.adv)
        self.assertEqual(cm["schema"], "cijie-course-map-v185-1.0")
        self.assertEqual(cm["totals"], {"stage_count": 6, "core_words": 1800, "advanced_words": 1400,
                                        "course_covered_words": 3200, "stage_lexicon_words": 15753,
                                        "core_weeks": 72, "advanced_weeks": 56, "total_weeks": 128})
        self.assertEqual([s["stage"] for s in cm["stages"]], list(cijie.STAGE_ORDER_V184))
        for s in cm["stages"]:
            self.assertEqual(s["course_covered_words"], s["core_words"] + s["advanced_words"])
            self.assertEqual(s["remaining_after_advanced"], s["stage_lexicon_words"] - s["course_covered_words"])
        self.assertEqual((cm["stages"][0]["coverage_pct"], cm["stages"][1]["coverage_pct"]), (100.0, 100.0))

    def test_placement_confidence_and_override(self):
        t = cijie.build_placement_test_v185()
        self.assertEqual((t["schema"], t["version"], t["item_count"]), ("cijie-placement-v185-1.0", "1.88.0", 42))
        items = t["items"]
        self.assertEqual([it["id"] for it in items], [f"P{i:02d}" for i in range(1, 43)])
        for score, stage in ((0, "primary_low"), (12, "primary_mid"), (18, "primary_high"), (24, "bridge"), (30, "junior"), (36, "senior"), (42, "senior")):
            ans = [{"id": it["id"], "chosen": it["answer"] if i < score else (it["answer"] + 1) % 4} for i, it in enumerate(items)]
            r = cijie.score_placement_v185(ans)
            self.assertEqual(r["recommended_stage"], stage, (score, stage))
            self.assertIn(r["confidence_level"], ("borderline", "low", "medium", "high"))
            self.assertTrue(r["teacher_override_allowed"] is True)
            self.assertEqual((r["synthetic"], r["human_review"]), (True, False))
        r12 = cijie.score_placement_v185([{"id": it["id"], "chosen": it["answer"] if i < 12 else (it["answer"] + 1) % 4} for i, it in enumerate(items)])
        self.assertEqual(r12["confidence_level"], "borderline")

    def test_state_tracks_ratings_and_self_assessment(self):
        st = cijie.new_learning_state_v185("senior", 12, "core")
        self.assertEqual((st["schema"], st["version"], st["track"], st["week"]), ("cijie-learning-state-v185-1.0", "1.88.0", "core", 12))
        for k in ("writing", "reading_answers", "speaking", "mistake_stats", "ratings"):
            self.assertIn(k, st)
        # G1 进阶只有 4 周，摘要/计划会把周次夹到 4
        adv = cijie.new_learning_state_v185("primary_low", 12, "advanced")
        self.assertEqual(adv["track"], "advanced")
        self.assertEqual(cijie.summarize_learning_state_v185(adv, "2026-12-28")["week"], 4)
        self.assertEqual(cijie.build_daily_plan_v185(adv, "2026-12-28")["week"], 4)
        st = cijie.record_practice_v185(st, "consequently", True, "dictation", "2026-12-28", "easy")
        c = st["cards"]["consequently"]
        self.assertEqual((c["attempts"], c["correct"], c["streak"], c["due"], c["interval_days"]), (1, 1, 1, "2027-01-04", 7))
        st = cijie.record_practice_v185(st, "consequently", True, "translation", "2027-01-04", "easy")
        self.assertEqual(st["cards"]["consequently"]["due"], "2027-01-18")
        st = cijie.record_practice_v185(st, "consequently", True, "dictation", "2027-01-18", "hard")
        self.assertEqual(st["cards"]["consequently"]["due"], "2027-01-21")
        st = cijie.record_practice_v185(st, "consequently", True, "word_to_meaning", "2027-01-21", "ok")
        self.assertEqual(st["cards"]["consequently"]["due"], "2027-01-24")
        st = cijie.record_practice_v185(st, "consequently", False, "sentence_gap", "2027-01-24")
        self.assertEqual(st["cards"]["consequently"]["due"], "2027-01-25")
        self.assertEqual(st["mistake_stats"].get("context"), 1)
        self.assertEqual(st["history"][-1]["mistake_type"], "context")
        # 只影响新状态，不影响 v1.84 状态契约
        v184 = cijie.new_learning_state_v184("senior", 1)
        self.assertNotIn("track", v184)
        # 自评三类
        st = cijie.record_self_assessment_v185(st, "reading", 2)
        st = cijie.record_self_assessment_v185(st, "speaking", 3)
        st = cijie.record_self_assessment_v185(st, "writing", 2)
        self.assertEqual(st["reading_answers"]["last_score"], 2)
        self.assertEqual(st["speaking"]["sessions"], 1)
        self.assertEqual(st["speaking"]["ratings"], [3])
        self.assertEqual(st["writing"]["checks_done"], 1)

    def test_daily_plan_11_tasks_and_summaries(self):
        st = cijie.new_learning_state_v185("senior", 1, "core")
        plan = cijie.build_daily_plan_v185(st, "2026-12-28")
        self.assertEqual((plan["schema"], plan["version"], plan["track"]), ("cijie-daily-plan-v185-1.0", "1.88.0", "core"))
        self.assertEqual(len(plan["tasks"]), 11)
        self.assertEqual([t["type"] for t in plan["tasks"]],
                         ["review_due", "weak_words", "warmup", "new_words", "dictation", "reading", "language_focus", "output", "reading_questions", "sentence_cloze", "speaking_shadow"])
        self.assertEqual(len(plan["sentence_practice"]), 5)
        self.assertGreaterEqual(len(plan["reading_questions"]), 2)
        adv = cijie.build_daily_plan_v185(cijie.new_learning_state_v185("senior", 1, "advanced"), "2026-12-28")
        self.assertEqual(adv["track"], "advanced")
        self.assertEqual(adv["track_name"], "进阶课程包")
        self.assertEqual(len(adv["tasks"]), 11)
        parent = cijie.build_parent_summary_v185(st, "2026-12-28")
        self.assertEqual((parent["schema"], parent["version"], parent["track"]), ("cijie-parent-summary-v185-1.0", "1.88.0", "core"))
        self.assertTrue(parent.get("not_standardized_assessment", True))
        # 错误统计进入摘要与家长建议
        st = cijie.record_practice_v185(st, "consequently", False, "dictation", "2026-12-28")
        s = cijie.summarize_learning_state_v185(st, "2026-12-28")
        self.assertEqual(s["diagnosis"][0]["type"], "spelling")
        self.assertEqual(s["diagnosis"][0]["count"], 1)
        tea = cijie.build_teacher_class_report_v185([
            {"student_id": "SYN-V185-A", "state": st},
            {"student_id": "SYN-V185-B", "state": cijie.new_learning_state_v185("primary_mid", 1, "advanced")},
        ], "2026-12-28")
        self.assertEqual((tea["schema"], tea["version"], tea["student_count"], tea["active_count"]), ("cijie-teacher-class-report-v185-1.0", "1.88.0", 2, 1))
        self.assertTrue(tea["synthetic"] and not tea["human_review"] and not tea["real_student_data"])
        md = cijie.render_teacher_class_report_markdown_v185(tea)
        self.assertIn("v1.85", md)
        self.assertIn("不排名", md)

    def test_quality_audits(self):
        read = cijie.audit_readability_v185(self.core, self.adv)
        self.assertEqual((read["schema"], read["version"], read["passages"], read["core_passages"], read["advanced_revisit_rows"]), ("cijie-readability-v185-1.0", "1.88.0", 128, 72, 56))
        self.assertAlmostEqual(read["avg_target_word_coverage"], 0.016, places=3)
        self.assertEqual(read["low_target_coverage_rows"], 126)
        self.assertEqual(len(read["rows"]), 128)
        self.assertTrue(read["synthetic"] and not read["human_review"])
        pc = cijie.precheck_course_semantics_v185(self.core, self.adv)
        self.assertEqual((pc["schema"], pc["version"], pc["cards"], pc["flagged_cards"]), ("cijie-semantic-precheck-v185-1.0", "1.88.0", 3200, 0))
        am = cijie.build_audio_manifest_v185(self.core, self.adv)
        self.assertEqual((am["schema"], am["version"], am["rows"], am["word_rows"], am["sentence_rows"], am["bundled_audio_files"]), ("cijie-audio-manifest-v185-1.0", "1.88.0", 6400, 3200, 3200, 0))
        self.assertEqual(len(am["items"]), 6400)
        self.assertTrue(all(i["bundled"] is False and i["status"] == "pending_own_recording_or_buyout_license" for i in am["items"]))
        panel = cijie.build_ai_panel_review_v185(self.core, self.adv)
        self.assertEqual((panel["schema"], panel["version"], panel["cards"]), ("cijie-ai-panel-review-v185-1.0", "1.88.0", 3200))
        self.assertEqual(panel["action_counts"], {"accept_ai_simulated": 3167, "revise_hint": 33})
        self.assertEqual(len(panel["card_rows"]), 3200)
        self.assertEqual(panel["workbench_rows"], 375)
        self.assertEqual(len(panel["workbench_rows_detail"]), 375)
        self.assertEqual(panel["workbench_action_counts"], {"hold_low_priority": 228, "recommend_rewrite_before_human_review": 126, "recommend_human_review": 21})
        self.assertTrue(all(r["status"] == "pending_human_review" and r["reviewed_at"] == "" for r in panel["workbench_rows_detail"]))
        self.assertEqual((panel["synthetic"], panel["human_review"], panel["reviewer_type"]), (True, False, "ai_simulated_panel_rules_v185"))

    def test_learning_pack_contract(self):
        p = self.pack
        self.assertEqual((p["schema"], p["app_schema"], p["version"], p["kind"]), ("cijie-learning-pack-v185-1.0", "cijie-learning-app-v185-1.0", "1.88.0", "learning_engine_v185"))
        self.assertEqual(p["course_summary"], {"stage_count": 6, "core_words_per_stage": 300, "core_words_total": 1800,
                                               "advanced_words_total": 1400, "total_course_words": 3200,
                                               "core_weeks_total": 72, "advanced_weeks_total": 56, "total_weeks": 128,
                                               "placement_items": 42, "total_reading_weeks": 128})
        self.assertEqual(len(p["stage_course_packs"]), 6)
        self.assertEqual(len(p["stage_advanced_packs"]), 6)
        self.assertEqual(p["audio_manifest_summary"]["rows"], 6400)
        self.assertEqual(p["audio_manifest_summary"]["bundled_audio_files"], 0)
        self.assertEqual(p["depth_supplement_summary"]["rows"], 210)
        self.assertEqual(p["readability_summary"]["low_target_coverage_rows"], 126)
        self.assertEqual(p["ai_panel_summary"]["action_counts"], {"accept_ai_simulated": 3167, "revise_hint": 33})
        self.assertEqual(p["ai_panel_summary"]["workbench_rows"], 375)
        self.assertTrue(p["synthetic"] and not p["human_review"] and not p["real_student_data"] and not p["calibrated"])
        for feat in ("core_plus_advanced_tracks", "course_map", "reading_questions", "sentence_cloze", "translation_mode",
                     "writing_workspace", "speaking_shadow_self_assessment", "mistake_diagnosis", "review_ratings",
                     "backup_import_restore", "multi_profile", "print_sheet", "teacher_class_report"):
            self.assertIn(feat, p["product_features"])


class TestV185ArtifactsAndDocs(unittest.TestCase):
    def test_app_html_hash_offline_and_markers(self):
        build = _json("reports/v1.18/learning_app_build_v185.json")
        audit = _json("reports/v1.18/learning_app_audit_v185.json")
        path = ROOT / build["html_path"]
        raw = path.read_bytes()
        self.assertEqual(len(raw), build["html_bytes"])
        self.assertEqual(hashlib.sha256(raw).hexdigest(), build["html_sha256"])
        self.assertEqual((build["version"], build["schema"], build["app_schema"]), ("1.85.0", "cijie-learning-pack-v185-1.0", "cijie-learning-app-v185-1.0"))
        self.assertTrue(audit["all_passed"] and audit["issues"] == [] and len(audit["checks"]) == 66)
        html = raw.decode("utf-8")
        for bad in ("__CIJIE_DATA__", "__VERSION__", "<script src=", '<link rel="stylesheet"', "@import url(", 'src="http', 'href="http'):
            self.assertNotIn(bad, html)
        for claim in ("经真实学生验证", "保证提分", "官方课标同步", "配套教材", "同步教材", "真人教师审校通过"):
            self.assertNotIn(claim, html)
        for marker in ("核心课程包", "进阶课程包", "阅读问答", "句内填空", "写作工作台", "跟读自评", "错因诊断",
                       "导入学习记录", "新建档案", "打印学习单", "看中文写英文", "回看核心阅读",
                       "cijie_learning_loop_v185_state_", "cijie_learning_loop_v184_state", "synthetic=true / human_review=false",
                       "0 个随包音频", "不是官方课标", "不是标准化测评", "不排名", "MediaRecorder", "speechSynthesis", "window.print"):
            self.assertIn(marker, html, marker)
        start = html.index('<script id="cijie-data" type="application/json">') + len('<script id="cijie-data" type="application/json">')
        end = html.index("</script>", start)
        data = json.loads(html[start:end])
        self.assertEqual(data["version"], "1.85.0")
        self.assertEqual(len(data["stage_course_packs"]), 6)
        self.assertEqual(len(data["stage_advanced_packs"]), 6)
        self.assertTrue(all(len(data["stage_course_packs"][c]["cards"]) == 300 for c in cijie.STAGE_ORDER_V184))
        self.assertEqual(sum(len(x["cards"]) for x in data["stage_advanced_packs"].values()), 1400)
        self.assertEqual(data["placement"]["item_count"], 42)
        self.assertEqual(data["course_map"]["totals"]["total_weeks"], 128)

    def test_reports_guards_and_docs(self):
        sem = _json("reports/v1.18/semantic_precheck_v185.json")
        self.assertEqual((sem["cards"], sem["flagged_cards"]), (3200, 0))
        wb = _json("reports/v1.18/review_workbench_v185.json")
        self.assertEqual((wb["rows"], wb["reviewed"], wb["status"]), (375, 0, "pending_human_review"))
        read = _json("reports/v1.18/readability_v185.json")
        self.assertEqual((read["passages"], read["low_target_coverage_rows"]), (128, 126))
        am = _json("reports/v1.18/audio_manifest_v185.json")
        self.assertEqual((am["rows"], am["bundled_audio_files"]), (6400, 0))
        tea = _json("reports/v1.18/teacher_class_report_sample_v185.json")
        self.assertEqual((tea["version"], tea["student_count"], tea["synthetic"], tea["real_student_data"]), ("1.85.0", 3, True, False))
        health = _json("reports/v1.18/project_health_v185.json")
        self.assertTrue(health["ok"])
        self.assertEqual((health["version"], health["summary"]["core_words"], health["summary"]["advanced_words"], health["summary"]["total_words"], health["summary"]["weeks"]), ("1.85.0", 1800, 1400, 3200, 128))
        self.assertEqual(health["summary"]["senior_depth"], "300/300")
        self.assertEqual(health["summary"]["senior_senses"], "15/300")
        dc = _json("reports/v1.18/doc_consistency_v185.json")
        self.assertTrue(dc["ok"] and dc["issues"] == [])
        from scripts.doc_consistency_v185 import check as check185
        from scripts.doc_consistency_v184 import check as check184
        from scripts.doc_consistency_v183 import check as check183
        out = check185()
        self.assertTrue(out["ok"], out["issues"])
        self.assertEqual(check184(), out)
        self.assertEqual(check183(), out)
        hg = _json("reports/v1.18/history_guard_v185.json")
        self.assertTrue(hg["ok"])
        self.assertTrue((ROOT / "scripts" / "rebuild_v185.py").exists())
        for rel in ("docs/UPGRADE_NOTES_v1.85.md", "docs/LEARNING_LOOP_v1.85.md", "docs/SEMANTIC_QA_v1.85.md",
                    "docs/REVIEW_WORKBENCH_v1.85.md", "docs/READABILITY_v1.85.md", "docs/AUDIO_MANIFEST_v1.85.md",
                    "docs/TEACHER_CLASS_REPORT_v1.85.md", "docs/PROJECT_HEALTH_v1.85.md",
                    "dist/cijie-learning-loop-guide-v1.85.md", "dist/cijie-teacher-class-sample-v1.85.md"):
            self.assertTrue((ROOT / rel).exists(), rel)
        # 历史产物保持冻结
        for rel, sha, size in (
            ("dist/cijie-learning-loop-v1.84.html", "145e4db3028aee63ff8ae19a7925181ca4d905dd143b8bd1f8af7145cd9cff97", 1475768),
            ("dist/cijie-learning-loop-v1.83.html", "ef40640d7f5acbc5059b11708d50047d6e5f8e69d7904a641d9f0c0910f68bf7", 343858),
        ):
            raw = (ROOT / rel).read_bytes()
            self.assertEqual((hashlib.sha256(raw).hexdigest(), len(raw)), (sha, size), rel)
        # NOTICE 同步当前 dist_data/cijie-1.85.0
        nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(nr, (ROOT / "src/cijie/NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        self.assertEqual(nr, (ROOT / "dist_data/cijie-1.88.0/NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        nt = nr.decode("utf-8")
        for tok in ("当前发行版：v1.88.0", "dist_data/cijie-1.88.0", "学习端 v1.86 产物", "学习端 v1.85 产物", "学习端 v1.84 产物", "6,528 行", "3,200", "42 题", "synthetic=true / human_review=false", "真实学生数据 0"):
            self.assertIn(tok, nt)
        m = _json("dist_data/cijie-1.88.0/manifest.json")
        self.assertEqual(m["lexicon_version"], "1.88.0")
        spm = _json("dist_data/cijie-1.88.0/stage_packs/manifest.json")
        self.assertEqual((spm["version"], spm["totals"]["rows"], spm["totals"]["presets"]), ("1.88.0", 31100, 11))


if __name__ == "__main__":
    unittest.main()