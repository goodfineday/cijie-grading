"""v1.49 原创核心内容聚合：G7 新增 400 词（A/B/C/D 四组各 100）。"""

from __future__ import annotations

from typing import Dict, List

from .core_content_v149_g7a import CORE_V149_G7A_ENTRIES
from .core_content_v149_g7b import CORE_V149_G7B_ENTRIES
from .core_content_v149_g7c import CORE_V149_G7C_ENTRIES
from .core_content_v149_g7d import CORE_V149_G7D_ENTRIES

CORE_V149_ENTRIES: List[Dict[str, str]] = [
    *CORE_V149_G7A_ENTRIES,
    *CORE_V149_G7B_ENTRIES,
    *CORE_V149_G7C_ENTRIES,
    *CORE_V149_G7D_ENTRIES,
]