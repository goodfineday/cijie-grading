# -*- coding: utf-8 -*-
"""v1.84.0 回归测试：六学段独立课程包、12 周主题课程、42 题定级、学段化每日计划、离线应用、语义质检与历史守卫。"""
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


class TestV184CourseEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packs = cijie.build_course_packs_v184()

    def test_version_metadata_and_exports(self):
        self.assertEqual(cijie.__version__, "1.99.0")
        self.assertEqual((cijie.__algorithm_version__, cijie.__framework_version__), ("CGF-1.4", "CiJie-2.2"))
        for rel, needle in (("pyproject.toml", 'version = "1.99.0"'), ("CITATION.cff", "version: 1.99.0"),
                            (".zenodo.json", '"version": "1.99.0"')):
            self.assertIn(needle, (ROOT / rel).read_text(encoding="utf-8"), rel)
        for name in ("COURSE_SCHEMA_V184", "COURSE_PACK_SCHEMA_V184", "APP_SCHEMA_V184", "PACK_SCHEMA_V184",
                     "PLACEMENT_SCHEMA_V184", "PLACEMENT_RESULT_SCHEMA_V184", "LEARNER_SCHEMA_V184",
                     "DAILY_PLAN_SCHEMA_V184", "PARENT_SUMMARY_SCHEMA_V184", "TEACHER_CLASS_SCHEMA_V184",
                     "AUDIO_MANIFEST_SCHEMA_V184", "SEMANTIC_PRECHECK_SCHEMA_V184", "STAGE_ORDER_V184",
                     "STAGE_BANDS_V184", "WEEK_WORDS_V184", "WEEKS_V184", "STAGE_WORDS_V184",
                     "PLACEMENT_ITEMS_PER_BAND_V184", "PLACEMENT_THRESHOLDS_V184", "REVIEW_INTERVALS_V184",
                     "build_course_packs_v184", "build_stage_course_pack_v184", "build_learning_pack_v184",
                     "build_placement_test_v184", "score_placement_v184", "new_learning_state_v184",
                     "record_practice_v184", "due_cards_v184", "summarize_learning_state_v184",
                     "build_daily_plan_v184", "build_parent_summary_v184", "build_teacher_class_report_v184",
                     "precheck_course_semantics_v184", "build_audio_manifest_v184"):
            self.assertTrue(hasattr(cijie, name), name)
        self.assertIsNot(cijie.build_daily_plan, cijie.build_daily_plan_v184)
        self.assertIsNot(cijie.build_daily_plan, cijie.build_daily_plan_v183)
        self.assertTrue(callable(cijie.build_daily_plan))
        self.assertEqual(cijie.COURSE_SCHEMA_V184, "cijie-stage-course-v184-1.0")
        self.assertEqual(cijie.COURSE_PACK_SCHEMA_V184, "cijie-stage-course-pack-v184-1.0")
        self.assertEqual(cijie.APP_SCHEMA_V184, "cijie-learning-app-v184-1.0")
        self.assertEqual(cijie.PACK_SCHEMA_V184, "cijie-learning-pack-v184-1.0")
        self.assertEqual(cijie.STAGE_ORDER_V184, ("primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior"))
        self.assertEqual(cijie.REVIEW_INTERVALS_V184, (1, 3, 7, 14))
        # v1.83 API 仍可用
        self.assertTrue(callable(cijie.build_learning_pack_v183))
        self.assertEqual(cijie.build_placement_test().get("item_count"), 28)

    def test_six_stage_course_packs_300_words_each(self):
        self.assertEqual(list(self.packs.keys()), list(cijie.STAGE_ORDER_V184))
        total = 0
        for code, pack in self.packs.items():
            cards = pack["cards"]
            words = [c["w"] for c in cards]
            self.assertEqual(pack["schema"], cijie.COURSE_SCHEMA_V184)
            self.assertEqual(pack["stage"], code)
            self.assertEqual(pack["word_count"], 300)
            self.assertEqual(len(cards), 300)
            self.assertEqual(len(set(words)), 300, code)
            self.assertEqual(pack["weeks_count"], 12)
            self.assertEqual(pack["week_words"], 25)
            self.assertEqual(pack["grade_bands"], list(cijie.STAGE_BANDS_V184[code]))
            for c in cards:
                for key in ("w", "ipa", "pos", "pos_zh", "zh", "ex", "ex_zh", "band"):
                    self.assertTrue(c.get(key), f"{code}:{c.get('w')}:{key}")
                self.assertIn(c["band"], cijie.STAGE_BANDS_V184[code])
            total += len(cards)
        self.assertEqual(total, 1800)
        # 各学段词包彼此独立、不共享目标词
        all_words = [c["w"] for p in self.packs.values() for c in p["cards"]]
        self.assertEqual(len(set(all_words)), 1800)
        # 高中学段课程包确实是 G7 学术/高阶词，而非小学 300 词包
        senior_words = {c["w"] for c in self.packs["senior"]["cards"]}
        low_words = {c["w"] for c in self.packs["primary_low"]["cards"]}
        self.assertFalse(senior_words & low_words)
        self.assertIn("consequently", senior_words)

    def test_weeks_bind_reading_phonics_language_output(self):
        passage_ids = []
        for code, pack in self.packs.items():
            words = {c["w"] for c in pack["cards"]}
            weeks = pack["weeks"]
            self.assertEqual(len(weeks), 12)
            covered = []
            for i, w in enumerate(weeks, 1):
                self.assertEqual(w["week"], i)
                self.assertTrue(w["theme"])
                target = w["target_words"]
                self.assertEqual(len(target), 25)
                self.assertEqual(len(set(target)), 25)
                self.assertTrue(set(target) <= words)
                covered.extend(target)
                days = w["daily_words"]
                self.assertEqual(len(days), 5)
                self.assertTrue(all(len(d) == 5 for d in days))
                self.assertEqual(sorted(x for d in days for x in d), sorted(target))
                ps = w["passage"]
                self.assertIn(ps["grade_band"], cijie.STAGE_BANDS_V184[code])
                self.assertTrue(ps["id"] and ps["title"] and ps["text"] and ps["zh"])
                passage_ids.append(ps["id"])
                self.assertTrue(w["phonics_focus"].get("label") and w["phonics_focus"].get("practice"))
                lf = w["language_focus"]
                self.assertTrue(lf.get("function_zh") and lf.get("patterns") and lf.get("prompt") and lf.get("stage_expectation"))
                ot = w["output_task"]
                self.assertTrue(ot.get("type") and ot.get("title") and ot.get("prompt"))
                self.assertEqual(w["checkpoint"], i in (4, 8, 12))
            self.assertEqual(sorted(covered), sorted(words))
        self.assertEqual(len(passage_ids), 72)
        self.assertEqual(len(set(passage_ids)), 72)
        # 高中第 1 周主题/阅读与小学低不同
        self.assertNotEqual(self.packs["senior"]["weeks"][0]["passage"]["id"],
                            self.packs["primary_low"]["weeks"][0]["passage"]["id"])

    def test_depth_priority_and_honest_senior_gap(self):
        stats = {code: p["stats"] for code, p in self.packs.items()}
        for code in ("primary_low", "primary_mid", "primary_high", "bridge", "junior"):
            self.assertEqual(stats[code]["with_depth"], 300, code)
            self.assertEqual(stats[code]["with_usage"], 300, code)
        # 高中 G7 深度内容稀缺，如实保留缺口而非伪造覆盖
        self.assertEqual(stats["senior"]["with_depth"], 94)
        self.assertEqual(stats["senior"]["with_usage"], 90)
        self.assertEqual(stats["senior"]["with_senses"], 15)
        self.assertEqual(stats["senior"]["with_phrases"], 19)
        # 短语只挂中心词，功能词不误挂大量短语
        low = {c["w"]: c for c in self.packs["primary_low"]["cards"]}
        self.assertLessEqual(len(low["to"]["phrases"]), 5)
        self.assertTrue(all(p["p"].lower().split()[0] == "to" or p["p"].lower() == "to" for p in low["to"]["phrases"]))

    def test_single_stage_pack_and_pack_summary(self):
        sp = cijie.build_stage_course_pack_v184("primary_mid")
        self.assertEqual((sp["stage"], sp["word_count"], len(sp["weeks"])), ("primary_mid", 300, 12))
        self.assertEqual(sp["grade_bands"], ["G2"])
        pack = cijie.build_learning_pack_v184()
        self.assertEqual((pack["schema"], pack["app_schema"], pack["version"]),
                         ("cijie-learning-pack-v184-1.0", "cijie-learning-app-v184-1.0", "1.99.0"))
        self.assertTrue(pack["synthetic"] is True and pack["human_review"] is False and pack["real_student_data"] is False)
        self.assertTrue(pack["calibrated"] is False and pack["not_official_curriculum"] is True)
        self.assertEqual(pack["course_summary"], {
            "stage_count": 6, "words_per_stage": 300, "total_course_words": 1800,
            "weeks_per_stage": 12, "words_per_week": 25, "placement_items": 42, "total_reading_weeks": 72,
        })
        self.assertEqual(pack["audio_manifest_summary"], {"rows": 3600, "word_rows": 1800, "sentence_rows": 1800, "bundled_audio_files": 0})
        self.assertEqual(len(pack["entry_routes"]), 4)
        self.assertEqual(len(pack["capability_map"]), 6)
        self.assertEqual(len(pack["semantic_rubric"]), 5)

    def test_placement_42_and_scoring_thresholds(self):
        test = cijie.build_placement_test_v184()
        self.assertEqual((test["schema"], test["version"], test["item_count"]), ("cijie-placement-v184-1.0", "1.99.0", 42))
        items = test["items"]
        self.assertEqual([it["id"] for it in items], [f"P{i:02d}" for i in range(1, 43)])
        for i in range(1, 8):
            band = f"G{i}"
            band_items = [it for it in items if it["band"] == band]
            self.assertEqual(len(band_items), 6)
            self.assertEqual({it["type"] for it in band_items},
                             {"meaning_to_word", "word_to_meaning", "sentence_gap"})
            for t in ("meaning_to_word", "word_to_meaning", "sentence_gap"):
                self.assertEqual(sum(1 for it in band_items if it["type"] == t), 2)
        for it in items:
            opts = it["options"]
            self.assertEqual(len(opts), 4)
            self.assertEqual(len(set(opts)), 4)
            self.assertEqual(opts[it["answer"]], it["answer_text"])
            self.assertTrue(it["prompt"])
        full = cijie.score_placement_v184([{"id": it["id"], "chosen": it["answer"]} for it in items])
        self.assertEqual((full["schema"], full["correct"], full["total"], full["recommended_stage"]),
                         ("cijie-placement-result-v184-1.0", 42, 42, "senior"))
        zero = cijie.score_placement_v184({})
        self.assertEqual(zero["recommended_stage"], "primary_low")
        for stage, th in (("primary_low", 0), ("primary_mid", 12), ("primary_high", 18),
                          ("bridge", 24), ("junior", 30), ("senior", 36)):
            ans = [{"id": it["id"], "chosen": it["answer"] if i < th else (it["answer"] + 1) % 4}
                   for i, it in enumerate(items)]
            self.assertEqual(cijie.score_placement_v184(ans)["recommended_stage"], stage, (stage, th))

    def test_learning_state_review_and_plan_per_stage(self):
        st = cijie.new_learning_state_v184("senior", 1)
        self.assertEqual((st["schema"], st["stage"], st["week"]), ("cijie-learning-state-v184-1.0", "senior", 1))
        senior_words = [c["w"] for c in self.packs["senior"]["cards"][:4]]
        st = cijie.record_practice_v184(st, senior_words[0], True, "dictation", "2026-12-28")
        st = cijie.record_practice_v184(st, senior_words[0], True, "dictation", "2026-12-28")
        st = cijie.record_practice_v184(st, senior_words[1], False, "listen_word", "2026-12-28")
        st = cijie.record_practice_v184(st, senior_words[1], False, "listen_word", "2026-12-28")
        c = st["cards"][senior_words[0]]
        self.assertEqual((c["attempts"], c["correct"], c["streak"], c["due"]), (2, 2, 2, "2027-01-04"))
        self.assertEqual(st["cards"][senior_words[1]]["due"], "2026-12-29")
        self.assertIn(senior_words[1], cijie.due_cards_v184(st, "2026-12-29"))
        summary = cijie.summarize_learning_state_v184(st, "2026-12-28")
        self.assertEqual(summary["schema"], "cijie-learner-summary-v184-1.0")
        self.assertEqual(summary["stage"], "senior")
        self.assertEqual(summary["week_theme"], self.packs["senior"]["weeks"][0]["theme"])
        self.assertEqual(summary["course_words"], 300)
        self.assertEqual([x["word"] for x in summary["weak_words"]], [senior_words[1]])
        plan = cijie.build_daily_plan_v184(st, "2026-12-28")
        self.assertEqual((plan["schema"], plan["stage"], plan["week"]), ("cijie-daily-plan-v184-1.0", "senior", 1))
        self.assertEqual(len(plan["tasks"]), 8)
        self.assertEqual([t["type"] for t in plan["tasks"]],
                         ["review_due", "weak_words", "warmup", "new_words", "dictation", "reading", "language_focus", "output"])
        self.assertEqual(plan["passage"]["id"], self.packs["senior"]["weeks"][0]["passage"]["id"])
        self.assertEqual(plan["language_focus"], self.packs["senior"]["weeks"][0]["language_focus"])
        self.assertEqual(plan["output_task"], self.packs["senior"]["weeks"][0]["output_task"])
        for w in plan["tasks"][3]["words"]:
            self.assertIn(w, {c["w"] for c in self.packs["senior"]["cards"]})
        # 小学低年级计划与高中不同、每日新词上限为 4
        low_state = cijie.new_learning_state_v184("primary_low", 1)
        low_plan = cijie.build_daily_plan_v184(low_state, "2026-12-28")
        self.assertEqual(low_plan["grade_bands"], ["G1"])
        self.assertLessEqual(low_plan["new_word_count"], 4)
        self.assertNotEqual(low_plan["passage"]["id"], plan["passage"]["id"])
        self.assertTrue(set(low_plan["tasks"][3]["words"]) <= {c["w"] for c in self.packs["primary_low"]["cards"]})

    def test_parent_summary_and_teacher_report_synthetic(self):
        st1 = cijie.new_learning_state_v184("primary_mid", 1)
        w1 = [c["w"] for c in self.packs["primary_mid"]["cards"][:2]]
        st1 = cijie.record_practice_v184(st1, w1[0], True, "dictation", "2026-12-28")
        st1 = cijie.record_practice_v184(st1, w1[1], False, "dictation", "2026-12-28")
        parent = cijie.build_parent_summary_v184(st1, "2026-12-28")
        self.assertEqual(parent["schema"], "cijie-parent-summary-v184-1.0")
        self.assertEqual(parent["version"], "1.99.0")
        self.assertEqual(parent["week"], 1)
        self.assertEqual(parent["stage_course_words"], 300)
        self.assertTrue(parent.get("not_standardized_assessment", True))
        tea = cijie.build_teacher_class_report_v184([
            {"student_id": "SYN-A", "state": st1},
            {"student_id": "SYN-B", "state": cijie.new_learning_state_v184("senior", 1)},
        ], date="2026-12-28")
        self.assertEqual((tea["schema"], tea["version"]), ("cijie-teacher-class-report-v184-1.0", "1.99.0"))
        self.assertTrue(tea["synthetic"] is True and tea["human_review"] is False and tea["real_student_data"] is False)
        self.assertEqual((tea["student_count"], tea["active_count"]), (2, 1))
        self.assertEqual(tea["stage_course_words"], 300)
        md = cijie.render_teacher_class_report_markdown_v184(tea)
        self.assertIn("v1.84", md)
        self.assertIn("不排名", md)

    def test_audio_manifest_and_semantic_precheck(self):
        am = cijie.build_audio_manifest_v184(self.packs)
        self.assertEqual((am["schema"], am["version"], am["rows"], am["word_rows"], am["sentence_rows"], am["bundled_audio_files"]),
                         ("cijie-audio-manifest-v184-1.0", "1.99.0", 3600, 1800, 1800, 0))
        self.assertEqual(len(am["items"]), 3600)
        self.assertEqual(am["stages"], list(cijie.STAGE_ORDER_V184))
        self.assertTrue(all(x["bundled"] is False and x["status"] == "pending_own_recording_or_buyout_license" for x in am["items"]))
        self.assertEqual(sum(1 for x in am["items"] if x["stage"] == "senior"), 600)
        sem = cijie.precheck_course_semantics_v184(self.packs)
        self.assertEqual((sem["schema"], sem["version"], sem["cards"], sem["flagged_cards"]),
                         ("cijie-semantic-precheck-v184-1.0", "1.99.0", 1800, 0))
        self.assertTrue(sem["synthetic"] is True and sem["human_review"] is False)


