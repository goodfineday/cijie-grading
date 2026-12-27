"""v1.77 可审计的词性/词条元数据修订层。

主词库与 CGF-1.4 / GAI-1.2 保持冻结，不在原表上直接改值；本模块以“覆盖层”方式
记录经规则审计与人工复核建议确认的修订，供教学目标分层、缺口队列与画像使用。
所有覆盖均为本项目编辑判断（ai_assisted=true, human_review=false），不是真人审校。
"""
from __future__ import annotations

from typing import Any, Dict, Mapping

OVERRIDE_VERSION = "1.77"

# word -> {pos, entry_type, reason, audit_note}
LEXICAL_OVERRIDES: Dict[str, Dict[str, str]] = {
    "beside": {
        "pos": "prep",
        "entry_type": "base",
        "reason": "preposition_usage",
        "audit_note": "原表 noun 为明显误标；小学/初中核心用法为介词“在……旁边”。",
    },
    "indeed": {
        "pos": "adv",
        "entry_type": "base",
        "reason": "adverb_usage",
        "audit_note": "原表 verb 为明显误标；常用义为副词“确实；的确”。",
    },
    "spoke": {
        "pos": "verb",
        "entry_type": "inflected",
        "reason": "inflected_form_of_speak",
        "audit_note": "原表 noun 为同形名词“轮辐”；基础教育阶段按 speak 过去式处理为屈折词形。",
    },
    "frank": {
        "pos": "adj",
        "entry_type": "base",
        "reason": "adjective_not_noun",
        "audit_note": "原表 noun 易与专名 Frank 混淆；常用义为形容词“坦率的”。",
    },
    "yes": {
        "pos": "interj",
        "entry_type": "base",
        "reason": "discourse_marker",
        "audit_note": "原表 adv；作为应答/话语标记归入 interj，教学重点在交际用法而非多义项。",
    },
    "dear": {
        "pos": "adj",
        "entry_type": "base",
        "reason": "kept_adjective",
        "audit_note": "保留形容词词性；称呼语用法由 usage 层承担，不强制多义项。",
    },
}

# 仅用于审计/测试的原始可疑记录（不会被写回主词库）。
SUSPICIOUS_HEADWORDS = (
    "very", "too", "always", "yes", "perhaps", "however", "sir", "dear",
    "really", "indeed", "spoke", "beside", "frank", "learned", "decided", "born",
)


def override_profile() -> Dict[str, Any]:
    return {
        "version": OVERRIDE_VERSION,
        "count": len(LEXICAL_OVERRIDES),
        "words": sorted(LEXICAL_OVERRIDES),
        "applied_to_core_lexicon": False,
        "synthetic": True,
        "human_review": False,
        "note": "覆盖层只影响 v1.77 教学目标分层、画像与优先队列；主词库保持冻结，原值可追溯。",
    }


def effective_row(row: Mapping[str, Any]) -> Dict[str, Any]:
    """返回应用覆盖层后的浅拷贝行；未知词原样返回。"""
    out = dict(row)
    word = str(out.get("word", "") or "").strip().lower()
    ov = LEXICAL_OVERRIDES.get(word)
    if ov:
        out["pos"] = ov["pos"]
        out["entry_type"] = ov["entry_type"]
        out["lexical_override"] = ov["reason"]
    return out


def override_map() -> Mapping[str, Mapping[str, str]]:
    return LEXICAL_OVERRIDES