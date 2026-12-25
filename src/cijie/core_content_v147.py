"""v1.47 原创核心内容：G6/G7 高频与常用/学术缺口补齐。

四批 ROWS 聚合；已在 core_content.py 中按既有词表去重注册。
"""

from __future__ import annotations

from typing import Any, Dict, List

from .core_content_v147_g6a import ROWS as G6A_ROWS
from .core_content_v147_g6b import ROWS as G6B_ROWS
from .core_content_v147_g7a import ROWS as G7A_ROWS
from .core_content_v147_g7b import ROWS as G7B_ROWS

ENTRIES: List[Dict[str, Any]] = [
    {"word": w, "meaning_zh": z, "example_original": e, "grade_band": "G6"}
    for w, z, e in list(G6A_ROWS) + list(G6B_ROWS)
] + [
    {"word": w, "meaning_zh": z, "example_original": e, "grade_band": "G7"}
    for w, z, e in list(G7A_ROWS) + list(G7B_ROWS)
]
