"""维度结构诊断、消融增量检验与阶段概率校准（CGF-1.3）。"""

from __future__ import annotations

import math
import random
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence

from .calibration import (
    PROBABILITY_CALIBRATION,
    spearman,
    transform_stage_probabilities,
)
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
    temperature: float = PROBABILITY_CALIBRATION["temperature"],
    uniform_mix: float = PROBABILITY_CALIBRATION["uniform_mix"],
) -> Dict[str, float]:
    """对阶段概率做温度缩放 + 均匀混合（兼容旧入口，实际实现见 calibration）。"""
    return transform_stage_probabilities(
        probs, temperature=temperature, uniform_mix=uniform_mix
    )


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
    use_wordfreq: Optional[bool] = None,
    n_samples: int = 400,
    seed: int = 42,
    limit: Optional[int] = None,
) -> Dict[str, Any]:
    """在带 expect_stage 的词表上逐词生成 stage_probability 并评估校准。

    ``use_wordfreq=None`` 默认使用随包词库的自有词频画像；True 才显式启用 wordfreq。
    """
    from .benchmark import _resolve_zipf_provider
    from .lexicon import load_anchor_lexicon
    from .scoring import estimate_uncertainty

    rows = load_anchor_lexicon(lexicon_path)
    if limit is not None:
        rows = rows[: int(limit)]
        if limit < 0:
            raise ValueError("limit 不能为负")
    zipf_fn, _source = _resolve_zipf_provider(use_wordfreq)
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


def _cji_variant(
    dim_scores: Mapping[str, Optional[float]],
    reliability: Mapping[str, float],
    variant: str,
    *,
    lam: float = DEFAULT_LAMBDA,
) -> float:
    """按影子模型定义重算 CJI（不改变默认模型，用于结构对比实验）。"""
    specs = {
        "full_6d": (frozenset(), False),
        "core_5d_no_M": (frozenset({"M"}), False),
        "merged_PO": (frozenset({"O"}), True),
        "core_4d_no_M_merged_PO": (frozenset({"M", "O"}), True),
        "no_P": (frozenset({"P"}), False),
        "no_O": (frozenset({"O"}), False),
    }
    if variant not in specs:
        raise ValueError(f"未知模型变体：{variant}")
    drop, merge_po = specs[variant]
    wmap = Weights().as_dict()
    scores: Dict[str, float] = {}
    qmap: Dict[str, float] = {}
    if merge_po:
        p = dim_scores.get("P")
        o = dim_scores.get("O")
        if p is not None and o is not None:
            scores["P"] = (float(p) + float(o)) / 2.0
            qmap["P"] = (
                float(reliability.get("P", 1.0)) + float(reliability.get("O", 1.0))
            ) / 2.0
        elif p is not None:
            scores["P"] = float(p)
            qmap["P"] = float(reliability.get("P", 1.0))
        elif o is not None:
            scores["P"] = float(o)
            qmap["P"] = float(reliability.get("O", 1.0))
        wmap["P"] = wmap["P"] + wmap["O"]
    for d in DIMENSION_ORDER:
        if merge_po and d in {"P", "O"}:
            continue
        if d in drop:
            continue
        s = dim_scores.get(d)
        if s is None:
            continue
        scores[d] = float(s)
        qmap[d] = float(reliability.get(d, 1.0))
    if len(scores) < 2:
        raise ValueError("变体可用维度不足 2 个")
    num = sum(wmap[d] * qmap[d] * scores[d] for d in scores)
    den = sum(wmap[d] * qmap[d] for d in scores)
    mean_score = num / den
    bottleneck = max(shrunk_score(scores[d], qmap[d]) for d in scores)
    return round(100.0 * ((1.0 - lam) * mean_score + lam * bottleneck), 1)


