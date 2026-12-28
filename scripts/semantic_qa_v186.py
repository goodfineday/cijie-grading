# -*- coding: utf-8 -*-
"""v1.86 语义预审、读本审计、四维样例、教师班级样例与文档。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cijie  # noqa: E402
from cijie.learning_loop_v185 import (  # noqa: E402
    build_ai_panel_review_v185,
    precheck_course_semantics_v185,
    record_self_assessment_v185,
)
from cijie.learning_loop_v186 import (  # noqa: E402
    build_audio_manifest_v186,
    build_learning_pack_v186,
    build_teacher_class_report_v186,
    new_learning_state_v186,
    precheck_weekly_readers_v186,
    record_practice_v186,
    render_teacher_class_report_markdown_v186,
)

REPORTS = ROOT / "reports" / "v1.18"
DOCS = ROOT / "docs"
DIST = ROOT / "dist"


def dump_json(path: Path, obj: object) -> None:
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    pack = build_learning_pack_v186()
    pc = precheck_course_semantics_v185()
    pc["version"] = cijie.__version__
    pc["note_v186"] = "课程卡与 v1.85 相同；v1.86 新增 128 篇词境读本审计见 reader_audit_v186.json。"
    dump_json(REPORTS / "semantic_precheck_v186.json", pc)
    ra = precheck_weekly_readers_v186()
    dump_json(REPORTS / "reader_audit_v186.json", ra)
    panel = build_ai_panel_review_v185()
    dump_json(REPORTS / "ai_panel_review_v186.json", panel)
    am = build_audio_manifest_v186()

    students = []
    for i, (stage, track, words) in enumerate([
        ("primary_mid", "core", ["family", "friend", "school"]),
        ("bridge", "advanced", ["advice", "choice", "effort"]),
        ("senior", "core", ["consequently", "nevertheless", "controversial"]),
    ], 1):
        st = new_learning_state_v186(stage, 1, track)
        for j, w in enumerate(words):
            st = record_practice_v186(st, w, j != 1, "dictation" if i == 3 else "word_to_meaning", "2026-12-27", "easy" if j == 0 else "ok")
            if i == 3:
                st = record_practice_v186(st, w, True, "translation", "2026-12-27")
        st = record_self_assessment_v185(st, "reading", 2)
        st = record_self_assessment_v185(st, "speaking", 2 + (i % 2))
        students.append({"student_id": f"SYN-V186-0{i}", "state": st})
    trep = build_teacher_class_report_v186(students, "2026-12-28")
    dump_json(REPORTS / "teacher_class_report_sample_v186.json", trep)
    tmd = render_teacher_class_report_markdown_v186(trep)
    (DIST / "cijie-teacher-class-sample-v1.86.md").write_text(tmd, encoding="utf-8", newline="\n")
    (DOCS / "TEACHER_CLASS_REPORT_v1.86.md").write_text(tmd, encoding="utf-8", newline="\n")

    rs = pack["readability_summary"]
    acts = panel["action_counts"]
    sem_md = [
        "# 词阶 CiJie v1.86 语义质检、读本审计与证据边界", "",
        f"- 版本 {cijie.__version__}；`synthetic=true / human_review=false / real_student_data=false / calibrated=false`。",
        "- 本文件只报告规则检查与 AI 模拟评审，不代表真人复核，也不代表真实效度。", "",
        "## 一、3,200 张课程卡规则预审", "",
        f"- 覆盖：六学段核心包 1,800 词 + 进阶包 1,400 词 = {pc['cards']} 张卡；`flagged_cards={pc['flagged_cards']}`，问题码 `{json.dumps(pc['code_counts'], ensure_ascii=False)}`。",
        "- 规则召回能力有限，真人复核仍为 0；不得把规则通过当作人工质检完成。", "",
        "## 二、128 篇词境读本审计", "",
        f"- 读本 {ra['readers']} 篇、唯一 ID {ra['unique_ids']}；`flagged={ra['flagged']}`，`passed={ra['passed']}`。",
        f"- 目标词覆盖均值 {rs['avg_target_word_coverage']}（最低 {rs['min_target_word_coverage']}），词形还原后已知词覆盖 {rs['avg_known_word_coverage']}（最低 {rs['min_known_word_coverage']}），平均 {rs['avg_word_count']} 词，目标词 token 密度 {rs['avg_target_token_density']}。",
        "- 词境读本由本周 25 个目标词的原创例句按 5 个学习日分组组成，用于目标词复现；不是连续叙事故事，也不代表真实学生可解码性。", "",
        "## 三、AI 模拟评审团（沿用课程卡规则多视角）", "",
        f"- 3,200 卡处置：`{json.dumps(acts, ensure_ascii=False)}`；reviewer_type=`{panel['reviewer_type']}`。",
        "- 所有 AI 建议均为建议级别，不改变 `human_review=false`，不得冒充真人评审。", "",
        "## 四、音频权属", "",
        f"- 清单 {am['rows']:,} 行（单词 {am['word_rows']:,} + 例句 {am['sentence_rows']:,} + 读本朗读脚本 {am['passage_rows']:,}）；随包音频 0 个，全部 `pending_own_recording_or_buyout_license`。",
        "- 应用只调用设备本地 speechSynthesis，不下载任何音频；稳定音质仍需原创录音或书面买断许可。", "",
        "## 五、边界", "",
        "- 真实学生数据 0、真人教师评分 0、人工复核 0；不宣称提分、不宣称绝对零法律风险。",
        "- IPA 按用户意见暂不作为完全自有版权阻塞项。", "",
    ]
    (DOCS / "SEMANTIC_QA_v1.86.md").write_text("\n".join(sem_md), encoding="utf-8", newline="\n")
    print(json.dumps({"precheck": pc["flagged_cards"], "reader_flagged": ra["flagged"], "panel_actions": acts,
                      "readability_avg": rs["avg_target_word_coverage"], "audio_rows": am["rows"],
                      "teacher_students": trep["students"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())