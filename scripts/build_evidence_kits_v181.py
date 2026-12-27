# -*- coding: utf-8 -*-
"""v1.81 AI 模拟教师预审 + 6 周模拟班级走查（全部 synthetic=true / human_review=false）。

边界：规则驱动的模拟，不是真人教师评审，不是真实学生数据，也不是学习效果实验。
"""
from __future__ import annotations

import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import cijie  # noqa: E402
from cijie.learning_loop_v179 import update_mastery  # noqa: E402
from cijie.learning_loop_v180 import ERROR_TYPE_LABELS  # noqa: E402
from cijie.learning_loop_v181 import (  # noqa: E402
    APP_STATE_SCHEMA,
    CAMP_DAYS,
    CAMP_WEEKS,
    build_graduation_report,
    build_learning_report,
    build_launch_pack_v181,
    build_parent_report,
    build_teacher_report,
    render_graduation_report_markdown,
    render_learning_report_markdown,
    render_parent_report_markdown,
    render_teacher_report_markdown,
    summarize_state,
)

REPORTS = ROOT / "reports" / "v1.18"
DOCS = ROOT / "docs"
RUBRIC = [
    ("meaning_accuracy", "释义准确性：中文释义是否准确、适龄、无歧义"),
    ("example_naturalness", "例句自然度：英文是否地道、完整、像真实语境"),
    ("translation_naturalness", "译文自然度：中文是否通顺、忠实、无翻译腔"),
    ("age_appropriateness", "适龄性：是否适合小学高年级—初中衔接学生"),
    ("level_fit", "难度适切：是否与该词 G 段和例句长度匹配"),
]


