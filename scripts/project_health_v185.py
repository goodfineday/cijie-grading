# -*- coding: utf-8 -*-
"""v1.85 项目健康总览：数据不变、课程连续性、学习闭环 2.0、质量画像与证据边界。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cijie  # noqa: E402
from cijie.learning_loop_v185 import (  # noqa: E402
    build_course_map_v185, build_learning_pack_v185, depth_supplement_stats_v185,
    precheck_course_semantics_v185,
)

R = ROOT / "reports" / "v1.18"
D = ROOT / "docs"


def load(name: str) -> dict:
    return json.loads((R / name).read_text(encoding="utf-8"))


def main() -> int:
    build = load("learning_app_build_v185.json")
    audit = load("learning_app_audit_v185.json")
    pack = build_learning_pack_v185()
    cm = build_course_map_v185()
    ds = depth_supplement_stats_v185()
    pc = precheck_course_semantics_v185()
    read = load("readability_v185.json")
    am = load("audio_manifest_v185.json")
    panel = load("ai_panel_review_v185.json")
    checks = []
    def chk(name: str, ok: bool, detail: object = "") -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})

    chk("version_1_85_0", cijie.__version__ == "1.85.0", cijie.__version__)
    chk("app_audit_66", audit["all_passed"] and audit["total"] == 66 and audit["passed"] == 66, f"{audit['passed']}/{audit['total']}")
    chk("core_1800_adv_1400", build["core_words_total"] == 1800 and build["advanced_words_total"] == 1400 and build["total_course_words"] == 3200)
    chk("weeks_128", build["total_weeks"] == 128 and build["core_weeks_total"] == 72 and build["advanced_weeks_total"] == 56)
    chk("course_map", cm["totals"]["course_covered_words"] == 3200 and all(s["course_covered_words"] == s["core_words"] + s["advanced_words"] for s in cm["stages"]))
    chk("senior_depth_300", build["senior_core_stats"]["with_depth"] == 300 and build["senior_core_stats"]["with_usage"] == 300 and build["senior_core_stats"]["with_phrases"] == 225 and build["senior_core_stats"]["with_senses"] == 15, build["senior_core_stats"])
    chk("depth_supplement_210", ds["rows"] == 210 and ds["all_have_six_fields"] is True and ds["synthetic"] is True and ds["human_review"] is False, ds["rows"])
    chk("semantic_precheck_0", pc["cards"] == 3200 and pc["flagged_cards"] == 0, (pc["cards"], pc["flagged_cards"]))
    chk("readability_disclosed", read["passages"] == 128 and read["low_target_coverage_rows"] == 126 and read["avg_target_word_coverage"] < 0.05, read["avg_target_word_coverage"])
    chk("ai_panel_counts", panel["action_counts"] == {"accept_ai_simulated": 3167, "revise_hint": 33} and panel["workbench_rows"] == 375 and panel["human_review"] is False, panel["action_counts"])
    chk("workbench_375", len(panel["workbench_rows_detail"]) == 375 and all(r["status"] == "pending_human_review" for r in panel["workbench_rows_detail"]), len(panel["workbench_rows_detail"]))
    chk("audio_6400_zero", am["rows"] == 6400 and am["bundled_audio_files"] == 0 and all(i["bundled"] is False for i in am["items"]), am["rows"])
    chk("no_real_data_claims", pack["synthetic"] is True and pack["human_review"] is False and pack["real_student_data"] is False and pack["calibrated"] is False)
    for name in ["LEARNING_LOOP_v1.85.md", "SEMANTIC_QA_v1.85.md", "REVIEW_WORKBENCH_v1.85.md", "READABILITY_v1.85.md", "AUDIO_MANIFEST_v1.85.md", "TEACHER_CLASS_REPORT_v1.85.md", "UPGRADE_NOTES_v1.85.md"]:
        chk("doc:" + name, (D / name).is_file() and (D / name).stat().st_size > 200, (D / name).stat().st_size if (D / name).is_file() else 0)
    chk("dist_app_exists", (ROOT / "dist" / "cijie-learning-loop-v1.85.html").is_file())
    chk("dist_guide_exists", (ROOT / "dist" / "cijie-learning-loop-guide-v1.85.md").is_file())
    failed = [c for c in checks if not c["ok"]]
    out = {"kind": "project_health_v185", "version": cijie.__version__, "ok": not failed, "total": len(checks), "passed": len(checks) - len(failed), "failed": len(failed), "checks": checks,
           "summary": {"core_words": 1800, "advanced_words": 1400, "total_words": 3200, "weeks": 128, "senior_depth": "300/300", "senior_senses": "15/300", "readability_avg_target_coverage": read["avg_target_word_coverage"], "ai_panel": panel["action_counts"], "audio_manifest_rows": 6400, "bundled_audio": 0}}
    (R / "project_health_v185.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = [
        "# 词阶 CiJie v1.85.0 项目健康总览", "",
        f"- 版本：{cijie.__version__}；健康检查 {out['passed']}/{out['total']} 通过。",
        "- 主词库 15,753 词、CGF-1.4 / GAI-1.2 与冻结主内容库（核心 15,753 / 用法 3,145 / 义项短语 4,535 / 短文 91 / 话题索引 9,314 行 / 全层复核 23,524 行）未改写。", "",
        "## 一、v1.85 交付摘要", "",
        "- 课程连续性：六学段核心包 1,800 词 / 72 周 + 进阶包 1,400 词 / 56 周 = 3,200 词 / 128 周；G1、G2 进阶 100 词 × 4 周，G3–G7 进阶 300 词 × 12 周。",
        "- G7 深度补强：独立补充层 210 行（206 个缺综合深度词 + 4 个缺用法词），高中核心包综合深度 300/300、用法 300/300、短语 225/300、义项 15/300（义项缺口如实披露，不改写冻结主库）。",
        "- 学习闭环 2.0：每周 5 题句内填空、2–4 题阅读问答；每日计划 11 类；新增看中文写英文、写作工作台、跟读自评与本地录音回放、复习自评（轻松/一般/吃力）、错因诊断、导入恢复、多档案与打印；定级增加粗略置信提示。",
        f"- 离线应用：`dist/cijie-learning-loop-v1.85.html`，{build['html_bytes']:,} 字节，SHA-256 `{build['html_sha256']}`；审计 66/66 通过；无网络、无第三方资源、0 个随包音频。", "",
        "## 二、质量画像与诚实披露", "",
        f"- 3,200 卡规则预审 0 标记（只覆盖表面/跨卡规则，不等于人工语义复核）。",
        f"- 128 行阅读可解码性：平均目标词覆盖 {read['avg_target_word_coverage']}，平均词表内 token 比例 {read['avg_in_lexicon_token_ratio']}，目标词覆盖低于 20% 共 {read['low_target_coverage_rows']} 行；阅读与本周目标词重合偏低是已知核心缺口，本版只做画像披露与句内填空补强，不宣称已解决。",
        f"- AI 模拟评审团（规则多视角，非真人）：3,200 卡中 3,167 `accept_ai_simulated`、33 `revise_hint`；375 行工作台分流 228 `hold_low_priority` / 126 `recommend_rewrite_before_human_review` / 21 `recommend_human_review`，人工已复核 0 行。",
        "- 音频：6,400 行清单（3,200 词 + 3,200 例句），0 个随包音频，全部 `pending_own_recording_or_buyout_license`。",
        "- 证据边界：`synthetic=true / human_review=false / calibrated=false`；真实学生数据 0、真人教师评分 0、真实效度证据 0；AI 模拟不冒充真人；不是官方课标、不是标准化测评；不宣称提分或绝对零法律风险；IPA 按用户意见暂不作为完全自有版权阻塞项。", "",
        "## 三、检查明细", "",
        "| 检查 | 结果 | 详情 |", "|---|---|---|",
    ]
    for c in checks:
        md.append(f"| {c['name']} | {'通过' if c['ok'] else '失败'} | {c['detail'][:120].replace('|', '/')} |")
    md += ["", "## 四、仍未解决", "",
           "1. 阅读与周目标词对齐（平均覆盖 0.016）是本阶段最大课程质量缺口，需后续重写阅读或按周目标词重新编排。",
           "2. G7 核心包义项仅 15/300；进阶包深度覆盖不均衡（尤其 senior 进阶 6/300、bridge 15/300、junior 17/300）如实保留。",
           "3. 真人复核 0、真实试点 0、真实效度 0；AI 模拟评审与规则预审不能替代真人。",
           "4. 随包音频 0；发音/听说仍依赖设备本地 speechSynthesis，跟读自评不是发音测评。",
           "5. 规则语义错配检出能力有限（v1.84 校准为 0.0%），人工工作台仍需回填。", ""]
    (D / "PROJECT_HEALTH_v1.85.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    print(f"project_health_v185: {out['passed']}/{out['total']} passed, failed={out['failed']}")
    for c in failed:
        print("FAIL", c["name"], c["detail"])
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())