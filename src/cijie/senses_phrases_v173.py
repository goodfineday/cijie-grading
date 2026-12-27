"""v1.73 原创义项与短语扩展：面向 junior_core 缺口队列的 85 个高频实词。

A/B/C/D 四组共新增义项与短语文库；英文例句与中文译文均由本项目原创、AI 辅助撰写，
provenance 标注 synthetic=true / human_review=false，不冒充真人审校。
"""
from __future__ import annotations

from typing import Any, Dict, List

from .senses_phrases_v173_a import PHRASE_RAW as _PA, SENSE_RAW as _SA
from .senses_phrases_v173_b import PHRASE_RAW as _PB, SENSE_RAW as _SB
from .senses_phrases_v173_c import PHRASE_RAW as _PC, SENSE_RAW as _SC
from .senses_phrases_v173_d import PHRASE_RAW as _PD, SENSE_RAW as _SD

_SENSE_RAW = _SA + _SB + _SC + _SD
_PHRASE_RAW = _PA + _PB + _PC + _PD
_ORIGIN = "cijie_original_ai_assisted_v1.73"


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


SENSE_V173_ENTRIES: List[Dict[str, Any]] = [_sense(r) for r in _SENSE_RAW]
PHRASE_V173_ENTRIES: List[Dict[str, Any]] = [_phrase(r) for r in _PHRASE_RAW]