"""词阶 CiJie · 六维六阶词汇难度分级算法。

整体框架 CiJie-2.1 = 核心测量层 CGF-1.4 + 学段对齐层 GAI-1.1 +
学习资料生成层 CGM-1.1 + AI 模拟预验证层。核心六维公式保持冻结；
v1.17 为词库深度审计与内容质量收口版本（数据/标注/核心内容更新，算法公式不变）。
"""

__version__ = "1.17.0"
__algorithm_version__ = "CGF-1.4"
__framework_version__ = "CiJie-2.1"

from .ai_validation import run_ai_validation
from .core_content import CORE_ENTRIES, core_for_word
from .feedback import analyze_feedback, write_feedback_report
from .grade_alignment import compute_gai, enrich_rows, grade_summary
from .lemmatize import candidate_lemmas, lemma_form
from .materials import generate_word_cards, generate_worksheet, validate_materials, write_materials
from .provenance import CONTENT_LICENSE, audit_lexicon
from .senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES, phrase_for_text, senses_for_word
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
    "run_ai_validation",
    "analyze_feedback",
    "write_feedback_report",
    "CORE_ENTRIES",
    "core_for_word",
    "candidate_lemmas",
    "lemma_form",
    "SENSE_ENTRIES",
    "PHRASE_ENTRIES",
    "senses_for_word",
    "phrase_for_text",
]