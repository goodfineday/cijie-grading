# -*- coding: utf-8 -*-
"""v1.86 项目健康总览：阅读对齐、四维掌握、学段限时、规则反馈与证据边界。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cijie  # noqa: E402
from cijie.learning_loop_v186 import build_course_map_v186, build_learning_pack_v186, build_grammar_scope_v186  # noqa: E402

R = ROOT / "reports" / "v1.18"
D = ROOT / "docs"


def load(name: str) -> dict:
    return json.loads((R / name).read_text(encoding="utf-8"))


def main() -> int:
    build = load("learning_app_build_v186.json")
    audit = load("learning_app_audit_v186.json")
    pack = build_learning_pack_v186()
    cm = build_course_map_v186()
    read = load("readability_v186.json")
    pre = load("reader_audit_v186.json")
    am = load("audio_manifest_v186.json")
    sem = load("semantic_precheck_v186.json")
    checks = []

    def chk(name: str, ok: bool, detail: object = "") -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})

    chk("version_1_86_0", cijie.__version__ == "1.86.0", cijie.__version__)
    chk("app_audit_all", audit["all_passed"] and audit["failed"] == 0 and audit["passed"] == audit["total"], f"{audit['passed']}/{audit['total']}")
    chk("core_1800_adv_1400", build["core_words_total"] == 1800 and build["advanced_words_total"] == 1400 and build["total_course_words"] == 3200)
    chk("weeks_128", build["total_weeks"] == 128 and build["core_weeks_total"] == 72 and build["advanced_weeks_total"] == 56)
    chk("course_map", cm["totals"]["course_covered_words"] == 3200 and cm["totals"]["weekly_reader_rows"] == 128 and all(s["course_covered_words"] == s["core_words"] + s["advanced_words"] for s in cm["stages"]))
    chk("weekly_readers_128", read["passages"] == 128 and read["unique_passage_ids"] == 128 and pre["readers"] == 128 and pre["unique_ids"] == 128, (read["unique_passage_ids"], pre["unique_ids"]))
    chk("target_coverage_100", read["avg_target_word_coverage"] == 1.0 and read["min_target_word_coverage"] == 1.0 and read["low_target_coverage_rows"] == 0, read["avg_target_word_coverage"])
    chk("known_coverage_high", read["avg_known_word_coverage"] >= 0.99 and read["min_known_word_coverage"] >= 0.95 and read["low_known_coverage_rows"] == 0, read["avg_known_word_coverage"])
    chk("target_density", 0.10 <= read["avg_target_token_density"] <= 0.25, read["avg_target_token_density"])
    chk("reader_precheck_0", pre["passed"] is True and pre["flagged"] == 0, pre["flagged"])
    chk("grammar_blocks_24", build_grammar_scope_v186()["total_blocks"] == 24 and build["grammar_scope_blocks"] == 24)
    chk("stage_task_plan", [build["stage_task_plan"][k]["minutes"] for k in ("primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior")] == [10, 12, 15, 18, 20, 25])
    chk("mastery_4d", pack["mastery_model"]["dimensions"] == ["recognize", "listen", "spell", "use"] and pack["mastery_model"]["rule_based"] is True)
    chk("semantic_precheck_0", sem["cards"] == 3200 and sem["flagged_cards"] == 0, (sem["cards"], sem["flagged_cards"]))
    chk("audio_6528_zero", am["rows"] == 6528 and am["word_rows"] == 3200 and am["sentence_rows"] == 3200 and am["passage_rows"] == 128 and am["bundled_audio_files"] == 0 and all(i["bundled"] is False for i in am["items"]), am["rows"])
    chk("no_real_data_claims", pack["synthetic"] is True and pack["human_review"] is False and pack["real_student_data"] is False and pack["calibrated"] is False)
    chk("boundary_v186", "不是连续叙事故事" in pack["boundary"] and "真实学生数据 0" in pack["boundary"] and "随包音频 0 个" in pack["boundary"])
    for name in ["LEARNING_LOOP_v1.86.md", "SEMANTIC_QA_v1.86.md", "READABILITY_v1.86.md", "AUDIO_MANIFEST_v1.86.md", "GRAMMAR_SCOPE_v1.86.md", "MASTERY_v1.86.md", "TEACHER_CLASS_REPORT_v1.86.md", "UPGRADE_NOTES_v1.86.md"]:
        chk("doc:" + name, (D / name).is_file() and (D / name).stat().st_size > 200, (D / name).stat().st_size if (D / name).is_file() else 0)
    chk("dist_app_exists", (ROOT / "dist" / "cijie-learning-loop-v1.86.html").is_file())
    chk("dist_guide_exists", (ROOT / "dist" / "cijie-learning-loop-guide-v1.86.md").is_file())
    failed = [c for c in checks if not c["ok"]]
    out = {
        "kind": "project_health_v186", "version": cijie.__version__, "ok": not failed,
        "total": len(checks), "passed": len(checks) - len(failed), "failed": len(failed), "checks": checks,
        "summary": {"core_words": 1800, "advanced_words": 1400, "total_words": 3200, "weeks": 128,
                    "weekly_readers": 128, "avg_target_word_coverage": read["avg_target_word_coverage"],
                    "avg_known_word_coverage": read["avg_known_word_coverage"], "avg_target_token_density": read["avg_target_token_density"],
                    "avg_word_count": read["avg_word_count"], "audio_manifest_rows": 6528, "bundled_audio": 0,
                    "grammar_blocks": 24, "stage_minutes": [10, 12, 15, 18, 20, 25]},
    }
    (R / "project_health_v186.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = [
        "# 词阶 CiJie v1.86.0 项目健康总览", "",
        f"- 版本：{cijie.__version__}；健康检查 {out['passed']}/{out['total']} 通过。",
        "- 主词库 15,753 词、CGF-1.4 / GAI-1.2 与冻结主内容库未改写；v1.85 产物与报告保持冻结。", "",
        "## 一、v1.86 交付摘要", "",
        "- 阅读对齐：128 周各 1 篇独立「词境读本」（本周 25 个目标词原创语境句，按 5 个学习日分组）；原分级故事保留为拓展故事阅读。",
        f"- 阅读画像：目标词覆盖 {read['avg_target_word_coverage']:.3f}（最低 {read['min_target_word_coverage']:.3f}），词形还原后已知词覆盖 {read['avg_known_word_coverage']:.3f}（最低 {read['min_known_word_coverage']:.3f}），平均 {read['avg_word_count']} 词，目标词 token 密度 {read['avg_target_token_density']:.3f}；低目标覆盖 {read['low_target_coverage_rows']} 行、低已知覆盖 {read['low_known_coverage_rows']} 行。",
        "- 四维掌握度：认读 / 听辨 / 拼写 / 运用；输出词与认读词分层（小学低/中 12 个输出词，其余 15 个）。",
        "- 学段限时每日计划：10 / 12 / 15 / 18 / 20 / 25 分钟，核心任务之外列选做；Python 与离线应用均按学段筛选。",
        "- 语法—功能主线：24 个板块，每周附句型任务；写作规则反馈（不是评分）+ 写作四维量表 + 口语四维量表。",
        f"- 离线应用：`dist/cijie-learning-loop-v1.86.html`，{build['html_bytes']:,} 字节，SHA-256 `{build['html_sha256']}`；审计 {audit['passed']}/{audit['total']} 通过；无网络、无第三方资源。", "",
        "## 二、诚实披露", "",
        "- 词境读本是原创例句串联与分组，不是连续叙事故事；阅读指标是文本工程指标，不是真实学生可解码性测量。",
        "- 音频清单 6,528 行（单词 3,200 + 例句 3,200 + 读本朗读脚本 128），随包音频 0 个；应用仅调用设备本地 speechSynthesis。",
        "- 四维掌握度、写作规则反馈与口语量表均为规则工具，不是标准化测评或自动评分。",
        "- 真实学生数据 0、真人教师评分 0、人工复核 0；AI 模拟不冒充真人；不是官方课标；不宣称提分或绝对零法律风险；IPA 按用户意见暂不作为完全自有版权阻塞项。", "",
        "## 三、检查明细", "",
        "| 检查 | 结果 | 详情 |", "|---|---|---|",
    ]
    for c in checks:
        md.append(f"| {c['name']} | {'通过' if c['ok'] else '失败'} | {c['detail'][:120].replace('|', '/')} |")
    md += ["", "## 四、仍未解决", "",
           "1. 128 篇词境读本虽解决目标词复现，但不是连续叙事阅读；下一步需要原创连续故事与读本并行，并做真实学生可解码性测试。",
           "2. 音频仍为 0 个随包文件；发音/听说依赖设备本地语音，跟读不是发音测评。",
           "3. 真人复核 0、真实试点 0、真实效度 0；高中 300 词拓展包、学段独立拓展包、PWA/IndexedDB 尚未落地。",
           "4. G7 核心包义项 15/300，进阶包深度不均衡，仍如实保留。",
           "5. 写作/口语为规则反馈与自评量表，不能替代教师评价。", ""]
    (D / "PROJECT_HEALTH_v1.86.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    print(f"project_health_v186: {out['passed']}/{out['total']} passed, failed={out['failed']}")
    for c in failed:
        print("FAIL", c["name"], c["detail"])
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())