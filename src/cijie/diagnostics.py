"""维度结构诊断、消融增量检验与阶段概率校准（CGF-1.3）。"""

from __future__ import annotations

import math
import random
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence

from .calibration import spearman
from .psychometrics import fit_ridge_regression
from .scoring import DEFAULT_LAMBDA, RELIABILITY, DIMENSION_ORDER, Weights, analyze, shrunk_score
from .stages import Stage, stage_by_code, stage_for
from .validation import classification_metrics, paired_bootstrap_comparison


def _pearson(xs: Sequence[float], ys: Sequence[float]) -> float:
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    vx = sum((x - mx) ** 2 for x in xs)
    vy = sum((y - my) ** 2 for y in ys)
    if vx <= 0 or vy <= 0:
        return 0.0
    return cov / math.sqrt(vx * vy)


def _solve_linear(A: List[List[float]], b: List[float]) -> List[float]:
    """小型线性方程组高斯消元（带部分选主元）。"""
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(M[r][col]))
        if abs(M[pivot][col]) < 1e-12:
            raise ValueError("矩阵奇异")
        M[col], M[pivot] = M[pivot], M[col]
        pv = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= pv
        for r in range(n):
            if r == col:
                continue
            f = M[r][col]
            if f:
                for j in range(col, n + 1):
                    M[r][j] -= f * M[col][j]
    return [M[i][n] for i in range(n)]


def dimension_correlations(records: Sequence[Mapping[str, Any]]) -> Dict[str, Any]:
    """可用维度的 Spearman 相关矩阵、Pearson 矩阵与 VIF。

    默认使用六维完整记录；若缺少词频等导致某维全不可用，则自动退化为
    所有记录共同可用的维度子集（至少 3 维），并在 `dimensions` 中声明。
    """
    dims = [
        d
        for d in DIMENSION_ORDER
        if records and all(r["dim_scores"].get(d) is not None for r in records)
    ]
    if len(dims) < 3:
        # 若并非全部记录都含某维（如部分词缺 IPA），仍筛出六维完整记录
        candidates = [
            d
            for d in DIMENSION_ORDER
            if any(r["dim_scores"].get(d) is not None for r in records)
        ]
        complete = [
            r
            for r in records
            if all(r["dim_scores"].get(d) is not None for d in candidates)
        ]
        dims = candidates
    else:
        complete = list(records)
    if len(dims) < 3 or len(complete) < len(dims) + 1:
        raise ValueError("可用维度或完整样本不足（至少 3 维且样本数 > 维数）")
    cols = {d: [float(r["dim_scores"][d]) for r in complete] for d in dims}
    spearman_matrix: Dict[str, Dict[str, float]] = {}
    pearson_matrix: Dict[str, Dict[str, float]] = {}
    for a in dims:
        spearman_matrix[a] = {}
        pearson_matrix[a] = {}
        for b in dims:
            spearman_matrix[a][b] = round(spearman(cols[a], cols[b]), 4)
            pearson_matrix[a][b] = round(_pearson(cols[a], cols[b]), 4)

    vif: Dict[str, float] = {}
    X = [[cols[d][i] for d in dims] for i in range(len(complete))]
    for j, d in enumerate(dims):
        y = [row[j] for row in X]
        others = [[row[k] for k in range(len(dims)) if k != j] for row in X]
        try:
            model = fit_ridge_regression(others, y, ridge=0.0, fit_intercept=True)
            preds = [
                model["intercept"]
                + sum(c * v for c, v in zip(model["coefficients"], row))
                for row in others
            ]
            my = sum(y) / len(y)
            sst = sum((v - my) ** 2 for v in y)
            sse = sum((v - p) ** 2 for v, p in zip(y, preds))
            r2 = 1.0 - sse / sst if sst > 0 else 0.0
            vif[d] = round(1.0 / max(1e-9, 1.0 - r2), 4)
        except ValueError:
            # 完全共线：以 999 作为上界哨兵值，提示该维度不可与其他维度同时解释
            vif[d] = 999.0

    return {
        "n_complete": len(complete),
        "dimensions": dims,
        "spearman": spearman_matrix,
        "pearson": pearson_matrix,
        "vif": vif,
        "note": "VIF>5 提示该维度与其他维度高度共线；相关矩阵用于检查各维是否真正可区分。缺少词频时 F 不参与相关结构诊断。",
    }


