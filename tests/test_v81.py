"""v1.81.0 回归测试：6 周旗舰课程、多档案备份、听写状态、周输出任务、家长/教师/结营报告、内容返修与发布契约。"""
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


def _tsv(rel: str) -> list[dict]:
    with (ROOT / rel).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def _fresh_state(**overrides) -> dict:
    st = {
        "schema": "cijie-learning-app-state-1.3",
        "diagnostic": {"score": 8, "total": 12, "level": "G2", "answers": []},
        "history": [],
        "cards": {},
        "passedDays": {},
        "reading": {},
        "sessions": 0,
        "dictation": {"attempts": 0, "correct": 0, "lastDate": None},
    }
    st.update(overrides)
    return st


class TestV181Engine(unittest.TestCase):
    def test_version_metadata_and_exports(self):
        self.assertEqual(cijie.__version__, "1.89.0")
        self.assertEqual((cijie.__algorithm_version__, cijie.__framework_version__), ("CGF-1.4", "CiJie-2.2"))
        for rel, needle in (("pyproject.toml", 'version = "1.89.0"'), ("CITATION.cff", "version: 1.89.0"),
                            (".zenodo.json", '"version": "1.89.0"')):
            self.assertIn(needle, (ROOT / rel).read_text(encoding="utf-8"), rel)
        self.assertTrue((ROOT / "src" / "cijie" / "templates" / "learning_loop_v181.html").exists())
        for name in ("APP_STATE_SCHEMA_V181", "BACKUP_SCHEMA", "REPORT_SCHEMA", "PARENT_REPORT_SCHEMA",
                     "TEACHER_REPORT_SCHEMA", "GRADUATION_REPORT_SCHEMA", "COURSE_KIT_SCHEMA", "LEGACY_APP_SCHEMAS",
                     "WEEK_OUTPUT_TASKS", "weekly_output_tasks", "week_output_task", "summarize_state", "summarize_week",
                     "current_week", "mastery_of_card", "build_parent_report", "build_teacher_report",
                     "build_graduation_report", "build_learning_report", "render_parent_report_markdown",
                     "render_teacher_report_markdown", "render_graduation_report_markdown", "render_learning_report_markdown",
                     "build_backup_envelope", "validate_backup_envelope", "build_launch_pack_v181", "pack_stats_v181"):
            self.assertTrue(hasattr(cijie, name), name)
        self.assertEqual(cijie.APP_STATE_SCHEMA_V181, "cijie-learning-app-state-1.3")
        self.assertEqual(cijie.BACKUP_SCHEMA, "cijie-learning-app-backup-1.0")
        self.assertEqual(cijie.REPORT_SCHEMA, "cijie-learning-report-1.0")
        self.assertEqual(cijie.COURSE_KIT_SCHEMA, "cijie-course-kit-1.0")
        self.assertEqual(cijie.LEGACY_APP_SCHEMAS, ["cijie-learning-app-state-1.2", "cijie-learning-app-state-1.1", "cijie-learning-app-state-1.0"])
        # 旧顶层语义保留
        self.assertEqual(cijie.APP_STATE_SCHEMA, "cijie-learning-app-state-1.1")
        self.assertEqual(cijie.APP_STATE_SCHEMA_V180, "cijie-learning-app-state-1.2")

    def test_weekly_output_tasks_contract(self):
        tasks = cijie.weekly_output_tasks()
        self.assertEqual(len(tasks), 6)
        need = {"week", "theme", "title", "output_type", "min_words_used", "estimated_minutes", "prompt",
                "sentence_starters", "checklist", "parent_prompt", "teacher_note"}
        for i, t in enumerate(tasks, 1):
            self.assertTrue(need <= set(t.keys()))
            self.assertEqual(t["week"], i)
            self.assertTrue(t["title"] and t["prompt"])
            self.assertGreaterEqual(len(t["sentence_starters"]), 3)
            self.assertGreaterEqual(len(t["checklist"]), 3)
            self.assertEqual(cijie.week_output_task(i)["title"], t["title"])
        self.assertEqual(cijie.week_output_task(6)["week"], 6)
        self.assertEqual(cijie.week_output_task(1)["week"], 1)
        self.assertEqual(tasks[0]["theme"], "起步与日常")
        self.assertEqual(tasks[5]["theme"], "综合复习与展示")

    def test_pack_300_v181_contract_and_task_attachment(self):
        p = cijie.build_launch_pack_v181()
        self.assertEqual(p["version"], "1.89.0")
        self.assertEqual(p["schema"], "cijie-launch-pack-1.0")
        self.assertEqual(p["app_schema"], "cijie-learning-app-state-1.3")
        self.assertEqual(p["legacy_app_schemas"], ["cijie-learning-app-state-1.2", "cijie-learning-app-state-1.1", "cijie-learning-app-state-1.0"])
        self.assertEqual(p["report_schema"], "cijie-learning-report-1.0")
        self.assertEqual(p["backup_schema"], "cijie-learning-app-backup-1.0")
        self.assertEqual(len(p["weekly_output_tasks"]), 6)
        self.assertEqual(len(p["cards"]), 300)
        self.assertEqual(len({c["w"] for c in p["cards"]}), 300)
        st = cijie.pack_stats_v181(p)
        self.assertEqual(st["version"], "1.89.0")
        self.assertEqual(st["by_pos"], {"noun": 140, "verb": 90, "adj": 70})
        self.assertEqual(st["by_band"], {"G1": 115, "G2": 80, "G3": 101, "G4": 4})
        self.assertEqual((st["depth_both_complete"], st["with_production_spell"], st["with_production_zh"]), (300, 300, 300))
        self.assertEqual((st["supplemented_cards"], st["supplement"]["total"], st["supplement"]["sense_entries"], st["supplement"]["phrase_entries"]), (58, 58, 28, 30))
        self.assertEqual(st["weekly_output_tasks"], 6)
        self.assertTrue(p["synthetic"] and not p["human_review"] and not p["calibrated"] and not p["real_student_data"])
        self.assertEqual(len(cijie.build_launch_pack_v181(limit=3)["cards"]), 3)

    def test_pack_no_cross_word_duplicate_examples_or_translations(self):
        p = cijie.build_launch_pack_v181()
        ex_seen, zh_seen, dup_ex, dup_zh = {}, {}, [], []
        for c in p["cards"]:
            items = [(c["ex"], c["ex_zh"], "core")]
            for s in c.get("senses") or []:
                if s.get("ex"):
                    items.append((s["ex"], s.get("ex_zh", ""), "sense"))
            for ph in c.get("phrases") or []:
                if ph.get("ex"):
                    items.append((ph["ex"], ph.get("ex_zh", ""), "phrase"))
            for u in c.get("usage") or []:
                if u.get("ex"):
                    items.append((u["ex"], u.get("ex_zh", ""), "usage"))
            for ex, zh, layer in items:
                exn = " ".join(ex.lower().split())
                zhn = "".join(zh.split())
                if exn in ex_seen and ex_seen[exn][0] != c["w"]:
                    dup_ex.append((ex_seen[exn], (c["w"], layer), ex))
                if zhn in zh_seen and zh_seen[zhn][0] != c["w"]:
                    dup_zh.append((zh_seen[zhn], (c["w"], layer), zh))
                ex_seen.setdefault(exn, (c["w"], layer))
                zh_seen.setdefault(zhn, (c["w"], layer))
        self.assertEqual(dup_ex, [])
        self.assertEqual(dup_zh, [])
        self.assertEqual(len(ex_seen), 1670)
        kind = next(c for c in p["cards"] if c["w"] == "kind")
        sort = next(c for c in p["cards"] if c["w"] == "sort")
        self.assertIn("What kind of story do you like to read?", [x["ex"] for x in kind["senses"]])
        self.assertNotEqual(kind["senses"][1]["ex"], sort["ex"])
        self.assertNotEqual(kind["senses"][1]["ex_zh"], sort["ex_zh"])

    def test_state_summary_week_and_mastery(self):
        self.assertEqual(cijie.mastery_of_card(None), 0)
        self.assertEqual(cijie.mastery_of_card({"attempts": 3, "stage": 4}), 4)
        self.assertEqual(cijie.mastery_of_card({"attempts": 1, "stage": 2}), 2)
        self.assertEqual(cijie.mastery_of_card({"attempts": 0, "stage": 4}), 0)
        self.assertEqual(cijie.mastery_of_card({"attempts": 2, "stage": 99}), 4)
        state = _fresh_state()
        s0 = cijie.summarize_state(state)
        self.assertEqual(s0["days_completed"], 0)
        self.assertEqual(s0["total_answers"], 0)
        self.assertEqual(cijie.current_week(state), 1)
        state["passedDays"] = {"1": True, "2": True}
        state["cards"] = {"man": {"attempts": 4, "stage": 4, "correct": 4},
                          "home": {"attempts": 2, "stage": 2, "correct": 1}}
        state["history"] = [
            {"date": "2026-12-01", "day": 1, "type": "production", "kind": "spell", "word": "man", "correct": 1, "mode": "dictation"},
            {"date": "2026-12-02", "day": 2, "type": "production", "kind": "spell", "word": "home", "correct": 0, "mode": "dictation", "error_type": "vowel_confusion"},
        ]
        s1 = cijie.summarize_state(state)
        self.assertEqual(s1["days_completed"], 2)
        self.assertEqual(s1["total_answers"], 2)
        self.assertEqual(s1["touched"], 2)
        self.assertEqual(s1["mastered"], 1)
        self.assertEqual(s1["dictation_total"], 2)
        self.assertEqual(s1["dictation_correct"], 1)
        self.assertEqual(s1["dictation_accuracy_pct"], 50.0)
        self.assertEqual(s1["weak_words"][0]["word"], "home")
        wk = cijie.summarize_week(state, 1)
        self.assertEqual(wk["week"], 1)
        self.assertEqual(wk["theme"], "起步与日常")
        self.assertEqual(wk["days_completed"], 2)
        self.assertEqual(wk["output_task"]["title"], "我的一天 · 五句卡")
        self.assertEqual(wk["task_status"], "in_progress")
        self.assertEqual(cijie.current_week(_fresh_state(passedDays={str(i): True for i in range(1, 9)})), 2)
        self.assertEqual(cijie.current_week(_fresh_state(passedDays={str(i): True for i in range(1, 43)})), 6)

    def test_reports_and_markdown_boundaries(self):
        state = _fresh_state(passedDays={"1": True, "2": True})
        state["cards"] = {"man": {"attempts": 2, "stage": 2, "correct": 1},
                          "home": {"attempts": 2, "stage": 2, "correct": 1},
                          "book": {"attempts": 1, "stage": 1, "correct": 0}}
        state["history"] = [
            {"date": "2026-12-01", "day": 1, "type": "production", "kind": "spell", "word": "man", "correct": 1, "mode": "dictation"},
            {"date": "2026-12-02", "day": 2, "type": "production", "kind": "spell", "word": "home", "correct": 0, "mode": "dictation", "error_type": "vowel_confusion"},
        ]
        parent = cijie.build_parent_report(state, student_name="小明")
        teacher = cijie.build_teacher_report(state, student_name="小明")
        grad = cijie.build_graduation_report(state, student_name="小明")
        combo = cijie.build_learning_report(state, student_name="小明")
        self.assertEqual(parent["schema"], "cijie-parent-report-1.0")
        self.assertEqual(teacher["schema"], "cijie-teacher-report-1.0")
        self.assertEqual(grad["schema"], "cijie-graduation-report-1.0")
        self.assertEqual(combo["schema"], "cijie-learning-report-1.0")
        self.assertEqual(combo["version"], "1.89.0")
        self.assertEqual(len(combo["week_output_tasks"]), 6)
        for r in (parent, teacher, grad, combo):
            self.assertEqual(r["student_name"], "小明")
            self.assertTrue(r["synthetic"] and not r["human_review"] and not r["real_student_data"])
            self.assertNotIn("排名第", json.dumps(r, ensure_ascii=False))
        self.assertTrue(parent["not_standardized_assessment"])
        self.assertTrue(teacher["not_standardized_assessment"])
        self.assertTrue(grad["not_standardized_assessment"])
        self.assertTrue(any("拼写" in x or "巩固" in x for x in teacher["recommended_focus"]), teacher["recommended_focus"])
        self.assertEqual(teacher["error_distribution"][0]["error_type"], "vowel_confusion")
        self.assertEqual(teacher["weak_words"][0]["word"], "home")
        self.assertFalse(grad["completed"])
        self.assertIn("2/42", grad["headline"])
        md_parent = cijie.render_parent_report_markdown(parent)
        md_teacher = cijie.render_teacher_report_markdown(teacher)
        md_grad = cijie.render_graduation_report_markdown(grad)
        md_combo = cijie.render_learning_report_markdown(combo)
        self.assertIn("家长一页纸", md_parent)
        self.assertIn("教师观察摘要", md_teacher)
        self.assertIn("6 周结营报告", md_grad)
        for md in (md_parent, md_teacher, md_grad, md_combo):
            self.assertGreater(len(md), 100)
            self.assertIn("小明", md)
            self.assertIn("synthetic=true", md)
            self.assertIn("不是标准化测评", md)
        for key in ("家长一页纸", "教师观察摘要", "6 周结营报告"):
            self.assertIn(key, md_combo)

    def test_reports_empty_state_and_graduation_complete(self):
        g0 = cijie.build_graduation_report(None)
        self.assertEqual(g0["headline"], "尚未开始 6 周计划")
        self.assertFalse(g0["completed"])
        state = _fresh_state(passedDays={str(i): True for i in range(1, 43)},
                             history=[{"date": f"2026-12-{(i % 28) + 1:02d}", "day": i} for i in range(1, 43)])
        g1 = cijie.build_graduation_report(state)
        self.assertTrue(g1["completed"])
        self.assertEqual(g1["headline"], "6 周计划已完成")
        p = cijie.build_parent_report(None)
        self.assertTrue(p["boundary"])
        self.assertTrue(p["next_steps"])

    def test_backup_envelope_roundtrip_and_validation(self):
        s1 = _fresh_state()
        s1["cards"] = {"man": {"attempts": 3, "stage": 3, "correct": 2}}
        legacy12 = {"schema": "cijie-learning-app-state-1.2", "cards": {"home": {"attempts": 2, "stage": 2}}, "history": []}
        env = cijie.build_backup_envelope([
            {"id": "p1", "name": "小明", "state": s1, "created": "2026-12-01", "updated": "2026-12-02"},
            {"id": "p2", "name": "小红", "state": legacy12, "created": "2026-12-01", "updated": "2026-12-03"},
            {"id": "p1", "name": "重复应忽略", "state": s1},
        ], "p2", exported_at="2026-12-27T10:00:00")
        self.assertEqual(env["schema"], "cijie-learning-app-backup-1.0")
        self.assertEqual(env["app_version"], "1.89.0")
        self.assertEqual([p["id"] for p in env["profiles"]], ["p1", "p2"])
        self.assertEqual(env["active_id"], "p2")
        self.assertTrue(env["synthetic"] and not env["human_review"] and not env["real_student_data"])
        ok = cijie.validate_backup_envelope(env)
        self.assertIsNotNone(ok)
        self.assertEqual(ok["active_id"], "p2")
        self.assertEqual(len(ok["profiles"]), 2)
        for p in ok["profiles"]:
            self.assertEqual(p["state"]["schema"], "cijie-learning-app-state-1.3")
            for key in ("cards", "passedDays", "history", "dictation", "reading", "sessions"):
                self.assertIn(key, p["state"])
        self.assertEqual(cijie.validate_backup_envelope({"schema": "bad"}), None)
        self.assertEqual(cijie.validate_backup_envelope({"schema": "cijie-learning-app-backup-1.0", "profiles": []}), None)
        bad_state = {"schema": "cijie-learning-app-backup-1.0", "profiles": [{"id": "x", "name": "x", "state": {"schema": "unknown"}}]}
        self.assertEqual(cijie.validate_backup_envelope(bad_state), None)
        dup = {"schema": "cijie-learning-app-backup-1.0", "profiles": [
            {"id": "x", "name": "a", "state": _fresh_state()}, {"id": "x", "name": "b", "state": _fresh_state()}]}
        self.assertEqual(cijie.validate_backup_envelope(dup), None)
        with self.assertRaises(ValueError):
            cijie.build_backup_envelope([], "none")

    def test_content_data_sock_fix_and_lint_reports(self):
        for rel in ("data/cijie_core_content.tsv", "src/cijie/data/cijie_example_zh.tsv"):
            txt = (ROOT / rel).read_text(encoding="utf-8-sig")
            self.assertIn("一只蓝袜子在地板上。", txt)
            self.assertNotIn("一只蓝袜子在 地板上。", txt)
        lint = _json("reports/v1.18/content_lint_v181.json")
        self.assertEqual(lint["version"], "1.81.0")
        self.assertTrue(lint["passed"])
        self.assertEqual((lint["blockers_count"], lint["warnings_count"]), (0, 5))
        self.assertTrue(lint["synthetic"] and not lint["human_review"])
        lpp = lint["launch_pack"]
        self.assertEqual((lpp["cards"], lpp["examples_checked"], lpp["translations_checked"]), (300, 1670, 1670))
        self.assertEqual((lpp["same_word_cross_layer_reuse_groups"], lpp["cross_word_unexpected_duplicates"],
                          lpp["cross_word_same_chinese_translation"], lpp["sensitive_hits"]), (0, 0, 0, 0))
        fl = lint["full_library"]
        self.assertEqual((fl["example_rows"], fl["passage_count"]), (23433, 91))
        self.assertEqual((fl["duplicate_example_groups"], fl["duplicate_zh_groups"], fl["phrases_inflection_unverified"]), (80, 89, 522))
        self.assertEqual(fl["sensitive_scan"]["total"], 126)
        self.assertEqual((fl["sensitive_scan"]["target_term_or_inflection"], fl["sensitive_scan"]["contextual_review"]), (65, 61))
        self.assertEqual(fl["passages_issues"], [])

    def test_evidence_kits_and_app_audit_reports(self):
        ai = _json("reports/v1.18/ai_simulated_teacher_review_v181.json")
        self.assertTrue(ai["synthetic"] and not ai["human_review"] and not ai["real_teacher_data"])
        self.assertEqual((ai["sample_size"], ai["flagged_count"], len(ai["rows"])), (60, 0, 60))
        self.assertEqual(set(ai["dimension_means"].values()), {5.0})
        self.assertTrue(all(r["ai_simulated"] is True and r["human_review"] is False for r in ai["rows"]))
        tr = _json("reports/v1.18/simulated_class_trial_v181.json")
        self.assertTrue(tr["synthetic"] and not tr["human_review"] and not tr["real_student_data"])
        self.assertEqual((tr["simulated_students"], tr["days"], len(tr["rows"])), (12, 42, 12))
        agg = tr["aggregate"]
        self.assertEqual((agg["completed_42_days"], agg["mean_days_completed"], agg["mean_accuracy_pct"]), (10, 39.67, 70.61))
        self.assertEqual((agg["mean_spelling_accuracy_pct"], agg["mean_mastered"], agg["mean_read"]), (68.64, 91.25, 2.75))
        self.assertTrue(agg["report_markdown_all_generated"])
        build = _json("reports/v1.18/learning_loop_build_v181.json")
        audit = _json("reports/v1.18/learning_loop_audit_v181.json")
        smoke = _json("reports/v1.18/smoke_app_logic_v181.json")
        self.assertEqual((build["version"], build["html_bytes"], build["weekly_output_tasks"]), ("1.81.0", 733506, 6))
        app = ROOT / "dist" / "cijie-learning-loop-v1.81.html"
        app_bytes = app.read_bytes()
        self.assertEqual(len(app_bytes), build["html_bytes"])
        self.assertEqual(hashlib.sha256(app_bytes).hexdigest(), build["html_sha256"])
        self.assertTrue(audit["passed"] and audit["issues"] == [] and len(audit["checks"]) == 13)
        self.assertEqual(audit["html_sha256"], build["html_sha256"])
        self.assertTrue(smoke["ok"] and smoke["detail"]["ok"] and smoke["detail"]["profiles"] == 2)
        self.assertEqual(smoke["detail"]["dictation"]["total"], 10)
        txt = app_bytes.decode("utf-8", errors="ignore")
        for bad in ("<script src=", '<link rel="stylesheet"', "@import url(", 'src="http', 'href="http'):
            self.assertNotIn(bad, txt)
        for good in ("cijie-learning-app-state-1.3", "buildDictationQueue", "家长一页纸", "教师观察摘要", "结营报告", "cijie-learning-app-backup-1.0"):
            self.assertIn(good, txt)
        audio = [p.name for p in (ROOT / "dist").rglob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg", ".opus", ".aac")]
        self.assertEqual(audio, [])

    def test_health_docs_and_guards(self):
        h = _json("reports/v1.18/project_health_v181.json")
        self.assertEqual((h["version"], h["package_version"]), ("1.81.0", "1.81.0"))
        self.assertEqual((h["frozen_counts"]["lexicon"], h["frozen_counts"]["usage"], h["frozen_counts"]["senses"], h["frozen_counts"]["phrases"]), (15753, 3145, 1921, 2614))
        ll = h["learning_loop"]
        self.assertEqual(ll["app_bytes"], 733506)
        self.assertEqual(ll["schemas"]["app_state"], "cijie-learning-app-state-1.3")
        self.assertEqual(ll["weekly_output_tasks"], 6)
        self.assertEqual(ll["stats"]["depth_both_complete"], 300)
        self.assertEqual(ll["camp"]["days"], 42)
        self.assertTrue(ll["app_smoke"]["ok"] and ll["app_audit"]["passed"])
        self.assertEqual((h["content_lint"]["blockers"], h["content_lint"]["warnings"]), (0, 5))
        ek = h["evidence_kits_v181"]
        self.assertEqual(ek["usability_status"], "awaiting_human_data")
        self.assertEqual(ek["real_student_data"], 0)
        self.assertEqual(ek["ai_simulated_review"]["flagged_count"], 0)
        self.assertEqual(ek["simulated_class_trial"]["aggregate"]["completed_42_days"], 10)
        self.assertEqual(h["audio"]["bundled_audio_files"], 0)
        self.assertEqual(h["audio"]["script_rows"], 300)
        self.assertEqual((h["known_gaps"]["real_student_data"], h["known_gaps"]["real_teacher_ratings"]), (0, 0))
        self.assertEqual((h["known_gaps"]["full_library_duplicate_example_groups"], h["known_gaps"]["full_library_duplicate_zh_groups"], h["known_gaps"]["full_library_sensitive_hits"]), (80, 89, 126))
        self.assertFalse(h["evidence_profile"]["human_reviewed"])
        self.assertFalse(h["evidence_profile"]["calibrated"])
        self.assertFalse(h["evidence_profile"]["calibration_gate_eligible"])
        for rel in ("docs/UPGRADE_NOTES_v1.81.md", "docs/LEARNING_LOOP_v1.81.md", "docs/EVIDENCE_STATUS_v1.81.md",
                    "docs/PROJECT_HEALTH_v1.81.md", "docs/CONTENT_QA_v1.81.md", "docs/AUDIO_PLAN_v1.81.md",
                    "docs/COURSE_MAP_v1.81.md", "docs/AI_SIMULATED_REVIEW_v1.81.md", "docs/SIMULATED_CLASS_TRIAL_v1.81.md"):
            self.assertTrue((ROOT / rel).exists(), rel)
        from scripts.doc_consistency_v181 import check
        out = check()
        self.assertTrue(out["ok"], out["issues"])
        self.assertGreaterEqual(len(out["checks"]), 40)
        from scripts.doc_consistency_v180 import check as check180
        self.assertEqual(check180(), out)
        hg = _json("reports/v1.18/history_guard_v181.json")
        self.assertTrue(hg["ok"])
        self.assertEqual(len(hg["checks"]), 20)
        self.assertTrue((ROOT / "scripts" / "rebuild_v181.py").exists())

    def test_dist_data_and_notice_sync(self):
        dist = ROOT / "dist_data" / "cijie-1.89.0"
        m = _json("dist_data/cijie-1.89.0/manifest.json")
        self.assertEqual(m["lexicon_version"], "1.89.0")
        self.assertEqual(m["algorithm_version"], "CGF-1.4")
        self.assertEqual((m["counts"]["lexicon"], m["counts"]["core_content"], m["counts"]["usage_notes"], m["counts"]["senses_phrases"]), (15753, 15753, 3145, 4535))
        self.assertEqual(m["evidence_profile"]["evidence_level"], "synthetic_ai_assisted")
        self.assertFalse(m["evidence_profile"]["calibrated"])
        st = _json("dist_data/cijie-1.89.0/stage_packs/manifest.json")
        self.assertEqual(st["version"], "1.89.0")
        self.assertEqual((st["totals"]["presets"], st["totals"]["rows"], st["totals"]["with_sense"], st["totals"]["with_phrase"], st["totals"]["with_usage"]), (11, 31100, 11082, 12794, 23128))
        self.assertFalse(st["evidence_profile"]["calibrated"])
        nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(nr, (ROOT / "src/cijie/NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        self.assertEqual(nr, (dist / "NOTICE").read_bytes().replace(b"\r\n", b"\n"))
        nt = nr.decode("utf-8")
        for tok in ("当前发行版：v1.89.0", "dist_data/cijie-1.89.0", "学习端 v1.83 产物", "0 个随包音频",
                    "synthetic=true / human_review=false", "学习端 v1.82 产物新增全学段"):
            self.assertIn(tok, nt)
        self.assertTrue((dist / "manifest.json").exists())
        self.assertTrue((dist / "stage_packs" / "manifest.json").exists())


if __name__ == "__main__":
    unittest.main()
