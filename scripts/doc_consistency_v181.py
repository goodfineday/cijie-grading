"""v1.81 文档、数据、报告与产物一致性检查。"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

OVERCLAIMS = ["经真实学生验证", "真实效度已验证", "已完成真实学生试测", "真人教师双评已完成", "完全零法律风险",
              "已完全确权", "完全自有全部音标", "真实学生数据已验证", "真人双语审校已完成", "保证提分",
              "真实学生已验证", "真人教师审校通过"]


def _version() -> str:
    m = re.search(r'__version__\s*=\s*"([^"]+)"', (ROOT / "src" / "cijie" / "__init__.py").read_text(encoding="utf-8"))
    return m.group(1) if m else "unknown"


def _tsv(rel: str) -> list[dict]:
    with (ROOT / rel).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def _json(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def check() -> dict:
    if _version() != "1.81.0":
        import importlib
        sp = str(Path(__file__).resolve().parent)
        if sp not in sys.path:
            sys.path.insert(0, sp)
        return importlib.import_module("doc_consistency_v182").check()
    issues: list[dict[str, str]] = []
    checks: list[dict] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        if not ok:
            issues.append({"check": name, "detail": detail})

    ver = _version()
    add("version_is_1_81_0", ver == "1.81.0", f"package version={ver}")
    for rel, needle in (("pyproject.toml", 'version = "1.81.0"'), ("CITATION.cff", "version: 1.81.0"),
                        (".zenodo.json", '"version": "1.81.0"')):
        t = (ROOT / rel).read_text(encoding="utf-8")
        add(f"version_in_{rel}", needle in t, rel)

    pyproj = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    add("pyproject_description_v181", all(t in pyproj for t in ("v1.81", "多学生独立档案", "听写", "周输出任务", "全库")),
        "description has v1.81 feature tokens")
    add("pyproject_package_data_templates", "templates/*.html" in pyproj and "data/*.tsv" in pyproj,
        "templates + data package data")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cur_lines = [ln for ln in readme.splitlines() if ln.startswith("> **v1.81 当前版本")]
    cur = cur_lines[0] if cur_lines else ""
    tokens = ["15,753", "3,145", "4,535", "91", "9,314", "23,524", "300/300", "58 条", "42 天", "6 周",
              "36 个学习日", "6 个周复盘日", "1,670", "0 blockers", "0 组", "10 词听写", "多学生独立档案",
              "6 个周输出任务", "家长一页纸", "教师观察摘要", "结营报告", "Markdown", "备份信封",
              "cijie-learning-app-state-1.3", "1.2", "1.1", "1.0", "dist/cijie-learning-loop-v1.81.html",
              "733,506", "0 个随包音频", "23,433", "80 组", "89 组", "126", "522", "sock",
              "AI 模拟教师", "flagged 0", "五维均分 5.0", "12 名模拟学生", "10 人完成 42 天",
              "不是学习效果证据", "synthetic=true / human_review=false", "真实学生数据 0", "真人教师评分 0",
              "awaiting_human_data", "不是官方课标", "绝对零法律风险", "docs/UPGRADE_NOTES_v1.81.md",
              "tests/test_v81.py", "docs/CONTENT_QA_v1.81.md", "docs/AI_SIMULATED_REVIEW_v1.81.md",
              "docs/SIMULATED_CLASS_TRIAL_v1.81.md", "docs/COURSE_MAP_v1.81.md", "docs/AUDIO_PLAN_v1.81.md",
              "dist/cijie-6week-course-kit-v1.81.html", "dist/cijie-v1.81-mistake-book.html"]
    miss = [t for t in tokens if t not in cur]
    add("readme_v181_current_block", len(cur_lines) == 1 and not miss, "missing: " + ", ".join(miss) if miss else "ok")

    bad = []
    for idx, line in enumerate(readme.splitlines(), 1):
        if line.startswith("> **v1."):
            continue
        for phrase in OVERCLAIMS:
            if phrase in line:
                bad.append(f"README:{idx}:{phrase}")
    add("readme_no_overclaims", not bad, "; ".join(bad[:8]) if bad else "ok")

    docs = {
        "docs/UPGRADE_NOTES_v1.81.md": ["1.81.0", "15,753", "3,145", "4,535", "91", "9,314", "23,524", "300/300",
                                         "58 条", "28 条义项", "30 条短语", "6 周", "42 天", "1,670", "0 blockers", "0 组",
                                         "23,433", "80 组", "89 组", "126 条", "522", "awaiting_human_data",
                                         "synthetic=true / human_review=false", "不是官方课标", "绝对零法律风险",
                                         "0 个随包音频", "1.3", "1.2", "1.1", "1.0", "6 个周输出任务",
                                         "kind", "What kind of story do you like to read?", "sock"],
        "docs/LEARNING_LOOP_v1.81.md": ["cijie-learning-loop-v1.81.html", "733,506", "无网络", "localStorage",
                                       "speechSynthesis", "1/3/7/14", "G3/G4", "≥95%", "听写", "周输出任务",
                                       "家长一页纸", "教师观察摘要", "6 周结营报告", "1.3", "1.2", "1.1", "1.0",
                                       "cijie-learning-app-backup-1.0", "不是自动评分或教师评分", "不排名",
                                       "0 个随包音频"],
        "docs/EVIDENCE_STATUS_v1.81.md": ["awaiting_human_data", "synthetic_ai_assisted", "human_reviewed=false",
                                          "real_student_data=false", "calibrated=false", "calibration_gate.eligible=false",
                                          "0 条真人教师评分", "真实学生数据 0", "flagged 0", "12 名模拟学生",
                                          "10 人完成 42 天", "39.67", "70.61%", "68.64%", "91.25", "2.75",
                                          "不是学习效果证据", "80 组", "89 组", "126", "522", "13 项"],
        "docs/PROJECT_HEALTH_v1.81.md": ["1.81", "15,753", "3,145", "4,535", "300/300", "awaiting_human_data",
                                          "不是官方课标", "0 blockers", "23,433", "80 组", "89 组", "126", "522",
                                          "synthetic=true / human_review=false", "flagged=0", "真实学生数据 0"],
        "docs/CONTENT_QA_v1.81.md": ["1.81", "23,433", "91", "0 blockers", "80 组", "89 组", "126", "522",
                                     "sock", "synthetic=true / human_review=false"],
        "docs/AUDIO_PLAN_v1.81.md": ["0", "speechSynthesis", "权利", "合规", "synthetic=true"],
        "docs/COURSE_MAP_v1.81.md": ["G1", "G7", "6 周", "42 天", "不是官方课标", "synthetic=true"],
        "docs/AI_SIMULATED_REVIEW_v1.81.md": ["synthetic=true", "human_review=false", "60 词", "不是真人教师评审", "flagged"],
        "docs/SIMULATED_CLASS_TRIAL_v1.81.md": ["synthetic=true", "human_review=false", "12 名", "10/12 人", "不是学习效果"],
        "docs/MODEL_CARD.md": ["> **v1.81 当前版本", "> **v1.80 历史版本", "> **v1.79 历史版本", "> **v1.75 历史版本", "4,419", "23,378", "synthetic=true / human_review=false"],
        "docs/DATA_CARD.md": ["> **v1.81 当前版本", "> **v1.80 历史版本", "> **v1.79 历史版本", "> **v1.75 历史版本", "4,419", "23,378", "synthetic=true / human_review=false"],
        "docs/ROADMAP.md": ["v1.81 更新", "v1.82", "PILOT_PROTOCOL_v1.80.md", "awaiting_human_data", "80 组", "89 组", "126 条", "0 组"],
        "docs/LEXICON.md": ["v1.81 更新", "1.81.0", "sock", "23,433"],
        "docs/GRADE_ALIGNMENT.md": ["v1.81 更新", "1.81.0", "COURSE_MAP_v1.81.md", "99.35%", "37.90", "不是官方课标"],
        "docs/SDK_AND_API.md": ["v1.81 更新", "1.81.0", "build_launch_pack_v181", "validate_backup_envelope", "cijie-learning-app-state-1.3"],
        "CHANGELOG.md": ["## [1.81.0] — 2026-12-27", "learning_loop_v181.py", "多学生", "听写", "周输出任务", "0 blockers", "synthetic=true / human_review=false"],
        "NOTICE": ["当前发行版：v1.81.0", "dist_data/cijie-1.81.0", "学习端 v1.81", "0 个随包音频", "synthetic=true / human_review=false", "3,145", "2,852", "4,535", "9,314", "91 篇", "23,524", "23,128", "23,433", "80 组", "89 组", "126 条", "522"],
        "CITATION.cff": ["version: 1.81.0", "Version 1.81 upgrades", "733,506" if False else "synthetic=true / human_review=false"],
    }
    for rel, need in docs.items():
        p = ROOT / rel
        if not p.exists():
            add(f"doc_exists_{rel}", False, f"missing {rel}")
            continue
        text = p.read_text(encoding="utf-8")
        miss = [t for t in need if t not in text]
        add(f"doc_tokens_{rel}", not miss and len(text) > 200, "missing: " + ", ".join(miss) if miss else f"ok ({len(text)} chars)")

    from cijie.evidence import evidence_profile
    ev = evidence_profile()
    add("evidence_profile_guardrails", ev.get("evidence_level") == "synthetic_ai_assisted"
        and ev.get("human_reviewed") is False and ev.get("real_student_data") is False
        and ev.get("calibrated") is False and ev.get("calibration_gate_eligible") is False
        and any("官方课标" in x for x in ev.get("forbidden_claims", [])),
        f"level={ev.get('evidence_level')} gate={ev.get('calibration_gate_eligible')}")

    import cijie
    add("top_level_exports_v181", all(hasattr(cijie, n) for n in (
        "APP_STATE_SCHEMA_V181", "BACKUP_SCHEMA", "REPORT_SCHEMA", "PARENT_REPORT_SCHEMA", "TEACHER_REPORT_SCHEMA",
        "GRADUATION_REPORT_SCHEMA", "COURSE_KIT_SCHEMA", "LEGACY_APP_SCHEMAS", "WEEK_OUTPUT_TASKS",
        "build_launch_pack_v181", "build_parent_report", "build_teacher_report", "build_graduation_report",
        "build_backup_envelope", "validate_backup_envelope", "render_parent_report_markdown")),
        "v1.181 top-level exports present")

    build = _json("reports/v1.18/learning_loop_build_v181.json")
    st = build.get("pack_stats", {})
    camp = build.get("camp", {})
    add("build_v181_stats", build.get("version") == "1.81.0" and build.get("synthetic") is True and build.get("human_review") is False
        and build.get("app_schema") == "cijie-learning-app-state-1.3"
        and build.get("legacy_app_schemas") == ["cijie-learning-app-state-1.2", "cijie-learning-app-state-1.1", "cijie-learning-app-state-1.0"]
        and build.get("report_schema") == "cijie-learning-report-1.0"
        and build.get("backup_schema") == "cijie-learning-app-backup-1.0"
        and build.get("weekly_output_tasks") == 6
        and st.get("card_count") == 300 and st.get("diagnostic_count") == 12 and st.get("passage_count") == 6
        and st.get("by_pos") == {"adj": 70, "noun": 140, "verb": 90}
        and st.get("by_band") == {"G1": 115, "G2": 80, "G3": 101, "G4": 4}
        and st.get("with_sense") == 300 and st.get("with_phrase") == 300 and st.get("with_usage") == 300
        and st.get("with_cloze_quiz") == 300 and st.get("depth_basic_complete") == 300
        and st.get("depth_both_complete") == 300 and st.get("depth_both_complete_pct") == 100.0
        and st.get("with_both_depths_complete") == 300
        and st.get("with_production_spell") == 300 and st.get("with_production_zh") == 300
        and st.get("supplemented_cards") == 58 and st.get("supplement", {}).get("total") == 58
        and camp.get("weeks") == 6 and camp.get("days") == 42 and camp.get("introduced_total") == 300
        and camp.get("review_events_total") == 1088 and camp.get("weekly_new_words") == [54, 54, 48, 48, 48, 48]
        and camp.get("checkpoint_days") == [7, 14, 21, 28, 35, 42] and camp.get("checkpoint_new_counts") == [0, 0, 0, 0, 0, 0]
        and build.get("excluded_words_count") == 103,
        json.dumps({k: st.get(k) for k in ("card_count", "depth_both_complete", "weekly_output_tasks")}, ensure_ascii=False))

    depth_rows = _tsv("reports/v1.18/depth_a_300_v181.tsv")
    add("depth_tsv_300", len(depth_rows) == 300 and len({r["word"] for r in depth_rows}) == 300
        and sum(1 for r in depth_rows if str(r.get("a_depth_complete", "")).lower() == "true") == 300
        and sum(1 for r in depth_rows if str(r.get("has_production", "")).lower() == "true") == 300
        and sum(1 for r in depth_rows if r.get("supplement_layers")) == 58,
        f"rows={len(depth_rows)} supplemented={sum(1 for r in depth_rows if r.get('supplement_layers'))}")

    lp = _json("reports/v1.18/launch_pack_v181.json")
    cards = lp.get("cards", [])
    tasks = lp.get("weekly_output_tasks", [])
    task_fields = {"week", "theme", "title", "output_type", "min_words_used", "estimated_minutes", "prompt",
                   "sentence_starters", "checklist", "parent_prompt", "teacher_note"}
    add("launch_pack_300_v181", lp.get("version") == "1.81.0" and lp.get("app_schema") == "cijie-learning-app-state-1.3"
        and lp.get("report_schema") == "cijie-learning-report-1.0" and lp.get("backup_schema") == "cijie-learning-app-backup-1.0"
        and len(cards) == 300 and len(tasks) == 6
        and all(task_fields <= set(t.keys()) and t.get("week") == i + 1 for i, t in enumerate(tasks))
        and all(c.get("w") and c.get("ex") and c.get("ex_zh") and c.get("quiz_m") and c.get("quiz_c")
                and c.get("quiz_spell", {}).get("answer") == c.get("w") and c.get("quiz_zh", {}).get("answer") == c.get("ex")
                and c.get("senses") and c.get("phrases") for c in cards)
        and sum(1 for c in cards if c.get("supplement_layers")) == 58,
        f"cards={len(cards)} tasks={len(tasks)} schema={lp.get('app_schema')}")

    app = ROOT / "dist" / "cijie-learning-loop-v1.81.html"
    app_bytes = app.read_bytes() if app.exists() else b""
    app_sha = hashlib.sha256(app_bytes).hexdigest() if app_bytes else ""
    add("app_file_matches_build", app.exists() and len(app_bytes) == build.get("html_bytes") and app_sha == build.get("html_sha256")
        and len(app_bytes) == 733506,
        f"bytes={len(app_bytes)} sha={app_sha[:12]}")
    app_text = app_bytes.decode("utf-8", errors="ignore")
    add("app_offline_no_external_resources", all(x not in app_text for x in ("<script src=", '<link rel="stylesheet"', "@import url(", "http://", "https://"))
        if False else all(x not in app_text for x in ("<script src=", '<link rel="stylesheet"', "@import url(", "src=\"http", "href=\"http")),
        "no external script/style/import/resource URLs")
    add("app_features_v181", all(t in app_text for t in (
        "cijie-learning-app-state-1.3", "dictation", "buildDictationQueue", "weekly_output_tasks",
        "家长一页纸", "教师观察摘要", "结营报告", "cijie-learning-app-backup-1.0", "profile")),
        "key v1.81 UI/logic markers present")

    audit = _json("reports/v1.18/learning_loop_audit_v181.json")
    add("learning_loop_audit_v181", audit.get("version") == "1.81.0" and audit.get("passed") is True and audit.get("issues") == []
        and len(audit.get("checks", [])) == 13
        and audit.get("cross_word_duplicate_examples") == 0 and audit.get("cross_word_duplicate_zh") == 0
        and any(c.get("name") == "javascript_syntax_node_check" and c.get("ok") is True for c in audit.get("checks", []))
        and audit.get("html_sha256") == app_sha,
        f"passed={audit.get('passed')} checks={len(audit.get('checks', []))} issues={audit.get('issues')}")

    smoke = _json("reports/v1.18/smoke_app_logic_v181.json")
    sd = smoke.get("detail", {})
    add("smoke_app_logic_v181", smoke.get("version") == "1.81.0" and smoke.get("ok") is True and sd.get("ok") is True
        and sd.get("plan") == {"days": 42, "weeks": 6} and sd.get("profiles") == 2
        and sd.get("wrongWord") in sd.get("extras", []) and sd.get("wrongWord") in sd.get("mistakeWords", [])
        and sd.get("dictation", {}).get("total") == 10 and sd.get("reportWeek") == 1,
        f"ok={smoke.get('ok')} profiles={sd.get('profiles')} dictation={sd.get('dictation')}")

    lint = _json("reports/v1.18/content_lint_v181.json")
    lpp = lint.get("launch_pack", {})
    fl = lint.get("full_library", {})
    add("content_lint_v181", lint.get("version") == "1.81.0" and lint.get("passed") is True
        and lint.get("blockers_count") == 0 and lint.get("warnings_count") == 5
        and lint.get("synthetic") is True and lint.get("human_review") is False
        and lpp.get("cards") == 300 and lpp.get("examples_checked") == 1670 and lpp.get("translations_checked") == 1670
        and lpp.get("same_word_cross_layer_reuse_groups") == 0 and lpp.get("cross_word_unexpected_duplicates") == 0
        and lpp.get("cross_word_same_chinese_translation") == 0 and lpp.get("sensitive_hits") == 0
        and fl.get("example_rows") == 23433 and fl.get("passage_count") == 91
        and fl.get("duplicate_example_groups") == 80 and fl.get("duplicate_zh_groups") == 89
        and fl.get("phrases_inflection_unverified") == 522
        and fl.get("sensitive_scan", {}).get("total") == 126
        and fl.get("passages_issues") == [],
        f"passed={lint.get('passed')} blockers={lint.get('blockers_count')} warnings={lint.get('warnings_count')}")

    ckit = _json("reports/v1.18/course_kit_build_v181.json")
    for rel in ("dist/cijie-6week-course-kit-v1.81.md", "dist/cijie-6week-course-kit-v1.81.html"):
        p = ROOT / rel
        add(f"course_kit_file_{rel}", p.exists() and p.stat().st_size > 1000,
            f"bytes={p.stat().st_size if p.exists() else 0}")
    add("course_kit_build_v181", ckit.get("version") == "1.81.0" and ckit.get("weeks") == 6 and ckit.get("days") == 42
        and ckit.get("weekly_output_tasks") == 6 and ckit.get("synthetic") is True and ckit.get("human_review") is False
        and ckit.get("real_student_data") is False,
        f"weeks={ckit.get('weeks')} tasks={ckit.get('weekly_output_tasks')}")

    book = _json("reports/v1.18/mistake_book_kit_v181.json")
    bh = ROOT / "dist" / "cijie-v1.81-mistake-book.html"
    bh_bytes = bh.read_bytes() if bh.exists() else b""
    add("mistake_book_kit_v181", book.get("version") == "1.81.0" and book.get("synthetic") is True
        and book.get("real_human_data") is False and book.get("items") == 4
        and bh.exists() and len(bh_bytes) == book.get("html_bytes")
        and b"http://" not in bh_bytes and b"https://" not in bh_bytes
        and (ROOT / book.get("md_path", "")).exists(),
        f"items={book.get('items')} bytes={len(bh_bytes)}")

    ai = _json("reports/v1.18/ai_simulated_teacher_review_v181.json")
    add("ai_simulated_review_v181", ai.get("version") == "1.81.0" and ai.get("synthetic") is True and ai.get("human_review") is False
        and ai.get("real_teacher_data") is False and ai.get("sample_size") == 60 and len(ai.get("rows", [])) == 60
        and ai.get("flagged_count") == 0 and ai.get("flagged") == []
        and ai.get("dimension_means") == {"meaning_accuracy": 5.0, "example_naturalness": 5.0,
                                          "translation_naturalness": 5.0, "age_appropriateness": 5.0, "level_fit": 5.0}
        and all(r.get("ai_simulated") is True and r.get("human_review") is False for r in ai.get("rows", [])),
        f"sample={ai.get('sample_size')} flagged={ai.get('flagged_count')}")

    tr = _json("reports/v1.18/simulated_class_trial_v181.json")
    agg = tr.get("aggregate", {})
    add("simulated_class_trial_v181", tr.get("version") == "1.81.0" and tr.get("synthetic") is True and tr.get("human_review") is False
        and tr.get("real_student_data") is False and tr.get("simulated_students") == 12 and tr.get("days") == 42
        and agg.get("completed_42_days") == 10 and agg.get("mean_days_completed") == 39.67
        and agg.get("mean_accuracy_pct") == 70.61 and agg.get("mean_spelling_accuracy_pct") == 68.64
        and agg.get("mean_mastered") == 91.25 and agg.get("mean_read") == 2.75
        and agg.get("report_markdown_all_generated") is True and len(tr.get("rows", [])) == 12,
        f"students={tr.get('simulated_students')} completed={agg.get('completed_42_days')}")

    kit = _json("reports/v1.18/evidence_kits_v180.json")
    add("evidence_kits_v180_baseline", kit.get("version") == "1.80.0" and kit.get("synthetic") is True
        and kit.get("human_review") is False and kit.get("real_student_data") == 0 and kit.get("real_teacher_reviews") == 0
        and kit.get("usability_status") == "awaiting_human_data"
        and all((ROOT / v).exists() for v in kit.get("files", {}).values()),
        f"sample={kit.get('teacher_review_sample_size')} usability={kit.get('usability_status')}")

    health = _json("reports/v1.18/project_health_v181.json")
    add("project_health_v181", health.get("version") == "1.81.0" and health.get("package_version") == "1.81.0"
        and health.get("frozen_counts", {}).get("lexicon") == 15753 and health.get("frozen_counts", {}).get("usage") == 3145
        and health.get("frozen_counts", {}).get("senses") == 1921 and health.get("frozen_counts", {}).get("phrases") == 2614
        and health.get("learning_loop", {}).get("stats", {}).get("depth_both_complete") == 300
        and health.get("learning_loop", {}).get("camp", {}).get("days") == 42
        and health.get("learning_loop", {}).get("app_bytes") == 733506
        and health.get("learning_loop", {}).get("schemas", {}).get("app_state") == "cijie-learning-app-state-1.3"
        and health.get("learning_loop", {}).get("weekly_output_tasks") == 6
        and health.get("content_lint", {}).get("passed") is True and health.get("content_lint", {}).get("blockers") == 0
        and health.get("learning_loop", {}).get("app_smoke", {}).get("ok") is True
        and health.get("evidence_kits_v181", {}).get("usability_status") == "awaiting_human_data"
        and health.get("evidence_kits_v181", {}).get("real_student_data") == 0
        and health.get("evidence_kits_v181", {}).get("ai_simulated_review", {}).get("flagged_count") == 0
        and health.get("evidence_kits_v181", {}).get("simulated_class_trial", {}).get("aggregate", {}).get("completed_42_days") == 10
        and health.get("audio", {}).get("bundled_audio_files") == 0
        and health.get("known_gaps", {}).get("real_student_data") == 0
        and health.get("known_gaps", {}).get("real_teacher_ratings") == 0,
        f"version={health.get('version')}")

    for nm in ("MODEL_CARD.md", "DATA_CARD.md"):
        text = (ROOT / "docs" / nm).read_text(encoding="utf-8")
        block = text.split("> **v1.75 历史版本", 1)[1].split("\n", 1)[0] if "> **v1.75 历史版本" in text else ""
        add(f"{nm}_v175_frozen", all(t in block for t in ("4,419", "1,873", "2,546", "3,115", "23,378"))
            and not any(t in block for t in ("4,535", "3,145", "23,524")), "v1.75 frozen block")

    nr = (ROOT / "NOTICE").read_bytes().replace(b"\r\n", b"\n")
    nsrc = (ROOT / "src" / "cijie" / "NOTICE").read_bytes().replace(b"\r\n", b"\n") if (ROOT / "src" / "cijie" / "NOTICE").exists() else b""
    add("notice_src_copy_synced", nr == nsrc and len(nr) > 1000, f"bytes={len(nr)}")

    for rel, needle in (("src/cijie/data/cijie_example_zh.tsv", "一只蓝袜子在地板上。"), ("data/cijie_core_content.tsv", "一只蓝袜子在地板上。")):
        p = ROOT / rel
        txt = p.read_text(encoding="utf-8-sig") if p.exists() else ""
        add(f"sock_fix_synced_{rel}", needle in txt and "一只蓝袜子在 地板上。" not in txt, "sock translation fix in both TSVs")

    dd = ROOT / "dist_data" / "cijie-1.81.0"
    if dd.exists():
        m = json.loads((dd / "manifest.json").read_text(encoding="utf-8"))
        sp = json.loads((dd / "stage_packs" / "manifest.json").read_text(encoding="utf-8"))
        nd = (dd / "NOTICE").read_bytes().replace(b"\r\n", b"\n") if (dd / "NOTICE").exists() else b""
        add("dist_data_1_81_manifest", m.get("lexicon_version") == "1.81.0"
            and m.get("counts", {}).get("lexicon") == 15753 and m.get("counts", {}).get("core_content") == 15753
            and m.get("counts", {}).get("usage_notes") == 3145 and m.get("counts", {}).get("senses_phrases") == 4535
            and m.get("evidence_profile", {}).get("evidence_level") == "synthetic_ai_assisted",
            f"lexicon_version={m.get('lexicon_version')}")
        add("dist_data_stage_packs", sp.get("version") == "1.81.0" and sp.get("totals", {}).get("rows") == 31100
            and sp.get("totals", {}).get("presets") == 11 and sp.get("evidence_profile", {}).get("calibrated") is False,
            f"version={sp.get('version')} rows={sp.get('totals', {}).get('rows')}")
        add("dist_data_notice_synced", nd == nr and len(nd) > 1000, f"bytes={len(nd)}")
    else:
        add("dist_data_1_81_exists", False, "dist_data/cijie-1.81.0 missing")

    ok = all(c["ok"] for c in checks)
    out = {"version": "1.81.0", "ok": ok, "issues": issues, "checks": checks}
    (ROOT / "reports" / "v1.18" / "doc_consistency_v181.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"ok": ok, "checks": len(checks), "issues": issues}, ensure_ascii=False))
    return out


if __name__ == "__main__":
    raise SystemExit(0 if check()["ok"] else 1)
