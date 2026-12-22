"""原创主题标签（轻量、可扩展）。

只用于学习资料选词和展示，不是完整语义分类体系；未命中的词归为 ``general``。
每个主题词集均为本项目按通用英语学习主题原创整理，不来自任何教材单元或考纲词表。
"""

from __future__ import annotations

from typing import Dict, FrozenSet

THEME_WORDS: Dict[str, FrozenSet[str]] = {
    "family": frozenset(
        "mother father parent sister brother family home baby child son daughter "
        "grandmother grandfather aunt uncle cousin husband wife relative neighbor".split()
    ),
    "school": frozenset(
        "school teacher student classroom lesson book pen pencil desk chair "
        "homework exam test grade subject library study learn read write".split()
    ),
    "food": frozenset(
        "apple bread rice milk water egg meat fruit vegetable cake sugar salt "
        "soup noodle breakfast lunch dinner hungry thirsty cook kitchen".split()
    ),
    "animals": frozenset(
        "cat dog bird fish horse tiger lion elephant monkey rabbit panda snake "
        "sheep cow duck chicken animal insect butterfly".split()
    ),
    "nature": frozenset(
        "tree flower grass river mountain sea sun moon star sky cloud rain snow "
        "wind forest lake island earth weather season".split()
    ),
    "body": frozenset(
        "head hand foot eye ear nose mouth face arm leg finger hair heart tooth "
        "shoulder knee back body health".split()
    ),
    "travel": frozenset(
        "bus train car plane ship bike station ticket airport hotel map road "
        "street travel journey trip visit city country".split()
    ),
    "technology": frozenset(
        "computer phone internet email robot screen keyboard software hardware "
        "network data program digital machine engine electricity".split()
    ),
    "emotions": frozenset(
        "happy sad angry afraid love fear joy hope worry proud lonely excited "
        "calm nervous surprised kind feeling emotion".split()
    ),
    "work": frozenset(
        "job office doctor nurse farmer worker engineer teacher manager company "
        "factory business meeting project salary career work".split()
    ),
    "science": frozenset(
        "science experiment energy atom cell gravity molecule biology chemistry "
        "physics research theory evidence system process".split()
    ),
    "society": frozenset(
        "city country law government citizen community culture society public "
        "policy economy history tradition value rule right".split()
    ),
}


def theme_for_word(word: str) -> str:
    """返回单词所属主题；未命中返回 ``general``。"""
    w = (word or "").strip().lower()
    for theme, words in THEME_WORDS.items():
        if w in words:
            return theme
    return "general"


def theme_counts(words) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for w in words:
        t = theme_for_word(w)
        counts[t] = counts.get(t, 0) + 1
    return counts