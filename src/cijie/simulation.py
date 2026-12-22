"""蒙特卡洛自身验证（CGF-1.3）。

单元测试只能证明「代码按预期路径运行」，不能证明统计工具在已知真值下
有合理的参数恢复、第一类错误与置信区间覆盖率。本模块对 Rasch 1PL、
Mantel–Haenszel DIF 与 Bradley–Terry Bootstrap CI 做可复现模拟，并把
结果写入 `reports/v1.3/simulation_*.json`。
"""

from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .calibration import bradley_terry_bootstrap_ci
from .irr import icc_2_1, krippendorff_alpha
from .psychometrics import fit_rasch, mantel_haenszel_dif


def _sigmoid(x: float) -> float:
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def _pearson(xs: Sequence[float], ys: Sequence[float]) -> float:
    n = len(xs)
    if n < 2:
        return float("nan")
    mx = sum(xs) / n
    my = sum(ys) / n
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    vx = sum((x - mx) ** 2 for x in xs)
    vy = sum((y - my) ** 2 for y in ys)
    if vx <= 0 or vy <= 0:
        return float("nan")
    return cov / math.sqrt(vx * vy)


def _mean(xs: Sequence[float]) -> float:
    return sum(xs) / len(xs) if xs else float("nan")


def simulate_rasch_recovery(
    n_persons: int = 60,
    n_items: int = 10,
    n_reps: int = 10,
    seed: int = 42,
) -> Dict[str, Any]:
    """已知 Rasch 参数下检验：难度恢复相关/RMSE、SE 覆盖率、MNSQ 与分离信度。"""
    rng = random.Random(seed)
    b_true = [-1.5 + 3.0 * i / (n_items - 1) for i in range(n_items)]
    rhos: List[float] = []
    rmses: List[float] = []
    coverages: List[float] = []
    infits: List[float] = []
    sep_rel: List[float] = []
    converged = 0
    for _ in range(n_reps):
        thetas = [rng.gauss(0.0, 1.0) for _ in range(n_persons)]
        responses = [
            [1 if rng.random() < _sigmoid(theta - b) else 0 for b in b_true]
            for theta in thetas
        ]
        res = fit_rasch(responses)
        if not res.get("converged"):
            continue
        active = res["active_items"]
        if len(active) < 3:
            continue
        converged += 1
        est = [res["item_difficulties"][i] for i in active]
        true = [b_true[i] for i in active]
        # fit_rasch 对难度做了中心化；真实参数也做同样中心化便于比较
        mb = _mean([b_true[i] for i in active])
        true_c = [b - mb for b in true]
        me = _mean(est)
        est_c = [b - me for b in est]
        r = _pearson(est_c, true_c)
        if not math.isnan(r):
            rhos.append(r)
        rmses.append(math.sqrt(sum((x - y) ** 2 for x, y in zip(est_c, true_c)) / len(active)))
        covered = 0
        for idx, i in enumerate(active):
            se = res["item_standard_errors"][i]
            if se is not None and abs(est_c[idx] - true_c[idx]) <= 1.96 * se:
                covered += 1
        coverages.append(covered / len(active))
        fits = [res["item_infit"][i] for i in active if res["item_infit"][i] is not None]
        if fits:
            infits.append(_mean(fits))
        sr = res.get("item_separation_reliability")
        if sr is not None:
            sep_rel.append(sr)
    return {
        "scenario": "rasch_1pl_recovery",
        "n_persons": n_persons,
        "n_items": n_items,
        "n_reps": n_reps,
        "seed": seed,
        "converged_reps": converged,
        "mean_difficulty_rho": round(_mean(rhos), 4) if rhos else None,
        "mean_difficulty_rmse": round(_mean(rmses), 4) if rmses else None,
        "ci95_coverage": round(_mean(coverages), 4) if coverages else None,
        "mean_item_infit": round(_mean(infits), 4) if infits else None,
        "mean_item_separation_reliability": round(_mean(sep_rel), 4) if sep_rel else None,
    }


def simulate_dif_calibration(
    n_per_group: int = 120,
    n_items: int = 8,
    dif_size: float = 0.0,
    n_reps: int = 10,
    seed: int = 7,
) -> Dict[str, Any]:
    """MH DIF：dif_size=0 时估第一类错误（C 类误报率），>0 时估检出率。"""
    rng = random.Random(seed)
    b_true = [-1.2 + 2.4 * i / (n_items - 1) for i in range(n_items)]
    flagged_rates: List[float] = []
    target_flagged = 0
    for _ in range(n_reps):
        thetas = [rng.uniform(-1.8, 1.8) for _ in range(n_per_group)]
        rows: List[List[int]] = []
        groups: List[int] = []
        for g in (0, 1):
            for theta in thetas:
                row = []
                for i, b in enumerate(b_true):
                    diff = dif_size if (g == 1 and i == 0) else 0.0
                    p = _sigmoid(theta - b - diff)
                    row.append(1 if rng.random() < p else 0)
                rows.append(row)
                groups.append(g)
        res = mantel_haenszel_dif(rows, groups)
        items = res["items"]
        if items[0]["ets_class"] == "C":
            target_flagged += 1
        flagged_rates.append(
            sum(1 for it in items if it["ets_class"] == "C") / len(items)
        )
    return {
        "scenario": "mantel_haenszel_dif",
        "n_per_group": n_per_group,
        "n_items": n_items,
        "dif_size_logit": dif_size,
        "n_reps": n_reps,
        "seed": seed,
        "false_or_true_positive_rate_any_C": round(_mean(flagged_rates), 4),
        "target_item_C_rate": round(target_flagged / n_reps, 4),
    }


