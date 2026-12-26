"""v1.68 心理测量压力测试扩展：题项/测验信息、边际信度、题项与人拟合、校准准入护栏。

定位：在 v1.67 的 2PL MML-EM、信度与 MH-DIF 基础上，补充模拟数据压力测试所需的
诊断指标，并明确“模拟数据不得直接用于正式阈值校准”的治理护栏。
所有模拟结果必须标注 synthetic=true / human_data=false / real_evidence=false。
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from .psychometrics_v167 import _norm_ppf, _sigmoid, fit_2pl_mml


def item_information(theta: float, discrimination: float, difficulty: float) -> float:
    p = _sigmoid(discrimination * (theta - difficulty))
    return discrimination * discrimination * p * (1.0 - p)


def test_information(a_values: Sequence[float], b_values: Sequence[float], thetas: Sequence[float]) -> List[Dict[str, float]]:
    out: List[Dict[str, float]] = []
    for th in thetas:
        info = sum(item_information(th, a, b) for a, b in zip(a_values, b_values))
        out.append({"theta": round(th, 4), "information": round(info, 4), "se": round(1.0 / math.sqrt(info), 4) if info > 0 else None})
    return out


def marginal_reliability(a_values: Sequence[float], b_values: Sequence[float], n_quad: int = 21) -> Optional[Dict[str, float]]:
    """基于正态先验求积的边际信度近似：1 - E[ posterior variance ] / Var(theta)=1。"""
    if not a_values or len(a_values) != len(b_values) or n_quad < 5:
        return None
    nodes = [_norm_ppf((q + 0.5) / n_quad) for q in range(n_quad)]
    prior = [math.exp(-0.5 * z * z) for z in nodes]
    s = sum(prior)
    prior = [p / s for p in prior]
    expected_post_var = 0.0
    for i, z in enumerate(nodes):
        info = sum(item_information(z, a, b) for a, b in zip(a_values, b_values))
        if info <= 1e-9:
            post_var = 1.0
        else:
            post_var = 1.0 / (1.0 + info)
        expected_post_var += prior[i] * post_var
    rel = 1.0 - expected_post_var
    return {"marginal_reliability": round(rel, 4), "expected_posterior_var": round(expected_post_var, 4)}


def _fit_stats(pairs: List[Tuple[int, float]], a: float, b: float) -> Dict[str, float]:
    sum_z2 = 0.0
    sum_w = 0.0
    sum_wz2 = 0.0
    n = len(pairs)
    for y, th in pairs:
        p = _sigmoid(a * (th - b))
        v = max(p * (1.0 - p), 1e-9)
        z2 = (y - p) ** 2 / v
        sum_z2 += z2
        sum_w += v
        sum_wz2 += v * z2
    return {
        "outfit_mnsq": round(sum_z2 / n, 4) if n else 0.0,
        "infit_mnsq": round(sum_wz2 / sum_w, 4) if sum_w > 0 else 0.0,
    }


def item_fit_stats(
    responses: Sequence[Sequence[Optional[int]]],
    abilities: Sequence[float],
    a_values: Sequence[float],
    b_values: Sequence[float],
    *,
    item_names: Optional[Sequence[str]] = None,
) -> List[Dict[str, Any]]:
    if not responses:
        return []
    n_items = len(responses[0])
    if item_names is None:
        item_names = [f"item{i}" for i in range(n_items)]
    out: List[Dict[str, Any]] = []
    for i in range(n_items):
        pairs = [(int(r[i]), float(abilities[j])) for j, r in enumerate(responses) if r[i] is not None]
        st = _fit_stats(pairs, a_values[i], b_values[i])
        out.append({"item_id": item_names[i], "n_obs": len(pairs), **st})
    return out


def person_fit_stats(
    responses: Sequence[Sequence[Optional[int]]],
    abilities: Sequence[float],
    a_values: Sequence[float],
    b_values: Sequence[float],
    *,
    person_names: Optional[Sequence[str]] = None,
) -> List[Dict[str, Any]]:
    n = len(responses)
    if person_names is None:
        person_names = [f"person{j}" for j in range(n)]
    out: List[Dict[str, Any]] = []
    for j, row in enumerate(responses):
        pairs2: List[Tuple[int, float]] = []
        for i, y in enumerate(row):
            if y is None:
                continue
            p = _sigmoid(a_values[i] * (float(abilities[j]) - b_values[i]))
            pairs2.append((int(y), p))
        if not pairs2:
            out.append({"person_id": person_names[j], "n_obs": 0, "outfit_mnsq": 0.0, "infit_mnsq": 0.0})
            continue
        sum_z2 = 0.0
        sw = swz2 = 0.0
        for y, p in pairs2:
            v = max(p * (1.0 - p), 1e-9)
            z2 = (y - p) ** 2 / v
            sum_z2 += z2
            sw += v
            swz2 += v * z2
        out.append({
            "person_id": person_names[j],
            "n_obs": len(pairs2),
            "outfit_mnsq": round(sum_z2 / len(pairs2), 4),
            "infit_mnsq": round(swz2 / sw, 4) if sw > 0 else 0.0,
        })
    return out


def fit_2pl_with_diagnostics(
    responses: Sequence[Sequence[Optional[int]]],
    *,
    item_names: Optional[Sequence[str]] = None,
    person_names: Optional[Sequence[str]] = None,
    n_quad: int = 9,
    max_iter: int = 30,
) -> Dict[str, Any]:
    """运行 2PL MML-EM 并附加题项/人拟合与测验信息。"""
    fit = fit_2pl_mml(responses, item_names=item_names, person_names=person_names, n_quad=n_quad, max_iter=max_iter)
    items = fit["item_parameters"]
    a_values = [float(x["discrimination"]) for x in items]
    b_values = [float(x["difficulty"]) for x in items]
    person_rows = fit["person_abilities"]
    abilities = [float(x["theta_eap"]) for x in person_rows]
    pnames = person_names if person_names is not None else [x["person_id"] for x in person_rows]
    names = [x["item_id"] for x in items]
    item_fit = item_fit_stats(responses, abilities, a_values, b_values, item_names=names)
    person_fit = person_fit_stats(responses, abilities, a_values, b_values, person_names=pnames)
    tif = test_information(a_values, b_values, [-2.0, -1.0, 0.0, 1.0, 2.0])
    rel = marginal_reliability(a_values, b_values)
    return {
        **fit,
        "item_fit": item_fit,
        "person_fit": person_fit,
        "test_information": tif,
        "marginal_reliability": rel,
        "mean_outfit": round(sum(x["outfit_mnsq"] for x in item_fit) / len(item_fit), 4) if item_fit else None,
        "mean_infit": round(sum(x["infit_mnsq"] for x in item_fit) / len(item_fit), 4) if item_fit else None,
    }


def calibration_gate(
    *,
    data_origin: str,
    n_participants: int,
    n_items: int,
    ethics_approved: bool,
    guardian_consent: bool,
    human_review: bool,
    pre_registered: bool,
) -> Dict[str, Any]:
    """正式阈值/权重校准准入护栏；任何模拟数据一律不得通过。"""
    reasons: List[str] = []
    if str(data_origin).lower() not in ("real", "human", "field"):
        reasons.append("data_origin_not_real")
    if n_participants < 300:
        reasons.append("n_participants_lt_300")
    if n_items < 40:
        reasons.append("n_items_lt_40")
    if not ethics_approved:
        reasons.append("ethics_not_approved")
    if not guardian_consent:
        reasons.append("guardian_consent_missing")
    if not human_review:
        reasons.append("human_review_missing")
    if not pre_registered:
        reasons.append("analysis_not_pre_registered")
    return {
        "eligible": not reasons,
        "reasons": reasons,
        "requirements": {
            "data_origin": "real/human/field",
            "min_participants": 300,
            "min_items": 40,
            "ethics_approved": True,
            "guardian_consent": True,
            "human_review": True,
            "pre_registered": True,
        },
        "note": "该护栏仅用于防止模拟数据或未授权数据被误用于正式阈值/权重校准；不替代伦理审查与法律意见。",
    }