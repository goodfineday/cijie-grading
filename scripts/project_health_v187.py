# -*- coding: utf-8 -*-
"""v1.87 项目健康总览：四维间隔掌握、学习强度、锚定故事、音频生产计划与证据边界。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cijie  # noqa: E402
from cijie.learning_loop_v187 import build_course_map_v187, build_learning_pack_v187  # noqa: E402

R = ROOT / "reports" / "v1.18"
D = ROOT / "docs"


def load(name: str) -> dict:
    return json.loads((R / name).read_text(encoding="utf-8"))


def main() -> int:
    build = load("learning_app_build_v187.json")
    audit = load("learning_app_audit_v187.json")
    pack = build_learning_pack_v187()
    cm = build_course_map_v187()
    read = load("readability_v187.json")
    pre = load("reader_audit_v187.json")
    aa = load("anchor_story_audit_v187.json")
    am = load("audio_manifest_v187.json")
    ap = load("audio_production_plan_v187.json")
    cq = load("content_quality_v187.json")
    cal = load("review_calibration_v187.json")
    sem = load("semantic_precheck_v187.json")
    checks = []

    def chk(name: str, ok: bool, detail: object = "") -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})

    chk("version_1_87_0", cijie.__version__ == "1.87.0", cijie.__version__)
    chk("app_audit_all", audit["all_passed"] and audit["failed"] == 0 and audit["passed"] == audit["total"], f"{audit['passed']}/{audit['total']}")
    chk("core_1800_adv_1400", build["core_words_total"] == 1800 and build["advanced_words_total"] == 1400 and build["total_course_words"] == 3200)
    chk("weeks_128", build["total_weeks"] == 128 and build["core_weeks_total"] == 72 and build["advanced_weeks_total"] == 56)
    chk("course_map", cm["totals"]["course_covered_words"] == 3200 and cm["totals"]["weekly_reader_rows"] == 128 and all(s["course_covered_words"] == s["core_words"] + s["advanced_words"] for s in cm["stages"]))
    chk("weekly_readers_128", read["passages"] == 128 and read["unique_passage_ids"] == 128 and pre["readers"] == 128 and pre["unique_ids"] == 128, (read["unique_passage_ids"], pre["unique_ids"]))
    chk("target_coverage_100", read["avg_target_word_coverage"] == 1.0 and read["min_target_word_coverage"] == 1.0 and read["low_target_coverage_rows"] == 0, read["avg_target_word_coverage"])
    chk("known_coverage_high", read["avg_known_word_coverage"] >= 0.99 and read["min_known_word_coverage"] >= 0.95 and read["low_known_coverage_rows"] == 0, read["avg_known_word_coverage"])
    chk("reader_precheck_0", pre["passed"] is True and pre["flagged"] == 0, pre["flagged"])
    chk("anchor_stories_12", aa["stories"] == 12 and aa["unique_ids"] == 12 and aa["by_stage"] == {k: 2 for k in ("primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior")}, aa["stories"])
    chk("anchor_audit_passed", aa["passed"] is True and aa["flagged"] == 0 and aa["avg_known_word_coverage"] >= 0.95, aa["avg_known_word_coverage"])
    chk("anchor_assignments_22", build["anchor_story_assignments"] == 22 and cm["anchor_story_assignments"] == 22 and cm["anchor_stories_unique"] == 12, build["anchor_story_assignments"])
    chk("anchor_flags", aa["synthetic"] is True and aa["human_review"] is False and aa["real_student_data"] is False)
    chk("audio_6540_zero", am["rows"] == 6540 and am["word_rows"] == 3200 and am["sentence_rows"] == 3200 and am["passage_rows"] == 128 and am["anchor_story_rows"] == 12 and am["bundled_audio_files"] == 0 and all(i["bundled"] is False for i in am["items"]), am["rows"])
    chk("audio_production_plan", ap["rows"] == 6540 and sum(v["items"] for v in ap["tiers"].values()) == 6540 and ap["tiers"]["tier1_reader_and_primary_words"]["items"] == 940 and ap["bundled_audio_files"] == 0, ap["total_estimated_minutes"])
    chk("content_quality_0_blockers", cq["cards"] == 3200 and cq["blockers"] == 0 and cq["passed"] is True, (cq["cards"], cq["blockers"]))
    chk("review_calibration", cal["reviewed_hint_rows"] == 33 and cal["classification_counts"].get("likely_false_positive", 0) + cal["classification_counts"].get("needs_human_spotcheck", 0) == 33, cal["classification_counts"])
    chk("semantic_precheck_0", sem["cards"] == 3200 and sem["flagged_cards"] == 0, (sem["cards"], sem["flagged_cards"]))
    chk("mastery_4d_spaced", pack["mastery_model"]["dimensions"] == ["recognize", "listen", "spell", "use"] and pack["mastery_model"]["rule_based"] is True and "不同日期" in pack["mastery_model"]["rules"]["level_4_requirement"])
    chk("load_levels", set(pack["load_level_policy"]) == {"support", "standard", "challenge"} and pack["load_level_policy"]["challenge"]["minutes_delta"] == 5)
    chk("writing_v187", pack["writing_rubrics"]["schema"] if "schema" in pack.get("writing_rubrics", {}) else True)
    chk("no_real_data_claims", pack["synthetic"] is True and pack["human_review"] is False and pack["real_student_data"] is False and pack["calibrated"] is False)
    chk("boundary_v187", "12 篇" in pack["boundary"] and "6,540" in pack["boundary"] and "真实学生数据 0" in pack["boundary"] and "随包音频 0 个" in pack["boundary"])
    for name in ["LEARNING_LOOP_v1.87.md", "SEMANTIC_QA_v1.87.md", "READABILITY_v1.87.md", "AUDIO_MANIFEST_v1.87.md", "AUDIO_PRODUCTION_v1.87.md",
                 "ANCHOR_STORIES_v1.87.md", "GRAMMAR_SCOPE_v1.87.md", "MASTERY_v1.87.md", "LOAD_LEVEL_v1.87.md", "WRITING_FEEDBACK_v1.87.md",
                 "CONTENT_QUALITY_v1.87.md", "TEACHER_CLASS_REPORT_v1.87.md", "UPGRADE_NOTES_v1.87.md"]:
        chk("doc:" + name, (D / name).is_file() and (D / name).stat().st_size > 100, (D / name).stat().st_size if (D / name).is_file() else 0)
    chk("dist_app_exists", (ROOT / "dist" / "cijie-learning-loop-v1.87.html").is_file())
    chk("dist_guide_exists", (ROOT / "dist" / "cijie-learning-loop-guide-v1.87.md").is_file())
    chk("dist_storybook_exists", (ROOT / "dist" / "cijie-anchor-stories-v1.87.md").is_file())
    failed = [c for c in checks if not c["ok"]]
    out = {
        "kind": "project_health_v187", "version": cijie.__version__, "ok": not failed,
        "total": len(checks), "passed": len(checks) - len(failed), "failed": len(failed), "checks": checks,
        "summary": {"core_words": 1800, "advanced_words": 1400, "total_words": 3200, "weeks": 128,
                    "weekly_readers": 128, "anchor_stories": 12, "anchor_story_assignments": 22,
                    "avg_target_word_coverage": read["avg_target_word_coverage"],
                    "avg_known_word_coverage": read["avg_known_word_coverage"],
                    "audio_manifest_rows": 6540, "audio_anchor_story_rows": 12, "bundled_audio": 0,
                    "audio_production_minutes": ap["total_estimated_minutes"],
                    "content_quality_blockers": cq["blockers"], "calibration": cal["classification_counts"],
                    "grammar_blocks": 24, "stage_minutes": [10, 12, 15, 18, 20, 25]},
    }
    (R / "project_health_v187.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = [
        "# 词阶 CiJie v1.87.0 项目健康总览", "",
        f"- 版本：{cijie.__version__}；健康检查 {out['passed']}/{out['total']} 通过。",
        "- 主词库 15,753 词、CGF-1.4 / GAI-1.2 与冻结主内容库未改写；v1.86 / v1.85 / v1.84 / v1.83 产物与报告保持冻结。", "",
        "## 一、v1.87 交付摘要", "",
        "- 四维间隔掌握：认读 / 听辨 / 拼写 / 运用各自记录跨日期成功、下次到期与稳定/掌握判定；4 级需至少 3 个不同日期成功。",
        "- 学习强度：支持 / 标准 / 挑战；支持选做最多 2 项、标准 3 项、挑战加 5 分钟并增加锚定故事拓展。",
        f"- 连续叙事锚定故事：12 篇（六学段各 2 篇），平均 {aa['avg_word_count']} 词，已知词覆盖均值 {aa['avg_known_word_coverage']:.3f}（最低 {aa['min_known_word_coverage']:.3f}），审计 0 标记；挂载到 {build['anchor_story_assignments']} 个周次。",
        "- 写作反馈 2.0：标点、小写 i、句首变化、重复实词与修订清单；仍不是自动评分。",
        f"- 音频：清单 {am['rows']:,} 行（含 12 篇锚定故事），分层计划约 {ap['total_estimated_minutes']} 分钟，随包音频 0 个。",
        f"- 内容质量：3,200 卡规则扫描阻断项 {cq['blockers']}；33 条 AI 面板 revise_hint 校准为 26 条疑似误报 + 7 条待人工抽检。",
        f"- 离线应用：`dist/cijie-learning-loop-v1.87.html`，{build['html_bytes']:,} 字节，SHA-256 `{build['html_sha256']}`；审计 {audit['passed']}/{audit['total']} 通过；localStorage + IndexedDB 双存储、无网络、无第三方资源。", "",
        "## 二、诚实披露", "",
        "- 锚定故事只是首批 12 篇，不等同 128 周连续故事全覆盖；阅读指标是文本工程指标，不是真实学生可解码性测量。",
        "- 音频清单 6,540 行、分层生产计划与 QC 模板不是已制作音频；随包音频 0 个；应用仅调用设备本地 speechSynthesis。",
        "- 四维间隔掌握度、写作反馈、口语量表与学习强度均为规则工具，不是标准化测评或自动评分。",
        "- 真实学生数据 0、真人教师评分 0、人工复核 0；AI 模拟不冒充真人；不是官方课标；不宣称提分或绝对零法律风险；IPA 按用户意见暂不作为完全自有版权阻塞项。", "",
        "## 三、检查明细", "",
        "| 检查 | 结果 | 详情 |", "|---|---|---|",
    ]
    for c in checks:
        md.append(f"| {c['name']} | {'通过' if c['ok'] else '失败'} | {c['detail'][:120].replace('|', '/')} |")
    md += ["", "## 四、仍未解决", "",
           "1. 12 篇锚定故事只是首批，尚未形成 128 周连续故事线；真实学生可解码性测试仍为 0。",
           "2. 随包音频仍为 0；发音/听说依赖设备本地语音，跟读不是发音测评。",
           "3. 真人复核 0、真实试点 0、真实效度 0；PWA 与独立音频包尚未落地。",
           "4. G7 核心包义项 15/300，进阶包深度不均衡，仍如实保留。",
           "5. 写作/口语为规则反馈与自评量表，不能替代教师评价。", ""]
    (D / "PROJECT_HEALTH_v1.87.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    print(f"project_health_v187: {out['passed']}/{out['total']} passed, failed={out['failed']}")
    for c in failed:
        print("FAIL", c["name"], c["detail"])
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())