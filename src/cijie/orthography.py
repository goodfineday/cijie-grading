"""维度 O：正字法负荷（Orthographic Load）。

只依赖单词拼写本身，给出 0~1 的子分数（越大越难）。
所有规则均为本项目的原创启发式设计，不依赖任何词典或词表。
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List

DIMENSION = "O"

# 英语中相对低频的字母（j/q/x/z 在基础词汇中占比很低）
RARE_LETTERS = frozenset("jqxz")
RARE_LETTER_WEIGHT = 0.05
RARE_LETTER_CAP = 0.15

DOUBLE_LETTER_RE = re.compile(r"([a-z])\1")
DOUBLE_LETTER_WEIGHT = 0.04

SILENT_PATTERN_WEIGHT = 0.06
SILENT_PATTERN_CAP = 2

PUNCTUATION_WEIGHT = 0.10


def clip01(x: float) -> float:
    return max(0.0, min(1.0, x))


def letters_only(word: str) -> str:
    return re.sub(r"[^a-z]", "", word.lower())


def _silent_patterns(letters: str) -> List[str]:
    """识别常见的“拼写不发音/不规则字素”模式（启发式）。"""
    hits: List[str] = []
    if letters.startswith(("kn", "wr", "ps", "pn", "mn")):
        hits.append("silent-initial")
    if letters.endswith(("mb", "mn", "bt", "gn")):
        hits.append("silent-final")
    if "gh" in letters:
        hits.append("gh")
    if "ough" in letters:
        hits.append("ough")
    if "eigh" in letters:
        hits.append("eigh")
    # 去重并保持稳定顺序
    seen = []
    for h in hits:
        if h not in seen:
            seen.append(h)
    return seen


@dataclass
class OrthographyResult:
    dimension: str = DIMENSION
    score: float = 0.0
    letters: str = ""
    length: int = 0
    rare_letters: List[str] = field(default_factory=list)
    double_letters: List[str] = field(default_factory=list)
    silent_patterns: List[str] = field(default_factory=list)
    has_punctuation: bool = False
    components: Dict[str, float] = field(default_factory=dict)
    estimated: bool = False


def score_orthography(word: str) -> OrthographyResult:
    """计算正字法负荷子分数。

    公式：
        O = clip( o_len + o_rare + o_double + o_silent + o_punct , 0, 1 )
        o_len    = clip((L - 2) / 10, 0, 1)          # L 为字母数
        o_rare   = min(0.15, 0.05 * #不重复的 {j,q,x,z})
        o_double = 0.04  若有叠字母（如 tt）
        o_silent = 0.06 * min(2, 命中的不发音/不规则拼写模式数)
        o_punct  = 0.10  若含连字符、撇号或空格
    """
    raw = word.strip().lower()
    letters = letters_only(raw)
    if not letters:
        raise ValueError(f"无法从 {word!r} 中提取英文字母")

    length = len(letters)
    o_len = clip01((length - 2) / 10.0)

    rare = sorted({ch for ch in letters if ch in RARE_LETTERS})
    o_rare = min(RARE_LETTER_CAP, RARE_LETTER_WEIGHT * len(rare))

    doubles = sorted({m.group(0) for m in DOUBLE_LETTER_RE.finditer(letters)})
    o_double = DOUBLE_LETTER_WEIGHT if doubles else 0.0

    silent = _silent_patterns(letters)
    o_silent = SILENT_PATTERN_WEIGHT * min(SILENT_PATTERN_CAP, len(silent))

    # 连字符、撇号或空格（如 T-shirt、don't、ice cream）视为额外的正字法负荷
    has_punct = any(ch in raw for ch in ("-", "'", " "))
    o_punct = PUNCTUATION_WEIGHT if has_punct else 0.0

    score = clip01(o_len + o_rare + o_double + o_silent + o_punct)

    return OrthographyResult(
        score=round(score, 6),
        letters=letters,
        length=length,
        rare_letters=rare,
        double_letters=doubles,
        silent_patterns=silent,
        has_punctuation=has_punct,
        components={
            "length": round(o_len, 6),
            "rare_letters": round(o_rare, 6),
            "double_letters": round(o_double, 6),
            "silent_patterns": round(o_silent, 6),
            "punctuation": round(o_punct, 6),
        },
        estimated=False,
    )