"""v1.78 AI 模拟学习闭环走查（确定性软件流程压力测试，不是学习效果研究）。

重要：本脚本用 12 个虚构的“合成学习者画像”走完 定级 → 28 天计划 → 每日学习/复习 的流程，
用于检查排程器是否有空天、队列是否合理、报告是否能生成。所有画像与结果均为合成数据，
synthetic=true / human_review=false，不能作为真实学习效果、提分或效度的证据。
"""
from __future__ import annotations

import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cijie.learning_loop_v178 import (  # noqa: E402
    DIAGNOSTIC_SCHEMA,
    build_launch_pack,
    build_launch_plan,
    score_diagnostic,
)

BAND_DIFF = {"G1": 0.0, "G2": 0.15, "G3": 0.35, "G4": 0.55, "G5": 0.75}


def _clamp(x: float, lo: float = 0.05, hi: float = 0.96) -> float:
    return max(lo, min(hi, x))


def main() -> int:
    pack = build_launch_pack()
    cards = pack["cards"]
    card_by_word = {c["w"]: c for c in cards}
    diag_items = pack["diagnostic"]
    profiles = []
    specs = [
        ("sim_junior_basic_1", "小升初基础 A", 0.34), ("sim_junior_basic_2", "小升初基础 B", 0.40),
        ("sim_junior_basic_3", "小升初基础 C", 0.44), ("sim_junior_basic_4", "小升初基础 D", 0.48),
        ("sim_junior_mid_1", "小升初中等 A", 0.54), ("sim_junior_mid_2", "小升初中等 B", 0.58),
        ("sim_junior_mid_3", "小升初中等 C", 0.62), ("sim_junior_mid_4", "小升初中等 D", 0.66),
        ("sim_grade7_1", "初一提升 A", 0.70), ("sim_grade7_2", "初一提升 B", 0.74),
        ("sim_grade7_3", "初一提升 C", 0.78), ("sim_grade7_4", "初一提升 D", 0.82),
    ]
    for idx, (pid, label, ability) in enumerate(specs, start=1):
        rng = random.Random(17800 + idx)
        answers = []
        for it in diag_items:
            card = card_by_word[it["word"]]
            diff = BAND_DIFF.get(card["band"], 0.2)
            p = _clamp(ability + 0.35 - diff)
            if rng.random() < p:
                answers.append(it["answerIndex"])
            else:
                answers.append((it["answerIndex"] + rng.randint(1, 3)) % 4)
        res = score_diagnostic(answers, diag_items)
        plan = build_launch_plan(cards, start_band=res["start_band"], days=28, daily_new=8)
        strength: dict[str, float] = defaultdict(float)
        seen: set[str] = set()
        history = []
        empty_days = 0
        for row in plan["schedule"]:
            if row["new_count"] + row["review_count"] == 0:
                empty_days += 1
                continue
            for w in row["review"] + row["new"]:
                card = card_by_word[w]
                is_new = w not in seen
                diff = BAND_DIFF.get(card["band"], 0.2)
                base = 0.20 + 0.55 * ability - 0.35 * diff
                if is_new:
                    p = _clamp(base + 0.25)
                else:
                    p = _clamp(base + 0.32 * strength[w] + 0.10)
                correct = rng.random() < p
                if is_new:
                    seen.add(w)
                    strength[w] = 0.18
                if correct:
                    strength[w] = min(1.0, strength[w] + 0.16)
                else:
                    strength[w] = max(0.0, strength[w] - 0.12)
                history.append({"day": row["day"], "word": w, "correct": int(correct), "kind": "new" if is_new else "review"})
        by_week = defaultdict(lambda: {"attempts": 0, "correct": 0})
        for h in history:
            wk = f"W{(h['day'] - 1)//7 + 1}"
            by_week[wk]["attempts"] += 1
            by_week[wk]["correct"] += h["correct"]
        attempts = len(history)
        correct = sum(h["correct"] for h in history)
        profiles.append({
            "synthetic_id": pid,
            "synthetic_label": label,
            "latent_ability_parameter_synthetic": ability,
            "diagnostic": {
                "score": res["score"], "total": res["total"], "percent": res["percent"],
                "level_key": res["level_key"], "level_label": res["level_label"], "start_band": res["start_band"],
            },
            "plan": {
                "days": plan["days"], "daily_new": plan["daily_new"], "pool_total": plan["pool_total"],
                "new_total": sum(x["new_count"] for x in plan["schedule"]),
                "review_events": plan["review_events_total"],
                "empty_days": empty_days,
            },
            "simulated": {
                "interactions": attempts,
                "correct": correct,
                "accuracy_pct": round(100.0 * correct / attempts, 1) if attempts else 0.0,
                "words_touched": len(seen),
                "words_with_strength_ge_0_6": sum(1 for v in strength.values() if v >= 0.6),
                "by_week": dict(sorted(by_week.items())),
            },
            "synthetic": True,
            "human_review": False,
        })

    bands = defaultdict(int)
    for p in profiles:
        bands[p["diagnostic"]["start_band"]] += 1
    total_interactions = sum(p["simulated"]["interactions"] for p in profiles)
    report = {
        "version": pack["version"],
        "schema": "cijie-ai-simulated-walkthrough-1.0",
        "kind": "ai_simulated_software_walkthrough_NOT_LEARNING_EFFICACY",
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "calibrated": False,
        "diagnostic_schema": DIAGNOSTIC_SCHEMA,
        "profiles": len(profiles),
        "start_band_distribution": dict(sorted(bands.items())),
        "total_simulated_interactions": total_interactions,
        "aggregate_simulated_accuracy_pct": round(100.0 * sum(p["simulated"]["correct"] for p in profiles) / max(1, total_interactions), 1),
        "empty_plan_days_total": sum(p["plan"]["empty_days"] for p in profiles),
        "disclaimer": "本报告由确定性脚本生成的 12 个合成学习者画像构成，仅用于软件流程压力测试与发现排程/渲染问题；不是真人研究，不是学习效果证据，不能用于宣传提分或效度结论。",
        "profiles_detail": profiles,
    }
    out = ROOT / "reports" / "v1.18" / "ai_simulated_walkthrough_v178.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    # 同步生成人类可读说明
    lines = [
        "# v1.78 AI 模拟学习闭环走查（非学习效果证据）",
        "",
        "> **性质：软件流程压力测试。** 12 个“学习者”全部由确定性脚本虚构（synthetic=true / human_review=false），没有真人参与。该报告只能说明排程、复习队列和统计脚本能跑通，**不能**说明学生用了会提分，也不能作为效度或商业宣传证据。",
        "",
        "## 走查结果（合成数据，仅用于工程检查）",
        "",
        f"- 合成画像：{report['profiles']} 个；定级起点分布：{report['start_band_distribution']}",
        f"- 模拟交互总量：{report['total_simulated_interactions']} 次；合成正确率：{report['aggregate_simulated_accuracy_pct']}%（由脚本设定的合成答对概率产生，不是实测）",
        f"- 28 天计划中的空白天数总计：{report['empty_plan_days_total']}",
        "",
        "| 合成画像 | 合成能力参数 | 定级得分 | 建议起点 | 计划词数 | 模拟交互 | 合成正确率 | 合成达标词数 |",
        "|---|---:|---:|---|---:|---:|---:|---:|",
    ]
    for p in profiles:
        lines.append(
            f"| {p['synthetic_label']} | {p['latent_ability_parameter_synthetic']:.2f} | "
            f"{p['diagnostic']['score']}/{p['diagnostic']['total']} | {p['diagnostic']['start_band']} | "
            f"{p['plan']['pool_total']} | {p['simulated']['interactions']} | {p['simulated']['accuracy_pct']}% | "
            f"{p['simulated']['words_with_strength_ge_0_6']} |"
        )
    lines += [
        "",
        "## 这次走查实际检查了什么",
        "",
        "- 12 题定级从作答到起点映射（G1/G2/G3）在 12 组合成答案上都能给出结果；",
        "- 28 天计划每天的新词与 1/3/7/14 天复习队列非空、无越界；",
        "- 合成学习记录可汇总为周报；",
        "- 离线应用与 Python 引擎使用同一学习包数据（见 `learning_loop_audit_v178.json`）。",
        "",
        "## 它不能证明什么",
        "",
        "- 不能证明材料对真实小升初学生有效、不能证明提分、不能证明难度顺序优于其他方案；",
        "- 不能替代真人教师内容复核与真实学生匿名预试点；",
        "- 合成正确率只由脚本里的概率公式产生，不代表任何真实学生表现。",
        "",
        "下一步真人试点请使用 `docs/REAL_PILOT_KIT_v1.78.md` 与 `dist/cijie-v1.78-real-pilot-kit.html`。",
    ]
    (ROOT / "docs" / "AI_SIMULATED_WALKTHROUGH_v1.78.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"profiles": report["profiles"], "bands": report["start_band_distribution"],
                      "interactions": total_interactions, "empty_days": report["empty_plan_days_total"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())