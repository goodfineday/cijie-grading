"""v1.68 效度压力测试：1,000 名 AI 模拟学生 × 120 题，含缺失、随意作答、DIF 与拟合诊断。

严格声明：
- 全部作答为 synthetic_demo（AI 模拟），不是真人数据，不构成真实效度或公平性证据；
- 目的：在没有真实学生样本时，对 2PL/信度/信息量/拟合/DIF 管线做更大规模压力测试，
  并验证“校准准入护栏”会拒绝任何模拟数据；
- 输出强制 synthetic=true / human_data=false / real_evidence=false。
"""
from __future__ import annotations

import csv
import json
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cijie.calibration import spearman  # noqa: E402
from cijie.psychometrics_v167 import _sigmoid, cronbach_alpha, mantel_haenszel_dif, split_half_reliability  # noqa: E402
from cijie.psychometrics_v168 import calibration_gate, fit_2pl_with_diagnostics  # noqa: E402
from cijie.sdk import _rows  # noqa: E402

SEED = 20261268
N_PERSONS = 1000
N_ITEMS = 120
N_DIF_ITEMS = 4
DIF_SHIFT = 1.0
CARELESS_RATE = 0.03
PARTIAL_RATE = 0.05
PARTIAL_MISSING = 0.30
OUT_DIR = ROOT / "out" / "v168_validation"
REPORT_DIR = ROOT / "reports" / "v1.18"
REPORT_JSON = REPORT_DIR / "validity_stress_v168.json"
REPORT_MD = REPORT_DIR / "validity_stress_v168.md"
IRT_TSV = REPORT_DIR / "validity_stress_v168_2pl.tsv"
DIF_TSV = REPORT_DIR / "validity_stress_v168_dif.tsv"
RAW_CSV = OUT_DIR / "simulated_responses.csv"


def _pearson(x, y) -> float:
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    num = sum((a - mx) * (b - my) for a, b in zip(x, y))
    dx = math.sqrt(sum((a - mx) ** 2 for a in x))
    dy = math.sqrt(sum((b - my) ** 2 for b in y))
    return num / (dx * dy) if dx > 0 and dy > 0 else 0.0


