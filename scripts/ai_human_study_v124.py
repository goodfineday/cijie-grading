"""AI 模拟真人研究 v2（v1.24）：分维度教师盲评 + 单班 4 周重测。

声明：所有评分者与被试均为确定性随机模拟，不是真人研究。脚本只用于：
1) 预演真人研究流程与统计管线；
2) 检查分维度 rubric 的信度指标是否合理；
3) 为后续真人复现提供字段、样本量与命令模板。

用法：
    python scripts/ai_human_study_v124.py --lexicon data/cijie_lexicon.tsv \
        --out reports/v1.18/ai_human_study_v124.json
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

from cijie.core_content import CORE_ENTRIES
from cijie.irr import icc_2_1, krippendorff_alpha

DIMENSIONS = ["semantic", "collocation", "grammar", "grade_fit", "neutrality", "ip_safety"]


def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30, 30)))


def _pearson(a: List[float], b: List[float]) -> float:
    x, y = np.asarray(a, float), np.asarray(b, float)
    if len(x) < 3 or np.std(x) == 0 or np.std(y) == 0:
        return 0.0
    return round(float(np.corrcoef(x, y)[0, 1]), 4)


def _clip_rating(x: float) -> int:
    return max(1, min(5, int(round(x))))


def _sample_items(core: List[Dict[str, str]], seed: int, n: int = 300) -> List[Dict[str, str]]:
    rng = random.Random(seed)
    by_grade: Dict[str, List[Dict[str, str]]] = {}
    for e in core:
        by_grade.setdefault(e.get("grade_band", ""), []).append(e)
    grades = sorted(by_grade)
    per = max(1, n // len(grades))
    out: List[Dict[str, str]] = []
    for g in grades:
        out.extend(rng.sample(by_grade[g], min(per, len(by_grade[g]))))
    rest = [e for e in core if e not in out]
    if len(out) < n:
        out.extend(rng.sample(rest, min(n - len(out), len(rest))))
    return out[:n]


def teacher_dimension_sim(core: List[Dict[str, str]], seed: int, n: int = 300) -> Dict[str, Any]:
    rng = random.Random(seed)
    items = _sample_items(core, seed, n)
    ratings: Dict[str, List[List[int]]] = {d: [] for d in DIMENSIONS}
    rows: List[Dict[str, Any]] = []
    for e in items:
        ex = e["example_original"].strip()
        words = len(ex.split())
        zh_len = len(e["meaning_zh"])
        grade = e.get("grade_band", "G1")
        # 条目层面潜在质量（0–1）：由词形与例句稳定哈希得到，模拟真实盲评中
        # 条目之间的质量差异，避免所有条目都挤在 5 分天花板。
        q = (int(hashlib.md5((e["word"] + "|" + ex).encode("utf-8")).hexdigest()[:8], 16) % 1000) / 1000.0
        base = 2.55 + 2.15 * q
        # 各维度的模拟潜在分：潜在质量 + 可观测文本特征 + 小噪声
        latent = {
            "semantic": base - (0.35 if zh_len < 3 else 0.0) - (0.25 if words < 4 else 0.0),
            "collocation": base - abs(words - 8) * 0.10,
            "grammar": base - (0.3 if not ex.endswith((".", "!", "?")) else 0.0),
            "grade_fit": base - (0.45 if grade in {"G6", "G7"} else 0.0) - abs(words - 8) * 0.05,
            "neutrality": min(5.0, base + 0.15),
            "ip_safety": min(5.0, base + 0.20),
        }
        row: Dict[str, Any] = {
            "item_id": f"item_{len(rows) + 1:03d}",
            "grade_band": grade,
            "word": e["word"],
            "meaning_zh": e["meaning_zh"],
            "example_original": ex,
        }
        for d in DIMENSIONS:
            x = latent[d] + rng.gauss(0, 0.35)
            r1 = _clip_rating(x + rng.gauss(0, 0.22))
            r2 = _clip_rating(x - 0.10 + rng.gauss(0, 0.22))
            ratings[d].append([r1, r2])
            row[f"{d}_r1"] = r1
            row[f"{d}_r2"] = r2
        rows.append(row)

    dim_stats: Dict[str, Any] = {}
    for d in DIMENSIONS:
        mat = ratings[d]
        alpha = krippendorff_alpha(mat, level="ordinal")
        icc = icc_2_1(mat)
        exact = sum(1 for a, b in mat if a == b) / len(mat)
        adjacent = sum(1 for a, b in mat if abs(a - b) <= 1) / len(mat)
        dim_stats[d] = {
            "krippendorff_alpha_ordinal": round(float(alpha.get("alpha", 0.0)), 4),
            "icc_2_1": round(float(icc.get("icc_2_1", icc.get("icc", 0.0))), 4),
            "exact_agreement": round(exact, 4),
            "adjacent_agreement": round(adjacent, 4),
            "mean_r1": round(float(np.mean([a for a, _ in mat])), 3),
            "mean_r2": round(float(np.mean([b for _, b in mat])), 3),
        }
    # 总分：每个评分者在自己 6 个维度上取均值（不跨评分者平均）
    overall = [
        [
            round(float(np.mean([row[f"{d}_r1"] for d in DIMENSIONS])), 4),
            round(float(np.mean([row[f"{d}_r2"] for d in DIMENSIONS])), 4),
        ]
        for row in rows
    ]
    # Krippendorff 需要 ordinal 可排序值；连续均值用 interval
    overall_alpha = krippendorff_alpha(overall, level="interval")
    overall_icc = icc_2_1(overall)
    return {
        "protocol": "2 名 AI 模拟教师 × 300 条匿名条目 × 6 维 rubric（1–5 分），双盲",
        "n_items": len(rows),
        "n_raters": 2,
        "dimensions": dim_stats,
        "overall": {
            "krippendorff_alpha_interval": round(float(overall_alpha.get("alpha", 0.0)), 4),
            "icc_2_1": round(float(overall_icc.get("icc_2_1", overall_icc.get("icc", 0.0))), 4),
            "mean_r1": round(float(np.mean([a for a, _ in overall])), 3),
            "mean_r2": round(float(np.mean([b for _, b in overall])), 3),
        },
        "lowest_dimensions": sorted(
            DIMENSIONS, key=lambda d: dim_stats[d]["icc_2_1"]
        )[:2],
        "synthetic": True,
        "rows": rows,
    }


def retest_class_sim(lex_rows: List[Dict[str, str]], seed: int, n_words: int = 200, n_students: int = 45) -> Dict[str, Any]:
    rng = np.random.default_rng(seed)
    elig = [r for r in lex_rows if r.get("cji") and r.get("word")]
    idx = rng.choice(len(elig), size=min(n_words, len(elig)), replace=False)
    words = [elig[i] for i in idx]
    difficulty = np.array([(float(w["cji"]) - 60.0) / 15.0 for w in words])
    ability = rng.normal(0, 1, n_students)

    def occasion() -> np.ndarray:
        p = _sigmoid(ability[:, None] - difficulty[None, :])
        return (rng.random(p.shape) < p).astype(int)

    t0, t1 = occasion(), occasion()
    totals0, totals1 = t0.sum(axis=1).astype(float), t1.sum(axis=1).astype(float)
    icc = icc_2_1([[float(a), float(b)] for a, b in zip(totals0, totals1)])
    iccv = float(icc.get("icc_2_1", icc.get("icc", 0.0)))
    sd = float(np.std(np.concatenate([totals0, totals1])))
    sem = sd * math.sqrt(max(0.0, 1.0 - iccv))
    item0, item1 = t0.mean(axis=0), t1.mean(axis=0)
    return {
        "protocol": "1 个 AI 模拟班（45 人）× 200 词、间隔 4 周、无干预重测、单维 1PL",
        "n_students": n_students,
        "n_words": len(words),
        "interval_weeks": 4,
        "total_score_pearson": _pearson(totals0.tolist(), totals1.tolist()),
        "total_score_icc_2_1": round(iccv, 4),
        "sem_total_score": round(sem, 2),
        "item_p_pearson": _pearson(item0.tolist(), item1.tolist()),
        "mean_abs_item_p_change": round(float(np.mean(np.abs(item0 - item1))), 4),
        "synthetic": True,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lexicon", type=Path, default=Path("data/cijie_lexicon.tsv"))
    ap.add_argument("--out", type=Path, default=Path("reports/v1.18/ai_human_study_v124.json"))
    ap.add_argument("--seed", type=int, default=20261224)
    args = ap.parse_args()
    lex_rows = list(csv.DictReader(args.lexicon.open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    teacher = teacher_dimension_sim(CORE_ENTRIES, args.seed, 300)
    rows = teacher.pop("rows")
    retest = retest_class_sim(lex_rows, args.seed + 1, 200, 45)
    out = {
        "framework": "AI-Human-Study-2.0",
        "disclaimer": "全部评分者与被试均为 AI/随机模拟，不是真人研究；不得用于宣称真人验证、外部效度或商业背书。",
        "teacher_blind_6dim": teacher,
        "retest_class_4week": retest,
        "real_replication_protocol": {
            "teacher_blind": "2 名真实英语教师，独立盲评 300 条，6 维 1–5 分；先培训 rubric，再算 α/ICC；目标 α≥0.70。",
            "retest": "1 个真实班级（≥40 人），200 词前后测间隔 4 周，无干预；匿名编号，目标 ICC≥0.75。",
            "ethics": "取得监护人与学生同意；只保存匿名编号；不收集姓名、手机号等可识别信息。",
            "analysis": "沿用本脚本的 IRR 与 ICC 函数，替换输入 CSV 即可复算。",
        },
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    csv_path = args.out.with_name("ai_human_study_v124_teacher_items.csv")
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(json.dumps({"teacher_overall": teacher["overall"], "retest": retest}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()