class TestV184ArtifactsAndDocs(unittest.TestCase):
    def test_app_html_hash_offline_and_markers(self):
        build = _json("reports/v1.18/learning_app_build_v184.json")
        audit = _json("reports/v1.18/learning_app_audit_v184.json")
        path = ROOT / build["html_path"]
        raw = path.read_bytes()
        self.assertEqual(len(raw), build["html_bytes"])
        self.assertEqual(hashlib.sha256(raw).hexdigest(), build["html_sha256"])
        self.assertTrue(audit["passed"] and audit["issues"] == [] and len(audit["checks"]) == 31)
        html = raw.decode("utf-8")
        self.assertNotIn("__CIJIE_DATA__", html)
        self.assertNotIn("__VERSION__", html)
        for bad in ("<script src=", '<link rel="stylesheet"', "@import url(", 'src="http', 'href="http'):
            self.assertNotIn(bad, html)
        for claim in ("经真实学生验证", "保证提分", "官方课标同步", "配套教材", "同步教材", "真人教师审校通过"):
            self.assertNotIn(claim, html)
        for marker in ("42 题诊断定级", "六学段课程包", "选择学习周", "今日学习计划", "家长摘要", "教师离线班级报告",
                       "本周输出任务", "分级阅读", "拼读专项", "语言功能", "听音选义", "看词选义", "听写", "speechSynthesis",
                       "localStorage", "cijie_learning_loop_v184_state", "synthetic=true / human_review=false",
                       "0 个随包音频", "不是官方课标", "不是标准化测评", "不排名"):
            self.assertIn(marker, html, marker)
        # 嵌入数据包含六学段课程包，而不是单份 300 词包
        start = html.index('<script id="cijie-data" type="application/json">') + len('<script id="cijie-data" type="application/json">')
        end = html.index("</script>", start)
        data = json.loads(html[start:end])
        self.assertEqual(data["version"], "1.84.0")
        self.assertEqual(list(data["stage_course_packs"].keys()), list(cijie.STAGE_ORDER_V184))
        self.assertTrue(all(len(data["stage_course_packs"][c]["cards"]) == 300 for c in cijie.STAGE_ORDER_V184))
        self.assertEqual(data["placement"]["item_count"], 42)

    def test_reports_and_guards(self):
        sem = _json("reports/v1.18/semantic_precheck_v184.json")
        self.assertEqual((sem["cards"], sem["flagged_cards"]), (1800, 0))
        cal = _json("reports/v1.18/semantic_calibration_v184.json")
        self.assertEqual((cal["version"], cal["total_probes"], cal["rule_detectable_recall"],
                          cal["clean_false_positive_rate"], cal["novel_semantic_mismatch_rule_detection"]),
                         ("1.84.0", 420, 1.0, 0.0, 0.0))
        wb = _json("reports/v1.18/review_workbench_v184.json")
        self.assertEqual((wb["rows"], wb["reviewed"], wb["status"], wb["course_cards_prechecked"]),
                         (375, 0, "pending_human_review", 1800))
        am = _json("reports/v1.18/audio_manifest_v184.json")
        self.assertEqual((am["rows"], am["bundled_audio_files"]), (3600, 0))
        tea = _json("reports/v1.18/teacher_class_report_sample_v184.json")
        self.assertEqual((tea["version"], tea["student_count"], tea["synthetic"], tea["real_student_data"]),
                         ("1.84.0", 2, True, False))
        health = _json("reports/v1.18/project_health_v184.json")
        hl = health["learning_loop_v184"]
        self.assertEqual((health["version"], hl["course_words_total"], hl["placement_items"], hl["total_reading_weeks"]),
                         ("1.84.0", 1800, 42, 72))
        self.assertEqual(hl["stage_depth_coverage"]["senior"]["with_depth"], 94)
        self.assertEqual(health["known_gaps"]["senior_with_depth"], 94)
        self.assertEqual(health["known_gaps"]["real_student_data"], 0)
        self.assertEqual(health["known_gaps"]["real_teacher_ratings"], 0)
        dc = _json("reports/v1.18/doc_consistency_v184.json")
        self.assertTrue(dc["ok"] and dc["issues"] == [])
        self.assertEqual(len(dc["checks"]), 46)
        from scripts.doc_consistency_v184 import check as check184
        from scripts.doc_consistency_v183 import check as check183
        from scripts.doc_consistency_v182 import check as check182
        out = check184()
        self.assertTrue(out["ok"], out["issues"])
        self.assertEqual(check183(), out)
        self.assertEqual(check182(), out)
        hg = _json("reports/v1.18/history_guard_v184.json")
        self.assertTrue(hg["ok"])
        self.assertEqual(len(hg["checks"]), 36)
        self.assertTrue((ROOT / "scripts" / "rebuild_v184.py").exists())
        for rel in ("docs/UPGRADE_NOTES_v1.84.md", "docs/LEARNING_LOOP_v1.84.md", "docs/SEMANTIC_QA_v1.84.md",
                    "docs/REVIEW_WORKBENCH_v1.84.md", "docs/AUDIO_MANIFEST_v1.84.md",
                    "docs/TEACHER_CLASS_REPORT_v1.84.md", "docs/PROJECT_HEALTH_v1.84.md",
                    "dist/cijie-learning-loop-guide-v1.84.md", "dist/cijie-teacher-class-sample-v1.84.md"):
            self.assertTrue((ROOT / rel).exists(), rel)
        # v1.83 历史产物保持冻结
        b183 = _json("reports/v1.18/learning_app_build_v183.json")
        app183 = (ROOT / b183["html_path"]).read_bytes()
        self.assertEqual(hashlib.sha256(app183).hexdigest(), b183["html_sha256"])
        self.assertEqual(len(app183), 343858)
        # 当前 NOTICE 同步，历史 v1.83 段落保留
        nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(nr, (ROOT / "src/cijie/NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        self.assertEqual(nr, (ROOT / "dist_data/cijie-1.99.0/NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        nt = nr.decode("utf-8")
        for tok in ("当前发行版：v1.99.0", "dist_data/cijie-1.99.0", "学习端 v1.85 产物", "学习端 v1.84 产物", "学习端 v1.83 产物",
                    "6,400 行", "3,200", "42 题", "synthetic=true / human_review=false", "真实学生数据 0"):
            self.assertIn(tok, nt)
        m = _json("dist_data/cijie-1.99.0/manifest.json")
        self.assertEqual(m["lexicon_version"], "1.99.0")
        spm = _json("dist_data/cijie-1.99.0/stage_packs/manifest.json")
        self.assertEqual((spm["version"], spm["totals"]["rows"], spm["totals"]["presets"]), ("1.99.0", 31100, 11))


if __name__ == "__main__":
    unittest.main()