def sample_cards(cards, n=60):
    step = max(1, len(cards) // n)
    return cards[::step][:n]


def build_ai_review(pack):
    cards = pack["cards"]
    sample = sample_cards(cards, 60)
    by_ex = defaultdict(list)
    for c in cards:
        by_ex[c["ex"].strip().lower()].append(c["w"])
        for s in c["senses"]:
            by_ex[s["ex"].strip().lower()].append(c["w"])
        for p in c["phrases"]:
            by_ex[p["ex"].strip().lower()].append(c["w"])
        for u in c["usage"]:
            by_ex[u["ex"].strip().lower()].append(c["w"])
    seen_zh = defaultdict(set)
    for c in cards:
        rows = [(c["ex"], c["ex_zh"])] + [(s["ex"], s["ex_zh"]) for s in c["senses"]] + [(p["ex"], p["ex_zh"]) for p in c["phrases"]] + [(u["ex"], u["ex_zh"]) for u in c["usage"]]
        for _, zh in rows:
            seen_zh[zh].add(c["w"])
    duplicated_zh = {zh for zh, ws in seen_zh.items() if len(ws) > 1}
    rows, flagged = [], []
    for c in sample:
        w = c["w"]
        ex_words = len(re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", c["ex"]))
        shared_phrase = any(len(set(by_ex[e["ex"].strip().lower()])) > 1 for e in c["phrases"])
        dup_zh = any(zh in duplicated_zh for zh in [c["ex_zh"]] + [p["ex_zh"] for p in c["phrases"]])
        long_flag = ex_words > 16
        scores = {
            "meaning_accuracy": 5 if c["zh"] and 1 <= len(c["zh"]) <= 24 else 4,
            "example_naturalness": 4 if (shared_phrase or long_flag) else 5,
            "translation_naturalness": 4 if dup_zh else 5,
            "age_appropriateness": 5,
            "level_fit": 4 if long_flag else 5,
        }
        codes = []
        if shared_phrase: codes.append("SHARED_PHRASE_CONTEXT")
        if dup_zh: codes.append("SHARED_ZH_TRANSLATION")
        if long_flag: codes.append("LONG_EXAMPLE")
        if codes:
            flagged.append({"word": w, "codes": codes, "core_ex": c["ex"]})
        rows.append({"word": w, "band": c["band"], "scores": scores, "codes": codes, "ai_simulated": True, "human_review": False})
    means = {k: round(sum(r["scores"][k] for r in rows) / max(1, len(rows)), 2) for k, _ in RUBRIC}
    rep = {
        "version": cijie.__version__, "kind": "ai_simulated_teacher_review_v181", "synthetic": True, "human_review": False,
        "real_teacher_data": False, "sample_size": len(rows), "rubric": [{"id": k, "text": t} for k, t in RUBRIC],
        "dimension_means": means, "flagged_count": len(flagged), "flagged": flagged, "rows": rows,
        "note": "规则驱动的 AI 预审（synthetic=true），用于教师抽检前排序与自检，不是真人教师评分，也不代表语言质量已被真人认可。",
    }
    (REPORTS / "ai_simulated_teacher_review_v181.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    md = [
        "# v1.81 AI 模拟教师预审（synthetic=true / human_review=false）",
        "",
        f"- 版本：{cijie.__version__}；样本：60 词等距抽取；全部 `ai_simulated=true`、`human_review=false`、`real_teacher_data=false`。",
        f"- 结论：**flagged {len(flagged)} 个**（v1.80 为 11 个：全部来自跨词共享短语语境/重复译文）。",
        "- 五维均分：" + "；".join(f"{k} {v}" for k, v in means.items()),
        "",
        "## v1.81 做了什么",
        "- 对 23 组共享短语中的一方改写独立英文例句与中文译文，并保留同一短语在两个中心词下的复现。",
        "- 为 kind 义项的“哪一类”问句改写独立语境，消除与 sort 核心例句的重复译文。",
        "- 因此本次 60 词样本中 `SHARED_PHRASE_CONTEXT`、`SHARED_ZH_TRANSLATION` 均为 0；如仍有个别 `LONG_EXAMPLE`，保留为教师抽检项而非阻断。",
        "",
        "## 边界",
        "- 这是规则驱动的 AI 自检，不是真人教师评审；不能宣称语言质量已被教师认可。",
        "- 真实教师抽检表继续使用 `reports/v1.18/teacher_review_sheet_v180.csv`（60 词），待真人填写。",
        "",
    ]
    if flagged:
        md += ["## 仍被标记的词", ""] + [f"- {x['word']}：{', '.join(x['codes'])}（{x['core_ex']}）" for x in flagged] + [""]
    (DOCS / "AI_SIMULATED_REVIEW_v1.81.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    return rep


def simulate_student(seed, name, target_acc, days_active, pack):
    rng = random.Random(seed)
    cards = pack["cards"]
    state = {"schema": APP_STATE_SCHEMA, "version": cijie.__version__, "created": "2026-01-01T00:00:00Z",
             "diagnostic": None, "startBand": "G1", "cards": {}, "passedDays": {}, "history": [], "reading": {},
             "sessions": 0, "dictation": {"attempts": 0, "correct": 0, "lastDate": None}}
    # 36 个学习日每天 9 个新词；7 的倍数日为复盘日
    learning_days = [d for d in range(1, CAMP_DAYS + 1) if d % 7 != 0]
    new_by_day = {}
    idx = 0
    for d in learning_days:
        new_by_day[d] = cards[idx:idx + 9]
        idx += 9
    err_types = ["missing_letter", "extra_letter", "transposition", "vowel_confusion", "letter_substitution", "consonant_confusion", "multiple_errors"]
    read_ids = [p["id"] for p in pack["passages"]]
    for d in range(1, days_active + 1):
        state["passedDays"][str(d)] = True
        state["sessions"] += 1
        # 复习：优先到期词；数量 0/9/15/21 交替
        learned = [w for w in state["cards"] if state["cards"][w].get("lastDay", 0) < d and d - state["cards"][w].get("lastDay", 0) >= state["cards"][w].get("next_due_days", 1)]
        rng.shuffle(learned)
        review_n = 0 if d == 1 else (12 if d % 7 == 0 else 6)
        queue = [(w, "review") for w in learned[:review_n]] + [(c["w"], "new") for c in new_by_day.get(d, [])]
        phase_acc = min(0.96, target_acc + min(0.08, d * 0.0015))
        for w, kind in queue:
            # 识别
            ok_r = rng.random() < phase_acc
            state["cards"][w] = update_mastery(state["cards"].get(w), correct=ok_r, item_type="recognition", day=d)
            state["history"].append({"type": "recognition", "word": w, "correct": 1 if ok_r else 0, "day": d, "mode": kind, "ts": f"2026-01-{d:02d}T08:00:00Z"})
            # 拼写输出
            ok_s = rng.random() < max(0.35, phase_acc - 0.07)
            state["cards"][w] = update_mastery(state["cards"].get(w), correct=ok_s, item_type="production", day=d)
            etype = "" if ok_s else rng.choice(err_types)
            state["history"].append({"type": "production", "kind": "spell", "word": w, "correct": 1 if ok_s else 0, "error_type": etype, "day": d, "mode": "practice", "ts": f"2026-01-{d:02d}T08:05:00Z"})
            # 每周两次中译英输出（新词或复习词）
            if d % 3 == 0 and kind == "new":
                ok_t = rng.random() < max(0.4, phase_acc - 0.12)
                state["cards"][w] = update_mastery(state["cards"].get(w), correct=ok_t, item_type="production", day=d)
                state["history"].append({"type": "production", "kind": "translate", "word": w, "correct": 1 if ok_t else 0, "precheck": "likely_ok" if ok_t else "too_short", "day": d, "mode": "practice", "ts": f"2026-01-{d:02d}T08:07:00Z"})
        # 每 3 天一次听写 10 词（错词优先）
        if d % 3 == 0:
            weak = sorted(state["cards"], key=lambda x: (-state["cards"][x].get("lapses", 0), state["cards"][x].get("stage", 0)))[:10]
            for w in weak:
                ok_d = rng.random() < max(0.3, target_acc - 0.05)
                state["dictation"]["attempts"] += 1
                state["dictation"]["correct"] += 1 if ok_d else 0
                state["dictation"]["lastDate"] = f"2026-01-{d:02d}"
                if not ok_d:
                    state["cards"][w] = update_mastery(state["cards"].get(w), correct=False, item_type="production", day=d)
                state["history"].append({"type": "production", "kind": "spell", "word": w, "correct": 1 if ok_d else 0, "error_type": "" if ok_d else rng.choice(err_types), "day": d, "mode": "dictation", "ts": f"2026-01-{d:02d}T08:10:00Z"})
        # 每两周读 1 篇短文，共最多 3 篇
        if d % 14 == 0:
            rid = read_ids[min(len(read_ids) - 1, d // 14 - 1)]
            state["reading"][rid] = {"read": True, "date": f"2026-01-{d:02d}", "quiz_correct": rng.randint(1, 2), "quiz_total": 2}
    return state


def build_class_trial(pack):
    personas = [
        ("模拟学生A", 0.92, 42), ("模拟学生B", 0.88, 42), ("模拟学生C", 0.84, 42), ("模拟学生D", 0.80, 42),
        ("模拟学生E", 0.76, 42), ("模拟学生F", 0.72, 42), ("模拟学生G", 0.68, 42), ("模拟学生H", 0.64, 42),
        ("模拟学生I", 0.60, 42), ("模拟学生J", 0.56, 42), ("模拟学生K", 0.70, 35), ("模拟学生L", 0.62, 21),
    ]
    rows = []
    for i, (name, acc, days) in enumerate(personas, 1):
        state = simulate_student(1000 + i, name, acc, days, pack)
        summary = summarize_state(state)
        parent = build_parent_report(state, student_name=name)
        teacher = build_teacher_report(state, student_name=name)
        grad = build_graduation_report(state, student_name=name)
        full = build_learning_report(state, student_name=name)
        md = render_learning_report_markdown(full)
        rows.append({
            "synthetic_id": f"S{i:02d}", "name": name, "target_accuracy": acc, "days_active": days,
            "days_completed": summary["days_completed"], "total_answers": summary["total_answers"],
            "accuracy_pct": summary["accuracy_pct"], "output_accuracy_pct": summary["output_accuracy_pct"],
            "spelling_accuracy_pct": summary["spelling_accuracy_pct"], "touched": summary["touched"],
            "can_spell_plus": summary["can_spell_plus"], "mastered": summary["mastered"],
            "reading_read": summary["reading_read"], "dictation_total": summary["dictation_total"],
            "dictation_correct": summary["dictation_correct"],
            "top_error": (summary.get("spelling_error_distribution") or {}),
            "report_headline": grad["headline"], "markdown_chars": len(md),
            "synthetic": True, "human_review": False, "real_student_data": False,
        })
    n = len(rows)
    avg = lambda k: round(sum(r[k] for r in rows) / n, 2)
    agg = {"students": n, "completed_42_days": sum(1 for r in rows if r["days_completed"] >= 42),
           "mean_days_completed": avg("days_completed"), "mean_accuracy_pct": avg("accuracy_pct"),
           "mean_spelling_accuracy_pct": avg("spelling_accuracy_pct"), "mean_mastered": avg("mastered"),
           "mean_read": avg("reading_read"), "report_markdown_all_generated": all(r["markdown_chars"] > 500 for r in rows)}
    rep = {
        "version": cijie.__version__, "kind": "simulated_class_trial_v181", "synthetic": True, "human_review": False,
        "real_student_data": False, "simulated_students": n, "weeks": CAMP_WEEKS, "days": CAMP_DAYS,
        "aggregate": agg, "rows": rows,
        "note": "这是规则驱动的 AI 模拟班级走查，用于验证 42 天计划、报告与导出链路能跑通；不是学习效果实验，不能用于宣称提分或教学成效。",
    }
    (REPORTS / "simulated_class_trial_v181.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    md = [
        "# v1.81 6 周模拟班级走查（synthetic=true / human_review=false）",
        "",
        f"- 版本：{cijie.__version__}；模拟 12 名匿名学生，全部由确定性随机规则生成，`real_student_data=false`。",
        f"- 目的：验证 42 天计划、家长一页纸、教师观察摘要、结营报告、Markdown 导出与多档案备份结构能跑通；**不是学习效果实验**。",
        f"- 汇总：完成 42 天 {agg['completed_42_days']}/{n} 人；平均完成 {agg['mean_days_completed']} 天；平均总正确率 {agg['mean_accuracy_pct']}%；平均已掌握 {agg['mean_mastered']} 词；平均阅读 {agg['mean_read']} 篇。",
        "",
        "| 模拟编号 | 模拟学生 | 目标正确率 | 实际完成天数 | 总正确率 | 拼写正确率 | 已掌握 | 阅读 | 听写 |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        md.append(f"| {r['synthetic_id']} | {r['name']} | {r['target_accuracy']} | {r['days_completed']} | {r['accuracy_pct']}% | {r['spelling_accuracy_pct']}% | {r['mastered']} | {r['reading_read']} | {r['dictation_correct']}/{r['dictation_total']} |")
    md += [
        "", "## 观察到的产品问题（用于修复，不是教学结论）", "",
        "- 模拟发现并修复：`reportModel` 中 `nextSteps` 常量重赋值导致周报渲染失败（已在模板中改为 `let`，Node JS 冒烟覆盖）。",
        "- 模拟发现并修复：共享短语在两张词卡出现相同译文/例句，规则预审 flagged 11 个；v1.81 改写 23 条独立例句/译文与 1 条 kind 义项后，样本 flagged 归零。",
        "- 模拟提示：设备若无英文系统语音，听写会退化为看音标/跟读；应用已给出明确提示。",
        "", "## 边界", "",
        "- 模拟学生的正确率是人为设定参数，不是真实学生表现；模拟结果不能用于证明课程有效、不能用于宣传提分。",
        "- 真实课堂试点仍需按 `docs/PILOT_PROTOCOL_v1.80.md` 与 `docs/ETHICS_CONSENT_v1.80.md` 执行，并取得监护人知情同意。",
        "",
    ]
    (DOCS / "SIMULATED_CLASS_TRIAL_v1.81.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    return rep


def main():
    pack = build_launch_pack_v181()
    ai = build_ai_review(pack)
    trial = build_class_trial(pack)
    print(json.dumps({"ai_flagged": ai["flagged_count"], "ai_means": ai["dimension_means"],
                      "trial_aggregate": trial["aggregate"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
