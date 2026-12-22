"""词阶 CiJie · 六维六阶词汇难度分级算法。

CiJie Grading Framework (CGF) v1.3：经验可靠性校准、保守弃权自动标注、
收缩瓶颈、不确定性、学习画像、嵌套验证、维度诊断与心理测量工具。
"""

__version__ = "1.3.0"
__algorithm_version__ = "CGF-1.3"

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