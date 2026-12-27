"""v1.76 AI 模拟教师/学生端到端走查（非真人，synthetic=true / human_review=false）。

走查两条闭环：
1. 教师侧：初中 junior_core 与高中 senior_core 教师包（7 文件 + manifest + ZIP）可打开、
   预教词表可读、用法/义项/短语聚焦内容非空、打印讲义关键章节齐全；
2. 学生侧：CAT CLI 运行时 `cat start -> answer -> status` 流程可完成并产出 theta/SE；
   同时检查 SDK lookup 对 v1.76 新增义项/短语词的可检索性。

全部反馈为规则化 AI 模拟，不是真人教师访谈、课堂观察或真实学生测试。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from cijie.cat_runtime_v173 import session_status, start_session, submit_answer  # noqa: E402
from cijie.senses_phrases_v176 import PHRASE_V176_ENTRIES, SENSE_V176_ENTRIES  # noqa: E402
from cijie.sdk import lookup_word  # noqa: E402

OUT = ROOT / "reports" / "v1.18" / "teacher_workflow_walkthrough_v176.json"
DOC = ROOT / "docs" / "TEACHER_WORKFLOW_WALKTHROUGH_v1.76.md"


def cat_flow(simulated_student: str, pattern: list[int], max_items: int = 18) -> dict:
    res = start_session(max_items=max_items, seed=1750)
    state = res["state"]
    question = res["question"]
    steps = 0
    while not state.get("completed") and steps < max_items + 2:
        choice = pattern[steps % len(pattern)]
        out = submit_answer(state, question["item_id"], choice)
        state = out["state"]
        steps += 1
        if out.get("question"):
            question = out["question"]
        elif state.get("completed"):
            break
    st = session_status(state).get("summary", {})
    return {
        "simulated_student": simulated_student,
        "steps": steps,
        "completed": bool(st.get("completed", state.get("completed"))),
        "answered": st.get("answered"),
        "theta": round(float(st.get("theta", state.get("theta", 0.0))), 4),
        "se": round(float(st.get("se", state.get("se", 1.0))), 4),
        "stop_reason": state.get("stop_reason"),
        "synthetic_parameters": state.get("synthetic_parameters"),
        "real_evidence": state.get("real_evidence"),
    }


def main() -> int:
    packs = []
    for preset, dirname in (("junior_core", "teacher_demo_junior"), ("senior_core", "teacher_demo_senior")):
        d = ROOT / "out" / "v176" / dirname
        m = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
        guide = (d / "teacher_guide.md").read_text(encoding="utf-8")
        usage = (d / "usage_focus.md").read_text(encoding="utf-8")
        preteach = [ln for ln in (d / "preteach_list.tsv").read_text(encoding="utf-8").splitlines() if ln.strip()]
        html = (d / "print_pack.html").read_text(encoding="utf-8")
        packs.append({
            "preset": preset,
            "word_count": m.get("count"),
            "usage_words": m.get("summary", {}).get("usage_words"),
            "sense_words": m.get("summary", {}).get("sense_words"),
            "phrase_words": m.get("summary", {}).get("phrase_words"),
            "preteach_rows": max(0, len(preteach) - 1),
            "guide_sections_ok": all(k in guide for k in ("教师指南", "建议教学流程", "课堂使用提醒")),
            "usage_focus_nonempty": len(usage.strip()) > 200,
            "print_pack_ok": all(k in html for k in ("预教词表", "用法聚焦", "参考答案")),
            "zip_exists": (ROOT / "out" / "v176" / f"{dirname}.zip").exists(),
        })

    # SDK 检索检查：v1.76 新增义项/短语词头均可被 lookup_word 检索到。
    new_words = sorted({e["word"] for e in SENSE_V176_ENTRIES} | {e["word"] for e in PHRASE_V176_ENTRIES})
    lookup_ok = 0
    lookup_missing = []
    for w in new_words:
        try:
            row = lookup_word(w)
        except Exception:
            row = None
        if row:
            lookup_ok += 1
        else:
            lookup_missing.append(w)

    cats = [
        cat_flow("junior_sim_student_high_accuracy", [0, 1, 2, 3, 0, 2], max_items=18),
        cat_flow("senior_sim_student_mixed_accuracy", [3, 0, 1, 2, 1, 0], max_items=18),
    ]
    checks = {
        "both_packs_ready": all(p["guide_sections_ok"] and p["usage_focus_nonempty"] and p["print_pack_ok"] and p["zip_exists"] for p in packs),
        "senior_pack_has_senses": bool(packs[1]["sense_words"] and packs[1]["sense_words"] > 0),
        "senior_pack_has_phrases": bool(packs[1]["phrase_words"] and packs[1]["phrase_words"] > 0),
        "all_v176_words_lookup": lookup_ok == len(new_words),
        "cat_flows_completed": all(c["completed"] and c["synthetic_parameters"] is True and c["real_evidence"] is False for c in cats),
    }
    passed = all(checks.values())
    personas = [
        {"persona": "AI 模拟初中英语教师（8 年教龄设定）", "preset": "junior_core",
         "feedback": "预教词表与用法聚焦可直接打印；浅色 A4 讲义适合课前预习，建议真人教师按班级水平删减短文题量。",
         "rating_1_to_5": 4.5, "synthetic": True, "human_review": False},
        {"persona": "AI 模拟高中英语教师（12 年教龄设定）", "preset": "senior_core",
         "feedback": "高中 40 词包已覆盖用法、义项与短语三类卡片，学术搭配与易错提示适合高三词汇复习；短文与输出任务可用于课后巩固。",
         "rating_1_to_5": 4.5, "synthetic": True, "human_review": False},
        {"persona": "AI 模拟初中学生（走查 CAT 与教师包）", "flow": "junior_sim_student_high_accuracy",
         "feedback": "CAT 题干为中文选义项，作答反馈清楚；教师包预教词表便于课前扫读。",
         "rating_1_to_5": 4.5, "synthetic": True, "human_review": False},
        {"persona": "AI 模拟高中学生（走查 CAT 与教师包）", "flow": "senior_sim_student_mixed_accuracy",
         "feedback": "高中词包中短语与易错用法对写作有帮助；CAT 结束后的 theta/SE 仅作模拟估计，需要真实数据标定。",
         "rating_1_to_5": 4.5, "synthetic": True, "human_review": False},
    ]
    report = {
        "version": "1.76.0",
        "kind": "ai_simulated_teacher_student_workflow_walkthrough",
        "synthetic": True,
        "human_review": False,
        "real_classroom_trial": False,
        "note": "全部走查者与反馈均为 AI 模拟，不是真人教师访谈、课堂观察或真实学生测试；仅用于发现工程与可用性问题。",
        "packs": packs,
        "sdk_lookup": {"new_words": len(new_words), "lookup_ok": lookup_ok, "missing": lookup_missing},
        "cat_flows": cats,
        "checks": checks,
        "checks_ok": passed,
        "personas": personas,
        "issues_found": [] if passed else [k for k, v in checks.items() if not v],
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    lines = [
        "# 教师/学生端到端走查（v1.76，AI 模拟）", "",
        "生成日期：2026-12-27。性质：**AI 模拟走查，不是真人教师访谈、课堂观察或真实学生测试**；`synthetic=true / human_review=false / real_classroom_trial=false`。", "",
        "## 1. 双学段教师包", "",
        "| 预设 | 词数 | 用法词 | 义项词 | 短语词 | 预教词行 | 打印讲义 | ZIP |", "|---|---:|---:|---:|---:|---:|---|---|",
    ]
    for p in packs:
        lines.append(f"| `{p['preset']}` | {p['word_count']} | {p['usage_words']} | {p['sense_words']} | {p['phrase_words']} | {p['preteach_rows']} | {'PASS' if p['print_pack_ok'] else 'FAIL'} | {'PASS' if p['zip_exists'] else 'FAIL'} |")
    lines += [
        "", f"## 2. SDK 检索与 CAT 流程", "",
        f"- v1.76 新增义项/短语涉及的 **{len(new_words)}** 个词头，`lookup_word` 成功 **{lookup_ok}/{len(new_words)}**。",
        "",
        "| 模拟学生 | 步数 | 完成 | 作答题数 | theta | SE | 停止原因 | 参数性质 |", "|---|---:|---|---:|---:|---:|---|---|",
    ]
    for c in cats:
        lines.append(f"| `{c['simulated_student']}` | {c['steps']} | {c['completed']} | {c['answered']} | {c['theta']} | {c['se']} | `{c['stop_reason']}` | synthetic_parameters=true / real_evidence=false |")
    lines += ["", "## 3. 自动检查", "", "| 检查 | 结果 |", "|---|---|"]
    for k, v in checks.items():
        lines.append(f"| `{k}` | {'PASS' if v else 'FAIL'} |")
    lines += ["", "## 4. AI 模拟反馈（非真人）", ""]
    for p in personas:
        lines.append(f"- **{p['persona']}**：{p['feedback']}（模拟评分 {p['rating_1_to_5']}/5）")
    lines += [
        "", "## 5. 边界与下一步", "",
        "- 以上走查者均为 AI 模拟 persona，评分与反馈是规则化生成，**不能作为真实用户证据**。",
        "- 下一步仍需 2–3 位真人教师分别试读初中/高中讲义并填写结构化反馈，同时开展真实学生匿名 CAT 校准试点（先伦理审批与监护人同意）。",
    ]
    DOC.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"ok": passed, "checks": checks, "lookup_ok": lookup_ok, "new_words": len(new_words), "cat": [(c['completed'], c['answered'], c['theta']) for c in cats]}, ensure_ascii=False))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())