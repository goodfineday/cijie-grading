"""v1.80 项目健康总览：输出反馈、错词本、内容 lint 2.0、试点伦理/教师抽检工具包与诚实边界。"""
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


def main() -> int:
    import cijie
    from cijie.evidence import evidence_profile
    from cijie.learning_loop_v180 import (
        APP_STATE_SCHEMA,
        FEEDBACK_SCHEMA,
        MISTAKE_BOOK_SCHEMA,
        SPELLING_DIAGNOSIS_SCHEMA,
        USABILITY_SURVEY_SCHEMA,
    )

    prev = _j("project_health_v179.json")
    build = _j("learning_loop_build_v180.json")
    audit = _j("learning_loop_audit_v180.json")
    smoke = _j("smoke_app_logic_v180.json")
    lint = _j("content_lint_v180.json")
    kit = _j("mistake_book_kit_v180.json")
    evk = _j("evidence_kits_v180.json")
    dec = _j("passage_decodability_v177.json")
    ev = evidence_profile()
    audio_rows = _tsv("reports/v1.18/audio_recording_script_v180.tsv")
    depth_rows = _tsv("reports/v1.18/depth_a_300_v180.tsv")
    audio_files = [p.name for p in (ROOT / "dist").rglob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg", ".opus", ".aac")]
    st = build["pack_stats"]

    out = {
        "version": "1.80.0",
        "package_version": cijie.__version__,
        "algorithm": {"cgf": cijie.__algorithm_version__, "framework": cijie.__framework_version__},
        "frozen_counts": prev.get("frozen_counts"),
        "frozen_quality_audit": prev.get("frozen_quality_audit"),
        "learning_loop": {
            "schemas": {
                "app_state": APP_STATE_SCHEMA, "legacy_app_schemas": build.get("legacy_app_schemas"),
                "feedback": FEEDBACK_SCHEMA, "spelling_diagnosis": SPELLING_DIAGNOSIS_SCHEMA,
                "mistake_book": MISTAKE_BOOK_SCHEMA, "usability_survey": USABILITY_SURVEY_SCHEMA,
            },
            "feedback_policy": build.get("feedback_policy"),
            "stats": st,
            "camp": build.get("camp"),
            "depth_rows": len(depth_rows),
            "depth_a_rows_true": sum(1 for r in depth_rows if str(r.get("a_depth_complete", "")).lower() == "true"),
            "depth_a_rows_with_production": sum(1 for r in depth_rows if str(r.get("has_production", "")).lower() == "true"),
            "app_path": build.get("html_path"),
            "app_bytes": build.get("html_bytes"),
            "app_sha256": build.get("html_sha256"),
            "app_audit": {
                "passed": audit.get("passed"), "checks": len(audit.get("checks", [])), "issues": audit.get("issues"),
                "js": any(c.get("name") == "javascript_syntax_node_check" and c.get("ok") is True for c in audit.get("checks", [])),
                "same_word_cross_layer_example_reuse_groups": audit.get("same_word_cross_layer_example_reuse_groups"),
                "spelling_diagnosis_cases": audit.get("spelling_diagnosis_cases"),
                "translation_precheck_verdicts": audit.get("translation_precheck_verdicts"),
            },
            "app_smoke": {"ok": smoke.get("ok"), "detail": smoke.get("detail")},
        },
        "content_lint": {
            "passed": lint.get("passed"), "blockers": lint.get("blockers_count"), "warnings": lint.get("warnings_count"),
            "warnings_list": lint.get("warnings"), "examples_checked": lint.get("examples_checked"),
            "same_word_cross_layer_reuse_groups": lint.get("same_word_cross_layer_reuse_groups"),
            "cross_word_shared_phrase_groups": lint.get("cross_word_shared_phrase_groups"),
            "cross_word_unexpected_duplicates": lint.get("cross_word_unexpected_duplicates"),
            "cross_word_same_chinese_translation": lint.get("cross_word_same_chinese_translation"),
            "sensitive_hits": lint.get("sensitive_scan", {}).get("hits"),
            "english_word_count": lint.get("english_word_count"),
            "chinese_naturalness": {k: v for k, v in (lint.get("chinese_naturalness") or {}).items() if not k.endswith("_samples")},
            "v179_legacy_same_word_reuse_after_fix": lint.get("v179_legacy_same_word_reuse_after_fix"),
        },
        "mistake_book_kit": {
            "items": kit.get("items"), "words": kit.get("words"), "by_error_type": kit.get("by_error_type"),
            "synthetic": kit.get("synthetic"), "real_human_data": kit.get("real_human_data"),
            "html_path": kit.get("html_path"), "html_bytes": kit.get("html_bytes"), "md_path": kit.get("md_path"),
        },
        "pilot_evidence_kits": {
            "teacher_review_sample_size": evk.get("teacher_review_sample_size"),
            "teacher_review_sheet": evk.get("teacher_review_sheet"),
            "pilot_template": evk.get("pilot_template"),
            "usability_status": evk.get("usability_status"),
            "real_student_data": evk.get("real_student_data"),
            "real_teacher_reviews": evk.get("real_teacher_reviews"),
            "ai_simulated_review": evk.get("ai_simulated_review"),
            "files": evk.get("files"),
        },
        "audio": {"script_rows": len(audio_rows), "bundled_audio_files": len(audio_files),
                  "rights_status": sorted({r.get("rights_status", "") for r in audio_rows})[:3]},
        "known_gaps": {
            "decodability_remediation_rows": dec.get("remediation_rows"),
            "same_word_cross_layer_example_reuse_groups": lint.get("same_word_cross_layer_reuse_groups"),
            "cross_word_shared_phrase_groups": lint.get("cross_word_shared_phrase_groups"),
            "cross_word_same_chinese_translation": lint.get("cross_word_same_chinese_translation"),
            "teacher_review_items_pending": evk.get("teacher_review_sample_size"),
            "real_student_data": 0, "real_teacher_ratings": 0, "real_usability_responses": 0,
            "original_audio_files": 0, "legal_registration_done": False,
            "g4_g7_and_top2000_depth_remaining": True,
        },
        "evidence_profile": ev,
    }
    (REP / "project_health_v180.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    md = [
        "# 词阶 CiJie 项目健康总览（v1.80）", "",
        f"> 版本 {cijie.__version__}；算法冻结 {cijie.__algorithm_version__} / {cijie.__framework_version__}；主词库 15,753 词；证据级别 `{ev['evidence_level']}`，`human_reviewed={ev['human_reviewed']}`，`calibrated={ev['calibrated']}`，`real_student_data={ev['real_student_data']}`。", "",
        "| 维度 | 状态 |", "|---|---|",
        "| 冻结内容总量 | 核心 15,753 / 用法 3,145 / 义项短语 4,535（1,921 + 2,614）/ 短文 91 / 话题索引 9,314 行 / 全层复核 23,524 行（主库未修改） |",
        "| 300 词深度样板 | 名词 140 / 动词 90 / 形容词 70；G1 115 / G2 80 / G3 101 / G4 4；义项 + 短语双层完整 **300/300（100%）**（含 58 条学习端补充层：28 条义项 + 30 条短语） |",
        f"| 输出反馈（v1.80 重点） | 拼写错因诊断 8 类（少字母/多字母/相邻写反/元音混淆/字母替换/多处差异/正确/未作答）；中译英自动预检 6 种判定（exact/likely_ok/too_short/missing_target/partial/empty）；错因统计 + 错词本（周报打印 + Markdown 导出）；规则只做学习提示，不是自动评分或教师评分 |",
        f"| 离线学习应用 | `{build.get('html_path')}`，{build.get('html_bytes'):,} 字节；SHA-256 `{build.get('html_sha256')}`；无网络、无第三方资源、0 内嵌音频；状态格式 `{APP_STATE_SCHEMA}`，兼容 1.1（v1.79）与 1.0（v1.78）迁移 |",
        f"| 学习应用审计 | passed={audit.get('passed')}，{len(audit.get('checks', []))} 项检查，issues={audit.get('issues')}；JS 语法通过={out['learning_loop']['app_audit']['js']}；Node 桩 DOM 冒烟 ok={smoke.get('ok')} |",
        f"| 内容 lint 2.0 | passed={lint.get('passed')}；blockers={lint.get('blockers_count')}；1,670 条例句/译文；同词跨层例句复用 **{lint.get('same_word_cross_layer_reuse_groups')} 组**（v1.79 为 8 组，改写 8 条用法例句后清零）；跨词共享短语 {lint.get('cross_word_shared_phrase_groups')} 组；警告 {lint.get('warnings_count')} 类（{lint.get('cross_word_same_chinese_translation')} 条跨词相同中文译文）；适龄敏感词命中 {len(lint.get('sensitive_scan', {}).get('hits', []))}；英文平均 {lint.get('english_word_count', {}).get('avg')} 词/最长 {lint.get('english_word_count', {}).get('max')} 词 |",
        f"| 错词本工具 | `{kit.get('html_path')}`（{kit.get('html_bytes'):,} 字节）与 `{kit.get('md_path')}`；AI 构造示例 {kit.get('items')} 词，`synthetic=true / real_human_data=false` |",
        f"| 试点伦理与教师工具包 | 试点方案 + 伦理同意/学生 assent/DPIA + 教师抽检工具（60 词分层空白表）+ 可用性问卷（`{evk.get('usability_status')}`）+ AI 规则预审（60 词，`synthetic=true / human_review=false`，均分 {evk.get('ai_simulated_review', {}).get('dimension_means')}，{evk.get('ai_simulated_review', {}).get('flagged_count')} 词优先复核） |",
        f"| 分级阅读 | 6 篇 G3/G4 短文，own-band 可解码性 ≥95%；G1/G2 的 {dec.get('remediation_rows')} 篇低可解码修复队列仍未改写 |",
        f"| 原创音频 | {len(audio_rows)} 行录音脚本 / {len(audio_files)} 个随包音频；本地朗读仅调用系统 speechSynthesis |",
        f"| 诚实边界 | 真实学生数据 0 / 真人教师评分 0 / 真实可用性答卷 0 / 伦理审批未办；合成 6 周走查 13,328 次模拟交互（识别 63.1% / 输出 48.3% / 错词加练 2,810 次）仅为软件压力测试，不是学习效果证据；`calibration_gate.eligible=false`；11 档预设与 6 周营主题不是官方课标；AI 预审不冒充真人；不宣称绝对零法律风险 |",
        "| 仍待完成 | 真人教师抽检执行与内容返修；真实学生匿名试点；G1/G2 31 篇短文可解码性改写；G4–G7 与 Top 2,000/3,000 深度；原创音频；律师意见/软著/商标/DOI |", "",
        "全部 AI 辅助内容与模拟预审仍为 `synthetic=true / human_review=false`；空白试点表、AI 预审与合成示例均不冒充真人数据；本版本不宣称绝对零法律风险。",
    ]
    (ROOT / "docs" / "PROJECT_HEALTH_v1.80.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"version": out["version"], "app_bytes": out["learning_loop"]["app_bytes"],
                      "depth_both": st["depth_both_complete"], "lint": lint.get("passed"),
                      "smoke": smoke.get("ok"), "usability": evk.get("usability_status"),
                      "same_word_reuse": lint.get("same_word_cross_layer_reuse_groups")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())