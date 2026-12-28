# -*- coding: utf-8 -*-
"""v1.83 项目健康总览：学习引擎 2.0、离线应用、语义质检、复核工作台、音频权属与真实试点状态。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REP = ROOT / "reports" / "v1.18"
sys.path.insert(0, str(ROOT / "src"))


def _j(name: str) -> dict:
    return json.loads((REP / name).read_text(encoding="utf-8"))


def main() -> int:
    import cijie
    from cijie.evidence import evidence_profile

    prev = _j("project_health_v182.json")
    build = _j("learning_app_build_v183.json")
    audit = _j("learning_app_audit_v183.json")
    sem = _j("semantic_precheck_v183.json")
    cal = _j("semantic_calibration_v183.json")
    wb = _j("review_workbench_v183.json")
    am = _j("audio_manifest_v183.json")
    tea = _j("teacher_class_report_sample_v183.json")
    pilot = _j("pilot_status_v182.json")
    lint = _j("content_lint_v182.json")
    queue = _j("content_review_queue_v182.json")
    ev = evidence_profile()

    if cijie.__version__ != "1.83.0":
        raise SystemExit("package version mismatch")
    frozen = prev.get("frozen_counts")
    if not frozen or frozen.get("lexicon") != 15753 or frozen.get("usage") != 3145 or frozen.get("senses") != 1921 or frozen.get("phrases") != 2614 or frozen.get("passages") != 91:
        raise SystemExit("frozen counts mismatch")

    app_path = ROOT / build["html_path"]
    audio_files = [p.name for p in (ROOT / "dist").rglob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg", ".opus", ".aac")]
    out = {
        "version": "1.83.0",
        "package_version": cijie.__version__,
        "algorithm": {"cgf": cijie.__algorithm_version__, "framework": cijie.__framework_version__},
        "frozen_counts": frozen,
        "learning_loop_v183": {
            "schemas": {"pack": cijie.PACK_SCHEMA_V183, "app": cijie.APP_SCHEMA_V183,
                        "placement": cijie.PLACEMENT_SCHEMA, "daily_plan": cijie.DAILY_PLAN_SCHEMA,
                        "parent_summary": cijie.PARENT_SUMMARY_SCHEMA, "teacher_class": cijie.TEACHER_CLASS_SCHEMA},
            "stage_count": len(cijie.STAGE_PATHS),
            "lexicon_words_total": sum(s["lexicon_words"] for s in cijie.STAGE_PATHS),
            "capability_dimensions": 7,
            "entry_routes": len(cijie.ENTRY_ROUTES),
            "placement_items": build.get("placement_items"),
            "review_intervals": cijie.REVIEW_INTERVALS,
            "app_path": build.get("html_path"),
            "app_bytes": build.get("html_bytes"),
            "app_sha256": build.get("html_sha256"),
            "app_exists": app_path.exists(),
            "app_audit": {"passed": audit.get("passed"), "checks": len(audit.get("checks", [])), "issues": audit.get("issues")},
        },
        "semantic_precheck": {"cards": sem.get("cards"), "flagged_cards": sem.get("flagged_cards"),
                              "code_counts": sem.get("code_counts")},
        "semantic_calibration": {
            "synthetic": cal.get("synthetic"), "human_review": cal.get("human_review"),
            "sample_size": cal.get("sample_size"), "total_probes": cal.get("total_probes"),
            "rule_detectable_recall": cal.get("rule_detectable_recall"),
            "clean_false_positive_rate": cal.get("clean_false_positive_rate"),
            "semantic_swap_copy_detection_rate": cal.get("semantic_swap_copy_detection_rate"),
            "novel_semantic_mismatch_rule_detection": cal.get("novel_semantic_mismatch_rule_detection"),
        },
        "review_workbench": {"rows": wb.get("rows"), "reviewed": wb.get("reviewed"), "status": wb.get("status"),
                             "ai_precheck_status": wb.get("ai_precheck_status"), "csv_path": wb.get("csv_path")},
        "audio_manifest": {"rows": am.get("rows"), "word_rows": am.get("word_rows"),
                           "sentence_rows": am.get("sentence_rows"), "bundled_audio_files": am.get("bundled_audio_files"),
                           "status": "pending_own_recording_or_buyout_license",
                           "audio_files_in_dist": len(audio_files)},
        "teacher_class_report_sample": {"synthetic": tea.get("synthetic"), "human_review": tea.get("human_review"),
                                        "real_student_data": tea.get("real_student_data"),
                                        "student_count": tea.get("student_count")},
        "content_lint": {"passed": lint.get("passed"), "blockers": lint.get("blockers_count"),
                         "warnings": lint.get("warnings_count")},
        "content_review_queue_v182": {"queue_rows": queue.get("queue_rows"), "reviewed": queue.get("reviewed"),
                                      "status": queue.get("status")},
        "real_pilot": {"status": pilot.get("status"), "rows": pilot.get("rows"), "template_path": pilot.get("template_path")},
        "known_gaps": {
            "real_student_data": 0, "real_teacher_ratings": 0, "review_queue_rows_pending": wb.get("rows"),
            "reviewed": 0, "original_audio_files": 0, "legal_registration_done": False, "calibrated": False,
            "novel_semantic_mismatch_rule_detection": cal.get("novel_semantic_mismatch_rule_detection"),
        },
        "evidence_profile": ev,
    }
    (REP / "project_health_v183.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    md = [
        "# 词阶 CiJie 项目健康总览（v1.83）", "",
        f"> 版本 {cijie.__version__}；算法冻结 {cijie.__algorithm_version__} / {cijie.__framework_version__}；主词库 15,753 词；证据级别 `{ev['evidence_level']}`，`human_reviewed={ev['human_reviewed']}`，`calibrated={ev['calibrated']}`，`real_student_data={ev['real_student_data']}`。", "",
        "| 维度 | 状态 |", "|---|---|",
        "| 冻结内容总量 | 核心 15,753 / 用法 3,145 / 义项短语 4,535 / 短文 91 / 话题索引 9,314 行 / 全层复核 23,524 行（v1.83 未改写冻结主内容库） |",
        f"| 学习引擎 2.0 | 6 学段 × 7 维能力图谱；4 条多入口路径；28 题定级；每日 10–20 分钟计划；{list(cijie.REVIEW_INTERVALS)} 天间隔复习；5 级掌握度；家长摘要；教师离线班级报告 |",
        f"| 离线应用 | `{build.get('html_path')}`，{build.get('html_bytes'):,} 字节；SHA-256 `{build.get('html_sha256')}`；无网络、无第三方资源、0 随包音频；审计 {len(audit.get('checks', []))} 项 passed={audit.get('passed')} |",
        f"| 语义预审 | 300 卡检查，标记 {sem.get('flagged_cards')} 卡；代码计数 {sem.get('code_counts')} |",
        f"| 回归校准 | {cal.get('total_probes')} 探针；规则可检出召回 {cal.get('rule_detectable_recall')*100:.1f}%；干净误报 {cal.get('clean_false_positive_rate')*100:.1f}%；语义错配复制检测 {cal.get('semantic_swap_copy_detection_rate')*100:.1f}%；真实语义错配规则检出 {cal.get('novel_semantic_mismatch_rule_detection')*100:.1f}%（盲区，需真人/语义模型） |",
        f"| 人工复核工作台 | `{wb.get('csv_path')}` 共 {wb.get('rows')} 行，全部 `pending_human_review`，已复核 {wb.get('reviewed')} 行；AI 仅给处置提示 |",
        f"| 音频权属清单 | {am.get('rows')} 行（单词 {am.get('word_rows')} + 例句 {am.get('sentence_rows')}）；随包音频 {am.get('bundled_audio_files')} 个（0 个随包音频）；状态 `pending_own_recording_or_buyout_license` |",
        "| 教师班级报告样例 | SYN-S01 / SYN-S02 合成状态，`synthetic=true / human_review=false / real_student_data=false`；真实学生数据 0 |",
        f"| 内容 lint 基线 | v1.82 全库 {lint.get('blockers_count')} blockers / {lint.get('warnings_count')} warnings；{queue.get('queue_rows')} 行待人工复核 |",
        "| 诚实边界 | 真实学生数据 0 / 真人教师评分 0 / 伦理审批未办；试点状态 `awaiting_human_data`；`synthetic=true / human_review=false`；AI 模拟不冒充真人；不宣称提分或绝对零法律风险 |",
        "| 仍待完成 | 375 行人工复核回填；真实教师评审与真实课堂试点；真实语义错配检测；原创音频或买断 TTS；律师意见 / 软著 / 商标 / DOI |", "",
        "全部 AI 辅助内容与模拟证据仍为 `synthetic=true / human_review=false`；本版本不宣称绝对零法律风险。",
    ]
    (ROOT / "docs" / "PROJECT_HEALTH_v1.83.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"version": out["version"], "app_bytes": build.get("html_bytes"), "audit": audit.get("passed"),
                      "sem_flagged": sem.get("flagged_cards"), "workbench": wb.get("rows"),
                      "audio_rows": am.get("rows"), "bundled_audio": len(audio_files)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())