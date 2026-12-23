"""CGF-1.5 影子评分（实验性，不替换冻结的 CGF-1.4）。

设计依据（v1.22 诊断）：
- P 与 O 的秩相关 0.849，VIF 分别为 4.48 / 4.42，且去掉 P/O 后锚点准确率仅降 0.02；
- M 的消融增量为 0.000，VIF 1.74，属于低增量维度；
- C、X、F 是主要有效维度。

影子模型做三件事：
1) 把 P/O 合并为一个「形音提取」维度 PO（两者可得时取均值与平均可靠性）；
2) M 不再进入总分，只作为教学提示保留在 CGF-1.4 输出中；
3) 权重重排为 F .30 / PO .18 / C .15 / X .37，并保留原来的可靠性加权、
   0.25 瓶颈收缩与 0–100 标度。

注意：这是**影子模型**，只用于研究与迁移评估，不改变 CGF-1.4 的历史分数，
也不进入 v1.23 的正式 API 默认输出。上线前仍需外部效标与真实样本复核。
"""

from __future__ import annotations

from typing import Any, Dict, Mapping, Optional

SHADOW_VERSION = "CGF-1.5-shadow"
SHADOW_WEIGHTS: Dict[str, float] = {"F": 0.30, "PO": 0.18, "C": 0.15, "X": 0.37}
SHADOW_LAMBDA = 0.25


def _clip01(x: float) -> float:
    return max(0.0, min(1.0, float(x)))


def _shrunk(score: float, reliability: float) -> float:
    q = _clip01(reliability)
    return 0.5 + q * (float(score) - 0.5)


def _dim(dimensions: Mapping[str, Any], key: str) -> Optional[Dict[str, float]]:
    item = dimensions.get(key)
    if not item or not item.get("available") or item.get("score") is None:
        return None
    return {
        "score": float(item["score"]),
        "reliability": float(item.get("reliability", 1.0)),
    }


def compute_cgf15_from_dimensions(dimensions: Mapping[str, Any]) -> Dict[str, Any]:
    """由 CGF-1.4 的 dimensions 计算 CGF-1.5 影子分。

    返回 cji_v15（0–100）、可用维度、有效权重与瓶颈信息。
    若可用维度不足 2 个，抛出 ValueError，与 CGF-1.4 保持一致。
    """
    f = _dim(dimensions, "F")
    p = _dim(dimensions, "P")
    o = _dim(dimensions, "O")
    c = _dim(dimensions, "C")
    x = _dim(dimensions, "X")

    po: Optional[Dict[str, float]] = None
    if p is not None and o is not None:
        po = {
            "score": (p["score"] + o["score"]) / 2.0,
            "reliability": (p["reliability"] + o["reliability"]) / 2.0,
        }
    elif p is not None:
        po = p
    elif o is not None:
        po = o

    dims: Dict[str, Dict[str, float]] = {}
    for key, value in (("F", f), ("PO", po), ("C", c), ("X", x)):
        if value is not None:
            dims[key] = value

    if len(dims) < 2:
        raise ValueError("CGF-1.5 影子分需要至少 2 个可用维度")

    available_weight = 0.0
    weighted_sum = 0.0
    shrunk: Dict[str, float] = {}
    for key, value in dims.items():
        eff_w = SHADOW_WEIGHTS[key] * _clip01(value["reliability"])
        available_weight += eff_w
        weighted_sum += eff_w * value["score"]
        shrunk[key] = _shrunk(value["score"], value["reliability"])
    if available_weight <= 0:
        raise ValueError("CGF-1.5 影子分有效权重之和为 0")

    mean_score = weighted_sum / available_weight
    bottleneck = max(shrunk, key=lambda k: shrunk[k])
    composite = (1.0 - SHADOW_LAMBDA) * mean_score + SHADOW_LAMBDA * shrunk[bottleneck]
    return {
        "version": SHADOW_VERSION,
        "cji_v15": round(100.0 * composite, 1),
        "available_dimensions": sorted(dims),
        "effective_weight_sum": round(available_weight, 6),
        "mean_score": round(mean_score, 6),
        "bottleneck_dimension": bottleneck,
        "bottleneck_score": round(shrunk[bottleneck], 6),
        "weights": dict(SHADOW_WEIGHTS),
        "lambda": SHADOW_LAMBDA,
        "note": "实验性影子模型；不替换 CGF-1.4，不用于正式对外分数。",
    }


def cgf15_from_result(result: Mapping[str, Any]) -> Dict[str, Any]:
    """从 analyze() 的返回结果计算影子分。"""
    return compute_cgf15_from_dimensions(result["dimensions"])


def legacy_linear_map(cji14: float, intercept: float, slope: float) -> float:
    """把 CGF-1.4 的 CJI 线性映射到 CGF-1.5 标度（保留 1 位小数）。"""
    return round(intercept + slope * float(cji14), 1)