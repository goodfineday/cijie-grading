"""v1.44 原创核心内容：G6/G7 词频第 1001–1250 名缺口与学段探针最后 14 词。

G6 247 条、G7 202 条、学段探针 14 条，合计 463 条。
"""

from __future__ import annotations

from typing import Any, Dict, List

from .core_content_v144_g6 import ROWS as G6_ROWS
from .core_content_v144_g7 import ROWS as G7_ROWS

ENTRIES: List[Dict[str, Any]] = [
    {"word": w, "meaning_zh": z, "example_original": e, "grade_band": "G6"}
    for w, z, e in G6_ROWS
] + [
    {"word": w, "meaning_zh": z, "example_original": e, "grade_band": "G7"}
    for w, z, e in G7_ROWS
]