"""词阶 CiJie · 六维六阶词汇难度分级算法。

CiJie Grading Framework (CGF) v1.0
"""

__version__ = "1.0.0"
__algorithm_version__ = "CGF-1.0"

from .scoring import Weights, analyze, score_word
from .stages import STAGES, stage_for

__all__ = [
    "__version__",
    "__algorithm_version__",
    "Weights",
    "analyze",
    "score_word",
    "STAGES",
    "stage_for",
]