# -*- coding: utf-8 -*-
"""v1.83.0 回归测试：学习引擎 2.0、离线学习闭环应用、语义质检与人工工作台、音频权属清单、教师离线班级报告、文档与历史守卫。"""
from __future__ import annotations

import csv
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


class TestV183Engine(unittest.TestCase):
    def test_version_metadata_and_exports(self):
        self.assertEqual(cijie.__version__, "2.3.0")
        self.assertEqual((cijie.__algorithm_version__, cijie.__framework_version__), ("CGF-1.4", "CiJie-2.3"))
        for rel, needle in (("pyproject.toml", 'version = "2.3.0"'), ("CITATION.cff", "version: 2.3.0"),
                            (".zenodo.json", '"version": "2.3.0"')):
            self.assertIn(needle, (ROOT / rel).read_text(encoding="utf-8"), rel)
        for name in ("APP_SCHEMA_V183", "PACK_SCHEMA_V183", "PLACEMENT_SCHEMA", "PLACEMENT_RESULT_SCHEMA",
                     "LEARNER_SCHEMA", "DAILY_PLAN_SCHEMA", "PARENT_SUMMARY_SCHEMA", "TEACHER_CLASS_SCHEMA",
                     "SEMANTIC_RUBRIC_SCHEMA", "SEMANTIC_PRECHECK_SCHEMA", "SEMANTIC_CALIBRATION_SCHEMA",
                     "REVIEW_WORKBENCH_SCHEMA", "AUDIO_MANIFEST_SCHEMA", "REVIEW_INTERVALS", "STAGE_CAPABILITY_MAP",
                     "ENTRY_ROUTES", "SEMANTIC_RUBRIC", "build_placement_test", "score_placement",
                     "new_learning_state", "record_practice", "due_cards", "summarize_learning_state",
                     "build_daily_plan_v183", "build_parent_summary", "build_teacher_class_report",
                     "render_teacher_class_report_markdown", "precheck_card_semantic", "precheck_pack_semantic",
                     "build_semantic_regression_v183", "build_review_workbench_rows", "build_audio_manifest",
                     "build_learning_pack_v183"):
            self.assertTrue(hasattr(cijie, name), name)
        # 新 build_daily_plan 以别名导出，不覆盖既有复习 API
        self.assertIsNot(cijie.build_daily_plan, cijie.build_daily_plan_v183)
        self.assertTrue(callable(cijie.build_daily_plan))
        self.assertEqual(cijie.APP_SCHEMA_V183, "cijie-learning-app-v183-1.0")
        self.assertEqual(cijie.PACK_SCHEMA_V183, "cijie-learning-pack-1.0")
        self.assertEqual(cijie.REVIEW_INTERVALS, (1, 3, 7, 14))

    def test_capability_map_and_entry_routes(self):
        self.assertEqual(len(cijie.STAGE_CAPABILITY_MAP), 6)
        dims = {"listening", "speaking", "reading", "writing", "vocabulary", "grammar_pragmatics", "learning_strategy"}
        for cap in cijie.STAGE_CAPABILITY_MAP:
            code = cap["stage"]
            self.assertEqual(set(cap["dimensions"].keys()), dims, code)
            self.assertTrue(all(isinstance(v, str) and len(v) > 4 for v in cap["dimensions"].values()), code)
            self.assertTrue(cap["grade_bands"] and cap["name_zh"])
        self.assertEqual([r["code"] for r in cijie.ENTRY_ROUTES],
                         ["zero_start", "primary_grade3", "junior_grade7", "senior_start"])
        self.assertEqual([r["entry_stage"] for r in cijie.ENTRY_ROUTES],
                         ["primary_low", "primary_mid", "bridge", "senior"])
        for r in cijie.ENTRY_ROUTES:
            self.assertTrue(r["name_zh"] and r["grade_note"] and r["bridge_plan"])
            self.assertGreaterEqual(len(r["diagnostic_focus"]), 2)
        self.assertEqual(len(cijie.SEMANTIC_RUBRIC), 5)
        self.assertEqual({x["code"] for x in cijie.SEMANTIC_RUBRIC},
                         {"target_match", "translation_fidelity", "pos_sense_fit", "stage_fit", "naturalness"})

    def test_placement_test_contract(self):
        test = cijie.build_placement_test()
        self.assertEqual((test["schema"], test["version"], test["item_count"]), ("cijie-placement-v183-1.0", "2.3.0", 28))
        self.assertEqual(test["bands"], ["G1", "G2", "G3", "G4", "G5", "G6", "G7"])
        self.assertEqual([it["id"] for it in test["items"]], [f"P{i:02d}" for i in range(1, 29)])
        for band in test["bands"]:
            self.assertEqual(sum(1 for it in test["items"] if it["band"] == band), 4, band)
        for it in test["items"]:
            opts = it["options"]
            self.assertEqual((it["type"] in ("meaning_to_word", "word_to_meaning", "sentence_gap")), True, it["id"])
            self.assertEqual(len(opts), 4, it["id"])
            self.assertEqual(len(set(opts)), 4, it["id"])
            self.assertTrue(0 <= it["answer"] < 4 and opts[it["answer"]] == it["answer_text"], it["id"])
            self.assertTrue(it["prompt"] and it["word"] and it["meaning_zh"] and it["example"] and it["example_zh"], it["id"])
            # 原创例句不得照搬外部教材；仅做基础长度与完整性检查
            self.assertGreaterEqual(len(it["example"]), 8, it["id"])
        self.assertTrue(test["synthetic"] and not test["human_review"] and not test["real_student_data"])
        self.assertTrue(test["not_standardized_assessment"])
        self.assertEqual(test["scoring_thresholds"], {"senior": 24, "junior": 20, "bridge": 17, "primary_high": 13,
                                                      "primary_mid": 8, "primary_low": 0})

    def test_placement_scoring_and_boundaries(self):
        test = cijie.build_placement_test()
        full = cijie.score_placement([{"id": it["id"], "chosen": it["answer"]} for it in test["items"]])
        self.assertEqual((full["schema"], full["total"], full["correct"], full["pct"]), ("cijie-placement-result-v183-1.0", 28, 28, 100.0))
        self.assertEqual((full["recommended_stage"], full["recommended_stage_name"]), ("senior", "高中"))
        self.assertTrue(full["not_standardized_assessment"] and not full["real_student_data"])
        zero = cijie.score_placement({})
        self.assertEqual((zero["correct"], zero["pct"], zero["recommended_stage"]), (0, 0.0, "primary_low"))
        # 阈值边界：逐题累加正确数验证
        cases = {0: "primary_low", 7: "primary_low", 8: "primary_mid", 12: "primary_mid", 13: "primary_high",
                 16: "primary_high", 17: "bridge", 19: "bridge", 20: "junior", 23: "junior", 24: "senior", 28: "senior"}
        for correct, expected in cases.items():
            ans = [{"id": it["id"], "chosen": it["answer"] if i < correct else (it["answer"] + 1) % 4}
                   for i, it in enumerate(test["items"])]
            res = cijie.score_placement(ans)
            self.assertEqual(res["correct"], correct)
            self.assertEqual(res["recommended_stage"], expected, (correct, expected))
        # 兼容 {id: chosen} 与 [{id, correct}] 两种输入
        by_map = {it["id"]: it["answer"] for it in test["items"]}
        self.assertEqual(cijie.score_placement(by_map)["correct"], 28)
        by_bool = [{"id": it["id"], "correct": True} for it in test["items"][:17]]
        r17 = cijie.score_placement(by_bool)
        self.assertEqual((r17["correct"], r17["recommended_stage"]), (17, "bridge"))
        self.assertEqual(len(r17["band_breakdown"]), 7)
        self.assertTrue(r17["confidence_hint"] and r17["next_step"] and r17["boundary"])

    def test_learning_state_spaced_review_and_mastery(self):
        state = cijie.new_learning_state("primary_mid")
        self.assertEqual((state["schema"], state["stage"]), ("cijie-learning-app-v183-1.0", "primary_mid"))
        self.assertEqual(cijie.due_cards(state, "2026-12-28"), [])
        # 第一次答对：3 天后复习
        state = cijie.record_practice(state, "apple", True, "dictation", "2026-12-28")
        c = state["cards"]["apple"]
        self.assertEqual((c["attempts"], c["correct"], c["streak"], c["last"], c["due"], c["last_mode"]),
                         (1, 1, 1, "2026-12-28", "2026-12-31", "dictation"))
        self.assertEqual(cijie.due_cards(state, "2026-12-30"), [])
        self.assertEqual(cijie.due_cards(state, "2026-12-31"), ["apple"])
        # 第二次答对：7 天
        state = cijie.record_practice(state, "apple", True, "dictation", "2026-12-31")
        self.assertEqual(state["cards"]["apple"]["due"], "2027-01-07")
        # 第三次答对：14 天，等级 4 已掌握
        state = cijie.record_practice(state, "apple", True, "dictation", "2027-01-07")
        self.assertEqual(state["cards"]["apple"]["due"], "2027-01-21")
        s = cijie.summarize_learning_state(state, "2027-01-21")
        self.assertEqual((s["mastery_counts"]["4"], s["mastered"], s["accuracy_pct"]), (1, 1, 100.0))
        self.assertEqual((s["touched"], s["total_attempts"], s["due_count"]), (1, 3, 1))
        # 答错：次日复习，连续归零，进入错词
        state = cijie.record_practice(state, "bread", False, "listen_word", "2026-12-28")
        b = state["cards"]["bread"]
        self.assertEqual((b["attempts"], b["correct"], b["streak"], b["due"]), (1, 0, 0, "2026-12-29"))
        state = cijie.record_practice(state, "bread", False, "listen_word", "2026-12-29")
        s = cijie.summarize_learning_state(state, "2026-12-30")
        self.assertEqual(s["due_words"], ["bread"])
        self.assertTrue(any(w["word"] == "bread" for w in s["weak_words"]))
        self.assertTrue(s["not_standardized_assessment"] and not s["real_student_data"])
        # 未知学段优雅回退到 primary_high，不产生不可用状态
        self.assertEqual(cijie.new_learning_state("university")["stage"], "primary_high")

    def test_daily_plan_parent_summary_and_teacher_report(self):
        state = cijie.new_learning_state("primary_mid")
        for w, ok, d in (("apple", True, "2026-12-28"), ("bread", False, "2026-12-28"), ("bread", False, "2026-12-29")):
            state = cijie.record_practice(state, w, ok, "dictation", d)
        plan = cijie.build_daily_plan_v183(state, "2026-12-30")
        self.assertEqual((plan["schema"], plan["version"], plan["synthetic"], plan["human_review"]),
                         ("cijie-daily-plan-v183-1.0", "2.3.0", True, False))
        self.assertLessEqual(plan["new_word_count"], 5)
        self.assertEqual(plan["review_due_count"], 1)
        self.assertTrue(any("bread" in t["words"] for t in plan["tasks"] if "words" in t))
        out_task = next(t for t in plan["tasks"] if t["type"] == "output")["task"]
        self.assertTrue(out_task["title"] and out_task["prompt"])
        self.assertTrue(plan["next_step"])
        self.assertTrue(plan["boundary"])
        parent = cijie.build_parent_summary(state, "2026-12-30")
        self.assertEqual((parent["schema"], parent["version"], parent["not_standardized_assessment"]),
                         ("cijie-parent-summary-v183-1.0", "2.3.0", True))
        self.assertEqual(parent["stage_name"], "小学中年级")
        self.assertTrue(parent["headline"] and parent["strengths"] and parent["focus"] and parent["home_tip"])
        self.assertIn("不用于排名", parent["boundary"])
        self.assertTrue(parent["synthetic"] and not parent["human_review"] and not parent["real_student_data"])
        empty = cijie.new_learning_state("primary_low")
        p0 = cijie.build_parent_summary(empty, "2026-12-28")
        self.assertTrue(p0["focus"])
        plan0 = cijie.build_daily_plan_v183(empty, "2026-12-28")
        self.assertGreaterEqual(plan0["new_word_count"], 1)

        st1 = cijie.new_learning_state("primary_mid")
        for w, ok in (("apple", True), ("bread", False), ("water", True), ("apple", True), ("bread", True)):
            st1 = cijie.record_practice(st1, w, ok, "dictation", "2026-12-28")
        st2 = cijie.new_learning_state("primary_mid")
        for w, ok in (("apple", True), ("water", False), ("water", False), ("bread", True)):
            st2 = cijie.record_practice(st2, w, ok, "listen_word", "2026-12-28")
        report = cijie.build_teacher_class_report([{"student_id": "SYN-S01", "state": st1}, {"student_id": "SYN-S02", "state": st2}], date="2026-12-28")
        self.assertEqual((report["schema"], report["version"], report["student_count"], report["active_count"]),
                         ("cijie-teacher-class-report-v183-1.0", "2.3.0", 2, 2))
        self.assertEqual(report["avg_accuracy_pct"], 65.0)
        self.assertEqual(len(report["students"]), 2)
        self.assertEqual([s["student_id"] for s in report["students"]], ["SYN-S01", "SYN-S02"])
        self.assertTrue(report["teaching_suggestions"] and report["top_weak_words"])
        self.assertTrue(report["not_standardized_assessment"] and not report["real_student_data"])
        self.assertIn("not_standardized_assessment", report)
        md = cijie.render_teacher_class_report_markdown(report)
        self.assertIn("SYN-S01", md)
        self.assertIn("离线", md)
        self.assertIn("不排名", md)
        # 允许直接传 state 列表，自动生成匿名编号
        report2 = cijie.build_teacher_class_report([st1, st2], date="2026-12-28")
        self.assertEqual([s["student_id"] for s in report2["students"]], ["S01", "S02"])

    def test_pack_contract(self):
        p = cijie.build_learning_pack_v183()
        self.assertEqual((p["version"], p["schema"], p["app_schema"], p["kind"]),
                         ("2.3.0", "cijie-learning-pack-1.0", "cijie-learning-app-v183-1.0", "learning_engine_v183"))
        self.assertTrue(p["synthetic"] and not p["human_review"] and not p["real_student_data"]
                        and not p["calibrated"] and p["not_official_curriculum"])
        self.assertEqual(len(p["stage_paths"]), 6)
        self.assertEqual(sum(s["lexicon_words"] for s in p["stage_paths"]), 15753)
        self.assertEqual([s["code"] for s in p["stage_paths"]],
                         ["primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior"])
        self.assertEqual(len(p["capability_map"]), 6)
        self.assertEqual([c["stage"] for c in p["capability_map"]],
                         ["primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior"])
        self.assertTrue(all(len(c["dimensions"]) == 7 for c in p["capability_map"]))
        self.assertEqual(len(p["entry_routes"]), 4)
        self.assertEqual(p["placement"]["item_count"], 28)
        self.assertEqual(p["review_policy"]["intervals_days"], [1, 3, 7, 14])
        self.assertEqual(p["review_policy"]["mastery_levels"], ["未接触", "见过", "能辨认", "能拼写", "已掌握"])
        self.assertEqual(p["audio_manifest_summary"], {"rows": 600, "word_rows": 300, "sentence_rows": 300, "bundled_audio_files": 0})
        self.assertEqual(len(p["semantic_rubric"]), 5)
        self.assertEqual(len(p["listening_lab"]["items"]), 300)
        self.assertEqual(len(p["stage_plans"]), 6)
        self.assertIn("不是标准化测评", p["boundary"])
        self.assertIn("不是官方课标", p["boundary"])
        self.assertIn("真实学生数据 0", p["boundary"])
        for code in ("primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior"):
            self.assertEqual(len(p["stage_plans"][code]["weeks_detail"]), 12)

    def test_semantic_precheck_and_calibration(self):
        launch = cijie.build_launch_pack_v181()
        sem = cijie.precheck_pack_semantic(launch)
        self.assertEqual((sem["schema"], sem["version"], sem["cards"], sem["flagged_cards"]),
                         ("cijie-semantic-precheck-v183-1.0", "2.3.0", 300, 0))
        self.assertEqual(sem["code_counts"], {})
        self.assertEqual(sem["issues"], [])
        self.assertTrue(sem["synthetic"] and not sem["human_review"])
        self.assertEqual(len(cijie.SEMANTIC_RUBRIC), 5)
        self.assertIn("必须结合人工评分表", sem["boundary"])
        cal = cijie.build_semantic_regression_v183(launch)
        self.assertEqual((cal["schema"], cal["version"], cal["sample_size"], cal["total_probes"]),
                         ("cijie-semantic-calibration-v183-1.0", "2.3.0", 60, 420))
        self.assertEqual(cal["rule_detectable_recall"], 1.0)
        self.assertEqual(cal["clean_false_positive_rate"], 0.0)
        self.assertEqual(cal["semantic_swap_copy_detection_rate"], 1.0)
        self.assertEqual(cal["novel_semantic_mismatch_rule_detection"], 0.0)
        self.assertTrue(cal["synthetic"] and not cal["human_review"] and not cal["real_student_data"])
        self.assertEqual(set(cal["per_condition"].keys()),
                         {"clean", "missing_target", "placeholder", "en_cjk", "en_overlong", "zh_missing", "semantic_swap"})
        self.assertEqual(cal["per_condition"]["clean"]["flagged"], 0)
        self.assertEqual(cal["per_condition"]["clean"]["n"], 60)
        for key in ("missing_target", "placeholder", "en_cjk", "en_overlong", "zh_missing", "semantic_swap"):
            self.assertEqual(cal["per_condition"][key]["flagged"], 60, key)
            self.assertEqual(cal["per_condition"][key]["detection_rate"], 1.0, key)
        self.assertIn("无法可靠发现", cal["boundary"])
        self.assertIn("人工", cal["boundary"])
        # 单卡变异测试
        card = dict(launch["cards"][0])
        bad = dict(card)
        bad["ex"] = "这是中文。"
        res = cijie.precheck_card_semantic(bad)
        self.assertTrue(res["flagged"])
        self.assertIn("en_cjk", res["codes"])
        self.assertIn("missing_target", res["codes"])
        self.assertTrue(res["needs_human_review"])
        self.assertEqual(res["severity"], "blocker")
        self.assertIn("仍需真人", res["rule_boundary"])

    def test_workbench_and_audio_manifest(self):
        q = _json("reports/v1.18/content_review_queue_v182.json")
        with (ROOT / q["csv_path"]).open(encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh))
        self.assertEqual(len(rows), 375)
        wb = cijie.build_review_workbench_rows(rows)
        self.assertEqual(len(wb), 375)
        for r in wb:
            self.assertEqual(r["status"], "pending_human_review")
            self.assertEqual(r["ai_precheck_status"], "suggested_only_not_human_review")
            self.assertTrue(r["ai_precheck_action"] and r["ai_precheck_hint"])
            self.assertEqual((r["review_decision"], r["reviewer_role"], r["reviewed_at"], r["final_text"]), ("", "", "", ""))
        self.assertTrue(all(r["ai_precheck_action"] in ("age_review", "phrase_check", "rewrite_example", "rewrite_translation", "translation_polish")
                            for r in wb))
        self.assertEqual({r["category"] for r in wb}, {"duplicate_example", "duplicate_translation", "sensitive_context",
                                                       "phrase_inflection_unverified", "zh_ascii"})
        am = cijie.build_audio_manifest()
        self.assertEqual((am["schema"], am["version"], am["rows"], am["word_rows"], am["sentence_rows"], am["bundled_audio_files"]),
                         ("cijie-audio-manifest-v183-1.0", "2.3.0", 600, 300, 300, 0))
        self.assertEqual(len(am["items"]), 600)
        self.assertTrue(am["synthetic"] and not am["human_review"] and not am["real_student_data"])
        kinds = {x["kind"] for x in am["items"]}
        self.assertEqual(kinds, {"word", "sentence"})
        self.assertEqual(sum(1 for x in am["items"] if x["kind"] == "word"), 300)
        self.assertEqual(sum(1 for x in am["items"] if x["kind"] == "sentence"), 300)
        for x in am["items"]:
            self.assertEqual(x["status"], "pending_own_recording_or_buyout_license")
            self.assertFalse(x["bundled"])
            self.assertTrue(x["text"] and x["planned_filename"])
            self.assertEqual(x["sha256"], "")
        self.assertEqual(am["items"][0]["asset_id"], "W001")
        self.assertEqual(am["items"][-1]["asset_id"], "S300")
        self.assertIn("尚未随包音频", am["policy"]["rights"])