def _cji_from_dims(
    dim_scores: Mapping[str, Optional[float]],
    reliability: Mapping[str, float],
    *,
    lam: float = DEFAULT_LAMBDA,
    drop: Optional[str] = None,
) -> float:
    wmap = Weights().as_dict()
    available: Dict[str, float] = {}
    qmap: Dict[str, float] = {}
    for d in DIMENSION_ORDER:
        if d == drop:
            continue
        s = dim_scores.get(d)
        if s is None:
            continue
        available[d] = float(s)
        qmap[d] = float(reliability.get(d, 1.0))
    if len(available) < 2:
        raise ValueError("可用维度不足 2 个")
    num = sum(wmap[d] * qmap[d] * available[d] for d in available)
    den = sum(wmap[d] * qmap[d] for d in available)
    mean_score = num / den
    bottleneck = max(
        shrunk_score(available[d], qmap[d]) for d in available
    )
    return round(100.0 * ((1.0 - lam) * mean_score + lam * bottleneck), 1)


def ablation_analysis(
    records: Sequence[Mapping[str, Any]],
    *,
    n_boot: int = 200,
    seed: int = 42,
) -> Dict[str, Any]:
    """逐一删除维度，用配对 Bootstrap 检验精确命中/排序是否显著下降。

    固定冻结边界 `[29.6, 42.2, 56.0, 64.8, 72.7]`，仅看维度增量信息。
    若某维度删除后指标不降（或置信区间跨 0），说明它在该锚点体系下缺少独立增量。
    """
    from .stages import BOUNDARIES

    levels = [int(r["expect_level"]) for r in records]
    full_scores = [
        _cji_from_dims(r["dim_scores"], r["reliability"]) for r in records
    ]
    full_m = classification_metrics(levels, full_scores, BOUNDARIES)
    results: Dict[str, Any] = {
        "n": len(records),
        "full": {
            **full_m,
            "spearman_rho": round(spearman(levels, full_scores), 4),
        },
        "ablation": {},
    }
    for dim in DIMENSION_ORDER:
        dropped_scores = [
            _cji_from_dims(r["dim_scores"], r["reliability"], drop=dim)
            for r in records
        ]
        m = classification_metrics(levels, dropped_scores, BOUNDARIES)
        cmp_exact = paired_bootstrap_comparison(
            levels, full_scores, dropped_scores, BOUNDARIES, n_boot=n_boot, seed=seed
        )["exact_accuracy"]
        cmp_spearman = paired_bootstrap_comparison(
            levels, full_scores, dropped_scores, BOUNDARIES, n_boot=n_boot, seed=seed
        )["spearman"]
        results["ablation"][dim] = {
            "dropped_metrics": {
                **m,
                "spearman_rho": round(spearman(levels, dropped_scores), 4),
            },
            "delta_exact_full_minus_dropped": round(
                full_m["exact_accuracy"] - m["exact_accuracy"], 4
            ),
            # paired_bootstrap 返回 b-a（被删−完整）；取负后解释为「完整−被删」的增量
            "exact_diff_ci": [round(-cmp_exact["diff_high"], 4), round(-cmp_exact["diff_low"], 4)],
            "exact_p_two_sided": cmp_exact["p_two_sided"],
            "delta_spearman_full_minus_dropped": round(
                spearman(levels, full_scores) - spearman(levels, dropped_scores), 4
            ),
            "spearman_diff_ci": [round(-cmp_spearman["diff_high"], 4), round(-cmp_spearman["diff_low"], 4)],
            "spearman_p_two_sided": cmp_spearman["p_two_sided"],
        }
    return results


def _prob_vector(probs: Mapping[str, float]) -> List[float]:
    vec = [max(0.0, float(probs.get(f"S{k}", 0.0))) for k in range(1, 7)]
    total = sum(vec)
    if total <= 0:
        raise ValueError("阶段概率之和必须大于 0")
    return [v / total for v in vec]


