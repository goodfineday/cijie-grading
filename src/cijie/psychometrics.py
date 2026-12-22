"""心理测量工具（Psychometrics）：纯 Python 岭回归权重学习与 Rasch 1PL 模型。

用途：
- `fit_ridge_regression` / `learn_dimension_weights`：从「分项得分 → 人工难度/阶别」
  数据中学习维度权重，用于检查先验权重是否合理、或为新词表拟合数据驱动权重。
- `fit_rasch`：对「学生 × 词项」的 0/1 作答矩阵拟合 1 参数 Logistic 模型
  （Rasch），同时估计词项难度 b 与被试能力 θ，为未来真实学习者校准提供工具。
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence

from .calibration import spearman
from .scoring import DIMENSION_ORDER


def solve_linear_system(
    matrix: Sequence[Sequence[float]], rhs: Sequence[float], eps: float = 1e-12
) -> List[float]:
    """Gaussian elimination with partial pivoting；矩阵奇异时抛出 ValueError。"""
    n = len(rhs)
    if n == 0:
        raise ValueError("空方程组")
    if len(matrix) != n or any(len(row) != n for row in matrix):
        raise ValueError("系数矩阵必须为方阵且与 rhs 等长")
    aug = [[float(matrix[i][j]) for j in range(n)] + [float(rhs[i])] for i in range(n)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(aug[r][col]))
        if abs(aug[pivot][col]) < eps:
            raise ValueError("线性方程组奇异或接近奇异，请增大 ridge")
        if pivot != col:
            aug[col], aug[pivot] = aug[pivot], aug[col]
        pv = aug[col][col]
        for j in range(col, n + 1):
            aug[col][j] /= pv
        for r in range(n):
            if r == col:
                continue
            factor = aug[r][col]
            if factor == 0:
                continue
            for j in range(col, n + 1):
                aug[r][j] -= factor * aug[col][j]
    return [aug[i][n] for i in range(n)]


def fit_ridge_regression(
    X: Sequence[Sequence[float]],
    y: Sequence[float],
    ridge: float = 0.1,
    fit_intercept: bool = True,
) -> Dict[str, Any]:
    """岭回归（闭式解）：min ||y - Xb - b0||^2 + ridge * ||b||^2。

    返回 {"coefficients": [...], "intercept": float, "ridge": float, "n_samples": int}。
    截距不参与惩罚。
    """
    if len(X) != len(y):
        raise ValueError("X 与 y 样本数不一致")
    n = len(y)
    if n == 0:
        raise ValueError("样本为空")
    p = len(X[0])
    if p == 0 or any(len(row) != p for row in X):
        raise ValueError("X 的列数不一致或为空")
    if ridge < 0:
        raise ValueError("ridge 不能为负")

    x_mean = [sum(X[i][j] for i in range(n)) / n for j in range(p)] if fit_intercept else [0.0] * p
    y_mean = sum(y) / n if fit_intercept else 0.0

    A = [[0.0] * p for _ in range(p)]
    bvec = [0.0] * p
    for i in range(n):
        row = [float(X[i][j]) - x_mean[j] for j in range(p)]
        yi = float(y[i]) - y_mean
        for j in range(p):
            bvec[j] += row[j] * yi
            for k in range(p):
                A[j][k] += row[j] * row[k]
    for j in range(p):
        A[j][j] += float(ridge)
    coef = solve_linear_system(A, bvec)
    intercept = y_mean - sum(coef[j] * x_mean[j] for j in range(p)) if fit_intercept else 0.0
    return {
        "coefficients": coef,
        "intercept": intercept,
        "ridge": float(ridge),
        "n_samples": n,
    }


def predict_linear(model: Dict[str, Any], row: Sequence[float]) -> float:
    return float(model["intercept"]) + sum(
        c * float(x) for c, x in zip(model["coefficients"], row)
    )


def _sse(y: Sequence[float], preds: Sequence[float]) -> float:
    return sum((float(a) - float(b)) ** 2 for a, b in zip(y, preds))


def r_squared(y: Sequence[float], preds: Sequence[float]) -> float:
    """决定系数 R²；目标值全相同时返回 0。"""
    n = len(y)
    mean_y = sum(y) / n
    sst = sum((float(v) - mean_y) ** 2 for v in y)
    if sst == 0:
        return 0.0
    return 1.0 - _sse(y, preds) / sst


def learn_dimension_weights(
    records: Sequence[Dict[str, Any]],
    ridge: float = 0.1,
    target_key: str = "expect_level",
    score_key: str = "dim_scores",
) -> Dict[str, Any]:
    """从样本学习六维权重。

    records 中每条需包含 target_key（数值难度/阶别）与 score_key（六维分项字典）。
    返回原始回归系数、归一化非负权重（负系数截断为 0 后归一）以及样本内/留一 CV 指标。
    """
    if len(records) < len(DIMENSION_ORDER) + 1:
        raise ValueError(f"样本数不足：至少需要 {len(DIMENSION_ORDER) + 1} 条")
    X: List[List[float]] = []
    y: List[float] = []
    for rec in records:
        scores = rec[score_key]
        missing = [d for d in DIMENSION_ORDER if d not in scores or scores[d] is None]
        if missing:
            raise ValueError(f"样本缺少维度分数：{missing}")
        X.append([float(scores[d]) for d in DIMENSION_ORDER])
        y.append(float(rec[target_key]))
    if len(set(y)) < 2:
        raise ValueError("目标值没有变化，无法学习权重")

    model = fit_ridge_regression(X, y, ridge=ridge, fit_intercept=True)
    coefs = model["coefficients"]
    positive = [max(0.0, c) for c in coefs]
    total = sum(positive)
    if total <= 0:
        normalized = [1.0 / len(coefs)] * len(coefs)
    else:
        normalized = [c / total for c in positive]

    in_sample_preds = [predict_linear(model, row) for row in X]
    loo_preds: List[float] = []
    for i in range(len(X)):
        sub_X = [row for j, row in enumerate(X) if j != i]
        sub_y = [val for j, val in enumerate(y) if j != i]
        sub_model = fit_ridge_regression(sub_X, sub_y, ridge=ridge, fit_intercept=True)
        loo_preds.append(predict_linear(sub_model, X[i]))

    return {
        "dimensions": list(DIMENSION_ORDER),
        "ridge": float(ridge),
        "n_samples": len(X),
        "raw_coefficients": {d: round(c, 6) for d, c in zip(DIMENSION_ORDER, coefs)},
        "intercept": round(float(model["intercept"]), 6),
        "normalized_weights": {d: round(w, 6) for d, w in zip(DIMENSION_ORDER, normalized)},
        "in_sample_r2": round(r_squared(y, in_sample_preds), 6),
        "loo_r2": round(r_squared(y, loo_preds), 6),
        "loo_spearman": round(spearman(loo_preds, y), 6),
    }


def _sigmoid(x: float) -> float:
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def _logit(p: float) -> float:
    p = min(max(p, 1e-9), 1.0 - 1e-9)
    return math.log(p / (1.0 - p))


def fit_rasch(
    responses: Sequence[Sequence[Optional[int]]],
    item_names: Optional[Sequence[str]] = None,
    person_names: Optional[Sequence[str]] = None,
    max_iter: int = 500,
    tol: float = 1e-6,
    clip: float = 10.0,
) -> Dict[str, Any]:
    """拟合 Rasch 1PL：P(X_ji = 1) = sigmoid(theta_j - b_i)。

    参数:
        responses: 作答矩阵，responses[j][i] ∈ {0, 1, None}（None 视为缺失）。
    处理:
        全对/全错的被试（极端反应）与全对/全错的题项不参与估计，对应输出为 None。
    返回:
        item_difficulties（越高越难）、person_abilities、剔除情况与收敛信息。
    """
    n_persons = len(responses)
    if n_persons == 0:
        raise ValueError("作答矩阵为空")
    n_items = len(responses[0])
    if n_items == 0 or any(len(row) != n_items for row in responses):
        raise ValueError("作答矩阵必须是非空矩形")
    if item_names is None:
        item_names = [f"item{i}" for i in range(n_items)]
    if person_names is None:
        person_names = [f"person{j}" for j in range(n_persons)]
    if len(item_names) != n_items or len(person_names) != n_persons:
        raise ValueError("item_names / person_names 长度与矩阵不一致")

    data: List[List[Optional[int]]] = []
    for row in responses:
        cleaned: List[Optional[int]] = []
        for v in row:
            if v is None:
                cleaned.append(None)
            elif int(v) in (0, 1):
                cleaned.append(int(v))
            else:
                raise ValueError(f"作答值必须为 0/1/None：{v!r}")
        data.append(cleaned)

    # 题项初筛：有反应且有区分度
    active_items: List[int] = []
    for i in range(n_items):
        vals = [data[j][i] for j in range(n_persons) if data[j][i] is not None]
        if vals and any(v == 1 for v in vals) and any(v == 0 for v in vals):
            active_items.append(i)

    # 被试初筛：在活跃题项上非极端
    active_persons: List[int] = []
    for j in range(n_persons):
        vals = [data[j][i] for i in active_items if data[j][i] is not None]
        if vals and any(v == 1 for v in vals) and any(v == 0 for v in vals):
            active_persons.append(j)

    # 迭代中若题项/被试在活跃集合上退化，动态剔除并重试
    for _attempt in range(n_items + n_persons + 1):
        if len(active_items) < 2 or len(active_persons) < 2:
            raise ValueError("有效题项或被试不足，无法拟合 Rasch 模型")

        # 初始化
        b: Dict[int, float] = {}
        for i in active_items:
            vals = [data[j][i] for j in active_persons if data[j][i] is not None]
            p = sum(vals) / len(vals)
            b[i] = -_logit(p)
        theta: Dict[int, float] = {}
        for j in active_persons:
            vals = [data[j][i] for i in active_items if data[j][i] is not None]
            p = sum(vals) / len(vals)
            theta[j] = _logit(p)

        converged = False
        iterations = 0
        for it in range(1, max_iter + 1):
            iterations = it
            # 更新被试能力
            for j in active_persons:
                r = 0.0
                pred = 0.0
                info = 0.0
                for i in active_items:
                    v = data[j][i]
                    if v is None:
                        continue
                    r += v
                    p = _sigmoid(theta[j] - b[i])
                    pred += p
                    info += p * (1.0 - p)
                if info > 1e-12:
                    step = (r - pred) / info
                    step = max(-5.0, min(5.0, step))
                    theta[j] = max(-clip, min(clip, theta[j] + step))
            # 更新题项难度
            for i in active_items:
                c = 0.0
                pred = 0.0
                info = 0.0
                for j in active_persons:
                    v = data[j][i]
                    if v is None:
                        continue
                    c += v
                    p = _sigmoid(theta[j] - b[i])
                    pred += p
                    info += p * (1.0 - p)
                if info > 1e-12:
                    step = (pred - c) / info
                    step = max(-5.0, min(5.0, step))
                    b[i] = max(-clip, min(clip, b[i] + step))
            # 识别度校验：剔除在活跃集合上退化的题项/被试
            bad_item = False
            for i in active_items:
                vals = [data[j][i] for j in active_persons if data[j][i] is not None]
                if not vals or all(v == vals[0] for v in vals):
                    active_items = [x for x in active_items if x != i]
                    bad_item = True
                    break
            bad_person = False
            for j in active_persons:
                vals = [data[j][i] for i in active_items if data[j][i] is not None]
                if not vals or all(v == vals[0] for v in vals):
                    active_persons = [x for x in active_persons if x != j]
                    bad_person = True
                    break
            if bad_item or bad_person:
                break  # 重新初始化

            # 中心化
            mean_b = sum(b.values()) / len(b)
            for i in b:
                b[i] -= mean_b
            for j in theta:
                theta[j] -= mean_b
            # 收敛检查：用本轮更新前无法直接比较，这里通过下一步预测变化判断
            # 简化：在下一轮开始时通过记录前后差异判断
            if it == 1:
                prev_b = dict(b)
                prev_theta = dict(theta)
                continue
            diff_b = max(abs(b[i] - prev_b[i]) for i in b)
            diff_t = max(abs(theta[j] - prev_theta[j]) for j in theta)
            prev_b = dict(b)
            prev_theta = dict(theta)
            if diff_b < tol and diff_t < tol:
                converged = True
                break
        else:
            # 达到最大迭代
            converged = False

        if converged or iterations >= max_iter:
            item_out: List[Optional[float]] = [None] * n_items
            person_out: List[Optional[float]] = [None] * n_persons
            item_se: List[Optional[float]] = [None] * n_items
            person_se: List[Optional[float]] = [None] * n_persons
            item_infit: List[Optional[float]] = [None] * n_items
            item_outfit: List[Optional[float]] = [None] * n_items
            person_infit: List[Optional[float]] = [None] * n_persons
            person_outfit: List[Optional[float]] = [None] * n_persons

            for i in active_items:
                item_out[i] = round(b[i], 6)
                info = 0.0
                sq_resid = 0.0
                std_sq = 0.0
                n_obs = 0
                for j in active_persons:
                    v = data[j][i]
                    if v is None:
                        continue
                    p = _sigmoid(theta[j] - b[i])
                    w = p * (1.0 - p)
                    info += w
                    resid = v - p
                    sq_resid += resid * resid
                    if w > 1e-12:
                        std_sq += (resid * resid) / w
                    n_obs += 1
                item_se[i] = round(1.0 / math.sqrt(info), 6) if info > 1e-12 else None
                if info > 1e-12 and n_obs:
                    item_infit[i] = round(sq_resid / info, 4)
                    item_outfit[i] = round(std_sq / n_obs, 4)

            for j in active_persons:
                person_out[j] = round(theta[j], 6)
                info = 0.0
                sq_resid = 0.0
                std_sq = 0.0
                n_obs = 0
                for i in active_items:
                    v = data[j][i]
                    if v is None:
                        continue
                    p = _sigmoid(theta[j] - b[i])
                    w = p * (1.0 - p)
                    info += w
                    resid = v - p
                    sq_resid += resid * resid
                    if w > 1e-12:
                        std_sq += (resid * resid) / w
                    n_obs += 1
                person_se[j] = round(1.0 / math.sqrt(info), 6) if info > 1e-12 else None
                if info > 1e-12 and n_obs:
                    person_infit[j] = round(sq_resid / info, 4)
                    person_outfit[j] = round(std_sq / n_obs, 4)

            def separation_reliability(
                estimates: Sequence[Optional[float]],
                standard_errors: Sequence[Optional[float]],
                active: Sequence[int],
            ) -> Optional[float]:
                vals = [float(estimates[k]) for k in active if estimates[k] is not None]
                ses = [float(standard_errors[k]) for k in active if standard_errors[k] is not None]
                if len(vals) < 2 or not ses:
                    return None
                mean_v = sum(vals) / len(vals)
                var_obs = sum((v - mean_v) ** 2 for v in vals) / (len(vals) - 1)
                err_var = sum(se * se for se in ses) / len(ses)
                true_var = max(0.0, var_obs - err_var)
                if true_var <= 0:
                    return 0.0
                return round(true_var / (true_var + err_var), 4)

            return {
                "model": "Rasch 1PL (P = sigmoid(theta - b))",
                "item_names": list(item_names),
                "person_names": list(person_names),
                "item_difficulties": item_out,
                "item_standard_errors": item_se,
                "person_abilities": person_out,
                "person_standard_errors": person_se,
                "item_infit": item_infit,
                "item_outfit": item_outfit,
                "person_infit": person_infit,
                "person_outfit": person_outfit,
                "item_separation_reliability": separation_reliability(item_out, item_se, active_items),
                "person_separation_reliability": separation_reliability(
                    person_out, person_se, active_persons
                ),
                "active_items": list(active_items),
                "active_persons": list(active_persons),
                "dropped_items": [item_names[i] for i in range(n_items) if i not in active_items],
                "dropped_persons": [
                    person_names[j] for j in range(n_persons) if j not in active_persons
                ],
                "iterations": iterations,
                "converged": converged,
            }
    raise ValueError("Rasch 拟合未能稳定，请检查作答矩阵")


def mantel_haenszel_dif(
    responses: Sequence[Sequence[Optional[int]]],
    groups: Sequence[int],
) -> Dict[str, Any]:
    """Mantel–Haenszel DIF（二分题，两组：0=参照组，1=焦点组）。

    对每个题项，以「除该题外的总分」分层，计算参照组相对焦点组的胜算比 alpha_MH：
        alpha = sum(a*d/N) / sum(b*c/N)
        delta_MH = -2.35 * ln(alpha)
    解释：alpha > 1 / delta < 0 表示参照组在该题上占优（该题对焦点组更难）。
    ETS 分类按 |delta|：<1.0 为 A（可忽略），1.0–1.5 为 B（中等），>=1.5 为 C（显著）。
    零单元格在每个分层内对四格各加 0.5 校正。仅为筛查工具，不替代专家评审。
    """
    n_persons = len(responses)
    if n_persons == 0 or len(groups) != n_persons:
        raise ValueError("responses 与 groups 长度必须一致且非空")
    n_items = len(responses[0])
    if n_items == 0 or any(len(row) != n_items for row in responses):
        raise ValueError("作答矩阵必须是非空矩形")
    if any(int(g) not in (0, 1) for g in groups):
        raise ValueError("groups 只能取 0 或 1")

    results = []
    for item in range(n_items):
        # 分层：除本题外的有效总分
        strata: Dict[int, List[int]] = {}
        for j in range(n_persons):
            v = responses[j][item]
            if v is None or int(v) not in (0, 1):
                continue
            others = [
                int(responses[j][k])
                for k in range(n_items)
                if k != item and responses[j][k] is not None and int(responses[j][k]) in (0, 1)
            ]
            total = sum(others)
            counts = strata.setdefault(total, [0, 0, 0, 0])  # a,b,c,d
            g = int(groups[j])
            if g == 0:
                counts[0 if int(v) == 1 else 1] += 1
            else:
                counts[2 if int(v) == 1 else 3] += 1

        num = 0.0
        den = 0.0
        valid_strata = 0
        for counts in strata.values():
            a, b, c, d = (float(x) for x in counts)
            if (a + b) == 0 or (c + d) == 0:
                continue
            if a * d == 0 or b * c == 0:
                a += 0.5
                b += 0.5
                c += 0.5
                d += 0.5
            n = a + b + c + d
            num += a * d / n
            den += b * c / n
            valid_strata += 1
        if valid_strata == 0 or den <= 0 or num <= 0:
            alpha = None
            delta = None
            classification = "NA"
        else:
            alpha = num / den
            delta = -2.35 * math.log(alpha)
            ad = abs(delta)
            classification = "A" if ad < 1.0 else ("B" if ad < 1.5 else "C")
        results.append(
            {
                "item_index": item,
                "odds_ratio_reference_vs_focal": None if alpha is None else round(alpha, 4),
                "delta_mh": None if delta is None else round(delta, 4),
                "ets_class": classification,
                "strata_used": valid_strata,
            }
        )
    return {
        "method": "Mantel-Haenszel DIF (binary, reference=0 vs focal=1)",
        "sign_note": "alpha>1 / delta<0 表示参照组占优，即该题对焦点组更难",
        "n_persons": n_persons,
        "n_items": n_items,
        "items": results,
    }