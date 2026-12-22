"""维度 M：形态负荷（Morphological Load）。

基于一份原创整理的常见英语词缀清单，对单词做保守的“透明可分解”估计：
先剥离最多一个屈折词尾（-ing/-ed/-es/-s），再最多迭代 2 轮剥离派生词缀；
每次剥离都要求剩余词干满足**音位合法性**（必须含元音、且词首辅音丛是英语中
可能的音节首），并把高频词汇化/不透明词列入保守的例外表，降低误切分。

该方法衡量的是“形态透明度/可分解度”的启发式代理，不等同于严格的词源切分。
基于规则估计的形态维度可靠性有限，聚合时会按 `RELIABILITY` 折减权重。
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

# 对短前缀要求更长的词干，降低误切分（如 uncle / under 不切分）
SHORT_PREFIX_STEM_MIN = {"un": 4, "re": 4, "de": 4, "ex": 4, "co": 4, "up": 4, "bi": 4}
DEFAULT_PREFIX_STEM_MIN = 3

# 派生后缀（按长度降序）
SUFFIXES: Tuple[str, ...] = tuple(
    sorted(
        [
            "ability", "ibility", "ation", "ition", "ative", "ical",
            "isation", "ization", "ement", "ment", "ness", "ship",
            "hood", "ance", "ence", "able", "ible", "tion", "sion",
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
MAX_DERIV_ROUNDS = 2

W_MORPHEME = 0.28
W_DEPTH = 0.12

# 常见的“词尾长得像词缀、共时层面不可分解”的高频词（原创保守例外表）
MORPH_OPAQUE = frozenset(
    """
    water happy monkey family sister brother doctor flower river holiday weather
    library hospital restaurant dictionary exercise festival journey science subject
    question answer together remember different wonderful interesting beautiful
    develop establish theory strategy
    """.split()
)

VOWEL_LETTERS = "aeiouy"
# 英语中可能出现在词首的双辅音 / 三辅音（音位合法性校验）
VALID_ONSET2 = frozenset(
    "bl br ch cl cr dr dw fl fr gl gr ph pl pr qu sc sh sk sl sm sn sp st sw th tr tw wh wr kn ps"
    .split()
)
VALID_ONSET3 = frozenset("scr spl spr str shr squ thr sch chr".split())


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
    opaque: bool = False
    components: Dict[str, float] = field(default_factory=dict)


def plausible_stem(stem: str, min_len: int = MIN_STEM) -> bool:
    """判断剥离词缀后的残余词干是否像一个合法的英语词干。

    条件：长度 ≥ min_len、含元音字母、词首辅音丛是英语允许的音节首。
    例：concept 去掉 co- 得 ncept（词首 nc 不合法）→ 拒绝切分。
    """
    if len(stem) < min_len:
        return False
    if not any(ch in VOWEL_LETTERS for ch in stem):
        return False
    if stem[0] in VOWEL_LETTERS:
        return True
    m = re.match(r"[^aeiouy]+", stem)
    if not m:
        return True
    cluster = m.group(0)
    if len(cluster) == 1:
        return True
    if len(cluster) == 2:
        return cluster in VALID_ONSET2
    return cluster[:3] in VALID_ONSET3 and cluster[:2] in VALID_ONSET2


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
        # 先尝试后缀（如 relationship → relation），再尝试前缀
        for suf in SUFFIXES:
            if cur.endswith(suf) and len(cur) - len(suf) >= MIN_STEM:
                cand = cur[: -len(suf)]
                if plausible_stem(cand):
                    cur = cand
                    affixes.append(f"-{suf}")
                    depth += 1
                    changed = True
                    break
        if changed:
            continue
        for pre in PREFIXES:
            need = SHORT_PREFIX_STEM_MIN.get(pre, DEFAULT_PREFIX_STEM_MIN)
            if cur.startswith(pre) and len(cur) - len(pre) >= need:
                cand = cur[len(pre):]
                if plausible_stem(cand):
                    cur = cand
                    affixes.append(f"{pre}-")
                    depth += 1
                    changed = True
                    break
        if not changed:
            break
    return cur, depth


def score_morphology(word: str) -> MorphologyResult:
    """计算形态负荷子分数。

    记 a 为剥离出的词缀总数（含屈折词尾），D 为派生词缀数：
        M = clip(0.28 * a + 0.12 * max(0, D - 1), 0, 1)
    命中 MORPH_OPAQUE 例外表时视为不可分解词干，M = 0。
    """
    letters = re.sub(r"[^a-z]", "", word.lower())
    if not letters:
        raise ValueError(f"无法从 {word!r} 中提取英文字母")

    if letters in MORPH_OPAQUE:
        return MorphologyResult(
            score=0.0,
            morphemes=1,
            deriv_depth=0,
            affixes=[],
            stem=letters,
            estimated=True,
            opaque=True,
            components={"morpheme_count": 1.0, "deriv_depth": 0.0},
        )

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
        opaque=False,
        components={
            "morpheme_count": float(morphemes),
            "deriv_depth": float(depth),
        },
    )