def temperature_uniform_transform(
    probs: Mapping[str, float],
    *,
    temperature: float = 1.0,
    uniform_mix: float = 0.0,
) -> Dict[str, float]:
    """对阶段概率做温度缩放 + 均匀混合（两者都只使用概率向量，不偷看标签）。"""
    if temperature <= 0:
        raise ValueError("temperature 必须大于 0")
    if not (0.0 <= uniform_mix <= 1.0):
        raise ValueError("uniform_mix 必须在 [0,1] 内")
    vec = _prob_vector(probs)
    if abs(temperature - 1.0) > 1e-12:
        vec = [p ** (1.0 / temperature) for p in vec]
        s = sum(vec)
        vec = [p / s for p in vec]
    if uniform_mix > 0:
        vec = [(1.0 - uniform_mix) * p + uniform_mix / 6.0 for p in vec]
    return {f"S{k}": round(vec[k - 1], 8) for k in range(1, 7)}


def _log_loss_of_pairs(pairs: Sequence[Mapping[str, Any]], eps: float = 1e-12) -> float:
    total = 0.0
    for item in pairs:
        true = int(item["true_level"])
        vec = _prob_vector(item["probs"])
        total += -math.log(max(eps, vec[true - 1]))
    return total / len(pairs)


def fit_probability_calibrator(
    pairs: Sequence[Mapping[str, Any]],
) -> Dict[str, Any]:
    """在带真值阶段的数据上选择温度缩放 + 均匀混合系数（按 log loss 网格搜索）。"""
    if not pairs:
        raise ValueError("pairs 为空")
    temperatures = [0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0]
    mixes = [0.0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5]
    best = None
    for temp in temperatures:
        for mix in mixes:
            transformed = [
                {
                    "true_level": p["true_level"],
                    "probs": temperature_uniform_transform(
                        p["probs"], temperature=temp, uniform_mix=mix
                    ),
                }
                for p in pairs
            ]
            ll = _log_loss_of_pairs(transformed)
            if best is None or ll < best["log_loss"]:
                best = {"temperature": temp, "uniform_mix": mix, "log_loss": round(ll, 4)}
    return best  # type: ignore[return-value]


def cross_validated_probability_calibration(
    pairs: Sequence[Mapping[str, Any]],
    *,
    k: int = 5,
    seed: int = 42,
) -> Dict[str, Any]:
    """分层 K 折：每折只用训练部分拟合校准器，在测试部分评估，避免乐观偏差。"""
    n = len(pairs)
    if n < 2:
        raise ValueError("样本至少 2 条")
    k = max(2, min(int(k), n))
    order = list(range(n))
    random.Random(seed).shuffle(order)
    folds: List[List[int]] = [[] for _ in range(k)]
    for idx, pos in enumerate(sorted(order, key=lambda i: (int(pairs[i]["true_level"]), i))):
        folds[idx % k].append(pos)
    oof: List[Optional[Mapping[str, Any]]] = [None] * n
    chosen = []
    for f in range(k):
        test_idx = set(folds[f])
        train = [pairs[i] for i in range(n) if i not in test_idx]
        if not train:
            continue
        cal = fit_probability_calibrator(train)
        chosen.append(
            {
                "fold": f + 1,
                "n_test": len(test_idx),
                "temperature": cal["temperature"],
                "uniform_mix": cal["uniform_mix"],
            }
        )
        for i in sorted(test_idx):
            item = pairs[i]
            oof[i] = {
                "true_level": item["true_level"],
                "probs": temperature_uniform_transform(
                    item["probs"],
                    temperature=cal["temperature"],
                    uniform_mix=cal["uniform_mix"],
                ),
            }
    calibrated_pairs = [p for p in oof if p is not None]
    return {
        "k": k,
        "seed": seed,
        "method": "cross_validated_temperature_plus_uniform_mix",
        "folds": chosen,
        "calibrated_oof": evaluate_stage_probabilities(calibrated_pairs),
        "note": "校准器只用训练折拟合；calibrated_oof 为折外预测的诚实评估。",
    }


