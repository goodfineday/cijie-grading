# -*- coding: utf-8 -*-
"""v1.82 项目健康总览：学段路径、离线听说应用、内容质量收口、对抗校准与真实试点状态。"""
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
    from cijie.learning_loop_v182 import (
        PHONICS_SUPPORT,
        STAGE_APP_SCHEMA,
        STAGE_PACK_SCHEMA,
        STAGE_PATHS,
        STAGE_PROGRESS_SCHEMA,
        WRITING_PROGRESSION,
    )

    prev = _j("project_health_v181.json")
    build = _j("stage_app_build_v182.json")
    audit = _j("stage_app_audit_v182.json")
    lint = _j("content_lint_v182.json")
    queue = _j("content_review_queue_v182.json")
    cal = _j("ai_review_calibration_v182.json")
    pilot = _j("pilot_status_v182.json")
    pack = _j("stage_pack_v182.json")
    ev = evidence_profile()

    frozen = prev.get("frozen_counts")
    if not frozen or frozen.get("lexicon") != 15753 or frozen.get("usage") != 3145 or frozen.get("senses") != 1921 or frozen.get("phrases") != 2614 or frozen.get("passages") != 91:
        raise SystemExit("frozen counts mismatch")
    if cijie.__version__ != "1.82.0":
        raise SystemExit("package version mismatch")
    if not (STAGE_PACK_SCHEMA == "cijie-stage-pack-1.0" and STAGE_APP_SCHEMA == "cijie-stage-paths-1.0"
            and STAGE_PROGRESS_SCHEMA == "cijie-stage-progress-1.0" and len(STAGE_PATHS) == 6):
        raise SystemExit("stage schema mismatch")

    app_path = ROOT / build["html_path"]
    audio_files = [p.name for p in (ROOT / "dist").rglob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg", ".opus", ".aac")]
    fl = lint["full_library"]
    lp = lint["launch_pack"]
    out = {
        "version": "1.82.0",
        "package_version": cijie.__version__,
        "algorithm": {"cgf": cijie.__algorithm_version__, "framework": cijie.__framework_version__},
        "frozen_counts": frozen,
        "stage_paths": {
            "schemas": {"pack": STAGE_PACK_SCHEMA, "app": STAGE_APP_SCHEMA, "progress": STAGE_PROGRESS_SCHEMA},
            "stage_count": len(STAGE_PATHS),
            "stages": [{"code": s["code"], "name_zh": s["name_zh"], "grade_bands": s["grade_bands"],
                        "lexicon_words": s["lexicon_words"], "weeks": s["weeks"]} for s in STAGE_PATHS],
            "lexicon_words_total": sum(s["lexicon_words"] for s in STAGE_PATHS),
            "phonics_support": len(PHONICS_SUPPORT),
            "writing_levels": len(WRITING_PROGRESSION),
            "listening_items": pack.get("listening_lab", {}).get("item_count"),
            "listening_modes": pack.get("listening_lab", {}).get("modes"),
            "bundled_audio_files": len(audio_files),
            "app_path": build.get("html_path"),
            "app_bytes": build.get("html_bytes"),
            "app_sha256": build.get("html_sha256"),
            "app_exists": app_path.exists(),
            "app_audit": {"passed": audit.get("passed"), "checks": len(audit.get("checks", [])), "issues": audit.get("issues")},
        },
        "content_lint": {
            "passed": lint.get("passed"), "blockers": lint.get("blockers_count"), "warnings": lint.get("warnings_count"),
            "warnings_list": lint.get("warnings"),
            "launch_pack": {
                "cards": lp.get("cards"), "examples_checked": lp.get("examples_checked"),
                "cross_word_unexpected_duplicates": lp.get("cross_word_unexpected_duplicates"),
                "cross_word_same_chinese_translation": lp.get("cross_word_same_chinese_translation"),
                "sensitive_hits": lp.get("sensitive_hits"),
            },
            "full_library": {
                "examples_checked": fl.get("examples_checked"), "example_rows": fl.get("example_rows"),
                "passage_count": fl.get("passage_count"),
                "duplicate_example_groups": fl.get("duplicate_example_groups"),
                "duplicate_zh_groups": fl.get("duplicate_zh_groups"),
                "phrases_inflection_unverified": fl.get("phrases_inflection_unverified"),
                "phrases_inflection_unverified_v181_baseline": fl.get("phrases_inflection_unverified_v181_baseline"),
                "sensitive_scan": fl.get("sensitive_scan"),
                "passages_issues": fl.get("passages_issues"),
            },
        },
        "content_review_queue": {
            "status": queue.get("status"), "queue_rows": queue.get("queue_rows"), "by_category": queue.get("by_category"),
            "reviewed": queue.get("reviewed"), "csv_path": queue.get("csv_path"),
        },
        "ai_review_calibration": {
            "synthetic": cal.get("synthetic"), "human_review": cal.get("human_review"), "sample_size": cal.get("sample_size"),
            "total_probes": cal.get("total_probes"), "rule_detectable_recall": cal.get("rule_detectable_recall"),
            "clean_false_positive_rate": cal.get("clean_false_positive_rate"),
            "semantic_swap_miss_rate": cal.get("semantic_swap_miss_rate"),
        },
        "real_pilot": {
            "status": pilot.get("status"), "rows": pilot.get("rows"), "real_student_data": pilot.get("real_student_data"),
            "template_path": pilot.get("template_path"), "invalid_rows": pilot.get("invalid_rows"),
        },
        "audio": {"bundled_audio_files": len(audio_files), "engine": "device_speechSynthesis_only", "recording_script_reference": 300},
        "known_gaps": {
            "full_library_duplicate_example_groups": fl.get("duplicate_example_groups"),
            "full_library_duplicate_zh_groups": fl.get("duplicate_zh_groups"),
            "full_library_sensitive_hits": fl.get("sensitive_scan", {}).get("total"),
            "phrases_inflection_unverified": fl.get("phrases_inflection_unverified"),
            "review_queue_rows_pending": queue.get("queue_rows"),
            "review_queue_reviewed": queue.get("reviewed"),
            "real_student_data": pilot.get("rows"),
            "real_teacher_ratings": 0,
            "original_audio_files": 0,
            "legal_registration_done": False,
            "calibrated": False,
        },
        "evidence_profile": ev,
    }
    (REP / "project_health_v182.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    md = [
        "# 词阶 CiJie 项目健康总览（v1.82）", "",
        f"> 版本 {cijie.__version__}；算法冻结 {cijie.__algorithm_version__} / {cijie.__framework_version__}；主词库 15,753 词；证据级别 `{ev['evidence_level']}`，`human_reviewed={ev['human_reviewed']}`，`calibrated={ev['calibrated']}`，`real_student_data={ev['real_student_data']}`。", "",
        "| 维度 | 状态 |", "|---|---|",
        "| 冻结内容总量 | 核心 15,753 / 用法 3,145 / 义项短语 4,535（1,921 + 2,614）/ 短文 91 / 话题索引 9,314 行 / 全层复核 23,524 行（v1.82 未改写冻结主内容库） |",
        f"| 学段成长路径（v1.82 重点） | 6 条原创路径：小学低（G1 400）/ 小学中（G2 400）/ 小学高（G3 1,579）/ 小初衔接（G4 1,608）/ 初中（G5–G6 6,279）/ 高中（G7 5,487），不重叠覆盖 15,753 词；每条 12 周主题计划（共 72 周）；不是官方课标 |",
        f"| 离线听说训练 | 300 组 × 3 模式（听音选词 / 听句选义 / 听写）；7 类拼读支持；4 级写作阶梯；仅调用设备本地 speechSynthesis；0 个随包音频 |",
        f"| 离线应用 | `{build.get('html_path')}`，{build.get('html_bytes'):,} 字节；SHA-256 `{build.get('html_sha256')}`；无网络、无第三方资源、0 内嵌音频；JS 语法 Node 检查与 16 项审计 passed={audit.get('passed')} |",
        f"| 300 词内容 lint | passed={lint.get('passed')}；{lp.get('examples_checked'):,} 条例句/译文；跨词重复例句 {lp.get('cross_word_unexpected_duplicates')}、跨词相同中文译文 {lp.get('cross_word_same_chinese_translation')}、敏感词 {lp.get('sensitive_hits')}；0 blockers |",
        f"| 全库内容 lint | {fl.get('example_rows'):,} 条例句/译文 + {fl.get('passage_count')} 篇短文，0 blockers；跨条目重复例句 {fl.get('duplicate_example_groups')} 组、重复中文译文 {fl.get('duplicate_zh_groups')} 组、敏感词 {fl.get('sensitive_scan', {}).get('total')} 条；短语规则未命中由 522 降到 {fl.get('phrases_inflection_unverified')} 条 |",
        f"| 人工复核队列 | `{queue.get('csv_path')}` 共 {queue.get('queue_rows')} 行，`{queue.get('status')}`；已复核 {queue.get('reviewed')} 行 |",
        f"| AI 规则预审对抗校准 | {cal.get('sample_size')} 卡 × 7 条件 = {cal.get('total_probes')} 探针；规则可检出召回 {cal.get('rule_detectable_recall') * 100:.1f}%、干净误报 {cal.get('clean_false_positive_rate') * 100:.1f}%、语义错配漏检 {cal.get('semantic_swap_miss_rate') * 100:.1f}%；合成数据，不是真人评分 |",
        f"| 真实试点台账 | `{pilot.get('template_path')}`（仅表头 0 行）；状态 `{pilot.get('status')}`；真实学生数据 {pilot.get('rows')} |",
        f"| 诚实边界 | 真实学生数据 0 / 真人教师评分 0 / 伦理审批未办；`synthetic=true / human_review=false`；AI 模拟不冒充真人；不宣称提分或绝对零法律风险 |",
        "| 仍待完成 | 375 行人工复核队列回填（80 组重复例句 / 89 组重复译文 / 126 条敏感词 / 59 条短语未命中 / 21 条中文含拉丁字母）；真人教师评审与真实课堂试点；G1/G2 低可解码短文修复；G4–G7 深度；原创音频或买断 TTS；律师意见 / 软著 / 商标 / DOI |", "",
        "全部 AI 辅助内容与模拟证据仍为 `synthetic=true / human_review=false`；本版本不宣称绝对零法律风险。",
    ]
    (ROOT / "docs" / "PROJECT_HEALTH_v1.82.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"version": out["version"], "app_bytes": build.get("html_bytes"), "audit": audit.get("passed"),
                      "lint": lint.get("passed"), "queue": queue.get("queue_rows"), "pilot": pilot.get("status"),
                      "bundled_audio": len(audio_files)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())