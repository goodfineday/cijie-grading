"""自动标注（Auto-Labeling）启发式：为「只有单词」的词表提供词性、语域、具象度候选。

设计定位：
- 这是一个**低成本的预标注器**，不是词典，也不冒充人工标注；
- 输出在聚合时按较低可靠性（见 `scoring.RELIABILITY`）折减权重，并保留来源标记；
- 用 `python -m cijie autolabel-eval` 可以在原创锚点上查看它的真实准确率。

规则全部为本项目原创整理：封闭词类小词表（语言事实）+ 词缀/词长/词频启发式。
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, Optional

FUNCTION_WORDS: Dict[str, str] = {}
_FUNC_GROUPS = {
    "art": "a an the",
    "prep": (
        "in on at to for of with by from about into over under between through during "
        "without against among around upon within across behind beyond toward towards "
        "via per besides despite except inside outside along above below off out up down "
        "near since until till"
    ),
    "conj": (
        "and or but so nor yet because although though if unless while whereas when "
        "whenever where whether that than once"
    ),
    "pron": (
        "i you he she it we they me him her us them my your his its our their mine yours "
        "hers ours theirs myself yourself himself herself itself ourselves themselves who "
        "whom whose which what this these those someone somebody something anyone anybody "
        "anything everyone everybody everything nobody nothing none"
    ),
    "det": (
        "some any no every each all both either neither many much more most few little "
        "several enough another other"
    ),
    "aux": "be am is are was were been being have has had having do does did doing",
    "modal": "will would shall should can could may might must ought",
}
for _pos, _words in _FUNC_GROUPS.items():
    for _w in _words.split():
        FUNCTION_WORDS[_w] = _pos

ADJ_LY_EXCEPTIONS = frozenset(
    "friendly lovely lonely costly elderly likely unlikely daily weekly monthly yearly "
    "early only silly ugly holy chilly".split()
)

NOUN_SUFFIXES = (
    "ology", "graphy", "ability", "ibility", "ization", "isation", "ation", "ition",
    "sion", "tion", "ment", "ness", "ity", "ance", "ence", "ship", "hood", "ism",
    "ist", "dom", "ure",
)
ADJ_SUFFIXES = (
    "ically", "ical", "ious", "eous", "ative", "able", "ible", "less", "ful", "ous",
    "ive", "ial", "ic", "al", "ary", "ory", "ish", "ant", "ent",
)
VERB_SUFFIXES = ("ize", "ise", "ify", "ate", "en")

LATIN_SUFFIXES = (
    "ation", "ition", "sion", "tion", "ment", "ness", "ity", "ance", "ence", "ism",
    "ist", "ology", "graphy", "ical", "ious", "eous", "ative", "able", "ible", "ous",
    "ive", "ize", "ise", "ify",
)
LATIN_PREFIXES = (
    "inter", "trans", "super", "anti", "sub", "pre", "post", "mono", "poly", "bio",
    "geo", "tele", "micro", "macro", "hydro", "psych", "auto", "semi", "multi",
    "under", "over", "dis", "mis", "non",
)
ABSTRACT_SUFFIXES = (
    "ation", "ition", "sion", "tion", "ment", "ness", "ity", "ance", "ence", "ism",
    "ist", "ology", "ability", "ibility", "ship", "hood", "dom",
)
ADJ_ABSTRACT_SUFFIXES = ("ous", "ive", "ic", "al", "able", "ible", "less", "ful")

REGISTER_LEVELS = ("everyday", "school", "formal", "academic")


@dataclass(frozen=True)
class AutoAnnotation:
    word: str
    pos: Optional[str]
    register: Optional[str]
    concreteness: Optional[float]
    method: str = "cijie-heuristic-v1"


def guess_pos(word: str) -> Optional[str]:
    """词性启发式：封闭词类小词表 + 后缀规则；无法判断时返回 None（保守）。"""
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return None
    if w in FUNCTION_WORDS:
        return FUNCTION_WORDS[w]
    if w in ADJ_LY_EXCEPTIONS:
        return "adj"
    if w.endswith("ly") and len(w) > 4:
        return "adv"
    if w.endswith("ing") or w.endswith("ed"):
        return "verb"
    for s in VERB_SUFFIXES:
        if w.endswith(s) and len(w) - len(s) >= 4:
            return "verb"
    for s in NOUN_SUFFIXES:
        if w.endswith(s) and len(w) - len(s) >= 3:
            return "noun"
    for s in ADJ_SUFFIXES:
        if w.endswith(s) and len(w) - len(s) >= 3:
            return "adj"
    if w.endswith(("er", "or")) and len(w) > 4:
        return "noun"
    if w.endswith("y") and len(w) > 3:
        return "adj"
    # 无法从形态判断：对短词默认名词，长词返回 None 以保守处理
    return "noun" if len(w) <= 6 else None


def _has_latin_affix(w: str) -> bool:
    return any(w.endswith(s) and len(w) - len(s) >= 3 for s in LATIN_SUFFIXES) or any(
        w.startswith(p) and len(w) - len(p) >= 4 for p in LATIN_PREFIXES
    )


def guess_register(word: str, zipf: Optional[float] = None) -> Optional[str]:
    """语域启发式（低可靠性）：拉丁词缀 + 词长 + 词频（若提供）。"""
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return None
    latinian = _has_latin_affix(w)
    long_word = len(w) >= 9
    if zipf is not None:
        z = float(zipf)
        if latinian and z < 4.2:
            return "academic"
        if latinian or long_word:
            return "formal" if z < 5.0 else "school"
        if z >= 5.3 and len(w) <= 6:
            return "everyday"
        if z >= 4.4:
            return "school"
        return "formal"
    if latinian and long_word:
        return "formal"
    if len(w) <= 6:
        return "everyday"
    return "school"


def guess_concreteness(
    word: str, pos: Optional[str] = None, zipf: Optional[float] = None
) -> Optional[float]:
    """具象度启发式（低可靠性，1–5）：按词类与抽象词缀给出粗略估计。"""
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return None
    pos = pos or guess_pos(w)
    if pos in ("art", "prep", "conj", "pron", "det", "aux", "modal"):
        return 1.5
    for s in ABSTRACT_SUFFIXES:
        if w.endswith(s) and len(w) - len(s) >= 3:
            return 1.5
    if pos == "verb":
        return 2.5
    if pos == "adv":
        return 2.0
    if pos == "adj":
        if w.endswith(ADJ_ABSTRACT_SUFFIXES):
            return 2.0
        return 3.0
    if pos == "noun":
        if zipf is not None and zipf >= 5.0:
            return 4.5
        if len(w) >= 9:
            return 3.0
        return 4.0
    return None


def auto_annotate(word: str, zipf: Optional[float] = None) -> AutoAnnotation:
    """一次性给出词性、语域与具象度的自动候选。"""
    pos = guess_pos(word)
    register = guess_register(word, zipf)
    concreteness = guess_concreteness(word, pos, zipf)
    return AutoAnnotation(
        word=word, pos=pos, register=register, concreteness=concreteness
    )