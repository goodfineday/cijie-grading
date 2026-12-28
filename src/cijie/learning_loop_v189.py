# -*- coding: utf-8 -*-
"""词阶 CiJie v1.89 学段词量与课程连续性重排引擎。

本版只重排学习端课程路径，不改写主词库（15,753 词）、CGF-1.4 / GAI-1.2 算法、
冻结主内容库与 v1.87 及更早冻结 HTML。

核心设计：
- 六学段新词量：150 / 240 / 250 / 140 / 1020 / 1400 = 3,200 词；
- 每周新词：10 / 12 / 10 / 10 / 20 / 25；周数：15 / 20 / 25 / 14 / 51 / 56 = 181 周；
- 累计：150 → 390 → 640 → 780 → 1800 → 3200，分别落在小学 500–800、
  初中 1600–2000、高中 3000–3200 的课标量级区间内；
- 选词与项目已有 11 档累计预设统一口径：按 primary_core / junior_core /
  senior_core / senior_elective 的顺序选取，且排除功能词、数词、缩写、
  专名、屈折形式与高敏感内容词；
- 保留核心包 / 进阶包与每周词境读本、句型、句内填空、输出任务；
- 全部为项目原创或 AI 辅助原创（synthetic=true / human_review=false）。
"""
from __future__ import annotations

import copy
import re
from collections import Counter
from functools import lru_cache
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from . import __version__
from . import learning_loop_v184 as v184
from . import learning_loop_v185 as v185
from . import learning_loop_v186 as v186
from . import learning_loop_v187 as v187
from . import learning_loop_v188 as v188
from . import passages
from .grade_alignment import select_school_preset

COURSE_SCHEMA_V189 = "cijie-stage-course-v189-1.0"
COURSE_PACK_SCHEMA_V189 = "cijie-stage-course-pack-v189-1.0"
PACK_SCHEMA_V189 = "cijie-learning-pack-v189-1.0"
APP_SCHEMA_V189 = "cijie-learning-app-v189-1.0"
STATE_SCHEMA_V189 = "cijie-learning-state-v189-1.0"
INSIGHTS_SCHEMA_V189 = "cijie-learning-insights-v189-1.0"
STORAGE_SCHEMA_V189 = "cijie-storage-contract-v189-1.0"
PWA_SCHEMA_V189 = "cijie-pwa-contract-v189-1.0"
VOLUME_SCHEMA_V189 = "cijie-curriculum-volume-v189-1.0"

STAGE_ORDER_V189 = ("primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior")
TRACK_ORDER_V189 = ("core", "advanced")
WEEKLY_DAYS_V189 = 5

# 学段新词量与每周负载：按中国学生学段节奏重排，保持 3,200 总词量。
STAGE_SPECS_V189: Dict[str, Dict[str, Any]] = {
    "primary_low": {
        "name_zh": "小学低年级", "short_name": "小低", "total_words": 150,
        "core_words": 100, "advanced_words": 50, "week_words": 10,
        "core_weeks": 10, "advanced_weeks": 5, "weeks": 15, "daily_minutes": 10,
        "cefr_hint": "Pre-A1（参考）", "source_preset": "primary_core",
        "curriculum_range": "小学阶段（3–4 年级启航，不作达标要求）",
    },
    "primary_mid": {
        "name_zh": "小学中年级", "short_name": "小中", "total_words": 240,
        "core_words": 144, "advanced_words": 96, "week_words": 12,
        "core_weeks": 12, "advanced_weeks": 8, "weeks": 20, "daily_minutes": 12,
        "cefr_hint": "A1（参考）", "source_preset": "primary_core",
        "curriculum_range": "小学阶段（3–4 年级）",
    },
    "primary_high": {
        "name_zh": "小学高年级", "short_name": "小高", "total_words": 250,
        "core_words": 150, "advanced_words": 100, "week_words": 10,
        "core_weeks": 15, "advanced_weeks": 10, "weeks": 25, "daily_minutes": 15,
        "cefr_hint": "A1–A2（参考）", "source_preset": "primary_core + G3 衔接补充",
        "curriculum_range": "小学阶段（5–6 年级，累计 ≤800）",
    },
    "bridge": {
        "name_zh": "小初衔接", "short_name": "衔接", "total_words": 140,
        "core_words": 80, "advanced_words": 60, "week_words": 10,
        "core_weeks": 8, "advanced_weeks": 6, "weeks": 14, "daily_minutes": 15,
        "cefr_hint": "A2（参考）", "source_preset": "junior_core（G3–G4 衔接池）",
        "curriculum_range": "小学毕业至初中入学过渡（累计约 780）",
    },
    "junior": {
        "name_zh": "初中", "short_name": "初中", "total_words": 1020,
        "core_words": 600, "advanced_words": 420, "week_words": 20,
        "core_weeks": 30, "advanced_weeks": 21, "weeks": 51, "daily_minutes": 20,
        "cefr_hint": "A2–B1（参考）", "source_preset": "junior_core + senior_core（G3–G5 补充）",
        "curriculum_range": "初中 7–9 年级（累计 1,800）",
    },
    "senior": {
        "name_zh": "高中", "short_name": "高中", "total_words": 1400,
        "core_words": 700, "advanced_words": 700, "week_words": 25,
        "core_weeks": 28, "advanced_weeks": 28, "weeks": 56, "daily_minutes": 25,
        "cefr_hint": "B1–B2（参考）", "source_preset": "senior_core + senior_elective（28 词）",
        "curriculum_range": "高中必修与选择性必修（累计 3,200）",
    },
}

CUMULATIVE_TARGETS_V189 = {
    "primary_low": 150,
    "primary_mid": 390,
    "primary_high": 640,
    "bridge": 780,
    "junior": 1800,
    "senior": 3200,
}

CURRICULUM_BENCHMARKS_V189 = [
    {"key": "primary_2", "label": "义教课标 2022 二级（小学毕业）", "range": [500, 800],
     "note": "约 500 词 + 100~300 拓展词；本路径小学阶段累计 640 词。"},
    {"key": "junior_3plus", "label": "义教课标 2022 三级/三级+（初中毕业）", "range": [1600, 2000],
     "note": "约 1,600~1,800 词 + 拓展；本路径初中结束累计 1,800 词。"},
    {"key": "senior_selective", "label": "高中课标 2017 版 2020 修订 选择性必修", "range": [3000, 3200],
     "note": "必修 2,000~2,100，选择性必修 3,000~3,200；本路径高中结束累计 3,200 词。"},
    {"key": "senior_elective", "label": "高中课标选修提高类（参考）", "range": [4000, 4200],
     "note": "本路径不把选修提高词硬塞进高中核心；学有余力可沿 4,200 累计预设拓展。"},
]

# 功能词/数词/缩写等不进入“新词配额”，由每周句型与读本承担；避免用 they / seven / mr 充数。
_EXCLUDED_POS_V189 = frozenset({
    "art", "prep", "conj", "pron", "det", "num", "interj", "aux", "part", "modal", "abbr",
})
_EXCLUDED_ENTRY_TYPES_V189 = frozenset({"proper_name", "abbreviation", "inflected"})
_EXCLUDED_CONTENT_FLAGS_V189 = frozenset({"high", "medium"})
# 不占新词配额的封闭类副词/应答词/疑问词：由句型与读本承担
_EXCLUDED_CLOSED_CLASS_V189 = frozenset("""
not no yes now then there here too also only just very so as how when where why what who
which whose whom out up down off over again back still even ever never always often
sometimes usually please thanks thank hello hi bye well
""".split())

