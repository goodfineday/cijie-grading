"""词阶 CiJie · 六维六阶词汇难度分级算法。

CiJie Grading Framework (CGF) v1.1：加入证据可靠性折减、自动标注、
学习画像、交叉验证与心理测量工具。
"""

__version__ = "1.1.0"
__algorithm_version__ = "CGF-1.1"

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