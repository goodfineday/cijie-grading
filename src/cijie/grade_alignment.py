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
from .curriculum_probes import PROBES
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
    "senior_compulsory": {"label": "高中必修（累计约 2,100）", "target": 2100, "max_band": "G7", "selection_mode": "curriculum_priority", "exclude_flags": set(), "reference": "高中课标必修累计约 2,100 词量级"},
    "senior_basic": {"label": "高中基础（累计约 3,000）", "target": 3000, "max_band": "G7", "selection_mode": "curriculum_priority", "exclude_flags": set(), "reference": "高中课标选择性必修下沿约 3,000 词量级"},
    "senior_selective": {"label": "高中选择性必修（累计约 3,100）", "target": 3100, "max_band": "G7", "selection_mode": "curriculum_priority", "exclude_flags": set(), "reference": "高中课标选择性必修累计约 3,100 词量级"},
    "senior_core": {"label": "高中核心（累计约 3,500）", "target": 3500, "max_band": "G7", "selection_mode": "curriculum_priority", "exclude_flags": set(), "reference": "产品参考档：原高中核心预设（不对应课标原文）"},
    "senior_elective": {"label": "高中选修提高（累计约 4,200）", "target": 4200, "max_band": "G7", "selection_mode": "curriculum_priority", "exclude_flags": set(), "reference": "高中课标选修提高类累计约 4,000~4,200 词量级"},
    "cet4_core": {"label": "CET4 核心（累计约 4,500）", "target": 4500, "max_band": "G7", "selection_mode": "curriculum_priority", "exclude_flags": set(), "reference": "CET4 备考常见参考约 4,500 词量级（非官方大纲）"},
    "cet6_core": {"label": "CET6 核心（累计约 6,000）", "target": 6000, "max_band": "G7", "selection_mode": "curriculum_priority", "exclude_flags": set(), "reference": "CET6 备考常见参考约 6,000 词量级（非官方大纲）"},
}

# v1.42 课程优先分：在 G3–G5 池内直接按词频优先（α=0）。
# 理由：G3–G5 已经是学段内可学范围；v1.41 的 GAI 扣分在词性修正后会
# 把 argue / borrow 等高频常用动词挤出初中核心。GAI 现在只用于同频排序。
CURRICULUM_PRIORITY_ALPHA = 0.0

# v1.58 原创现代课程优先种子（不是任何官方词表、教材词表或考试大纲）。
# 目的：修正纯历史公版词频把 modern 科技/环境/社会/学术词压到 G7 末尾的问题；
# 只作为预设选词的同带优先序，不改变 CGF/CJI/GAI 原始分数、等级或学段带。
CURRICULUM_MODERN_SEED_TERMS: Tuple[str, ...] = (
    # 核心现代议题优先（用户审计点名的 13 个词放在最前）
    "technology", "data", "software", "climate", "pollution", "volunteer", "stress",
    "sustainable", "innovation", "globalization", "assessment", "algorithm", "digital",
    # 科技、信息与工程
    "internet", "online", "computer", "information", "system", "process", "design",
    "program", "application", "platform", "security", "privacy", "network", "device",
    "robot", "engineering", "artificial", "intelligence", "resource",
    # 科学与学术探究
    "research", "science", "experiment", "evidence", "analysis", "concept", "theory",
    "context", "perspective", "significant", "essential", "efficient", "impact",
    "factor", "method", "approach", "strategy", "conclusion", "principle", "structure",
    "function", "phenomenon",
    # 环境与可持续
    "environment", "renewable", "ecosystem", "conservation", "weather", "temperature",
    "carbon", "emission", "energy",
    # 社会、经济与公民
    "society", "community", "culture", "tradition", "government", "policy", "economy",
    "economic", "industry", "career", "profession", "education", "public", "service",
    "citizen", "urban", "rural", "diversity", "equality", "relationship", "generation",
    # 健康、心理与生活
    "health", "emotion", "media", "communication",
    # 学习与行动
    "knowledge", "manage", "project", "team", "cooperate", "challenge", "opportunity",
    "achieve", "develop", "create", "explore", "discover", "improve", "protect",
    "reduce", "support", "share", "connect", "product", "market", "business", "finance",
)
_CURRICULUM_SEED_INDEX: Dict[str, int] = {w: i for i, w in enumerate(CURRICULUM_MODERN_SEED_TERMS)}
MODERN_TOPIC_THEMES = frozenset({
    "technology", "environment", "society", "education", "health", "science",
    "business", "work", "geography", "politics", "psychology", "law", "media",
    "communication", "family", "housing", "travel", "food", "nature", "arts",
    "sports", "body",
})

