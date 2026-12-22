"""校准工具：斯皮尔曼相关、锚点阈值校准、Bradley–Terry 成对比较。

这些函数不依赖 numpy，全部用纯 Python 实现，便于在教育场景的小设备上运行。
"""

from __future__ import annotations

import math
from collections import defaultdict
from typing import Dict, Iterable, List, Mapping, Sequence, Tuple


def _average_ranks(values: Sequence[float]) -> List[float]:
    """对数值求平均秩（并列取平均），返回与输入等长的秩列表。"""
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def pearson(xs: Sequence[float], ys: Sequence[float]) -> float:
    n = len(xs)
    if n != len(ys) or n < 2:
        raise ValueError("pearson 需要等长且至少 2 个样本")
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx == 0 or dy == 0:
        return 0.0
    return num / (dx * dy)


def spearman(xs: Sequence[float], ys: Sequence[float]) -> float:
    """Spearman 等级相关（对并列值做平均秩处理）。"""
    return pearson(_average_ranks(list(xs)), _average_ranks(list(ys)))


def median(values: Sequence[float]) -> float:
    xs = sorted(float(v) for v in values)
    n = len(xs)
    if n == 0:
        raise ValueError("空列表没有中位数")
    mid = n // 2
    if n % 2 == 1:
        return xs[mid]
    return (xs[mid - 1] + xs[mid]) / 2.0


# 在 150 词原创锚点上用 5 折折外温度缩放 + 均匀混合拟合得到的保守默认参数。
# 5 折选出温度 2.0–2.5、均匀混合 0.15–0.20；这里取更保守的 (2.0, 0.15)。
# 该参数只应是“默认校正”，正式应用仍应在自有合法标注数据上重新拟合。
PROBABILITY_CALIBRATION = {
    "temperature": 2.0,
    "uniform_mix": 0.15,
    "method": "temperature_scaling_plus_uniform_mixing",
    "fit_source": "150-word anchor lexicon, 5-fold out-of-fold (CGF-1.3)",
    "raw_reference": {
        "multiclass_brier": 0.3932,
        "log_loss": 3.7265,
        "top_label_ece": 0.1947,
        "top_label_accuracy": 0.7933,
    },
    "calibrated_reference": {
        "multiclass_brier": 0.3558,
        "log_loss": 0.7657,
        "top_label_ece": 0.0799,
        "top_label_accuracy": 0.7933,
    },
    "caveat": "默认参数来自作者锚点，仅作过度自信校正；用于高 stakes 决策前须在自有独立数据上重新拟合。",
}


def transform_stage_probabilities(
    probs: Mapping[str, float],
    *,
    temperature: float = PROBABILITY_CALIBRATION["temperature"],
    uniform_mix: float = PROBABILITY_CALIBRATION["uniform_mix"],
) -> Dict[str, float]:
    """对六阶概率做温度缩放 + 均匀混合；只改置信度，不改排序。"""
    if temperature <= 0:
        raise ValueError("temperature 必须大于 0")
    if not (0.0 <= uniform_mix <= 1.0):
        raise ValueError("uniform_mix 必须在 [0,1] 内")
    vec = [max(0.0, float(probs.get(f"S{k}", 0.0))) for k in range(1, 7)]
    total = sum(vec)
    if total <= 0:
        raise ValueError("阶段概率之和必须大于 0")
    vec = [v / total for v in vec]
    if abs(temperature - 1.0) > 1e-12:
        vec = [p ** (1.0 / temperature) for p in vec]
        s = sum(vec)
        vec = [p / s for p in vec]
    if uniform_mix > 0:
        vec = [(1.0 - uniform_mix) * p + uniform_mix / 6.0 for p in vec]
    return {f"S{k}": round(vec[k - 1], 8) for k in range(1, 7)}


def midpoint_boundaries(
    scores_by_stage: Mapping[int, Sequence[float]],
) -> List[float]:
    """「相邻阶中位数中点」规则：b_k = (median_k + median_{k+1}) / 2。

    返回 k=1..5 的五个边界（保留 1 位小数）。
    """
    levels = sorted(scores_by_stage)
    if levels != [1, 2, 3, 4, 5, 6]:
        raise ValueError(f"需要 1~6 六个阶段，实际为 {levels}")
    meds = {lv: median(scores_by_stage[lv]) for lv in levels}
    return [round((meds[k] + meds[k + 1]) / 2.0, 1) for k in range(1, 6)]


def classify_with_boundaries(score: float, boundaries: Sequence[float]) -> int:
    level = 1
    for b in boundaries:
        if score >= b:
            level += 1
        else:
            break
    return min(6, level)