def model_variant_analysis(
    records: Sequence[Mapping[str, Any]],
    *,
    n_boot: int = 200,
    seed: int = 42,
) -> Dict[str, Any]:
    """影子结构实验：去 M、P/O 合并、去 P、去 O 与完整六维在同一冻结边界下对比。

    这是诊断性影子模型，不修改默认 CGF 权重或边界；所有差异需在独立数据上复核。
    """
    from .stages import BOUNDARIES

    if not records:
        raise ValueError("records 为空")
    levels = [int(r["expect_level"]) for r in records]
    variants = [
        "full_6d",
        "core_5d_no_M",
        "merged_PO",
        "core_4d_no_M_merged_PO",
        "no_P",
        "no_O",
    ]
    scores_by_variant: Dict[str, List[float]] = {
        v: [_cji_variant(r["dim_scores"], r["reliability"], v) for r in records]
        for v in variants
    }
    full_scores = scores_by_variant["full_6d"]
    full_metrics = classification_metrics(levels, full_scores, BOUNDARIES)
    out: Dict[str, Any] = {
        "n": len(records),
        "baseline_variant": "full_6d",
        "note": "影子实验；冻结边界不变，不自动替换默认模型。变体差异应视为探索性证据。",
        "variants": {},
    }
    for variant in variants:
        scores = scores_by_variant[variant]
        metrics = classification_metrics(levels, scores, BOUNDARIES)
        item: Dict[str, Any] = {
            "metrics": {
                **metrics,
                "spearman_rho": round(spearman(levels, scores), 4),
            },
            "delta_exact_vs_full": round(
                metrics["exact_accuracy"] - full_metrics["exact_accuracy"], 4
            ),
            "delta_spearman_vs_full": round(
                spearman(levels, scores) - spearman(levels, full_scores), 4
            ),
        }
        if variant != "full_6d":
            cmp_exact = paired_bootstrap_comparison(
                levels, full_scores, scores, BOUNDARIES, n_boot=n_boot, seed=seed
            )["exact_accuracy"]
            cmp_spearman = paired_bootstrap_comparison(
                levels, full_scores, scores, BOUNDARIES, n_boot=n_boot, seed=seed
            )["spearman"]
            item["exact_diff_ci"] = [
                round(-cmp_exact["diff_high"], 4),
                round(-cmp_exact["diff_low"], 4),
            ]
            item["exact_p_two_sided"] = cmp_exact["p_two_sided"]
            item["spearman_diff_ci"] = [
                round(-cmp_spearman["diff_high"], 4),
                round(-cmp_spearman["diff_low"], 4),
            ]
            item["spearman_p_two_sided"] = cmp_spearman["p_two_sided"]
        out["variants"][variant] = item
    return out


def _group_metrics(records: Sequence[Mapping[str, Any]]) -> Dict[str, Any]:
    if not records:
        return {"n": 0}
    n = len(records)
    exact = sum(int(int(r["pred_level"]) == int(r["expect_level"])) for r in records) / n
    adjacent = (
        sum(
            int(abs(int(r["pred_level"]) - int(r["expect_level"])) <= 1)
            for r in records
        )
        / n
    )
    mae = (
        sum(
            abs(int(r["pred_level"]) - int(r["expect_level"])) for r in records
        )
        / n
    )
    return {
        "n": n,
        "exact_accuracy": round(exact, 4),
        "adjacent_accuracy": round(adjacent, 4),
        "mae_stages": round(mae, 4),
    }


