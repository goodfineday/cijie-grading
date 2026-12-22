"""分级词库人工复核队列：按「错了代价高 + 自动证据弱」排序。

这是预标注工作流工具，不是质量评分；分数越高，越应该先由人工核对。
"""

from __future__ import annotations

from typing import Dict, Mapping

from .stages import BOUNDARIES

RISKY_ENDINGS = ("ing", "ed", "ly", "en", "le", "y", "al", "er", "or", "ive", "ish")


def review_priority(row: Mapping[str, str], boundaries=BOUNDARIES) -> Dict[str, object]:
    """返回单行复核优先级（0–10）与原因列表。"""
    score = 0
    reasons: list[str] = []
    word = (row.get("word") or "").strip().lower()
    confidence = (row.get("confidence") or "").strip()
    try:
        zipf = float(row.get("zipf") or 0.0)
    except ValueError:
        zipf = 0.0
    try:
        cji = float(row.get("cji") or 0.0)
    except ValueError:
        cji = 0.0
    try:
        evidence = float(row.get("evidence_ratio") or 0.0)
    except ValueError:
        evidence = 0.0
    pos = (row.get("pos") or "").strip()
    register = (row.get("register") or "").strip()

    if confidence == "低":
        score += 3
        reasons.append("置信度低")
    if zipf >= 5.0:
        score += 2
        reasons.append("高频词误判代价高")
    elif zipf >= 4.3:
        score += 1
        reasons.append("中高频词")
    if not pos:
        score += 2
        reasons.append("词性弃权")
    if not register:
        score += 1
        reasons.append("语域弃权")
    if len(word) <= 4:
        score += 2
        reasons.append("短词歧义多")
    if word.endswith(RISKY_ENDINGS):
        score += 1
        reasons.append(f"易误判词尾 -{next(e for e in RISKY_ENDINGS if word.endswith(e))}")
    if evidence < 0.72:
        score += 1
        reasons.append("证据充分度低")
    try:
        nearest = min(abs(cji - b) for b in boundaries)
    except Exception:
        nearest = 99.0
    if nearest <= 1.5:
        score += 2
        reasons.append("紧贴阶段边界")
    return {
        "review_priority": min(score, 10),
        "reasons": "；".join(reasons) if reasons else "常规",
    }