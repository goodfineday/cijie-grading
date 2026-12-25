"""v1.46 原创核心内容：G6/G7 词频第 1501–1750 名缺口补齐。

G6 186 条、G7 199 条，合计 385 条。
"""

from __future__ import annotations

from typing import Any, Dict, List

from .core_content_v146_g6 import ROWS as G6_ROWS
from .core_content_v146_g7 import ROWS as G7_ROWS

ENTRIES: List[Dict[str, Any]] = [
    {"word": w, "meaning_zh": z, "example_original": e, "grade_band": "G6"}
    for w, z, e in G6_ROWS
] + [
    {"word": w, "meaning_zh": z, "example_original": e, "grade_band": "G7"}
    for w, z, e in G7_ROWS
]
