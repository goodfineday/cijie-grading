"""词阶 CiJie · 六维六阶词汇难度分级算法。

整体框架 CiJie-2.0 = 核心测量层 CGF-1.4 + 学段对齐层 GAI-1.0 +
学习资料生成层 CGM-1.0。核心六维公式保持冻结；新增层用于把词库转为
面向中国学生的分级词表与原创学习资料。
"""

__version__ = "1.14.0"
__algorithm_version__ = "CGF-1.4"
__framework_version__ = "CiJie-2.0"

from .grade_alignment import compute_gai, enrich_rows, grade_summary
from .materials import generate_word_cards, generate_worksheet, validate_materials, write_materials
from .provenance import CONTENT_LICENSE, audit_lexicon
from .scoring import (
    Weights,
    analyze,
    analyze_with_uncertainty,
    estimate_uncertainty,
    score_word,
)
from .stages import STAGES, stage_for
from .text_profile import profile_text

__all__ = [
    "__version__",
    "__algorithm_version__",
    "__framework_version__",
    "CONTENT_LICENSE",
    "Weights",
    "analyze",
    "analyze_with_uncertainty",
    "estimate_uncertainty",
    "score_word",
    "STAGES",
    "stage_for",
    "compute_gai",
    "enrich_rows",
    "grade_summary",
    "generate_word_cards",
    "generate_worksheet",
    "validate_materials",
    "write_materials",
    "audit_lexicon",
    "profile_text",
]