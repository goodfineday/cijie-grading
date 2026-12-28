# -*- coding: utf-8 -*-
"""v1.84 项目健康总览：六学段课程包、42 题定级、离线应用、语义质检、复核工作台、音频权属与真实试点状态。"""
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

    prev = _j("project_health_v183.json")
    build = _j("learning_app_build_v184.json")
    audit = _j("learning_app_audit_v184.json")
    pack_build = _j("learning_pack_v184.json")
    sem = _j("semantic_precheck_v184.json")
    cal = _j("semantic_calibration_v184.json")
    wb = _j("review_workbench_v184.json")
    am = _j("audio_manifest_v184.json")
    tea = _j("teacher_class_report_sample_v184.json")
    pilot = _j("pilot_status_v182.json")
    lint = _j("content_lint_v182.json")
    queue = _j("content_review_queue_v182.json")
    ev = evidence_profile()

    if cijie.__version__ != "1.84.0":
        raise SystemExit("package version mismatch")
    frozen = prev.get("frozen_counts")
    if not frozen or frozen.get("lexicon") != 15753 or frozen.get("usage") != 3145 or frozen.get("senses") != 1921 or frozen.get("phrases") != 2614 or frozen.get("passages") != 91:
        raise SystemExit("frozen counts mismatch")

    app_path = ROOT / build["html_path"]
    audio_files = [p.name for p in (ROOT / "dist").rglob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg", ".opus", ".aac")]
    stages = pack_build["stage_course_packs"]
    depth = {code: {"with_senses": stages[code]["stats"]["with_senses"],
                    "with_phrases": stages[code]["stats"]["with_phrases"],
                    "with_usage": stages[code]["stats"]["with_usage"],
                    "with_depth": stages[code]["stats"]["with_depth"], "words": stages[code]["word_count"]}
             for code in cijie.STAGE_ORDER_V184}
    out = {
        "version": "1.84.0",
        "package_version": cijie.__version__,
        "algorithm": {"cgf": cijie.__algorithm_version__, "framework": cijie.__framework_version__},
        "frozen_counts": frozen,
        "learning_loop_v184": {
            "schemas": {"pack": cijie.PACK_SCHEMA_V184, "app": cijie.APP_SCHEMA_V184,
                        "course": cijie.COURSE_SCHEMA_V184, "course_pack": cijie.COURSE_PACK_SCHEMA_V184,
                        "placement": cijie.PLACEMENT_SCHEMA_V184, "daily_plan": cijie.DAILY_PLAN_SCHEMA_V184,
                        "parent_summary": cijie.PARENT_SUMMARY_SCHEMA_V184, "teacher_class": cijie.TEACHER_CLASS_SCHEMA_V184},
            "stage_count": len(stages),
            "course_words_total": build.get("course_words_total"),
            "words_per_stage": build.get("words_per_stage"),
            "weeks_per_stage": build.get("weeks_per_stage"),
            "total_reading_weeks": build.get("total_reading_weeks"),
            "stage_word_counts": build.get("stage_word_counts"),
            "stage_depth_coverage": depth,
            "lexicon_words_total": sum(s["lexicon_words"] for s in cijie.STAGE_PATHS),
            "capability_dimensions": 7,
            "entry_routes": len(cijie.ENTRY_ROUTES),
            "placement_items": build.get("placement_items"),
            "review_intervals": list(cijie.REVIEW_INTERVALS_V184),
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
                             "ai_precheck_status": wb.get("ai_precheck_status"), "csv_path": wb.get("csv_path"),
                             "course_cards_prechecked": wb.get("course_cards_prechecked"),
                             "course_cards_flagged": wb.get("course_cards_flagged")},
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
            "senior_course_depth_300": depth["senior"]["with_depth"] == 300,
            "senior_with_depth": depth["senior"]["with_depth"], "senior_with_usage": depth["senior"]["with_usage"],
            "senior_with_senses": depth["senior"]["with_senses"], "senior_with_phrases": depth["senior"]["with_phrases"],
            "senior_depth_gap_note": "G7（高中词库 5,487 词）全库仅 137 条用法、197 条义项/短语；v1.84 选词已优先深度词，但高中课程包仍有 206 词缺综合深度，需 v1.85 内容深度补齐。",
        },
        "evidence_profile": ev,
    }
    (REP / "project_health_v184.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    md = [
        "# 词阶 CiJie 项目健康总览（v1.84）", "",
        f"> 版本 {cijie.__version__}；算法冻结 {cijie.__algorithm_version__} / {cijie.__framework_version__}；主词库 15,753 词；证据级别 `{ev['evidence_level']}`，`human_reviewed={ev['human_reviewed']}`，`calibrated={ev['calibrated']}`，`real_student_data={ev['real_student_data']}`。", "",
        "| 维度 | 状态 |", "|---|---|",
        "| 冻结内容总量 | 核心 15,753 / 用法 3,145 / 义项短语 4,535 / 短文 91 / 话题索引 9,314 行 / 全层复核 23,524 行（v1.84 未改写冻结主内容库） |",
        f"| 六学段课程包 | 6 学段 × 300 词 = {build.get('course_words_total'):,} 词；每学段 12 周 × 25 词；72 个周主题；72 周均绑定本学段分级阅读、拼读专项、语言功能与输出任务 |",
        f"| 学段深度覆盖 | 小学低 {depth['primary_low']['with_depth']}/300 · 小学中 {depth['primary_mid']['with_depth']}/300 · 小学高 {depth['primary_high']['with_depth']}/300 · 小初衔接 {depth['bridge']['with_depth']}/300 · 初中 {depth['junior']['with_depth']}/300 · 高中 {depth['senior']['with_depth']}/300（高中仍有 206 词无综合深度，见 known_gaps） |",
        f"| 诊断与执行 | 42 题定级（G1–G7 每带 6 题 / 3 种题型 × 2）；6 阈值分段；6 学段独立每日计划（8 类任务）；1/3/7/14 天复习；5 级掌握度；家长摘要；教师离线班级报告 |",
        f"| 离线应用 | `{build.get('html_path')}`，{build.get('html_bytes'):,} 字节；SHA-256 `{build.get('html_sha256')}`；无网络、无第三方资源、0 随包音频；审计 {len(audit.get('checks', []))} 项 passed={audit.get('passed')} |",
        f"| 语义预审 | 1,800 张课程卡检查，规则标记 {sem.get('flagged_cards')} 卡；代码计数 {sem.get('code_counts')}；0 标记不等于人工语义复核通过 |",
        f"| 回归校准 | {cal.get('total_probes')} 探针；规则可检出召回 {cal.get('rule_detectable_recall')*100:.1f}%；干净误报 {cal.get('clean_false_positive_rate')*100:.1f}%；语义错配复制检测 {cal.get('semantic_swap_copy_detection_rate')*100:.1f}%；真实语义错配规则检出 {cal.get('novel_semantic_mismatch_rule_detection')*100:.1f}%（盲区，需真人/语义模型） |",
        f"| 人工复核工作台 | `{wb.get('csv_path')}` 共 {wb.get('rows')} 行，全部 `pending_human_review`，已复核 {wb.get('reviewed')} 行；AI 仅给处置提示 |",
        f"| 音频权属清单 | {am.get('rows'):,} 行（单词 {am.get('word_rows')} + 例句 {am.get('sentence_rows')}）；随包音频 {am.get('bundled_audio_files')} 个（0 个随包音频）；状态 `pending_own_recording_or_buyout_license` |",
        "| 教师班级报告样例 | SYN-V184-01 / SYN-V184-02 合成状态，`synthetic=true / human_review=false / real_student_data=false`；真实学生数据 0 |",
        f"| 内容 lint 基线 | v1.82 全库 {lint.get('blockers_count')} blockers / {lint.get('warnings_count')} warnings；{queue.get('queue_rows')} 行待人工复核 |",
        "| 诚实边界 | 真实学生数据 0 / 真人教师评分 0 / 伦理审批未办；试点状态 `awaiting_human_data`；`synthetic=true / human_review=false`；AI 模拟不冒充真人；不宣称提分或绝对零法律风险 |",
        "| 仍待完成 | 高中 G7 课程包深度补齐（206 词）；375 行人工复核回填；真实教师评审与真实课堂试点；真实语义错配检测；原创音频或买断 TTS；律师意见 / 软著 / 商标 / DOI |", "",
        "全部 AI 辅助内容与模拟证据仍为 `synthetic=true / human_review=false`；本版本不宣称绝对零法律风险。",
    ]
    (ROOT / "docs" / "PROJECT_HEALTH_v1.84.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"version": out["version"], "app_bytes": build.get("html_bytes"), "audit": audit.get("passed"),
                      "sem_flagged": sem.get("flagged_cards"), "workbench": wb.get("rows"),
                      "audio_rows": am.get("rows"), "bundled_audio": len(audio_files),
                      "senior_depth": depth["senior"]["with_depth"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())