class TestV183Artifacts(unittest.TestCase):
    def test_learning_app_build_and_audit(self):
        build = _json("reports/v1.18/learning_app_build_v183.json")
        self.assertEqual((build["version"], build["kind"], build["synthetic"], build["human_review"]),
                         ("1.83.0", "learning_app_build_v183", True, False))
        self.assertEqual((build["stage_count"], build["lexicon_words_total"], build["capability_dimensions"],
                          build["entry_routes"], build["placement_items"], build["audio_manifest_rows"], build["bundled_audio_files"]),
                         (6, 15753, 7, 4, 28, 600, 0))
        self.assertEqual((build["html_path"], build["semantic_rubric_dimensions"]),
                         ("dist/cijie-learning-loop-v1.83.html", 5))
        self.assertEqual(build["review_intervals"], [1, 3, 7, 14])
        app = ROOT / build["html_path"]
        data = app.read_bytes()
        self.assertEqual(len(data), build["html_bytes"])
        self.assertGreater(len(data), 300000)
        self.assertEqual(hashlib.sha256(data).hexdigest(), build["html_sha256"])
        audit = _json("reports/v1.18/learning_app_audit_v183.json")
        self.assertEqual((audit["version"], audit["kind"], audit["passed"], audit["issues"]),
                         ("1.83.0", "learning_app_audit_v183", True, []))
        self.assertEqual(len(audit["checks"]), 20)
        self.assertEqual(audit["html_sha256"], build["html_sha256"])
        self.assertTrue(all(c["ok"] for c in audit["checks"]))
        names = {c["name"] for c in audit["checks"]}
        for n in ("stage_count_6", "stage_lexicon_sum_15753", "capability_map_6x7", "entry_routes_4",
                  "placement_28", "placement_bands_4_each", "review_policy", "audio_manifest_600",
                  "offline_clean", "no_forbidden_claims", "app_feature_markers", "javascript_syntax_node_check"):
            self.assertIn(n, names)
        self.assertTrue((ROOT / "dist" / "cijie-learning-loop-guide-v1.83.md").exists())
        self.assertTrue((ROOT / "dist" / "cijie-teacher-class-sample-v1.83.md").exists())
        self.assertTrue((ROOT / "scripts" / "build_learning_loop_v183.py").exists())
        self.assertTrue((ROOT / "scripts" / "audit_learning_loop_v183.py").exists())
        self.assertTrue((ROOT / "scripts" / "semantic_qa_v183.py").exists())
        self.assertTrue((ROOT / "scripts" / "rebuild_v183.py").exists())

    def test_semantic_and_workbench_audio_reports(self):
        sem = _json("reports/v1.18/semantic_precheck_v183.json")
        self.assertEqual((sem["version"], sem["cards"], sem["flagged_cards"], sem["synthetic"], sem["human_review"]),
                         ("1.83.0", 300, 0, True, False))
        cal = _json("reports/v1.18/semantic_calibration_v183.json")
        self.assertEqual((cal["version"], cal["sample_size"], cal["total_probes"], cal["rule_detectable_recall"],
                          cal["clean_false_positive_rate"], cal["semantic_swap_copy_detection_rate"],
                          cal["novel_semantic_mismatch_rule_detection"]),
                         ("1.83.0", 60, 420, 1.0, 0.0, 1.0, 0.0))
        self.assertTrue(cal["synthetic"] and not cal["human_review"] and not cal["real_student_data"])
        wb = _json("reports/v1.18/review_workbench_v183.json")
        self.assertEqual((wb["version"], wb["kind"], wb["rows"], wb["reviewed"], wb["status"], wb["ai_precheck_status"]),
                         ("1.83.0", "review_workbench_v183", 375, 0, "pending_human_review", "suggested_only_not_human_review"))
        self.assertEqual(wb["csv_path"], "reports/v1.18/review_workbench_v183.csv")
        with (ROOT / wb["csv_path"]).open(encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh))
        self.assertEqual(len(rows), 375)
        self.assertTrue(all(r["status"] == "pending_human_review" for r in rows))
        self.assertTrue(all(r["ai_precheck_status"] == "suggested_only_not_human_review" for r in rows))
        self.assertTrue(all(r["review_decision"] == "" and r["reviewer_role"] == "" and r["reviewed_at"] == "" for r in rows))
        am = _json("reports/v1.18/audio_manifest_v183.json")
        self.assertEqual((am["version"], am["rows"], am["word_rows"], am["sentence_rows"], am["bundled_audio_files"]),
                         ("1.83.0", 600, 300, 300, 0))
        self.assertEqual(len(am["items"]), 600)
        self.assertTrue(all(x["status"] == "pending_own_recording_or_buyout_license" and not x["bundled"] for x in am["items"]))
        with (ROOT / "reports/v1.18/audio_manifest_v183.csv").open(encoding="utf-8-sig", newline="") as fh:
            audio_rows = list(csv.DictReader(fh))
        self.assertEqual(len(audio_rows), 600)
        self.assertEqual(len({r["asset_id"] for r in audio_rows}), 600)
        media = [p for p in (ROOT / "dist").rglob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg", ".opus", ".aac")]
        self.assertEqual(media, [])
        tea = _json("reports/v1.18/teacher_class_report_sample_v183.json")
        self.assertEqual((tea["version"], tea["student_count"], tea["synthetic"], tea["human_review"], tea["real_student_data"]),
                         ("1.83.0", 2, True, False, False))
        self.assertEqual(tea["students"][0]["student_id"], "SYN-S01")
        self.assertIn("不是真实学生数据", tea["sample_note"])
        self.assertTrue(tea["not_standardized_assessment"])

    def test_health_docs_guards_and_dist_data(self):
        h = _json("reports/v1.18/project_health_v183.json")
        self.assertEqual((h["version"], h["package_version"]), ("1.83.0", "1.83.0"))
        self.assertEqual((h["algorithm"]["cgf"], h["algorithm"]["framework"]), ("CGF-1.4", "CiJie-2.2"))  # 历史 v183 报告原值
        self.assertEqual(h["learning_loop_v183"]["stage_count"], 6)
        self.assertEqual(h["learning_loop_v183"]["lexicon_words_total"], 15753)
        self.assertEqual(h["learning_loop_v183"]["entry_routes"], 4)
        self.assertEqual(h["learning_loop_v183"]["placement_items"], 28)
        self.assertEqual(h["learning_loop_v183"]["review_intervals"], [1, 3, 7, 14])
        self.assertTrue(h["learning_loop_v183"]["app_exists"])
        self.assertTrue(h["learning_loop_v183"]["app_audit"]["passed"])
        self.assertEqual(h["learning_loop_v183"]["app_audit"]["checks"], 20)
        self.assertEqual((h["semantic_precheck"]["cards"], h["semantic_precheck"]["flagged_cards"]), (300, 0))
        self.assertEqual((h["semantic_calibration"]["total_probes"], h["semantic_calibration"]["rule_detectable_recall"],
                          h["semantic_calibration"]["novel_semantic_mismatch_rule_detection"]), (420, 1.0, 0.0))
        self.assertEqual((h["review_workbench"]["rows"], h["review_workbench"]["reviewed"]), (375, 0))
        self.assertEqual((h["audio_manifest"]["rows"], h["audio_manifest"]["bundled_audio_files"]), (600, 0))
        self.assertEqual(h["audio_manifest"]["audio_files_in_dist"], 0)
        self.assertEqual(h["real_pilot"], {"status": "awaiting_human_data", "rows": 0, "template_path": "reports/v1.18/pilot_data_template_v182.csv"})
        self.assertEqual(h["known_gaps"]["real_student_data"], 0)
        self.assertEqual(h["known_gaps"]["real_teacher_ratings"], 0)
        self.assertEqual(h["known_gaps"]["review_queue_rows_pending"], 375)
        self.assertEqual(h["known_gaps"]["reviewed"], 0)
        self.assertEqual(h["known_gaps"]["original_audio_files"], 0)
        self.assertFalse(h["known_gaps"]["legal_registration_done"])
        self.assertFalse(h["evidence_profile"]["human_reviewed"])
        self.assertFalse(h["evidence_profile"]["calibrated"])
        self.assertFalse(h["evidence_profile"]["calibration_gate_eligible"])
        self.assertTrue(h["evidence_profile"]["real_student_data"] is False)
        for rel in ("docs/UPGRADE_NOTES_v1.83.md", "docs/LEARNING_LOOP_v1.83.md", "docs/SEMANTIC_QA_v1.83.md",
                    "docs/REVIEW_WORKBENCH_v1.83.md", "docs/AUDIO_MANIFEST_v1.83.md",
                    "docs/TEACHER_CLASS_REPORT_v1.83.md", "docs/PROJECT_HEALTH_v1.83.md",
                    "dist/cijie-learning-loop-guide-v1.83.md"):
            self.assertTrue((ROOT / rel).exists(), rel)
        dc = _json("reports/v1.18/doc_consistency_v183.json")
        self.assertTrue(dc["ok"] and dc["issues"] == [])
        self.assertEqual(len(dc["checks"]), 45)
        from scripts.doc_consistency_v183 import check as check183
        from scripts.doc_consistency_v182 import check as check182
        from scripts.doc_consistency_v181 import check as check181
        out = check183()
        self.assertTrue(out["ok"], out["issues"])
        self.assertEqual(check182(), out)
        self.assertEqual(check181(), out)
        hg = _json("reports/v1.18/history_guard_v183.json")
        self.assertTrue(hg["ok"])
        self.assertEqual(len(hg["checks"]), 29)
        self.assertTrue((ROOT / "scripts" / "rebuild_v183.py").exists())
        dist = ROOT / "dist_data" / "cijie-2.3.0"
        m = _json("dist_data/cijie-1.83.0/manifest.json")
        self.assertEqual((m["lexicon_version"], m["algorithm_version"]), ("1.83.0", "CGF-1.4"))
        self.assertEqual((m["counts"]["lexicon"], m["counts"]["core_content"], m["counts"]["usage_notes"], m["counts"]["senses_phrases"]),
                         (15753, 15753, 3145, 4535))
        self.assertEqual(m["evidence_profile"]["evidence_level"], "synthetic_ai_assisted")
        self.assertFalse(m["evidence_profile"]["human_reviewed"])
        self.assertFalse(m["evidence_profile"]["calibrated"])
        spm = _json("dist_data/cijie-1.83.0/stage_packs/manifest.json")
        self.assertEqual((spm["version"], spm["totals"]["presets"], spm["totals"]["rows"], spm["totals"]["with_sense"],
                          spm["totals"]["with_phrase"], spm["totals"]["with_usage"]),
                         ("1.83.0", 11, 31100, 11082, 12794, 23128))
        self.assertFalse(spm["evidence_profile"]["calibrated"])
        nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(nr, (ROOT / "src/cijie/NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        self.assertEqual(nr, (dist / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        nt = nr.decode("utf-8")
        for tok in ("当前发行版：v2.3.0", "dist_data/cijie-2.3.0", "学习端 v1.83 产物", "420 探针",
                    "共 375 行", "600 行", "synthetic=true / human_review=false", "真实学生数据 0"):
            self.assertIn(tok, nt)

    def test_app_html_offline_and_boundaries(self):
        html = (ROOT / "dist" / "cijie-learning-loop-v1.83.html").read_text(encoding="utf-8")
        self.assertNotIn("__CIJIE_DATA__", html)
        self.assertNotIn("__VERSION__", html)
        for bad in ("<script src=", '<link rel="stylesheet"', "@import url(", 'src="http', 'href="http'):
            self.assertNotIn(bad, html)
        for claim in ("经真实学生验证", "保证提分", "官方课标同步", "配套教材", "同步教材", "真人教师审校通过"):
            self.assertNotIn(claim, html)
        for marker in ("词阶 CiJie · 学习闭环", "v1.83.0", "28 题诊断定级", "今日学习计划", "家长摘要",
                       "教师离线班级报告", "听音选词", "听句选义", "听写", "speechSynthesis", "localStorage",
                       "cijie_learning_loop_v183_state", "synthetic=true / human_review=false", "0 个随包音频",
                       "不是官方课标", "不是标准化测评", "待真人教师复核", "不排名"):
            self.assertIn(marker, html, marker)
        # 教师报告与家长摘要不得包含排名/分数预测式措辞
        for forbidden in ("班级排名", "保证提分", "提分保证"):
            self.assertNotIn(forbidden, html)


if __name__ == "__main__":
    unittest.main()