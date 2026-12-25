"""v1.60 原创核心内容聚合：G7 全量补缺（1,846 词，覆盖率达到 100%）。

全部中文释义与英文例句均为本项目独立撰写并经规则校验，标注 synthetic=true / human_review=false。
"""

from __future__ import annotations

from typing import Dict, List

from .core_content_v160_g7a import ENTRIES as A
from .core_content_v160_g7b import ENTRIES as B
from .core_content_v160_g7c import ENTRIES as C
from .core_content_v160_g7d import ENTRIES as D
from .core_content_v160_g7e import ENTRIES as E
from .core_content_v160_g7f import ENTRIES as F
from .core_content_v160_g7g import ENTRIES as G
from .core_content_v160_g7h import ENTRIES as H
from .core_content_v160_g7i import ENTRIES as I
from .core_content_v160_g7j import ENTRIES as J

CORE_V160_ENTRIES: List[Dict[str, str]] = A + B + C + D + E + F + G + H + I + J

__all__ = ["CORE_V160_ENTRIES"]