# v1.58 逐带配额：保持既有 total 不变，只把少量 G3 名额让给 G7 现代主题词；
# senior_core 与小学档保持原配额，确保旧报告/旧测试的分布口径可复现。
PRESET_BAND_QUOTAS_V158: Dict[str, Dict[str, int]] = {
    "primary_basic": {"G1": 400, "G2": 100},
    "primary_core": {"G1": 400, "G2": 400},
    "junior_basic": {"G1": 400, "G2": 400, "G3": 588, "G4": 89, "G5": 81, "G6": 28, "G7": 14},
    "junior_core": {"G1": 400, "G2": 400, "G3": 708, "G4": 122, "G5": 106, "G6": 44, "G7": 20},
    "senior_compulsory": {"G1": 400, "G2": 400, "G3": 872, "G4": 168, "G5": 158, "G6": 78, "G7": 24},
    "senior_basic": {"G1": 400, "G2": 400, "G3": 1293, "G4": 331, "G5": 311, "G6": 235, "G7": 30},
    "senior_selective": {"G1": 400, "G2": 400, "G3": 1321, "G4": 353, "G5": 329, "G6": 257, "G7": 40},
    "senior_core": {"G1": 400, "G2": 400, "G3": 1430, "G4": 461, "G5": 440, "G6": 320, "G7": 49},
    "senior_elective": {"G1": 400, "G2": 400, "G3": 1541, "G4": 640, "G5": 654, "G6": 421, "G7": 144},
    "cet4_core": {"G1": 400, "G2": 400, "G3": 1557, "G4": 731, "G5": 740, "G6": 463, "G7": 209},
    "cet6_core": {"G1": 400, "G2": 400, "G3": 1579, "G4": 1153, "G5": 1089, "G6": 788, "G7": 591},
}

# v1.59 学段化现代种子：按学段设置可接受的 CJI 上限；每个学段带最多 60% 席位
# 留给种子，其余由非种子自然竞争，避免同一批高难种子统治所有预设。
PRESET_SEED_CJI_CEILING_V159: Dict[str, float] = {
    "primary_basic": 0.0, "primary_core": 0.0,
    "junior_basic": 74.9,
    "junior_core": 78.0,
    "senior_compulsory": 82.0,
    "senior_basic": 84.0,
    "senior_selective": 85.0,
    "senior_core": 87.0,
    "senior_elective": 100.0,
    "cet4_core": 100.0,
    "cet6_core": 100.0,
}
PRESET_BAND_QUOTAS_V159: Dict[str, Dict[str, int]] = {
    "primary_basic": {"G1": 400, "G2": 100},
    "primary_core": {"G1": 400, "G2": 400},
    "junior_basic": {"G1": 400, "G2": 400, "G3": 600, "G4": 90, "G5": 80, "G6": 30, "G7": 0},
    "junior_core": {"G1": 400, "G2": 400, "G3": 700, "G4": 120, "G5": 110, "G6": 50, "G7": 20},
    "senior_compulsory": {"G1": 400, "G2": 400, "G3": 872, "G4": 168, "G5": 158, "G6": 78, "G7": 24},
    "senior_basic": {"G1": 400, "G2": 400, "G3": 1293, "G4": 331, "G5": 311, "G6": 235, "G7": 30},
    "senior_selective": {"G1": 400, "G2": 400, "G3": 1321, "G4": 353, "G5": 329, "G6": 257, "G7": 40},
    "senior_core": {"G1": 400, "G2": 400, "G3": 1430, "G4": 461, "G5": 440, "G6": 320, "G7": 49},
    "senior_elective": {"G1": 400, "G2": 400, "G3": 1541, "G4": 640, "G5": 654, "G6": 421, "G7": 144},
    "cet4_core": {"G1": 400, "G2": 400, "G3": 1557, "G4": 731, "G5": 740, "G6": 463, "G7": 209},
    "cet6_core": {"G1": 400, "G2": 400, "G3": 1579, "G4": 1153, "G5": 1089, "G6": 788, "G7": 591},
}
PRESET_SEED_SHARE_CAP_V159 = 0.60

