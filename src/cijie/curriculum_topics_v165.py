"""v1.65 话题索引精度修订：显式纠错表 + 高学段学术词补标。

背景：v1.64 的释义线索补标采用中文子串匹配，存在少量词形/语义碰撞
（如“羽毛球运动”命中“羽毛”而被标为 animals_plants），同时部分无词形
学术后缀的高阶学术词未被标记。本模块只做确定性纠正，不改变原有 18 个话题。
"""

from __future__ import annotations

from typing import Dict, List, Sequence

# 逐词覆盖：用于修正明确的碰撞误标，或为高置信学术词补标。
TOPIC_OVERRIDES: Dict[str, List[str]] = {
    # 明确的子串/词形碰撞误标修正
    "badminton": ["body_sports"],
    "cellist": ["art_music"],
    "costal": ["body_sports"],
    "bonnet": ["clothing_shopping"],
    "basket": ["home_living", "clothing_shopping"],
    "cloth": ["clothing_shopping"],
    "clothes": ["clothing_shopping"],
    "chair": ["home_living"],
    "authority": ["society_business"],
    "accountant": ["society_business"],
    "anxiety": ["emotion_character"],
    "arthritis": ["body_sports"],
    "assonance": ["language_media"],
    "atlas": ["geography_places"],
    "archive": ["culture_history", "academic_inquiry"],
    "museum": ["culture_history", "art_music", "travel_transport"],
    "patient": ["food_health", "emotion_character"],
    "swimming": ["body_sports"],
    "tree": ["animals_plants", "nature_weather"],
    "flower": ["animals_plants", "nature_weather"],
    "grass": ["animals_plants", "nature_weather"],
    "leaf": ["animals_plants", "nature_weather"],
    "plant": ["animals_plants", "nature_weather"],
    "forest": ["animals_plants", "nature_weather", "geography_places"],
    "research": ["school_learning", "science_math_tech", "academic_inquiry"],
    "theory": ["science_math_tech", "academic_inquiry"],
    "evidence": ["science_math_tech", "society_business", "academic_inquiry"],
    "analyze": ["science_math_tech", "academic_inquiry"],
    "usually": [],
    # 高学段学术词：原规则未命中，但语义明确属于学术探究
    "accomplish": ["academic_inquiry"],
    "accordingly": ["academic_inquiry"],
    "appropriate": ["academic_inquiry"],
    "artificial": ["science_math_tech"],
    "assistance": ["academic_inquiry"],
    "assurance": ["academic_inquiry"],
    "common": ["academic_inquiry"],
    "comparatively": ["academic_inquiry"],
    "concentrate": ["academic_inquiry"],
    "conduct": ["academic_inquiry"],
    "consequence": ["academic_inquiry"],
    "consequently": ["academic_inquiry"],
    "considerably": ["academic_inquiry"],
    "consume": ["academic_inquiry"],
    "contribute": ["academic_inquiry"],
    "decrease": ["academic_inquiry"],
    "deliberately": ["academic_inquiry"],
    "demonstrate": ["academic_inquiry"],
    "derive": ["academic_inquiry"],
    "determine": ["academic_inquiry"],
    "distinguish": ["academic_inquiry"],
    "distribute": ["academic_inquiry"],
    "distributed": ["academic_inquiry"],
    "encounter": ["academic_inquiry"],
    "enhance": ["academic_inquiry"],
    "essential": ["academic_inquiry"],
    "establish": ["academic_inquiry"],
    "established": ["academic_inquiry"],
    "explore": ["academic_inquiry"],
    "foster": ["academic_inquiry"],
    "furthermore": ["academic_inquiry"],
    "gain": ["academic_inquiry"],
    "hence": ["academic_inquiry"],
    "identify": ["academic_inquiry"],
    "independent": ["academic_inquiry"],
    "individual": ["academic_inquiry"],
    "influence": ["academic_inquiry"],
    "intellect": ["academic_inquiry"],
    "introduce": ["academic_inquiry"],
    "multitude": ["academic_inquiry"],
    "necessarily": ["academic_inquiry"],
    "necessity": ["academic_inquiry"],
    "nevertheless": ["academic_inquiry"],
    "obtain": ["academic_inquiry"],
    "participate": ["academic_inquiry"],
    "precisely": ["academic_inquiry"],
    "previously": ["academic_inquiry"],
    "profound": ["academic_inquiry"],
    "prominent": ["academic_inquiry"],
    "recognize": ["academic_inquiry"],
    "recollect": ["academic_inquiry"],
    "represent": ["academic_inquiry"],
    "resistance": ["academic_inquiry"],
    "significance": ["academic_inquiry"],
    "significant": ["academic_inquiry"],
    "sufficiently": ["academic_inquiry"],
    "threshold": ["academic_inquiry"],
    "throughout": ["academic_inquiry"],
    "understanding": ["academic_inquiry"],
    "undertake": ["academic_inquiry"],
    "undoubtedly": ["academic_inquiry"],
    "unexpected": ["academic_inquiry"],
    "unnecessary": ["academic_inquiry"],
    "unwilling": ["academic_inquiry"],
    "various": ["academic_inquiry"],
    "voluntary": ["academic_inquiry"],
}

# 这些词即使在原索引里有标签，也以覆盖表为准；其余词仅在“无标签”时补标，
# 避免把多义词已有的合理标签粗暴删掉。
FORCE_OVERRIDE = frozenset({
    "badminton", "cellist", "costal", "bonnet", "basket", "cloth", "clothes",
    "chair", "authority", "accountant", "anxiety", "arthritis", "assonance",
    "atlas", "archive", "museum", "patient", "swimming",
    "tree", "flower", "grass", "leaf", "plant", "forest",
    "research", "theory", "evidence", "analyze", "usually",
})


def apply_precision_overrides(word: str, topics: Sequence[str]) -> List[str]:
    """应用 v1.65 纠错/补标；返回按原顺序去重后的 topic key 列表。"""
    w = (word or "").strip().lower()
    if not w:
        return []
    out = list(dict.fromkeys(topics))
    override = TOPIC_OVERRIDES.get(w)
    if override is not None and (w in FORCE_OVERRIDE or not out):
        return list(dict.fromkeys(override))
    return out