# 常见不规则屈折/过去式，即便词库 entry_type 未标 inflected 也不纳入新词配额。
_IRREGULAR_FORMS_V189 = frozenset("""
were was been am is are did does done had has have having saw seen felt men women children
feet teeth mice geese went gone came made took taken gave given knew known thought brought
bought found told said left kept slept met sat ran began begun wrote written spoke spoken
broke broken chose chosen drove driven ate eaten fell fallen grew grown drew drawn flew flown
threw thrown wore worn tore torn swore sworn forgot forgotten hid hidden rode ridden rose
risen sang sung swam swum drank drunk rang rung sank sunk sprang sprung shrank shrunk
struck stuck
""".split())

THEMES_V189: Dict[str, List[str]] = {
    "primary_low": [
        "问候与名字", "颜色与形状", "数字与年龄", "家人与宠物", "食物与口味",
        "身体与动作", "教室与文具", "玩具与位置", "天气与衣服", "星期与作息",
        "农场与动物", "我的小书展示", "校园与朋友", "季节与活动", "学期小展示",
    ],
    "primary_mid": [
        "我的学校", "我的一天", "朋友与游戏", "家庭周末", "食物与健康",
        "我的房间", "节日与礼物", "季节变化", "交通方式", "兴趣与运动",
        "小小故事", "学期作品展", "班级值日", "问路与地点", "购物与价格",
        "电话与邀请", "周末计划", "自然观察", "阅读分享", "阶段成果展",
    ],
    "primary_high": [
        "校园生活", "城市与社区", "自然观察", "旅行计划", "科学小发现",
        "健康习惯", "环保行动", "传统节日", "中外故事", "职业想象",
        "阅读分享", "成果发布会", "学习方法", "团队合作", "安全与规则",
        "家乡变化", "艺术与审美", "网络与信息", "梦想与计划", "毕业展示",
        "故事与阅读", "小小演讲", "项目展示一", "项目展示二", "学期回顾",
    ],
    "bridge": [
        "新学期计划", "友谊与沟通", "家乡变化", "科技与生活", "运动与团队",
        "饮食与营养", "文学与电影", "自然灾害与安全", "志愿服务", "世界文化",
        "未来职业", "项目展示", "初中生活展望", "初中学习准备",
    ],
    "junior": [
        "自我认识", "时间管理", "情绪与压力", "健康饮食", "运动习惯", "安全与急救",
        "兴趣发展", "学习策略", "职业体验", "消费与理财", "网络素养", "青春期成长",
        "校园社团", "班级合作", "志愿服务", "家庭责任", "友谊与冲突", "城市交通",
        "公共规则", "传统文化", "节日习俗", "世界文化", "媒体与信息", "科技与创新",
        "发明与发现", "艺术与音乐", "体育精神", "环境保护行动", "公益项目", "劳动实践",
        "旅行见闻", "社区调查", "天气与气候", "动植物观察", "海洋与河流", "森林与草原",
        "灾害与防护", "能源与资源", "垃圾分类", "低碳生活", "农业与食物", "太空探索",
        "地球家园", "科学实验", "阶段复习一", "阶段复习二", "阅读与表达", "项目展示一",
        "项目展示二", "学期复盘", "综合成果展",
    ],
    "senior": [
        "自我规划", "压力管理", "健康生活", "时间与效率", "职业理想", "学习与认知",
        "情绪表达", "独立思考", "消费与选择", "数字生活", "体育与意志", "成长叙事",
        "校园与社会", "团队与领导力", "公共议题", "媒体素养", "信息辨伪", "传统文化传承",
        "文化遗产保护", "跨文化交流", "科技伦理", "人工智能", "创新与创业", "经济与生活",
        "劳动与职业", "艺术与审美", "影视与文学", "体育与公平", "志愿服务", "公益与责任",
        "城市与乡村", "旅行与文化", "安全与法治", "全球合作", "生态与保护", "气候变化",
        "能源转型", "生物多样性", "水资源", "海洋生态", "可持续发展", "自然灾害",
        "科学前沿", "宇宙探索", "基因与生命", "农业科技", "环境与健康", "地球未来",
        "阶段复习一", "阶段复习二", "阅读策略", "写作工作坊", "研究性学习一",
        "研究性学习二", "项目成果展", "毕业与未来",
    ],
}

_PASSAGE_BANDS_V189 = {
    "primary_low": ["G1"],
    "primary_mid": ["G2"],
    "primary_high": ["G3"],
    "bridge": ["G3", "G4"],
    "junior": ["G4", "G5"],
    "senior": ["G5", "G6", "G7"],
}

STORAGE_POLICY_V189: Dict[str, Any] = {
    **copy.deepcopy(v188.STORAGE_POLICY_V188),
    "schema": STORAGE_SCHEMA_V189,
    "local_storage_prefix": "cijie_learning_loop_v189_state_",
    "profiles_key": "cijie_learning_loop_v189_profiles",
    "current_profile_key": "cijie_learning_loop_v189_current_profile",
    "legacy_prefixes": [
        "cijie_learning_loop_v188_state_",
        "cijie_learning_loop_v187_state_",
        "cijie_learning_loop_v186_state_",
        "cijie_learning_loop_v185_state_",
    ],
    "legacy_exact_fallbacks": [
        "cijie_learning_loop_v185_state",
        "cijie_learning_loop_v184_state",
    ],
    "idb_name": "cijie_learning_v189",
}

PWA_POLICY_V189: Dict[str, Any] = {
    **copy.deepcopy(v188.PWA_POLICY_V188),
    "schema": PWA_SCHEMA_V189,
    "name": "词阶 CiJie 学习闭环 5.0（离线 PWA）",
    "cache_name": "cijie-pwa-v1.89.0",
}


# ---------------------------------------------------------------------------
# 预设与过滤
# ---------------------------------------------------------------------------

@lru_cache(maxsize=16)
def preset_words_v189(preset: str) -> Tuple[str, ...]:
    """返回项目原创累计预设的有序词表（按原预设排序，不复制任何外部词表）。"""
    rows = list(v184._lexicon_by_word().values())
    selected = select_school_preset(rows, preset)
    return tuple(v184._norm(r.get("word")) for r in selected if v184._norm(r.get("word")))


def _excluded_reason_v189(word: str, row: Mapping[str, Any]) -> Optional[str]:
    w = v184._norm(word)
    if not w or len(w) <= 1:
        return "empty_or_single_letter"
    pos = str(row.get("pos") or "").strip().lower()
    if pos in _EXCLUDED_POS_V189:
        return "function_or_number_word"
    if w in _EXCLUDED_CLOSED_CLASS_V189:
        return "closed_class_grammar_word"
    entry_type = str(row.get("entry_type") or "base").strip().lower()
    if entry_type in _EXCLUDED_ENTRY_TYPES_V189:
        return f"entry_type_{entry_type}"
    if w in _IRREGULAR_FORMS_V189:
        return "irregular_inflected_form"
    flag = str(row.get("content_flag") or "none").strip().lower()
    if flag in _EXCLUDED_CONTENT_FLAGS_V189:
        return f"content_flag_{flag}"
    return None


