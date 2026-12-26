"""v1.66 语义质量金标准审计：120 条分层样本 + 两位 AI 模拟评分员一致性。

注意：两位评分员均为 AI 模拟角色（synthetic=true / human_review=false），
本报告不是真人双盲信度，也不构成全库语义准确率估计。
"""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GOLD = ROOT / "data" / "cijie_semantic_gold_v166.tsv"
OUT = ROOT / "reports" / "v1.18" / "semantic_audit_v166.json"
DIMS = ("accuracy_1_5", "naturalness_1_5", "age_fit_1_5", "translation_1_5")


def weighted_kappa(a: list[int], b: list[int], k: int = 5) -> float:
    """二次加权 Cohen's kappa（quadratic weighted kappa）。"""
    n = len(a)
    if n == 0:
        return 0.0
    obs = [[0] * k for _ in range(k)]
    for x, y in zip(a, b):
        obs[x - 1][y - 1] += 1
    row = [sum(obs[i]) for i in range(k)]
    col = [sum(obs[i][j] for i in range(k)) for j in range(k)]
    num = den = 0.0
    for i in range(k):
        for j in range(k):
            w = ((i - j) ** 2) / ((k - 1) ** 2)
            e = row[i] * col[j] / n
            num += w * obs[i][j]
            den += w * e
    return 1.0 if den == 0 else round(1.0 - num / den, 4)


def main() -> int:
    rows = list(csv.DictReader(GOLD.open(encoding="utf-8-sig", newline=""), delimiter="\t"))
    means = {d: round(sum(float(r[d]) for r in rows) / len(rows), 3) for d in DIMS}
    by_type: dict[str, dict] = {}
    for t in sorted({r["item_type"] for r in rows}):
        sub = [r for r in rows if r["item_type"] == t]
        by_type[t] = {
            "n": len(sub),
            "mean_overall": round(sum(sum(float(r[d]) for d in DIMS) / 4 for r in sub) / len(sub), 3),
            "below_5_items": [r["item_id"] for r in sub if any(float(r[d]) < 5 for d in DIMS)],
        }
    below = [r for r in rows if any(float(r[d]) < 5 for d in DIMS)]
    # 双评一致性
    agree_cells = 0
    total_cells = 0
    within1_cells = 0
    per_dim = {}
    for d in DIMS:
        a = [int(r[f"rater_a_{d}"]) for r in rows]
        b = [int(r[f"rater_b_{d}"]) for r in rows]
        eq = sum(1 for x, y in zip(a, b) if x == y)
        w1 = sum(1 for x, y in zip(a, b) if abs(x - y) <= 1)
        per_dim[d] = {
            "rater_a_mean": round(sum(a) / len(a), 3),
            "rater_b_mean": round(sum(b) / len(b), 3),
            "exact_agreement": round(eq / len(a), 4),
            "within_1_agreement": round(w1 / len(a), 4),
            "quadratic_weighted_kappa": weighted_kappa(a, b),
            "pabak": round(2 * (eq / len(a)) - 1, 4),
        }
        agree_cells += eq
        within1_cells += w1
        total_cells += len(a)
    all_a = [int(r[f"rater_a_{d}"]) for r in rows for d in DIMS]
    all_b = [int(r[f"rater_b_{d}"]) for r in rows for d in DIMS]
    disagreements = []
    for r in rows:
        diffs = {d: (int(r[f"rater_a_{d}"]), int(r[f"rater_b_{d}"])) for d in DIMS if r[f"rater_a_{d}"] != r[f"rater_b_{d}"]}
        if diffs:
            disagreements.append({"item_id": r["item_id"], "type": r["item_type"], "source_id": r["source_id"], "diffs": diffs,
                                  "a_comment": r["rater_a_comment"], "b_comment": r["rater_b_comment"]})
    report = {
        "version": "1.66.0",
        "rows": len(rows),
        "by_type": by_type,
        "mean_scores": means,
        "mean_overall": round(sum(means.values()) / 4, 3),
        "pass_rate": round(sum(1 for r in rows if r["overall_pass"] == "true") / len(rows), 4),
        "below_5_count": len(below),
        "below_5_sample": [
            {"item_id": r["item_id"], "type": r["item_type"], "source_id": r["source_id"], "comment": r["comment"]}
            for r in below
        ],
        "dual_rater": {
            "raters": ["ai_simulated_semantic_accuracy_rater", "ai_simulated_age_naturalness_rater"],
            "cells": total_cells,
            "exact_agreement": round(agree_cells / total_cells, 4),
            "within_1_agreement": round(within1_cells / total_cells, 4),
            "quadratic_weighted_kappa_all_cells": weighted_kappa(all_a, all_b),
            "pabak_all_cells": round(2 * (agree_cells / total_cells) - 1, 4),
            "kappa_note": "评分高度偏向 5 分且仅 5 处 5/4 分歧，普通 kappa 会出现病程率悖论（接近 0）；同时报告 PABAK 与精确一致率，避免误读。",
            "per_dimension": per_dim,
            "disagreement_n": len(disagreements),
            "disagreements": disagreements[:20],
        },
        "reviewer_type": "ai_simulated_teacher_dual",
        "synthetic": True,
        "human_review": False,
        "caveat": "120 条分层样本由两位 AI 模拟评分员分别按语义准确/自然适龄 rubric 评分并取保守共识（min），用于发现明显语义与译文问题；不是真人双盲评分或真人信度，不构成全库语义准确率估计。",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"rows": report["rows"], "mean_overall": report["mean_overall"], "pass_rate": report["pass_rate"], "below_5_count": report["below_5_count"], "exact": report["dual_rater"]["exact_agreement"], "kappa": report["dual_rater"]["quadratic_weighted_kappa_all_cells"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())