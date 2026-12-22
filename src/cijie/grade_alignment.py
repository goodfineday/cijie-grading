"""学段对齐层（Grade Alignment Index，GAI-1.0）。

CGF-1.4 衡量「词本身有多难」；GAI 衡量「在中国学生的英语学习路径中，
这个词更适合放到哪个学段」。GAI 不复制任何教材目录、课标词表或机构词表：
它使用本项目原创的透明启发式，把 CGF 难度与可教性代理（词频、具象度、
词长、语域、词性）合成为 0–100 的学段适配指数，再用**可配置配额**把词
分配到 G1–G7。配额是为了得到可教学、数量可控的分段词表，而不是官方大纲。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional, Sequence

from .l2_profile import zh_l2_load
from .maturity import sensitivity_flag
from .themes import theme_for_word

FRAMEWORK = "GAI-1.1"


@dataclass(frozen=True)
class GradeBand:
    code: str
    name_zh: str
    name_en: str
    span: str
    quota: int


# 原创默认配额：合计 15,651，与基石词库当前规模一致；可按产品目标覆盖。
GRADE_BANDS: Sequence[GradeBand] = (
    GradeBand("G1", "小学低段", "Primary Lower", "小学 1–2 年级", 400),
    GradeBand("G2", "小学中段", "Primary Middle", "小学 3–4 年级", 800),
    GradeBand("G3", "小学高段", "Primary Upper", "小学 5–6 年级", 1100),
    GradeBand("G4", "初中", "Junior High", "初中 7–9 年级", 1800),
    GradeBand("G5", "高中", "Senior High", "高中 10–12 年级", 2400),
    GradeBand("G6", "大学基础", "College Core", "大学基础 / 四六级核心", 3500),
    GradeBand("G7", "学术与专业拓展", "Academic & Specialized", "高阶 / 学术 / 专业拓展", 5745),
)

GRADE_BY_CODE: Dict[str, GradeBand] = {b.code: b for b in GRADE_BANDS}
DEFAULT_GRADE_QUOTAS: Dict[str, int] = {b.code: b.quota for b in GRADE_BANDS}
BAND_ORDER: Dict[str, int] = {b.code: i for i, b in enumerate(GRADE_BANDS, start=1)}

_REGISTER_EASE = {
    "everyday": 1.0,
    "daily": 1.0,
    "core": 0.9,
    "school": 0.75,
    "formal": 0.40,
    "academic": 0.15,
}
_POS_EASE = {
    "art": 1.0,
    "prep": 1.0,
    "conj": 1.0,
    "pron": 1.0,
    "det": 1.0,
    "aux": 1.0,
    "modal": 1.0,
    "num": 0.85,
    "interj": 0.90,
    "noun": 0.70,
    "adj": 0.60,
    "verb": 0.55,
    "adv": 0.45,
    "phrase": 0.35,
    "idiom": 0.20,
}


def _clip01(x: float) -> float:
    return max(0.0, min(1.0, x))


def _float(value: Any, default: Optional[float] = None) -> Optional[float]:
    if value is None:
        return default
    text = str(value).strip()
    if text == "":
        return default
    try:
        return float(text)
    except ValueError:
        return default


def compute_gai(row: Mapping[str, Any]) -> Dict[str, Any]:
    """计算单个词条的 GAI 与可解释分量。

    ``GAI = 100 * (0.60 * CJI/100 + 0.40 * (1 - ease))``。
    ``ease`` 是五类可教性代理的加权平均：词频 0.45、具象度 0.20、词长 0.12、
    语域 0.13、词性 0.10。缺失标注用中性值并记录 missing 字段，绝不假装精确。
    """
    word = str(row.get("word", "")).strip().lower()
    cji = _float(row.get("cji"), None)
    if cji is None:
        raise ValueError(f"{word!r} 缺少 cji，无法计算 GAI")
    cji = max(0.0, min(100.0, cji))
    zipf = _float(row.get("zipf"), 3.0)
    concrete = _float(row.get("concreteness"), 3.0)
    concrete = max(1.0, min(5.0, concrete if concrete is not None else 3.0))
    pos = str(row.get("pos", "")).strip().lower()
    register = str(row.get("register", "")).strip().lower()

    freq_ease = _clip01(((zipf if zipf is not None else 3.0) - 2.0) / 5.0)
    concrete_ease = _clip01((concrete - 1.0) / 4.0)
    length_ease = _clip01(1.0 - max(0, len(word) - 2) / 10.0)
    register_ease = _REGISTER_EASE.get(register, 0.5)
    pos_ease = _POS_EASE.get(pos, 0.5)

    ease = (
        0.45 * freq_ease
        + 0.20 * concrete_ease
        + 0.12 * length_ease
        + 0.13 * register_ease
        + 0.10 * pos_ease
    )
    gai = 100.0 * (0.60 * (cji / 100.0) + 0.40 * (1.0 - ease))
    missing: List[str] = []
    if _float(row.get("zipf"), None) is None:
        missing.append("zipf")
    if _float(row.get("concreteness"), None) is None:
        missing.append("concreteness")
    if not pos:
        missing.append("pos")
    if not register:
        missing.append("register")
    return {
        "gai": round(_clip01(gai / 100.0) * 100.0, 1),
        "ease": round(_clip01(ease), 4),
        "components": {
            "frequency_ease": round(freq_ease, 4),
            "concreteness_ease": round(concrete_ease, 4),
            "length_ease": round(length_ease, 4),
            "register_ease": round(register_ease, 4),
            "pos_ease": round(pos_ease, 4),
        },
        "missing": missing,
    }


def _quota_values(quotas: Optional[Any], n: int) -> List[int]:
    if quotas is None:
        values = [b.quota for b in GRADE_BANDS]
    elif isinstance(quotas, Mapping):
        values = [int(quotas.get(b.code, b.quota)) for b in GRADE_BANDS]
    else:
        values = [int(x) for x in quotas]
        if len(values) != len(GRADE_BANDS):
            raise ValueError(f"quotas 需要 {len(GRADE_BANDS)} 个值")
    if any(v < 0 for v in values):
        raise ValueError("quotas 不能为负数")
    total = sum(values)
    if total < n:
        values[-1] += n - total
    return values


def assign_grade_bands(rows: Sequence[Mapping[str, Any]], quotas: Optional[Any] = None) -> List[Dict[str, Any]]:
    """按 GAI 升序和配额把词条分配到 G1–G7（保留输入顺序返回）。

    排序规则：内容敏感性（high/medium 后置）→ GAI 升序 → zipf 降序 → 单词升序。
    高敏感词不会被删除，只是默认不进入低龄学段；教师可在自有产品中覆盖。
    """
    work = [dict(r) for r in rows]
    if not work:
        return []
    n = len(work)
    for r in work:
        if "gai" not in r or str(r.get("gai", "")).strip() == "":
            r["gai"] = f"{compute_gai(r)['gai']:.1f}"
        if not r.get("content_flag"):
            r["content_flag"] = sensitivity_flag(str(r.get("word", "")))
    values = _quota_values(quotas, n)
    order = sorted(
        range(n),
        key=lambda i: (
            1 if str(work[i].get("content_flag", "none")) in ("high", "medium") else 0,
            float(work[i].get("gai", 0.0)),
            -(_float(work[i].get("zipf"), 0.0) or 0.0),
            str(work[i].get("word", "")).lower(),
        ),
    )
    cursor = 0
    band_idx = 0
    while cursor < n:
        while band_idx < len(GRADE_BANDS) - 1 and values[band_idx] <= 0:
            band_idx += 1
        remaining = values[band_idx] if band_idx < len(GRADE_BANDS) - 1 else n - cursor
        take = min(remaining, n - cursor)
        band = GRADE_BANDS[band_idx]
        for pos in range(cursor, cursor + take):
            r = work[order[pos]]
            r["grade_band"] = band.code
            r["grade_band_zh"] = band.name_zh
            r["grade_band_en"] = band.name_en
            r["grade_span"] = band.span
            r["grade_rank"] = pos + 1
        cursor += take
        values[band_idx] = max(0, values[band_idx] - take)
        band_idx += 1
        if band_idx >= len(GRADE_BANDS) and cursor < n:
            # 防御：把所有剩余词条放入最后一个学段
            band = GRADE_BANDS[-1]
            for pos in range(cursor, n):
                r = work[order[pos]]
                r["grade_band"] = band.code
                r["grade_band_zh"] = band.name_zh
                r["grade_band_en"] = band.name_en
                r["grade_span"] = band.span
                r["grade_rank"] = pos + 1
            break
    return work


def enrich_rows(rows: Sequence[Mapping[str, Any]], quotas: Optional[Any] = None) -> List[Dict[str, Any]]:
    """为词库行补充 GAI、学段、中文二语迁移负荷与主题标签。"""
    enriched: List[Dict[str, Any]] = []
    for source in rows:
        r = dict(source)
        word = str(r.get("word", "")).strip().lower()
        info = compute_gai(r)
        r["gai"] = f"{info['gai']:.1f}"
        r["gai_ease"] = f"{info['ease']:.4f}"
        r["gai_missing"] = ",".join(info["missing"])
        l2 = zh_l2_load(str(r.get("ipa", "")), word)
        r["l2_zh_load"] = f"{float(l2['zh_load']):.1f}"
        r["theme"] = theme_for_word(word)
        r["content_flag"] = sensitivity_flag(word)
        # 词库中的每一行本身就是词元条目；不要把 headword 再盲目套用
        # 规则词干化（否则 always→alway、abstemious→abstemiou 之类会被破坏）。
        r["lemma_id"] = word
        enriched.append(r)
    return assign_grade_bands(enriched, quotas=quotas)


def grade_summary(rows: Sequence[Mapping[str, Any]]) -> Dict[str, Any]:
    counts = {b.code: 0 for b in GRADE_BANDS}
    gai_values: List[float] = []
    for r in rows:
        code = str(r.get("grade_band", "")).strip()
        if code in counts:
            counts[code] += 1
        v = _float(r.get("gai"), None)
        if v is not None:
            gai_values.append(v)
    cumulative: Dict[str, int] = {}
    running = 0
    for b in GRADE_BANDS:
        running += counts[b.code]
        cumulative[b.code] = running
    return {
        "framework": FRAMEWORK,
        "n_words": len(rows),
        "default_quotas": dict(DEFAULT_GRADE_QUOTAS),
        "grade_counts": counts,
        "cumulative_counts": cumulative,
        "gai_mean": round(sum(gai_values) / len(gai_values), 2) if gai_values else None,
        "gai_min": round(min(gai_values), 1) if gai_values else None,
        "gai_max": round(max(gai_values), 1) if gai_values else None,
        "content_flags": {
            k: sum(1 for r in rows if str(r.get("content_flag", "none")) == k)
            for k in ("none", "medium", "high")
        },
        "note": "G1–G7 是原创学段配额建议，不是任何官方课标或教材的官方对应；需用教师评定与学生数据校准。",
    }


def band_for(code: str) -> GradeBand:
    key = (code or "").strip().upper()
    if key not in GRADE_BY_CODE:
        raise KeyError(f"未知学段：{code!r}（可选：{', '.join(GRADE_BY_CODE)}）")
    return GRADE_BY_CODE[key]