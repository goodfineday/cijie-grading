"""维度 M：形态负荷（Morphological Load）。

基于一份原创整理的常见英语词缀清单，对单词做保守的“透明可分解”估计：
先剥离最多一个屈折词尾（-ing/-ed/-es/-s），再最多迭代 3 轮剥离派生词缀。
该方法衡量的是“形态透明度/可分解度”的启发式代理，不等同于严格的词源切分。
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

DIMENSION = "M"

# 派生前缀（按长度降序，优先匹配更长的前缀）
PREFIXES: Tuple[str, ...] = tuple(
    sorted(
        [
            "under", "inter", "intra", "trans", "super", "anti", "auto", "over",
            "semi", "multi", "micro", "macro", "fore", "post", "pre", "sub",
            "mis", "dis", "non", "out", "bio", "geo", "tele", "hydro", "psych",
            "mono", "poly", "mid", "en", "em", "un", "re", "in", "im", "ir",
            "il", "de", "ex", "co", "up", "tri", "bi",
        ],
        key=len,
        reverse=True,
    )
)

# 对短前缀要求更长的词干，降低误切分（如 under / uncle / desk 不切分）
SHORT_PREFIX_STEM_MIN = {"un": 4, "re": 4, "de": 4, "ex": 4, "co": 4, "up": 4, "bi": 4}
DEFAULT_PREFIX_STEM_MIN = 3

# 派生后缀（按长度降序）
SUFFIXES: Tuple[str, ...] = tuple(
    sorted(
        [
            "ability", "ibility", "ation", "ition", "ative", "ical",
            "isation", "ization", "isation", "ement", "ment", "ness", "ship",
            "hood", "ance", "ence", "able", "ible", "tion", "sion", "ical",
            "ist", "ism", "ity", "ive", "ful", "less", "ous", "ious", "eous",
            "ize", "ise", "ify", "ate", "ary", "ory", "ial", "al", "ic", "ty",
            "ly", "er", "or", "ant", "ent", "dom", "ward", "wards", "wise",
            "ish", "y",
        ],
        key=len,
        reverse=True,
    )
)

INFLECTION_SUFFIXES = ("ing", "ed", "es", "s")
MIN_STEM = 3
MAX_DERIV_ROUNDS = 3

W_MORPHEME = 0.28
W_DEPTH = 0.12


def clip01(x: float) -> float:
    return max(0.0, min(1.0, x))


@dataclass
class MorphologyResult:
    dimension: str = DIMENSION
    score: float = 0.0
    morphemes: int = 1
    deriv_depth: int = 0
    affixes: List[str] = field(default_factory=list)
    stem: str = ""
    estimated: bool = True
    components: Dict[str, float] = field(default_factory=dict)


def _strip_inflection(word: str) -> Tuple[str, Optional[str]]:
    for suf in INFLECTION_SUFFIXES:
        if not word.endswith(suf):
            continue
        stem = word[: -len(suf)]
        if len(stem) < MIN_STEM:
            continue
        if suf == "s" and word.endswith(("ss", "us", "is")):
            continue
        if suf == "es" and len(stem) < 3:
            continue
        return stem, suf
    return word, None


def _strip_affixes(stem: str, affixes: List[str]) -> Tuple[str, int]:
    cur = stem
    depth = 0
    for _ in range(MAX_DERIV_ROUNDS):
        changed = False
        # 优先剥离更长的前缀（PREFIXES 已按长度降序）
        for pre in PREFIXES:
            need = SHORT_PREFIX_STEM_MIN.get(pre, DEFAULT_PREFIX_STEM_MIN)
            if cur.startswith(pre) and len(cur) - len(pre) >= need:
                cur = cur[len(pre):]
                affixes.append(f"{pre}-")
                depth += 1
                changed = True
                break
        if changed:
            continue
        for suf in SUFFIXES:
            if cur.endswith(suf) and len(cur) - len(suf) >= MIN_STEM:
                cur = cur[: -len(suf)]
                affixes.append(f"-{suf}")
                depth += 1
                changed = True
                break
        if not changed:
            break
    return cur, depth


def score_morphology(word: str) -> MorphologyResult:
    """计算形态负荷子分数。

    记 M_count 为词素个数（1 + 屈折词尾数 + 派生词缀数），D 为派生词缀数：
        M = clip(0.28 * (M_count - 1) + 0.12 * max(0, D - 1), 0, 1)
    """
    letters = re.sub(r"[^a-z]", "", word.lower())
    if not letters:
        raise ValueError(f"无法从 {word!r} 中提取英文字母")

    stem, infl = _strip_inflection(letters)
    affixes: List[str] = []
    if infl:
        affixes.append(f"-{infl}(infl)")
    remainder, depth = _strip_affixes(stem, affixes)
    morphemes = 1 + len(affixes)
    score = clip01(W_MORPHEME * (morphemes - 1) + W_DEPTH * max(0, depth - 1))

    return MorphologyResult(
        score=round(score, 6),
        morphemes=morphemes,
        deriv_depth=depth,
        affixes=affixes,
        stem=remainder,
        estimated=True,
        components={
            "morpheme_count": float(morphemes),
            "deriv_depth": float(depth),
        },
    )