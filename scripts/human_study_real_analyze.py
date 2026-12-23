"""真人研究数据分析脚本（v1.25）。

只接受真实采集并填入的 CSV；会拒绝缺值、非法分值、评分者不足等文件。
输出教师六维 α/ICC 与学生 4 周重测 ICC/SEM。

用法：
    python scripts/human_study_real_analyze.py \
        --teacher reports/v1.18/human_study_kit/teacher_rating_filled.csv \
        --student reports/v1.18/human_study_kit/student_retest_filled.csv \
        --out reports/v1.18/human_study_real_result.json
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
from statistics import mean
from typing import Any, Dict, List

import numpy as np

from cijie.irr import icc_2_1, krippendorff_alpha

DIMENSIONS = ["semantic", "collocation", "grammar", "grade_fit", "neutrality", "ip_safety"]


def pearson(a: List[float], b: List[float]) -> float:
    x, y = np.asarray(a, float), np.asarray(b, float)
    if len(x) < 3 or np.std(x) == 0 or np.std(y) == 0:
        return 0.0
    return round(float(np.corrcoef(x, y)[0, 1]), 4)


def _ci(values: List[float]) -> List[float]:
    if not values:
        return []
    arr = np.asarray(values, float)
    return [round(float(np.percentile(arr, 2.5)), 4), round(float(np.percentile(arr, 97.5)), 4)]


def _icc_value(matrix: List[List[float]]) -> float:
    out = icc_2_1(matrix)
    return float(out.get("icc_2_1", out.get("icc", 0.0)))


def analyze_teacher(path: Path, n_boot: int = 0, seed: int = 20261227) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter=","))
    if not rows:
        raise ValueError("teacher file is empty")
    for col in ("item_id", "rater_id", *DIMENSIONS):
        if col not in rows[0]:
            raise ValueError(f"teacher file missing column: {col}")
    by_rater: Dict[str, Dict[str, Dict[str, int]]] = {}
    for i, r in enumerate(rows, start=2):
        rid = (r.get("rater_id") or "").strip()
        item = (r.get("item_id") or "").strip()
        if not rid or not item:
            raise ValueError(f"row {i}: missing rater_id or item_id")
        vals = {}
        for d in DIMENSIONS:
            raw = (r.get(d) or "").strip()
            if not raw:
                raise ValueError(f"row {i}: missing rating for {d}")
            try:
                v = int(raw)
            except ValueError as exc:
                raise ValueError(f"row {i}: non-integer rating for {d}") from exc
            if not 1 <= v <= 5:
                raise ValueError(f"row {i}: rating out of range for {d}")
            vals[d] = v
        by_rater.setdefault(rid, {})[item] = vals
    raters = sorted(by_rater)
    if len(raters) < 2:
        raise ValueError(f"expected at least 2 raters, got {len(raters)}")
    items = sorted(set.intersection(*(set(by_rater[r]) for r in raters)))
    if len(items) < 10:
        raise ValueError("need at least 10 common items")
    for rid in raters:
        if set(by_rater[rid]) != set(items):
            raise ValueError(f"rater {rid} does not rate the same item set")
    dim_stats: Dict[str, Any] = {}
    for d in DIMENSIONS:
        matrix = [[by_rater[r][it][d] for r in raters] for it in items]
        alpha = krippendorff_alpha(matrix, level="ordinal")
        icc = icc_2_1(matrix)
        dim_stats[d] = {
            "krippendorff_alpha_ordinal": round(float(alpha.get("alpha", 0.0)), 4),
            "icc_2_1": round(_icc_value(matrix), 4),
        }
    overall = [[mean(by_rater[r][it].values()) for r in raters] for it in items]
    oa = krippendorff_alpha(overall, level="interval")
    oi = _icc_value(overall)
    res: Dict[str, Any] = {
        "n_items": len(items),
        "raters": raters,
        "dimensions": dim_stats,
        "overall": {
            "krippendorff_alpha_interval": round(float(oa.get("alpha", 0.0)), 4),
            "icc_2_1": round(oi, 4),
        },
        "is_real_data": True,
    }
    if n_boot and n_boot > 0:
        rng = np.random.default_rng(seed)
        a_vals, i_vals = [], []
        n = len(items)
        for _ in range(n_boot):
            idx = rng.integers(0, n, n)
            sample = [overall[i] for i in idx]
            a_vals.append(float(krippendorff_alpha(sample, level="interval").get("alpha", 0.0)))
            i_vals.append(_icc_value(sample))
        res["bootstrap"] = {
            "n_boot": n_boot,
            "seed": seed,
            "alpha_interval_ci95": _ci(a_vals),
            "icc_2_1_ci95": _ci(i_vals),
        }
    return res


def analyze_student(path: Path, n_boot: int = 0, seed: int = 20261227) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter=","))
    if not rows:
        raise ValueError("student file is empty")
    for col in ("student_code", "word", "time1_0_1", "time2_0_1"):
        if col not in rows[0]:
            raise ValueError(f"student file missing column: {col}")
    totals: Dict[str, List[float]] = {}
    for i, r in enumerate(rows, start=2):
        code = (r.get("student_code") or "").strip()
        word = (r.get("word") or "").strip()
        if not code or not word:
            raise ValueError(f"row {i}: missing student_code or word")
        vals = []
        for col in ("time1_0_1", "time2_0_1"):
            raw = (r.get(col) or "").strip()
            if raw not in {"0", "1"}:
                raise ValueError(f"row {i}: {col} must be 0 or 1")
            vals.append(float(raw))
        totals.setdefault(code, [0.0, 0.0])
        totals[code][0] += vals[0]
        totals[code][1] += vals[1]
    codes = sorted(totals)
    if len(codes) < 10:
        raise ValueError("need at least 10 students")
    t0 = [totals[c][0] for c in codes]
    t1 = [totals[c][1] for c in codes]
    icc = icc_2_1([[a, b] for a, b in zip(t0, t1)])
    iccv = float(icc.get("icc_2_1", icc.get("icc", 0.0)))
    sd = float(np.std(t0 + t1))
    sem = sd * math.sqrt(max(0.0, 1.0 - iccv))
    res: Dict[str, Any] = {
        "n_students": len(codes),
        "total_score_pearson": pearson(t0, t1),
        "total_score_icc_2_1": round(iccv, 4),
        "sem_total_score": round(sem, 2),
        "is_real_data": True,
    }
    if n_boot and n_boot > 0:
        rng = np.random.default_rng(seed)
        r_vals, i_vals, sem_vals = [], [], []
        n = len(codes)
        for _ in range(n_boot):
            idx = rng.integers(0, n, n)
            a = [t0[i] for i in idx]
            b = [t1[i] for i in idx]
            r = pearson(a, b)
            m = float(_icc_value([[x, y] for x, y in zip(a, b)]))
            s = float(np.std(a + b)) * math.sqrt(max(0.0, 1.0 - m))
            r_vals.append(r)
            i_vals.append(m)
            sem_vals.append(s)
        res["bootstrap"] = {
            "n_boot": n_boot,
            "seed": seed,
            "pearson_ci95": _ci(r_vals),
            "icc_2_1_ci95": _ci(i_vals),
            "sem_total_score_ci95": _ci(sem_vals),
        }
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--teacher", type=Path, required=True)
    ap.add_argument("--student", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=Path("reports/v1.18/human_study_real_result.json"))
    ap.add_argument("--bootstrap", type=int, default=0, help="Bootstrap 次数；0 表示只算点估计")
    ap.add_argument("--seed", type=int, default=20261227)
    args = ap.parse_args()
    result = {
        "framework": "HumanStudyRealAnalyze-1.1",
        "teacher": analyze_teacher(args.teacher, args.bootstrap, args.seed),
        "student": analyze_student(args.student, args.bootstrap, args.seed),
        "note": "真实数据结果仍应报告缺失/退出情况与 95% CI；bootstrap 为百分位区间，样本量小时应谨慎解释。",
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()