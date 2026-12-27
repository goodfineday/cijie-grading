"""v1.79 项目健康总览：300 词双层深度 300/300、输出练习、6 周衔接营、离线应用、质量 lint 与证据边界。"""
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
    from cijie.learning_loop_v179 import (
        APP_STATE_SCHEMA,
        CAMP_PLAN_SCHEMA,
        CAMP_SUMMARY_SCHEMA,
        DEPTH_A_SCHEMA,
        MASTERY_SCHEMA,
        PRODUCTION_SCHEMA,
    )

    base = _j("project_health_v178.json")
    build = _j("learning_loop_build_v179.json")
    audit = _j("learning_loop_audit_v179.json")
    smoke = _j("smoke_app_logic_v179.json")
    quality = _j("content_quality_v179.json")
    pilot = _j("real_pilot_kit_v179.json")
    walk = _j("ai_simulated_walkthrough_v179.json")
    camp = _j("camp_kit_v179.json")
    dec = _j("passage_decodability_v177.json")
    ev = evidence_profile()
    audio_rows = _tsv("reports/v1.18/audio_recording_script_v179.tsv")
    depth_rows = _tsv("reports/v1.18/depth_a_300_v179.tsv")
    audio_files = [p.name for p in (ROOT / "dist").rglob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg", ".opus", ".aac")]
    st = build["pack_stats"]

    out = {
        "version": "1.79.0",
        "package_version": cijie.__version__,
        "algorithm": {"cgf": cijie.__algorithm_version__, "framework": cijie.__framework_version__},
        "frozen_counts": base.get("frozen_counts"),
        "frozen_quality_audit": base.get("frozen_quality_audit"),
        "learning_loop": {
            "schemas": {
                "mastery": MASTERY_SCHEMA, "camp_plan": CAMP_PLAN_SCHEMA, "camp_summary": CAMP_SUMMARY_SCHEMA,
                "production": PRODUCTION_SCHEMA, "app_state": APP_STATE_SCHEMA, "depth_a": DEPTH_A_SCHEMA,
            },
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
            },
            "app_smoke": {"ok": smoke.get("ok"), "detail": smoke.get("detail")},
        },
        "content_quality": {
            "passed": quality.get("passed"), "blockers": quality.get("blockers_count"),
            "warnings": quality.get("warnings_count"), "examples_checked": quality.get("examples_checked"),
            "layer_counts": quality.get("layer_counts"),
        },
        "camp_kit": {
            "weeks": camp.get("weeks"), "days": camp.get("days"), "study_days": camp.get("study_days"),
            "html_bytes": camp.get("html_bytes"), "markdown_bytes": camp.get("markdown_bytes"),
        },
        "audio": {"script_rows": len(audio_rows), "bundled_audio_files": len(audio_files),
                  "rights_status": sorted({r.get("rights_status", "") for r in audio_rows})[:3]},
        "real_pilot": {"status": pilot.get("status"), "real_human_data": pilot.get("real_human_data", False),
                       "form_a": pilot.get("form_a_items"), "form_b": pilot.get("form_b_items"),
                       "overlap": pilot.get("form_word_overlap")},
        "synthetic_walkthrough": {"profiles": walk.get("profiles"), "bands": walk.get("start_band_distribution"),
                                   "interactions": walk.get("total_simulated_interactions"),
                                   "recognition_interactions": walk.get("total_recognition_interactions"),
                                   "production_interactions": walk.get("total_production_interactions"),
                                   "extra_review_items": walk.get("total_extra_review_items"),
                                   "empty_days": walk.get("empty_plan_days_total"),
                                   "synthetic": True, "not_learning_effect_evidence": True},
        "known_gaps": {
            "decodability_remediation_rows": dec.get("remediation_rows"),
            "g1_mean_own_coverage_pct": dec.get("by_grade", {}).get("G1", {}).get("mean_own_coverage_pct"),
            "same_word_cross_layer_example_reuse_groups": len(quality.get("reuse_same_word_groups", [])) or quality.get("warnings_count"),
            "g4_g7_and_top2000_depth_remaining": True,
            "real_student_data": 0, "real_teacher_ratings": 0,
            "original_audio_files": 0, "legal_registration_done": False,
        },
        "evidence_profile": ev,
    }
    (REP / "project_health_v179.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    md = [
        "# 词阶 CiJie 项目健康总览（v1.79）", "",
        f"> 版本 {cijie.__version__}；算法冻结 {cijie.__algorithm_version__} / {cijie.__framework_version__}；主词库 15,753 词；证据级别 `{ev['evidence_level']}`，`human_reviewed={ev['human_reviewed']}`，`calibrated={ev['calibrated']}`，`real_student_data={ev['real_student_data']}`。", "",
        "| 维度 | 状态 |", "|---|---|",
        "| 冻结内容总量 | 核心 15,753 / 用法 3,145 / 义项短语 4,535（1,921 + 2,614）/ 短文 91 / 话题索引 9,314 行（未修改主库） |",
        "| 300 词深度样板 | 名词 140 / 动词 90 / 形容词 70；G1 115 / G2 80 / G3 101 / G4 4；核心/译文/用法/词义题/完形题均 300/300 |",
        f"| 双层深度（v1.79 重点） | 义项 + 短语完整 **{st['depth_both_complete']}/300（{st['depth_both_complete_pct']}%）**，较 v1.78 的 242/300 提升 58 词；新增 58 条学习端补充条目（28 条义项 + 30 条短语），主内容库不变；义项 {st['with_sense']}/300、短语 {st['with_phrase']}/300 |",
        f"| 输出练习 | 拼写输出 {st['with_production_spell']}/300；中译英自评 {st['with_production_zh']}/300；全部 300 词带 `quiz_spell` 与 `quiz_zh` |",
        f"| 学习机制 2.0 | 5 级透明掌握度（未接触/见过/能辨认/能拼写/已掌握）、错词加练（`lapses>0 && stage<4`，最多 6 个/天）、6 周 42 天衔接营（36 个学习日 + 6 个周复盘日，每学习日 8–9 个新词，复盘日 0 新词） |",
        f"| 离线学习应用 | `{build.get('html_path')}`，{build.get('html_bytes'):,} 字节；SHA-256 `{build.get('html_sha256')}`；无网络、无第三方资源、0 内嵌音频 |",
        f"| 学习应用审计 | passed={audit.get('passed')}，{len(audit.get('checks', []))} 项检查，issues={audit.get('issues')}；JS 语法通过={out['learning_loop']['app_audit']['js']}；Node 桩 DOM 逻辑冒烟 ok={smoke.get('ok')} |",
        f"| 内容质量 lint | passed={quality.get('passed')}；blockers={quality.get('blockers_count')}；警告 {quality.get('warnings_count')} 类（同词跨层例句复用 8 组，不阻断）；检查 {quality.get('examples_checked')} 条例句与 {quality.get('layer_counts', {}).get('senses')} 条义项 / {quality.get('layer_counts', {}).get('phrases')} 条短语 |",
        f"| 6 周衔接营打印包 | `dist/cijie-v1.79-six-week-camp.html`（{camp.get('html_bytes'):,} 字节）与 `docs/SIX_WEEK_CAMP_v1.79.md`（{camp.get('markdown_bytes'):,} 字节）；含 42 天日程、6 周词表、家长一页纸、教师说明与空白周复盘表 |",
        f"| 分级阅读 | 6 篇 G3/G4 短文，全部 own-band 可解码性 ≥95%；G1/G2 的 {dec.get('remediation_rows')} 篇低可解码修复队列仍未改写 |",
        f"| 原创音频 | {len(audio_rows)} 行录音脚本 / {len(audio_files)} 个随包音频；本地朗读仅调用系统 speechSynthesis |",
        f"| 真人试点工具包 | status=`{pilot.get('status')}`；A 卷 {pilot.get('form_a_items')} 题 / B 卷 {pilot.get('form_b_items')} 题；词重叠 {len(pilot.get('form_word_overlap', []))}；0 条真人数据 |",
        f"| 合成 6 周营走查 | {walk.get('profiles')} 个虚构画像、{walk.get('total_simulated_interactions'):,} 次模拟交互（识别 {walk.get('total_recognition_interactions'):,} + 输出 {walk.get('total_production_interactions'):,}）、{walk.get('total_extra_review_items'):,} 次错词加练、{walk.get('empty_plan_days_total')} 空白天；仅为软件压力测试，不是学习效果证据 |",
        "| 真人证据边界 | 真人教师评分 0 / 真实学生数据 0 / 伦理审批未办；`calibration_gate.eligible=false`；11 档预设不是官方课标 |",
        "| 仍待完成 | G4–G7 与 Top 2,000/3,000 深度、G1/G2 31 篇短文可解码性改写、原创音频、真人内容复核与真实试点、律师意见/软著/商标/DOI |", "",
        "全部 AI 辅助内容与模拟审校仍为 `synthetic=true / human_review=false`；空白试点表与合成走查均不冒充真人数据；本版本不宣称绝对零法律风险。",
    ]
    (ROOT / "docs" / "PROJECT_HEALTH_v1.79.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"version": out["version"], "app_bytes": out["learning_loop"]["app_bytes"],
                      "depth_both": st["depth_both_complete"], "quality": quality.get("passed"),
                      "smoke": smoke.get("ok"), "pilot": out["real_pilot"]["status"],
                      "walk_interactions": out["synthetic_walkthrough"]["interactions"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())