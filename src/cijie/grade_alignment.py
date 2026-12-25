"""学段对齐层（Grade Alignment Index，GAI-1.2）。

CGF-1.4 衡量「词本身有多难」；GAI 衡量「在中国学生的英语学习路径中，
这个词更适合放到哪个学段」。GAI 不复制任何教材目录、课标词表或机构词表：
它使用本项目原创的透明启发式，把 CGF 难度与可教性代理（词频、具象度、
词长、语域、词性）合成为 0–100 的学段适配指数。

v1.18 起：
- 增加 `level`（L1–L7）绝对难度层，用固定 GAI 切点，不随词库扩容漂移；
- G1/G2 从儿童适龄候选池（child_language.py）选词，避免把 access/beer
  这类高频成人词推入低龄；
- 内容敏感词单独用 content_flag 设“最低学段地板”，不再把所有敏感词
  堆进 G7；
- 旧版“固定配额切段”仍可通过显式传入 quotas 复现，用于兼容导出与测试；
- 另提供小学/初中/高中/CET4/CET6 的累计上限预设，供词表导出使用。
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional, Sequence

from .child_language import child_pool, child_suitability
from .entry_structure import classify_lexicon
from .l2_profile import zh_l2_load
from .maturity import sensitivity_flag
from .metadata_v122 import estimate_opacity, infer_register, infer_themes
from .pos_review_v118 import LEMMA_OVERRIDES, POS_SECONDARY
from .themes import theme_for_word

_SENSE_POS_MAP: Optional[Dict[str, List[str]]] = None


def _sense_positions() -> Dict[str, List[str]]:
    """从原创义项种子中收集多词性证据，供 pos_secondary 补全（只增不改主词性）。"""
    global _SENSE_POS_MAP
    if _SENSE_POS_MAP is None:
        from .senses_phrases import SENSE_ENTRIES
        m: Dict[str, List[str]] = {}
        for e in SENSE_ENTRIES:
            w, p = str(e.get("word", "")).lower(), str(e.get("pos", "")).lower()
            if w and p and p not in m.setdefault(w, []):
                m[w].append(p)
        _SENSE_POS_MAP = m
    return _SENSE_POS_MAP


def secondary_pos_for(word: str, primary: str) -> str:
    """优先使用人工映射；若缺省，则采用原创义项中与主词性不同的首个词性。"""
    if word in POS_SECONDARY:
        return POS_SECONDARY[word]
    primary = (primary or "").strip().lower()
    for p in _sense_positions().get(word, []):
        if p and p != primary:
            return p
    return ""

FRAMEWORK = "GAI-1.2"

# 绝对 GAI 切点（L1–L7）。由 v1.17 的 15,745 词分位边界冻结而来，
# 目的是让同一词在词库扩容后仍保持稳定层级；G1/G2 另有儿童池约束。
LEVEL_CUTS = (32.0, 37.0, 43.5, 50.0, 57.0, 68.0)
LEVEL_LABELS = {
    1: ("L1", "启蒙层", "Emergent"),
    2: ("L2", "基础层", "Foundation"),
    3: ("L3", "发展层", "Developing"),
    4: ("L4", "进阶层", "Intermediate"),
    5: ("L5", "拓展层", "Upper"),
    6: ("L6", "学术层", "Academic"),
    7: ("L7", "专业层", "Specialized"),
}

# 学段导出预设（累计上限；不是官方课标，只是产品可配置预设）。
# v1.37 起补充“基础档”量级（500 / 1,600 / 3,000），与“核心档”（800 / 1,800 / 3,500）
# 一起覆盖中国英语学习常见累计词汇量区间；v1.39 新增高中必修 2,100、
# 选择性必修 3,100、选修提高 4,200 三个课标量级参考档。全部为原创可配置预设，
# 不复制任何官方词表；`reference` 仅说明所参考的公开累计词汇量量级。
SCHOOL_PRESETS: Dict[str, Dict[str, Any]] = {
    # v1.40：selection_mode
    # - child_first：G1/G2 儿童池按 grade_rank 截取（小学 500/800 档）；
    # - curriculum_priority：锁定全部 G1+G2，再从 G3–G7 按词频优先补足，
    #   同频时以 GAI 从低到高排序（v1.42 起 α=0；初高中及以上累计档）。
    #   v1.49 起候选池不再局限于 G3–G5：部分高频常用词因绝对难度被标为 G6/G7，
    #   按学段累计词量选词时应按词频参与竞争，避免 "especially / experience" 等
    #   高频词被学段上限挡在高中/CET6 预设之外。
    "primary_basic": {"label": "小学基础（累计约 500）", "target": 500, "max_band": "G2", "selection_mode": "child_first", "exclude_flags": {"high", "medium"}, "reference": "义教课标 2022 二级约 500 词量级"},
    "primary_core": {"label": "小学核心（累计约 800）", "target": 800, "max_band": "G2", "selection_mode": "child_first", "exclude_flags": {"high", "medium"}, "reference": "义教课标 2022 二级 + 100~300 拓展词量级"},
    "junior_basic": {"label": "初中基础（累计约 1,600）", "target": 1600, "max_band": "G7", "selection_mode": "curriculum_priority", "exclude_flags": {"high", "medium"}, "reference": "义教课标 2022 三级约 1,600 词量级"},
    "junior_core": {"label": "初中核心（累计约 1,800）", "target": 1800, "max_band": "G7", "selection_mode": "curriculum_priority", "exclude_flags": {"high", "medium"}, "reference": "义教课标 2022 三级+ 约 1,800 词量级"},
    "senior_compulsory": {"label": "高中必修（累计约 2,100）", "target": 2100, "max_band": "G7", "selection_mode": "curriculum_priority", "exclude_flags": {"high", "medium"}, "reference": "高中课标必修累计约 2,100 词量级"},
    "senior_basic": {"label": "高中基础（累计约 3,000）", "target": 3000, "max_band": "G7", "selection_mode": "curriculum_priority", "exclude_flags": {"high", "medium"}, "reference": "高中课标选择性必修下沿约 3,000 词量级"},
    "senior_selective": {"label": "高中选择性必修（累计约 3,100）", "target": 3100, "max_band": "G7", "selection_mode": "curriculum_priority", "exclude_flags": {"high", "medium"}, "reference": "高中课标选择性必修累计约 3,100 词量级"},
    "senior_core": {"label": "高中核心（累计约 3,500）", "target": 3500, "max_band": "G7", "selection_mode": "curriculum_priority", "exclude_flags": {"high", "medium"}, "reference": "产品参考档：原高中核心预设（不对应课标原文）"},
    "senior_elective": {"label": "高中选修提高（累计约 4,200）", "target": 4200, "max_band": "G7", "selection_mode": "curriculum_priority", "exclude_flags": {"high", "medium"}, "reference": "高中课标选修提高类累计约 4,000~4,200 词量级"},
    "cet4_core": {"label": "CET4 核心（累计约 4,500）", "target": 4500, "max_band": "G7", "selection_mode": "curriculum_priority", "exclude_flags": {"high", "medium"}, "reference": "CET4 备考常见参考约 4,500 词量级（非官方大纲）"},
    "cet6_core": {"label": "CET6 核心（累计约 6,000）", "target": 6000, "max_band": "G7", "selection_mode": "curriculum_priority", "exclude_flags": {"high", "medium"}, "reference": "CET6 备考常见参考约 6,000 词量级（非官方大纲）"},
}

# v1.42 课程优先分：在 G3–G5 池内直接按词频优先（α=0）。
# 理由：G3–G5 已经是学段内可学范围；v1.41 的 GAI 扣分在词性修正后会
# 把 argue / borrow 等高频常用动词挤出初中核心。GAI 现在只用于同频排序。
CURRICULUM_PRIORITY_ALPHA = 0.0

# v1.37 证据地板：仅在 53 篇原创现代语料中出现 1 次左右、经强收缩的补充词
# （frequency_evidence=supplemental_corpus，zipf 3.46–3.75，medium 置信度）
# 证据强度不足以进入小学/初中/高中学校学段，默认抬至 G6（大学基础）及以上。
# 已经通过儿童池进入 G1/G2 的词不受此地板影响（儿童适龄性另有硬过滤）。
SUPPLEMENTAL_GRADE_FLOOR = 6


@dataclass(frozen=True)
class GradeBand:
    code: str
    name_zh: str
    name_en: str
    span: str
    quota: int


# 原创默认配额：合计 15,753，与 v1.18 词库规模一致；可按产品目标覆盖。
# 默认构建不再使用固定配额，而是绝对 level + 儿童池；配额仅用于兼容模式。
GRADE_BANDS: Sequence[GradeBand] = (
    GradeBand("G1", "小学低段", "Primary Lower", "小学 1–2 年级", 400),
    GradeBand("G2", "小学中段", "Primary Middle", "小学 3–4 年级", 400),
    GradeBand("G3", "小学高段", "Primary Upper", "小学 5–6 年级", 1500),
    GradeBand("G4", "初中", "Junior High", "初中 7–9 年级", 1800),
    GradeBand("G5", "高中", "Senior High", "高中 10–12 年级", 2400),
    GradeBand("G6", "大学基础", "College Core", "大学基础 / 四六级核心", 3500),
    GradeBand("G7", "学术与专业拓展", "Academic & Specialized", "高阶 / 学术 / 专业拓展", 5753),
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


def difficulty_level(gai: float) -> int:
    """把 GAI 映射到稳定的 L1–L7 绝对难度层。"""
    for idx, cut in enumerate(LEVEL_CUTS, start=1):
        if gai < cut:
            return idx
    return 7


def _normal_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def gai_level_posterior(gai: float, sigma: float = 2.0) -> Dict[str, float]:
    """GAI 软归属：把点估计 GAI 视作带测量噪声 N(gai, sigma^2) 的连续量，
    返回 L1–L7 各绝对难度层的概率（和为 1）。用于选词/组卷时表达边界不确定性，
    不做“伪精确”的硬切段。默认 sigma=2.0 对应诊断报告中单切点 ±2 的边界带。
    """
    if sigma <= 0:
        lv = difficulty_level(float(gai))
        return {f"L{i}": (1.0 if i == lv else 0.0) for i in range(1, 8)}
    cuts = [float("-inf"), *LEVEL_CUTS, float("inf")]
    raw = [_normal_cdf((cuts[idx + 1] - gai) / sigma) - _normal_cdf((cuts[idx] - gai) / sigma) for idx in range(7)]
    raw = [max(0.0, x) for x in raw]
    total = sum(raw) or 1.0
    probs = {f"L{idx + 1}": round(x / total, 6) for idx, x in enumerate(raw)}
    # 消除舍入误差，保证非负且和为 1
    probs["L7"] = round(max(0.0, 1.0 - sum(v for k, v in probs.items() if k != "L7")), 6)
    return probs


def content_band_floor(flag: str) -> int:
    """内容敏感词的最低学段地板：high→G5，medium→G4；只是默认过滤。"""
    f = (flag or "none").strip().lower()
    if f == "high":
        return 5
    if f == "medium":
        return 4
    return 1


def evidence_band_floor(row: Mapping[str, Any]) -> int:
    """v1.37 词频证据地板：短文本单次出现的补充词最低进入 G6。

    只影响 ``frequency_evidence == 'supplemental_corpus'`` 的词；它们的 zipf 是
    在 53 篇原创现代语料上强收缩得到的 medium 证据，不应被解释为“适合初中/高中”。
    G1/G2 儿童池由独立适龄硬过滤决定，不在此处重复约束。
    """
    if str(row.get("frequency_evidence", "")).strip().lower() == "supplemental_corpus":
        return SUPPLEMENTAL_GRADE_FLOOR
    return 1


def _set_band(r: Dict[str, Any], code: str, rank: int) -> None:
    band = GRADE_BY_CODE[code]
    r["grade_band"] = band.code
    r["grade_band_zh"] = band.name_zh
    r["grade_band_en"] = band.name_en
    r["grade_span"] = band.span
    r["grade_rank"] = rank


def _assign_quota_bands(work: List[Dict[str, Any]], quotas: Optional[Any]) -> List[Dict[str, Any]]:
    """旧版固定配额切段：仅用于显式 quotas 兼容模式与测试。"""
    n = len(work)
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
        for pos in range(cursor, cursor + take):
            _set_band(work[order[pos]], GRADE_BANDS[band_idx].code, pos + 1)
        cursor += take
        values[band_idx] = max(0, values[band_idx] - take)
        band_idx += 1
        if band_idx >= len(GRADE_BANDS) and cursor < n:
            for pos in range(cursor, n):
                _set_band(work[order[pos]], GRADE_BANDS[-1].code, pos + 1)
            break
    return work


def _child_selection(work: List[Dict[str, Any]]) -> tuple[List[int], List[int]]:
    """从儿童池中均衡选取 G1 / G2（各至多 400；不足 800 时均分）。

    v1.36 起：
    - 先收集全部 child_tier<3 的候选，再按``child_pool``既定顺序（tier →
      child_score → GAI）切成两段，G1/G2 尽量各占一半；
    - 当儿童池达到 800（v1.36 实测 800）时，G1=400、G2=400；
    - 若未来池子不足 800，也不让 G1 先吃满、G2 只剩零头，而是均分；
    - tier 3 通用高频词仍不进入低龄带；不足部分宁缺毋滥，交给 G3+。
    """
    pool = child_pool(work)
    by_word = {str(r.get("word", "")).lower(): i for i, r in enumerate(work)}
    order: List[int] = []
    used: set[int] = set()
    for cand in pool:
        if int(cand.get("child_tier", 3)) >= 3:
            continue
        idx = by_word.get(str(cand.get("word", "")).lower())
        if idx is None or idx in used:
            continue
        order.append(idx)
        used.add(idx)
    total = len(order)
    g1_cap = min(400, (total + 1) // 2)
    g2_cap = min(400, total - g1_cap)
    g1 = order[:g1_cap]
    g2 = order[g1_cap:g1_cap + g2_cap]
    return g1, g2


def assign_grade_bands(rows: Sequence[Mapping[str, Any]], quotas: Optional[Any] = None) -> List[Dict[str, Any]]:
    """把词条分配到 G1–G7（保留输入顺序返回）。

    默认模式（v1.18）：
    - G1/G2：从儿童适龄池按 tier/儿童分/GAI 选 400/800 词；
    - G3：剩余词中 level L1–L3 的衔接层；
    - G4–G7：按绝对 GAI level，并应用内容敏感最低学段地板（medium→G4，high→G5）；
    - 每个词同时有稳定 ``level``（L1–L7），不随词库扩容漂移。

    显式传入 ``quotas`` 时保留旧版固定配额切段，仅用于兼容调用。
    """
    work = [dict(r) for r in rows]
    if not work:
        return []
    for r in work:
        if "gai" not in r or str(r.get("gai", "")).strip() == "":
            r["gai"] = f"{compute_gai(r)['gai']:.1f}"
        if not r.get("content_flag"):
            r["content_flag"] = sensitivity_flag(str(r.get("word", "")))
        level = difficulty_level(_float(r.get("gai"), 50.0) or 50.0)
        r["level"] = f"L{level}"
        r["level_label_zh"] = LEVEL_LABELS[level][1]
        r["level_label_en"] = LEVEL_LABELS[level][2]

    if quotas is not None:
        return _assign_quota_bands(work, quotas)

    g1_idx, g2_idx = _child_selection(work)
    assigned: set[int] = set()
    for rank, idx in enumerate(g1_idx, start=1):
        _set_band(work[idx], "G1", rank)
        assigned.add(idx)
    for rank, idx in enumerate(g2_idx, start=1):
        _set_band(work[idx], "G2", rank)
        assigned.add(idx)

    buckets: Dict[str, List[int]] = {b.code: [] for b in GRADE_BANDS}
    for i, r in enumerate(work):
        if i in assigned:
            continue
        lvl = difficulty_level(_float(r.get("gai"), 50.0) or 50.0)
        band_idx = 3 if lvl <= 3 else lvl
        band_idx = max(band_idx, content_band_floor(str(r.get("content_flag", "none"))))
        band_idx = max(band_idx, evidence_band_floor(r))
        band_idx = min(7, band_idx)
        buckets[GRADE_BANDS[band_idx - 1].code].append(i)
    for code in ("G3", "G4", "G5", "G6", "G7"):
        items = buckets[code]
        # v1.38：同一学段内按「先非敏感、再 level、再 GAI 从易到难」排序，
        # 使 grade_rank=1 表示该学段内最应先学的词；同时把因内容地板被
        # 强制留在地板带的敏感词排到同带末尾，避免学段预设优先选到它们。
        items.sort(
            key=lambda i: (
                1 if str(work[i].get("content_flag", "none")).strip().lower() in ("high", "medium") else 0,
                difficulty_level(_float(work[i].get("gai"), 100.0) or 100.0),
                float(work[i].get("gai", 100.0) or 100.0),
                -(_float(work[i].get("zipf"), 0.0) or 0.0),
                str(work[i].get("word", "")),
            )
        )
        for rank, idx in enumerate(items, start=1):
            _set_band(work[idx], code, rank)
    return work


def enrich_rows(rows: Sequence[Mapping[str, Any]], quotas: Optional[Any] = None) -> List[Dict[str, Any]]:
    """为词库行补充 GAI、学段、稳定 level、儿童适龄信息、lemma 与多词性。"""
    all_words = {str(r.get("word", "")).strip().lower() for r in rows}
    structure = classify_lexicon(rows)
    enriched: List[Dict[str, Any]] = []
    for source in rows:
        r = dict(source)
        word = str(r.get("word", "")).strip().lower()
        info = compute_gai(r)
        r["gai"] = f"{info['gai']:.1f}"
        r["gai_ease"] = f"{info['ease']:.4f}"
        r["gai_missing"] = ",".join(info["missing"])
        r["gai_margin"] = f"{min(abs(float(info['gai']) - cut) for cut in LEVEL_CUTS):.1f}"
        l2 = zh_l2_load(str(r.get("ipa", "")), word)
        r["l2_zh_load"] = f"{float(l2['zh_load']):.1f}"
        theme = theme_for_word(word)
        r["theme"] = theme
        r["content_flag"] = sensitivity_flag(word)
        # 词库中的每一行本身就是词元条目；lemma_id 保留稳定 ID。
        r["lemma_id"] = word
        s_info = structure.get(word) or {
            "entry_type": "base", "lemma": word, "word_family_id": word,
            "family_method": "base", "family_size": "1",
        }
        r["entry_type"] = s_info["entry_type"]
        r["word_family_id"] = s_info["word_family_id"]
        r["family_method"] = s_info["family_method"]
        r["family_size"] = s_info["family_size"]
        # 独立 lemma 字段：人工高置信映射优先；其次屈折标量还原；派生词 lemma 为自身。
        lemma = LEMMA_OVERRIDES.get(word, s_info["lemma"])
        r["lemma"] = lemma if lemma in all_words else word
        r["pos_secondary"] = secondary_pos_for(word, str(r.get("pos", "")))
        # v1.22 可审计元数据（估计列不并入 CGF-1.4 现有校准输入）
        reg = infer_register(word, str(r.get("pos", "")), float(r.get("zipf", 0) or 0), theme, str(r.get("register", "")))
        r.update(reg)
        th = infer_themes(word, theme, s_info["word_family_id"])
        r.update(th)
        op = estimate_opacity(word, str(r.get("pos", "")), str(reg.get("register_est", "")))
        r.update(op)
        child = child_suitability(r)
        r["child_eligible"] = "1" if child["eligible"] else "0"
        r["child_tier"] = str(child["tier"])
        r["child_score"] = f"{child['score']:.4f}"
        r["child_reasons"] = ",".join(child["reasons"])
        enriched.append(r)
    return assign_grade_bands(enriched, quotas=quotas)


def curriculum_priority(row: Mapping[str, Any]) -> float:
    """v1.40 课程优先分：词频为主、GAI 轻微惩罚。

    仅用于初高中累计预设从 G3–G5 中补足选词，不改变 G1–G7 难度带或 CJI/GAI。
    """
    zipf = _float(row.get("zipf"), 0.0) or 0.0
    gai = _float(row.get("gai"), 100.0) or 100.0
    return zipf - CURRICULUM_PRIORITY_ALPHA * gai


def select_school_preset(
    rows: Sequence[Mapping[str, Any]],
    preset: str = "primary_core",
) -> List[Dict[str, Any]]:
    """按学段预设的累计上限选词（不复制任何官方词表）。

    v1.40 两种选词模式：
    - ``child_first``（小学 500/800）：按 G1→G2 的 ``grade_rank`` 截取，
      保持儿童适龄词表的稳定性；
    - ``curriculum_priority``（初中及以上）：锁定全部 G1+G2（800 词），
      再从 G3–G7 非敏感词中按 ``zipf − α×GAI`` 从高到低补足（v1.42 α=0，
      即词频优先，GAI 仅作同频排序；v1.49 起候选池含 G6/G7 高频词），
      使“高频常用词”优先于“难度低但生僻”的词进入核心累计档。
    """
    key = (preset or "").strip().lower()
    if key not in SCHOOL_PRESETS:
        raise KeyError(f"未知学段预设：{preset!r}（可选：{', '.join(SCHOOL_PRESETS)}）")
    cfg = SCHOOL_PRESETS[key]
    target = int(cfg["target"])
    max_band = str(cfg.get("max_band", "G7")).upper()
    max_idx = BAND_ORDER.get(max_band, 7)
    exclude = set(cfg.get("exclude_flags") or set())
    order = {b.code: i for i, b in enumerate(GRADE_BANDS, start=1)}
    eligible = [
        dict(r) for r in rows
        if order.get(str(r.get("grade_band", "")).strip().upper(), 99) <= max_idx
        and str(r.get("content_flag", "none")).strip().lower() not in exclude
    ]
    mode = str(cfg.get("selection_mode", "child_first"))
    if mode == "curriculum_priority":
        locked = [r for r in eligible if str(r.get("grade_band", "")).strip().upper() in ("G1", "G2")]
        locked.sort(
            key=lambda r: (
                order.get(str(r.get("grade_band", "")).strip().upper(), 99),
                int(str(r.get("grade_rank", "999999")).strip()) if str(r.get("grade_rank", "")).strip().isdigit() else 999999,
                float(r.get("gai", 100.0) or 100.0),
                str(r.get("word", "")),
            )
        )
        pool = [r for r in eligible if str(r.get("grade_band", "")).strip().upper() in ("G3", "G4", "G5", "G6", "G7")]
        pool.sort(
            key=lambda r: (
                -curriculum_priority(r),
                float(r.get("gai", 100.0) or 100.0),
                -(_float(r.get("zipf"), 0.0) or 0.0),
                str(r.get("word", "")),
            )
        )
        need = max(0, target - len(locked))
        return (locked + pool[:need])[:target]
    eligible.sort(
        key=lambda r: (
            order.get(str(r.get("grade_band", "")).strip().upper(), 99),
            int(str(r.get("grade_rank", "999999")).strip() or 999999) if str(r.get("grade_rank", "")).strip().isdigit() else 999999,
            float(r.get("gai", 100.0) or 100.0),
            str(r.get("word", "")),
        )
    )
    return eligible[:target]


def grade_summary(rows: Sequence[Mapping[str, Any]]) -> Dict[str, Any]:
    counts = {b.code: 0 for b in GRADE_BANDS}
    level_counts = {f"L{i}": 0 for i in range(1, 8)}
    gai_values: List[float] = []
    for r in rows:
        code = str(r.get("grade_band", "")).strip()
        if code in counts:
            counts[code] += 1
        lv = str(r.get("level", "")).strip()
        if lv in level_counts:
            level_counts[lv] += 1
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
        "level_counts": level_counts,
        "level_cuts": list(LEVEL_CUTS),
        "school_presets": {
            k: {"label": v["label"], "target": v["target"], "max_band": v["max_band"], "selection_mode": v.get("selection_mode", "child_first"), "reference": v.get("reference", "")}
            for k, v in SCHOOL_PRESETS.items()
        },
        "gai_mean": round(sum(gai_values) / len(gai_values), 2) if gai_values else None,
        "gai_min": round(min(gai_values), 1) if gai_values else None,
        "gai_max": round(max(gai_values), 1) if gai_values else None,
        "gai_margin_lt_2": sum(
            1 for r in rows if _float(r.get("gai_margin"), 99.0) is not None and float(r.get("gai_margin") or 99.0) < 2.0
        ),
        "gai_margin_lt_1": sum(
            1 for r in rows if _float(r.get("gai_margin"), 99.0) is not None and float(r.get("gai_margin") or 99.0) < 1.0
        ),
        "content_flags": {
            k: sum(1 for r in rows if str(r.get("content_flag", "none")) == k)
            for k in ("none", "medium", "high")
        },
        "note": "G1–G7 是原创学段适配带，不是任何官方课标或教材的官方对应；需用教师评定与学生数据校准。level 是绝对 GAI 难度层，稳定不随词库扩容漂移。",
    }


def band_for(code: str) -> GradeBand:
    key = (code or "").strip().upper()
    if key not in GRADE_BY_CODE:
        raise KeyError(f"未知学段：{code!r}（可选：{', '.join(GRADE_BY_CODE)}）")
    return GRADE_BY_CODE[key]