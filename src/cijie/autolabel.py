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

from .pos_core_g1 import CORE_G1_CONCRETENESS, CORE_G1_POS
from .pos_lexicon import CURATED_POS
from .pos_review_v118 import POS_FIXES
from .pos_review_v120 import POS_FIXES_V120
from .pos_review_v121 import POS_FIXES_V121
from .pos_supplement import EXPLICIT_WORD_POS
from .pos_extra import EXTRA_POS, POS_OVERRIDES
from .pos_g7_curated import G7_POS
from .pos_review_v142 import POS_FIXES_V142
from .register_extra import REGISTER_OVERRIDES
from .semantics_extra import CONCRETENESS_OVERRIDES, CURATED_WORDS, OPACITY_OVERRIDES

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
    "ist", "dom", "ure", "logy", "nomy", "metry", "scopy", "ics", "sis", "ium",
    "age", "cy", "ty", "eer", "ling", "let", "ette", "itude", "ancy", "ency",
    "acy", "nym", "gram", "graph", "meter", "phone", "scope", "pod", "drome",
    "naut", "crat", "craft", "field", "line", "port", "way", "house", "room",
    "ground", "land", "scape", "wood", "berry", "fish", "bird", "worm", "flower",
    "tree", "weed", "stone", "book", "mark", "print", "fall", "ware",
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
    opacity: Optional[float] = None
    curated: frozenset[str] = frozenset()
    method: str = "cijie-heuristic-v3-curated-core"


def guess_pos(word: str) -> Optional[str]:
    """词性启发式：封闭词类小词表 + 后缀规则；无法判断时返回 None（保守）。"""
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return None
    # v1.39：人工式复核覆盖表具有最高优先级，避免被更早的旧词表（如 CURATED_POS）遮蔽
    if w in POS_OVERRIDES:
        return POS_OVERRIDES[w]
    if w in POS_FIXES_V121:
        return POS_FIXES_V121[w]
    if w in POS_FIXES_V120:
        return POS_FIXES_V120[w]
    if w in POS_FIXES:
        return POS_FIXES[w]
    if w in CORE_G1_POS:
        return CORE_G1_POS[w]
    # v1.42：系统性审计修正只在没有既有逐词人工归类时生效，
    # 避免覆盖 loose/narrow/please/rally 等已人工确认的既有词性。
    if w in POS_FIXES_V142:
        return POS_FIXES_V142[w]
    if w in EXPLICIT_WORD_POS:
        return EXPLICIT_WORD_POS[w]
    if w in FUNCTION_WORDS:
        return FUNCTION_WORDS[w]
    if w in CURATED_POS:
        return CURATED_POS[w]
    if w in EXTRA_POS:
        return EXTRA_POS[w]
    if w in G7_POS:
        return G7_POS[w]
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


def guess_register(
    word: str, zipf: Optional[float] = None, conservative: bool = True
) -> Optional[str]:
    """语域启发式（低可靠性）：拉丁词缀 + 词长 + 词频（若提供）。

    v1.3 起默认启用**保守弃权**：只有在启发式信号明确时才返回语域，
    否则返回 None（交给上层按缺失证据处理）。v1.2 审计显示旧规则覆盖率
    100% 但准确率仅约 40%，大量 school 预测实际是 everyday，把噪声通过
    X 维度（权重 0.31）放大；保守规则在开发锚点上的覆盖率约 70%、准确率
    约 69%，质量优先于覆盖率。需要旧行为时可显式传 conservative=False。
    """
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return None
    if w in REGISTER_OVERRIDES:
        return REGISTER_OVERRIDES[w]
    latinian = _has_latin_affix(w)
    long_word = len(w) >= 9
    if conservative:
        if zipf is None:
            return None
        z = float(zipf)
        # 高频/中高频短词：接近 everyday（锚点上高置信）
        if not latinian and len(w) <= 7 and z >= 4.2:
            return "everyday"
        # 很长且低频：academic 信号较强
        if z < 4.2 and len(w) >= 9:
            return "academic"
        # 非拉丁中长、中频：school 信号相对可靠
        if not latinian and 7 <= len(w) <= 8 and 4.2 <= z < 5.3:
            return "school"
        # 拉丁词缀长词但中频：不足以区分 school/formal，弃权
        return None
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
    if w in CORE_G1_CONCRETENESS:
        return float(CORE_G1_CONCRETENESS[w])
    if w in CONCRETENESS_OVERRIDES:
        return float(CONCRETENESS_OVERRIDES[w])
    pos = pos or guess_pos(w)
    if pos in ("art", "prep", "conj", "pron", "det", "aux", "modal", "interj"):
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
        # 常见抽象/集合名词词尾（-y/-em/-ice/-age/-ing/-or）降低默认具象度
        if w.endswith(("y", "em", "ice", "age", "ing", "or")):
            return 2.0
        if zipf is not None and zipf >= 5.0:
            return 4.0
        if len(w) >= 9:
            return 3.0
        return 4.0
    return None


def guess_opacity(word: str) -> Optional[float]:
    """高阶词语义不透明性标注（0 透明 ~ 1 不可推）；其余词保守弃权。"""
    w = re.sub(r"[^a-z]", "", word.lower())
    if w in OPACITY_OVERRIDES:
        return float(OPACITY_OVERRIDES[w])
    return None


def auto_annotate(word: str, zipf: Optional[float] = None) -> AutoAnnotation:
    """一次性给出词性、语域、具象度与（高阶词）不透明性的候选。

    curated 返回由人工规则/词表直接给定的字段集合；调用方据此把这些字段
    视为 annotation 证据，而不是低可靠性启发式。未列入的字段仍按启发式折减。
    """
    w = re.sub(r"[^a-z]", "", word.lower())
    pos = guess_pos(word)
    register = guess_register(word, zipf)
    concreteness = guess_concreteness(word, pos, zipf)
    opacity = guess_opacity(word)
    curated = frozenset(
        f for f, ok in (
            ("pos", pos is not None),
            ("register", register is not None),
            ("concreteness", concreteness is not None),
            ("opacity", opacity is not None),
        ) if ok and w in CURATED_WORDS
    )
    return AutoAnnotation(
        word=word, pos=pos, register=register, concreteness=concreteness,
        opacity=opacity, curated=curated,
    )
