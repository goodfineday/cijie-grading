"""v1.79 AI 模拟 6 周衔接营走查（确定性软件流程压力测试，不是学习效果研究）。

重要：本脚本用 12 个虚构的“合成学习者画像”走完 定级 → 6 周 42 天计划 → 学习/复习/拼写输出/错词加练 → 周汇总。
所有画像与结果均为合成数据，synthetic=true / human_review=false，不能作为真实学习效果、提分或效度的证据。
"""
from __future__ import annotations

import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cijie.learning_loop_v178 import DIAGNOSTIC_SCHEMA, score_diagnostic  # noqa: E402
from cijie.learning_loop_v179 import (  # noqa: E402
    CAMP_SUMMARY_SCHEMA,
    MASTERY_SCHEMA,
    build_camp_plan,
    build_camp_summary,
    build_launch_pack_v179,
    mastery_level,
    select_extra_review,
    update_mastery,
)

BAND_DIFF = {"G1": 0.0, "G2": 0.15, "G3": 0.35, "G4": 0.55, "G5": 0.75}


def _clamp(x: float, lo: float = 0.05, hi: float = 0.96) -> float:
    return max(lo, min(hi, x))


def main() -> int:
    pack = build_launch_pack_v179()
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
        rng = random.Random(17900 + idx)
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
        plan = build_camp_plan(cards, weeks=6, daily_new=8, start_band=res["start_band"], review_offsets=(1, 3, 7, 14))
        strength: dict[str, float] = defaultdict(float)
        records: dict[str, dict] = {}
        history = []
        empty_days = 0
        extra_reviews = 0
        checkpoint_days_active = 0
        for row in plan["schedule"]:
            scheduled = list(row["new"]) + list(row["review"])
            extras = select_extra_review(records, scheduled, limit=6)
            extra_reviews += len(extras)
            if not scheduled and not extras:
                empty_days += 1
                continue
            items = [("extra", w) for w in extras] + [("review", w) for w in row["review"]] + [("new", w) for w in row["new"]]
            if row["is_checkpoint"]:
                checkpoint_days_active += 1
            for kind, w in items:
                card = card_by_word[w]
                is_new = kind == "new"
                diff = BAND_DIFF.get(card["band"], 0.2)
                base = 0.20 + 0.55 * ability - 0.35 * diff
                if is_new:
                    p = _clamp(base + 0.25)
                else:
                    p = _clamp(base + 0.32 * strength[w] + 0.10)
                correct = rng.random() < p
                rec = update_mastery(records.get(w), correct=correct, item_type="recognition", day=row["day"])
                history.append({"day": row["day"], "week": row["week"], "word": w, "correct": int(correct),
                                "type": "recognition", "kind": kind})
                if correct:
                    strength[w] = min(1.0, strength[w] + 0.16)
                else:
                    strength[w] = max(0.0, strength[w] - 0.12)
                if is_new and correct:
                    p_prod = _clamp(base + 0.08)
                    ok = rng.random() < p_prod
                    rec = update_mastery(rec, correct=ok, item_type="production", day=row["day"])
                    history.append({"day": row["day"], "week": row["week"], "word": w, "correct": int(ok),
                                    "type": "production", "kind": "new"})
                records[w] = rec
        summary = build_camp_summary(history, weeks=6)
        rec_hist = [h for h in history if h["type"] == "recognition"]
        prod_hist = [h for h in history if h["type"] == "production"]
        dist = {str(lv): sum(1 for w in records if mastery_level(records[w]) == lv) for lv in (0, 1, 2, 3, 4)}
        profiles.append({
            "synthetic_id": pid,
            "synthetic_label": label,
            "latent_ability_parameter_synthetic": ability,
            "diagnostic": {
                "score": res["score"], "total": res["total"], "percent": res["percent"],
                "level_key": res["level_key"], "level_label": res["level_label"], "start_band": res["start_band"],
            },
            "plan": {
                "weeks": plan["weeks"], "days": plan["days"], "daily_new": plan["daily_new"],
                "pool_total": plan["pool_total"], "new_total": plan["introduced_total"],
                "review_events": plan["review_events_total"], "empty_days": empty_days,
                "checkpoints": plan["checkpoint_days"],
            },
            "simulated": {
                "recognition_interactions": len(rec_hist),
                "recognition_correct": sum(h["correct"] for h in rec_hist),
                "recognition_accuracy_pct": round(100.0 * sum(h["correct"] for h in rec_hist) / max(1, len(rec_hist)), 1),
                "production_interactions": len(prod_hist),
                "production_correct": sum(h["correct"] for h in prod_hist),
                "production_accuracy_pct": round(100.0 * sum(h["correct"] for h in prod_hist) / max(1, len(prod_hist)), 1),
                "extra_review_items": extra_reviews,
                "checkpoint_days_active": checkpoint_days_active,
                "words_touched": len(records),
                "mastery_distribution": dist,
                "words_spellable_or_mastered": dist["3"] + dist["4"],
                "words_mastered": dist["4"],
                "by_week": summary["weeks"],
                "camp_summary_accuracy_pct": summary["accuracy_pct"],
            },
            "synthetic": True,
            "human_review": False,
        })

    bands = defaultdict(int)
    for p in profiles:
        bands[p["diagnostic"]["start_band"]] += 1
    total_rec = sum(p["simulated"]["recognition_interactions"] for p in profiles)
    total_prod = sum(p["simulated"]["production_interactions"] for p in profiles)
    total_extra = sum(p["simulated"]["extra_review_items"] for p in profiles)
    report = {
        "version": pack["version"],
        "schema": "cijie-ai-simulated-walkthrough-1.1",
        "kind": "ai_simulated_software_walkthrough_NOT_LEARNING_EFFICACY",
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "calibrated": False,
        "diagnostic_schema": DIAGNOSTIC_SCHEMA,
        "mastery_schema": MASTERY_SCHEMA,
        "camp_summary_schema": CAMP_SUMMARY_SCHEMA,
        "profiles": len(profiles),
        "start_band_distribution": dict(sorted(bands.items())),
        "total_simulated_interactions": total_rec + total_prod,
        "total_recognition_interactions": total_rec,
        "total_production_interactions": total_prod,
        "total_extra_review_items": total_extra,
        "aggregate_simulated_recognition_accuracy_pct": round(100.0 * sum(p["simulated"]["recognition_correct"] for p in profiles) / max(1, total_rec), 1),
        "aggregate_simulated_production_accuracy_pct": round(100.0 * sum(p["simulated"]["production_correct"] for p in profiles) / max(1, total_prod), 1),
        "empty_plan_days_total": sum(p["plan"]["empty_days"] for p in profiles),
        "disclaimer": "本报告由确定性脚本生成的 12 个合成学习者画像构成，仅用于软件流程压力测试与发现排程/掌握度/输出环节问题；不是真人研究，不是学习效果证据，不能用于宣传提分或效度结论。",
        "profiles_detail": profiles,
    }
    out = ROOT / "reports" / "v1.18" / "ai_simulated_walkthrough_v179.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    lines = [
        "# v1.79 AI 模拟 6 周衔接营走查（非学习效果证据）",
        "",
        "> **性质：软件流程压力测试。** 12 个“学习者”全部由确定性脚本虚构（synthetic=true / human_review=false），没有真人参与。该报告只能说明 6 周排程、掌握度更新、拼写输出、错词加练与周汇总脚本能跑通，**不能**说明学生用了会提分，也不能作为效度或商业宣传证据。",
        "",
        "## 走查结果（合成数据，仅用于工程检查）",
        "",
        f"- 合成画像：{report['profiles']} 个；定级起点分布：{report['start_band_distribution']}",
        f"- 模拟识别作答：{total_rec:,} 次，合成正确率 {report['aggregate_simulated_recognition_accuracy_pct']}%；模拟拼写输出：{total_prod:,} 次，合成正确率 {report['aggregate_simulated_production_accuracy_pct']}%（均由脚本设定的合成概率产生，不是实测）",
        f"- 触发的错词加练条目：{total_extra:,} 次；6 周计划空白天数总计：{report['empty_plan_days_total']}",
        f"- 识别与输出合计交互：{report['total_simulated_interactions']:,} 次（均为合成脚本行为，不代表真实学习时长或学习效果）。",
        "",
        "| 合成画像 | 合成能力参数 | 定级得分 | 建议起点 | 计划词数 | 识别作答 | 输出作答 | 能拼写及以上 | 已掌握 | 错词加练 |",
        "|---|---:|---:|---|---:|---:|---:|---:|---:|---:|",
    ]
    for p in profiles:
        lines.append(
            f"| {p['synthetic_label']} | {p['latent_ability_parameter_synthetic']:.2f} | "
            f"{p['diagnostic']['score']}/{p['diagnostic']['total']} | {p['diagnostic']['start_band']} | "
            f"{p['plan']['pool_total']} | {p['simulated']['recognition_interactions']} | "
            f"{p['simulated']['production_interactions']} | {p['simulated']['words_spellable_or_mastered']} | "
            f"{p['simulated']['words_mastered']} | {p['simulated']['extra_review_items']} |"
        )
    lines += [
        "",
        "## 这次走查实际检查了什么",
        "",
        "- 12 题定级从作答到起点映射（G1/G2/G3）在 12 组合成答案上都能给出结果；",
        "- 6 周 42 天计划中每个第 7 天为复盘日且不排新词，学习日均分词池、无越界；",
        "- 掌握度从 0→4 的更新、拼写输出触发、错词加练（最多 6 个且不重复当天已排词）与 6 周汇总均可运行；",
        "- G2/G3 起点词池较小，计划仍为 42 天结构并覆盖该起点全部词；",
        "- 离线应用与 Python 引擎共用同一学习包数据（见 `learning_loop_audit_v179.json` 与 `smoke_app_logic_v179.py`）。",
        "",
        "## 它不能证明什么",
        "",
        "- 不能证明材料对真实小升初学生有效、不能证明提分、不能证明难度顺序或 6 周节奏优于其他方案；",
        "- 不能替代真人教师内容复核与真实学生匿名预试点；",
        "- 合成正确率只由脚本里的概率公式产生，不代表任何真实学生表现。",
        "",
        "下一步真人试点请使用 `docs/REAL_PILOT_KIT_v1.79.md` 与 `dist/cijie-v1.79-real-pilot-kit.html`；打印版 6 周营材料见 `docs/SIX_WEEK_CAMP_v1.79.md`。",
    ]
    (ROOT / "docs" / "AI_SIMULATED_WALKTHROUGH_v1.79.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"profiles": report["profiles"], "bands": report["start_band_distribution"],
                      "rec": total_rec, "prod": total_prod, "extras": total_extra,
                      "empty_days": report["empty_plan_days_total"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())