def simulate_bt_coverage(
    n_items: int = 6,
    n_reps_per_pair: int = 40,
    n_boot: int = 80,
    n_reps: int = 8,
    seed: int = 13,
) -> Dict[str, Any]:
    """Bradley–Terry：已知强度下检验能力恢复与 95% Bootstrap CI 覆盖率。"""
    rng = random.Random(seed)
    names = [f"i{k}" for k in range(n_items)]
    abilities = [-1.2 + 2.4 * k / (n_items - 1) for k in range(n_items)]
    coverages: List[float] = []
    rmses: List[float] = []
    for _ in range(n_reps):
        pairs: List[Tuple[str, str]] = []
        for i in range(n_items):
            for j in range(i + 1, n_items):
                p = _sigmoid(abilities[i] - abilities[j])
                for _ in range(n_reps_per_pair):
                    if rng.random() < p:
                        pairs.append((names[i], names[j]))
                    else:
                        pairs.append((names[j], names[i]))
        res = bradley_terry_bootstrap_ci(pairs, n_boot=n_boot, seed=seed)
        est_abs = [res["abilities"][nm]["point"] for nm in names]
        true_c = [a - _mean(abilities) for a in abilities]
        est_c = [a - _mean(est_abs) for a in est_abs]
        covered = 0
        for idx, nm in enumerate(names):
            lo = res["abilities"][nm]["low"]
            hi = res["abilities"][nm]["high"]
            # bradley_terry_abilities 每次都对能力中心化，CI 与中心化真值直接可比
            if lo <= true_c[idx] <= hi:
                covered += 1
        coverages.append(covered / n_items)
        rmses.append(math.sqrt(sum((a - b) ** 2 for a, b in zip(est_c, true_c)) / n_items))
    return {
        "scenario": "bradley_terry_bootstrap_ci",
        "n_items": n_items,
        "n_reps_per_pair": n_reps_per_pair,
        "n_boot": n_boot,
        "n_reps": n_reps,
        "seed": seed,
        "ci95_coverage": round(_mean(coverages), 4),
        "ability_rmse": round(_mean(rmses), 4),
    }


def simulate_irr_signal(
    n_units: int = 40,
    n_raters: int = 4,
    noise: float = 0.8,
    n_reps: int = 10,
    seed: int = 21,
) -> Dict[str, Any]:
    """评分者一致性工具：在已知噪声下检验 ICC 与 Krippendorff α 的恢复稳定性。"""
    rng = random.Random(seed)
    iccs: List[float] = []
    alphas: List[float] = []
    for _ in range(n_reps):
        truth = [rng.randint(1, 6) for _ in range(n_units)]
        ratings: List[List[int]] = []
        for _unit in range(n_units):
            t = truth[_unit]
            row = []
            for _r in range(n_raters):
                val = t + rng.gauss(0.0, noise)
                row.append(max(1, min(6, int(round(val)))))
            ratings.append(row)
        icc = icc_2_1([[float(x) for x in row] for row in ratings])["icc_2_1"]
        alpha = krippendorff_alpha(ratings, level="ordinal")["alpha"]
        if icc is not None:
            iccs.append(icc)
        alphas.append(alpha)
    return {
        "scenario": "irr_ordinal_icc",
        "n_units": n_units,
        "n_raters": n_raters,
        "noise_sd": noise,
        "n_reps": n_reps,
        "seed": seed,
        "mean_icc_2_1": round(_mean(iccs), 4),
        "mean_krippendorff_alpha_ordinal": round(_mean(alphas), 4),
        "note": "仅验证统计量在已知噪声下的行为与稳定性，不代表真实评分者信度。",
    }


def run_simulation_suite(
    *, reps: int = 10, rasch_persons: int = 60, rasch_items: int = 10, seed: int = 42
) -> Dict[str, Any]:
    return {
        "algorithm_version": "CGF-1.4",
        "seed": seed,
        "rasch": simulate_rasch_recovery(
            n_persons=rasch_persons, n_items=rasch_items, n_reps=reps, seed=seed
        ),
        "dif_null": simulate_dif_calibration(
            n_per_group=120, n_items=8, dif_size=0.0, n_reps=reps, seed=seed + 1
        ),
        "dif_signal": simulate_dif_calibration(
            n_per_group=120, n_items=8, dif_size=1.2, n_reps=reps, seed=seed + 2
        ),
        "bt": simulate_bt_coverage(
            n_items=6, n_reps_per_pair=40, n_boot=80, n_reps=max(5, reps // 2), seed=seed + 3
        ),
        "irr": simulate_irr_signal(n_units=40, n_raters=4, noise=0.8, n_reps=reps, seed=seed + 4),
    }