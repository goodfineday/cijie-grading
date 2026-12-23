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


def analyze_teacher(path: Path) -> Dict[str, Any]:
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
    if len(raters) != 2:
        raise ValueError(f"expected exactly 2 raters, got {len(raters)}")
    items = sorted(set.intersection(*(set(by_rater[r]) for r in raters)))
    if len(items) < 10:
        raise ValueError("need at least 10 common items")
    for rid in raters:
        if set(by_rater[rid]) != set(items):
            raise ValueError(f"rater {rid} does not rate the same item set")
    dim_stats: Dict[str, Any] = {}
    for d in DIMENSIONS:
        matrix = [[by_rater[raters[0]][it][d], by_rater[raters[1]][it][d]] for it in items]
        alpha = krippendorff_alpha(matrix, level="ordinal")
        icc = icc_2_1(matrix)
        dim_stats[d] = {
            "krippendorff_alpha_ordinal": round(float(alpha.get("alpha", 0.0)), 4),
            "icc_2_1": round(float(icc.get("icc_2_1", icc.get("icc", 0.0))), 4),
        }
    overall = [[mean(by_rater[raters[0]][it].values()), mean(by_rater[raters[1]][it].values())] for it in items]
    oa = krippendorff_alpha(overall, level="interval")
    oi = icc_2_1(overall)
    return {
        "n_items": len(items),
        "raters": raters,
        "dimensions": dim_stats,
        "overall": {
            "krippendorff_alpha_interval": round(float(oa.get("alpha", 0.0)), 4),
            "icc_2_1": round(float(oi.get("icc_2_1", oi.get("icc", 0.0))), 4),
        },
        "is_real_data": True,
    }


def analyze_student(path: Path) -> Dict[str, Any]:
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
    return {
        "n_students": len(codes),
        "total_score_pearson": pearson(t0, t1),
        "total_score_icc_2_1": round(iccv, 4),
        "sem_total_score": round(sem, 2),
        "is_real_data": True,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--teacher", type=Path, required=True)
    ap.add_argument("--student", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=Path("reports/v1.18/human_study_real_result.json"))
    args = ap.parse_args()
    result = {
        "framework": "HumanStudyRealAnalyze-1.0",
        "teacher": analyze_teacher(args.teacher),
        "student": analyze_student(args.student),
        "note": "真实数据结果仍应报告缺失/退出情况与 95% CI；本脚本只算点估计。",
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()