def evaluate_stage_probabilities(
    pairs: Sequence[Mapping[str, Any]],
    *,
    n_bins: int = 5,
) -> Dict[str, Any]:
    """评估每词 stage_probability 的校准质量。

    pairs 中每项含 true_level（1–6）与 probs（{"S1": p1, ...}）。
    返回 multiclass Brier、log loss、top-label 置信度期望校准误差（ECE）与预测准确率。
    """
    if not pairs:
        raise ValueError("pairs 为空")
    eps = 1e-12
    brier_sum = 0.0
    logloss_sum = 0.0
    top_correct = 0
    confidences: List[float] = []
    correctness: List[int] = []
    for item in pairs:
        true = int(item["true_level"])
        probs = item["probs"]
        vec = [float(probs.get(f"S{k}", 0.0)) for k in range(1, 7)]
        total = sum(vec)
        if total <= 0:
            raise ValueError("阶段概率之和必须大于 0")
        vec = [v / total for v in vec]
        onehot = [1.0 if k == true else 0.0 for k in range(1, 7)]
        brier_sum += sum((p - y) ** 2 for p, y in zip(vec, onehot))
        logloss_sum += -math.log(max(eps, vec[true - 1]))
        pred = max(range(6), key=lambda i: vec[i]) + 1
        conf = max(vec)
        corr = int(pred == true)
        top_correct += corr
        confidences.append(conf)
        correctness.append(corr)
    n = len(pairs)
    # top-label ECE
    bins: List[List[tuple]] = [[] for _ in range(n_bins)]
    for conf, corr in zip(confidences, correctness):
        idx = min(n_bins - 1, int(conf * n_bins))
        bins[idx].append((conf, corr))
    ece = 0.0
    bin_details = []
    for idx, bucket in enumerate(bins):
        if not bucket:
            continue
        avg_conf = sum(c for c, _ in bucket) / len(bucket)
        avg_acc = sum(a for _, a in bucket) / len(bucket)
        ece += (len(bucket) / n) * abs(avg_acc - avg_conf)
        bin_details.append(
            {
                "bin": idx,
                "n": len(bucket),
                "mean_confidence": round(avg_conf, 4),
                "accuracy": round(avg_acc, 4),
            }
        )
    return {
        "n": n,
        "multiclass_brier": round(brier_sum / n, 4),
        "log_loss": round(logloss_sum / n, 4),
        "top_label_ece": round(ece, 4),
        "top_label_accuracy": round(top_correct / n, 4),
        "n_bins": n_bins,
        "bins": bin_details,
        "note": "Brier/ECE 越接近 0 越好；ECE 衡量置信度与正确率是否匹配，而非只看准确率。",
    }


def probability_calibration_from_lexicon(
    lexicon_path: Optional[str] = None,
    *,
    use_wordfreq: bool = True,
    n_samples: int = 400,
    seed: int = 42,
    limit: Optional[int] = None,
) -> Dict[str, Any]:
    """在带 expect_stage 的词表上逐词生成 stage_probability 并评估校准。"""
    from .benchmark import _zipf_provider
    from .lexicon import load_anchor_lexicon
    from .scoring import estimate_uncertainty

    rows = load_anchor_lexicon(lexicon_path)
    if limit is not None:
        rows = rows[: int(limit)]
        if limit < 0:
            raise ValueError("limit 不能为负")
    zipf_fn = _zipf_provider() if use_wordfreq else None
    pairs = []
    for row in rows:
        kwargs = row.to_kwargs()
        if zipf_fn is not None:
            kwargs["zipf"] = zipf_fn(row.word)
        res = analyze(row.word, **kwargs)
        u = estimate_uncertainty(res, n_samples=n_samples, seed=seed)
        true_level = stage_by_code(row.expect_stage).level
        pairs.append({"word": row.word, "true_level": true_level, "probs": u["stage_probability"]})
    raw = evaluate_stage_probabilities(pairs)
    cv = cross_validated_probability_calibration(pairs, k=5, seed=seed)
    return {
        **raw,
        "raw": raw,
        **{k: v for k, v in cv.items() if k != "calibrated_oof"},
        "calibrated_oof": cv["calibrated_oof"],
        "note": raw["note"] + " 另提供 5 折温度缩放+均匀混合后的折外校准结果（calibrated_oof）。",
    }