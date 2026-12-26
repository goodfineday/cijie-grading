"""v1.69 原创话题索引高精度补标（第四轮）。

定位：在 v1.64 / v1.67 的释义线索之后，仅对仍无话题标签的词做两类补标：
1. 少量人工核定的高频现代词 / 学科词 / 生活场景词，直接映射到一个或多个原创话题；
2. 极窄的学科后缀规则（-ics / -metry），仅限 G5+ 且释义含“学、论、术”等学科义。

设计原则：只补空标签，不覆盖既有结果；不引用任何教材单元、课标附录或第三方语义库；
规则与词表均为本项目自拟并逐词可审计。
"""
from __future__ import annotations

import re
from typing import Dict, List

from .curriculum_topics import TOPIC_ORDER

_CURATED_V169: Dict[str, tuple[str, ...]] = {
    # 自我与家庭
    "acquaintance": ("self_family",),
    "bride": ("self_family",),
    "groom": ("self_family",),
    "maid": ("self_family", "society_business"),
    "servant": ("self_family", "society_business"),
    # 语言与媒体
    "comment": ("language_media",),
    "messenger": ("language_media",),
    "phrase": ("language_media",),
    "telegraph": ("language_media", "science_math_tech"),
    # 饮食与健康
    "beer": ("food_health",),
    "cigarette": ("food_health",),
    "delicacy": ("food_health",),
    "grocery": ("food_health", "clothing_shopping"),
    "liquor": ("food_health",),
    "medical": ("food_health",),
    "picnic": ("food_health",),
    "poison": ("food_health", "science_math_tech"),
    "tobacco": ("food_health",),
    # 身体与运动
    "catch": ("body_sports",),
    "endurance": ("body_sports",),
    "exhausted": ("body_sports", "emotion_character"),
    "hockey": ("body_sports",),
    "injure": ("body_sports", "food_health"),
    "league": ("body_sports", "society_business"),
    "movement": ("body_sports",),
    "paddle": ("body_sports", "travel_transport"),
    "penalty": ("body_sports", "society_business"),
    "rugby": ("body_sports",),
    "tackle": ("body_sports",),
    "throw": ("body_sports",),
    "weary": ("body_sports", "emotion_character"),
    # 情绪与品格
    "ambition": ("emotion_character",),
    "amusement": ("emotion_character", "art_music"),
    "annoyance": ("emotion_character",),
    "cruelty": ("emotion_character",),
    "curiosity": ("emotion_character", "school_learning"),
    "dignity": ("emotion_character",),
    "disgust": ("emotion_character",),
    "folly": ("emotion_character",),
    "glory": ("emotion_character", "culture_history"),
    "honor": ("emotion_character", "society_business"),
    "honour": ("emotion_character", "society_business"),
    "obedience": ("emotion_character",),
    "reverence": ("emotion_character",),
    "suspicion": ("emotion_character",),
    "temper": ("emotion_character",),
    "vanity": ("emotion_character",),
    # 动物与植物
    "crocodile": ("animals_plants",),
    "foliage": ("animals_plants",),
    "hen": ("animals_plants",),
    "lamb": ("animals_plants",),
    "lotus": ("animals_plants",),
    "ox": ("animals_plants",),
    "partridge": ("animals_plants",),
    "robin": ("animals_plants",),
    "rooster": ("animals_plants",),
    # 自然与天气
    "darkness": ("nature_weather",),
    "shadow": ("nature_weather",),
    # 居家生活
    "hut": ("home_living",),
    "lamp": ("home_living",),
    "lodge": ("home_living", "travel_transport"),
    # 服饰与购物
    "burgundy": ("clothing_shopping",),
    "crepe": ("clothing_shopping",),
    "kimono": ("clothing_shopping", "culture_history"),
    "mauve": ("clothing_shopping",),
    "ribbon": ("clothing_shopping",),
    "scarlet": ("clothing_shopping",),
    "sleeveless": ("clothing_shopping",),
    "sleeve": ("clothing_shopping",),
    "sunhat": ("clothing_shopping",),
    "topaz": ("clothing_shopping", "science_math_tech"),
    # 旅行与交通
    "anchor": ("travel_transport",),
    "conductor": ("travel_transport", "art_music", "science_math_tech"),
    "deck": ("travel_transport",),
    "harbor": ("travel_transport", "geography_places"),
    "harbour": ("travel_transport", "geography_places"),
    "lane": ("travel_transport", "geography_places"),
    "pilot": ("travel_transport",),
    "sail": ("travel_transport", "body_sports"),
    "tram": ("travel_transport",),
    # 时间与日历
    "annual": ("time_calendar",),
    "decade": ("time_calendar",),
    # 科学与技术
    "arithmetic": ("academic_inquiry", "science_math_tech"),
    "turbine": ("science_math_tech",),
    # 艺术与音乐
    "concert": ("art_music",),
    # 社会与商业
    "carpenter": ("society_business",),
    "congress": ("society_business", "culture_history"),
    "emperor": ("society_business", "culture_history"),
    "infantry": ("society_business", "culture_history"),
    "inspector": ("society_business",),
    "majesty": ("society_business", "culture_history"),
    "merchant": ("society_business",),
    "naval": ("society_business", "travel_transport"),
    "parliament": ("society_business", "culture_history"),
    "sentry": ("society_business", "culture_history"),
    "sergeant": ("society_business", "culture_history"),
    "sovereign": ("society_business", "culture_history"),
    "superintendent": ("society_business",),
    "warrior": ("society_business", "culture_history"),
    # 文化与历史
    "abolitionist": ("culture_history", "society_business"),
    "antiquity": ("culture_history",),
    "armistice": ("culture_history", "society_business"),
    "chalice": ("culture_history", "food_health"),
    "chariot": ("culture_history", "travel_transport"),
    "coinage": ("culture_history", "society_business", "clothing_shopping"),
    "gladiator": ("culture_history", "body_sports"),
    "prehistory": ("culture_history", "academic_inquiry"),
    "prehistoric": ("culture_history", "academic_inquiry"),
    "sarcophagus": ("culture_history",),
    "tomb": ("culture_history", "geography_places"),
    "wedding": ("culture_history", "self_family", "clothing_shopping"),
    # 地理与地点
    "district": ("geography_places", "society_business"),
    # 学术探究
    "dynamics": ("academic_inquiry", "science_math_tech"),
    "graphics": ("academic_inquiry", "science_math_tech", "art_music"),
    "kinematics": ("academic_inquiry", "science_math_tech"),
    "optics": ("academic_inquiry", "science_math_tech"),
    "semantics": ("academic_inquiry", "language_media"),
    "symmetry": ("academic_inquiry", "science_math_tech", "art_music"),
    "asymmetry": ("academic_inquiry", "science_math_tech"),
}