def eligible_preset_words_v189(preset: str) -> Tuple[str, ...]:
    """按项目统一口径过滤后的预设词表：无功能词/数词/专名/屈折/高敏感词。"""
    lex = v184._lexicon_by_word()
    out: List[str] = []
    seen: set = set()
    for w in preset_words_v189(preset):
        if w in seen:
            continue
        row = lex.get(w)
        if not row or _excluded_reason_v189(w, row):
            continue
        seen.add(w)
        out.append(w)
    return tuple(out)


def _split_words_by_band_v189(words: Sequence[str]) -> Dict[str, List[str]]:
    lex = v184._lexicon_by_word()
    out: Dict[str, List[str]] = {}
    for w in words:
        band = str((lex.get(w) or {}).get("grade_band") or "")
        out.setdefault(band, []).append(w)
    return out


def _balanced_g1_pick_v189(pool: Sequence[str], lex: Mapping[str, Mapping[str, Any]],
                           quotas: Mapping[str, int], total: int) -> List[str]:
    """小学低年级：在 G1 内容词内按词性配额选取，并按词频优先，避免只取到前 150 个名词。"""
    order = {w: i for i, w in enumerate(pool)}
    by_pos: Dict[str, List[str]] = {}
    for w in pool:
        row = lex.get(w) or {}
        if row.get("grade_band") != "G1":
            continue
        pos = str(row.get("pos") or "").split("|")[0]
        by_pos.setdefault(pos, []).append(w)

    def _z(w: str) -> float:
        try:
            return float((lex.get(w) or {}).get("zipf") or 0.0)
        except (TypeError, ValueError):
            return 0.0

    picked: List[str] = []
    seen: set = set()
    for pos in ("verb", "adj", "noun", "adv"):
        items = sorted(by_pos.get(pos, []), key=lambda w: (-_z(w), order.get(w, 99999)))
        for w in items[: int(quotas.get(pos, 0))]:
            if w not in seen:
                seen.add(w)
                picked.append(w)
    if len(picked) < total:
        rest = sorted((w for w in pool if w not in seen and (lex.get(w) or {}).get("grade_band") == "G1"),
                      key=lambda w: (-_z(w), order.get(w, 99999)))
        picked.extend(rest[: total - len(picked)])
    return picked[:total]


@lru_cache(maxsize=1)
def _select_stage_words_v189() -> Dict[str, Any]:
    """从累计预设中按学段切分 3,200 词；全程排除功能词/数词/专名/屈折/高敏感词。"""
    lex = v184._lexicon_by_word()
    primary = list(eligible_preset_words_v189("primary_core"))
    junior = list(eligible_preset_words_v189("junior_core"))
    senior = list(eligible_preset_words_v189("senior_core"))
    elective = list(eligible_preset_words_v189("senior_elective"))

    used: set = set()
    stage_words: Dict[str, List[str]] = {}
    source_trace: Dict[str, Dict[str, Any]] = {}

    def take(pool: Sequence[str], n: int, predicate=None, stage: str = "") -> List[str]:
        picked: List[str] = []
        for w in pool:
            if len(picked) >= n:
                break
            if w in used:
                continue
            if predicate is not None and not predicate(w):
                continue
            used.add(w)
            picked.append(w)
        return picked

    # 1. 小学低：G1 内容词，按 15 动词 / 30 形容词 / 105 名词的词性配额选（词频优先）
    low = _balanced_g1_pick_v189(primary, lex, {"verb": 15, "adj": 30, "noun": 105}, 150)
    for w in low:
        used.add(w)
    stage_words["primary_low"] = low
    source_trace["primary_low"] = {"from_primary_core": len(low), "from_junior_core": 0,
                                   "from_senior_core": 0, "from_senior_elective": 0}

    # 2. 小学中：G2，来自 primary_core 的安全内容词
    mid = take(primary, 240, lambda w: lex[w].get("grade_band") == "G2")
    stage_words["primary_mid"] = mid
    source_trace["primary_mid"] = {"from_primary_core": len(mid), "from_junior_core": 0,
                                   "from_senior_core": 0, "from_senior_elective": 0}

    # 3. 小学高：用完 primary_core 剩余内容词；不足部分从 junior_core 的 G3 高频补 18 词左右
    high = take(primary, 250)
    from_pc = len(high)
    if len(high) < 250:
        high += take(junior, 250 - len(high), lambda w: lex[w].get("grade_band") == "G3")
    stage_words["primary_high"] = high
    source_trace["primary_high"] = {"from_primary_core": from_pc,
                                    "from_junior_core": len(high) - from_pc,
                                    "from_senior_core": 0, "from_senior_elective": 0}

    # 4. 小初衔接：junior_core 的 G3/G4 衔接池，按预设顺序取 140 词
    bridge = take(junior, 140, lambda w: lex[w].get("grade_band") in ("G3", "G4"))
    stage_words["bridge"] = bridge
    source_trace["bridge"] = {"from_primary_core": 0, "from_junior_core": len(bridge),
                              "from_senior_core": 0, "from_senior_elective": 0}

    # 5. 初中：先取完 junior_core 剩余内容词，再从 senior_core 的 G3–G5 补足到 1,020 词
    jr_first = [w for w in junior if w not in used]
    jr_take = take(junior, len(jr_first))
    need = 1020 - len(jr_take)
    jr_extra = take(senior, need, lambda w: lex[w].get("grade_band") in ("G3", "G4", "G5"))
    sr_extra_n = len(jr_extra)
    elec_extra_n = 0
    if len(jr_extra) < need:
        add = take(elective, need - len(jr_extra), lambda w: lex[w].get("grade_band") in ("G3", "G4", "G5"))
        elec_extra_n = len(add)
        jr_extra += add
    stage_words["junior"] = jr_take + jr_extra
    source_trace["junior"] = {"from_primary_core": 0, "from_junior_core": len(jr_take),
                              "from_senior_core": sr_extra_n,
                              "from_senior_elective": elec_extra_n}

    # 6. 高中：先吃尽 senior_core 剩余安全内容词，再从 senior_elective 补足（当前为 28 词）
    remaining_senior = [w for w in senior if w not in used]
    sr_take = take(senior, min(1400, len(remaining_senior)))
    sr_extra = take(elective, 1400 - len(sr_take))
    stage_words["senior"] = sr_take + sr_extra
    source_trace["senior"] = {"from_primary_core": 0, "from_junior_core": 0,
                              "from_senior_core": len(sr_take), "from_senior_elective": len(sr_extra)}

    totals = {k: len(v) for k, v in stage_words.items()}
    expected = {k: STAGE_SPECS_V189[k]["total_words"] for k in STAGE_ORDER_V189}
    if totals != expected:
        raise ValueError(f"v189 stage word counts mismatch: {totals} != {expected}")
    if len(used) != 3200:
        raise ValueError(f"v189 course word total mismatch: {len(used)}")
    for code, ws in stage_words.items():
        for w in ws:
            row = lex.get(w) or {}
            reason = _excluded_reason_v189(w, row)
            if reason:
                raise ValueError(f"v189 excluded word leaked into {code}: {w} ({reason})")
    return {
        "stage_words": stage_words,
        "source_trace": source_trace,
        "pool_sizes": {
            "primary_core_eligible": len(primary),
            "junior_core_eligible": len(junior),
            "senior_core_eligible": len(senior),
            "senior_elective_eligible": len(elective),
        },
    }