def fit_bradley_terry(
    pairs: Iterable[Tuple[str, str]],
    max_iter: int = 500,
    tol: float = 1e-10,
) -> Dict[str, float]:
    """用 MM（Zermelo）迭代拟合 Bradley–Terry 模型。

    参数:
        pairs: (胜者, 负者) 序列。在本项目里「胜者」= 人工判断为更难的词。
    返回:
        {词: 相对难度强度 π}，几何均值归一化为 1；比值 π_a/π_b 即 a 比 b 更难的胜算比。
    """
    wins: Dict[str, float] = defaultdict(float)
    games: Dict[Tuple[str, str], int] = defaultdict(int)
    players = set()
    for winner, loser in pairs:
        if winner == loser:
            continue
        wins[winner] += 1.0
        games[(winner, loser)] += 1
        games[(loser, winner)] += 1
        players.add(winner)
        players.add(loser)
    if not players:
        raise ValueError("没有有效的成对比较记录")

    # 伪计数，避免全胜/全负选手发散
    for p in players:
        wins[p] += 0.5
    pi: Dict[str, float] = {p: 1.0 for p in players}
    for _ in range(max_iter):
        new: Dict[str, float] = {}
        for p in players:
            denom = 0.0
            for q in players:
                if q == p:
                    continue
                n_pq = games.get((p, q), 0)
                if n_pq:
                    denom += n_pq / (pi[p] + pi[q])
            new[p] = wins[p] / denom if denom > 0 else pi[p] * 10.0
        # 几何均值归一化
        log_mean = sum(math.log(v) for v in new.values()) / len(new)
        scale = math.exp(log_mean)
        new = {p: v / scale for p, v in new.items()}
        diff = max(abs(math.log(new[p] / pi[p])) for p in players)
        pi = new
        if diff < tol:
            break
    return pi


def bradley_terry_abilities(pi: Mapping[str, float]) -> Dict[str, float]:
    """把强度转换为 log 尺度能力值（中心化）。"""
    logs = {p: math.log(v) for p, v in pi.items()}
    mean = sum(logs.values()) / len(logs)
    return {p: v - mean for p, v in logs.items()}


def bradley_terry_bootstrap_ci(
    pairs: Iterable[Tuple[str, str]],
    n_boot: int = 200,
    seed: int = 42,
    alpha: float = 0.05,
    max_iter: int = 300,
    tol: float = 1e-8,
) -> Dict[str, object]:
    """对 Bradley–Terry 成对比较做配对 Bootstrap，返回各词 log 尺度能力的点估计与百分位区间。"""
    import random

    pair_list = [(a, b) for a, b in pairs if a != b]
    if len(pair_list) < 2:
        raise ValueError("至少需要 2 条有效成对比较")
    if n_boot < 10:
        raise ValueError("n_boot 至少为 10")
    if not (0.0 < alpha < 1.0):
        raise ValueError("alpha 必须在 (0,1) 之间")
    point = bradley_terry_abilities(
        fit_bradley_terry(pair_list, max_iter=max_iter, tol=tol)
    )
    players = sorted(point)
    rng = random.Random(seed)
    samples: Dict[str, List[float]] = {p: [] for p in players}
    for _ in range(n_boot):
        boot = [pair_list[rng.randrange(len(pair_list))] for _ in range(len(pair_list))]
        try:
            ab = bradley_terry_abilities(fit_bradley_terry(boot, max_iter=max_iter, tol=tol))
        except (ValueError, ZeroDivisionError):
            continue
        if all(p in ab for p in players):
            for p in players:
                samples[p].append(ab[p])
    if not samples or len(next(iter(samples.values()))) < 3:
        raise ValueError("Bootstrap 有效重采样不足")

    def qtl(sorted_xs: Sequence[float], q: float) -> float:
        pos = q * (len(sorted_xs) - 1)
        lo = int(math.floor(pos))
        hi = int(math.ceil(pos))
        frac = pos - lo
        return sorted_xs[lo] * (1 - frac) + sorted_xs[hi] * frac

    out: Dict[str, object] = {
        "method": "Bradley-Terry MM + paired bootstrap percentile CI",
        "n_boot": n_boot,
        "seed": seed,
        "alpha": alpha,
        "abilities": {},
    }
    abilities: Dict[str, Dict[str, float]] = {}
    for p in players:
        xs = sorted(samples[p])
        mean_x = sum(xs) / len(xs)
        sd = math.sqrt(sum((x - mean_x) ** 2 for x in xs) / (len(xs) - 1))
        abilities[p] = {
            "point": round(point[p], 4),
            "low": round(qtl(xs, alpha / 2.0), 4),
            "high": round(qtl(xs, 1.0 - alpha / 2.0), 4),
            "bootstrap_se": round(sd, 4),
        }
    out["abilities"] = abilities
    return out