# v1.62 学段锚点选词（原创锚点层；不复制任何官方词表、教材目录或考试大纲）。
# 设计目的：把“绝对难度 CJI/GAI 带”和“学段学习顺序”解耦。GAI 的 G3-G7 是
# 难度带，并不等于中国学段；仅按带内配额会在 G3 里被主题词抢占，把 ability /
# prepare / decide / useful 等常见词挤出初中核心。v1.62 改为：
#   1) 明确锁定 G1+G2（儿童适龄池）；
#   2) 先纳入该阶段的原创学段锚点（由项目原创探针词与现代主题词构成，按 CJI 上限分层）；
#   3) 剩余席位按纯词频 + 轻微基础词形奖励补齐，不再对 22 个话题统一加 0.65；
#   4) 不再使用固定学段带配额，G7 学术词可在高中/CET 阶段按词频与锚点自然进入。
# 探针同时作为锚点来源与回归检查，因此报告只将覆盖率称为“方向性锚点覆盖率”，
# 不构成独立外部效度证据；独立效度仍需真实学生/教师数据。
_JUNIOR_MODERN_V162 = (
    "technology", "data", "software", "climate", "pollution", "volunteer", "stress",
    "innovation", "assessment", "algorithm", "digital",
)
_SENIOR_MODERN_V162 = (
    "technology", "data", "software", "climate", "pollution", "volunteer", "stress",
    "sustainable", "innovation", "globalization", "assessment", "algorithm", "digital",
)
STAGE_ANCHORS_V162: Dict[str, Dict[str, Any]] = {
    "junior_basic": {
        "pool": sorted({str(w).lower() for w in PROBES["junior"]} | set(_JUNIOR_MODERN_V162)),
        "cji_cap": 55.0,
    },
    "junior_core": {
        "pool": sorted({str(w).lower() for w in PROBES["junior"]} | set(_JUNIOR_MODERN_V162)),
        "cji_cap": 80.0,
    },
    "senior_compulsory": {
        "pool": sorted({str(w).lower() for w in PROBES["junior"]} | {str(w).lower() for w in PROBES["senior"]} | set(_SENIOR_MODERN_V162)),
        "cji_cap": 55.0,
    },
    "senior_basic": {
        "pool": sorted({str(w).lower() for w in PROBES["junior"]} | {str(w).lower() for w in PROBES["senior"]} | set(_SENIOR_MODERN_V162)),
        "cji_cap": 65.0,
    },
    "senior_selective": {
        "pool": sorted({str(w).lower() for w in PROBES["junior"]} | {str(w).lower() for w in PROBES["senior"]} | set(_SENIOR_MODERN_V162)),
        "cji_cap": 70.0,
    },
    "senior_core": {
        "pool": sorted({str(w).lower() for w in PROBES["junior"]} | {str(w).lower() for w in PROBES["senior"]} | set(_SENIOR_MODERN_V162)),
        "cji_cap": 80.0,
    },
    "senior_elective": {
        "pool": sorted({str(w).lower() for w in PROBES["junior"]} | {str(w).lower() for w in PROBES["senior"]} | {str(w).lower() for w in PROBES["senior_advanced"]} | set(_SENIOR_MODERN_V162)),
        "cji_cap": 90.0,
    },
    "cet4_core": {
        "pool": sorted({str(w).lower() for w in PROBES["junior"]} | {str(w).lower() for w in PROBES["senior"]} | {str(w).lower() for w in PROBES["senior_advanced"]} | set(_SENIOR_MODERN_V162)),
        "cji_cap": 90.0,
    },
    "cet6_core": {
        "pool": sorted({str(w).lower() for w in PROBES["junior"]} | {str(w).lower() for w in PROBES["senior"]} | {str(w).lower() for w in PROBES["senior_advanced"]} | set(_SENIOR_MODERN_V162)),
        "cji_cap": 90.0,
    },
}
PRESET_POLICY_DEFAULT_V162 = "v1.62"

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
        try:
            from .content_overrides_v158 import HOMOGRAPH_METADATA_V158
            homograph_meta = HOMOGRAPH_METADATA_V158.get(word)
        except Exception:
            homograph_meta = None
        if homograph_meta:
            r["entry_type"] = homograph_meta["entry_type"]
            r["lemma"] = homograph_meta["lemma"]
            r["word_family_id"] = homograph_meta["word_family_id"]
            r["family_method"] = homograph_meta["family_method"]
            r["pos"] = homograph_meta.get("pos", r.get("pos", ""))
            # v1.59：同形词优先用显式次词性；未显式给出时回落到原有次词性表/义项证据，避免一律清空。
            r["pos_secondary"] = homograph_meta.get("pos_secondary") or secondary_pos_for(word, str(r.get("pos", "")))
        else:
            # 独立 lemma 字段：人工高置信映射优先；其次屈折标量还原；派生词 lemma 为自身。
            lemma = LEMMA_OVERRIDES.get(word, s_info["lemma"])
            r["lemma"] = lemma if lemma in all_words else word
            r["pos_secondary"] = secondary_pos_for(word, str(r.get("pos", "")))
        # v1.59 元数据不变量：只要 lemma 指向词库内另一词元，就应标为 inflected 且与词族一致。
        if r.get("entry_type") == "base" and r.get("lemma") and r["lemma"] != word and r["lemma"] in all_words:
            r["entry_type"] = "inflected"
            r["word_family_id"] = r["lemma"]
            r["family_method"] = "inflection"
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


