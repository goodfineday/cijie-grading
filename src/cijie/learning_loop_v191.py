# -*- coding: utf-8 -*-
"""词阶 CiJie v1.91 八学段课程引擎：修正核心/进阶口径、补齐高中里程碑与 CET 嵌套。

本版不改写主词库（15,753 词）、CGF-1.4 / GAI-1.2 算法与 v1.90 及更早冻结产物。

v1.91 关键修正：
- 用户界面把「核心/进阶」改为「基础段/提升段」，并明确「学段达标 = 基础段 + 提升段」；
  内部仍保留 core / advanced 键，旧学习状态可无损升级；
- 高中新增「必修约 2,100」「选择性必修 3,200」里程碑，并提供高中选修提高 665 词 /
  27 周可选分支（仅作分支说明，不插入八学段线性路径）；
- CET-6 选词先补齐 CET-4 剩余可入课词，再补 CET-6 词，使 CET-4 可入课池累计覆盖 100%；
- 词量面板新增「仅基础段累计 / 完整累计 / 学校同步节奏折算 / 预设口径换算」；
- 诊断改为「起点诊断」，并明确 54 题不验证前置学段全部词汇；
- 四六级表述修正为：2016 大纲词表共 5,418 个词目（六级词加星），本项目未复制官方词表。

八学段新词量仍为 150 / 240 / 250 / 140 / 1020 / 1400 / 900 / 1500 = 5,600 词，
267 周；累计 150 → 390 → 640 → 780 → 1800 → 3200 → 4100 → 5600 个可入课内容词。
全部内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false）。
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

COURSE_SCHEMA_V191 = "cijie-stage-course-v191-1.0"
COURSE_PACK_SCHEMA_V191 = "cijie-stage-course-pack-v191-1.0"
PACK_SCHEMA_V191 = "cijie-learning-pack-v191-1.0"
APP_SCHEMA_V191 = "cijie-learning-app-v191-1.0"
STATE_SCHEMA_V191 = "cijie-learning-state-v191-1.0"
INSIGHTS_SCHEMA_V191 = "cijie-learning-insights-v191-1.0"
STORAGE_SCHEMA_V191 = "cijie-storage-contract-v191-1.0"
PWA_SCHEMA_V191 = "cijie-pwa-contract-v191-1.0"
VOLUME_SCHEMA_V191 = "cijie-curriculum-volume-v191-1.0"

STAGE_ORDER_V191 = ("primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior", "cet4", "cet6")
TRACK_ORDER_V191 = ("core", "advanced")
WEEKLY_DAYS_V191 = 5

# 内部仍沿用 core / advanced 键以保证旧状态与 API 兼容；用户界面统一称“基础段 / 提升段”。
TRACK_LABELS_V191: Dict[str, Dict[str, str]] = {
    "core": {"name_zh": "基础段", "short_name": "基础", "package_zh": "基础课程包",
             "role": "第一轮：建立本学段高频基础与认读"},
    "advanced": {"name_zh": "提升段", "short_name": "提升", "package_zh": "提升课程包",
                 "role": "第二轮：完成学段累计目标与阅读输出"},
}
STAGE_COMPLETION_NOTE_V191 = "学段达标 = 基础段 + 提升段；只完成基础段不等于达到该学段累计目标。"
COUNTING_NOTE_V191 = (
    "本项目词量均为“可入课内容词”，不含功能词、数词、专名、缩写、屈折形式与高敏感词；"
    "它不是总词目数，也不是学生已掌握词量。功能词由每周句型与词境读本承担。"
)

# 学校同步节奏参考（每学年按约 36 个教学周折算）；应用内 267 周是每周 5 天的加速自学周，不是学校学年周。
STAGE_SCHOOL_WEEKS_V191: Dict[str, int] = {
    "primary_low": 72, "primary_mid": 72, "primary_high": 72, "bridge": 18,
    "junior": 108, "senior": 108, "cet4": 36, "cet6": 50,
}

# 学段内里程碑：stage_week 为从本学段第 1 周起累计的建议周次（按完整基础+提升序列）。
STAGE_MILESTONES_V191: Dict[str, List[Dict[str, Any]]] = {
    "primary_low": [
        {"label": "预备/启航认读（150）", "cumulative_words": 150, "stage_week": 15, "kind": "exit",
         "note": "对应小学低年级/零起点启航；以听音、认读为主，不要求全部拼写。"},
    ],
    "primary_mid": [
        {"label": "一级感知与拼读（390）", "cumulative_words": 390, "stage_week": 20, "kind": "exit",
         "note": "一年级起点/三年级起点均可使用；重点是可认读、可跟读、可完成简单交际。"},
    ],
    "primary_high": [
        {"label": "义教二级小学出口对照（640）", "cumulative_words": 640, "stage_week": 25, "kind": "exit",
         "note": "对照 505 词 + 100–300 拓展的 600–800 区间；640 为区间偏下、偏稳路径。"},
    ],
    "bridge": [
        {"label": "小初衔接（780）", "cumulative_words": 780, "stage_week": 14, "kind": "exit",
         "note": "可选衔接段；若跳过，初中结业累计会少 140 词，需在初中阶段补漏。"},
    ],
    "junior": [
        {"label": "三级基础出口（约 1,600）", "cumulative_words": 1600, "stage_week": 41, "kind": "checkpoint",
         "note": "完成本学段第 41 周时达到约 1,600 词，对应义教三级基础量级，可作全体学生阶段检查点。"},
        {"label": "三级+ / 中考提升出口（1,800）", "cumulative_words": 1800, "stage_week": 51, "kind": "exit",
         "note": "完整完成本学段后达到 1,800 词，接近三级+ 基础量级，适合中考与高中衔接。"},
    ],
    "senior": [
        {"label": "高中必修（约 2,100）", "cumulative_words": 2100, "stage_week": 12, "kind": "checkpoint",
         "note": "高中必修约 2,000–2,100 词；本路径在第 12 周末达到 2,100 词，可作高中毕业/学业水平考试检查点。"},
        {"label": "选择性必修 / 高考（3,200）", "cumulative_words": 3200, "stage_week": 56, "kind": "exit",
         "note": "高中选择性必修约 3,000–3,200 词；本路径在高中结束达到 3,200 词上限。"},
    ],
    "cet4": [
        {"label": "CET-4 课程出口（4,100 个内容词）", "cumulative_words": 4100, "stage_week": 36, "kind": "exit",
         "note": "覆盖自有 cet4_core 过滤后可入课池 98.5%；常见备考约 4,000–4,500 词，本项目按内容词口径。"},
    ],
    "cet6": [
        {"label": "CET-6 课程出口（5,600 个内容词）", "cumulative_words": 5600, "stage_week": 50, "kind": "exit",
         "note": "覆盖自有 cet6_core 过滤后可入课池 99.1%；常见备考约 5,500–6,000 词，不声称覆盖 2016 官方大纲词表。"},
    ],
}

PLACEMENT_POLICY_V191: Dict[str, Any] = {
    "title": "54 题起点诊断",
    "item_count": 54,
    "items_per_band": 6,
    "purpose": "给出课程起点建议，不是标准化考试，不是词汇量测量，不排名、不预测成绩。",
    "not_vocabulary_size_estimate": True,
    "prerequisite_note": (
        "54 题只抽样各带 6 题，不能验证前置学段的全部词汇。若直接进入高中、CET-4 或 CET-6，"
        "请把累计数字视为课程路径目标，而不是已掌握词量；建议先用第 1 周复习前置高频词，或由教师做补漏。"
    ),
    "thresholds_are_expert_cut_scores": True,
}
CET_OFFICIAL_NOTE_V191 = (
    "全国大学英语四、六级考试大纲（2016 年修订版）附有词表，共 5,418 个词目，其中六级词用★标出；"
    "本项目未复制、未逐词对照该官方词表，cet4_core / cet6_core 为自有累计预设。"
    "4,100 / 5,600 仅表示对自有预设可入课内容词池的覆盖，不代表官方大纲覆盖率；"
    "常见备考资料常按四级约 4,500、六级约 5,500–6,000（含派生词等）统计，口径不同。"
)

# 八学段新词量与每周负载：覆盖小学至大学四六级，共 5,600 词。
STAGE_SPECS_V191: Dict[str, Dict[str, Any]] = {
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
    "cet4": {
        "name_zh": "大学四级（CET-4）", "short_name": "四级", "total_words": 900,
        "core_words": 500, "advanced_words": 400, "week_words": 25,
        "core_weeks": 20, "advanced_weeks": 16, "weeks": 36, "daily_minutes": 25,
        "cefr_hint": "B2（参考）", "source_preset": "cet4_core",
        "curriculum_range": "大学英语四级备考（累计 4,100 个内容词）",
    },
    "cet6": {
        "name_zh": "大学六级（CET-6）", "short_name": "六级", "total_words": 1500,
        "core_words": 750, "advanced_words": 750, "week_words": 30,
        "core_weeks": 25, "advanced_weeks": 25, "weeks": 50, "daily_minutes": 30,
        "cefr_hint": "B2–C1（参考）", "source_preset": "cet6_core",
        "curriculum_range": "大学英语六级备考（累计 5,600 个内容词）",
    },
}

CUMULATIVE_TARGETS_V191 = {
    "primary_low": 150,
    "primary_mid": 390,
    "primary_high": 640,
    "bridge": 780,
    "junior": 1800,
    "senior": 3200,
    "cet4": 4100,
    "cet6": 5600,
}

CURRICULUM_BENCHMARKS_V191 = [
    {"key": "primary_2", "label": "义教课标 2022 二级（小学毕业）", "range": [500, 800],
     "note": "约 500 词 + 100~300 拓展词；本路径小学阶段累计 640 词。"},
    {"key": "junior_3plus", "label": "义教课标 2022 三级/三级+（初中毕业）", "range": [1600, 2000],
     "note": "约 1,600~1,800 词 + 拓展；本路径初中结束累计 1,800 词。"},
    {"key": "senior_selective", "label": "高中课标 2017 版 2020 修订 选择性必修", "range": [3000, 3200],
     "note": "必修 2,000~2,100，选择性必修 3,000~3,200；本路径高中结束累计 3,200 词。"},
    {"key": "senior_elective", "label": "高中课标选修提高类（参考）", "range": [4000, 4200],
     "note": "本路径不把选修提高词硬塞进高中必修/选择性必修；另设高中选修提高可选分支，从 senior_elective 剩余可入课内容词补约 665 词 / 27 周（累计约 3,865 内容词，对应 4,200 预设量级）。"},
    {"key": "cet4", "label": "大学英语四级 CET-4（常见备考参考）", "range": [4000, 4500],
     "note": "官方 2016 大纲词表共 5,418 个词目（六级词加星）；常见备考资料多称四级约 4,500 词（各机构约 4,000–4,500）。本项目未使用官方词表，完成 CET-4 后累计 4,100 个可入课内容词，覆盖自有 cet4_core 过滤后可入课池 98.5%。"},
    {"key": "cet6", "label": "大学英语六级 CET-6（常见备考参考）", "range": [5500, 6000],
     "note": "常见口径约 5,500–6,000 词；官方 2016 大纲词表总量为 5,418 个词目（含六级加星词）。本项目按自有 cet6_core 预设，完成 CET-6 后累计 5,600 个可入课内容词，覆盖其过滤后可入课池 99.1%；不声称覆盖官方词表。"},
]

# 功能词/数词/缩写等不进入“新词配额”，由每周句型与读本承担；避免用 they / seven / mr 充数。
_EXCLUDED_POS_V191 = frozenset({
    "art", "prep", "conj", "pron", "det", "num", "interj", "aux", "part", "modal", "abbr",
})
_EXCLUDED_ENTRY_TYPES_V191 = frozenset({"proper_name", "abbreviation", "inflected"})
_EXCLUDED_CONTENT_FLAGS_V191 = frozenset({"high", "medium"})
# 不占新词配额的封闭类副词/应答词/疑问词：由句型与读本承担
_EXCLUDED_CLOSED_CLASS_V191 = frozenset("""
not no yes now then there here too also only just very so as how when where why what who
which whose whom out up down off over again back still even ever never always often
sometimes usually please thanks thank hello hi bye well
""".split())

# 常见不规则屈折/过去式，即便词库 entry_type 未标 inflected 也不纳入新词配额。
_IRREGULAR_FORMS_V191 = frozenset("""
were was been am is are did does done had has have having saw seen felt men women children
feet teeth mice geese went gone came made took taken gave given knew known thought brought
bought found told said left kept slept met sat ran began begun wrote written spoke spoken
broke broken chose chosen drove driven ate eaten fell fallen grew grown drew drawn flew flown
threw thrown wore worn tore torn swore sworn forgot forgotten hid hidden rode ridden rose
risen sang sung swam swum drank drunk rang rung sank sunk sprang sprung shrank shrunk
struck stuck
""".split())

THEMES_V191: Dict[str, List[str]] = {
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
    "cet4": [
        "校园迎新", "选课与学习计划", "图书馆资源", "宿舍生活", "食堂与饮食", "社团招新",
        "晨读与自修", "数字学习工具", "英语听力策略", "阅读与笔记", "词汇与搭配", "写作结构",
        "口语表达", "校园志愿活动", "运动与健康", "睡眠与效率", "时间管理", "兼职与责任",
        "消费与预算", "网络与信息辨别", "城市探索", "公共交通", "旅行计划", "文化差异",
        "中国传统节日", "博物馆与展览", "艺术与音乐", "电影与叙事", "科技与日常", "人工智能初识",
        "环境与低碳", "职业兴趣", "面试与自我介绍", "团队合作", "阶段复盘", "四级综合展示",
    ],
    "cet6": [
        "学术阅读方法", "论证与证据", "信息检索", "数据与图表", "研究方法入门", "逻辑与推理",
        "文化比较", "媒介与舆论", "科技伦理", "人工智能与社会", "气候变化与治理", "能源转型",
        "生物多样性", "公共卫生", "心理健康", "城市化与社区", "老龄化社会", "教育公平",
        "职业发展与技能", "创新创业", "经济与全球化", "消费与社会责任", "法律与公民", "文化遗产保护",
        "语言与身份", "跨文化沟通", "文学与人生", "艺术与社会", "纪录片与真实", "科学传播",
        "网络安全", "数据隐私", "自动化与就业", "科研诚信", "学术写作", "文献综述",
        "图表描述", "演讲与说服", "谈判与协商", "项目策划", "风险评估", "公共政策入门",
        "可持续发展目标", "全球合作", "区域发展", "青年与社会参与", "阶段复盘一", "阶段复盘二",
        "六级综合展示", "毕业与终身学习",
    ],
}

_PASSAGE_BANDS_V191 = {
    "primary_low": ["G1"],
    "primary_mid": ["G2"],
    "primary_high": ["G3"],
    "bridge": ["G3", "G4"],
    "junior": ["G4", "G5"],
    "senior": ["G5", "G6", "G7"],
    "cet4": ["G5", "G6", "G7"],
    "cet6": ["G5", "G6", "G7"],
}

STORAGE_POLICY_V191: Dict[str, Any] = {
    **copy.deepcopy(v188.STORAGE_POLICY_V188),
    "schema": STORAGE_SCHEMA_V191,
    "local_storage_prefix": "cijie_learning_loop_v191_state_",
    "profiles_key": "cijie_learning_loop_v191_profiles",
    "current_profile_key": "cijie_learning_loop_v191_current_profile",
    "legacy_prefixes": [
        "cijie_learning_loop_v190_state_",
        "cijie_learning_loop_v188_state_",
        "cijie_learning_loop_v187_state_",
        "cijie_learning_loop_v186_state_",
        "cijie_learning_loop_v185_state_",
    ],
    "legacy_exact_fallbacks": [
        "cijie_learning_loop_v185_state",
        "cijie_learning_loop_v184_state",
    ],
    "idb_name": "cijie_learning_v191",
}

PWA_POLICY_V191: Dict[str, Any] = {
    **copy.deepcopy(v188.PWA_POLICY_V188),
    "schema": PWA_SCHEMA_V191,
    "name": "词阶 CiJie 学习闭环 6.1（离线 PWA）",
    "cache_name": "cijie-pwa-v1.91.0",
}


# ---------------------------------------------------------------------------
# 预设与过滤
# ---------------------------------------------------------------------------

@lru_cache(maxsize=16)
def preset_words_v191(preset: str) -> Tuple[str, ...]:
    """返回项目原创累计预设的有序词表（按原预设排序，不复制任何外部词表）。"""
    rows = list(v184._lexicon_by_word().values())
    selected = select_school_preset(rows, preset)
    return tuple(v184._norm(r.get("word")) for r in selected if v184._norm(r.get("word")))


def _excluded_reason_v191(word: str, row: Mapping[str, Any]) -> Optional[str]:
    w = v184._norm(word)
    if not w or len(w) <= 1:
        return "empty_or_single_letter"
    pos = str(row.get("pos") or "").strip().lower()
    if pos in _EXCLUDED_POS_V191:
        return "function_or_number_word"
    if w in _EXCLUDED_CLOSED_CLASS_V191:
        return "closed_class_grammar_word"
    entry_type = str(row.get("entry_type") or "base").strip().lower()
    if entry_type in _EXCLUDED_ENTRY_TYPES_V191:
        return f"entry_type_{entry_type}"
    if w in _IRREGULAR_FORMS_V191:
        return "irregular_inflected_form"
    flag = str(row.get("content_flag") or "none").strip().lower()
    if flag in _EXCLUDED_CONTENT_FLAGS_V191:
        return f"content_flag_{flag}"
    return None


def eligible_preset_words_v191(preset: str) -> Tuple[str, ...]:
    """按项目统一口径过滤后的预设词表：无功能词/数词/专名/屈折/高敏感词。"""
    lex = v184._lexicon_by_word()
    out: List[str] = []
    seen: set = set()
    for w in preset_words_v191(preset):
        if w in seen:
            continue
        row = lex.get(w)
        if not row or _excluded_reason_v191(w, row):
            continue
        seen.add(w)
        out.append(w)
    return tuple(out)


def _split_words_by_band_v191(words: Sequence[str]) -> Dict[str, List[str]]:
    lex = v184._lexicon_by_word()
    out: Dict[str, List[str]] = {}
    for w in words:
        band = str((lex.get(w) or {}).get("grade_band") or "")
        out.setdefault(band, []).append(w)
    return out


def _balanced_g1_pick_v191(pool: Sequence[str], lex: Mapping[str, Mapping[str, Any]],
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
def _select_stage_words_v191() -> Dict[str, Any]:
    """从累计预设中按八学段切分 5,600 词；全程排除功能词/数词/专名/屈折/高敏感词。"""
    lex = v184._lexicon_by_word()
    primary = list(eligible_preset_words_v191("primary_core"))
    junior = list(eligible_preset_words_v191("junior_core"))
    senior = list(eligible_preset_words_v191("senior_core"))
    elective = list(eligible_preset_words_v191("senior_elective"))
    cet4_pool = list(eligible_preset_words_v191("cet4_core"))
    cet6_pool = list(eligible_preset_words_v191("cet6_core"))

    used: set = set()
    stage_words: Dict[str, List[str]] = {}
    source_trace: Dict[str, Dict[str, Any]] = {}

    def base_trace(**kw) -> Dict[str, int]:
        out = {"from_primary_core": 0, "from_junior_core": 0, "from_senior_core": 0,
               "from_senior_elective": 0, "from_cet4_core": 0, "from_cet6_core": 0}
        out.update(kw)
        return out

    def take(pool: Sequence[str], n: int, predicate=None) -> List[str]:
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
    low = _balanced_g1_pick_v191(primary, lex, {"verb": 15, "adj": 30, "noun": 105}, 150)
    for w in low:
        used.add(w)
    stage_words["primary_low"] = low
    source_trace["primary_low"] = base_trace(from_primary_core=len(low))

    # 2. 小学中：G2，来自 primary_core 的安全内容词
    mid = take(primary, 240, lambda w: lex[w].get("grade_band") == "G2")
    stage_words["primary_mid"] = mid
    source_trace["primary_mid"] = base_trace(from_primary_core=len(mid))

    # 3. 小学高：用完 primary_core 剩余内容词；不足部分从 junior_core 的 G3 高频补
    high = take(primary, 250)
    from_pc = len(high)
    if len(high) < 250:
        high += take(junior, 250 - len(high), lambda w: lex[w].get("grade_band") == "G3")
    stage_words["primary_high"] = high
    source_trace["primary_high"] = base_trace(from_primary_core=from_pc, from_junior_core=len(high) - from_pc)

    # 4. 小初衔接：junior_core 的 G3/G4 衔接池，按预设顺序取 140 词
    bridge = take(junior, 140, lambda w: lex[w].get("grade_band") in ("G3", "G4"))
    stage_words["bridge"] = bridge
    source_trace["bridge"] = base_trace(from_junior_core=len(bridge))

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
    source_trace["junior"] = base_trace(from_junior_core=len(jr_take), from_senior_core=sr_extra_n,
                                        from_senior_elective=elec_extra_n)

    # 6. 高中：先吃尽 senior_core 剩余安全内容词，再从 senior_elective 补足（当前为 28 词）
    remaining_senior = [w for w in senior if w not in used]
    sr_take = take(senior, min(1400, len(remaining_senior)))
    sr_extra = take(elective, 1400 - len(sr_take))
    stage_words["senior"] = sr_take + sr_extra
    source_trace["senior"] = base_trace(from_senior_core=len(sr_take), from_senior_elective=len(sr_extra))

    # 7. 大学四级：从 cet4_core 剩余可入课内容词按预设顺序取 900 词，累计 4,100
    c4_take = take(cet4_pool, 900)
    stage_words["cet4"] = c4_take
    source_trace["cet4"] = base_trace(from_cet4_core=len(c4_take))

    # 8. 大学六级：先补齐 cet4_core 尚未使用的可入课词，再从 cet6_core 补足 1,500 词；
    #    这样 CET-6 累计前缀对 cet4_core 可入课池达到 100% 嵌套，而不是留下 51 词缺口。
    c6_c4_fill = take(cet4_pool, 1500)
    c6_take = c6_c4_fill + take(cet6_pool, 1500 - len(c6_c4_fill))
    stage_words["cet6"] = c6_take
    source_trace["cet6"] = base_trace(from_cet4_core=len(c6_c4_fill), from_cet6_core=len(c6_take) - len(c6_c4_fill))

    totals = {k: len(v) for k, v in stage_words.items()}
    expected = {k: STAGE_SPECS_V191[k]["total_words"] for k in STAGE_ORDER_V191}
    if totals != expected:
        raise ValueError(f"v191 stage word counts mismatch: {totals} != {expected}")
    total_expected = sum(expected.values())
    if total_expected != 5600:
        raise ValueError(f"v191 total target mismatch: {total_expected}")
    if len(used) != total_expected:
        raise ValueError(f"v191 course word total mismatch: {len(used)}")
    if len(stage_words["cet4"]) != 900 or len(stage_words["cet6"]) != 1500:
        raise ValueError("v191 CET stage word count mismatch")
    for code, ws in stage_words.items():
        for w in ws:
            row = lex.get(w) or {}
            reason = _excluded_reason_v191(w, row)
            if reason:
                raise ValueError(f"v191 excluded word leaked into {code}: {w} ({reason})")
    return {
        "stage_words": stage_words,
        "source_trace": source_trace,
        "pool_sizes": {
            "primary_core_eligible": len(primary),
            "junior_core_eligible": len(junior),
            "senior_core_eligible": len(senior),
            "senior_elective_eligible": len(elective),
            "cet4_core_eligible": len(cet4_pool),
            "cet6_core_eligible": len(cet6_pool),
        },
    }


def optional_branches_v191() -> List[Dict[str, Any]]:
    """高中选修提高等可选分支：不插入八学段线性路径，只给出词量与周数说明。

    当前 senior 累计 3,200 词已经覆盖 senior_elective 的绝大部分；剩余可入课内容词约 665 个，
    对应 4,200 累计预设中扣除过滤词后的内容词口径。该分支与 CET-4 为并行拔高关系，
    不作为 CET-4 的前置阶段。
    """
    sel = _select_stage_words_v191()
    used: set = set()
    for code in ("primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior"):
        used.update(sel["stage_words"][code])
    elective = [w for w in eligible_preset_words_v191("senior_elective") if w not in used]
    if not elective:
        return []
    week_words = 25
    weeks = (len(elective) + week_words - 1) // week_words
    # 使用第 7 且仅用于说明的排序（保持预设顺序）
    return [{
        "code": "senior_elective_optional",
        "name_zh": "高中选修提高（可选分支）",
        "after_stage": "senior",
        "base_cumulative_words": CUMULATIVE_TARGETS_V191["senior"],
        "additional_words": len(elective),
        "target_cumulative_words": CUMULATIVE_TARGETS_V191["senior"] + len(elective),
        "approx_benchmark_total_words": 4200,
        "week_words": week_words,
        "weeks": weeks,
        "source_preset": "senior_elective",
        "note": (
            f"从 senior_elective 剩余可入课内容词中取 {len(elective)} 词，约 {weeks} 周（每周 {week_words} 词）；"
            "对应高中课标选修提高类约 4,000–4,200 词的量级。该分支与 CET-4 并行，不插入八学段线性主路径，"
            "也不作为 CET-4 前置。"
        ),
        "synthetic": True, "human_review": False,
    }]


def _preset_accounting_v191() -> List[Dict[str, Any]]:
    """对外说明 11 档自有累计预设的“总词目 / 可入课内容词 / 被过滤词”口径。"""
    out: List[Dict[str, Any]] = []
    for preset in ("primary_basic", "primary_core", "junior_basic", "junior_core",
                   "senior_compulsory", "senior_basic", "senior_selective", "senior_core",
                   "senior_elective", "cet4_core", "cet6_core"):
        all_ws = preset_words_v191(preset)
        elig = eligible_preset_words_v191(preset)
        out.append({
            "preset": preset,
            "preset_total_words": len(all_ws),
            "eligible_content_words": len(elig),
            "filtered_out_words": max(0, len(all_ws) - len(elig)),
            "note": "preset_total_words 含功能词/数词/专名/屈折/高敏感词；eligible_content_words 才是课程选词池。",
        })
    return out


# ---------------------------------------------------------------------------
# 课程包构建
# ---------------------------------------------------------------------------

def _daily_groups_v191(words: Sequence[Mapping[str, Any]], days: int = WEEKLY_DAYS_V191) -> List[List[Mapping[str, Any]]]:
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


def _phase_for_week_v191(week: int, total: int) -> Tuple[str, str]:
    ratio = week / max(1, total)
    if ratio <= 0.30:
        return "打基础", "听音、认读、拼写"
    if ratio <= 0.60:
        return "扩展", "语境阅读、句型与搭配"
    if ratio <= 0.85:
        return "综合", "周输出与复盘"
    return "展示", "阶段作品与自评"


def _checkpoint_weeks_v191(total: int) -> set:
    marks = {max(1, round(total * k / 4.0)) for k in range(1, 5)}
    return marks


def _themes_for_track_v191(stage: str, track: str, count: int) -> List[str]:
    code = stage
    spec = STAGE_SPECS_V191[code]
    all_themes = THEMES_V191[code]
    offset = 0 if track == "core" else int(spec["core_weeks"])
    chosen = all_themes[offset:offset + count]
    if len(chosen) < count:
        # 理论上周数已与主题表人数对齐；不足时用阶段复习主题补齐，避免越界
        idx = len(chosen) + 1
        while len(chosen) < count:
            chosen.append(f"{spec['name_zh']}阶段复习 {idx}")
            idx += 1
    return chosen


def _passages_for_stage_v191(stage: str, count: int) -> List[Dict[str, Any]]:
    bands = set(_PASSAGE_BANDS_V191[stage])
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


def _build_weekly_reader_v191(stage: str, track: str, week_no: int, theme: str,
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
        "id": f"wr190_{stage}_{track}_w{week_no:02d}",
        "title": f"Week {week_no} Word Scenes",
        "grade_band": fallback_band,
        "theme": theme,
        "genre": "word_scenes_reader",
        "schema": "cijie-weekly-reader-v191-1.0",
        "text": "\n\n".join(paragraphs),
        "zh": " ".join(zh_parts),
        "questions": questions,
        "target_words": list(target_words),
        "paragraphs": len(paragraphs),
        "source": "cijie_original_example_sentences_v191",
        "cohesion_note": f"由本周 {n} 个目标词的原创语境句按 5 个学习日分组组成，用于目标词在语境中复现；不是连续叙事故事。",
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
    }


def _word_tiers_v191(stage: str, target_words: Sequence[str], cards_by_word: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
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


def _build_pack_v191(stage: str, track: str, words: Sequence[str], cards: List[Dict[str, Any]]) -> Dict[str, Any]:
    spec = STAGE_SPECS_V191[stage]
    week_words = int(spec["week_words"])
    week_count = len(cards) // week_words
    if len(cards) != week_count * week_words:
        raise ValueError(f"{stage}/{track}: {len(cards)} not divisible by week_words {week_words}")
    themes = _themes_for_track_v191(stage, track, week_count)
    wk_words = [cards[i * week_words:(i + 1) * week_words] for i in range(week_count)]
    cards_by_word = {str(c["w"]): c for c in cards}
    ext_passages = _passages_for_stage_v191(stage, week_count)
    checkpoints = _checkpoint_weeks_v191(week_count)
    stage_band_default = str((cards[0].get("band") if cards else "G1") or "G1")
    base_plan = v182_stage_path(stage)
    stage_expect = {
        "cet4": "4–5 句或 80–120 词：有主题句、例证与总结，使用连接词",
        "cet6": "5–6 句或 120–180 词：有明确论点、证据与限定条件，体现学术语域",
    }.get(stage) or v184.STAGE_EXPECTATION_V184[stage]
    weeks: List[Dict[str, Any]] = []
    for i in range(week_count):
        wk = i + 1
        theme = themes[i]
        words_i = wk_words[i]
        target = [c["w"] for c in words_i]
        daily = [[c["w"] for c in day] for day in _daily_groups_v191(words_i)]
        phase, phase_focus = _phase_for_week_v191(wk, week_count)
        reader = _build_weekly_reader_v191(stage, track, wk, theme, target, cards_by_word, stage_band_default)
        lex_set = set(v184._lexicon_by_word().keys())
        readability = v186._reader_metrics_v186(reader, target, lex_set)
        task = v184.OUTPUT_TASKS_CYCLE[(wk - 1) % len(v184.OUTPUT_TASKS_CYCLE)] if hasattr(v184, "OUTPUT_TASKS_CYCLE") else v182_output_task(wk)
        output = copy.deepcopy(task)
        output["prompt"] = (f"从本周 {len(target)} 个目标词中选 3–6 个，" + str(output.get("prompt") or "完成一次口头或书面输出。")
                            + "（" + stage_expect + "）")
        phonics = copy.deepcopy(v184.PHONICS_SUPPORT[(wk - 1) % len(v184.PHONICS_SUPPORT)])
        lang = copy.deepcopy(v184.LANGUAGE_FOCUS_V184[(wk - 1) % len(v184.LANGUAGE_FOCUS_V184)])
        lang["stage_expectation"] = stage_expect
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
            "word_tiers": _word_tiers_v191(stage, target, cards_by_word),
            "grammar_scope": v186._grammar_block_v186(stage if stage in v184.STAGE_ORDER_V184 else "senior", wk, week_count),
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
        "schema": COURSE_PACK_SCHEMA_V191,
        "version": __version__,
        "stage": stage,
        "name_zh": spec["name_zh"],
        "grade_bands": sorted({str(c.get("band") or "") for c in cards}),
        "display_bands": _display_bands_v191(stage, cards),
        "source_preset": spec["source_preset"],
        "daily_minutes": int(spec["daily_minutes"]),
        "weeks_count": week_count,
        "week_words": week_words,
        "word_count": len(cards),
        "track": track,
        "track_key": track,
        "track_name_zh": TRACK_LABELS_V191[track]["package_zh"],
        "track_label_zh": TRACK_LABELS_V191[track]["name_zh"],
        "next_track": next_track,
        "next_track_name_zh": TRACK_LABELS_V191[next_track]["package_zh"] if next_track else None,
        "completion_rule": "stage_target_requires_core_plus_advanced",
        "completion_note": STAGE_COMPLETION_NOTE_V191,
        "next_track_hint": ("完成本学段基础段后，进入同主题提升段课程包；两段合计才达到本学段累计目标。"
                            if track == "core" else
                            "完成提升段后，回到课程地图按本学段累计预设继续拓展阅读；每周词境读本可反复朗读用于复习。"),
        "cards": cards,
        "weeks": weeks,
        "stats": v184._course_stats(cards, weeks),
        "boundary": _boundary_v191(),
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "not_official_curriculum": True,
    }


def _display_bands_v191(stage: str, cards: Sequence[Mapping[str, Any]]) -> List[str]:
    bands = sorted({str(c.get("band") or "") for c in cards})
    spec = STAGE_SPECS_V191[stage]
    return bands or ["G1"]


def v182_stage_path(code: str) -> Dict[str, Any]:
    from .learning_loop_v182 import stage_path
    if code == "cet4":
        base = stage_path("senior")
        base.update({"code": "cet4", "name_zh": "大学四级（CET-4）", "short_name": "四级", "cefr_hint": "B2（参考）",
                     "focus": ["四级高频学术与校园词汇", "长对话与篇章听力", "仔细阅读与信息匹配", "应用文与议论文写作", "口头陈述与小组讨论"],
                     "can_do": ["读懂校园、社会、科技与文化类中等难度文章", "听懂较长对话与短文并抓住主旨与细节", "围绕熟悉话题写出结构清晰的短文与邮件", "用英语完成自我介绍、观点陈述与简单讨论"]})
        return base
    if code == "cet6":
        base = stage_path("senior")
        base.update({"code": "cet6", "name_zh": "大学六级（CET-6）", "short_name": "六级", "cefr_hint": "B2–C1（参考）",
                     "focus": ["六级学术词汇与抽象表达", "学术讲座与长篇听力", "长篇阅读与论证分析", "学术写作与图表描述", "口头汇报与观点交锋"],
                     "can_do": ["读懂学术说明文、评论与长篇议论文的论证结构", "听懂学术讲座与较长对话并记录关键信息", "就社会与科技议题写出有论据的短文", "围绕公共议题进行有条理的口头陈述与回应"]})
        return base
    return stage_path(code)


def v182_output_task(week: int) -> Dict[str, Any]:
    from .learning_loop_v182 import OUTPUT_TASKS_CYCLE
    return copy.deepcopy(OUTPUT_TASKS_CYCLE[(week - 1) % len(OUTPUT_TASKS_CYCLE)])


# ---------------------------------------------------------------------------
# 大学四级 / 六级：锚定故事、音频台账、可读性与定级扩展
# ---------------------------------------------------------------------------

_CET_STORY_RAW_V191 = [
    {
        "id": "as190_cet4_01", "stage": "cet4", "title": "A Morning at the Gallery",
        "genre": "narrative", "theme": "campus and city culture",
        "text": ("On Saturday, a university student named Mei visits a small city gallery. She stops in front of a photograph of the night sky "
                 "and reads the guidance card beside it. The picture makes her think about the universe and her own destiny. A passenger "
                 "from the morning bus stands nearby and asks her to explain the image. Mei feels a little embarrassed at first, because "
                 "she is not sure about the probability of every fact she remembers. Still, she speaks slowly and points to the notes on "
                 "the wall. The visitor thanks her and says that her explanation was clear. On her way home, Mei writes down three new "
                 "words from the card and plans to return next week."),
        "zh": ("星期六，大学生梅来到一座小型城市美术馆。她停在一张夜空照片前，读着旁边的导览说明卡。照片让她想到宇宙，也想到自己的命运。"
               "一位早晨同车的乘客站在旁边，请她解释这张图片。梅起初有些不好意思，因为她不确定自己记住的每个事实有多大的可信度。"
               "她还是慢慢讲了起来，并指向墙上的注释。那位参观者向她道谢，说她的解释很清楚。回家的路上，梅从卡片上记下三个新词，"
               "并打算下周再来。"),
        "questions": [
            {"q": "Where does Mei go on Saturday?", "answer": "She goes to a small city gallery."},
            {"q": "What is the photograph about?", "answer": "It is a photograph of the night sky."},
            {"q": "Why does Mei feel embarrassed at first?", "answer": "Because she is not sure about the probability of every fact she remembers."},
            {"q": "What does Mei plan to do next week?", "answer": "She plans to return to the gallery."},
        ],
    },
    {
        "id": "as190_cet4_02", "stage": "cet4", "title": "The Science Fair Table",
        "genre": "narrative", "theme": "science and teamwork",
        "text": ("At the college science fair, a team of students sets up a table with a tiny specimen under a glass box. Their poster explains "
                 "how gravity affects a falling object and how a wireless sensor records the result. One member is clumsy with the tools, so "
                 "she works slowly and wisely checks each step. The team does not follow a conventional design; they choose a gigantic model "
                 "to make the idea easier to see. A visitor asks a question that causes some controversy, but the students persist and "
                 "successfully interpret their data. They anticipate that the next test will take two weeks. Their teacher says the project "
                 "is heroic in its patience, not in its size."),
        "zh": ("在大学科学展上，一队学生摆好展台，玻璃盒下放着一份微小的标本。他们的海报解释了重力如何影响下落物体，以及无线传感器如何记录结果。"
               "一名成员用工具不太熟练，所以她做得很慢，并明智地检查每一步。团队没有采用常规设计，而是做了一个巨大的模型，让想法更容易被看见。"
               "一位参观者提出的问题引起了一些争议，但学生们坚持下来，并成功解读了数据。他们预计下一次测试需要两周。老师说，这个项目的可贵之处"
               "在于耐心，而不在于规模。"),
        "questions": [
            {"q": "What is under the glass box?", "answer": "A tiny specimen."},
            {"q": "Why does the team choose a gigantic model?", "answer": "To make the idea easier to see."},
            {"q": "What do the students do after the visitor's question?", "answer": "They persist and successfully interpret their data."},
            {"q": "What does the teacher praise about the project?", "answer": "Its patience."},
        ],
    },
    {
        "id": "as190_cet6_01", "stage": "cet6", "title": "The Letters in the Library",
        "genre": "narrative", "theme": "academic reading and reflection",
        "text": ("After a long semester at the institute, a student named Alex finds an old box of correspondence in the library. The letters are "
                 "sentimental and expressive, and they describe how a teacher kept a wild bird in a safe enclosure until its wing healed. "
                 "Thereafter, the teacher would release it near the river. Alex reads the letters late into the night. Her uncertainty about "
                 "her own research slowly turns into a spontaneous idea: she will compare the letters with a modern lecture on animal care. "
                 "The next morning, she rides her vehicle to the station and checks the schedule. During the lecture, she notices that two "
                 "speakers talk simultaneously, yet each offers a different view. Afterward, Alex records the main points in her notebook and "
                 "decides to write a careful essay."),
        "zh": ("在学院度过漫长的一学期后，学生亚历克斯在图书馆发现了一箱旧信件。这些信感情细腻、表达真切，描述了老师怎样把一只野鸟放在安全的围栏里，"
               "直到它的翅膀痊愈。此后，老师会在河边把它放归自然。亚历克斯读到深夜。她对自己研究的不确定感，慢慢变成了一个自发的想法："
               "把这些信与一场关于动物照护的现代讲座作比较。第二天早上，她骑车到车站，查看时间安排。讲座中，她注意到两位讲者同时发言，"
               "却各自给出了不同观点。之后，亚历克斯在笔记本上记下要点，决定写一篇认真的文章。"),
        "questions": [
            {"q": "Where does Alex find the old box of letters?", "answer": "In the library."},
            {"q": "Why did the teacher keep the bird in an enclosure?", "answer": "To keep it safe until its wing healed."},
            {"q": "What idea does Alex get from the letters?", "answer": "She will compare the letters with a modern lecture on animal care."},
            {"q": "What does Alex decide to write after the lecture?", "answer": "A careful essay."},
        ],
    },
    {
        "id": "as190_cet6_02", "stage": "cet6", "title": "The Campus Garden Plan",
        "genre": "narrative", "theme": "sustainability and public reasoning",
        "text": ("At a resident meeting in the college, students discuss how to use a small piece of land near the dormitory. One group wants a "
                 "flexible plan that can adapt to each season. Another group argues that a garden will have a positive impact on campus life "
                 "and help people regulate their stress. The students ensure that every chair and water pipe is placed safely, and they "
                 "resource the project with tools borrowed from a nearby farm. Their teacher says they must evaluate the potential cost and "
                 "perspective of each volunteer. Some members want to reject the plan because it takes too much time. In the end, the group "
                 "agrees to test a smaller scenario for one month and integrate what they learn into the final design. They hope the garden "
                 "will not diminish their study time but add a quiet place to rest."),
        "zh": ("在学院的一次住宿生会议上，学生们讨论如何使用宿舍附近的一小块土地。一组人希望有一个能随季节调整的灵活方案。另一组人认为，花园会给校园生活"
               "带来积极影响，并帮助大家调节压力。学生们确保每把椅子和每根水管都安装安全，还用从附近农场借来的工具为项目提供物资。老师说，他们必须评估"
               "潜在成本以及每位志愿者的视角。有些成员想否决这个计划，因为它太花时间。最后，大家同意先用一个月试验一个更小的方案，再把学到的东西融入"
               "最终设计。他们希望花园不会减少学习时间，而是增加一个安静的休息处。"),
        "questions": [
            {"q": "What are the students discussing at the meeting?", "answer": "How to use a small piece of land near the dormitory."},
            {"q": "What benefit does the garden bring according to one group?", "answer": "It will have a positive impact on campus life and help people regulate stress."},
            {"q": "Why do some members want to reject the plan?", "answer": "Because it takes too much time."},
            {"q": "What does the group agree to do in the end?", "answer": "To test a smaller scenario for one month and integrate what they learn into the final design."},
        ],
    },
]


def _stage_target_words_v191() -> Dict[str, set]:
    sel = _select_stage_words_v191()
    return {code: set(words) for code, words in sel["stage_words"].items()}


def load_anchor_stories_v191() -> List[Dict[str, Any]]:
    """12 篇 v1.87 原创锚定故事 + 4 篇 v1.91 大学阶段原创锚定故事。"""
    out: List[Dict[str, Any]] = []
    for s in v187.load_anchor_stories_v187():
        item = copy.deepcopy(dict(s))
        item["version"] = __version__
        out.append(item)
    lex = set(v184._lexicon_by_word().keys())
    stage_words = _stage_target_words_v191()
    for raw in _CET_STORY_RAW_V191:
        item = copy.deepcopy(raw)
        text = str(item.get("text") or "")
        toks = v186._tokens(text)
        known = sum(1 for t in toks if v186._is_known(t, lex))
        sw = stage_words.get(str(item.get("stage") or ""), set())
        focus = sorted(w for w in sw if any(v186._matches_target(t, {w}) for t in toks))
        item["schema"] = v187.ANCHOR_STORY_SCHEMA_V187
        item["version"] = __version__
        item["word_count"] = len(toks)
        item["known_word_coverage"] = round(known / len(toks), 3) if toks else 0.0
        item["focus_words"] = focus
        item["focus_word_count"] = len(focus)
        item["question_count"] = len(item.get("questions") or [])
        item["readability"] = {
            "word_count": len(toks), "known_word_coverage": item["known_word_coverage"],
            "focus_word_hits": len(focus), "focus_word_count_in_text": len(focus),
            "note": "文本工程指标，不代表真实学生可解码性测量。",
        }
        item["synthetic"] = True
        item["human_review"] = False
        item["original"] = True
        out.append(item)
    return out


def stories_by_stage_v191() -> Dict[str, List[Dict[str, Any]]]:
    out: Dict[str, List[Dict[str, Any]]] = {code: [] for code in STAGE_ORDER_V191}
    for s in load_anchor_stories_v191():
        if s.get("stage") in out:
            out[s["stage"]].append(s)
    return out


def audit_anchor_stories_v191(stories: Optional[Sequence[Mapping[str, Any]]] = None) -> Dict[str, Any]:
    rows = list(stories) if stories is not None else load_anchor_stories_v191()
    issues: List[Dict[str, Any]] = []
    ids: List[str] = []
    by_stage = {code: 0 for code in STAGE_ORDER_V191}
    for s in rows:
        sid = str(s.get("id") or "")
        ids.append(sid)
        st = str(s.get("stage") or "")
        if st in by_stage:
            by_stage[st] += 1
        text = str(s.get("text") or "")
        wc = int(s.get("word_count") or len(v186._tokens(text)))
        if wc < 60:
            issues.append({"id": sid, "issue": "word_count_lt_60", "value": wc})
        if wc > 350:
            issues.append({"id": sid, "issue": "word_count_gt_350", "value": wc})
        if float(s.get("known_word_coverage") or 0.0) < 0.95:
            issues.append({"id": sid, "issue": "low_known_coverage", "value": s.get("known_word_coverage")})
        if len(s.get("questions") or []) < 3:
            issues.append({"id": sid, "issue": "questions_lt_3"})
        if not str(s.get("zh") or "").strip():
            issues.append({"id": sid, "issue": "missing_zh"})
        if int(s.get("focus_word_count") or 0) < 3:
            issues.append({"id": sid, "issue": "focus_words_lt_3", "value": s.get("focus_word_count")})
        if "……" in text or "..." in text:
            issues.append({"id": sid, "issue": "ellipsis_placeholder"})
        for q in s.get("questions") or []:
            if not str(q.get("q") or "").strip() or not str(q.get("answer") or "").strip():
                issues.append({"id": sid, "issue": "empty_question_or_answer"})
                break
    for code, n in by_stage.items():
        if n != 2:
            issues.append({"stage": code, "issue": "stage_story_count_not_2", "value": n})
    if len(ids) != len(set(ids)):
        issues.append({"issue": "duplicate_story_ids", "count": len(ids) - len(set(ids))})
    wc = [int(s.get("word_count") or 0) for s in rows] or [0]
    known = [float(s.get("known_word_coverage") or 0.0) for s in rows] or [0.0]
    focus = [int(s.get("focus_word_count") or 0) for s in rows] or [0]
    return {
        "schema": v187.ANCHOR_STORY_SCHEMA_V187.replace("story", "story-audit") if False else "cijie-anchor-story-audit-v191-1.0",
        "version": __version__,
        "stories": len(rows), "unique_ids": len(set(ids)), "by_stage": by_stage,
        "avg_word_count": round(sum(wc) / len(wc), 1), "min_word_count": min(wc), "max_word_count": max(wc),
        "avg_known_word_coverage": round(sum(known) / len(known), 3), "min_known_word_coverage": round(min(known), 3),
        "avg_focus_words": round(sum(focus) / len(focus), 1), "min_focus_words": min(focus),
        "flagged": len(issues), "issues": issues, "passed": not issues,
        "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": "16 篇锚定故事为项目原创/AI 辅助原创，未经真人教师复核；覆盖八学段各 2 篇，不等同 267 周连续故事全覆盖。",
    }


def build_audio_manifest_v191(core: Mapping[str, Mapping[str, Any]],
                              advanced: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    """八学段音频生产与权属台账：单词 + 例句 + 每周读本 + 锚定故事，全部 pending，不随包。"""
    items: List[Dict[str, Any]] = []
    n = 0
    for track, collection in (("core", core), ("advanced", advanced)):
        for code in STAGE_ORDER_V191:
            for card in collection[code]["cards"]:
                n += 1
                w = str(card["w"])
                items.append({
                    "asset_id": f"W{n:04d}", "stage": code, "track": track, "kind": "word", "text": w,
                    "meaning_zh": card.get("zh", ""), "grade_band": card.get("band", ""),
                    "planned_filename": f"audio/word/{w}.mp3",
                    "status": "pending_own_recording_or_buyout_license", "bundled": False,
                    "rights_required": "original_recording_or_written_buyout_license", "sha256": "",
                })
    n = 0
    for track, collection in (("core", core), ("advanced", advanced)):
        for code in STAGE_ORDER_V191:
            for card in collection[code]["cards"]:
                n += 1
                w = str(card["w"])
                items.append({
                    "asset_id": f"S{n:04d}", "stage": code, "track": track, "kind": "sentence",
                    "text": str(card.get("ex") or ""), "meaning_zh": str(card.get("ex_zh") or ""),
                    "grade_band": card.get("band", ""), "planned_filename": f"audio/sentence/{w}.mp3",
                    "status": "pending_own_recording_or_buyout_license", "bundled": False,
                    "rights_required": "original_recording_or_written_buyout_license", "sha256": "",
                })
    n = 0
    for track, collection in (("core", core), ("advanced", advanced)):
        for code in STAGE_ORDER_V191:
            for wk in collection[code]["weeks"]:
                n += 1
                ps = wk.get("passage") or {}
                items.append({
                    "asset_id": f"P{n:04d}", "stage": code, "track": track, "kind": "passage",
                    "text": str(ps.get("text") or ""), "meaning_zh": str(ps.get("zh") or ""),
                    "grade_band": ps.get("grade_band", ""), "week": wk.get("week"),
                    "planned_filename": f"audio/passage/{ps.get('id')}.mp3",
                    "status": "pending_own_recording_or_buyout_license", "bundled": False,
                    "rights_required": "original_recording_or_written_buyout_license", "sha256": "",
                })
    for i, s in enumerate(load_anchor_stories_v191(), 1):
        items.append({
            "asset_id": f"A{i:04d}", "stage": s.get("stage"), "track": "anchor_story", "kind": "anchor_story",
            "text": str(s.get("text") or ""), "meaning_zh": str(s.get("zh") or ""),
            "grade_band": str(s.get("stage") or ""), "week": None,
            "planned_filename": f"audio/anchor_story/{s.get('id')}.mp3",
            "status": "pending_own_recording_or_buyout_license", "bundled": False,
            "rights_required": "original_recording_or_written_buyout_license", "sha256": "",
        })
    word_rows = sum(1 for x in items if x["kind"] == "word")
    sent_rows = sum(1 for x in items if x["kind"] == "sentence")
    passage_rows = sum(1 for x in items if x["kind"] == "passage")
    anchor_rows = sum(1 for x in items if x["kind"] == "anchor_story")
    return {
        "schema": "cijie-audio-manifest-v191-1.0", "version": __version__, "rows": len(items),
        "word_rows": word_rows, "sentence_rows": sent_rows, "passage_rows": passage_rows,
        "anchor_story_rows": anchor_rows, "bundled_audio_files": 0, "items": items,
        "stages": list(STAGE_ORDER_V191), "tracks": list(TRACK_ORDER_V191),
        "policy": {"bundled_audio_files": 0, "engine": "device_speechSynthesis_only",
                   "rights": "尚未随包音频；若制作，须使用自有录制或书面买断许可，逐文件登记权利人与校验和",
                   "not_pronunciation_assessment": True},
        "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": "本清单是音频生产与权属台账，不是已交付音频；随包音频 0 个，朗读仅调用设备本地语音。",
    }


def audit_readability_v191(core: Mapping[str, Mapping[str, Any]],
                           advanced: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    rows: List[Dict[str, Any]] = []
    for track, collection in (("core", core), ("advanced", advanced)):
        for code in STAGE_ORDER_V191:
            for wk in collection[code]["weeks"]:
                m = copy.deepcopy(wk.get("readability") or {})
                m.update({"stage": code, "track": track, "week": wk.get("week"),
                          "reading_mode": wk.get("reading_mode", "word_scenes_reader")})
                rows.append(m)
    n = len(rows) or 1
    cov = [r.get("target_word_coverage", 0.0) for r in rows]
    dens = [r.get("target_token_density", 0.0) for r in rows]
    known = [r.get("known_word_coverage", 0.0) for r in rows]
    wc = [r.get("word_count", 0) for r in rows]
    return {
        "schema": "cijie-readability-v191-1.0", "version": __version__,
        "passages": len(rows), "core_passages": sum(1 for r in rows if r["track"] == "core"),
        "advanced_passages": sum(1 for r in rows if r["track"] == "advanced"),
        "unique_passage_ids": len({r.get("passage_id") for r in rows}),
        "avg_target_word_coverage": round(sum(cov) / n, 3),
        "min_target_word_coverage": round(min(cov) if cov else 0.0, 3),
        "avg_target_token_density": round(sum(dens) / n, 3),
        "avg_known_word_coverage": round(sum(known) / n, 3),
        "min_known_word_coverage": round(min(known) if known else 0.0, 3),
        "avg_word_count": round(sum(wc) / n, 1),
        "min_word_count": min(wc) if wc else 0,
        "max_word_count": max(wc) if wc else 0,
        "low_target_coverage_rows": sum(1 for r in rows if r.get("low_target_coverage")),
        "low_known_coverage_rows": sum(1 for r in rows if r.get("low_known_coverage")),
        "rows": rows,
        "synthetic": True, "human_review": False, "real_student_data": False,
        "note": ("词境读本由本周目标词的原创语境句组成，目标词覆盖率与已知词覆盖率是文本工程指标；"
                 "不等于真实学生的可解码性测量，也不代表连续叙事阅读能力。"),
    }


def build_placement_test_v191() -> Dict[str, Any]:
    """42 题旧学段定级 + 12 题大学四级/六级定级 = 54 题（仅课程起点建议，非标准化测评）。"""
    base = v184.build_placement_test_v184()
    core = build_course_packs_v191()
    rng = __import__("random").Random(190)
    items = copy.deepcopy(base["items"])
    types = ("meaning_to_word", "word_to_meaning", "sentence_gap")
    idx = len(items)
    for code, band in (("cet4", "CET4"), ("cet6", "CET6")):
        pool = list(core[code]["cards"])
        step = max(1, len(pool) // 6)
        chosen = [pool[min(len(pool) - 1, i * step)] for i in range(6)]
        for j, card in enumerate(chosen):
            idx += 1
            typ = types[j % len(types)]
            w = str(card["w"]); zh = str(card["zh"]); ex = str(card["ex"]); ex_zh = str(card["ex_zh"])
            if typ == "meaning_to_word":
                opts = [w] + v184._distractors(pool, card, "w")
                prompt = f"“{zh}” 对应哪个英文词？"
                ans_text = w
            elif typ == "word_to_meaning":
                opts = [zh] + v184._distractors(pool, card, "zh")
                prompt = f"“{w}” 最接近哪个中文意思？"
                ans_text = zh
            else:
                blanked = v184._blank_word(ex, w)
                opts = [w] + v184._distractors(pool, card, "w")
                prompt = f"选择最合适的词填入句子：{blanked}"
                ans_text = w
            rng.shuffle(opts)
            items.append({
                "id": f"P{idx:02d}", "band": band, "type": typ, "word": w,
                "meaning_zh": zh, "example": ex, "example_zh": ex_zh,
                "prompt": prompt, "speak_text": ex if typ == "sentence_gap" else w,
                "options": opts, "answer": opts.index(ans_text), "answer_text": ans_text,
            })
    out = copy.deepcopy(base)
    out.update({
        "schema": "cijie-placement-v191-1.0", "version": __version__, "item_count": len(items),
        "bands": list(base.get("bands") or []) + ["CET4", "CET6"],
        "scoring_thresholds": dict(base.get("scoring_thresholds") or {}, cet4=44, cet6=50),
        "items": items,
        "policy": copy.deepcopy(PLACEMENT_POLICY_V191),
        "boundary": ("54 题分学段起点诊断（小学至高中 42 题 + 大学四六级 12 题）仅用于给出课程起点建议，"
                     "不是标准化测评、不是词汇量测量、不分班、不排名、不预测成绩；"
                     "54 题不能验证前置学段全部词汇，直接进入高学段时应做前置高频词复习或教师补漏；"
                     "结果只决定从哪个学段课程包开始，允许学生和教师随时调整。"),
    })
    return out


@lru_cache(maxsize=1)
def build_grammar_scope_v191() -> Dict[str, Any]:
    """六学段语法功能表 + 大学四六级学术写作语法块（复用高中块并明确阶段标签）。"""
    g = copy.deepcopy(v186.build_grammar_scope_v186())
    g["version"] = __version__
    senior_blocks = g["stages"]["senior"]
    for code in ("cet4", "cet6"):
        blocks = copy.deepcopy(senior_blocks)
        g["stages"][code] = blocks
    g["total_blocks"] = sum(len(v) for v in g["stages"].values())
    g["stages_order"] = list(STAGE_ORDER_V191)
    return g


def _build_all_packs_v191() -> Dict[str, Dict[str, Dict[str, Any]]]:
    selection = _select_stage_words_v191()
    stage_words = selection["stage_words"]
    lex = v184._lexicon_by_word()
    senses, phrases, usage = v184._depth_indexes()
    stories_by_stage = stories_by_stage_v191()
    supplement = v185.load_course_depth_supplement_v185()

    core: Dict[str, Dict[str, Any]] = {}
    advanced: Dict[str, Dict[str, Any]] = {}
    for stage in STAGE_ORDER_V191:
        spec = STAGE_SPECS_V191[stage]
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

        cp = _build_pack_v191(stage, "core", core_ws, make_cards(core_ws))
        ap = _build_pack_v191(stage, "advanced", adv_ws, make_cards(adv_ws))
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


def build_course_packs_v191() -> Dict[str, Dict[str, Any]]:
    return copy.deepcopy(_build_all_packs_v191()["core"])


def build_advanced_packs_v191() -> Dict[str, Dict[str, Any]]:
    return copy.deepcopy(_build_all_packs_v191()["advanced"])


def build_stage_course_pack_v191(stage: str = "primary_high", track: str = "core") -> Dict[str, Any]:
    if stage not in STAGE_ORDER_V191:
        stage = "primary_high"
    if track not in TRACK_ORDER_V191:
        track = "core"
    return copy.deepcopy(_build_all_packs_v191()[track][stage])


def build_course_map_v191(core: Optional[Mapping[str, Mapping[str, Any]]] = None,
                          advanced: Optional[Mapping[str, Mapping[str, Any]]] = None) -> Dict[str, Any]:
    core = core or build_course_packs_v191()
    adv = advanced or build_advanced_packs_v191()
    sel = _select_stage_words_v191()
    stages: List[Dict[str, Any]] = []
    cum = 0
    core_cum = 0
    for code in STAGE_ORDER_V191:
        spec = STAGE_SPECS_V191[code]
        c_words = int(core[code]["word_count"])
        a_words = int(adv[code]["word_count"])
        covered = c_words + a_words
        cum += covered
        core_cum += c_words
        school_weeks = int(STAGE_SCHOOL_WEEKS_V191[code])
        sync_week_words = round(covered / max(1, school_weeks), 1)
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
            "foundation_words": c_words,
            "elevation_words": a_words,
            "track_labels": copy.deepcopy(TRACK_LABELS_V191),
            "completion_rule": "stage_target_requires_core_plus_advanced",
            "core_cumulative_words": core_cum,
            "course_covered_words": covered,
            "remaining_after_advanced": 0,
            "coverage_pct": 100.0,
            "week_words": int(spec["week_words"]),
            "core_weeks": len(core[code]["weeks"]),
            "advanced_weeks": len(adv[code]["weeks"]),
            "total_weeks": len(core[code]["weeks"]) + len(adv[code]["weeks"]),
            "school_weeks_reference": school_weeks,
            "sync_week_words": sync_week_words,
            "cumulative_words": cum,
            "cumulative_words_if_core_only": core_cum,
            "daily_minutes": int(spec["daily_minutes"]),
            "milestones": copy.deepcopy(STAGE_MILESTONES_V191[code]),
            "route": ["core", "advanced", "extension_reading"],
            "next_after_core": "advanced",
            "next_after_advanced": "extension_reading",
            "advanced_depth": adv[code]["stats"],
            "weekly_reader_rows": len(core[code]["weeks"]) + len(adv[code]["weeks"]),
            "anchor_stories": len(core[code].get("anchor_stories") or []),
        })
    return {
        "schema": "cijie-course-map-v191-1.0",
        "version": __version__,
        "stages": stages,
        "track_labels": copy.deepcopy(TRACK_LABELS_V191),
        "completion_note": STAGE_COMPLETION_NOTE_V191,
        "optional_branches": optional_branches_v191(),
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
            "anchor_stories_unique": len(load_anchor_stories_v191()),
            "anchor_story_assignments": sum(int(p.get("anchor_story_assignments") or 0)
                                            for p in list(core.values()) + list(adv.values())),
        },
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "not_official_curriculum": True,
        "boundary": ("课程地图为项目原创学段词量重排与课程连续性设计，不是官方课标、官方考试大纲或教材目录；"
                     "5,600 词按 150/240/250/140/1020/1400/900/1500 分到八学段，共 267 周，"
                     "每周 10–30 词；功能词、数词、专名、屈折形式与高敏感词不计入新词配额。"),
    }


def _build_stage_paths_v191(core: Mapping[str, Mapping[str, Any]]) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    from .learning_loop_v182 import stage_paths as _stage_paths_v182
    adv = build_advanced_packs_v191()
    base = {s["code"]: s for s in _stage_paths_v182()}
    # 大学四级 / 六级在 v1.82 六学段之外新增，沿用相同字段结构，独立定义学习目标
    base["cet4"] = {
        "code": "cet4", "name_zh": "大学四级（CET-4）", "short_name": "四级",
        "grade_bands": ["G5", "G6", "G7"],
        "focus": ["四级高频学术与校园词汇", "长对话与篇章听力", "仔细阅读与信息匹配", "应用文与议论文写作", "口头陈述与小组讨论"],
        "modules": ["听句选义", "语境词汇与搭配", "篇章阅读策略", "段落写作", "翻译与改写", "周输出任务"],
        "can_do": ["读懂校园、社会、科技与文化类中等难度文章", "听懂较长对话与短文并抓住主旨与细节", "围绕熟悉话题写出结构清晰的短文与邮件", "用英语完成自我介绍、观点陈述与简单讨论"],
        "exit_criteria": ["完成四级基础段 20 周与提升段 16 周课程包", "完成一套阶段模拟写作与翻译作品并自评", "能用错词本与复习计划独立管理词汇"],
        "sample_topics": ["校园学习", "数字生活", "文化差异", "健康与运动", "旅行与城市", "科技与日常", "职业兴趣", "志愿与团队"],
        "cefr_hint": "B2（参考）",
        "notes": "面向大学英语四级备考的原创课程路径；不承诺考试分数。官方 2016 大纲词表共 5,418 个词目（六级词加星），本项目未复制该词表，课程词表来自自有累计预设。",
    }
    base["cet6"] = {
        "code": "cet6", "name_zh": "大学六级（CET-6）", "short_name": "六级",
        "grade_bands": ["G5", "G6", "G7"],
        "focus": ["六级学术词汇与抽象表达", "学术讲座与长篇听力", "长篇阅读与论证分析", "学术写作与图表描述", "口头汇报与观点交锋"],
        "modules": ["听句选义", "学术词族与搭配", "长篇阅读与逻辑", "学术段落写作", "图表与摘要", "项目式输出"],
        "can_do": ["读懂学术说明文、评论与长篇议论文的论证结构", "听懂学术讲座与较长对话并记录关键信息", "就社会与科技议题写出有论据的短文", "围绕公共议题进行有条理的口头陈述与回应"],
        "exit_criteria": ["完成六级基础段 25 周与提升段 25 周课程包", "完成一份文献综述式摘要与图表描述作品", "能独立规划并复盘阶段学习"],
        "sample_topics": ["学术阅读", "科技伦理", "气候变化", "公共健康", "城市化", "教育公平", "经济与全球化", "科研诚信"],
        "cefr_hint": "B2–C1（参考）",
        "notes": "面向大学英语六级备考的原创课程路径；不承诺考试分数。官方 2016 大纲词表总量 5,418 个词目，本项目 5,600 个内容词按常见备考口径与自有预设统计，不声称覆盖官方词表。",
    }
    prior_cum = 0
    for code in STAGE_ORDER_V191:
        s = base[code]
        spec = STAGE_SPECS_V191[code]
        item = copy.deepcopy(s)
        item.update({
            "grade_bands": list(core[code].get("grade_bands") or []),
            "display_bands": list(core[code].get("display_bands") or []),
            "lexicon_words": int(core[code]["word_count"]) + int(adv[code]["word_count"]),
            "weeks": int(spec["weeks"]),
            "weekly_days": WEEKLY_DAYS_V191,
            "daily_minutes": int(spec["daily_minutes"]),
            "week_words": int(spec["week_words"]),
            "stage_words": int(spec["total_words"]),
            "core_words": int(spec["core_words"]),
            "advanced_words": int(spec["advanced_words"]),
            "foundation_words": int(spec["core_words"]),
            "elevation_words": int(spec["advanced_words"]),
            "track_labels": copy.deepcopy(TRACK_LABELS_V191),
            "completion_note": STAGE_COMPLETION_NOTE_V191,
            "source_preset": spec["source_preset"],
            "cefr_hint": spec["cefr_hint"],
            "weeks_note": f"基础段 {spec['core_weeks']} 周 + 提升段 {spec['advanced_weeks']} 周，共 {spec['weeks']} 周；每周 {spec['week_words']} 词；达标需完成两段。",
            "school_weeks_reference": int(STAGE_SCHOOL_WEEKS_V191[code]),
            "sync_week_words": round(int(spec["total_words"]) / max(1, int(STAGE_SCHOOL_WEEKS_V191[code])), 1),
            "pace_note": (
                "weeks 为每周 5 个学习日的加速自学周，不是学校学年周；"
                f"若按学校约 {STAGE_SCHOOL_WEEKS_V191[code]} 个教学周同步推进，"
                f"折算约每周 {round(int(spec['total_words']) / max(1, int(STAGE_SCHOOL_WEEKS_V191[code])), 1)} 词。"
            ),
            "milestones": copy.deepcopy(STAGE_MILESTONES_V191[code]),
            "prerequisite_expected_words": prior_cum,
            "prerequisite_note": (
                "起点诊断仅抽样 54 题，不验证此前累计词是否全部掌握；"
                "从此学段起步时，请把前置累计视为路径目标，并先用第 1 周复习前置高频词或由教师补漏。"
            ),
        })
        prior_cum += int(spec["total_words"])
        if code == "primary_low":
            item["placement_rule"] = "54 题起点诊断结果落在 G1，或零基础/三年级刚接触英语；本学段 150 词为启航路径，不作为小学达标量。"
        elif code == "primary_mid":
            item["placement_rule"] = "54 题起点诊断结果落在 G2，或已认读基础词但拼写不稳定。"
        elif code == "primary_high":
            item["placement_rule"] = "54 题起点诊断结果落在 G3，或能认读基础词但阅读与输出需要加强；完成本学段后小学阶段累计约 640 词。"
        elif code == "bridge":
            item["placement_rule"] = "54 题起点诊断结果进入衔接档，或完成小学阶段、准备系统复习并向初中过渡。"
        elif code == "junior":
            item["placement_rule"] = "54 题起点诊断结果落在初中档，或初中在读需要系统梳理词汇与阅读；完成本学段后累计约 1,800 词。"
        elif code == "senior":
            item["placement_rule"] = "54 题起点诊断结果落在高中档，或高中阶段需要系统提升阅读与表达；完成本学段后累计 3,200 词；其中第 12 周末约 2,100 词对应高中必修里程碑。"
        elif code == "cet4":
            item["placement_rule"] = "54 题起点诊断结果落在大学四级档，或已完成高中阶段、准备系统备考大学英语四级；完成本学段后累计 4,100 个内容词。"
        elif code == "cet6":
            item["placement_rule"] = "54 题起点诊断结果落在大学六级档，或已完成大学四级、准备系统备考大学英语六级；完成本学段后累计 5,600 个内容词。"
        out.append(item)
    return out


def _volume_info_v191(core: Mapping[str, Mapping[str, Any]], adv: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    sel = _select_stage_words_v191()
    lex = v184._lexicon_by_word()
    used: set = set()
    stage_rows: List[Dict[str, Any]] = []
    cum = 0
    core_cum = 0
    for code in STAGE_ORDER_V191:
        spec = STAGE_SPECS_V191[code]
        words = [c["w"] for c in core[code]["cards"]] + [c["w"] for c in adv[code]["cards"]]
        used.update(words)
        cum += len(words)
        core_cum += len(core[code]["cards"])
        bands = Counter(str((lex.get(w) or {}).get("grade_band") or "") for w in words)
        pos = Counter(str((lex.get(w) or {}).get("pos") or "") for w in words)
        zipfs = [float((lex.get(w) or {}).get("zipf") or 0) for w in words]
        school_weeks = int(STAGE_SCHOOL_WEEKS_V191[code])
        stage_rows.append({
            "stage": code,
            "name_zh": spec["name_zh"],
            "total_words": len(words),
            "core_words": len(core[code]["cards"]),
            "advanced_words": len(adv[code]["cards"]),
            "foundation_words": len(core[code]["cards"]),
            "elevation_words": len(adv[code]["cards"]),
            "track_labels": copy.deepcopy(TRACK_LABELS_V191),
            "week_words": int(spec["week_words"]),
            "weeks": int(spec["weeks"]),
            "school_weeks_reference": school_weeks,
            "sync_week_words": round(len(words) / max(1, school_weeks), 1),
            "pace_note": (
                f"课程周为每周 {WEEKLY_DAYS_V191} 个学习日的加速自学周；"
                f"按学校约 {school_weeks} 个教学周折算，约每周 {round(len(words) / max(1, school_weeks), 1)} 词。"
            ),
            "daily_words_avg": round(int(spec["week_words"]) / WEEKLY_DAYS_V191, 1),
            "daily_minutes": int(spec["daily_minutes"]),
            "cumulative_words": cum,
            "cumulative_words_if_core_only": core_cum,
            "core_only_gap_vs_target": cum - core_cum,
            "completion_rule": "stage_target_requires_core_plus_advanced",
            "milestones": copy.deepcopy(STAGE_MILESTONES_V191[code]),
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
    core_cum_rows: Dict[str, int] = {}
    core_running = 0
    for code in STAGE_ORDER_V191:
        ws = [c["w"] for c in core[code]["cards"]] + [c["w"] for c in adv[code]["cards"]]
        cumulative_order.extend(ws)
        cum_rows[code] = len(cumulative_order)
        core_running += len(core[code]["cards"])
        core_cum_rows[code] = core_running
    def overlap_at(code: str, preset: str) -> Dict[str, Any]:
        prefix = set(cumulative_order[:cum_rows[code]])
        p_all = set(preset_words_v191(preset))
        p_elig = set(eligible_preset_words_v191(preset))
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
        "senior_vs_cet4_core": overlap_at("senior", "cet4_core"),
        "cet4_vs_cet4_core": overlap_at("cet4", "cet4_core"),
        "cet6_vs_cet4_core": overlap_at("cet6", "cet4_core"),
        "cet6_vs_cet6_core": overlap_at("cet6", "cet6_core"),
    }
    exclusions = Counter()
    for w in cumulative_order:
        r = _excluded_reason_v191(w, lex.get(w) or {})
        if r:
            exclusions[r] += 1
    return {
        "schema": VOLUME_SCHEMA_V191,
        "version": __version__,
        "total_words": len(cumulative_order),
        "unique_words": len(set(cumulative_order)),
        "total_weeks": sum(int(STAGE_SPECS_V191[c]["weeks"]) for c in STAGE_ORDER_V191),
        "weekly_load": {c: int(STAGE_SPECS_V191[c]["week_words"]) for c in STAGE_ORDER_V191},
        "stages": stage_rows,
        "cumulative": [
            {"stage": c, "cumulative_words": cum_rows[c],
             "cumulative_words_if_core_only": core_cum_rows[c],
             "ratio_pct": round(cum_rows[c] / max(1, len(cumulative_order)) * 100, 1)}
            for c in STAGE_ORDER_V191
        ],
        "track_labels": copy.deepcopy(TRACK_LABELS_V191),
        "completion_note": STAGE_COMPLETION_NOTE_V191,
        "counting_note": COUNTING_NOTE_V191,
        "preset_accounting": _preset_accounting_v191(),
        "optional_branches": optional_branches_v191(),
        "pace_policy": {
            "weeks_are_course_weeks": True,
            "weekly_days": WEEKLY_DAYS_V191,
            "note": "应用内 267 周按每周 5 个学习日设计，是加速自学周；不是学校学年周。",
            "school_weeks_reference": copy.deepcopy(STAGE_SCHOOL_WEEKS_V191),
            "sync_week_words": {c: round(CUMULATIVE_TARGETS_V191[c] / max(1, STAGE_SCHOOL_WEEKS_V191[c]), 1)
                                for c in STAGE_ORDER_V191},
        },
        "placement_policy": copy.deepcopy(PLACEMENT_POLICY_V191),
        "official_cet_note": CET_OFFICIAL_NOTE_V191,
        "benchmarks": copy.deepcopy(CURRICULUM_BENCHMARKS_V191),
        "preset_alignment": preset_alignment,
        "excluded_word_checks": dict(exclusions),
        "eligible_pools": sel["pool_sizes"],
        "filter_policy": {
            "excluded_pos": sorted(_EXCLUDED_POS_V191),
            "excluded_entry_types": sorted(_EXCLUDED_ENTRY_TYPES_V191),
            "excluded_content_flags": sorted(_EXCLUDED_CONTENT_FLAGS_V191),
            "excluded_closed_class_words": sorted(_EXCLUDED_CLOSED_CLASS_V191),
            "irregular_forms_blocked": len(_IRREGULAR_FORMS_V191),
            "note": "功能词/数词由每周句型与词境读本承担，不占新词配额；专名、缩写、屈折形式与高敏感标记词不进入课程词表。",
        },
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "not_official_curriculum": True,
        "boundary": ("小学/初中/高中课标与大学英语四六级常见备考量级仅用于量级对照，不是官方词表覆盖声明；"
                     "课程词表全部来自项目自有词库与原创累计预设，仍待真人教师复核与真实学生试点。"),
    }


def _boundary_v191() -> str:
    return ("学段课程包为项目原创词量重排与能力梯度设计，不是官方课标、官方考试大纲或教材目录，不声称官方覆盖率；"
            "八学段 5,600 个可入课内容词按 150/240/250/140/1020/1400/900/1500 分配，共 267 个学习周；"
            "学段达标 = 基础段 + 提升段，只完成基础段不等于达到累计目标；"
            "高中第 12 周末约 2,100 词对应必修里程碑，高中有 665 词 / 27 周选修提高可选分支；"
            "大学四级累计 4,100、大学六级累计 5,600 个可入课内容词；官方 2016 四六级大纲词表共 5,418 个词目（六级词加星），"
            "本项目未复制官方词表，仅按自有 cet4_core / cet6_core 预设与常见备考量级对照；"
            "功能词、数词、专名、缩写、屈折形式与高敏感内容词不占新词配额；"
            "54 题起点诊断不是标准化测评、不是词汇量测量；"
            "全部内容为项目原创或 AI 辅助原创（synthetic=true / human_review=false），仍待真人教师复核与真实试点；"
            "不宣称提分、不宣称绝对零法律风险；IPA 暂不作为完全自有版权阻塞项。")


# ---------------------------------------------------------------------------
# 状态与洞察包装
# ---------------------------------------------------------------------------

def new_learning_state_v191(stage: str = "primary_high", week: int = 1, track: str = "core",
                            load_level: str = "standard") -> Dict[str, Any]:
    st = v188.new_learning_state_v188(stage, week, track, load_level=load_level)
    st["schema"] = STATE_SCHEMA_V191
    st["version"] = __version__
    return st


def normalize_state_v191(state: Optional[Mapping[str, Any]]) -> Dict[str, Any]:
    st = v188.normalize_state_v188(state)
    st["schema"] = STATE_SCHEMA_V191
    st["version"] = __version__
    return st


def record_practice_v191(state: Optional[Mapping[str, Any]], word: str, correct: bool,
                         mode: str = "dictation", date: Optional[str] = None,
                         rating: Optional[str] = None) -> Dict[str, Any]:
    # v188.record_practice 内部会走 v187 的课程访问；状态字段保持兼容
    st = normalize_state_v191(state)
    nxt = v188.record_practice_v188(st, word, correct, mode, date, rating=rating)
    nxt["schema"] = STATE_SCHEMA_V191
    nxt["version"] = __version__
    return nxt


def build_learning_insights_v191(state: Optional[Mapping[str, Any]], date: Optional[str] = None) -> Dict[str, Any]:
    st = normalize_state_v191(state)
    r = v188.build_learning_insights_v188(st, date)
    r["schema"] = INSIGHTS_SCHEMA_V191
    r["version"] = __version__
    week_words = 25
    try:
        code = st.get("stage") if st.get("stage") in STAGE_ORDER_V191 else "primary_high"
        track = st.get("track") if st.get("track") in TRACK_ORDER_V191 else "core"
        wk = max(1, int(st.get("week") or 1))
        pack = build_stage_course_pack_v191(code, track)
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
def build_learning_pack_v191() -> Dict[str, Any]:
    """v1.91 学习包：以 v1.88 为基座，扩展为八学段（新增大学四级/六级）课程包、课程地图、定级与词量口径。"""
    core = build_course_packs_v191()
    adv = build_advanced_packs_v191()
    cm = build_course_map_v191(core, adv)
    volume = _volume_info_v191(core, adv)
    base = copy.deepcopy(v188.build_learning_pack_v188())
    stories = load_anchor_stories_v191()
    story_audit = audit_anchor_stories_v191(stories)
    manifest = build_audio_manifest_v191(core, adv)
    production = v187.build_audio_production_plan_v187(manifest)
    production["version"] = __version__
    readability = audit_readability_v191(core, adv)
    readability["note"] = ("v1.91 词境读本由每周 10–30 个目标词的原创语境句组成；"
                           "目标词覆盖率与已知词覆盖率是文本工程指标，不等于真实学生的可解码性测量。")
    # 读本预检：按每周可变目标词数检查，不沿用 v186 固定的 25 词阈值
    pre_issues: List[Dict[str, Any]] = []
    ids: List[str] = []
    for track, collection in (("core", core), ("advanced", adv)):
        for code in STAGE_ORDER_V191:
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
        "schema": "cijie-reader-audit-v191-1.0",
        "version": __version__,
        "readers": len(ids), "unique_ids": len(set(ids)),
        "flagged": len(pre_issues), "issues": pre_issues,
        "passed": not pre_issues,
        "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": "读本审计只检查目标词覆盖、篇幅、问题数量与 ID 唯一性，不判断文学自然度或教学适切性。",
    }
    stage_paths = _build_stage_paths_v191(core)
    pack = base
    pack.update({
        "schema": PACK_SCHEMA_V191,
        "app_schema": APP_SCHEMA_V191,
        "version": __version__,
        "kind": "learning_engine_v191",
        "stage_paths": stage_paths,
        "stage_course_packs": core,
        "stage_advanced_packs": adv,
        "course_map": cm,
        "curriculum_volume_v191": volume,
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
        "grammar_scope": build_grammar_scope_v191(),
        "storage_contract": copy.deepcopy(STORAGE_POLICY_V191),
        "pwa_contract": copy.deepcopy(PWA_POLICY_V191),
        "product_features": list(dict.fromkeys(list(base.get("product_features") or []) + [
            "v1.91 八学段词量：150 / 240 / 250 / 140 / 1020 / 1400 / 900 / 1500 = 5,600 个可入课内容词，累计 150→390→640→780→1800→3200→4100→5600",
            "用户界面把 core / advanced 呈现为「基础段 / 提升段」，并明确学段达标 = 基础段 + 提升段；面板同时显示仅基础段累计",
            "高中新增必修约 2,100 与选择性必修 3,200 里程碑；新增高中选修提高 665 词 / 27 周可选分支（不插入线性主路径）",
            "CET-6 选词先补齐 CET-4 剩余可入课词，使 CET-4 可入课池累计覆盖达到 100%；CET-6 仍保持 5,600 累计与 99.1% 自身池覆盖",
            "新增学校同步节奏折算、11 档预设总词目/可入课内容词口径换算与 54 题起点诊断边界说明",
            "修正四六级官方表述：2016 大纲词表共 5,418 个词目（六级词加星），项目未复制官方词表，不声称官方覆盖率",
            "过滤功能词、数词、专名、缩写、屈折形式与高敏感内容词（不占新词配额）",
            "54 题起点诊断（小学至高中 42 题 + 大学四六级 12 题）；16 篇原创连续叙事锚定故事（八学段各 2 篇）",
            "学段词量口径面板：课标/四六级量级对照、仅基础段/完整累计、预设对齐度、同步节奏与口径换算",
        ])),
        "boundary": _boundary_v191(),
    })
    # 定级扩展、入口路径与能力图谱同步扩展为八学段
    pack["placement"] = build_placement_test_v191()
    routes = [
        {"code": "primary_low_start", "name_zh": "小学低年级/零起点入口", "entry_stage": "primary_low",
         "grade_note": "适用于 1–2 年级预备级、三年级零起点或刚接触英语的学习者。",
         "diagnostic_focus": ["字母与音素意识", "基础图片词", "课堂指令与问候"],
         "bridge_plan": "从 primary_low 基础段 10 周（100 词）开始，再完成提升段 5 周（50 词），共 150 词 / 15 个学习周；不要求全部拼写。",
         "prerequisite_expected_words": 0},
        {"code": "primary_mid_start", "name_zh": "小学中年级入口", "entry_stage": "primary_mid",
         "grade_note": "适用于 3–4 年级、已接触基础词但拼写与拼读不稳定的学习者。",
         "diagnostic_focus": ["基础词义辨认", "拼读与拼写", "简单句理解"],
         "bridge_plan": "从 primary_mid 基础段 12 周（144 词）开始，再完成提升段 8 周（96 词），完成后累计约 390 词。",
         "prerequisite_expected_words": 150},
        {"code": "bridge_start", "name_zh": "小初衔接入口", "entry_stage": "bridge",
         "grade_note": "适用于完成小学阶段、准备系统复习并向初中过渡的学习者。",
         "diagnostic_focus": ["小学二级词汇", "基础时态", "短篇阅读"],
         "bridge_plan": "从 bridge 基础段 8 周（80 词）开始，再完成提升段 6 周（60 词），完成后累计约 780 词，再进入 junior。",
         "prerequisite_expected_words": 640},
        {"code": "junior_start", "name_zh": "初中起点入口", "entry_stage": "junior",
         "grade_note": "适用于 7–9 年级、需要系统梳理词汇与阅读的学习者。",
         "diagnostic_focus": ["初中高频词", "时态与从句", "篇章定位"],
         "bridge_plan": "从 junior 基础段 30 周（600 词）开始，再完成提升段 21 周（420 词）；第 41 周约 1,600 词对应三级基础检查点，第 51 周 1,800 词对应三级+提升出口。",
         "prerequisite_expected_words": 780},
        {"code": "senior_start", "name_zh": "高中起点入口", "entry_stage": "senior",
         "grade_note": "适用于高中阶段或初中毕业水平、需要系统提升阅读与表达的学习者。",
         "diagnostic_focus": ["高中高频词", "长难句", "议论文阅读"],
         "bridge_plan": "从 senior 基础段 28 周（700 词）开始，再完成提升段 28 周（700 词）；第 12 周末约 2,100 词对应高中必修，第 56 周 3,200 词对应选择性必修/高考。",
         "prerequisite_expected_words": 1800},
        {"code": "cet4_start", "name_zh": "大学四级起点入口", "entry_stage": "cet4",
         "grade_note": "适用于大学阶段或高中毕业水平、准备系统备考 CET-4 的学习者。",
         "diagnostic_focus": ["四级核心词义", "篇章理解", "应用文写作"],
         "bridge_plan": "从 cet4 基础段 20 周（500 词）开始，再完成提升段 16 周（400 词），累计 4,100 个内容词；若跳过前置高中词，先用第 1 周补漏。",
         "prerequisite_expected_words": 3200},
        {"code": "cet6_start", "name_zh": "大学六级起点入口", "entry_stage": "cet6",
         "grade_note": "适用于已通过 CET-4 或具备同等基础、准备系统备考 CET-6 的学习者。",
         "diagnostic_focus": ["学术词义与搭配", "长篇阅读", "论证写作与图表描述"],
         "bridge_plan": "从 cet6 基础段 25 周（750 词）开始，再完成提升段 25 周（750 词），累计 5,600 个内容词；CET-6 已补齐 CET-4 剩余可入课词。",
         "prerequisite_expected_words": 4100},
    ]
    for _route in routes:
        _route["prerequisite_note"] = PLACEMENT_POLICY_V191["prerequisite_note"]
    pack["entry_routes"] = routes
    _feat = []
    for _item in pack["product_features"]:
        if _item == "128 周独立词境读本（25 个目标词原创语境句）":
            _item = "267 周独立词境读本（每周目标词原创语境句）"
        elif _item == "128 篇读本朗读脚本（音频仍待制作）":
            _item = "267 篇读本朗读脚本（音频仍待制作）"
        elif _item == "12 篇原创连续叙事锚定故事（六学段 × 2，首批）":
            _item = "16 篇原创连续叙事锚定故事（八学段 × 2，首批）"
        _feat.append(_item)
    pack["product_features"] = list(dict.fromkeys(_feat))
    caps = copy.deepcopy(list(base.get("capability_map") or []))
    caps.extend([
        {"stage": "cet4", "name_zh": "大学四级（CET-4）", "grade_bands": ["G5", "G6", "G7"],
         "dimensions": {
             "listening": "听懂校园、社会与科技主题的长对话和短文，抓住主旨、细节与说话者意图",
             "speaking": "围绕熟悉话题完成自我介绍、观点陈述与小组讨论",
             "reading": "阅读中等难度的说明文、应用文与长篇材料，定位信息并推断词义",
             "writing": "写出结构清晰的应用文、邮件与议论文段落，正确使用连接与例证",
             "vocabulary": "掌握四级高频学术与校园词汇，关注常见搭配与词族",
             "grammar_pragmatics": "在长句中分析从句与非谓语结构，理解正式与半正式语域",
             "learning_strategy": "用错词本、周复盘与阶段作品管理四级备考节奏"}},
        {"stage": "cet6", "name_zh": "大学六级（CET-6）", "grade_bands": ["G5", "G6", "G7"],
         "dimensions": {
             "listening": "听懂学术讲座与较长对话，记录关键信息并辨别观点与态度",
             "speaking": "围绕公共与学术议题进行有条理的口头汇报与回应",
             "reading": "分析长篇论述与学术说明文的论证结构、证据与作者立场",
             "writing": "写出有论据的议论文段落、图表描述与文献综述式摘要",
             "vocabulary": "掌握六级学术词汇与抽象表达，注意语域、搭配与词族迁移",
             "grammar_pragmatics": "处理复杂句、篇章衔接与委婉表达，理解学术语篇的立场标记",
             "learning_strategy": "以研究性小项目驱动学习，独立完成资料检索、提纲与复盘"}},
    ])
    pack["capability_map"] = caps
    pack["course_summary"].update({
        "stage_count": 8,
        "core_words_per_stage": "100/144/150/80/600/700/500/750",
        "advanced_words_per_stage": "50/96/100/60/420/700/400/750",
        "core_words_total": int(cm["totals"]["core_words"]),
        "advanced_words_total": int(cm["totals"]["advanced_words"]),
        "total_course_words": int(cm["totals"]["course_covered_words"]),
        "core_weeks_total": int(cm["totals"]["core_weeks"]),
        "advanced_weeks_total": int(cm["totals"]["advanced_weeks"]),
        "foundation_words_total": int(cm["totals"]["core_words"]),
        "elevation_words_total": int(cm["totals"]["advanced_words"]),
        "track_labels": copy.deepcopy(TRACK_LABELS_V191),
        "completion_note": STAGE_COMPLETION_NOTE_V191,
        "core_only_cumulative_by_stage": {s["stage"]: s["core_cumulative_words"] for s in cm["stages"]},
        "full_cumulative_by_stage": {s["stage"]: s["cumulative_words"] for s in cm["stages"]},
        "total_weeks": int(cm["totals"]["total_weeks"]),
        "placement_items": len(pack["placement"]["items"]),
        "weekly_reader_rows": int(cm["totals"]["weekly_reader_rows"]),
        "unique_weekly_readers": int(cm["totals"]["unique_weekly_readers"]),
        "total_reading_weeks": int(cm["totals"]["total_weeks"]),
        "anchor_stories_unique": int(cm["totals"]["anchor_stories_unique"]),
        "anchor_story_assignments": int(cm["totals"]["anchor_story_assignments"]),
        "stage_word_targets": {c: int(STAGE_SPECS_V191[c]["total_words"]) for c in STAGE_ORDER_V191},
        "stage_week_words": {c: int(STAGE_SPECS_V191[c]["week_words"]) for c in STAGE_ORDER_V191},
        "cumulative_targets": copy.deepcopy(CUMULATIVE_TARGETS_V191),
    })
    # 同步 stage_task_plan：在原六学段之后追加大学四级/六级，并更新每日时长
    stp = copy.deepcopy(pack.get("stage_task_plan") or {})
    stp["cet4"] = {"minutes": 25, "core": ["review_due", "weak_words", "new_words", "reading_questions", "sentence_cloze", "language_focus", "output"],
                   "optional": ["dictation", "reading", "speaking_shadow"]}
    stp["cet6"] = {"minutes": 30, "core": ["review_due", "weak_words", "new_words", "reading_questions", "sentence_cloze", "language_focus", "output"],
                   "optional": ["dictation", "reading", "speaking_shadow"]}
    for code, plan in stp.items():
        if code in STAGE_SPECS_V191 and isinstance(plan, dict):
            plan["minutes"] = int(STAGE_SPECS_V191[code]["daily_minutes"])
    pack["stage_task_plan"] = stp
    return pack


def learning_pack_v191_public() -> Dict[str, Any]:
    return build_learning_pack_v191()
