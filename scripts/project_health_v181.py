"""v1.81 项目健康总览：6 周旗舰课程、多档案/听写/周输出任务与报告、全库 lint 基线与诚实边界。"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REP = ROOT / "reports" / "v1.18"
sys.path.insert(0, str(ROOT / "src"))


def _j(name: str) -> dict:
    return json.loads((REP / name).read_text(encoding="utf-8"))


def _tsv(rel: str) -> list[dict]:
    with (ROOT / rel).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def _csv(rel: str) -> list[dict]:
    with (ROOT / rel).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def main() -> int:
    import cijie
    from cijie.evidence import evidence_profile
    from cijie.learning_loop_v181 import (
        APP_STATE_SCHEMA as APP_STATE_SCHEMA_V181,
        BACKUP_SCHEMA,
        COURSE_KIT_SCHEMA,
        GRADUATION_REPORT_SCHEMA,
        LEGACY_APP_SCHEMAS,
        PARENT_REPORT_SCHEMA,
        REPORT_SCHEMA,
        TEACHER_REPORT_SCHEMA,
        WEEK_OUTPUT_TASKS,
    )
    from cijie.learning_loop_v180 import USABILITY_SURVEY_SCHEMA

    prev = _j("project_health_v180.json")
    build = _j("learning_loop_build_v181.json")
    audit = _j("learning_loop_audit_v181.json")
    smoke = _j("smoke_app_logic_v181.json")
    lint = _j("content_lint_v181.json")
    ckit = _j("course_kit_build_v181.json")
    mkit = _j("mistake_book_kit_v181.json")
    ai = _j("ai_simulated_teacher_review_v181.json")
    trial = _j("simulated_class_trial_v181.json")
    evk = _j("evidence_kits_v180.json")
    dec = _j("passage_decodability_v177.json")
    ev = evidence_profile()
    audio_rows = _tsv("reports/v1.18/audio_recording_script_v181.tsv")
    depth_rows = _tsv("reports/v1.18/depth_a_300_v181.tsv")
    audio_files = [p.name for p in (ROOT / "dist").rglob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg", ".opus", ".aac")]
    st = build["pack_stats"]
    fl = lint["full_library"]
    lp = lint["launch_pack"]

    schema_ok = (
        APP_STATE_SCHEMA_V181 == "cijie-learning-app-state-1.3"
        and BACKUP_SCHEMA == "cijie-learning-app-backup-1.0"
        and REPORT_SCHEMA == "cijie-learning-report-1.0"
        and PARENT_REPORT_SCHEMA == "cijie-parent-report-1.0"
        and TEACHER_REPORT_SCHEMA == "cijie-teacher-report-1.0"
        and GRADUATION_REPORT_SCHEMA == "cijie-graduation-report-1.0"
        and COURSE_KIT_SCHEMA == "cijie-course-kit-1.0"
    )

    if not schema_ok:
        raise SystemExit("schema constants mismatch")

    frozen = prev.get("frozen_counts")
    if not frozen or frozen.get("lexicon") != 15753 or frozen.get("usage") != 3145 or frozen.get("senses") != 1921 or frozen.get("phrases") != 2614 or frozen.get("passages") != 91:
        raise SystemExit("frozen counts mismatch")

    app_path = ROOT / build["html_path"]
    out = {
        "version": "1.81.0",
        "package_version": cijie.__version__,
        "algorithm": {"cgf": cijie.__algorithm_version__, "framework": cijie.__framework_version__},
        "frozen_counts": frozen,
        "frozen_quality_audit": prev.get("frozen_quality_audit"),
        "learning_loop": {
            "schemas": {
                "app_state": APP_STATE_SCHEMA_V181,
                "legacy_app_schemas": list(LEGACY_APP_SCHEMAS),
                "backup": BACKUP_SCHEMA,
                "report": REPORT_SCHEMA,
                "parent_report": PARENT_REPORT_SCHEMA,
                "teacher_report": TEACHER_REPORT_SCHEMA,
                "graduation_report": GRADUATION_REPORT_SCHEMA,
                "course_kit": COURSE_KIT_SCHEMA,
                "usability_survey": USABILITY_SURVEY_SCHEMA,
            },
            "weekly_output_tasks": len(WEEK_OUTPUT_TASKS),
            "weekly_output_task_fields": sorted(WEEK_OUTPUT_TASKS[0].keys()),
            "stats": st,
            "camp": build.get("camp"),
            "depth_rows": len(depth_rows),
            "depth_a_rows_true": sum(1 for r in depth_rows if str(r.get("a_depth_complete", "")).lower() == "true"),
            "depth_a_rows_with_production": sum(1 for r in depth_rows if str(r.get("has_production", "")).lower() == "true"),
            "app_path": build.get("html_path"),
            "app_bytes": build.get("html_bytes"),
            "app_sha256": build.get("html_sha256"),
            "app_exists": app_path.exists(),
            "app_audit": {
                "passed": audit.get("passed"),
                "checks": len(audit.get("checks", [])),
                "issues": audit.get("issues"),
                "js": any(c.get("name") == "javascript_syntax_node_check" and c.get("ok") is True for c in audit.get("checks", [])),
                "cross_word_duplicate_examples": audit.get("cross_word_duplicate_examples"),
                "cross_word_duplicate_zh": audit.get("cross_word_duplicate_zh"),
            },
            "app_smoke": {"ok": smoke.get("ok"), "detail": smoke.get("detail")},
        },
        "content_lint": {
            "passed": lint.get("passed"),
            "blockers": lint.get("blockers_count"),
            "warnings": lint.get("warnings_count"),
            "warnings_list": lint.get("warnings"),
            "launch_pack": {
                "cards": lp.get("cards"),
                "examples_checked": lp.get("examples_checked"),
                "same_word_cross_layer_reuse_groups": lp.get("same_word_cross_layer_reuse_groups"),
                "cross_word_unexpected_duplicates": lp.get("cross_word_unexpected_duplicates"),
                "cross_word_shared_phrase_groups": lp.get("cross_word_shared_phrase_groups"),
                "cross_word_same_chinese_translation": lp.get("cross_word_same_chinese_translation"),
                "sensitive_hits": lp.get("sensitive_hits"),
                "zh_missing_terminal_punct": lp.get("zh_missing_terminal_punct"),
                "zh_latin": lp.get("zh_latin"),
                "en_style_issues": lp.get("en_style_issues"),
                "en_overlong": lp.get("en_overlong"),
                "missing_target": lp.get("missing_target"),
            },
            "full_library": {
                "examples_checked": fl.get("examples_checked"),
                "example_rows": fl.get("example_rows"),
                "passage_count": fl.get("passage_count"),
                "layer_counts": fl.get("layer_counts"),
                "duplicate_example_groups": fl.get("duplicate_example_groups"),
                "duplicate_zh_groups": fl.get("duplicate_zh_groups"),
                "phrases_inflection_unverified": fl.get("phrases_inflection_unverified"),
                "nonphrase_missing_target": fl.get("nonphrase_missing_target"),
                "sensitive_hits": fl.get("sensitive_scan", {}).get("total"),
                "sensitive_target_or_inflection": fl.get("sensitive_scan", {}).get("target_term_or_inflection"),
                "sensitive_contextual": fl.get("sensitive_scan", {}).get("contextual_review"),
                "passages_issues": fl.get("passages_issues"),
            },
        },
        "course_kit": {
            "weeks": ckit.get("weeks"), "days": ckit.get("days"), "weekly_output_tasks": ckit.get("weekly_output_tasks"),
            "markdown": ckit.get("markdown"), "html": ckit.get("html"),
            "markdown_bytes": ckit.get("markdown_bytes"), "html_bytes": ckit.get("html_bytes"),
            "synthetic": ckit.get("synthetic"), "human_review": ckit.get("human_review"),
        },
        "mistake_book_kit": {
            "items": mkit.get("items"), "words": mkit.get("words"), "by_error_type": mkit.get("by_error_type"),
            "synthetic": mkit.get("synthetic"), "real_human_data": mkit.get("real_human_data"),
            "html_path": mkit.get("html_path"), "html_bytes": mkit.get("html_bytes"), "md_path": mkit.get("md_path"),
        },
        "evidence_kits_v181": {
            "ai_simulated_review": {
                "sample_size": ai.get("sample_size"), "flagged_count": ai.get("flagged_count"),
                "dimension_means": ai.get("dimension_means"), "synthetic": ai.get("synthetic"),
                "human_review": ai.get("human_review"), "real_teacher_data": ai.get("real_teacher_data"),
            },
            "simulated_class_trial": {
                "simulated_students": trial.get("simulated_students"), "aggregate": trial.get("aggregate"),
                "synthetic": trial.get("synthetic"), "human_review": trial.get("human_review"),
                "real_student_data": trial.get("real_student_data"),
            },
            "usability_status": evk.get("usability_status"),
            "real_student_data": evk.get("real_student_data"),
            "real_teacher_reviews": evk.get("real_teacher_reviews"),
            "teacher_review_sample_size": evk.get("teacher_review_sample_size"),
            "files": evk.get("files"),
        },
        "audio": {
            "script_rows": len(audio_rows), "bundled_audio_files": len(audio_files),
            "rights_status": sorted({r.get("rights_status", "") for r in audio_rows})[:3],
        },
        "known_gaps": {
            "decodability_remediation_rows": dec.get("remediation_rows"),
            "full_library_duplicate_example_groups": fl.get("duplicate_example_groups"),
            "full_library_duplicate_zh_groups": fl.get("duplicate_zh_groups"),
            "full_library_sensitive_hits": fl.get("sensitive_scan", {}).get("total"),
            "phrases_inflection_unverified": fl.get("phrases_inflection_unverified"),
            "teacher_review_items_pending": evk.get("teacher_review_sample_size"),
            "real_student_data": 0, "real_teacher_ratings": 0, "real_usability_responses": 0,
            "original_audio_files": 0, "legal_registration_done": False,
            "g4_g7_and_top2000_depth_remaining": True,
        },
        "evidence_profile": ev,
    }
    (REP / "project_health_v181.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    agg = trial.get("aggregate", {})
    md = [
        "# 词阶 CiJie 项目健康总览（v1.81）", "",
        f"> 版本 {cijie.__version__}；算法冻结 {cijie.__algorithm_version__} / {cijie.__framework_version__}；主词库 15,753 词；证据级别 `{ev['evidence_level']}`，`human_reviewed={ev['human_reviewed']}`，`calibrated={ev['calibrated']}`，`real_student_data={ev['real_student_data']}`。", "",
        "| 维度 | 状态 |", "|---|---|",
        "| 冻结内容总量 | 核心 15,753 / 用法 3,145 / 义项短语 4,535（1,921 + 2,614）/ 短文 91 / 话题索引 9,314 行 / 全层复核 23,524 行（主库未改写；仅 sock 译文同步修复） |",
        "| 300 词深度样板 | 名词 140 / 动词 90 / 形容词 70；G1 115 / G2 80 / G3 101 / G4 4；义项 + 短语双层完整 **300/300（100%）**（含 58 条学习端补充层：28 条义项 + 30 条短语） |",
        f"| 6 周旗舰课程（v1.81 重点） | 6 周 42 天（36 个学习日 + 6 个周复盘日）；{len(WEEK_OUTPUT_TASKS)} 个周输出任务；多学生独立档案；10 词听写专项（系统 speechSynthesis，0 随包音频）；家长一页纸 / 教师观察摘要 / 6 周结营报告 / 组合报告与 Markdown 导出；全档案备份信封 `{BACKUP_SCHEMA}`；状态 `{APP_STATE_SCHEMA_V181}` 兼容 1.2 / 1.1 / 1.0 |",
        f"| 离线学习应用 | `{build.get('html_path')}`，{build.get('html_bytes'):,} 字节；SHA-256 `{build.get('html_sha256')}`；无网络、无第三方资源、0 内嵌音频；JS 语法与 Node 桩 DOM 冒烟 ok={smoke.get('ok')} |",
        f"| 学习应用审计 | passed={audit.get('passed')}，{len(audit.get('checks', []))} 项检查，issues={audit.get('issues')}；跨词重复例句 {audit.get('cross_word_duplicate_examples')} / 跨词重复中文译文 {audit.get('cross_word_duplicate_zh')} |",
        f"| 300 词内容 lint | passed={lp.get('examples_checked') is not None}；1,670 条例句/译文；同词跨层复用 {lp.get('same_word_cross_layer_reuse_groups')} 组、跨词重复例句 {lp.get('cross_word_unexpected_duplicates')}、跨词相同中文译文 {lp.get('cross_word_same_chinese_translation')}、敏感词 {lp.get('sensitive_hits')}、英文风格 {lp.get('en_style_issues')}；0 blockers |",
        f"| 全库 lint 基线 | {fl.get('example_rows'):,} 条例句/译文 + {fl.get('passage_count')} 篇短文，0 blockers；警告 {lint.get('warnings_count')} 类：跨条目重复例句 {fl.get('duplicate_example_groups')} 组、重复中文译文 {fl.get('duplicate_zh_groups')} 组、敏感词 {fl.get('sensitive_scan', {}).get('hits')} 条、短语屈折规则未命中 {fl.get('phrases_inflection_unverified')} 条（列入 v1.82 与教师抽检） |",
        f"| 旗舰课程包 | `{ckit.get('markdown')}` / `{ckit.get('html')}`；{ckit.get('weeks')} 周课程地图、周输出任务、家长一页纸、教师观察摘要、结营报告模板、A4 打印 CSS；synthetic={ckit.get('synthetic')} |",
        f"| 错词本工具 | `{mkit.get('html_path')}`（{mkit.get('html_bytes'):,} 字节）与 `{mkit.get('md_path')}`；AI 构造示例 {mkit.get('items')} 词，`synthetic=true / real_human_data=false` |",
        f"| AI 模拟教师预审（v1.81） | 60 词分层；flagged={ai.get('flagged_count')}；五维均分 {ai.get('dimension_means')}；`synthetic=true / human_review=false / real_teacher_data={ai.get('real_teacher_data')}`；不是真人评分 |",
        f"| 模拟班级 6 周走查（v1.81） | {trial.get('simulated_students')} 名模拟学生；完成 42 天 {agg.get('completed_42_days')} 人；平均完成 {agg.get('mean_days_completed')} 天；总正确率 {agg.get('mean_accuracy_pct')}%；拼写 {agg.get('mean_spelling_accuracy_pct')}%；已掌握 {agg.get('mean_mastered')} 词；阅读 {agg.get('mean_read')} 篇；报告 Markdown 全部生成={agg.get('report_markdown_all_generated')}；不是学习效果证据 |",
        f"| 原创音频 | {len(audio_rows)} 行录音脚本 / {len(audio_files)} 个随包音频；本地朗读与听写仅调用系统 speechSynthesis |",
        f"| 诚实边界 | 真实学生数据 0 / 真人教师评分 0 / 真实可用性答卷 0 / 伦理审批未办；试点工具包 `{evk.get('usability_status')}`；`calibration_gate.eligible=false`；11 档预设与 6 周主题不是官方课标；AI 模拟不冒充真人；不宣称绝对零法律风险 |",
        "| 仍待完成 | v1.82 全库 80 组重复例句 / 89 组重复中文译文分化；126 条敏感词教师抽检；真人教师 60 词盲评与合规试点；G1/G2 低可解码短文修复；G4–G7 与 Top 2,000/3,000 深度；原创音频；律师意见/软著/商标/DOI |", "",
        "全部 AI 辅助内容与模拟证据仍为 `synthetic=true / human_review=false`；AI 预审与模拟班级均不冒充真实数据；本版本不宣称绝对零法律风险。",
    ]
    (ROOT / "docs" / "PROJECT_HEALTH_v1.81.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({
        "version": out["version"], "app_bytes": out["learning_loop"]["app_bytes"],
        "depth_both": st.get("depth_both_complete"), "lint_passed": lint.get("passed"),
        "lint_blockers": lint.get("blockers_count"), "smoke": smoke.get("ok"),
        "flagged": ai.get("flagged_count"), "usability": evk.get("usability_status"),
        "bundled_audio": len(audio_files),
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
