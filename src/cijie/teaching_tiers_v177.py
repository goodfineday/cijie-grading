"""v1.77 教学目标三层分类与深度充分度评分。

在 v1.76 的“教学有效目标 vs 非教学目标”之上进一步区分：
- depth：实词（noun/verb/adj），要求义项与短语深度；
- usage：副词/介词/连词/代词/限定词/助动词/情态/冠词/数词/感叹词，要求用法与搭配；
- recognition：屈折词形、专名、缩写，只作识记/回退检索，不计算深度缺口。

同时给出项目原创的“期望深度”启发式（depth_demand）与“深度充分度”（depth_adequacy），
避免把 apple 与 run 按同一标准要求义项数量。所有阈值均为内部教学工程口径，
不是官方课标，也未经过真人/学生效度验证（synthetic=true / human_review=false）。
"""
from __future__ import annotations

from typing import Any, Dict, Mapping

from .lexical_overrides import effective_row

TIER_VERSION = "1.77"
DEPTH_POS = frozenset({"noun", "verb", "adj"})
USAGE_POS = frozenset({"adv", "prep", "pron", "det", "conj", "aux", "modal", "art", "num", "interj"})
NON_TEACHING_ENTRY_TYPES = frozenset({"inflected", "proper_name", "abbreviation"})
GRADE_BANDS = ("G1", "G2", "G3", "G4", "G5", "G6", "G7")


def classify_teaching_tier(row: Mapping[str, Any]) -> Dict[str, Any]:
    """基于覆盖层后的词条元数据返回 depth/usage/recognition 三层分类。"""
    r = effective_row(row)
    pos = str(r.get("pos", "") or "").strip().lower()
    entry_type = str(r.get("entry_type", "") or "").strip().lower()
    if entry_type in NON_TEACHING_ENTRY_TYPES:
        return {"tier": "recognition", "reason": entry_type or "non_teaching_entry_type", "pos": pos}
    if pos in DEPTH_POS:
        return {"tier": "depth", "reason": "content_word", "pos": pos}
    if pos in USAGE_POS:
        return {"tier": "usage", "reason": "function_or_discourse_word", "pos": pos}
    # 未知/缺失词性保守归入 usage，避免被误判为需要多义项的核心实词。
    return {"tier": "usage", "reason": "unknown_pos_conservative_usage", "pos": pos}


def is_depth_target(row: Mapping[str, Any]) -> bool:
    return classify_teaching_tier(row)["tier"] == "depth"


def is_usage_target(row: Mapping[str, Any]) -> bool:
    return classify_teaching_tier(row)["tier"] == "usage"


def depth_demand(row: Mapping[str, Any], band: str | None = None) -> Dict[str, Any]:
    """项目原创的期望深度启发式。

    依据词频 zipf 与学段要求给出期望义项数/短语数（1–3）。该值用于优先级和充分度，
    不是心理学常模；学段越高、多义词需求越高。
    """
    r = effective_row(row)
    try:
        zipf = float(r.get("zipf", 0) or 0)
    except Exception:
        zipf = 0.0
    g = (band or str(r.get("grade_band", "") or "G3")).upper()
    g_weight = 0
    if g in ("G4", "G5"):
        g_weight = 1
    elif g in ("G6", "G7"):
        g_weight = 2
    expected_senses = 1 + int(zipf >= 5.2) + int(zipf >= 6.0) + (1 if g_weight >= 2 and zipf >= 5.5 else 0)
    expected_senses = max(1, min(4, expected_senses))
    expected_phrases = 1 + int(zipf >= 5.0) + int(zipf >= 5.8) + (1 if g_weight >= 2 and zipf >= 5.5 else 0)
    expected_phrases = max(1, min(4, expected_phrases))
    return {
        "expected_senses": expected_senses,
        "expected_phrases": expected_phrases,
        "depth_demand_points": expected_senses + expected_phrases,
    }


def depth_adequacy(row: Mapping[str, Any], sense_n: int, phrase_n: int) -> Dict[str, Any]:
    """返回义项/短语的达成比例（0–1）与缺口点数。"""
    demand = depth_demand(row)
    es, ep = demand["expected_senses"], demand["expected_phrases"]
    sense_ratio = min(sense_n, es) / es if es else 0.0
    phrase_ratio = min(phrase_n, ep) / ep if ep else 0.0
    adequacy = round((sense_ratio + phrase_ratio) / 2, 4)
    gap_points = max(0, es - sense_n) + max(0, ep - phrase_n)
    return {
        **demand,
        "sense_adequacy": round(sense_ratio, 4),
        "phrase_adequacy": round(phrase_ratio, 4),
        "depth_adequacy": adequacy,
        "depth_gap_points": gap_points,
    }


def priority_score(row: Mapping[str, Any], sense_n: int, phrase_n: int, usage_n: int, band: str | None = None) -> Dict[str, Any]:
    """缺口优先级 = 需求点数权重 × 学段权重 × 词频权重；越大越优先。"""
    r = effective_row(row)
    try:
        zipf = float(r.get("zipf", 0) or 0)
    except Exception:
        zipf = 0.0
    g = (band or str(r.get("grade_band", "") or "")).upper()
    band_weight = {"G1": 0.9, "G2": 0.95, "G3": 1.0, "G4": 1.15, "G5": 1.2, "G6": 1.0, "G7": 0.8}.get(g, 1.0)
    demand = depth_demand(r, g)
    gap = demand["expected_senses"] - min(sense_n, demand["expected_senses"]) + demand["expected_phrases"] - min(phrase_n, demand["expected_phrases"])
    freq_weight = 0.4 + max(0.0, min(1.0, (zipf - 2.0) / 5.0))
    usage_bonus = 0.25 if usage_n == 0 else 0.0
    score = round((gap + usage_bonus) * demand["depth_demand_points"] * band_weight * freq_weight, 4)
    return {"score": score, "band_weight": band_weight, "freq_weight": round(freq_weight, 3), "gap_points": gap}