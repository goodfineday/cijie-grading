"""原创课程话题索引（v1.43，18 个话题，多标签）。

把 ``themes.py`` 的 40 个细主题归并为 18 个适合 K12 学习资料编排的原创话题，
并允许一个词同时属于多个话题（如 water → 饮食健康 / 自然天气）。

重要说明：
- 话题名与归并规则均为本项目自拟，不来自任何教材单元、课标附录或第三方词表；
- 只覆盖有主题线索的词；功能词、通用动词/形容词与高阶学术词可以没有话题标签；
- 不是完整语义分类器，只用于学习资料按话题选词与覆盖度诊断。
"""

from __future__ import annotations

from typing import Dict, FrozenSet, Iterable

from .themes import THEME_WORDS, _inflection_bases, theme_for_word

# (key, 中文名, 英文名, 归并的 themes.py 细主题)
TOPIC_DEFS = (
    ("self_family", "自我与家庭", "Self & Family", "family"),
    ("school_learning", "学校与学习", "School & Learning", "school education"),
    ("language_media", "语言与传媒", "Language & Media", "communication media literature"),
    ("food_health", "饮食与健康", "Food & Health", "food health"),
    ("body_sports", "身体与运动", "Body & Sports", "body sports"),
    ("emotion_character", "情感与品格", "Emotion & Character", "emotions"),
    ("animals_plants", "动物与植物", "Animals & Plants", "animals agriculture"),
    ("nature_weather", "自然与天气", "Nature & Weather", "nature weather environment"),
    ("home_living", "家居与生活", "Home & Living", "housing architecture"),
    ("clothing_shopping", "服饰与购物", "Clothing & Shopping", "clothing shopping"),
    ("travel_transport", "出行与交通", "Travel & Transport", "travel"),
    ("time_calendar", "时间与历法", "Time & Calendar", "time"),
    ("science_math_tech", "科学·数学·技术", "Science, Math & Tech", "science technology tools materials math"),
    ("art_music", "艺术与音乐", "Art & Music", "arts music"),
    ("society_business", "社会与职业", "Society & Work", "society work business economy politics law military"),
    ("culture_history", "文化与历史", "Culture & History", "history religion philosophy psychology"),
    ("geography_places", "地理与场所", "Geography & Places", "geography"),
    ("academic_inquiry", "学术探究", "Academic Inquiry", ""),
)

TOPIC_ZH: Dict[str, str] = {k: zh for k, zh, _en, _themes in TOPIC_DEFS}
TOPIC_EN: Dict[str, str] = {k: en for k, _zh, en, _themes in TOPIC_DEFS}
TOPIC_ORDER: Dict[str, int] = {k: i for i, (k, *_rest) in enumerate(TOPIC_DEFS)}

THEME_TO_TOPIC: Dict[str, str] = {}
for _k, _zh, _en, _themes in TOPIC_DEFS:
    for _t in _themes.split():
        THEME_TO_TOPIC[_t] = _k

# 每个话题的词集（仅作快速查询；多话题词会出现在多个集合中）
_TOPIC_WORDS: Dict[str, FrozenSet[str]] = {}
for _k, *_rest in TOPIC_DEFS:
    _words = set()
    for _theme, _ws in THEME_WORDS.items():
        if THEME_TO_TOPIC.get(_theme) == _k:
            _words.update(_ws)
    _TOPIC_WORDS[_k] = frozenset(_words)


_ACADEMIC_SUFFIXES = (
    "tion", "sion", "ment", "ity", "ness", "ism", "ist", "ology",
    "ography", "ical", "ive", "ous", "able", "ible",
)


def academic_suffix_topic(word: str) -> bool:
    """v1.43 高置信形态规则：仅用于 G6/G7 且尚无话题的派生学术词。

    这是保守的形态学兜底，不声称覆盖全部学术词；规则与词表均为本项目自定。
    """
    w = (word or "").strip().lower()
    if len(w) < 6 or not w.isalpha():
        return False
    return any(w.endswith(s) for s in _ACADEMIC_SUFFIXES)


def topic_words(topic: str) -> FrozenSet[str]:
    return _TOPIC_WORDS.get(topic, frozenset())


def topics_for_word(word: str, family_base: str | None = None, _apply_override: bool = True) -> list[str]:
    """返回一个词命中的全部原创话题 key（按 TOPIC_DEFS 顺序，去重）。

    v1.42：支持 ``family_base`` 词族回溯——当派生词本身没有直接主题线索时，
    若其词族基词有话题标签，则继承同一话题（如 teacher → teach → school_learning）。
    只做一跳回溯，避免跨词族漂移。
    """
    w = (word or "").strip().lower()
    if not w:
        return []
    bases = list(dict.fromkeys([w] + _inflection_bases(w)))
    hits: set[str] = set()
    for theme, words in THEME_WORDS.items():
        if any(b in words for b in bases):
            topic = THEME_TO_TOPIC.get(theme)
            if topic:
                hits.add(topic)
    primary_theme = theme_for_word(w)
    if primary_theme in THEME_TO_TOPIC:
        hits.add(THEME_TO_TOPIC[primary_theme])
    if not hits and family_base:
        fb = str(family_base).strip().lower()
        if fb and fb != w:
            return topics_for_word(fb, _apply_override=False)
    ordered = sorted(hits, key=lambda k: TOPIC_ORDER.get(k, 99))
    if not _apply_override:
        return ordered
    # v1.65：顶层查询与构建期索引使用同一套确定性纠错/补标，避免 API 与 TSV 不一致
    try:
        from .curriculum_topics_v165 import apply_precision_overrides
        return apply_precision_overrides(w, ordered)
    except Exception:
        return ordered


def topic_counts(words: Iterable[str]) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for w in words:
        for t in topics_for_word(w):
            counts[t] = counts.get(t, 0) + 1
    return counts


def topic_coverage(words: Iterable[str]) -> Dict[str, object]:
    """统计一组词的“至少一个话题”覆盖率与每话题计数。"""
    words = list(words)
    tagged = 0
    for w in words:
        if topics_for_word(w):
            tagged += 1
    return {
        "n": len(words),
        "tagged": tagged,
        "coverage": round(tagged / len(words), 4) if words else 0.0,
        "topic_counts": dict(sorted(topic_counts(words).items(), key=lambda kv: -kv[1])),
    }