def subgroup_diagnostics(records: Sequence[Mapping[str, Any]]) -> Dict[str, Any]:
    """按阶段、词长、词频段（及可选评分模式）检查分组准确率与公平性差距。

    records 需含 expect_level、pred_level；可选 word / length、zipf、mode。
    """
    if not records:
        raise ValueError("records 为空")
    rows = []
    for r in records:
        word = str(r.get("word", ""))
        length = int(r["length"]) if r.get("length") is not None else len(word)
        rows.append({**r, "_length": length})
    groups: Dict[str, Dict[str, Dict[str, Any]]] = {}
    by_stage: Dict[str, List[Mapping[str, Any]]] = {}
    by_length: Dict[str, List[Mapping[str, Any]]] = {}
    by_zipf: Dict[str, List[Mapping[str, Any]]] = {}
    by_mode: Dict[str, List[Mapping[str, Any]]] = {}
    for r in rows:
        by_stage.setdefault(f"S{int(r['expect_level'])}", []).append(r)
        L = int(r["_length"])
        lb = "1-4" if L <= 4 else "5-6" if L <= 6 else "7-8" if L <= 8 else "9+"
        by_length.setdefault(lb, []).append(r)
        z = r.get("zipf")
        if z is None:
            zb = "missing"
        else:
            zf = float(z)
            zb = "<3" if zf < 3 else "3-4" if zf < 4 else "4-5" if zf < 5 else ">=5"
        by_zipf.setdefault(zb, []).append(r)
        if r.get("mode") is not None:
            by_mode.setdefault(str(r["mode"]), []).append(r)
    for key, bucket in (
        ("stage", by_stage),
        ("word_length", by_length),
        ("zipf_band", by_zipf),
        ("mode", by_mode),
    ):
        if bucket:
            groups[key] = {
                name: _group_metrics(items) for name, items in sorted(bucket.items())
            }

    def _gap(section: Optional[Dict[str, Dict[str, Any]]]) -> Optional[float]:
        if not section:
            return None
        # 小组（n<5）不参与最大差距计算，避免单个样本制造“公平性差距”假象。
        vals = [
            v["exact_accuracy"]
            for v in section.values()
            if v.get("n", 0) >= 5
        ]
        return round(max(vals) - min(vals), 4) if vals else None

    gaps = {
        "stage": _gap(groups.get("stage")),
        "word_length": _gap(groups.get("word_length")),
        "zipf_band": _gap(groups.get("zipf_band")),
        "mode": _gap(groups.get("mode")),
    }
    return {
        "n": len(rows),
        "groups": groups,
        "exact_accuracy_gap": gaps,
        "note": "分组样本较小时差异不稳定；across-group 差距仅使用 n≥5 的组，只用于发现潜在偏差，不是显著性或因果结论。",
    }


