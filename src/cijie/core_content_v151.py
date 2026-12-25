"""v1.51 原创核心内容聚合：G6 全部补齐 + G7 高频缺口。

v1.51 共新增 500 条原创核心条目：
- G6：388 条（补齐 G6 全部缺口，覆盖率达到 100%）
- G7：112 条（按自有词频 zipf 从高到低补齐）
"""

from __future__ import annotations

from typing import Dict, List

from .core_content_v151_g6a import CORE_V151_G6A_ENTRIES
from .core_content_v151_g6b import CORE_V151_G6B_ENTRIES
from .core_content_v151_g6c import CORE_V151_G6C_ENTRIES
from .core_content_v151_g6d import CORE_V151_G6D_ENTRIES
from .core_content_v151_g7a import CORE_V151_G7A_ENTRIES
from .core_content_v151_g7b import CORE_V151_G7B_ENTRIES

CORE_V151_ENTRIES: List[Dict[str, str]] = (
    CORE_V151_G6A_ENTRIES
    + CORE_V151_G6B_ENTRIES
    + CORE_V151_G6C_ENTRIES
    + CORE_V151_G6D_ENTRIES
    + CORE_V151_G7A_ENTRIES
    + CORE_V151_G7B_ENTRIES
)