"""验证工具（Validation）：分层 K 折交叉验证、边界重拟合与 Bootstrap 置信区间。

不依赖 numpy；所有随机过程使用固定种子，保证结果可复现。
"""

from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Mapping, Sequence

from .calibration import (
    classify_with_boundaries,
    midpoint_boundaries,
    spearman,
)
from .psychometrics import learn_dimension_weights
from .scoring import DIMENSION_ORDER, Weights, shrunk_score

DEFAULT_LAMBDAS = (0.0, 0.1, 0.2, 0.25, 0.3, 0.4, 0.5)


def _mean(xs: Sequence[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def _sd(xs: Sequence[float]) -> float:
    """样本标准差（n-1）。"""
    n = len(xs)
    if n < 2:
        return 0.0
    m = _mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))


def _quantile(sorted_xs: Sequence[float], q: float) -> float:
    if not sorted_xs:
        return 0.0
    if len(sorted_xs) == 1:
        return sorted_xs[0]
    pos = q * (len(sorted_xs) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    frac = pos - lo
    return sorted_xs[lo] * (1 - frac) + sorted_xs[hi] * frac


def classification_metrics(
    true_levels: Sequence[int], scores: Sequence[float], boundaries: Sequence[float]
) -> Dict[str, Any]:
    if len(true_levels) != len(scores):
        raise ValueError("true_levels 与 scores 长度不一致")
    if not true_levels:
        raise ValueError("样本为空")
    exact = 0
    adjacent = 0
    confusion: Dict[int, Dict[int, int]] = {lv: {} for lv in range(1, 7)}
    for y, s in zip(true_levels, scores):
        pred = classify_with_boundaries(s, boundaries)
        if pred == y:
            exact += 1
        if abs(pred - y) <= 1:
            adjacent += 1
        confusion.setdefault(y, {})
        confusion[y][pred] = confusion[y].get(pred, 0) + 1
    n = len(true_levels)
    return {
        "n": n,
        "exact_correct": exact,
        "exact_accuracy": exact / n,
        "adjacent_correct": adjacent,
        "adjacent_accuracy": adjacent / n,
        "confusion": confusion,
    }


def stratified_kfold_indices(
    levels: Sequence[int], k: int = 5, seed: int = 42
) -> List[List[int]]:
    """按阶分层的 K 折划分，返回每一折的测试集索引列表。"""
    if k < 2:
        raise ValueError("k 必须 >= 2")
    groups: Dict[int, List[int]] = {}
    for idx, lv in enumerate(levels):
        groups.setdefault(int(lv), []).append(idx)
    if len(groups) < 2:
        raise ValueError("至少需要两个阶段才可分层")
    min_size = min(len(v) for v in groups.values())
    if k > min_size:
        raise ValueError(f"k={k} 超过最小阶段样本数 {min_size}")
    rng = random.Random(seed)
    folds: List[List[int]] = [[] for _ in range(k)]
    for lv in sorted(groups):
        items = list(groups[lv])
        rng.shuffle(items)
        for pos, idx in enumerate(items):
            folds[pos % k].append(idx)
    for f in folds:
        f.sort()
    return folds


def _boundaries_from_train(
    train_levels: Sequence[int], train_scores: Sequence[float]
) -> List[float]:
    by: Dict[int, List[float]] = {lv: [] for lv in range(1, 7)}
    for y, s in zip(train_levels, train_scores):
        by[int(y)].append(float(s))
    return midpoint_boundaries(by)


def cross_validate_boundaries(
    levels: Sequence[int], scores: Sequence[float], k: int = 5, seed: int = 42
) -> Dict[str, Any]:
    """分层 K 折：每折只用训练折重新拟合边界，再在测试折上评估分类。"""
    if len(levels) != len(scores):
        raise ValueError("levels 与 scores 长度不一致")
    levels = [int(v) for v in levels]
    scores = [float(v) for v in scores]
    folds = stratified_kfold_indices(levels, k=k, seed=seed)

    fold_results: List[Dict[str, Any]] = []
    pooled_exact = 0
    pooled_adjacent = 0
    pooled_n = 0
    for i, test_idx in enumerate(folds, start=1):
        test_set = set(test_idx)
        train_idx = [j for j in range(len(levels)) if j not in test_set]
        boundaries = _boundaries_from_train(
            [levels[j] for j in train_idx], [scores[j] for j in train_idx]
        )
        m = classification_metrics(
            [levels[j] for j in test_idx],
            [scores[j] for j in test_idx],
            boundaries,
        )
        pooled_exact += m["exact_correct"]
        pooled_adjacent += m["adjacent_correct"]
        pooled_n += m["n"]
        fold_results.append(
            {
                "fold": i,
                "n_test": m["n"],
                "exact_accuracy": round(m["exact_accuracy"], 4),
                "adjacent_accuracy": round(m["adjacent_accuracy"], 4),
                "boundaries": boundaries,
            }
        )

    in_sample = classification_metrics(
        levels, scores, _boundaries_from_train(levels, scores)
    )
    exacts = [f["exact_accuracy"] for f in fold_results]
    adjacents = [f["adjacent_accuracy"] for f in fold_results]
    return {
        "k": k,
        "seed": seed,
        "folds": fold_results,
        "mean_exact": round(_mean(exacts), 4),
        "sd_exact": round(_sd(exacts), 4),
        "mean_adjacent": round(_mean(adjacents), 4),
        "sd_adjacent": round(_sd(adjacents), 4),
        "pooled_exact_accuracy": round(pooled_exact / pooled_n, 4),
        "pooled_adjacent_accuracy": round(pooled_adjacent / pooled_n, 4),
        "in_sample_exact_accuracy": round(in_sample["exact_accuracy"], 4),
        "in_sample_adjacent_accuracy": round(in_sample["adjacent_accuracy"], 4),
    }


def bootstrap_confidence_intervals(
    levels: Sequence[int],
    scores: Sequence[float],
    boundaries: Sequence[float],
    n_boot: int = 1000,
    seed: int = 42,
    alpha: float = 0.05,
) -> Dict[str, Dict[str, float]]:
    """对 (levels, scores) 成对重采样，给出 Spearman 与分类准确率的百分位置信区间。"""
    if len(levels) != len(scores):
        raise ValueError("levels 与 scores 长度不一致")
    n = len(levels)
    if n < 3:
        raise ValueError("Bootstrap 至少需要 3 个样本")
    if n_boot < 10:
        raise ValueError("n_boot 至少为 10")
    if not (0.0 < alpha < 1.0):
        raise ValueError("alpha 必须在 (0,1) 之间")
    levels = [int(v) for v in levels]
    scores = [float(v) for v in scores]
    rng = random.Random(seed)

    rho_point = spearman(scores, levels)
    point_metrics = classification_metrics(levels, scores, boundaries)

    rhos: List[float] = []
    exacts: List[float] = []
    adjacents: List[float] = []
    for _ in range(n_boot):
        sample_idx = [rng.randrange(n) for _ in range(n)]
        s_scores = [scores[i] for i in sample_idx]
        s_levels = [levels[i] for i in sample_idx]
        r = spearman(s_scores, s_levels)
        rhos.append(0.0 if math.isnan(r) else r)
        exact = 0
        adjacent = 0
        for y, s in zip(s_levels, s_scores):
            pred = classify_with_boundaries(s, boundaries)
            if pred == y:
                exact += 1
            if abs(pred - y) <= 1:
                adjacent += 1
        exacts.append(exact / n)
        adjacents.append(adjacent / n)

    lo_q = alpha / 2.0
    hi_q = 1.0 - alpha / 2.0

    def summarize(point: float, values: List[float]) -> Dict[str, float]:
        values = sorted(values)
        return {
            "point": round(point, 4),
            "low": round(_quantile(values, lo_q), 4),
            "high": round(_quantile(values, hi_q), 4),
        }

    return {
        "n_boot": n_boot,
        "seed": seed,
        "alpha": alpha,
        "spearman": summarize(rho_point, rhos),
        "exact_accuracy": summarize(point_metrics["exact_accuracy"], exacts),
        "adjacent_accuracy": summarize(point_metrics["adjacent_accuracy"], adjacents),
    }


def _compose_cji(
    dim_scores: Mapping[str, Optional[float]],
    reliability: Mapping[str, float],
    weights: Mapping[str, float],
    lam: float,
) -> float:
    num = 0.0
    den = 0.0
    shrunk = []
    for key in DIMENSION_ORDER:
        d = dim_scores.get(key)
        if d is None:
            continue
        q = float(reliability.get(key, 1.0))
        eff = float(weights.get(key, 0.0)) * q
        if eff <= 0:
            continue
        num += eff * float(d)
        den += eff
        shrunk.append(shrunk_score(float(d), q))
    if den <= 0 or len(shrunk) < 2:
        raise ValueError("有效维度不足 2 个，无法合成 CJI")
    a = num / den
    b = max(shrunk)
    return 100.0 * ((1.0 - lam) * a + lam * b)


def nested_cross_validate(
    records: Sequence[Mapping[str, Any]],
    *,
    k: int = 5,
    inner_k: int = 3,
    lambdas: Sequence[float] = DEFAULT_LAMBDAS,
    ridge: float = 0.1,
    seed: int = 42,
    n_boot: int = 500,
) -> Dict[str, Any]:
    """完整嵌套交叉验证：每一外折内部重新学习权重、选择 lambda、拟合边界。

    records 每条需含 expect_level、dim_scores（六维齐全）与 reliability（可缺省=1.0）。
    同时返回「固定先验权重 + lambda=0.25，仅重拟合边界」的对照，用于估计数据驱动选择带来的增益。
    """
    if len(records) < 12:
        raise ValueError("嵌套交叉验证至少需要 12 条记录")
    levels: List[int] = []
    scores_by_rec: List[Dict[str, float]] = []
    reliability: List[Dict[str, float]] = []
    for idx, rec in enumerate(records):
        dims = rec.get("dim_scores")
        if not isinstance(dims, Mapping):
            raise ValueError(f"第 {idx} 条记录缺少 dim_scores")
        missing = [d for d in DIMENSION_ORDER if dims.get(d) is None]
        if missing:
            raise ValueError(f"第 {idx} 条记录缺少维度：{missing}")
        scores_by_rec.append({d: float(dims[d]) for d in DIMENSION_ORDER})
        rel = rec.get("reliability") or {}
        reliability.append({d: float(rel.get(d, 1.0)) for d in DIMENSION_ORDER})
        levels.append(int(rec["expect_level"]))
    if len(set(levels)) < 2:
        raise ValueError("目标阶段没有变化，无法嵌套验证")
    lambdas = tuple(float(x) for x in lambdas)
    if not lambdas or any(not (0.0 <= x <= 1.0) for x in lambdas):
        raise ValueError("lambdas 必须是 0~1 之间的非空序列")

    def scores_for(idx: int, weights: Mapping[str, float], lam: float) -> float:
        return _compose_cji(scores_by_rec[idx], reliability[idx], weights, lam)

    def boundaries_from(indices: Sequence[int], weights: Mapping[str, float], lam: float) -> List[float]:
        by: Dict[int, List[float]] = {lv: [] for lv in range(1, 7)}
        for i in indices:
            by[levels[i]].append(scores_for(i, weights, lam))
        return midpoint_boundaries(by)

    prior_weights = Weights().as_dict()
    outer_folds = stratified_kfold_indices(levels, k=k, seed=seed)
    fold_results: List[Dict[str, Any]] = []
    nested_exact = nested_adj = nested_n = 0
    fixed_exact = fixed_adj = fixed_n = 0
    oof_nested_scores: Dict[int, float] = {}
    oof_fixed_scores: Dict[int, float] = {}

    for fold_no, test_idx in enumerate(outer_folds, start=1):
        test_set = set(test_idx)
        train_idx = [i for i in range(len(records)) if i not in test_set]
        train_records = [records[i] for i in train_idx]
        learned = learn_dimension_weights(train_records, ridge=ridge)
        weights = {d: float(learned["normalized_weights"][d]) for d in DIMENSION_ORDER}

        # 内层选择 lambda
        inner_folds = stratified_kfold_indices(
            [levels[i] for i in train_idx], k=inner_k, seed=seed + fold_no
        )
        best_lam = lambdas[0]
        best_key = (-1.0, -1.0)
        lam_inner_scores: Dict[float, Dict[str, float]] = {}
        for lam in lambdas:
            exacts = []
            adjs = []
            for inner_test in inner_folds:
                test_subset = {train_idx[t] for t in inner_test}
                inner_train = [i for i in train_idx if i not in test_subset]
                bnd = boundaries_from(inner_train, weights, lam)
                m = classification_metrics(
                    [levels[train_idx[t]] for t in inner_test],
                    [scores_for(train_idx[t], weights, lam) for t in inner_test],
                    bnd,
                )
                exacts.append(m["exact_accuracy"])
                adjs.append(m["adjacent_accuracy"])
            key = (_mean(exacts), _mean(adjs))
            lam_inner_scores[lam] = {"exact": round(key[0], 4), "adjacent": round(key[1], 4)}
            if key > best_key:
                best_key = key
                best_lam = lam

        nested_bnd = boundaries_from(train_idx, weights, best_lam)
        nested_scores_test = [scores_for(i, weights, best_lam) for i in test_idx]
        nested_metrics = classification_metrics(
            [levels[i] for i in test_idx],
            nested_scores_test,
            nested_bnd,
        )
        for i, sc in zip(test_idx, nested_scores_test):
            oof_nested_scores[i] = sc
        nested_exact += nested_metrics["exact_correct"]
        nested_adj += nested_metrics["adjacent_correct"]
        nested_n += nested_metrics["n"]

        fixed_bnd = boundaries_from(train_idx, prior_weights, 0.25)
        fixed_scores_test = [scores_for(i, prior_weights, 0.25) for i in test_idx]
        fixed_metrics = classification_metrics(
            [levels[i] for i in test_idx],
            fixed_scores_test,
            fixed_bnd,
        )
        for i, sc in zip(test_idx, fixed_scores_test):
            oof_fixed_scores[i] = sc
        fixed_exact += fixed_metrics["exact_correct"]
        fixed_adj += fixed_metrics["adjacent_correct"]
        fixed_n += fixed_metrics["n"]

        fold_results.append(
            {
                "fold": fold_no,
                "n_test": nested_metrics["n"],
                "selected_lambda": best_lam,
                "learned_weights": {d: round(weights[d], 4) for d in DIMENSION_ORDER},
                "nested_boundaries": nested_bnd,
                "nested_exact_accuracy": round(nested_metrics["exact_accuracy"], 4),
                "nested_adjacent_accuracy": round(nested_metrics["adjacent_accuracy"], 4),
                "fixed_exact_accuracy": round(fixed_metrics["exact_accuracy"], 4),
                "fixed_adjacent_accuracy": round(fixed_metrics["adjacent_accuracy"], 4),
                "inner_lambda_scores": {str(lam): val for lam, val in lam_inner_scores.items()},
            }
        )

    def summarize(prefix: str, exact_total: int, adj_total: int, total: int) -> Dict[str, Any]:
        exacts = [f[f"{prefix}_exact_accuracy"] for f in fold_results]
        adjs = [f[f"{prefix}_adjacent_accuracy"] for f in fold_results]
        return {
            "mean_exact": round(_mean(exacts), 4),
            "sd_exact": round(_sd(exacts), 4),
            "mean_adjacent": round(_mean(adjs), 4),
            "sd_adjacent": round(_sd(adjs), 4),
            "pooled_exact_accuracy": round(exact_total / total, 4),
            "pooled_adjacent_accuracy": round(adj_total / total, 4),
        }

    nested_summary = summarize("nested", nested_exact, nested_adj, nested_n)
    fixed_summary = summarize("fixed", fixed_exact, fixed_adj, fixed_n)
    from .stages import BOUNDARIES

    paired = paired_bootstrap_comparison(
        levels,
        [oof_fixed_scores[i] for i in range(len(records))],
        [oof_nested_scores[i] for i in range(len(records))],
        BOUNDARIES,
        n_boot=n_boot,
        seed=seed,
    )
    return {
        "k": k,
        "inner_k": inner_k,
        "ridge": ridge,
        "seed": seed,
        "lambdas": list(lambdas),
        "folds": fold_results,
        "nested": nested_summary,
        "fixed_prior": fixed_summary,
        "delta_pooled_exact": round(
            nested_summary["pooled_exact_accuracy"] - fixed_summary["pooled_exact_accuracy"], 4
        ),
        "delta_pooled_adjacent": round(
            nested_summary["pooled_adjacent_accuracy"] - fixed_summary["pooled_adjacent_accuracy"], 4
        ),
        "paired_bootstrap": paired,
        "note": "嵌套折在训练集内部重新学习权重、选择 lambda 并拟合边界；fixed_prior 只用先验权重与 lambda=0.25，仅重拟合边界。paired_bootstrap 对合并的 OOF 分数使用统一冻结边界比较 nested - fixed。",
    }


def repeated_nested_cv(
    records: Sequence[Mapping[str, Any]],
    *,
    repeats: int = 3,
    k: int = 5,
    inner_k: int = 3,
    lambdas: Sequence[float] = DEFAULT_LAMBDAS,
    ridge: float = 0.1,
    seed: int = 42,
    n_boot: int = 200,
) -> Dict[str, Any]:
    """重复嵌套交叉验证：用不同随机种子重复整套流程，报告均值和标准差。"""
    if repeats < 1:
        raise ValueError("repeats 至少为 1")
    runs: List[Dict[str, Any]] = []
    for r in range(repeats):
        res = nested_cross_validate(
            records,
            k=k,
            inner_k=inner_k,
            lambdas=lambdas,
            ridge=ridge,
            seed=seed + 100 * r,
            n_boot=n_boot,
        )
        runs.append(res)

    def agg(prefix: str, key: str) -> Dict[str, float]:
        vals = [run[prefix][key] for run in runs]
        return {"mean": round(_mean(vals), 4), "sd": round(_sd(vals), 4)}

    return {
        "repeats": repeats,
        "k": k,
        "inner_k": inner_k,
        "ridge": ridge,
        "seed": seed,
        "runs": [
            {
                "seed": run["seed"],
                "nested": run["nested"],
                "fixed_prior": run["fixed_prior"],
                "delta_pooled_exact": run["delta_pooled_exact"],
                "selected_lambdas": [f["selected_lambda"] for f in run["folds"]],
                "paired_bootstrap": run["paired_bootstrap"],
            }
            for run in runs
        ],
        "summary": {
            "nested_pooled_exact": agg("nested", "pooled_exact_accuracy"),
            "nested_pooled_adjacent": agg("nested", "pooled_adjacent_accuracy"),
            "fixed_pooled_exact": agg("fixed_prior", "pooled_exact_accuracy"),
            "fixed_pooled_adjacent": agg("fixed_prior", "pooled_adjacent_accuracy"),
            "delta_pooled_exact": {
                "mean": round(_mean([r["delta_pooled_exact"] for r in runs]), 4),
                "sd": round(_sd([r["delta_pooled_exact"] for r in runs]), 4),
            },
        },
    }


def bootstrap_boundary_samples(
    levels: Sequence[int],
    scores: Sequence[float],
    *,
    n_boot: int = 500,
    seed: int = 42,
    alpha: float = 0.05,
) -> Dict[str, Any]:
    """按阶段内重抽样估计边界分布（供模型不确定性传播/阶段概率使用）。"""
    if len(levels) != len(scores):
        raise ValueError("levels 与 scores 长度必须一致")
    if n_boot < 10:
        raise ValueError("n_boot 至少为 10")
    if not (0.0 < alpha < 1.0):
        raise ValueError("alpha 必须在 (0,1) 之间")
    by_stage: Dict[int, List[float]] = {lv: [] for lv in range(1, 7)}
    for lv, sc in zip(levels, scores):
        by_stage[int(lv)].append(float(sc))
    missing = [lv for lv, vals in by_stage.items() if not vals]
    if missing:
        raise ValueError(f"以下阶段没有样本，无法bootstrap边界：{missing}")
    rng = random.Random(seed)
    samples: List[List[float]] = []
    for _ in range(n_boot):
        bnd: List[float] = []
        medians: Dict[int, float] = {}
        for lv in range(1, 7):
            vals = by_stage[lv]
            draw = [vals[rng.randrange(len(vals))] for _ in range(len(vals))]
            medians[lv] = _quantile(sorted(draw), 0.5)
        for lv in range(1, 6):
            bnd.append(round((medians[lv] + medians[lv + 1]) / 2.0, 1))
        samples.append(bnd)
    cols = [[s[i] for s in samples] for i in range(5)]
    return {
        "n_boot": n_boot,
        "seed": seed,
        "alpha": alpha,
        "median_boundaries": [
            round(_quantile(sorted(col), 0.5), 2) for col in cols
        ],
        "low": [round(_quantile(sorted(col), alpha / 2.0), 2) for col in cols],
        "high": [round(_quantile(sorted(col), 1.0 - alpha / 2.0), 2) for col in cols],
        "samples": samples,
        "note": "按人工阶段分层内部重抽样后重算中位数中点边界；只反映锚点抽样波动。",
    }


def paired_bootstrap_comparison(
    levels: Sequence[int],
    scores_a: Sequence[float],
    scores_b: Sequence[float],
    boundaries: Sequence[float],
    *,
    n_boot: int = 1000,
    seed: int = 42,
    alpha: float = 0.05,
) -> Dict[str, Any]:
    """配对 Bootstrap：比较两个打分系统在同一批词上的 Spearman / 精确 / 相邻指标差异。

    返回每个指标的 a、b 点估计及差值 (b - a) 的百分位置信区间与双侧 Bootstrap p 值。
    """
    if len(levels) != len(scores_a) or len(levels) != len(scores_b):
        raise ValueError("levels、scores_a、scores_b 长度必须一致")
    n = len(levels)
    if n < 3 or n_boot < 10:
        raise ValueError("样本至少 3 条且 n_boot 至少 10")
    levels = [int(v) for v in levels]
    a = [float(v) for v in scores_a]
    b = [float(v) for v in scores_b]
    rng = random.Random(seed)

    def metrics(scores: Sequence[float]) -> Dict[str, float]:
        m = classification_metrics(levels, scores, boundaries)
        return {
            "spearman": spearman(scores, levels),
            "exact_accuracy": m["exact_accuracy"],
            "adjacent_accuracy": m["adjacent_accuracy"],
        }

    point_a = metrics(a)
    point_b = metrics(b)
    diffs: Dict[str, List[float]] = {"spearman": [], "exact_accuracy": [], "adjacent_accuracy": []}
    for _ in range(n_boot):
        idx = [rng.randrange(n) for _ in range(n)]
        s_lev = [levels[i] for i in idx]
        s_a = [a[i] for i in idx]
        s_b = [b[i] for i in idx]
        rho_a = spearman(s_a, s_lev)
        rho_b = spearman(s_b, s_lev)
        ma = classification_metrics(s_lev, s_a, boundaries)
        mb = classification_metrics(s_lev, s_b, boundaries)
        diffs["spearman"].append(rho_b - rho_a)
        diffs["exact_accuracy"].append(mb["exact_accuracy"] - ma["exact_accuracy"])
        diffs["adjacent_accuracy"].append(mb["adjacent_accuracy"] - ma["adjacent_accuracy"])

    out: Dict[str, Any] = {"n_boot": n_boot, "seed": seed, "alpha": alpha, "boundaries": list(boundaries)}
    for metric in ("spearman", "exact_accuracy", "adjacent_accuracy"):
        d_sorted = sorted(diffs[metric])
        d_point = point_b[metric] - point_a[metric]
        low = _quantile(d_sorted, alpha / 2.0)
        high = _quantile(d_sorted, 1.0 - alpha / 2.0)
        le = sum(1 for x in d_sorted if x <= 0.0) / n_boot
        ge = sum(1 for x in d_sorted if x >= 0.0) / n_boot
        p = min(1.0, 2.0 * min(le, ge))
        out[metric] = {
            "a": round(point_a[metric], 4),
            "b": round(point_b[metric], 4),
            "diff_b_minus_a": round(d_point, 4),
            "diff_low": round(low, 4),
            "diff_high": round(high, 4),
            "p_two_sided": round(p, 4),
        }
    return out