def uncertainty_attribution(
    result: Mapping[str, Any],
    *,
    n_samples: int = 2000,
    seed: int = 42,
    weight_sd: float = 0.15,
    lambda_sd: float = 0.15,
    boundary_samples: Optional[Sequence[Sequence[float]]] = None,
) -> Dict[str, Any]:
    """把 CJI 不确定性顺序分解为输入测量误差、权重/λ、边界与交互项。

    顺序方差分解（非唯一 Shapley 分解）：三个组件分别相对“仅输入误差”的方差增量计算，
    剩余归入交互项；数值用于识别主导来源，不应解释为精确因果份额。
    """
    from .stages import BOUNDARIES, STAGES, stage_for

    if n_samples < 100:
        raise ValueError("n_samples 至少为 100")
    dims = result["dimensions"]
    base_lam = float(result["aggregation"]["lambda"])
    keys: Dict[str, Dict[str, float]] = {}
    for k in DIMENSION_ORDER:
        d = dims[k]
        if not d["available"]:
            continue
        q = float(d["reliability"])
        eff = float(d["effective_weight"])
        if eff <= 0:
            continue
        keys[k] = {
            "score": float(d["score"]),
            "q": q,
            "eff": eff,
            "sigma": 0.5 * math.sqrt(max(0.0, 1.0 - q)),
        }
    if len(keys) < 2:
        raise ValueError("可用维度不足 2 个，无法分解不确定性")
    b_list: Optional[List[Sequence[float]]] = None
    if boundary_samples is not None:
        b_list = [tuple(float(x) for x in b) for b in boundary_samples]
        if not b_list or any(len(b) != 5 or list(b) != sorted(b) for b in b_list):
            raise ValueError("boundary_samples 需为非空且每组 5 个升序数值")

    def simulate(
        *,
        perturb_model: bool,
        scenario_seed: int,
    ) -> List[float]:
        rng = random.Random(scenario_seed)
        out = []
        for _ in range(n_samples):
            a_sum = 0.0
            b_max = -1.0
            factors = {
                k: (
                    min(4.0, max(0.25, math.exp(rng.gauss(0.0, weight_sd))))
                    if perturb_model
                    else 1.0
                )
                for k in keys
            }
            eff_total = sum(v["eff"] * factors[k] for k, v in keys.items())
            lam = (
                min(1.0, max(0.0, rng.gauss(base_lam, lambda_sd)))
                if perturb_model
                else base_lam
            )
            for k, v in keys.items():
                d = v["score"]
                if v["sigma"] > 0:
                    d = min(1.0, max(0.0, d + rng.gauss(0.0, v["sigma"])))
                a_sum += v["eff"] * factors[k] * d
                shrunk = shrunk_score(d, v["q"])
                if shrunk > b_max:
                    b_max = shrunk
            a = a_sum / eff_total
            cji = round(100.0 * ((1.0 - lam) * a + lam * b_max), 1)
            out.append(cji)
        return out

    def stats(samples: Sequence[float]) -> Dict[str, Any]:
        vals = sorted(samples)
        n = len(vals)
        mean = sum(vals) / n
        var = sum((x - mean) ** 2 for x in vals) / max(1, n - 1)
        return {
            "mean": round(mean, 2),
            "low": round(vals[int(0.025 * (n - 1))], 2),
            "high": round(vals[int(0.975 * (n - 1))], 2),
            "std": round(math.sqrt(var), 3),
            "variance": round(var, 4),
        }

    inp = simulate(perturb_model=False, scenario_seed=seed)
    with_m = simulate(perturb_model=True, scenario_seed=seed)
    s_inp, s_m = stats(inp), stats(with_m)
    v_inp = s_inp["variance"]
    v_m = max(0.0, s_m["variance"] - v_inp)
    total = v_inp + v_m
    shares = {
        "input_measurement": round(v_inp / total, 4) if total > 0 else 0.0,
        "weights_and_lambda": round(v_m / total, 4) if total > 0 else 0.0,
    }
    # 边界只影响离散阶段判定，不影响连续 CJI 方差；单独报告阶段翻转率。
    frozen_stage = stage_for(float(result["cji"]), boundaries=BOUNDARIES).code
    disagreements = 0
    boundary_trials = 0
    if b_list:
        for bnd in b_list:
            boundary_trials += 1
            if stage_for(float(result["cji"]), boundaries=bnd).code != frozen_stage:
                disagreements += 1
    stage_boundary_instability = round(
        disagreements / boundary_trials, 4
    ) if boundary_trials else 0.0
    stage_probs = {st.code: 0 for st in STAGES}
    for cji in with_m:
        stage_probs[stage_for(cji, boundaries=BOUNDARIES).code] += 1
    return {
        "method": "sequential_monte_carlo_variance_decomposition",
        "n_samples": n_samples,
        "seed": seed,
        "weight_sd": weight_sd,
        "lambda_sd": lambda_sd,
        "scenarios": {
            "input_only": s_inp,
            "input_plus_model": s_m,
        },
        "model_stage_probability": {
            k: round(v / n_samples, 4) for k, v in stage_probs.items() if v > 0
        },
        "boundary": {
            "frozen_stage": frozen_stage,
            "boundary_stage_instability": stage_boundary_instability,
            "bootstrap_boundary_n": len(b_list) if b_list else 0,
            "note": "边界误差只改变离散阶段判定，不计入连续 CJI 方差；该值为原阶段被 bootstrap 边界翻转的比例。",
        },
        "variance_share": shares,
        "note": "顺序方差分解；用于判断主导不确定性来源，不是唯一因果份额。",
    }