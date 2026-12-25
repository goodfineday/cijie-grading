"""v1.48 原创核心内容聚合：G6 新增 150 词 + G7 新增 300 词。"""

from __future__ import annotations

from typing import Dict, List

from .core_content_v148_g6 import CORE_V148_G6_ENTRIES
from .core_content_v148_g7 import CORE_V148_G7_ENTRIES

CORE_V148_ENTRIES: List[Dict[str, str]] = [
    *CORE_V148_G6_ENTRIES,
    *CORE_V148_G7_ENTRIES,
]