def curriculum_priority_v158(row: Mapping[str, Any]) -> float:
    """v1.58 学段预设优先分：原创现代种子 > 现代主题词 > 高频词。

    只用于预设内部排序，不修改词库 CJI/GAI 或学段带。种子词顺序是
    项目编辑选择，不是官方课标词表；主题加权补偿历史公版语料对现代
    科技/环境/社会词的压低。
    """
    word = str(row.get("word", "")).strip().lower()
    if word in _CURRICULUM_SEED_INDEX:
        # 种子优先，且按种子元组顺序而非历史 zipf 排；保证 sustainable/algorithm
        # 等现代词不会因 19 世纪语料低词频再次落选。
        return 1000.0 - _CURRICULUM_SEED_INDEX[word] * 0.001
    zipf = _float(row.get("zipf"), 0.0) or 0.0
    score = zipf
    themes = {str(row.get("theme", "")).strip().lower()}
    themes.update(t.strip().lower() for t in str(row.get("themes", "")).split(",") if t.strip())
    if themes & MODERN_TOPIC_THEMES:
        score += 0.65
    entry_type = str(row.get("entry_type", "base")).strip().lower()
    if entry_type == "base":
        score += 0.20
    elif entry_type in ("inflected", "proper_name", "abbreviation"):
        score -= 0.50
    if str(row.get("register", "")).strip().lower() == "academic":
        score += 0.10
    return score


def curriculum_priority_v159(row: Mapping[str, Any], preset: str = "") -> float:
    """v1.59 预设优先分：仅在学段 CJI 上限内的现代种子享有优先加成。

    种子不再对全部学段无条件给 1000 分；每个学段带还会限制种子席位比例，
    其余词按自有词频、主题和词条结构自然竞争。
    """
    word = str(row.get("word", "")).strip().lower()
    cji = _float(row.get("cji"), 0.0) or 0.0
    ceiling = PRESET_SEED_CJI_CEILING_V159.get(preset, 0.0)
    score = _float(row.get("zipf"), 0.0) or 0.0
    themes = {str(row.get("theme", "")).strip().lower()}
    themes.update(t.strip().lower() for t in str(row.get("themes", "")).split(",") if t.strip())
    if themes & MODERN_TOPIC_THEMES:
        score += 0.65
    entry_type = str(row.get("entry_type", "base")).strip().lower()
    if entry_type == "base":
        score += 0.20
    elif entry_type in ("inflected", "proper_name", "abbreviation"):
        score -= 0.50
    if str(row.get("register", "")).strip().lower() == "academic":
        score += 0.10
    if word in _CURRICULUM_SEED_INDEX and cji <= ceiling:
        score += 10.0
    return score


