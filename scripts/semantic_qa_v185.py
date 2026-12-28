# -*- coding: utf-8 -*-
"""v1.85 语义规则预审、可解码性画像、AI 模拟评审团、音频清单、教师样例与证据文档。"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cijie  # noqa: E402
from cijie.learning_loop_v185 import (  # noqa: E402
    audit_readability_v185, build_ai_panel_review_v185, build_audio_manifest_v185,
    build_learning_pack_v185, build_teacher_class_report_v185, depth_supplement_stats_v185,
    new_learning_state_v185, precheck_course_semantics_v185, record_practice_v185,
    record_self_assessment_v185, render_teacher_class_report_markdown_v185,
)

REPORTS = ROOT / "reports" / "v1.18"
DOCS = ROOT / "docs"
DIST = ROOT / "dist"


def dump_json(path: Path, obj: object) -> None:
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def dump_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            norm = {(k.lstrip("\ufeff") if isinstance(k, str) else k): v for k, v in r.items()}
            w.writerow({k: norm.get(k, "") for k in fields})


def main() -> int:
    pack = build_learning_pack_v185()
    pc = precheck_course_semantics_v185()
    dump_json(REPORTS / "semantic_precheck_v185.json", pc)
    read = audit_readability_v185()
    dump_json(REPORTS / "readability_v185.json", read)
    dump_csv(REPORTS / "readability_v185.csv", read["rows"], ["stage", "track", "week", "passage_id", "title", "grade_band", "reading_mode", "word_count", "in_lexicon_token_ratio", "target_word_hits", "target_word_coverage", "target_token_density"])
    am = build_audio_manifest_v185()
    dump_json(REPORTS / "audio_manifest_v185.json", am)
    am_rows = am["items"]
    dump_csv(REPORTS / "audio_manifest_v185.csv", am_rows, ["asset_id", "stage", "track", "kind", "text", "meaning_zh", "grade_band", "planned_filename", "status", "bundled", "rights_required"])
    panel = build_ai_panel_review_v185()
    dump_json(REPORTS / "ai_panel_review_v185.json", panel)
    dump_csv(REPORTS / "review_workbench_v185.csv", panel["workbench_rows_detail"], ["queue_id", "category", "priority", "layer", "word", "issue", "en", "zh", "detail", "suggested_action", "source_version", "status", "ai_precheck_action", "ai_precheck_hint", "review_decision", "reviewer_role", "reviewed_at", "ai_panel_score", "ai_panel_flags", "ai_panel_action", "ai_panel_status"])
    dump_csv(REPORTS / "ai_panel_cards_v185.csv", panel["card_rows"], ["stage", "track", "word", "band", "zh", "ex", "ex_zh", "primary_teacher", "secondary_teacher", "native_editor", "consensus", "action", "flags"])
    dump_json(REPORTS / "review_workbench_v185.json", {
        "schema": "cijie-review-workbench-v185-1.0", "version": cijie.__version__,
        "rows": panel["workbench_rows"], "reviewed": 0, "status": "pending_human_review",
        "course_cards_prechecked": panel["cards"], "ai_panel_action_counts": panel["workbench_action_counts"],
        "ai_panel_status": panel["workbench_status"], "row_fields": list(panel["workbench_rows_detail"][0].keys()),
        "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": "工作台全部待真人复核；AI 分流只是建议，不替代真人判断。",
    })

    # 合成教师班级样例（仅结构演示，synthetic=true）
    students = []
    for i, (stage, track, words) in enumerate([("primary_mid", "core", ["family", "friend", "school"]), ("bridge", "advanced", ["advice", "choice", "effort"]), ("senior", "core", ["consequently", "nevertheless", "controversial"])], 1):
        st = new_learning_state_v185(stage, track)
        for j, w in enumerate(words):
            st = record_practice_v185(st, w, j != 1, "translation" if i == 3 else "word_to_meaning", "2026-12-27", "easy" if j == 0 else "ok")
        st = record_self_assessment_v185(st, "reading", 2)
        st = record_self_assessment_v185(st, "speaking", 2 + (i % 2))
        students.append({"student_id": f"SYN-V185-0{i}", "state": st})
    trep = build_teacher_class_report_v185(students, "2026-12-28")
    dump_json(REPORTS / "teacher_class_report_sample_v185.json", trep)
    tmd = render_teacher_class_report_markdown_v185(trep)
    (DIST / "cijie-teacher-class-sample-v1.85.md").write_text(tmd, encoding="utf-8", newline="\n")
    (DOCS / "TEACHER_CLASS_REPORT_v1.85.md").write_text(tmd, encoding="utf-8", newline="\n")

    # 文档：语义质检
    acts = panel["action_counts"]
    wacts = panel["workbench_action_counts"]
    ds = depth_supplement_stats_v185()
    sem_md = [
        "# 词阶 CiJie v1.85 语义质检与证据边界", "",
        f"- 版本 {cijie.__version__}；`synthetic=true / human_review=false / real_student_data=false / calibrated=false`。",
        "- 本文件只报告规则检查与 AI 模拟评审，不代表真人复核，也不代表真实效度。", "",
        "## 一、3,200 张课程卡规则预审", "",
        f"- 覆盖：六学段核心包 1,800 词 + 进阶包 1,400 词 = {pc['cards']} 张卡。",
        f"- 结果：`flagged_cards={pc['flagged_cards']}`，问题码分布 `{json.dumps(pc['code_counts'], ensure_ascii=False)}`。",
        f"- 规则边界：{pc['boundary']}",
        "- 与 v1.84 相同，规则对“新造语义错配”的召回能力有限（v1.84 的 420 探针校准中该项检出率为 0.0%），必须保留人工评分表与工作台。", "",
        "## 二、G7 核心包深度补充层", "",
        f"- 独立补充层 `{ds['source_layer']}`：{ds['rows']} 行（206 个缺综合深度词 + 4 个缺用法词），六字段齐全={ds['all_have_six_fields']}，`synthetic={ds['synthetic']}`、`human_review={ds['human_review']}`。",
        f"- 补充后高中核心包：{json.dumps(pack['depth_supplement_summary']['senior_core_stats'], ensure_ascii=False)}；义项仍仅 15/300，为主要缺口，不冒充全覆盖。", "",
        "## 三、AI 模拟评审团（规则多视角）", "",
        f"- 评审角色：{', '.join(panel['panel'])}；reviewer_type=`{panel['reviewer_type']}`。",
        f"- 3,200 卡处置：`{json.dumps(acts, ensure_ascii=False)}`；问题码计数：`{json.dumps(panel['flag_counts'], ensure_ascii=False)}`。",
        f"- 375 行工作台 AI 分流：`{json.dumps(wacts, ensure_ascii=False)}`；全部状态 `{panel['workbench_status']}`，已人工复核 0 行。",
        "- 所有 AI 建议均为 `suggested_only_not_human_review`，不改变 `human_review=false`，不得冒充真人评审。", "",
        "## 四、可解码性画像", "",
        f"- 128 个周阅读行（核心 72 + 进阶回看 56）：平均目标词覆盖 `{read['avg_target_word_coverage']}`，平均词表内 token 比例 `{read['avg_in_lexicon_token_ratio']}`，平均词数 `{read['avg_word_count']}`，目标词覆盖低于 20% 的行 `{read['low_target_coverage_rows']}`。",
        "- 结论：现有阅读文本与“本周 25 个目标词”的重合度很低；v1.85 先如实画像，并在应用内提示“先预教本周词卡再读”，不能宣称已解决阅读-目标词对齐。", "",
        "## 五、音频权属", "",
        f"- 清单 {am['rows']} 行（单词 {pack['audio_manifest_summary']['word_rows']} + 例句 {pack['audio_manifest_summary']['sentence_rows']}），随包音频 0 个，全部 `pending_own_recording_or_buyout_license`。",
        "- 应用只调用设备本地 speechSynthesis，不下载任何音频；稳定音质仍需原创录音或合法买断 TTS。", "",
        "## 六、边界", "",
        "- AI 模拟评审不能替代真人教师复核；真实学生数据 0、真人教师评分 0、真实效度证据 0。",
        "- 不宣称提分、不宣称绝对零法律风险；IPA 按用户意见暂不作完全自有版权阻塞项。", "",
    ]
    (DOCS / "SEMANTIC_QA_v1.85.md").write_text("\n".join(sem_md), encoding="utf-8", newline="\n")

    wb_md = [
        "# 词阶 CiJie v1.85 人工复核工作台（AI 模拟分流）", "",
        f"- 队列：{panel['workbench_rows']} 行，全部 `pending_human_review`（AI 状态说明：{panel['workbench_status']}）；真人已复核 0 行。",
        "- 分流只表示 AI 规则建议优先级，不替代真人判断。", "",
        "| 队列 | 优先级 | 词 | 问题 | AI 分流建议 |", "|---|---|---|---|---|",
    ]
    for r in panel["workbench_rows_detail"][:375]:
        rr = {(k.lstrip("\ufeff") if isinstance(k, str) else k): v for k, v in r.items()}
        wb_md.append(f"| {rr['queue_id']} | {rr['priority']} | {rr['word']} | {str(rr['detail']).replace('|', '/')[:80]} | {rr['ai_panel_action']} |")
    wb_md += ["", "> 完整字段见 `reports/v1.18/review_workbench_v185.csv`。", ""]
    (DOCS / "REVIEW_WORKBENCH_v1.85.md").write_text("\n".join(wb_md), encoding="utf-8", newline="\n")

    # 可读性文档：按学段与课程包汇总
    agg: dict[tuple[str, str], list[dict]] = {}
    for r in read["rows"]:
        agg.setdefault((r["stage"], r["track"]), []).append(r)
    rd_md = [
        "# 词阶 CiJie v1.85 阅读可解码性画像", "",
        f"- 阅读行：{read['passages']}（核心 {read['core_passages']} + 进阶回看 {read['advanced_revisit_rows']}）；平均目标词覆盖 {read['avg_target_word_coverage']}，平均词表内 token 比例 {read['avg_in_lexicon_token_ratio']}，低覆盖（<20%）行 {read['low_target_coverage_rows']}。",
        "- 画像用于暴露问题：现有阅读与本周目标词重合偏低，不能据此宣称“可解码阅读已达标”。", "",
        "| 学段 | 课程包 | 周数 | 平均目标词覆盖 | 平均词表内 token 比例 | 平均句长 | 低覆盖行 |", "|---|---|---:|---:|---:|---:|---:|",
    ]
    for (stage, track), rows in sorted(agg.items()):
        n = len(rows)
        low = sum(1 for r in rows if r["target_word_coverage"] < 0.2)
        rd_md.append(f"| {stage} | {track} | {n} | {sum(r['target_word_coverage'] for r in rows)/n:.3f} | {sum(r['in_lexicon_token_ratio'] for r in rows)/n:.3f} | {sum(r['avg_sentence_len'] for r in rows)/n:.1f} | {low} |")
    rd_md += ["", "> 完整行级数据见 `reports/v1.18/readability_v185.csv` 与 `readability_v185.json`。", ""]
    (DOCS / "READABILITY_v1.85.md").write_text("\n".join(rd_md), encoding="utf-8", newline="\n")

    # 音频文档
    au_md = [
        "# 词阶 CiJie v1.85 音频生产与权属清单", "",
        f"- 清单：{am['rows']:,} 行；单词 {pack['audio_manifest_summary']['word_rows']:,} 行、例句 {pack['audio_manifest_summary']['sentence_rows']:,} 行；覆盖核心 1,800 词 + 进阶 1,400 词。",
        "- 随包音频：0 个；状态全部 `pending_own_recording_or_buyout_license`；`bundled=false`。",
        "- 当前应用仅调用设备本地 speechSynthesis，无外部请求、无第三方音频。",
        "- 若要稳定音质，应走自有录音或买断授权 TTS 并登记权属；不得使用未授权教材录音或平台音色。", "",
        "> 完整清单见 `reports/v1.18/audio_manifest_v185.csv`。", "",
    ]
    (DOCS / "AUDIO_MANIFEST_v1.85.md").write_text("\n".join(au_md), encoding="utf-8", newline="\n")

    print(json.dumps({"precheck": pc["flagged_cards"], "panel_actions": acts, "workbench": wacts,
                      "readability_avg": read["avg_target_word_coverage"], "audio_rows": am["rows"],
                      "teacher_students": trep["students"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())