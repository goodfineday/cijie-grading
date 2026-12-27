"""v1.74 原创义项与短语扩展：面向高中 senior_core 缺口队列的 G6 学术与多义实词。

所有条目均为本项目 AI 辅助原创撰写并经确定性规则校验；
provenance 统一 synthetic=true / human_review=false，不冒充真人审校。
"""
from __future__ import annotations

from typing import Any, Dict, List

from .senses_phrases_v174_a import PHRASE_RAW as _PA, SENSE_RAW as _SA
from .senses_phrases_v174_b import PHRASE_RAW as _PB, SENSE_RAW as _SB

_SENSE_RAW = _SA + _SB
_PHRASE_RAW = _PA + _PB
_ORIGIN = "cijie_original_ai_assisted_v1.74"


def _sense(row: tuple[str, ...]) -> Dict[str, Any]:
    return {
        "word": row[0],
        "sense_id": row[1],
        "pos": row[2],
        "meaning_zh": row[3],
        "example_original": row[4],
        "grade_band": row[5],
        "example_zh": row[6],
        "origin": _ORIGIN,
        "synthetic": True,
        "human_review": False,
    }


def _phrase(row: tuple[str, ...]) -> Dict[str, Any]:
    return {
        "word": row[5],
        "phrase": row[0],
        "meaning_zh": row[1],
        "example_original": row[2],
        "grade_band": row[3],
        "example_zh": row[4],
        "origin": _ORIGIN,
        "synthetic": True,
        "human_review": False,
    }


SENSE_V174_ENTRIES: List[Dict[str, Any]] = [_sense(r) for r in _SENSE_RAW]
PHRASE_V174_ENTRIES: List[Dict[str, Any]] = [_phrase(r) for r in _PHRASE_RAW]
