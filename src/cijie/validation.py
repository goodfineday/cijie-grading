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