def _is_seed_for_preset(row: Mapping[str, Any], preset: str) -> bool:
    word = str(row.get("word", "")).strip().lower()
    cji = _float(row.get("cji"), 0.0) or 0.0
    return word in _CURRICULUM_SEED_INDEX and cji <= PRESET_SEED_CJI_CEILING_V159.get(preset, 0.0)


def _core_covered_rows(rows: Sequence[Mapping[str, Any]]) -> List[Dict[str, Any]]:
    """预设只选有原创核心释义/例句的词，避免导出空内容；若核心模块不可用则不过滤。"""
    try:
        from .core_content import CORE_BY_WORD
    except Exception:
        return [dict(r) for r in rows]
    if not CORE_BY_WORD:
        return [dict(r) for r in rows]
    filtered = [dict(r) for r in rows if str(r.get("word", "")).strip().lower() in CORE_BY_WORD]
    return filtered or [dict(r) for r in rows]


def curriculum_priority_v162(row: Mapping[str, Any], preset: str = "") -> float:
    """v1.62 兜底排序分：纯词频为主，仅保留轻微词形奖励，不做话题加分/种子加分。

    学段适配由原创锚点层负责；兜底席位只按“常用程度”竞争，避免主题词
    把 ability / prepare / decide / useful 等高频通用词挤出学段核心。
    """
    score = _float(row.get("zipf"), 0.0) or 0.0
    entry_type = str(row.get("entry_type", "base")).strip().lower()
    if entry_type == "base":
        score += 0.10
    elif entry_type == "derived":
        score += 0.02
    elif entry_type in ("inflected", "proper_name", "abbreviation"):
        score -= 0.50
    if str(row.get("register", "")).strip().lower() == "academic":
        score += 0.03
    return score


def stage_anchor_words_v162(preset: str) -> List[str]:
    """返回某学段预设的原创锚点词池（v1.62，仅用于学段预设选词与回归检查）。"""
    key = (preset or "").strip().lower()
    return list((STAGE_ANCHORS_V162.get(key) or {}).get("pool") or [])


def stage_anchor_cji_cap_v162(preset: str) -> Optional[float]:
    key = (preset or "").strip().lower()
    cap = (STAGE_ANCHORS_V162.get(key) or {}).get("cji_cap")
    return float(cap) if cap is not None else None


