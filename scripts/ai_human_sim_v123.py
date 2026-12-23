"""AI 模拟真人验证（v1.23）：教师双盲、4 周重测、2PL 与 MH-DIF。

重要声明：全部「被试」与「评分者」均由确定性随机模拟生成，不是真人数据，
不能用于宣称真人验证、外部效度或商业背书。它只用于检查流程、统计量与
设计参数在理想条件下的表现，并保留为未来真人研究的分析脚手架。

用法：
    python scripts/ai_human_sim_v123.py --lexicon data/cijie_lexicon.tsv \
        --out reports/v1.18/ai_human_sim_v123.json
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np

from cijie.core_content import CORE_ENTRIES
from cijie.irr import icc_2_1, krippendorff_alpha
from cijie.psychometrics import mantel_haenszel_dif


def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30, 30)))


def _pearson(a: List[float], b: List[float]) -> float:
    x, y = np.asarray(a, float), np.asarray(b, float)
    if len(x) < 3 or np.std(x) == 0 or np.std(y) == 0:
        return 0.0
    return round(float(np.corrcoef(x, y)[0, 1]), 4)


def teacher_blind_sim(core: List[Dict[str, str]], seed: int, n: int = 300) -> Dict[str, Any]:
    rng = random.Random(seed)
    by_grade: Dict[str, List[Dict[str, str]]] = {}
    for e in core:
        by_grade.setdefault(e.get("grade_band", ""), []).append(e)
    grades = sorted(by_grade)
    sample: List[Dict[str, str]] = []
    per = max(1, n // max(1, len(grades)))
    for g in grades:
        sample.extend(rng.sample(by_grade[g], min(per, len(by_grade[g]))))
    if len(sample) < n:
        rest = [e for e in core if e not in sample]
        sample.extend(rng.sample(rest, min(n - len(sample), len(rest))))
    sample = sample[:n]

    ratings: List[List[int]] = []
    rows: List[Dict[str, Any]] = []
    for e in sample:
        ex = e["example_original"]
        words = len(ex.split())
        zh_len = len(e["meaning_zh"])
        # 模拟潜在质量：例句 5–10 词、释义不过短更理想；高学段略严格。
        latent = 5.2 - abs(words - 7) * 0.22 - max(0, 5 - zh_len) * 0.18
        grade = e.get("grade_band", "G1")
        if grade in {"G6", "G7"}:
            latent -= 0.25
        latent += rng.gauss(0, 0.25)
        r1 = max(1, min(5, int(round(latent + rng.gauss(0, 0.25)))))
        r2 = max(1, min(5, int(round(latent - 0.12 + rng.gauss(0, 0.25)))))
        ratings.append([r1, r2])
        rows.append(
            {
                "item_id": f"item_{len(rows) + 1:03d}",
                "grade_band": grade,
                "meaning_zh": e["meaning_zh"],
                "example_original": ex,
                "rater1": r1,
                "rater2": r2,
            }
        )

    alpha = krippendorff_alpha(ratings, level="ordinal")
    icc = icc_2_1(ratings)
    exact = sum(1 for a, b in ratings if a == b) / len(ratings)
    adjacent = sum(1 for a, b in ratings if abs(a - b) <= 1) / len(ratings)
    return {
        "protocol": "2 名 AI 模拟教师、300 条匿名条目、1–5 分整体质量、双盲",
        "n_items": len(rows),
        "n_raters": 2,
        "krippendorff_alpha_ordinal": round(float(alpha.get("alpha", 0.0)), 4),
        "icc_2_1": round(float(icc.get("icc_2_1", icc.get("icc", 0.0))), 4),
        "exact_agreement": round(exact, 4),
        "adjacent_agreement": round(adjacent, 4),
        "mean_rater1": round(float(np.mean([r[0] for r in ratings])), 3),
        "mean_rater2": round(float(np.mean([r[1] for r in ratings])), 3),
        "synthetic": True,
        "rows": rows,
    }


def retest_sim(lex_rows: List[Dict[str, str]], seed: int, n_words: int = 200, n_learners: int = 80) -> Dict[str, Any]:
    rng = np.random.default_rng(seed)
    elig = [r for r in lex_rows if r.get("cji") and r.get("word")]
    idx = rng.choice(len(elig), size=min(n_words, len(elig)), replace=False)
    words = [elig[i] for i in idx]
    difficulty = np.array([(float(w["cji"]) - 60.0) / 15.0 for w in words])
    ability = rng.normal(0, 1, n_learners)

    def occasion() -> np.ndarray:
        # 1PL 近似；两次测量独立误差，不加入学习增益
        p = _sigmoid(ability[:, None] - difficulty[None, :])
        return (rng.random(p.shape) < p).astype(int)

    t0 = occasion()
    t1 = occasion()
    totals0 = t0.sum(axis=1).astype(float)
    totals1 = t1.sum(axis=1).astype(float)
    icc = icc_2_1([[float(a), float(b)] for a, b in zip(totals0, totals1)])
    item0 = t0.mean(axis=0)
    item1 = t1.mean(axis=0)
    return {
        "protocol": "200 词 × 80 名 AI 模拟学生、间隔 4 周、无干预重测、单维 1PL 作答",
        "n_words": len(words),
        "n_learners": n_learners,
        "interval_weeks": 4,
        "learner_total_pearson": _pearson(totals0.tolist(), totals1.tolist()),
        "learner_total_icc_2_1": round(float(icc.get("icc_2_1", icc.get("icc", 0.0))), 4),
        "item_p_pearson": _pearson(item0.tolist(), item1.tolist()),
        "mean_abs_item_p_change": round(float(np.mean(np.abs(item0 - item1))), 4),
        "synthetic": True,
    }


def fit_2pl(responses: np.ndarray, max_iter: int = 1200, lr: float = 0.02) -> Dict[str, Any]:
    """用带先验的梯度上升拟合 2PL：p = sigmoid(a_i (theta_j - b_i))。"""
    n_persons, n_items = responses.shape
    total = responses.sum(axis=1)
    theta = (total - total.mean()) / max(1e-6, total.std())
    p_mean = np.clip(responses.mean(axis=0), 0.02, 0.98)
    b = -np.log(p_mean / (1.0 - p_mean))
    a = np.ones(n_items)
    prev_ll = -1e18
    history = []
    for it in range(max_iter):
        z = a[None, :] * (theta[:, None] - b[None, :])
        p = _sigmoid(z)
        resid = responses - p
        # 对数似然 + 弱先验
        ll = float(np.sum(responses * np.log(p + 1e-12) + (1 - responses) * np.log(1 - p + 1e-12)))
        ll -= 0.5 * float(np.sum(theta**2)) * 0.05
        ll -= 0.5 * float(np.sum((a - 1.0) ** 2)) * 0.5
        ll -= 0.5 * float(np.sum(b**2)) * 0.05
        g_theta = (resid * a[None, :]).sum(axis=1) - 0.05 * theta
        g_a = (resid * (theta[:, None] - b[None, :])).sum(axis=0) - 0.5 * (a - 1.0)
        g_b = -(resid * a[None, :]).sum(axis=0) - 0.05 * b
        theta += lr * g_theta / n_items
        a += lr * g_a / n_persons
        b += lr * g_b / n_persons
        if it % 100 == 0:
            history.append(round(ll, 4))
        if abs(ll - prev_ll) < 1e-6 and it > 200:
            break
        prev_ll = ll
    # 识别约束：theta 标准化，同时等比例变换 a 与 b 保持 z 不变
    m, s = float(theta.mean()), float(theta.std())
    if s > 1e-9:
        theta = (theta - m) / s
        b = (b - m) / s
        a = a * s
    return {"theta": theta, "a": a, "b": b, "iterations": it + 1, "ll_history": history, "final_ll": round(prev_ll, 4)}


def twopl_dif_sim(lex_rows: List[Dict[str, str]], seed: int, n_persons: int = 1200, n_items: int = 60, n_shift: int = 3) -> Dict[str, Any]:
    rng = np.random.default_rng(seed)
    elig = [r for r in lex_rows if r.get("cji") and r.get("word")]
    idx = rng.choice(len(elig), size=n_items, replace=False)
    items = [elig[i] for i in idx]
    b_true = np.array([(float(w["cji"]) - 60.0) / 15.0 for w in items])
    a_true = rng.uniform(0.8, 1.8, n_items)
    theta = rng.normal(0, 1, n_persons)
    group = np.array([0] * (n_persons // 2) + [1] * (n_persons - n_persons // 2))
    shift_items = set(rng.choice(n_items, size=n_shift, replace=False).tolist())
    z = a_true[None, :] * (theta[:, None] - b_true[None, :])
    focal = group == 1
    for j in shift_items:
        z[focal, j] -= a_true[j] * 1.2  # 仅焦点组在该题上更难（DIF）
    resp = (rng.random((n_persons, n_items)) < _sigmoid(z)).astype(int)
    fit = fit_2pl(resp)
    mh = mantel_haenszel_dif(resp.tolist(), group.tolist())
    flagged = {it["item_index"] for it in mh["items"] if it["ets_class"] in {"B", "C"}}
    tp = len(flagged & shift_items)
    fp = len(flagged - shift_items)
    return {
        "protocol": "1200 名 AI 模拟学生 × 60 题、2PL 作答、3 题植入焦点组 +1.2 难度偏移、Mantel–Haenszel DIF",
        "n_persons": n_persons,
        "n_items": n_items,
        "n_shifted_items": n_shift,
        "estimated_a_vs_true_r": _pearson(fit["a"].tolist(), a_true.tolist()),
        "estimated_b_vs_true_r": _pearson(fit["b"].tolist(), b_true.tolist()),
        "b_rmse": round(float(np.sqrt(np.mean((fit["b"] - b_true) ** 2))), 4),
        "a_rmse": round(float(np.sqrt(np.mean((fit["a"] - a_true) ** 2))), 4),
        "iterations": fit["iterations"],
        "dif_flagged_items": len(flagged),
        "dif_true_positive": tp,
        "dif_false_positive": fp,
        "dif_detection_rate": round(tp / n_shift, 4),
        "dif_false_positive_rate": round(fp / (n_items - n_shift), 4),
        "synthetic": True,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lexicon", type=Path, default=Path("data/cijie_lexicon.tsv"))
    ap.add_argument("--out", type=Path, default=Path("reports/v1.18/ai_human_sim_v123.json"))
    ap.add_argument("--seed", type=int, default=20261223)
    args = ap.parse_args()
    lex_rows = list(csv.DictReader(args.lexicon.open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    teacher = teacher_blind_sim(CORE_ENTRIES, args.seed, 300)
    teacher_rows = teacher.pop("rows")
    retest = retest_sim(lex_rows, args.seed + 1)
    twopl = twopl_dif_sim(lex_rows, args.seed + 2)
    out = {
        "framework": "AI-Human-Sim-1.0",
        "disclaimer": "全部评分者与被试均为 AI/随机模拟，不是真人研究；不得用于宣称真人验证或外部效度。",
        "teacher_blind": teacher,
        "retest_4week": retest,
        "twopl_and_dif": twopl,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    csv_path = args.out.with_name("ai_human_sim_v123_teacher_items.csv")
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(teacher_rows[0].keys()))
        w.writeheader()
        w.writerows(teacher_rows)
    print(json.dumps({k: out[k] for k in ("teacher_blind", "retest_4week", "twopl_and_dif")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()




