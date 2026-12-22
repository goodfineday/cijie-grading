"""评分者一致性工具（Inter-Rater Reliability）：Weighted Kappa、Krippendorff's Alpha、ICC(2,1)。

全部纯 Python，用于独立评分者/复评数据的信度检验。
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Mapping, Optional, Sequence


def _clean_pairs(a: Sequence[Any], b: Sequence[Any]) -> List[tuple]:
    if len(a) != len(b):
        raise ValueError("两位评分者序列长度不一致")
    out = []
    for x, y in zip(a, b):
        if x is None or y is None:
            continue
        if isinstance(x, str) and not x.strip():
            continue
        if isinstance(y, str) and not y.strip():
            continue
        out.append((x, y))
    if not out:
        raise ValueError("没有成对有效评分")
    return out


def cohen_kappa(
    rater_a: Sequence[Any], rater_b: Sequence[Any], weights: str = "quadratic"
) -> Dict[str, Any]:
    """Cohen's Kappa（支持 nominal / linear / quadratic 加权）。

    类别按唯一值排序；加权 kappa 要求类别可转为数值。缺失值（None/空串）按配对删除。
    """
    pairs = _clean_pairs(rater_a, rater_b)
    cats = sorted({x for x in pairs for x in x})
    if len(cats) == 1:
        return {
            "weighting": weights,
            "kappa": 1.0,
            "observed_agreement": 1.0,
            "n": len(pairs),
            "categories": cats,
        }
    if weights not in ("nominal", "linear", "quadratic"):
        raise ValueError("weights 必须是 nominal / linear / quadratic")
    if weights != "nominal":
        try:
            numeric = {c: float(c) for c in cats}
        except (TypeError, ValueError) as exc:
            raise ValueError("线性/二次加权 kappa 需要数值类别") from exc
        lo = min(numeric.values())
        hi = max(numeric.values())
    else:
        numeric = {}
        lo = hi = 0.0
    idx = {c: i for i, c in enumerate(cats)}

    def dist2(c1, c2) -> float:
        if weights == "nominal":
            return 0.0 if c1 == c2 else 1.0
        span = hi - lo
        if span <= 0:
            return 0.0
        d = abs(numeric[c1] - numeric[c2]) / span
        return d if weights == "linear" else d * d

    k = len(cats)
    obs = [[0 for _ in range(k)] for _ in range(k)]
    for x, y in pairs:
        obs[idx[x]][idx[y]] += 1
    n = len(pairs)
    row = [sum(obs[i]) for i in range(k)]
    col = [sum(obs[i][j] for i in range(k)) for j in range(k)]
    po = sum(obs[i][i] for i in range(k)) / n
    num = 0.0
    den = 0.0
    for i in range(k):
        for j in range(k):
            w = dist2(cats[i], cats[j])
            num += w * obs[i][j] / n
            den += w * (row[i] / n) * (col[j] / n)
    if den == 0:
        kappa = 1.0
    else:
        kappa = 1.0 - num / den
    return {
        "weighting": weights,
        "kappa": round(kappa, 4),
        "observed_agreement": round(po, 4),
        "n": n,
        "categories": cats,
    }


def krippendorff_alpha(
    ratings: Sequence[Sequence[Any]], level: str = "ordinal"
) -> Dict[str, Any]:
    """Krippendorff's Alpha（支持 nominal / ordinal / interval）。

    ratings: 行=被评对象（unit），列=评分者（rater），缺失用 None/空串。
    """
    if level not in ("nominal", "ordinal", "interval"):
        raise ValueError("level 必须是 nominal / ordinal / interval")
    units: List[List[Any]] = []
    for row in ratings:
        vals = [
            v for v in row
            if v is not None and not (isinstance(v, str) and not v.strip())
        ]
        if vals:
            units.append(vals)
    if not units:
        raise ValueError("没有有效评分")
    all_vals = [v for vals in units for v in vals]
    if len(all_vals) < 2:
        raise ValueError("至少需要 2 个有效评分值")

    if level == "nominal":
        cats = sorted({str(v) for v in all_vals}, key=str)
        keyfn = lambda v: str(v)  # noqa: E731
    else:
        try:
            nums = sorted({float(v) for v in all_vals})
        except (TypeError, ValueError) as exc:
            raise ValueError("ordinal/interval alpha 需要数值评分") from exc
        cats = nums
        keyfn = lambda v: float(v)  # noqa: E731
    k = len(cats)
    if k == 1:
        return {
            "level": level,
            "alpha": 1.0,
            "n_values": len(all_vals),
            "n_units": len(units),
            "categories": cats,
        }
    cat_idx = {c: i for i, c in enumerate(cats)}

    # coincidence matrix
    o = [[0.0 for _ in range(k)] for _ in range(k)]
    for vals in units:
        m = len(vals)
        if m < 2:
            continue
        idxs = [cat_idx[keyfn(v)] for v in vals]
        for p in range(m):
            for q in range(m):
                if p == q:
                    continue
                o[idxs[p]][idxs[q]] += 1.0 / (m - 1)
    marg = [sum(o[i]) for i in range(k)]
    n = sum(marg)
    if n <= 1:
        raise ValueError("可配对的评分不足")

    # distance function
    def delta2(i: int, j: int) -> float:
        if i == j:
            return 0.0
        if level == "nominal":
            return 1.0
        ci, cj = cats[i], cats[j]
        if level == "interval":
            return (ci - cj) ** 2
        lo, hi = (i, j) if i < j else (j, i)
        # ordinal: (sum_{g=lo..hi} n_g - (n_lo+n_hi)/2)^2
        s = sum(marg[g] for g in range(lo, hi + 1))
        return (s - (marg[lo] + marg[hi]) / 2.0) ** 2

    do_num = 0.0
    de_num = 0.0
    for i in range(k):
        for j in range(k):
            d2 = delta2(i, j)
            if d2 == 0:
                continue
            do_num += o[i][j] * d2
            de_num += marg[i] * marg[j] * d2
    if de_num == 0:
        alpha = 1.0
    else:
        alpha = 1.0 - (n - 1.0) * do_num / de_num
    return {
        "level": level,
        "alpha": round(alpha, 4),
        "n_values": int(n),
        "n_units": len(units),
        "categories": cats,
    }


def icc_2_1(matrix: Sequence[Sequence[Optional[float]]]) -> Dict[str, Any]:
    """ICC(2,1)：双向随机效应、绝对一致性、单评分者（Shrout & Fleiss）。

    matrix: 行=被评对象，列=评分者；缺失值所在行会被剔除（complete-case）。
    """
    rows = []
    dropped = 0
    for row in matrix:
        if any(v is None or (isinstance(v, str) and not str(v).strip()) for v in row):
            dropped += 1
            continue
        try:
            rows.append([float(v) for v in row])
        except (TypeError, ValueError) as exc:
            raise ValueError("ICC 输入必须为数值") from exc
    if len(rows) < 2:
        raise ValueError("ICC 至少需要 2 个完整被评对象")
    k = len(rows[0])
    if k < 2 or any(len(r) != k for r in rows):
        raise ValueError("ICC 需要至少 2 名评分者且列数一致")
    n = len(rows)
    grand = sum(sum(r) for r in rows) / (n * k)
    row_means = [sum(r) / k for r in rows]
    col_means = [sum(rows[i][j] for i in range(n)) / n for j in range(k)]
    ssr = k * sum((m - grand) ** 2 for m in row_means)
    ssc = n * sum((m - grand) ** 2 for m in col_means)
    sst = sum((rows[i][j] - grand) ** 2 for i in range(n) for j in range(k))
    sse = sst - ssr - ssc
    msr = ssr / (n - 1)
    msc = ssc / (k - 1)
    mse = sse / ((n - 1) * (k - 1)) if (n > 1 and k > 1) else 0.0
    denom = msr + (k - 1) * mse + k * (msc - mse) / n
    icc = (msr - mse) / denom if denom != 0 else 0.0
    f_val = msr / mse if mse > 0 else None
    return {
        "icc_2_1": round(icc, 4),
        "n_subjects": n,
        "n_raters": k,
        "dropped_incomplete_rows": dropped,
        "msr": round(msr, 4),
        "msc": round(msc, 4),
        "mse": round(mse, 4),
        "f": None if f_val is None else round(f_val, 4),
        "df1": n - 1,
        "df2": (n - 1) * (k - 1),
        "note": "p 值与置信区间未在纯标准库中实现；请结合 F/df 或外部统计软件获取。",
    }