# ---------------------------------------------------------------------------
# 课程包构建
# ---------------------------------------------------------------------------

def _daily_groups_v189(words: Sequence[Mapping[str, Any]], days: int = WEEKLY_DAYS_V189) -> List[List[Mapping[str, Any]]]:
    n = len(words)
    if n == 0:
        return [[] for _ in range(days)]
    base, rem = divmod(n, days)
    out: List[List[Mapping[str, Any]]] = []
    pos = 0
    for d in range(days):
        size = base + (1 if d < rem else 0)
        out.append(list(words[pos:pos + size]))
        pos += size
    return out


def _phase_for_week_v189(week: int, total: int) -> Tuple[str, str]:
    ratio = week / max(1, total)
    if ratio <= 0.30:
        return "打基础", "听音、认读、拼写"
    if ratio <= 0.60:
        return "扩展", "语境阅读、句型与搭配"
    if ratio <= 0.85:
        return "综合", "周输出与复盘"
    return "展示", "阶段作品与自评"


def _checkpoint_weeks_v189(total: int) -> set:
    marks = {max(1, round(total * k / 4.0)) for k in range(1, 5)}
    return marks


def _themes_for_track_v189(stage: str, track: str, count: int) -> List[str]:
    code = stage
    spec = STAGE_SPECS_V189[code]
    all_themes = THEMES_V189[code]
    offset = 0 if track == "core" else int(spec["core_weeks"])
    chosen = all_themes[offset:offset + count]
    if len(chosen) < count:
        # 理论上周数已与主题表人数对齐；不足时用阶段复习主题补齐，避免越界
        idx = len(chosen) + 1
        while len(chosen) < count:
            chosen.append(f"{spec['name_zh']}阶段复习 {idx}")
            idx += 1
    return chosen


def _passages_for_stage_v189(stage: str, count: int) -> List[Dict[str, Any]]:
    bands = set(_PASSAGE_BANDS_V189[stage])
    rows = [p for p in getattr(passages, "TEXTS", []) if p.get("grade_band") in bands]
    rows.sort(key=lambda p: (str(p.get("grade_band") or ""), str(p.get("id") or "")))
    chosen: List[Dict[str, Any]] = []
    if not rows:
        return [None] * count
    for i in range(count):
        p = rows[i % len(rows)]
        chosen.append({
            "id": p.get("id"), "title": p.get("title"), "grade_band": p.get("grade_band"),
            "theme": p.get("theme"), "text": p.get("text"), "zh": p.get("zh"),
            "questions": copy.deepcopy(list(p.get("questions") or [])),
            "reuse_cycle": i // len(rows) + 1,
        })
    return chosen


def _build_weekly_reader_v189(stage: str, track: str, week_no: int, theme: str,
                              target_words: Sequence[str], cards_by_word: Mapping[str, Mapping[str, Any]],
                              fallback_band: str) -> Dict[str, Any]:
    sentences: List[str] = []
    zh_parts: List[str] = []
    for w in target_words:
        card = cards_by_word.get(w) or {}
        ex = str(card.get("ex") or "").strip() or f"The word {w} appears in this week's reader."
        ex_zh = str(card.get("ex_zh") or "").strip()
        sentences.append(ex)
        if ex_zh:
            zh_parts.append(ex_zh)
    n = len(sentences)
    q_count = 5 if n >= 25 else (4 if n >= 20 else (3 if n >= 13 else 2))
    if n >= q_count:
        idxs = sorted({round(i * (n - 1) / max(1, q_count - 1)) for i in range(q_count)})
    else:
        idxs = list(range(n))
    questions: List[Dict[str, str]] = []
    for idx in idxs:
        w = target_words[idx]
        card = cards_by_word.get(w) or {}
        ex = str(card.get("ex") or "").strip() or f"The word {w} appears in this week's reader."
        ex_zh = str(card.get("ex_zh") or "").strip()
        questions.append({
            "q": f"Find the sentence with “{w}” in the reader. Read it aloud and explain its meaning in Chinese.",
            "answer": f"{ex}（{ex_zh}）" if ex_zh else ex,
        })
    paragraphs = [" ".join(sentences[i:i + 5]) for i in range(0, n, 5)]
    return {
        "id": f"wr189_{stage}_{track}_w{week_no:02d}",
        "title": f"Week {week_no} Word Scenes",
        "grade_band": fallback_band,
        "theme": theme,
        "genre": "word_scenes_reader",
        "schema": "cijie-weekly-reader-v189-1.0",
        "text": "\n\n".join(paragraphs),
        "zh": " ".join(zh_parts),
        "questions": questions,
        "target_words": list(target_words),
        "paragraphs": len(paragraphs),
        "source": "cijie_original_example_sentences_v189",
        "cohesion_note": f"由本周 {n} 个目标词的原创语境句按 5 个学习日分组组成，用于目标词在语境中复现；不是连续叙事故事。",
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
    }


