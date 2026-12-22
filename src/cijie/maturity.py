"""内容敏感性标记（原创轻量词表，用于学段排序与资料过滤）。

不是审查或价值判断，只是产品安全默认：把暴力、成瘾、成人、严重疾病等
高风险词优先排到较高学段，避免低龄默认词表出现不适内容。词库仍保留这些
词，教师/家长可在自有产品中按需覆盖。
"""

from __future__ import annotations

from typing import FrozenSet

HIGH_SENSITIVITY_WORDS: FrozenSet[str] = frozenset(
    """
    abuse alcohol assault bomb breast cancer cocaine crime criminal dead death die died
    drug drugs drunk gang god hell heroin kill killed killer killing knife murder naked
    poison porn prison rape rifle sex sexual shoot shooting shot slave suicide
    terrorist violence weapon wine
    """.split()
)

MEDIUM_SENSITIVITY_WORDS: FrozenSet[str] = frozenset(
    """
    blood bloody fear fight gun hate illegal injure injury insane mad murder pistol
    riot shoot thief threat torture war wound
    """.split()
)


def sensitivity_flag(word: str) -> str:
    w = (word or "").strip().lower()
    if w in HIGH_SENSITIVITY_WORDS:
        return "high"
    if w in MEDIUM_SENSITIVITY_WORDS:
        return "medium"
    return "none"