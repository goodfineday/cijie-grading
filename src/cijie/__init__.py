"""词阶 CiJie · 六维六阶词汇难度分级算法。

CiJie Grading Framework (CGF) v1.2：可靠性折减、收缩瓶颈、不确定性、自动标注、
学习画像、嵌套验证与心理测量工具。
"""

__version__ = "1.2.0"
__algorithm_version__ = "CGF-1.2"

from .scoring import (
    Weights,
    analyze,
    analyze_with_uncertainty,
    estimate_uncertainty,
    score_word,
)
from .stages import STAGES, stage_for

__all__ = [
    "__version__",
    "__algorithm_version__",
    "Weights",
    "analyze",
    "analyze_with_uncertainty",
    "estimate_uncertainty",
    "score_word",
    "STAGES",
    "stage_for",
]