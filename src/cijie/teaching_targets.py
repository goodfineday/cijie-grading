"""v1.76 教学有效目标与学段口径：区分功能词/屈折词形与真正需要义项、短语的实词。

v1.75 的缺口队列把 he/was/his 等功能词与屈折词形也计入“缺义项/缺短语”，
导致覆盖数字不能真实反映教学深度。本模块提供统一、可审计的筛选口径：

- 功能词（prep / pron / det / conj / aux / modal / art）不强制要求“义项/短语”；
- 屈折词形、专名、缩写不进入义项/短语内容缺口；
- 其余 base/derived 实词作为 teaching target。

这不是否定功能词的教学价值，而是避免用“义项/短语条数”错误衡量其学习深度。
"""
from __future__ import annotations

from typing import Any, Dict, Mapping

FUNCTION_POS = frozenset({"prep", "pron", "det", "conj", "aux", "modal", "art"})
# 数词/感叹词不强制要求“义项/短语”深度（其教学重点在用法与听说，不在多义辨析）。
NON_SENSE_POS = FUNCTION_POS | frozenset({"num", "interj"})
NON_TEACHING_ENTRY_TYPES = frozenset({"inflected", "proper_name", "abbreviation"})
GRADE_BANDS = ("G1", "G2", "G3", "G4", "G5", "G6", "G7")
GRADE_BAND_LABELS = {
    "G1": "小学低段（1–2 年级）",
    "G2": "小学中段（3–4 年级）",
    "G3": "小学高段（5–6 年级）",
    "G4": "初中（7–9 年级）",
    "G5": "高中（10–12 年级）",
    "G6": "大学基础 / 四六级核心",
    "G7": "学术与专业拓展",
}


def teaching_eligibility(row: Mapping[str, Any]) -> Dict[str, Any]:
    """返回某个词条是否属于义项/短语教学深度目标，以及原因。"""
    pos = str(row.get("pos", "") or "").strip().lower()
    entry_type = str(row.get("entry_type", "") or "").strip().lower()
    if entry_type in NON_TEACHING_ENTRY_TYPES:
        return {"eligible": False, "reason": entry_type or "non_teaching_entry_type"}
    if pos in NON_SENSE_POS:
        return {"eligible": False, "reason": "function_word" if pos in FUNCTION_POS else "num_or_interj"}
    return {"eligible": True, "reason": "content_word"}


def is_teaching_target(row: Mapping[str, Any]) -> bool:
    return bool(teaching_eligibility(row)["eligible"])


def is_teaching_word(word: str, lex: Mapping[str, Mapping[str, Any]]) -> bool:
    row = lex.get((word or "").strip().lower())
    return bool(row and is_teaching_target(row))