def select_items(seed: int) -> List[Dict[str, Any]]:
    rng = random.Random(seed)
    rows = [r for r in _rows() if r.get("word") and r.get("cji")]
    ordered = sorted(rows, key=lambda r: (float(r.get("cji", 0)), str(r.get("word", ""))))
    n = len(ordered)
    # 按 CJI 分 12 层，每层抽 10 题，覆盖全难度带
    strata = [ordered[i * n // 12:(i + 1) * n // 12] for i in range(12)]
    picked = []
    for s in strata:
        picked.extend(rng.sample(s, N_ITEMS // 12))
    cjis = [float(r["cji"]) for r in picked]
    mu = sum(cjis) / len(cjis)
    sd = math.sqrt(sum((x - mu) ** 2 for x in cjis) / (len(cjis) - 1)) or 1.0
    out = []
    for r in sorted(picked, key=lambda x: (float(x["cji"]), str(x["word"]))):
        cji = float(r["cji"])
        z = (cji - mu) / sd
        b_true = max(-2.4, min(2.4, 1.6 * z + rng.gauss(0.0, 0.15)))
        a_true = max(0.55, min(2.2, math.exp(rng.gauss(-0.05, 0.28))))
        out.append({
            "item_id": str(r["word"]).strip().lower(),
            "cji": round(cji, 4),
            "grade_band": r.get("grade_band", ""),
            "true_discrimination": round(a_true, 4),
            "true_difficulty": round(b_true, 4),
        })
    assert len(out) == N_ITEMS
    return out


def main() -> int:
    t0 = time.time()
    rng = random.Random(SEED)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    items = select_items(SEED)
    n = len(items)
    cand = [i for i, it in enumerate(items) if -1.0 <= it["true_difficulty"] <= 1.0 and it["true_discrimination"] >= 0.9]
    if len(cand) < N_DIF_ITEMS:
        cand = list(range(n))
    step = max(1, len(cand) // N_DIF_ITEMS)
    injected_idx = sorted({cand[min(len(cand) - 1, step * k + step // 2)] for k in range(N_DIF_ITEMS)})
    injected_ids = [items[i]["item_id"] for i in injected_idx]

    persons: List[Dict[str, Any]] = []
    responses: List[List[Optional[int]]] = []
    raw_rows: List[Dict[str, Any]] = []
    missing_cells = 0
    for j in range(N_PERSONS):
        pid = f"s{j+1:04d}"
        group = "A" if j % 2 == 0 else "B"
        careless = rng.random() < CARELESS_RATE
        partial = (not careless) and rng.random() < PARTIAL_RATE
        theta = rng.gauss(0.0, 1.0)
        row: List[Optional[int]] = []
        for i, it in enumerate(items):
            p = _sigmoid(it["true_discrimination"] * (theta - it["true_difficulty"]))
            if group == "B" and i in injected_idx:
                p = _sigmoid(it["true_discrimination"] * (theta - it["true_difficulty"]) + DIF_SHIFT)
            if careless:
                p = 0.5
            y = 1 if rng.random() < p else 0
            if partial and rng.random() < PARTIAL_MISSING:
                row.append(None)
                missing_cells += 1
                raw_rows.append({"participant_id": pid, "item_id": it["item_id"], "correct": "", "group": group, "careless": int(careless), "partial": int(partial)})
            else:
                row.append(y)
                raw_rows.append({"participant_id": pid, "item_id": it["item_id"], "correct": y, "group": group, "careless": int(careless), "partial": int(partial)})
        persons.append({"participant_id": pid, "group": group, "careless": careless, "partial": partial, "theta": theta})
        responses.append(row)

    with RAW_CSV.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["participant_id", "item_id", "correct", "group", "careless", "partial"])
        w.writeheader()
        w.writerows(raw_rows)

    names = [it["item_id"] for it in items]
    pid_names = [p["participant_id"] for p in persons]
    alpha = cronbach_alpha(responses)
    split = split_half_reliability(responses)
    fit = fit_2pl_with_diagnostics(responses, item_names=names, person_names=pid_names, n_quad=9, max_iter=35)
    est_by = {x["item_id"]: x for x in fit["item_parameters"]}
    b_true = [it["true_difficulty"] for it in items]
    a_true = [it["true_discrimination"] for it in items]
    b_est = [est_by[w]["difficulty"] for w in names]
    a_est = [est_by[w]["discrimination"] for w in names]
    recovery = {
        "difficulty_pearson": round(_pearson(b_true, b_est), 4),
        "difficulty_spearman": round(spearman(b_true, b_est) or 0.0, 4),
        "difficulty_rmse": round(math.sqrt(sum((x - y) ** 2 for x, y in zip(b_true, b_est)) / n), 4),
        "discrimination_pearson": round(_pearson(a_true, a_est), 4),
        "discrimination_spearman": round(spearman(a_true, a_est) or 0.0, 4),
        "discrimination_rmse": round(math.sqrt(sum((x - y) ** 2 for x, y in zip(a_true, a_est)) / n), 4),
        "cji_vs_estimated_difficulty_spearman": round(spearman([it["cji"] for it in items], b_est) or 0.0, 4),
        "note": "恢复度仅针对模拟真值；不代表真实学生样本上的参数精度。",
    }

    item_fit = {x["item_id"]: x for x in fit["item_fit"]}
    misfit_items = [x for x in fit["item_fit"] if x["outfit_mnsq"] > 1.5 or x["infit_mnsq"] > 1.5]
    pf = fit["person_fit"]
    careless_ids = {p["participant_id"] for p in persons if p["careless"]}
    normal_ids = {p["participant_id"] for p in persons if not p["careless"]}
    care_out = [x["outfit_mnsq"] for x in pf if x["person_id"] in careless_ids]
    norm_out = [x["outfit_mnsq"] for x in pf if x["person_id"] in normal_ids]

    dif = mantel_haenszel_dif(responses, [p["group"] for p in persons], item_names=names, n_strata=10)
    flagged = {x["item_id"] for x in dif["flagged_items"]}

    # 零 DIF 原假设下的错误发现率标定（20 次重复，300 人 × 40 题）
    null_reps = 20
    null_persons, null_items = 300, 40
    null_flags = 0
    for r in range(null_reps):
        rr = random.Random(1000 + r)
        a_null = [max(0.6, min(2.0, math.exp(rr.gauss(0.0, 0.25)))) for _ in range(null_items)]
        b_null = [rr.uniform(-2.0, 2.0) for _ in range(null_items)]
        mat = []
        grp = []
        for j in range(null_persons):
            th = rr.gauss(0.0, 1.0)
            g = "A" if j % 2 == 0 else "B"
            grp.append(g)
            mat.append([1 if rr.random() < _sigmoid(a_null[i] * (th - b_null[i])) else 0 for i in range(null_items)])
        d0 = mantel_haenszel_dif(mat, grp, n_strata=10)
        null_flags += d0["flagged_count"]

    gate = calibration_gate(
        data_origin="synthetic_demo", n_participants=N_PERSONS, n_items=N_ITEMS,
        ethics_approved=False, guardian_consent=False, human_review=False, pre_registered=False,
    )

    summary = {
        "version": "1.68.0",
        "framework": "CiJie-Validity-Stress-v1.68",
        "data_origin": "synthetic_demo",
        "synthetic": True,
        "human_data": False,
        "real_evidence": False,
        "disclaimer": "全部作答为 AI 模拟（synthetic_demo），仅用于工具链压力测试与教学演示；不得作为真实效度、公平性或教学增益证据。",
        "design": {
            "seed": SEED,
            "n_persons": N_PERSONS,
            "n_items": N_ITEMS,
            "n_responses_planned": N_PERSONS * N_ITEMS,
            "missing_cells": missing_cells,
            "careless_persons": len(careless_ids),
            "partial_persons": sum(1 for p in persons if p["partial"]),
            "groups": {"A": N_PERSONS // 2, "B": N_PERSONS // 2},
            "injected_dif_items": injected_ids,
            "injected_dif_shift_logit_group_B": DIF_SHIFT,
            "generative_model": "theta~N(0,1); b=clip(1.6*z(CJI)+N(0,0.15^2),±2.4); a=exp(N(-0.05,0.28^2)) clipped [0.55,2.2]; 2PL + 4 DIF items + 3% careless + 5% partial missing",
        },
        "reliability": {"cronbach_alpha_complete_cases": alpha, "split_half": split, "complete_respondents": sum(1 for r in responses if all(x is not None for x in r))},
        "irt_2pl": {
            "converged": fit["converged"],
            "iterations": fit["iterations"],
            "n_quad": fit["n_quad"],
            "discrimination_summary": fit["discrimination_summary"],
            "recovery": recovery,
            "mean_item_outfit": fit["mean_outfit"],
            "mean_item_infit": fit["mean_infit"],
            "misfit_items_count": len(misfit_items),
            "misfit_items": [x["item_id"] for x in misfit_items],
            "test_information": fit["test_information"],
            "marginal_reliability": fit["marginal_reliability"],
            "person_outfit": {
                "normal_mean": round(sum(norm_out) / len(norm_out), 4) if norm_out else None,
                "careless_mean": round(sum(care_out) / len(care_out), 4) if care_out else None,
                "note": "仅用于展示人拟合对随机作答的敏感性；不是真人数据结论。",
            },
        },
        "dif": {
            "method": dif["method"],
            "flagged_count": dif["flagged_count"],
            "flagged_items": sorted(flagged),
            "injected_items": sorted(injected_ids),
            "true_positive_count": len(set(injected_ids) & flagged),
            "false_positive_count": len(flagged - set(injected_ids)),
            "null_data_false_flag_rate_per_item": round(null_flags / (null_reps * null_items), 4),
            "null_reps": null_reps,
            "null_design": {"n_persons": null_persons, "n_items": null_items, "no_dif": True},
            "note": "注入效应检出与零 DIF 误报率仅反映模拟条件下 MH-DIF 管线行为；不是真人群体公平性证据。",
        },
        "calibration_gate_demo": gate,
        "runtime_seconds": round(time.time() - t0, 1),
    }
    REPORT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    with IRT_TSV.open("w", encoding="utf-8-sig", newline="") as fh:
        fields = ["item_id", "grade_band", "cji", "true_discrimination", "true_difficulty", "discrimination", "difficulty", "alpha_se", "difficulty_se", "p_correct", "infit_mnsq", "outfit_mnsq"]
        w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t")
        w.writeheader()
        for it in items:
            e = est_by[it["item_id"]]
            f = item_fit.get(it["item_id"], {})
            w.writerow({"item_id": it["item_id"], "grade_band": it["grade_band"], "cji": it["cji"],
                        "true_discrimination": it["true_discrimination"], "true_difficulty": it["true_difficulty"],
                        "discrimination": e["discrimination"], "difficulty": e["difficulty"],
                        "alpha_se": e.get("alpha_se"), "difficulty_se": e.get("difficulty_se"), "p_correct": e.get("p_correct"),
                        "infit_mnsq": f.get("infit_mnsq"), "outfit_mnsq": f.get("outfit_mnsq")})
    with DIF_TSV.open("w", encoding="utf-8-sig", newline="") as fh:
        fields = ["item_id", "injected_dif", "mh_odds_ratio", "delta_mh", "cmh_chi2", "p_value", "ets_class"]
        w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t")
        w.writeheader()
        for x in dif["items"]:
            w.writerow({"item_id": x["item_id"], "injected_dif": x["item_id"] in set(injected_ids),
                        "mh_odds_ratio": x["mh_odds_ratio"], "delta_mh": x["delta_mh"], "cmh_chi2": x["cmh_chi2"],
                        "p_value": x["p_value"], "ets_class": x["ets_class"]})

    md = [
        "# 词阶 CiJie v1.68 效度压力测试报告（AI 模拟学生）",
        "",
        "> **声明**：本报告全部为 `synthetic_demo`，`synthetic=true / human_data=false / real_evidence=false`。仅用于验证工具链在更大规模、含缺失/随意作答/DIF 条件下的行为，**不是**真人效度证据。",
        "",
        f"- 设计：{N_PERSONS} 名模拟学生 × {N_ITEMS} 题 = {N_PERSONS*N_ITEMS:,} 条计划作答；缺失单元 {missing_cells}；随意作答者 {len(careless_ids)} 人（{CARELESS_RATE:.0%}）；部分缺失者 {summary['design']['partial_persons']} 人（{PARTIAL_RATE:.0%}，缺失 {PARTIAL_MISSING:.0%} 题项）。",
        f"- 生成机制：{summary['design']['generative_model']}",
        "",
        "## 1. 2PL MML-EM 恢复与拟合",
        f"- 收敛：{fit['converged']}；迭代 {fit['iterations']} 次。",
        f"- 难度恢复：ρ={recovery['difficulty_spearman']}, r={recovery['difficulty_pearson']}, RMSE={recovery['difficulty_rmse']}。",
        f"- 区分度恢复：ρ={recovery['discrimination_spearman']}, r={recovery['discrimination_pearson']}, RMSE={recovery['discrimination_rmse']}。",
        f"- CJI 与估计难度 ρ={recovery['cji_vs_estimated_difficulty_spearman']}（模拟生成机制下）。",
        f"- 题项拟合：平均 outfit={fit['mean_outfit']}，平均 infit={fit['mean_infit']}；outfit/infit>1.5 的题项 {len(misfit_items)} 个。",
        f"- 边际信度：{(fit.get('marginal_reliability') or {}).get('marginal_reliability')}；完整作答者 α={alpha}；分半 Spearman-Brown={(split or {}).get('spearman_brown')}。",
        f"- 人拟合：正常模拟学生平均 outfit={summary['irt_2pl']['person_outfit']['normal_mean']}；随机作答者平均 outfit={summary['irt_2pl']['person_outfit']['careless_mean']}。",
        "",
        "## 2. MH-DIF 压力测试",
        f"- 注入 {N_DIF_ITEMS} 个 DIF 题项（对 B 组 +{DIF_SHIFT} logit）：{', '.join(injected_ids)}。",
        f"- 检出 B/C 级 {dif['flagged_count']} 个：{', '.join(sorted(flagged)) or '无'}；注入命中 {len(set(injected_ids) & flagged)}/{N_DIF_ITEMS}；非注入误报 {len(flagged - set(injected_ids))} 个。",
        f"- 零 DIF 重复模拟（{null_reps} 次 × {null_persons} 人 × {null_items} 题）每题目平均误报率：{summary['dif']['null_data_false_flag_rate_per_item']:.4f}。",
        "",
        "## 3. 校准准入护栏演示",
        f"- 对本次模拟数据请求 `calibration_gate`：eligible={gate['eligible']}；拒绝原因：{', '.join(gate['reasons'])}。",
        f"- 规则：只有真实数据、≥300 人、≥40 题、伦理批准、监护人同意、真人复核、预注册分析全部满足，才允许进入正式阈值校准。",
        "",
        "## 4. 诚实边界",
        "- 以上所有数字都是模拟条件下的管线自检；不得对外表述为“真实学生效度”“真人 DIF”或“教学增益”。",
        "- 真实效度仍需按 `docs/PILOT_PROTOCOL_v1.68.md` 完成伦理审查、知情同意、匿名采集与真人分析。",
        "",
    ]
    REPORT_MD.write_text("\n".join(md), encoding="utf-8")
    print(json.dumps({
        "runtime": summary["runtime_seconds"], "converged": fit["converged"], "iterations": fit["iterations"],
        "alpha": alpha, "reliability": fit.get("marginal_reliability"),
        "recovery": recovery, "mean_outfit": fit["mean_outfit"], "misfit": len(misfit_items),
        "dif_flagged": dif["flagged_count"], "dif_tp": len(set(injected_ids) & flagged),
        "dif_fp": len(flagged - set(injected_ids)), "null_fpr": summary["dif"]["null_data_false_flag_rate_per_item"],
        "person_outfit": summary["irt_2pl"]["person_outfit"], "gate": gate["eligible"],
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())