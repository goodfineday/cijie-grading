"""内容敏感性标记（原创轻量词表，v1.18 扩展版）。

不是审查或价值判断，只是面向低龄学习产品的安全默认：把酒精、烟草、
暴力、武器、成人、赌博、严重疾病等高风险词排除出低龄默认词表，并作为
``content_flag`` 独立维度保留；教师/家长可在自有产品中按需覆盖。

v1.18 变化：
- 扩充 high/medium 词表，补入 beer、cigarette、attack、battle、pregnancy、
  gamble 等此前漏标语；
- 增加**屈折/派生匹配**：attacks / battles / cigarettes / smoking / killers /
  deaths / guns / wars / drugs 等会自动回落到词根；
- 不做“宗教/政治/身份”价值判断；身份与成长类词只标 medium 以避开低龄，
  不进入 high。
"""

from __future__ import annotations

from typing import FrozenSet, Set

HIGH_SENSITIVITY_WORDS: FrozenSet[str] = frozenset(
    """
    abuse alcohol assault beer bomb breast cancer champagne cocaine cigarette condom
    dead death die died drug drugs drunk genocide god hell heroin holocaust
    intercourse kill killed killer killing massacre murder naked opium overdose
    porn pornography prison prostitute rape rifle sex sexual shoot shooting shot
    slave slavery smoking suicide terrorist tobacco violence weapon wine brothel
    """.split()
)

MEDIUM_SENSITIVITY_WORDS: FrozenSet[str] = frozenset(
    """
    addict addiction attack battle blood bloody cannonade casino chloroform crime
    criminal crucifixion cutthroat fear fight gamble gambling gang gay guillotine
    gun hate illegal injure injury insane knife lesbian mad molest murder pistol
    poison pregnant pregnancy riot shoot shot smoke thief threat torture war wound
    blunderbuss concubine nightshade
    """.split()
)

# 额外的屈折/派生对照（规则词干无法可靠处理的少数词）
_EXTRA_FORMS = {
    "knives": "knife",
    "wives": "wife",
    "lives": "life",
    "leaves": "leaf",
    "wolves": "wolf",
    "shelves": "shelf",
    "thieves": "thief",
    "loaves": "loaf",
    "scarves": "scarf",
    "children": "child",
    "men": "man",
    "women": "woman",
    "feet": "foot",
    "teeth": "tooth",
    "mice": "mouse",
    "geese": "goose",
}

_VOWELS = set("aeiou")


def _candidate_stems(word: str) -> Set[str]:
    """生成少量可解释的词干候选，不调用外部词形还原器。"""
    w = (word or "").strip().lower()
    out: Set[str] = {w}
    if not w:
        return out
    if w in _EXTRA_FORMS:
        out.add(_EXTRA_FORMS[w])
    if w.endswith("ies") and len(w) > 3:
        out.add(w[:-3] + "y")
    if w.endswith("ves") and len(w) > 3:
        out.add(w[:-3] + "f")
        out.add(w[:-3] + "fe")
    if w.endswith("es") and len(w) > 2:
        out.add(w[:-2])
        out.add(w[:-1])
    if w.endswith("s") and len(w) > 1:
        out.add(w[:-1])
    for suffix in ("ing", "ed", "er", "ers", "est", "ly"):
        if w.endswith(suffix) and len(w) > len(suffix) + 2:
            base = w[: -len(suffix)]
            out.add(base)
            out.add(base + "e")
            if len(base) >= 2 and base[-1] == base[-2] and base[-1] not in _VOWELS:
                out.add(base[:-1])
    return out


def sensitivity_category(word: str) -> str:
    """返回 high / medium / none；保留为可解释接口。"""
    candidates = _candidate_stems(word)
    if candidates & HIGH_SENSITIVITY_WORDS:
        return "high"
    if candidates & MEDIUM_SENSITIVITY_WORDS:
        return "medium"
    return "none"


def sensitivity_flag(word: str) -> str:
    return sensitivity_category(word)