# -ics / -metry 学科后缀：必须同时满足“释义含学科义”或词表内，避免把 comics 等误标。
_ACADEMIC_SUFFIX_RE = re.compile(r"(?:ics|metry)$")
_ACADEMIC_MEANING_CUES = ("学", "论", "术", "对称", "动力学", "光学", "语义", "文法")
_ACADEMIC_SUFFIX_ALLOW = frozenset({
    "acoustics", "aerobics", "aeronautics", "astrophysics", "athletics",
    "cryogenics", "diagnostics", "didactics", "electronics", "ergonomics",
    "genetics", "geophysics", "gymnastics", "linguistics", "logistics",
    "mathematics", "mechanics", "metaphysics", "mnemonics", "pediatrics",
    "phonetics", "physics", "politics", "robotics", "statistics", "thermodynamics",
})


def _clean_pos(pos: str) -> str:
    return (pos or "").strip().lower()


def _curated_hits(word: str) -> List[str]:
    ts = _CURATED_V169.get((word or "").strip().lower(), ())
    return sorted(ts, key=lambda k: TOPIC_ORDER.get(k, 99))


def supplemental_topics_v169(
    word: str,
    meaning_zh: str = "",
    grade_band: str = "",
    pos: str = "",
) -> List[str]:
    """仅补空标签的高精度话题映射；未命中返回空列表。"""
    w = (word or "").strip().lower()
    if not w:
        return []
    curated = _curated_hits(w)
    if curated:
        return curated
    grade = (grade_band or "").strip().upper()
    if grade in ("G6", "G7") and _clean_pos(pos) not in ("prep", "pron", "conj", "det", "art", "aux", "modal", "interj"):
        if w in _ACADEMIC_SUFFIX_ALLOW or (
            _ACADEMIC_SUFFIX_RE.search(w)
            and any(cue in (meaning_zh or "") for cue in _ACADEMIC_MEANING_CUES)
        ):
            if w.endswith("metry") or "对称" in (meaning_zh or ""):
                return ["academic_inquiry", "science_math_tech"]
            if w in ("semantics", "linguistics", "phonetics", "pragmatics", "sociolinguistics"):
                return ["academic_inquiry", "language_media"]
            return ["academic_inquiry"]
    return []


__all__ = ["supplemental_topics_v169"]