def _word_tiers_v189(stage: str, target_words: Sequence[str], cards_by_word: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    n = len(target_words)
    if stage == "primary_low":
        productive_n = min(n, max(4, round(n * 0.65)))
    elif stage in ("primary_mid", "primary_high", "bridge"):
        productive_n = min(n, max(5, round(n * 0.60)))
    else:
        productive_n = min(n, max(6, round(n * 0.55)))
    ranked = sorted(target_words, key=lambda w: (-float((cards_by_word.get(w) or {}).get("zipf") or 0.0), str(w)))
    return {
        "productive": ranked[:productive_n],
        "receptive": ranked[productive_n:],
        "note": f"输出词 {productive_n} 个要求拼写/运用；认读词 {max(0, n - productive_n)} 个先做到认读与听辨。",
    }


def _build_pack_v189(stage: str, track: str, words: Sequence[str], cards: List[Dict[str, Any]]) -> Dict[str, Any]:
    spec = STAGE_SPECS_V189[stage]
    week_words = int(spec["week_words"])
    week_count = len(cards) // week_words
    if len(cards) != week_count * week_words:
        raise ValueError(f"{stage}/{track}: {len(cards)} not divisible by week_words {week_words}")
    themes = _themes_for_track_v189(stage, track, week_count)
    wk_words = [cards[i * week_words:(i + 1) * week_words] for i in range(week_count)]
    cards_by_word = {str(c["w"]): c for c in cards}
    ext_passages = _passages_for_stage_v189(stage, week_count)
    checkpoints = _checkpoint_weeks_v189(week_count)
    stage_band_default = str((cards[0].get("band") if cards else "G1") or "G1")
    base_plan = v182_stage_path(stage)
    weeks: List[Dict[str, Any]] = []
    for i in range(week_count):
        wk = i + 1
        theme = themes[i]
        words_i = wk_words[i]
        target = [c["w"] for c in words_i]
        daily = [[c["w"] for c in day] for day in _daily_groups_v189(words_i)]
        phase, phase_focus = _phase_for_week_v189(wk, week_count)
        reader = _build_weekly_reader_v189(stage, track, wk, theme, target, cards_by_word, stage_band_default)
        lex_set = set(v184._lexicon_by_word().keys())
        readability = v186._reader_metrics_v186(reader, target, lex_set)
        task = v184.OUTPUT_TASKS_CYCLE[(wk - 1) % len(v184.OUTPUT_TASKS_CYCLE)] if hasattr(v184, "OUTPUT_TASKS_CYCLE") else v182_output_task(wk)
        output = copy.deepcopy(task)
        output["prompt"] = (f"从本周 {len(target)} 个目标词中选 3–6 个，" + str(output.get("prompt") or "完成一次口头或书面输出。")
                            + "（" + v184.STAGE_EXPECTATION_V184[stage] + "）")
        phonics = copy.deepcopy(v184.PHONICS_SUPPORT[(wk - 1) % len(v184.PHONICS_SUPPORT)])
        lang = copy.deepcopy(v184.LANGUAGE_FOCUS_V184[(wk - 1) % len(v184.LANGUAGE_FOCUS_V184)])
        lang["stage_expectation"] = v184.STAGE_EXPECTATION_V184[stage]
        ext = copy.deepcopy(ext_passages[i]) if i < len(ext_passages) else None
        wk_obj = {
            "week": wk,
            "theme": theme,
            "phase": phase,
            "phase_focus": phase_focus,
            "checkpoint": wk in checkpoints,
            "track": track,
            "reading_mode": "word_scenes_reader",
            "target_words": target,
            "daily_words": daily,
            "passage": reader,
            "extension_passage": ext,
            "extension_reading_mode": "revisit_core_passage" if track == "advanced" else "original_story_reading",
            "phonics_focus": phonics,
            "language_focus": lang,
            "output_task": output,
            "can_do": list(base_plan.get("can_do") or []),
            "sentence_practice": v185._sentence_items_for_week(stage, track, wk, target, cards_by_word, cards),
            "readability": readability,
            "word_tiers": _word_tiers_v189(stage, target, cards_by_word),
            "grammar_scope": v186._grammar_block_v186(stage, wk, week_count),
        }
        weeks.append(wk_obj)
    # 卡片 tier 标记
    for c in cards:
        c["tier"] = "receptive"
    for wk in weeks:
        tiers = wk.get("word_tiers") or {}
        for w in tiers.get("productive") or []:
            if w in cards_by_word:
                cards_by_word[w]["tier"] = "productive"
    next_track = "advanced" if track == "core" else None
    return {
        "schema": COURSE_PACK_SCHEMA_V189,
        "version": __version__,
        "stage": stage,
        "name_zh": spec["name_zh"],
        "grade_bands": sorted({str(c.get("band") or "") for c in cards}),
        "display_bands": _display_bands_v189(stage, cards),
        "source_preset": spec["source_preset"],
        "daily_minutes": int(spec["daily_minutes"]),
        "weeks_count": week_count,
        "week_words": week_words,
        "word_count": len(cards),
        "track": track,
        "track_name_zh": "核心课程包" if track == "core" else "进阶课程包",
        "next_track": next_track,
        "next_track_name_zh": "进阶课程包" if track == "core" else None,
        "next_track_hint": ("完成本学段核心包后，进入同主题进阶课程包；再按课程地图进入下一学段或拓展阅读。"
                            if track == "core" else
                            "完成进阶包后，回到课程地图按本学段累计预设继续拓展阅读；每周词境读本可反复朗读用于复习。"),
        "cards": cards,
        "weeks": weeks,
        "stats": v184._course_stats(cards, weeks),
        "boundary": _boundary_v189(),
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "not_official_curriculum": True,
    }


def _display_bands_v189(stage: str, cards: Sequence[Mapping[str, Any]]) -> List[str]:
    bands = sorted({str(c.get("band") or "") for c in cards})
    spec = STAGE_SPECS_V189[stage]
    return bands or ["G1"]


def v182_stage_path(code: str) -> Dict[str, Any]:
    from .learning_loop_v182 import stage_path
    return stage_path(code)


def v182_output_task(week: int) -> Dict[str, Any]:
    from .learning_loop_v182 import OUTPUT_TASKS_CYCLE
    return copy.deepcopy(OUTPUT_TASKS_CYCLE[(week - 1) % len(OUTPUT_TASKS_CYCLE)])


@lru_cache(maxsize=1)
def _build_all_packs_v189() -> Dict[str, Dict[str, Dict[str, Any]]]:
    selection = _select_stage_words_v189()
    stage_words = selection["stage_words"]
    lex = v184._lexicon_by_word()
    senses, phrases, usage = v184._depth_indexes()
    stories_by_stage = v187.stories_by_stage_v187()
    supplement = v185.load_course_depth_supplement_v185()

    core: Dict[str, Dict[str, Any]] = {}
    advanced: Dict[str, Dict[str, Any]] = {}
    for stage in STAGE_ORDER_V189:
        spec = STAGE_SPECS_V189[stage]
        ws = list(stage_words[stage])
        core_n = int(spec["core_words"])
        adv_n = int(spec["advanced_words"])
        core_ws, adv_ws = ws[:core_n], ws[core_n:core_n + adv_n]

        def make_cards(words: Sequence[str]) -> List[Dict[str, Any]]:
            out: List[Dict[str, Any]] = []
            for w in words:
                row = lex.get(w) or {}
                card = v184._card_from_word(w, row, senses, phrases, usage)
                if stage == "senior":
                    sup = supplement.get(w)
                    if sup and not card.get("usage"):
                        card.setdefault("usage", []).append({
                            "c": sup["collocation"], "zh": sup["collocation_zh"],
                            "tip": sup["l1_pitfall_zh"], "ex": sup["example_original"],
                            "ex_zh": sup["example_zh"], "source": "course_depth_supplement_v185",
                        })
                        card["has_depth"] = True
                    if sup and not card.get("phrases"):
                        card.setdefault("phrases", []).append({
                            "p": sup["collocation"], "zh": sup["collocation_zh"],
                            "ex": sup["example_original"], "ex_zh": sup["example_zh"],
                            "source": "course_depth_supplement_v185",
                        })
                        card["has_depth"] = True
                out.append(card)
            return out

        cp = _build_pack_v189(stage, "core", core_ws, make_cards(core_ws))
        ap = _build_pack_v189(stage, "advanced", adv_ws, make_cards(adv_ws))
        stories = stories_by_stage.get(stage) or []
        for pack in (cp, ap):
            pack["anchor_stories"] = copy.deepcopy(stories)
            pack["anchor_story_count"] = len(stories)
            assignments = 0
            for wk in pack["weeks"]:
                wno = int(wk.get("week") or 0)
                story = None
                if wno == 1 and len(stories) >= 1:
                    story = stories[0]
                elif len(stories) >= 2 and (wno == 9 or (len(pack["weeks"]) < 9 and wno == len(pack["weeks"]))):
                    story = stories[1]
                if story is not None:
                    assignments += 1
                    wk["anchor_story"] = copy.deepcopy(story)
                    wk["anchor_story_role"] = "continuous_narrative_anchor" if pack["track"] == "core" else "continuous_narrative_review"
                    wk["reading_tracks"] = ["word_scenes_reader", "extension_passage", "anchor_story"]
                elif wk.get("extension_passage"):
                    wk["reading_tracks"] = ["word_scenes_reader", "extension_passage"]
                else:
                    wk["reading_tracks"] = ["word_scenes_reader"]
            pack["anchor_story_assignments"] = assignments
        core[stage] = cp
        advanced[stage] = ap
    return {"core": core, "advanced": advanced}


def build_course_packs_v189() -> Dict[str, Dict[str, Any]]:
    return copy.deepcopy(_build_all_packs_v189()["core"])


def build_advanced_packs_v189() -> Dict[str, Dict[str, Any]]:
    return copy.deepcopy(_build_all_packs_v189()["advanced"])


def build_stage_course_pack_v189(stage: str = "primary_high", track: str = "core") -> Dict[str, Any]:
    if stage not in STAGE_ORDER_V189:
        stage = "primary_high"
    if track not in TRACK_ORDER_V189:
        track = "core"
    return copy.deepcopy(_build_all_packs_v189()[track][stage])


def build_course_map_v189(core: Optional[Mapping[str, Mapping[str, Any]]] = None,
                          advanced: Optional[Mapping[str, Mapping[str, Any]]] = None) -> Dict[str, Any]:
    core = core or build_course_packs_v189()
    adv = advanced or build_advanced_packs_v189()
    sel = _select_stage_words_v189()
    stages: List[Dict[str, Any]] = []
    cum = 0
    for code in STAGE_ORDER_V189:
        spec = STAGE_SPECS_V189[code]
        c_words = int(core[code]["word_count"])
        a_words = int(adv[code]["word_count"])
        covered = c_words + a_words
        cum += covered
        stages.append({
            "stage": code,
            "name_zh": spec["name_zh"],
            "short_name": spec["short_name"],
            "grade_bands": list(core[code].get("grade_bands") or []),
            "display_bands": list(core[code].get("display_bands") or []),
            "source_preset": spec["source_preset"],
            "stage_lexicon_words": covered,
            "core_words": c_words,
            "advanced_words": a_words,
            "course_covered_words": covered,
            "remaining_after_advanced": 0,
            "coverage_pct": 100.0,
            "week_words": int(spec["week_words"]),
            "core_weeks": len(core[code]["weeks"]),
            "advanced_weeks": len(adv[code]["weeks"]),
            "total_weeks": len(core[code]["weeks"]) + len(adv[code]["weeks"]),
            "cumulative_words": cum,
            "daily_minutes": int(spec["daily_minutes"]),
            "route": ["core", "advanced", "extension_reading"],
            "next_after_core": "advanced",
            "next_after_advanced": "extension_reading",
            "advanced_depth": adv[code]["stats"],
            "weekly_reader_rows": len(core[code]["weeks"]) + len(adv[code]["weeks"]),
            "anchor_stories": len(core[code].get("anchor_stories") or []),
        })
    return {
        "schema": "cijie-course-map-v189-1.0",
        "version": __version__,
        "stages": stages,
        "totals": {
            "stage_count": len(stages),
            "core_words": sum(s["core_words"] for s in stages),
            "advanced_words": sum(s["advanced_words"] for s in stages),
            "course_covered_words": sum(s["course_covered_words"] for s in stages),
            "stage_lexicon_words": sum(s["stage_lexicon_words"] for s in stages),
            "core_weeks": sum(s["core_weeks"] for s in stages),
            "advanced_weeks": sum(s["advanced_weeks"] for s in stages),
            "total_weeks": sum(s["total_weeks"] for s in stages),
            "weekly_reader_rows": sum(s["weekly_reader_rows"] for s in stages),
            "unique_weekly_readers": sum(s["weekly_reader_rows"] for s in stages),
            "anchor_stories_unique": len(v187.load_anchor_stories_v187()),
            "anchor_story_assignments": sum(int(p.get("anchor_story_assignments") or 0)
                                            for p in list(core.values()) + list(adv.values())),
        },
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "not_official_curriculum": True,
        "boundary": ("课程地图为项目原创学段词量重排与课程连续性设计，不是官方课标或教材目录；"
                     "3,200 词按 150/240/250/140/1020/1400 分到六学段，共 181 周，"
                     "每周 10–25 词；功能词、数词、专名、屈折形式与高敏感词不计入新词配额。"),
    }


def _build_stage_paths_v189(core: Mapping[str, Mapping[str, Any]]) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    from .learning_loop_v182 import stage_paths as _stage_paths_v182
    for s in _stage_paths_v182():
        code = s["code"]
        spec = STAGE_SPECS_V189[code]
        item = copy.deepcopy(s)
        item.update({
            "grade_bands": list(core[code].get("grade_bands") or []),
            "display_bands": list(core[code].get("display_bands") or []),
            "lexicon_words": int(core[code]["word_count"]) + int(build_advanced_packs_v189()[code]["word_count"]),
            "weeks": int(spec["weeks"]),
            "weekly_days": WEEKLY_DAYS_V189,
            "daily_minutes": int(spec["daily_minutes"]),
            "week_words": int(spec["week_words"]),
            "stage_words": int(spec["total_words"]),
            "core_words": int(spec["core_words"]),
            "advanced_words": int(spec["advanced_words"]),
            "source_preset": spec["source_preset"],
            "weeks_note": f"核心 {spec['core_weeks']} 周 + 进阶 {spec['advanced_weeks']} 周，共 {spec['weeks']} 周；每周 {spec['week_words']} 词。",
        })
        if code == "primary_low":
            item["placement_rule"] = "12 题定级结果落在 G1，或零基础/三年级刚接触英语；本学段 150 词为启航路径，不作为小学达标量。"
        elif code == "primary_mid":
            item["placement_rule"] = "12 题定级结果落在 G2，或已认读基础词但拼写不稳定。"
        elif code == "primary_high":
            item["placement_rule"] = "12 题定级结果落在 G3，或能认读基础词但阅读与输出需要加强；完成本学段后小学阶段累计约 640 词。"
        elif code == "bridge":
            item["placement_rule"] = "12 题定级结果进入衔接档（约 24–29 题），或完成小学阶段、准备系统复习并向初中过渡。"
        elif code == "junior":
            item["placement_rule"] = "12 题定级结果落在初中档（约 30–35 题），或初中在读需要系统梳理词汇与阅读；完成本学段后累计约 1,800 词。"
        elif code == "senior":
            item["placement_rule"] = "12 题定级结果落在高中档（36 题及以上），或高中阶段需要系统提升阅读与表达；完成本学段后累计 3,200 词。"
        out.append(item)
    return out


def _volume_info_v189(core: Mapping[str, Mapping[str, Any]], adv: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    sel = _select_stage_words_v189()
    lex = v184._lexicon_by_word()
    used: set = set()
    stage_rows: List[Dict[str, Any]] = []
    cum = 0
    for code in STAGE_ORDER_V189:
        spec = STAGE_SPECS_V189[code]
        words = [c["w"] for c in core[code]["cards"]] + [c["w"] for c in adv[code]["cards"]]
        used.update(words)
        cum += len(words)
        bands = Counter(str((lex.get(w) or {}).get("grade_band") or "") for w in words)
        pos = Counter(str((lex.get(w) or {}).get("pos") or "") for w in words)
        zipfs = [float((lex.get(w) or {}).get("zipf") or 0) for w in words]
        stage_rows.append({
            "stage": code,
            "name_zh": spec["name_zh"],
            "total_words": len(words),
            "core_words": len(core[code]["cards"]),
            "advanced_words": len(adv[code]["cards"]),
            "week_words": int(spec["week_words"]),
            "weeks": int(spec["weeks"]),
            "daily_words_avg": round(int(spec["week_words"]) / WEEKLY_DAYS_V189, 1),
            "daily_minutes": int(spec["daily_minutes"]),
            "cumulative_words": cum,
            "bands": dict(sorted(bands.items())),
            "pos": dict(sorted(pos.items())),
            "avg_word_length": round(sum(len(w) for w in words) / max(1, len(words)), 2),
            "avg_zipf": round(sum(zipfs) / max(1, len(zipfs)), 2),
            "source_preset": spec["source_preset"],
            "source_trace": sel["source_trace"].get(code, {}),
            "curriculum_range": spec["curriculum_range"],
        })
    # 预设对齐度（以课程前 N 累计词与累计预设直接求交）
    cumulative_order: List[str] = []
    cum_rows: Dict[str, int] = {}
    for code in STAGE_ORDER_V189:
        ws = [c["w"] for c in core[code]["cards"]] + [c["w"] for c in adv[code]["cards"]]
        cumulative_order.extend(ws)
        cum_rows[code] = len(cumulative_order)
    def overlap_at(code: str, preset: str) -> Dict[str, Any]:
        prefix = set(cumulative_order[:cum_rows[code]])
        p_all = set(preset_words_v189(preset))
        p_elig = set(eligible_preset_words_v189(preset))
        return {
            "preset": preset,
            "preset_words": len(p_all),
            "preset_eligible_content_words": len(p_elig),
            "prefix_words": len(prefix),
            "overlap_all": len(prefix & p_all),
            "overlap_all_pct": round(len(prefix & p_all) / max(1, len(prefix)) * 100, 1),
            "overlap_eligible": len(prefix & p_elig),
            "eligible_coverage_pct": round(len(prefix & p_elig) / max(1, len(p_elig)) * 100, 1),
            "prefix_inside_preset_pct": round(len(prefix & p_all) / max(1, len(prefix)) * 100, 1),
        }
    preset_alignment = {
        "primary_high_vs_primary_core": overlap_at("primary_high", "primary_core"),
        "junior_vs_junior_core": overlap_at("junior", "junior_core"),
        "senior_vs_senior_core": overlap_at("senior", "senior_core"),
        "senior_vs_senior_elective": overlap_at("senior", "senior_elective"),
        "senior_vs_senior_selective": overlap_at("senior", "senior_selective"),
    }
    exclusions = Counter()
    for w in cumulative_order:
        r = _excluded_reason_v189(w, lex.get(w) or {})
        if r:
            exclusions[r] += 1
    return {
        "schema": VOLUME_SCHEMA_V189,
        "version": __version__,
        "total_words": len(cumulative_order),
        "unique_words": len(set(cumulative_order)),
        "total_weeks": sum(int(STAGE_SPECS_V189[c]["weeks"]) for c in STAGE_ORDER_V189),
        "weekly_load": {c: int(STAGE_SPECS_V189[c]["week_words"]) for c in STAGE_ORDER_V189},
        "stages": stage_rows,
        "cumulative": [{"stage": c, "cumulative_words": cum_rows[c], "ratio_pct": round(cum_rows[c] / 3200 * 100, 1)} for c in STAGE_ORDER_V189],
        "benchmarks": copy.deepcopy(CURRICULUM_BENCHMARKS_V189),
        "preset_alignment": preset_alignment,
        "excluded_word_checks": dict(exclusions),
        "eligible_pools": sel["pool_sizes"],
        "filter_policy": {
            "excluded_pos": sorted(_EXCLUDED_POS_V189),
            "excluded_entry_types": sorted(_EXCLUDED_ENTRY_TYPES_V189),
            "excluded_content_flags": sorted(_EXCLUDED_CONTENT_FLAGS_V189),
            "excluded_closed_class_words": sorted(_EXCLUDED_CLOSED_CLASS_V189),
            "irregular_forms_blocked": len(_IRREGULAR_FORMS_V189),
            "note": "功能词/数词由每周句型与词境读本承担，不占新词配额；专名、缩写、屈折形式与高敏感标记词不进入课程词表。",
        },
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "not_official_curriculum": True,
        "boundary": ("课标数值仅用于量级对照，不是官方词表覆盖声明；课程词表全部来自项目自有词库与原创累计预设，"
                     "仍待真人教师复核与真实学生试点。"),
    }


def _boundary_v189() -> str:
    return ("学段课程包为项目原创词量重排与能力梯度设计，不是官方课标或教材目录，不声称官方覆盖率；"
            "六学段 3,200 词按 150/240/250/140/1020/1400 分配，共 181 周；"
            "功能词、数词、专名、缩写、屈折形式与高敏感内容词不占新词配额；"
            "全部内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false），仍待真人教师复核与真实试点；"
            "不宣称提分、不宣称绝对零法律风险；IPA 暂不作为完全自有版权阻塞项。")


# ---------------------------------------------------------------------------
# 状态与洞察包装
# ---------------------------------------------------------------------------

def new_learning_state_v189(stage: str = "primary_high", week: int = 1, track: str = "core",
                            load_level: str = "standard") -> Dict[str, Any]:
    st = v188.new_learning_state_v188(stage, week, track, load_level=load_level)
    st["schema"] = STATE_SCHEMA_V189
    st["version"] = __version__
    return st


def normalize_state_v189(state: Optional[Mapping[str, Any]]) -> Dict[str, Any]:
    st = v188.normalize_state_v188(state)
    st["schema"] = STATE_SCHEMA_V189
    st["version"] = __version__
    return st


def record_practice_v189(state: Optional[Mapping[str, Any]], word: str, correct: bool,
                         mode: str = "dictation", date: Optional[str] = None,
                         rating: Optional[str] = None) -> Dict[str, Any]:
    # v188.record_practice 内部会走 v187 的课程访问；状态字段保持兼容
    st = normalize_state_v189(state)
    nxt = v188.record_practice_v188(st, word, correct, mode, date, rating=rating)
    nxt["schema"] = STATE_SCHEMA_V189
    nxt["version"] = __version__
    return nxt


def build_learning_insights_v189(state: Optional[Mapping[str, Any]], date: Optional[str] = None) -> Dict[str, Any]:
    st = normalize_state_v189(state)
    r = v188.build_learning_insights_v188(st, date)
    r["schema"] = INSIGHTS_SCHEMA_V189
    r["version"] = __version__
    week_words = 25
    try:
        code = st.get("stage") if st.get("stage") in STAGE_ORDER_V189 else "primary_high"
        track = st.get("track") if st.get("track") in TRACK_ORDER_V189 else "core"
        wk = max(1, int(st.get("week") or 1))
        pack = build_stage_course_pack_v189(code, track)
        wk = min(wk, len(pack["weeks"]))
        week_words = len(pack["weeks"][wk - 1].get("target_words") or [])
    except Exception:
        pass
    for a in r.get("next_actions") or []:
        if a.get("type") == "explore":
            a["label"] = f"本周目标词 {week_words} 个"
    return r


# ---------------------------------------------------------------------------
# 学习包总装
# ---------------------------------------------------------------------------

@lru_cache(maxsize=1)
def build_learning_pack_v189() -> Dict[str, Any]:
    """v1.89 学习包：以 v1.88 为基座，替换六学段课程包、课程地图与词量口径。"""
    core = build_course_packs_v189()
    adv = build_advanced_packs_v189()
    cm = build_course_map_v189(core, adv)
    volume = _volume_info_v189(core, adv)
    base = copy.deepcopy(v188.build_learning_pack_v188())
    stories = v187.load_anchor_stories_v187()
    story_audit = v187.audit_anchor_stories_v187(stories)
    manifest = v187.build_audio_manifest_v187(core, adv)
    production = v187.build_audio_production_plan_v187(manifest)
    readability = v186.audit_readability_v186(core, adv)
    readability["schema"] = "cijie-readability-v189-1.0"
    readability["version"] = __version__
    readability["note"] = ("v1.89 词境读本由每周 10–25 个目标词的原创语境句组成；"
                           "目标词覆盖率与已知词覆盖率是文本工程指标，不等于真实学生的可解码性测量。")
    # 读本预检：按每周可变目标词数检查，不沿用 v186 固定的 25 词阈值
    pre_issues: List[Dict[str, Any]] = []
    ids: List[str] = []
    for track, collection in (("core", core), ("advanced", adv)):
        for code in STAGE_ORDER_V189:
            for wk in collection[code]["weeks"]:
                ps = wk.get("passage") or {}
                rd = wk.get("readability") or {}
                ids.append(str(ps.get("id")))
                target_n = len(wk.get("target_words") or [])
                if rd.get("target_word_count") != target_n or rd.get("target_word_hits") != target_n:
                    pre_issues.append({"id": ps.get("id"), "issue": "target_hits_not_week_words",
                                       "expected": target_n, "value": rd.get("target_word_hits")})
                if rd.get("known_word_coverage", 0.0) < 0.95:
                    pre_issues.append({"id": ps.get("id"), "issue": "low_known_coverage", "value": rd.get("known_word_coverage")})
                if len(ps.get("questions") or []) < 2:
                    pre_issues.append({"id": ps.get("id"), "issue": "questions_lt_2"})
                if "……" in str(ps.get("text") or ""):
                    pre_issues.append({"id": ps.get("id"), "issue": "ellipsis_placeholder"})
    dup = len(ids) - len(set(ids))
    if dup:
        pre_issues.append({"issue": "duplicate_reader_ids", "count": dup})
    precheck = {
        "schema": "cijie-reader-audit-v189-1.0",
        "version": __version__,
        "readers": len(ids), "unique_ids": len(set(ids)),
        "flagged": len(pre_issues), "issues": pre_issues,
        "passed": not pre_issues,
        "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": "读本审计只检查目标词覆盖、篇幅、问题数量与 ID 唯一性，不判断文学自然度或教学适切性。",
    }
    stage_paths = _build_stage_paths_v189(core)
    pack = base
    pack.update({
        "schema": PACK_SCHEMA_V189,
        "app_schema": APP_SCHEMA_V189,
        "version": __version__,
        "kind": "learning_engine_v189",
        "stage_paths": stage_paths,
        "stage_course_packs": core,
        "stage_advanced_packs": adv,
        "course_map": cm,
        "curriculum_volume_v189": volume,
        "anchor_stories": stories,
        "anchor_story_audit": story_audit,
        "anchor_story_audit_summary": {k: story_audit[k] for k in (
            "schema", "stories", "unique_ids", "by_stage", "avg_word_count", "min_word_count", "max_word_count",
            "avg_known_word_coverage", "min_known_word_coverage", "avg_focus_words", "min_focus_words",
            "flagged", "passed", "boundary")},
        "readability_summary": readability,
        "reader_precheck_summary": precheck,
        "audio_manifest_summary": {
            "schema": manifest["schema"], "version": __version__, "rows": manifest["rows"],
            "word_rows": manifest["word_rows"], "sentence_rows": manifest["sentence_rows"],
            "passage_rows": manifest["passage_rows"], "anchor_story_rows": manifest["anchor_story_rows"],
            "bundled_audio_files": 0,
        },
        "audio_production_plan": production,
        "grammar_scope": v186.build_grammar_scope_v186(),
        "storage_contract": copy.deepcopy(STORAGE_POLICY_V189),
        "pwa_contract": copy.deepcopy(PWA_POLICY_V189),
        "product_features": list(dict.fromkeys(list(base.get("product_features") or []) + [
            "v1.89 学段词量重排：150 / 240 / 250 / 140 / 1020 / 1400 = 3,200 词，累计 150→390→640→780→1800→3200",
            "每周新词负载分层：10 / 12 / 10 / 10 / 20 / 25 词，共 181 周，共 181 篇词境读本",
            "课程包与 11 档累计预设统一选词口径（primary_core / junior_core / senior_core / senior_elective）",
            "过滤功能词、数词、专名、缩写、屈折形式与高敏感内容词（不占新词配额）",
            "学段词量口径面板：课标量级对照、累计进度、预设对齐度与每周负载",
        ])),
        "boundary": _boundary_v189(),
    })
    pack["course_summary"].update({
        "stage_count": 6,
        "core_words_per_stage": "100/144/150/80/600/700",
        "core_words_total": int(cm["totals"]["core_words"]),
        "advanced_words_total": int(cm["totals"]["advanced_words"]),
        "total_course_words": int(cm["totals"]["course_covered_words"]),
        "core_weeks_total": int(cm["totals"]["core_weeks"]),
        "advanced_weeks_total": int(cm["totals"]["advanced_weeks"]),
        "total_weeks": int(cm["totals"]["total_weeks"]),
        "weekly_reader_rows": int(cm["totals"]["weekly_reader_rows"]),
        "unique_weekly_readers": int(cm["totals"]["unique_weekly_readers"]),
        "total_reading_weeks": int(cm["totals"]["total_weeks"]),
        "anchor_stories_unique": int(cm["totals"]["anchor_stories_unique"]),
        "anchor_story_assignments": int(cm["totals"]["anchor_story_assignments"]),
        "stage_word_targets": {c: int(STAGE_SPECS_V189[c]["total_words"]) for c in STAGE_ORDER_V189},
        "stage_week_words": {c: int(STAGE_SPECS_V189[c]["week_words"]) for c in STAGE_ORDER_V189},
        "cumulative_targets": copy.deepcopy(CUMULATIVE_TARGETS_V189),
    })
    # 同步 stage_task_plan 的每日时长
    stp = copy.deepcopy(pack.get("stage_task_plan") or {})
    for code, plan in stp.items():
        if code in STAGE_SPECS_V189 and isinstance(plan, dict):
            plan["minutes"] = int(STAGE_SPECS_V189[code]["daily_minutes"])
    pack["stage_task_plan"] = stp
    return pack


def learning_pack_v189_public() -> Dict[str, Any]:
    return build_learning_pack_v189()