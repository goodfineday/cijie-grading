# -*- coding: utf-8 -*-
"""v1.87 语义预审、锚定故事审计、四维样例与教师班级样例。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cijie  # noqa: E402
from cijie.learning_loop_v185 import build_ai_panel_review_v185, precheck_course_semantics_v185, record_self_assessment_v185  # noqa: E402
from cijie.learning_loop_v187 import (  # noqa: E402
    audit_anchor_stories_v187,
    build_audio_manifest_v187,
    build_learning_pack_v187,
    build_teacher_class_report_v187,
    new_learning_state_v187,
    record_practice_v187,
    render_teacher_class_report_markdown_v187,
)

REPORTS = ROOT / "reports" / "v1.18"
DOCS = ROOT / "docs"
DIST = ROOT / "dist"


def dump_json(path: Path, obj: object) -> None:
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    pack = build_learning_pack_v187()
    pc = precheck_course_semantics_v185()
    pc["version"] = cijie.__version__
    pc["note_v187"] = "3,200 张课程卡与 v1.86 相同；v1.87 规则内容扫描见 content_quality_v187.json，锚定故事审计见 anchor_story_audit_v187.json。"
    dump_json(REPORTS / "semantic_precheck_v187.json", pc)
    panel = build_ai_panel_review_v185()
    panel["version"] = cijie.__version__
    panel["note_v187"] = "面板仍为 3,200 张课程卡的 AI 模拟评审；33 条 revise_hint 校准见 review_calibration_v187.json，不冒充人工复核。"
    dump_json(REPORTS / "ai_panel_review_v187.json", panel)
    aa = audit_anchor_stories_v187()
    dump_json(REPORTS / "anchor_story_audit_v187.json", aa)
    am = build_audio_manifest_v187()

    students = []
    for i, (stage, track, words) in enumerate([
        ("primary_mid", "core", ["family", "friend", "school"]),
        ("bridge", "advanced", ["advice", "choice", "effort"]),
        ("senior", "core", ["consequently", "nevertheless", "controversial"]),
    ], 1):
        st = new_learning_state_v187(stage, 1, track)
        for day in ("2026-12-26", "2026-12-27", "2026-12-28"):
            for j, w in enumerate(words):
                st = record_practice_v187(st, w, j != 1 or day != "2026-12-27", "dictation" if i == 3 else "word_to_meaning", day, "easy" if j == 0 else "ok")
                if i == 3:
                    st = record_practice_v187(st, w, True, "translation", day)
        st = record_self_assessment_v185(st, "reading", 2)
        st = record_self_assessment_v185(st, "speaking", 2 + (i % 2))
        students.append({"student_id": f"SYN-V187-0{i}", "state": st})
    trep = build_teacher_class_report_v187(students, "2026-12-28")
    dump_json(REPORTS / "teacher_class_report_sample_v187.json", trep)
    tmd = render_teacher_class_report_markdown_v187(trep)
    (DIST / "cijie-teacher-class-sample-v1.87.md").write_text(tmd, encoding="utf-8", newline="\n")
    (DOCS / "TEACHER_CLASS_REPORT_v1.87.md").write_text(tmd, encoding="utf-8", newline="\n")

    rs = pack["readability_summary"]
    acts = panel["action_counts"]
    sem_md = [
        "# 词阶 CiJie v1.87 语义质检、锚定故事审计与证据边界", "",
        f"- 版本 {cijie.__version__}；`synthetic=true / human_review=false / real_student_data=false / calibrated=false`。",
        "- 本文件只报告规则检查与 AI 模拟评审，不代表真人复核，也不代表真实效度。", "",
        "## 一、3,200 张课程卡规则预审", "",
        f"- 覆盖：六学段核心包 1,800 词 + 进阶包 1,400 词 = {pc['cards']} 张卡；`flagged_cards={pc['flagged_cards']}`，问题码 `{json.dumps(pc['code_counts'], ensure_ascii=False)}`。",
        "- 规则召回能力有限，真人复核仍为 0；不得把规则通过当作人工质检完成。", "",
        "## 二、128 篇词境读本 + 12 篇锚定故事审计", "",
        f"- 读本 {rs['passage_ids'] if 'passage_ids' in rs else 128} 行；目标词覆盖均值 {rs['avg_target_word_coverage']}（最低 {rs['min_target_word_coverage']}），词形还原后已知词覆盖 {rs['avg_known_word_coverage']}（最低 {rs['min_known_word_coverage']}），平均 {rs['avg_word_count']} 词。",
        f"- 锚定故事 {aa['stories']} 篇（六学段各 2 篇）；平均 {aa['avg_word_count']} 词，已知词覆盖均值 {aa['avg_known_word_coverage']:.3f}（最低 {aa['min_known_word_coverage']:.3f}），`flagged={aa['flagged']}`，`passed={aa['passed']}`。",
        "- 词境读本由本周 25 个目标词原创例句组成；锚定故事是 12 篇连续叙事短文（AI 辅助原创），两者文体不同，且不等同 128 周连续故事全覆盖。", "",
        "## 三、AI 模拟评审团与校准", "",
        f"- 3,200 卡处置：`{json.dumps(acts, ensure_ascii=False)}`；reviewer_type=`{panel['reviewer_type']}`。",
        "- 33 条 revise_hint 经规则校准为 26 条 likely_false_positive（多为子串/短释义阈值误报）与 7 条 needs_human_spotcheck；详见 `review_calibration_v187.json`，不冒充人工复核。", "",
        "## 四、音频权属", "",
        f"- 清单 {am['rows']:,} 行（单词 {am['word_rows']:,} + 例句 {am['sentence_rows']:,} + 读本 {am['passage_rows']:,} + 锚定故事 {am['anchor_story_rows']}）；随包音频 0 个，全部 `pending_own_recording_or_buyout_license`。",
        "- 应用只调用设备本地 speechSynthesis，不下载任何音频；稳定音质仍需原创录音或书面买断许可。", "",
        "## 五、边界", "",
        "- 真实学生数据 0、真人教师评分 0、人工复核 0；不宣称提分、不宣称绝对零法律风险。",
        "- IPA 按用户意见暂不作为完全自有版权阻塞项。", "",
    ]
    (DOCS / "SEMANTIC_QA_v1.87.md").write_text("\n".join(sem_md), encoding="utf-8", newline="\n")
    print(json.dumps({"precheck": pc["flagged_cards"], "anchor_flagged": aa["flagged"], "panel_actions": acts,
                      "audio_rows": am["rows"], "teacher_students": trep["students"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())