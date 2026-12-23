"""v1.22 可审计元数据补强（register_est / themes / opacity_est）。

原则：不把启发式结果伪装成人工标注。
- 原有 `register`、`opacity` 保留为“保守/人工 curated”证据；
- 新增 `register_est`、`opacity_est` 为估计值，并带 method 字段；
- `themes` 为多标签（原主题 + 词族根主题），`theme` 主标签保持兼容；
- 估计值不进入 CGF-1.4 的现有校准分数，避免破坏 v1.21 可复现口径。
"""

from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional

from .morphology import score_morphology
from .themes import theme_for_word

ACADEMIC_SUFFIXES = (
    "tion", "sion", "ation", "ition", "ity", "ism", "ology", "ics", "ment",
    "ance", "ence", "ive", "ous", "ary", "ic", "ical", "al",
)
ACADEMIC_THEMES = frozenset({
    "science", "philosophy", "law", "politics", "business", "education",
    "military", "religion", "psychology", "literature", "society", "economy",
    "technology", "media", "history",
})
FUNCTION_POS = frozenset({"prep", "conj", "pron", "det", "aux", "modal", "art", "interj", "num"})


def infer_register(word: str, pos: str, zipf: float, theme: str, current: str = "") -> Dict[str, Any]:
    """在保守规则弃权处给出带方法的估计值；不覆盖已有值。"""
    if current:
        return {"register_est": current, "register_method": "conservative_or_curated", "register_conf": 0.9}
    p = (pos or "").lower()
    w = (word or "").lower()
    z = float(zipf or 0.0)
    if p in FUNCTION_POS:
        return {"register_est": "everyday", "register_method": "v122_function_word", "register_conf": 0.85}
    if theme == "school" and z >= 4.0:
        return {"register_est": "school", "register_method": "v122_theme_school", "register_conf": 0.6}
    if len(w) >= 7 and w.endswith(ACADEMIC_SUFFIXES) and z < 5.2:
        return {"register_est": "academic", "register_method": "v122_suffix_academic", "register_conf": 0.6}
    if theme in ACADEMIC_THEMES and z < 5.0:
        return {"register_est": "formal", "register_method": "v122_theme_formal", "register_conf": 0.55}
    if len(w) >= 9 and z < 4.6:
        return {"register_est": "formal", "register_method": "v122_length_formal", "register_conf": 0.5}
    if z >= 4.8:
        return {"register_est": "everyday", "register_method": "v122_frequency_everyday", "register_conf": 0.55}
    if z >= 4.0:
        return {"register_est": "school", "register_method": "v122_frequency_school", "register_conf": 0.5}
    return {"register_est": "formal", "register_method": "v122_default_formal", "register_conf": 0.45}


def infer_themes(word: str, primary: str, family_root: Optional[str] = None) -> Dict[str, Any]:
    """返回多标签主题列表（分号分隔）与来源方法。"""
    labels: List[str] = []
    if primary and primary != "general":
        labels.append(primary)
    root_theme = theme_for_word(family_root) if family_root and family_root != word else "general"
    if root_theme != "general" and root_theme not in labels:
        labels.append(root_theme)
    if not labels:
        return {"themes": "general", "theme_method": "general"}
    method = "seed" if primary != "general" else "family_inherited"
    return {"themes": ";".join(labels), "theme_method": method}


def estimate_opacity(word: str, pos: str, register_est: str = "") -> Dict[str, Any]:
    """用形态可分解度给出 0–1 不透明性估计（仅作辅助，不改写 curated opacity）。"""
    try:
        m = score_morphology(word)
    except Exception:
        return {"opacity_est": "", "opacity_method": "unavailable"}
    if m.opaque:
        val = 1.0
        method = "v122_morph_opaque"
    else:
        aff = max(0, m.morphemes - 1)
        if aff == 0:
            val = 0.9
        elif aff == 1:
            val = 0.55
        elif aff == 2:
            val = 0.35
        else:
            val = 0.25
        method = "v122_morph_affix_count"
    if register_est in ("formal", "academic"):
        val = min(1.0, val + 0.05)
    return {"opacity_est": f"{val:.2f}", "opacity_method": method}


def metadata_summary(rows: Mapping[str, Any] | List[Mapping[str, Any]]) -> Dict[str, Any]:
    rows = list(rows.values()) if isinstance(rows, Mapping) else list(rows)
    n = len(rows)
    top = sorted(rows, key=lambda r: -float(r.get("zipf", 0) or 0))[:5000]
    out: Dict[str, Any] = {"n_words": n, "n_top5000": len(top)}
    for field in ("register", "register_est", "opacity", "opacity_est"):
        out[f"{field}_coverage"] = round(sum(1 for r in rows if str(r.get(field, "")).strip()) / max(1, n), 4)
        out[f"{field}_top5000_coverage"] = round(sum(1 for r in top if str(r.get(field, "")).strip()) / max(1, len(top)), 4)
    out["theme_non_general"] = round(sum(1 for r in rows if r.get("theme") not in ("", "general")) / max(1, n), 4)
    out["themes_non_general"] = round(sum(1 for r in rows if r.get("themes") not in ("", "general")) / max(1, n), 4)
    out["themes_top5000_non_general"] = round(sum(1 for r in top if r.get("themes") not in ("", "general")) / max(1, len(top)), 4)
    return out