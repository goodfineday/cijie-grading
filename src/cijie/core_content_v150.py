"""v1.50 原创核心内容聚合：G6 250 词 + G7 250 词。"""

from __future__ import annotations

from typing import Dict, List

from .core_content_v150_g6a import CORE_V150_G6A_ENTRIES
from .core_content_v150_g6b import CORE_V150_G6B_ENTRIES
from .core_content_v150_g6c import CORE_V150_G6C_ENTRIES
from .core_content_v150_g7a import CORE_V150_G7A_ENTRIES
from .core_content_v150_g7b import CORE_V150_G7B_ENTRIES
from .core_content_v150_g7c import CORE_V150_G7C_ENTRIES

CORE_V150_ENTRIES: List[Dict[str, str]] = [
    *CORE_V150_G6A_ENTRIES,
    *CORE_V150_G6B_ENTRIES,
    *CORE_V150_G6C_ENTRIES,
    *CORE_V150_G7A_ENTRIES,
    *CORE_V150_G7B_ENTRIES,
    *CORE_V150_G7C_ENTRIES,
]