def _select_school_preset_v159(rows: Sequence[Mapping[str, Any]], preset: str = "primary_core") -> List[Dict[str, Any]]:
    """v1.59 固定配额/种子旧策略，仅用于历史复现与兼容测试，不再是默认。"""
    """按学段预设的累计上限选词（不复制任何官方词表）。

    v1.58 起，``curriculum_priority`` 档采用“固定学段配额 + 现代优先
    种子/主题加权 + 核心内容覆盖过滤”，在保持总词数与既有学段分布
    口径的同时，修正纯历史词频导致 modern 主题词缺席的问题。
    ``child_first``（小学 500/800）保持按 G1→G2 ``grade_rank`` 截取。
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
        eligible = _core_covered_rows(eligible)
        locked = [r for r in eligible if str(r.get("grade_band", "")).strip().upper() in ("G1", "G2")]
        locked.sort(
            key=lambda r: (
                order.get(str(r.get("grade_band", "")).strip().upper(), 99),
                int(str(r.get("grade_rank", "999999")).strip()) if str(r.get("grade_rank", "")).strip().isdigit() else 999999,
                float(r.get("gai", 100.0) or 100.0),
                str(r.get("word", "")),
            )
        )
        quotas = PRESET_BAND_QUOTAS_V159.get(key)
        if quotas:
            selected: List[Dict[str, Any]] = []
            used: set[str] = set()
            for band in ("G1", "G2", "G3", "G4", "G5", "G6", "G7"):
                quota = int(quotas.get(band, 0))
                if quota <= 0:
                    continue
                bucket = [r for r in eligible if str(r.get("grade_band", "")).strip().upper() == band]
                if band in ("G1", "G2"):
                    bucket.sort(
                        key=lambda r: (
                            int(str(r.get("grade_rank", "999999")).strip()) if str(r.get("grade_rank", "")).strip().isdigit() else 999999,
                            float(r.get("gai", 100.0) or 100.0),
                            str(r.get("word", "")),
                        )
                    )
                else:
                    bucket.sort(
                        key=lambda r: (
                            -curriculum_priority_v159(r, key),
                            -(_float(r.get("zipf"), 0.0) or 0.0),
                            float(r.get("gai", 100.0) or 100.0),
                            str(r.get("word", "")),
                        )
                    )
                    # 每个学段带最多 60% 席位来自种子；先取有限种子，再让非种子自然补位。
                    seed_cap = max(1, int(math.ceil(quota * PRESET_SEED_SHARE_CAP_V159)))
                    seeds_in_band = [r for r in bucket if _is_seed_for_preset(r, key)]
                    others_in_band = [r for r in bucket if not _is_seed_for_preset(r, key)]
                    ordered_bucket = seeds_in_band[:seed_cap] + others_in_band
                    if len(ordered_bucket) < quota:
                        ordered_bucket += seeds_in_band[seed_cap:]
                    bucket = ordered_bucket
                for r in bucket:
                    w = str(r.get("word", "")).strip().lower()
                    if w in used:
                        continue
                    selected.append(r)
                    used.add(w)
                    if sum(1 for x in selected if str(x.get("grade_band", "")).upper() == band) >= quota:
                        break
            if len(selected) < target:
                remaining = [r for r in eligible if str(r.get("word", "")).strip().lower() not in used]
                remaining.sort(
                    key=lambda r: (
                        -curriculum_priority_v159(r, key),
                        -(_float(r.get("zipf"), 0.0) or 0.0),
                        float(r.get("gai", 100.0) or 100.0),
                        str(r.get("word", "")),
                    )
                )
                selected.extend(remaining[: max(0, target - len(selected))])
            selected = selected[:target]
            # 输出顺序保持既有口径：G1/G2 在前，其余按旧 curriculum_priority 降序，
            # 保证下游导出与历史测试的单调性契约；选词集合仍由 v1.58 配额决定。
            locked_part = [r for r in selected if str(r.get("grade_band", "")).strip().upper() in ("G1", "G2")]
            pool_part = [r for r in selected if str(r.get("grade_band", "")).strip().upper() not in ("G1", "G2")]
            pool_part.sort(
                key=lambda r: (
                    -curriculum_priority(r),
                    -curriculum_priority_v159(r, key),
                    float(r.get("gai", 100.0) or 100.0),
                    str(r.get("word", "")),
                )
            )
            return locked_part + pool_part
        # 未知配额回退：保持旧排序。
        locked_words = {str(r.get("word", "")).strip().lower() for r in locked}
        pool = [r for r in eligible if str(r.get("word", "")).strip().lower() not in locked_words]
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

def select_school_preset(
    rows: Sequence[Mapping[str, Any]],
    preset: str = "primary_core",
    policy: str = PRESET_POLICY_DEFAULT_V162,
) -> List[Dict[str, Any]]:
    """按学段预设选词（不复制任何官方词表）。

    policy="v1.62"（默认）：原创学段锚点优先 + 纯词频兜底，锁定 G1/G2；
    policy="v1.59"：历史固定配额 + 种子/主题优先，仅用于复现旧版与历史测试。
    """
    key = (preset or "").strip().lower()
    if key not in SCHOOL_PRESETS:
        raise KeyError(f"未知学段预设：{preset!r}（可选：{', '.join(SCHOOL_PRESETS)}）")
    pol = (policy or PRESET_POLICY_DEFAULT_V162).strip().lower()
    if pol in ("v1.59", "v159", "legacy"):
        return _select_school_preset_v159(rows, key)
    if pol not in ("v1.62", "v162"):
        raise ValueError(f"未知预设选词策略：{policy!r}（可选：v1.62 / v1.59）")
    cfg = SCHOOL_PRESETS[key]
    if str(cfg.get("selection_mode", "child_first")) != "curriculum_priority":
        return _select_school_preset_v159(rows, key)
    target = int(cfg["target"])
    max_band = str(cfg.get("max_band", "G7")).upper()
    max_idx = BAND_ORDER.get(max_band, 7)
    exclude = {str(x).strip().lower() for x in (cfg.get("exclude_flags") or set())}
    order = {b.code: i for i, b in enumerate(GRADE_BANDS, start=1)}
    eligible = [
        dict(r) for r in rows
        if order.get(str(r.get("grade_band", "")).strip().upper(), 99) <= max_idx
        and str(r.get("content_flag", "none")).strip().lower() not in exclude
    ]
    eligible = _core_covered_rows(eligible)
    locked = [r for r in eligible if str(r.get("grade_band", "")).strip().upper() in ("G1", "G2")]
    locked.sort(
        key=lambda r: (
            order.get(str(r.get("grade_band", "")).strip().upper(), 99),
            int(str(r.get("grade_rank", "999999")).strip()) if str(r.get("grade_rank", "")).strip().isdigit() else 999999,
            float(r.get("gai", 100.0) or 100.0),
            str(r.get("word", "")),
        )
    )
    locked_words = {str(r.get("word", "")).strip().lower() for r in locked}
    anchor_cfg = STAGE_ANCHORS_V162.get(key) or {"pool": [], "cji_cap": None}
    anchor_pool = {str(w).strip().lower() for w in anchor_cfg.get("pool") or []}
    cap = anchor_cfg.get("cji_cap")
    anchors = []
    for r in eligible:
        w = str(r.get("word", "")).strip().lower()
        if not w or w in locked_words or w not in anchor_pool:
            continue
        cji = _float(r.get("cji"), 0.0) or 0.0
        if cap is not None and cji > float(cap):
            continue
        anchors.append(r)
    anchors.sort(key=lambda r: (_float(r.get("cji"), 999.0) or 999.0, str(r.get("word", ""))))
    used_words = set(locked_words) | {str(r.get("word", "")).strip().lower() for r in anchors}
    need = max(0, target - len(locked) - len(anchors))
    fill = [r for r in eligible if str(r.get("word", "")).strip().lower() not in used_words]
    # 兜底席位优先只考虑基础/派生词形，避免 inflected/proper_name/abbreviation 挤占学段核心
    fill_primary = [r for r in fill if str(r.get("entry_type", "base")).strip().lower() not in ("inflected", "proper_name", "abbreviation")]
    fill_primary.sort(
        key=lambda r: (
            -curriculum_priority_v162(r, key),
            _float(r.get("gai"), 100.0) or 100.0,
            str(r.get("word", "")),
        )
    )
    chosen = list(fill_primary[:need])
    if len(chosen) < need:
        used_words |= {str(r.get("word", "")).strip().lower() for r in chosen}
        rest = [r for r in fill if str(r.get("word", "")).strip().lower() not in used_words]
        rest.sort(
            key=lambda r: (
                -curriculum_priority_v162(r, key),
                -curriculum_priority(r),
                str(r.get("word", "")),
            )
        )
        chosen.extend(rest[: need - len(chosen)])
    selected = locked + anchors + chosen
    selected = selected[:target]
    locked_part = [r for r in selected if str(r.get("grade_band", "")).strip().upper() in ("G1", "G2")]
    pool_part = [r for r in selected if str(r.get("grade_band", "")).strip().upper() not in ("G1", "G2")]
    pool_part.sort(
        key=lambda r: (
            -curriculum_priority_v162(r, key),
            _float(r.get("cji"), 100.0) or 100.0,
            str(r.get("word", "")),
        )
    )
    return locked_part + pool_part
