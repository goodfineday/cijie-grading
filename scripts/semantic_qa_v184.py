# -*- coding: utf-8 -*-
"""v1.84 语义质检、人工复核工作台、音频权属清单与教师班级报告样例。

全部输出明确 synthetic=true / human_review=false：规则预审不是真人评审，教师报告样例不是真实学生数据。
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cijie  # noqa: E402
from cijie.learning_loop_v183 import build_review_workbench_rows, build_semantic_regression_v183  # noqa: E402

REP = ROOT / "reports" / "v1.18"
DOCS = ROOT / "docs"


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def main() -> int:
    packs = cijie.build_course_packs_v184()
    pack = cijie.build_learning_pack_v184()
    cards = [c for code in cijie.STAGE_ORDER_V184 for c in packs[code]["cards"]]

    # 1) 1,800 张课程卡语义表面+跨卡规则预审
    sem = cijie.precheck_course_semantics_v184(packs)
    write(REP / "semantic_precheck_v184.json", json.dumps(sem, ensure_ascii=False, indent=2) + "\n")

    # 2) 420 探针回归校准（样本来自六学段 1,800 张课程卡）
    cal = build_semantic_regression_v183({"cards": cards})
    cal["schema"] = "cijie-semantic-calibration-v184-1.0"
    cal["version"] = cijie.__version__
    cal["source"] = "six_stage_course_cards_1800"
    write(REP / "semantic_calibration_v184.json", json.dumps(cal, ensure_ascii=False, indent=2) + "\n")

    # 3) 人工复核工作台：沿用 v1.82 冻结队列，全部保持 pending_human_review
    q = json.loads((REP / "content_review_queue_v182.json").read_text(encoding="utf-8"))
    with (ROOT / q["csv_path"]).open(encoding="utf-8-sig", newline="") as fh:
        queue_rows = list(csv.DictReader(fh))
    rows = build_review_workbench_rows(queue_rows)
    fields = ["queue_id", "category", "priority", "layer", "word", "issue", "en", "zh", "detail",
              "suggested_action", "source_version", "status", "ai_precheck_action", "ai_precheck_hint",
              "ai_precheck_status", "review_decision", "reviewer_role", "reviewed_at", "final_text"]
    wb_csv = REP / "review_workbench_v184.csv"
    with wb_csv.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    wb = {
        "version": cijie.__version__, "kind": "review_workbench_v184",
        "schema": "cijie-review-workbench-v184-1.0", "synthetic": True, "human_review": False,
        "rows": len(rows), "reviewed": 0, "status": "pending_human_review",
        "ai_precheck_status": "suggested_only_not_human_review",
        "course_cards_prechecked": sem["cards"], "course_cards_flagged": sem["flagged_cards"],
        "csv_path": "reports/v1.18/review_workbench_v184.csv",
        "by_category": q.get("by_category", {}),
        "boundary": "AI 只给处置建议与提示，不替代真人教师/编辑裁决；全部行保持 pending_human_review，未伪造任何复核结果。课程卡规则预审 0 标记不等于通过人工语义复核。",
    }
    write(REP / "review_workbench_v184.json", json.dumps(wb, ensure_ascii=False, indent=2) + "\n")

    # 4) 3,600 行音频生产权属清单（1,800 词 + 1,800 例句）
    am = cijie.build_audio_manifest_v184(packs)
    write(REP / "audio_manifest_v184.json", json.dumps(am, ensure_ascii=False, indent=2) + "\n")
    am_fields = ["asset_id", "stage", "kind", "text", "meaning_zh", "grade_band", "planned_filename",
                 "status", "bundled", "rights_required", "sha256"]
    with (REP / "audio_manifest_v184.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=am_fields, extrasaction="ignore")
        w.writeheader()
        for r in am.get("items", []):
            w.writerow(r)

    # 5) 合成教师班级报告样例（明确 synthetic）
    st1 = cijie.new_learning_state_v184("primary_mid", 1)
    pm_words = [c["w"] for c in packs["primary_mid"]["cards"][:6]]
    for wd, ok in ((pm_words[0], True), (pm_words[1], False), (pm_words[2], True), (pm_words[0], True), (pm_words[1], True)):
        st1 = cijie.record_practice_v184(st1, wd, ok, "dictation", "2026-12-28")
    st2 = cijie.new_learning_state_v184("senior", 1)
    sn_words = [c["w"] for c in packs["senior"]["cards"][:4]]
    for wd, ok in ((sn_words[0], True), (sn_words[1], False), (sn_words[0], True)):
        st2 = cijie.record_practice_v184(st2, wd, ok, "listen_word", "2026-12-28")
    tea = cijie.build_teacher_class_report_v184([
        {"student_id": "SYN-V184-01", "state": st1},
        {"student_id": "SYN-V184-02", "state": st2},
    ], date="2026-12-28")
    tea["synthetic"] = True
    tea["human_review"] = False
    tea["real_student_data"] = False
    tea["sample_note"] = "样例仅用于验证教师离线班级报告汇总逻辑，不是真实学生数据，不得用于真实教学判断。"
    write(REP / "teacher_class_report_sample_v184.json", json.dumps(tea, ensure_ascii=False, indent=2) + "\n")
    write(ROOT / "dist" / "cijie-teacher-class-sample-v1.84.md",
          cijie.render_teacher_class_report_markdown_v184(tea) + "\n")

    write(DOCS / "SEMANTIC_QA_v1.84.md", "\n".join([
        "# v1.84 语义质检与回归校准", "",
        "> 全部为规则/AI 合成证据（synthetic=true / human_review=false），不是真人教师评分。", "",
        f"- 语义评分表：{len(cijie.SEMANTIC_RUBRIC)} 个维度（目标词匹配、译文忠实、词性义项一致、例句自然度、适龄性）。",
        f"- 六学段 1,800 张课程卡表面+跨卡预审：检查 {sem['cards']} 卡，规则标记 {sem['flagged_cards']} 卡；代码计数 {sem['code_counts']}。",
        f"- 回归校准：{cal['total_probes']} 探针（{cal['sample_size']} 卡 × {len(cal['per_condition'])} 条件）；规则可检出召回 {cal['rule_detectable_recall']*100:.1f}%，干净误报 {cal['clean_false_positive_rate']*100:.1f}%，语义错配复制检测 {cal['semantic_swap_copy_detection_rate']*100:.1f}%。",
        f"- 已知盲区：新造语义错配（非复制）规则检出率 {cal['novel_semantic_mismatch_rule_detection']*100:.1f}%，必须由真人或语义模型复核；本版本不宣称自动语义理解已解决，也不把 0 标记当作人工通过。",
        "- 结论：规则预审用于降低人工工作量，不是真人复核的替代品，也不宣称绝对零法律风险。", ""]))

    write(DOCS / "REVIEW_WORKBENCH_v1.84.md", "\n".join([
        "# v1.84 人工复核工作台", "",
        f"- 工作台：`reports/v1.18/review_workbench_v184.csv`，共 {len(rows)} 行，全部 `pending_human_review`，已复核 0 行。",
        f"- 课程卡规则预审：1,800 张课程卡中规则标记 {sem['flagged_cards']} 张；该结果只代表表面/跨卡规则通过，不代表人工语义复核完成。",
        "- 分类：重复例句 80 / 重复译文 89 / 敏感语境 126 / 短语屈折未命中 59 / 中文含拉丁字母 21。",
        "- AI 仅提供 `ai_precheck_action` 与 `ai_precheck_hint`，状态固定 `suggested_only_not_human_review`。",
        "- 裁决列 `review_decision`、`reviewer_role`、`reviewed_at`、`final_text` 留空待真人填写；不伪造复核。",
        "- 适用对象：真人教师/编辑；建议先处理 P1 敏感语境，再处理 P2 重复与短语，最后 P3 译文润色。", ""]))

    write(DOCS / "AUDIO_MANIFEST_v1.84.md", "\n".join([
        "# v1.84 音频生产权属清单", "",
        f"- 清单：`reports/v1.18/audio_manifest_v184.csv` / `.json`，共 {am['rows']:,} 行（单词 1,800 + 例句 1,800，按六学段各 300 词）。",
        "- 每行状态：`pending_own_recording_or_buyout_license`；`bundled=false`；`sha256` 为空。",
        f"- 0 个随包音频（清单 {am['rows']} 行）；当前朗读仅调用设备本地 `speechSynthesis`，无英文语音时文本降级。",
        "- 权属要求：原创录音（保留录音者授权与时间戳）或书面买断 TTS 许可；不使用来源不明或仅“可检索”的音频。",
        "- 边界：清单是生产与权属计划，不是已交付音频；不宣称音质、不提供语音识别评分。", ""]))

    write(DOCS / "TEACHER_CLASS_REPORT_v1.84.md", "\n".join([
        "# v1.84 教师离线班级报告样例", "",
        "> 样例使用合成状态（SYN-V184-01 / SYN-V184-02），synthetic=true / human_review=false / real_student_data=false，不是真实学生数据。", "",
        f"- 学生数 {tea['student_count']}，有练习记录 {tea['active_count']}，平均正确率 {tea['avg_accuracy_pct']}%，平均掌握词 {tea['avg_mastered']}。",
        f"- 高频错词：{'、'.join(x['word'] for x in tea['top_weak_words']) or '无'}。",
        f"- 教学建议：{'；'.join(tea['teaching_suggestions'])}。",
        "- 使用方式：离线应用导出 JSON → 教师页粘贴/导入 → 本机汇总 → 导出 CSV；不上传服务器。",
        "- 边界：不排名、不分班、不预测考试成绩；真实班级数据仍为 0，待知情同意与匿名化试点。", ""]))

    print(json.dumps({"sem_cards": sem["cards"], "sem_flagged": sem["flagged_cards"], "sem_code_counts": sem["code_counts"],
                      "probes": cal["total_probes"], "workbench_rows": len(rows), "audio_rows": am["rows"],
                      "teacher_students": tea["student_count"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())