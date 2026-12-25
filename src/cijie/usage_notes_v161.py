"""v1.61 用法易错层聚合：五批共 553 条原创用法易错提示。"""
from __future__ import annotations
from typing import Dict, List
from .usage_notes_v161_a import USAGE_V161_A_ROWS
from .usage_notes_v161_b import USAGE_V161_B_ROWS
from .usage_notes_v161_c import USAGE_V161_C_ROWS
from .usage_notes_v161_d import USAGE_V161_D_ROWS
from .usage_notes_v161_e import USAGE_V161_E_ROWS

USAGE_V161_ROWS: List[Dict[str, str]] = (
    USAGE_V161_A_ROWS + USAGE_V161_B_ROWS + USAGE_V161_C_ROWS
    + USAGE_V161_D_ROWS + USAGE_V161_E_ROWS
)
if len(USAGE_V161_ROWS) != 553:
    raise ValueError(f"expected 553 v1.61 usage rows, got {len(USAGE_V161_ROWS)}")

USAGE_V161_PROVENANCE = {
    "origin": "cijie_original_synthetic_v1.61",
    "generation_method": "ai_assisted_original_authorship",
    "synthetic": True,
    "human_review": False,
    "license": "CiJie-Original-Content-1.0",
}
