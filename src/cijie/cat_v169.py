"""v1.69 自适应词汇测评引擎（CAT）与模拟评价。

定位：把 v1.67/v1.68 的 2PL 心理测量模块接入可执行的自适应测评原型：
- EAP 能力估计（正态先验求积）；
- 最大 Fisher 信息选题；
- 固定长度或标准误停时；
- 曝光上限控制（避免少量高信息题被过度使用）；
- CAT 与固定卷在模拟参数库上的对比评价。

重要边界：v1.69 的题项参数来自确定性模拟题库，**不是真实校准参数**；
所有输出固定 synthetic=true / human_data=false / real_evidence=false，
不得当作真实学生效度证据或用于真实高利害决策。
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from .psychometrics_v167 import _sigmoid

DEFAULT_PRIOR_NODES = 41
DEFAULT_SE_TARGET = 0.32
DEFAULT_MAX_ITEMS = 20
DEFAULT_MIN_ITEMS = 6


def _norm_ppf(p: float) -> float:
    """标准正态分位点（Acklam 有理近似）。"""
    if not 0.0 < p < 1.0:
        raise ValueError("p must be in (0, 1)")
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00,
         3.754408661907416e+00]
    plow, phigh = 0.02425, 1 - 0.02425
    if p < plow:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
               ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    if p > phigh:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
                ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    q = p - 0.5
    r = q * q
    return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / \
           (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)


def prior_grid(n_nodes: int = DEFAULT_PRIOR_NODES, lower: float = -4.0, upper: float = 4.0) -> Tuple[List[float], List[float]]:
    """等距先验求积点与 N(0,1) 权重（归一化）。"""
    n = max(11, int(n_nodes))
    if n % 2 == 0:
        n += 1
    step = (upper - lower) / (n - 1)
    nodes = [lower + i * step for i in range(n)]
    weights = [math.exp(-0.5 * z * z) for z in nodes]
    s = sum(weights)
    weights = [w / s for w in weights]
    return nodes, weights


def item_information(theta: float, discrimination: float, difficulty: float) -> float:
    p = _sigmoid(discrimination * (theta - difficulty))
    return discrimination * discrimination * p * (1.0 - p)


def eap_estimate(
    responses: Sequence[int],
    administered: Sequence[int],
    a_values: Sequence[float],
    b_values: Sequence[float],
    nodes: Optional[Sequence[float]] = None,
    weights: Optional[Sequence[float]] = None,
) -> Dict[str, float]:
    """给定作答序列，返回 EAP 能力估计、后验标准差与后验方差。"""
    if nodes is None or weights is None:
        nodes, weights = prior_grid()
    log_post: List[float] = []
    for z, pw in zip(nodes, weights):
        lp = math.log(max(pw, 1e-300))
        for idx, y in zip(administered, responses):
            p = _sigmoid(a_values[idx] * (z - b_values[idx]))
            p = min(max(p, 1e-9), 1 - 1e-9)
            lp += math.log(p if y else (1 - p))
        log_post.append(lp)
    m = max(log_post)
    post = [math.exp(lp - m) for lp in log_post]
    s = sum(post)
    post = [w / s for w in post]
    theta = sum(z * w for z, w in zip(nodes, post))
    var = sum(w * (z - theta) ** 2 for z, w in zip(nodes, post))
    return {
        "theta": round(theta, 6),
        "se": round(math.sqrt(max(var, 0.0)), 6),
        "posterior_sd": round(math.sqrt(max(var, 0.0)), 6),
        "posterior_var": round(var, 6),
        "n_items": len(responses),
    }


def select_next_item(
    theta: float,
    administered: Sequence[int],
    a_values: Sequence[float],
    b_values: Sequence[float],
    *,
    exposure_counts: Optional[Sequence[int]] = None,
    exposure_limit: Optional[int] = None,
) -> Optional[int]:
    """按最大 Fisher 信息选题；如提供曝光计数与上限，达到上限的题先屏蔽。"""
    used = set(administered)
    remaining = [i for i in range(len(a_values)) if i not in used]
    if not remaining:
        return None
    if exposure_counts is not None and exposure_limit is not None and exposure_limit > 0:
        allowed = [i for i in remaining if exposure_counts[i] < exposure_limit]
        if allowed:
            remaining = allowed
    best = max(
        remaining,
        key=lambda i: (item_information(theta, a_values[i], b_values[i]), -i),
    )
    return best


def make_bank(
    n_items: int = 120,
    *,
    discrimination_min: float = 0.8,
    discrimination_max: float = 1.8,
    difficulty_min: float = -2.2,
    difficulty_max: float = 2.2,
    seed: int = 20261269,
) -> Dict[str, Any]:
    """生成确定性模拟 2PL 题项参数库（非真实校准参数）。"""
    n = int(n_items)
    if n < 20:
        raise ValueError("n_items 必须 >= 20")
    rng = random.Random(seed)
    a_values: List[float] = []
    b_values: List[float] = []
    for i in range(n):
        frac = i / max(1, n - 1)
        b = difficulty_min + (difficulty_max - difficulty_min) * frac + rng.uniform(-0.12, 0.12)
        b = max(difficulty_min, min(difficulty_max, b))
        a = discrimination_min + (discrimination_max - discrimination_min) * ((i * 3 + 1) % 7) / 6.0
        a_values.append(round(a, 4))
        b_values.append(round(b, 4))
    return {
        "n_items": n,
        "seed": seed,
        "a_values": a_values,
        "b_values": b_values,
        "synthetic_parameters": True,
        "note": "模拟参数库：a 在 0.8–1.8、b 在 -2.2–2.2 间等距铺开并加轻微抖动，不代表真实词项校准结果。",
    }


def _fixed_item_indices(b_values: Sequence[float], n_fixed: int = 20) -> List[int]:
    order = sorted(range(len(b_values)), key=lambda i: (b_values[i], i))
    n_fixed = max(1, min(int(n_fixed), len(order)))
    if n_fixed == len(order):
        return order
    idx = [int(round(k * (len(order) - 1) / (n_fixed - 1))) for k in range(n_fixed)]
    out: List[int] = []
    for i in idx:
        if i not in out:
            out.append(i)
    k = 0
    while len(out) < n_fixed:
        if order[k] not in out:
            out.append(order[k])
        k += 1
    return out


def administer_cat(
    true_theta: float,
    a_values: Sequence[float],
    b_values: Sequence[float],
    *,
    rng: random.Random,
    max_items: int = DEFAULT_MAX_ITEMS,
    min_items: int = DEFAULT_MIN_ITEMS,
    se_target: float = DEFAULT_SE_TARGET,
    exposure_counts: Optional[Sequence[int]] = None,
    exposure_cap: float = 0.25,
    n_persons: Optional[int] = None,
    exposure_limit: Optional[int] = None,
    nodes: Optional[Sequence[float]] = None,
    weights: Optional[Sequence[float]] = None,
) -> Dict[str, Any]:
    """对单个模拟受测者执行 CAT，返回估计值、标准误与作答记录。"""
    if nodes is None or weights is None:
        nodes, weights = prior_grid()
    if exposure_limit is None and exposure_counts is not None and n_persons and exposure_cap > 0:
        exposure_limit = max(1, int(math.ceil(exposure_cap * int(n_persons))))
    administered: List[int] = []
    responses: List[int] = []
    theta = 0.0
    se = 1.0
    stop_reason = "max_items"
    for _ in range(max(1, int(max_items))):
        item = select_next_item(
            theta, administered, a_values, b_values,
            exposure_counts=exposure_counts, exposure_limit=exposure_limit,
        )
        if item is None:
            stop_reason = "bank_exhausted"
            break
        p = _sigmoid(a_values[item] * (true_theta - b_values[item]))
        y = 1 if rng.random() < p else 0
        administered.append(item)
        responses.append(y)
        if exposure_counts is not None:
            exposure_counts[item] += 1
        est = eap_estimate(responses, administered, a_values, b_values, nodes, weights)
        theta, se = est["theta"], est["se"]
        if len(responses) >= min_items and se <= se_target:
            stop_reason = "se_target_reached"
            break
    return {
        "theta_hat": theta,
        "se": se,
        "n_items": len(responses),
        "items": administered,
        "responses": responses,
        "stop_reason": stop_reason,
    }


def _metrics(true: Sequence[float], est: Sequence[float], se: Sequence[float]) -> Dict[str, Optional[float]]:
    n = len(true)
    if n == 0:
        return {"n": 0, "rmse": None, "mae": None, "bias": None, "mean_se": None, "empirical_reliability": None, "ci95_coverage": None}
    err = [e - t for t, e in zip(true, est)]
    mse = sum(x * x for x in err) / n
    mae = sum(abs(x) for x in err) / n
    bias = sum(err) / n
    mean_se = sum(se) / n
    var_true = sum((t - sum(true) / n) ** 2 for t in true) / n
    rel = 1.0 - mse / var_true if var_true > 1e-12 else None
    cov = sum(1 for t, e, s in zip(true, est, se) if abs(e - t) <= 1.96 * max(s, 1e-9)) / n
    return {
        "n": n,
        "rmse": round(math.sqrt(mse), 4),
        "mae": round(mae, 4),
        "bias": round(bias, 4),
        "mean_se": round(mean_se, 4),
        "empirical_reliability": None if rel is None else round(rel, 4),
        "ci95_coverage": round(cov, 4),
    }


def evaluate_cat_vs_fixed(
    a_values: Sequence[float],
    b_values: Sequence[float],
    *,
    n_persons: int = 500,
    max_items: int = DEFAULT_MAX_ITEMS,
    min_items: int = DEFAULT_MIN_ITEMS,
    se_target: float = DEFAULT_SE_TARGET,
    fixed_items: int = 20,
    exposure_cap: float = 0.25,
    seed: int = 20261269,
) -> Dict[str, Any]:
    """模拟比较 CAT 与同长度固定卷；全部结果均为 synthetic。"""
    rng = random.Random(seed)
    nodes, weights = prior_grid()
    fixed_idx = _fixed_item_indices(b_values, fixed_items)
    exposure_counts = [0] * len(a_values)
    true_thetas: List[float] = []
    cat_est: List[float] = []
    cat_se: List[float] = []
    fix_est: List[float] = []
    fix_se: List[float] = []
    cat_items: List[int] = []
    stop_reasons: Dict[str, int] = {}
    strata: Dict[str, Dict[str, List[float]]] = {
        "low": {"true": [], "cat_est": [], "cat_se": [], "fix_est": [], "fix_se": []},
        "mid": {"true": [], "cat_est": [], "cat_se": [], "fix_est": [], "fix_se": []},
        "high": {"true": [], "cat_est": [], "cat_se": [], "fix_est": [], "fix_se": []},
    }
    for _ in range(int(n_persons)):
        t = max(-3.0, min(3.0, rng.gauss(0.0, 1.0)))
        cat = administer_cat(
            t, a_values, b_values, rng=rng, max_items=max_items,
            min_items=min_items, se_target=se_target,
            exposure_counts=exposure_counts, exposure_cap=exposure_cap,
            n_persons=int(n_persons), nodes=nodes, weights=weights,
        )
        fixed_resp = [1 if rng.random() < _sigmoid(a_values[i] * (t - b_values[i])) else 0 for i in fixed_idx]
        fixed_out = eap_estimate(fixed_resp, fixed_idx, a_values, b_values, nodes, weights)
        true_thetas.append(t)
        cat_est.append(cat["theta_hat"])
        cat_se.append(cat["se"])
        fix_est.append(fixed_out["theta"])
        fix_se.append(fixed_out["se"])
        cat_items.append(cat["n_items"])
        stop_reasons[cat["stop_reason"]] = stop_reasons.get(cat["stop_reason"], 0) + 1
        band = "low" if t < -0.5 else ("mid" if t < 0.5 else "high")
        s = strata[band]
        s["true"].append(t)
        s["cat_est"].append(cat["theta_hat"])
        s["cat_se"].append(cat["se"])
        s["fix_est"].append(fixed_out["theta"])
        s["fix_se"].append(fixed_out["se"])

    cat_metrics = _metrics(true_thetas, cat_est, cat_se)
    fix_metrics = _metrics(true_thetas, fix_est, fix_se)
    cat_metrics.update({
        "mean_items": round(sum(cat_items) / len(cat_items), 3),
        "median_items": sorted(cat_items)[len(cat_items) // 2],
        "min_items": min(cat_items),
        "max_items_used": max(cat_items),
        "stop_reason_counts": dict(sorted(stop_reasons.items())),
    })
    fixed_metrics_full = {
        **fix_metrics,
        "n_items": len(fixed_idx),
        "fixed_item_indices": fixed_idx,
    }
    exposure_sorted = sorted(exposure_counts, reverse=True)
    share = [round(c / max(1, len(true_thetas)), 4) for c in exposure_sorted]
    return {
        "cat": cat_metrics,
        "fixed": fixed_metrics_full,
        "strata": {
            k: {
                "cat": _metrics(v["true"], v["cat_est"], v["cat_se"]),
                "fixed": _metrics(v["true"], v["fix_est"], v["fix_se"]),
            }
            for k, v in strata.items()
        },
        "exposure": {
            "cap": exposure_cap,
            "max_item_share": share[0] if share else 0.0,
            "top10_item_share": share[:10],
            "items_used": sum(1 for c in exposure_counts if c > 0),
            "note": "曝光上限按受测者人数比例控制（每道题最多 ceil(cap × n_persons) 次）；无可用题时放宽限制。",
        },
    }


__all__ = [
    "DEFAULT_MAX_ITEMS",
    "DEFAULT_MIN_ITEMS",
    "DEFAULT_SE_TARGET",
    "prior_grid",
    "item_information",
    "eap_estimate",
    "select_next_item",
    "make_bank",
    "administer_cat",
    "evaluate_cat_vs_fixed",
]