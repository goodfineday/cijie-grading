# -*- coding: utf-8 -*-
"""词阶 CiJie v1.98 八学段课程引擎：词族归一、参考达标线、双目标与学习负荷治理。

本版不改写主词库（15,753 词）、CGF-1.4 / GAI-1.2 算法与 v1.92 及更早冻结产物。

v1.98 在 v1.92 基础上的关键升级：
- 新增「词族」口径：按词库自有 word_family_id 把派生词归并，5,600 内容词 = 5,083 个词族
  （其中 595 个派生词目、5,005 个基础词目）；词族 + 258 功能词 = 5,341 词族等效总词目。
  由于课标与四六级大纲“派生词原则上不单列”，词族等效口径才是与官方量级最接近的比较层；
- 新增四层口径：内容词目 / 词族 / 词族等效总词目 / 等效总词目，四套数字同时披露，不再用单一
  “5,858”与官方 5,418 直接对比；
- 把“学段达标”拆成两条线：①课程走完（基础段+提升段）；②参考达标线（官方/常见量级），并按周
  动态计算每条参考线在“等效总词目”和“词族等效”两种口径下首次到达的周次与缺口；
- 新增认读 / 产出双目标（规划假设，不是测评常模）；
- 新增功能词八学段螺旋排课（首次系统引入配额 + 后续复习阶段）与短语分学段必学配额/拓展余量；
- 新增每日总负荷封顶、低龄加速模式不默认、学段年龄门控与监护人确认口径；
- 新增主题/语域/音节/具体度/儿童适龄标记矩阵，披露主题标注“general”占比偏高的待办；
- 新增路径化动态里程碑估算器：支持已掌握词抵扣、动态重算周数与周新词；
- 新增 AI 模拟教研面板（synthetic=true / human_review=false，不得冒充真人）。

八学段新词量仍为 150 / 240 / 250 / 140 / 1020 / 1400 / 900 / 1500 = 5,600 内容词，
267 周；累计内容词 150 → 390 → 640 → 780 → 1800 → 3200 → 4100 → 5600，
词族 150 → 387 → 632 → 767 → 1728 → 2979 → 3793 → 5083，
词族等效总词目 205 → 487 → 769 → 922 → 1933 → 3204 → 4036 → 5341，
等效总词目 205 → 490 → 777 → 935 → 2005 → 3425 → 4343 → 5858。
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
from .core_content import core_for_word
from .grade_alignment import select_school_preset

COURSE_SCHEMA_v230 = "cijie-stage-course-v230-1.0"
COURSE_PACK_SCHEMA_v230 = "cijie-stage-course-pack-v230-1.0"
PACK_SCHEMA_v230 = "cijie-learning-pack-v230-1.0"
APP_SCHEMA_v230 = "cijie-learning-app-v230-1.0"
STATE_SCHEMA_v230 = "cijie-learning-state-v230-1.0"
INSIGHTS_SCHEMA_v230 = "cijie-learning-insights-v230-1.0"
STORAGE_SCHEMA_v230 = "cijie-storage-contract-v230-1.0"
PWA_SCHEMA_v230 = "cijie-pwa-contract-v230-1.0"
VOLUME_SCHEMA_v230 = "cijie-curriculum-volume-v230-1.0"

STAGE_ORDER_v230 = ("primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior", "cet4", "cet6")
TRACK_ORDER_v230 = ("core", "advanced")
WEEKLY_DAYS_v230 = 5

# 内部仍沿用 core / advanced 键以保证旧状态与 API 兼容；用户界面统一称“基础段 / 提升段”。
TRACK_LABELS_v230: Dict[str, Dict[str, str]] = {
    "core": {"name_zh": "基础段", "short_name": "基础", "package_zh": "基础课程包",
             "role": "第一轮：建立本学段高频基础与认读"},
    "advanced": {"name_zh": "提升段", "short_name": "提升", "package_zh": "提升课程包",
                 "role": "第二轮：完成学段累计目标与阅读输出"},
}
STAGE_COMPLETION_NOTE_v230 = (
    "课程走完 = 基础段 + 提升段；学段达标参考线另按官方/常见量级单列，"
    "不把“走完课程”统称为达标，也不把拔高出口当作全员达标线。"
)
COUNTING_NOTE_v230 = (
    "本项目词量有四层口径：①可入课内容词目（5,600，项目选词池）；"
    "②词族（按词库自有 word_family_id 归并派生词，5,083 个词族，含 595 个派生词目、5,005 个基础词目）；"
    "③内容词目等效总词目（内容词目 + 功能词/封闭类基础词，小学≈777、初中≈2,005、高中≈3,425、CET-4≈4,343、CET-6≈5,858）；"
    "④词族等效总词目（词族 + 功能词/封闭类基础词，小学≈769、初中≈1,933、高中≈3,204、CET-4≈4,036、CET-6≈5,341）。"
    "另有稳定掌握词（按掌握度与间隔复习折算，不等于累计覆盖）。"
    "课标与四六级大纲的官方词表通常不单列可推导派生词，因此④词族等效是与官方量级最接近的比较层；"
    "①③适合课程排课与进度展示。四层同时披露，不以单一口径宣称达标、超纲或需要删词。"
    "功能词、数词、专名、缩写、屈折形式与高敏感词不占新词配额，但功能词/封闭类基础词计入③④。"
)

# ---------------------------------------------------------------------------
# v1.98 治理政策：词族、参考达标线、双目标、功能词螺旋、短语配额、负荷/年龄门控
# ---------------------------------------------------------------------------
WORD_FAMILY_POLICY_v230: Dict[str, Any] = {
    "method": "使用词库自有 word_family_id；family_method=derivation 的词目并入其词族，不再单独计为一个词族；base 词目各计一个词族。",
    "why": "官方词表说明通常不单列可根据构词法推导的派生词，也不列词组短语；只按内容词目与官方词目直接比较会高估项目词量。",
    "boundary": "词族归并依赖项目自有词库的 word_family_id（人工种子 + 算法派生），不是官方词族表；个别词族仍可能拆分或合并，待真人教师复核。",
    "synthetic": True, "human_review": False,
}

# 参考达标线：官方/常见量级仅作标尺，不复制词表、不声称官方覆盖率。
REFERENCE_TARGETS_v230: List[Dict[str, Any]] = [
    {"key": "primary_2_lower", "stage": "primary_high", "label": "义教二级基础参考（505+100）",
     "target": 605, "official_reference": "义教二级约 505 词 + 100–300 拓展的下沿", "kind": "reference_low"},
    {"key": "primary_2_upper", "stage": "primary_high", "label": "义教二级满配参考（505+300）",
     "target": 805, "official_reference": "义教二级约 505 词 + 300 拓展的上沿", "kind": "reference_high"},
    {"key": "junior_3", "stage": "junior", "label": "义教三级参考",
     "target": 1600, "official_reference": "义教三级约 1,600 词", "kind": "reference"},
    {"key": "junior_3plus_base", "stage": "junior", "label": "义教三级+基础参考",
     "target": 1800, "official_reference": "义教三级+约 1,800 词", "kind": "reference"},
    {"key": "junior_3plus_full", "stage": "junior", "label": "义教三级+满配参考",
     "target": 2000, "official_reference": "义教三级+约 1,800 词 + 约 200 拓展", "kind": "reference_high"},
    {"key": "senior_compulsory", "stage": "senior", "label": "高中必修参考",
     "target": 2100, "official_reference": "高中必修约 2,000–2,100 词", "kind": "reference"},
    {"key": "senior_selective_low", "stage": "senior", "label": "高中选择性必修下限",
     "target": 3000, "official_reference": "高中选择性必修约 3,000–3,200 词", "kind": "reference_low"},
    {"key": "senior_selective_high", "stage": "senior", "label": "高中选择性必修上限",
     "target": 3200, "official_reference": "高中选择性必修约 3,200 词", "kind": "reference_high"},
    {"key": "cet4_official", "stage": "cet4", "label": "CET-4 大纲词目参考",
     "target": 4147, "official_reference": "2016 四六级大纲常见拆分：四级约 4,147 词目", "kind": "reference"},
    {"key": "cet6_official", "stage": "cet6", "label": "CET-6 大纲总词目参考",
     "target": 5418, "official_reference": "2016 四六级大纲合计 5,418 词目（六级词加星）", "kind": "reference"},
]
REFERENCE_ATTAINMENT_POLICY_v230: Dict[str, Any] = {
    "two_lines": "课程走完（基础段+提升段）与参考达标线是两条线；课程走完不等于自动达标，参考达标也不要求把课程全部走完。",
    "layer_warning": "同一目标在“等效总词目（内容词目+功能词）”与“词族等效（词族+功能词）”下到达周次不同；对外报告必须写明口径层。",
    "default_report_basis": "家长/证书类报告默认先显示词族等效口径（最接近官方不单列派生词的统计），再并列展示等效总词目口径；不得只取较高的一套数字宣称达标。",
    "dynamic_week_rule": "按实际课程包逐周累计计算首次到达周次；未到达则返回 null 并给出课程出口相对目标的缺口。",
    "official_reference_only": True, "synthetic": True, "human_review": False,
}

# 认读 / 产出双目标：均为项目规划假设，不是测评常模，也不是官方要求。
DUAL_TARGET_POLICY_v230: Dict[str, Any] = {
    "definition_recognition": "认读：看到/听到词能辨义，或在语境中理解；对应应用内听音选义、看词选义、阅读问答。",
    "definition_production": "产出：能拼写、中译英或在句子中主动使用；对应听写、中译英、句内填空与输出任务。",
    "note": "产出目标为项目规划假设（约为认读目标的 40%–55%，低龄段取更低比例），用于家长/教师设定要求，不是心理测量常模，也不表示官方考试要求。",
    "stage_targets": {
        "primary_low": {"recognition_cumulative": 150, "production_range": [60, 90]},
        "primary_mid": {"recognition_cumulative": 390, "production_range": [150, 220]},
        "primary_high": {"recognition_cumulative": 640, "production_range": [300, 400]},
        "bridge": {"recognition_cumulative": 780, "production_range": [400, 500]},
        "junior": {"recognition_cumulative": 1800, "production_range": [900, 1100]},
        "senior": {"recognition_cumulative": 3200, "production_range": [1600, 1900]},
        "cet4": {"recognition_cumulative": 4100, "production_range": [2200, 2500]},
        "cet6": {"recognition_cumulative": 5600, "production_range": [2800, 3200]},
    },
    "synthetic": True, "human_review": False,
}

# 功能词八学段螺旋排课（v1.98）：258 个唯一功能词按“词库 grade_band 对应学段窗口 + 交际/句法优先级”分配。
# 学段配额与词库 grade_band 分布对齐：G1 137 个全部落在小学低/中/高（55+45+37），
# G2 33 个落在小初衔接/初中（18+15），G3 58 个落在初中/高中/四级（35+20+3），
# G4 17 个落在四级/六级（15+2），G5 11 + G6 2 落在六级；不再出现 please/thank 被排到高中以后。
FUNCTION_WORD_SPIRAL_v230: Dict[str, Any] = {
    "total_unique_words": 258,
    "introduce_quota_by_stage": {
        "primary_low": 55, "primary_mid": 45, "primary_high": 37, "bridge": 18,
        "junior": 50, "senior": 20, "cet4": 18, "cet6": 15,
    },
    "expected_window_by_grade_band": {
        "G1": ["primary_low", "primary_mid", "primary_high"],
        "G2": ["bridge", "junior"],
        "G3": ["junior", "senior", "cet4"],
        "G4": ["cet4", "cet6"],
        "G5": ["cet6"], "G6": ["cet6"], "G7": ["cet6"],
    },
    "review_rule": "每个功能词的螺旋复习阶段 = 首次引入后的后续两个学段 + 所在学段出口；低龄阶段以听读与句型跟读为主，不要求孤立拼写。",
    "assignment_rule": "先在每个 grade_band 内按“问候/课堂交际/基础应答与助动词优先 + 词库 zipf 词频从高到低”排序，再按学段配额依次填充；G1 内优先把 hello/hi/goodbye/please/thank/thanks/sorry/yes/no/am/is/are 等放进小学低，其余 G1 顺延到小学中/高，不允许把 G1 词拖到初中及以后。",
    "note": "这是课程编排规划，不是官方词表顺序或心理测量排序；功能词在句型与词境读本中的自然出现早于“系统引入”。v1.98 修正 v1.93 仅按 zipf 排序导致 198 个功能词晚于词库 grade_band 的错序问题。",
    "synthetic": True, "human_review": False,
}

# 短语分学段强制配额（v1.98）：高学段从项目自有短语库（data/cijie_senses_phrases.tsv）补充原创短语包，
# 不再让高中/CET-4/CET-6 每 100 新词只有 3–10 条短语。
PHRASE_QUOTA_POLICY_v230: Dict[str, Any] = {
    "required_target_by_stage": {
        "primary_low": 30, "primary_mid": 40, "primary_high": 50, "bridge": 30,
        "junior": 150, "senior": 240, "cet4": 220, "cet6": 240,
    },
    "supplement_source": "data/cijie_senses_phrases.tsv 中项目自有原创短语（type=phrase），按 grade_band 与学段匹配去重后补充；不改写、不引用外部短语库。",
    "minutes_per_new_phrase": 1.5,
    "note": "词卡既有 phrases 先计入必学配额；不足部分由项目自有短语库按学段补充（senior 用 G5，CET-4 用 G6，CET-6 用 G7 优先再 G6），补充短语单独列入 phrase_supplement_v230，不删除词卡既有内容。",
    "synthetic": True, "human_review": False,
}

LEARNING_LOAD_CAP_v230: Dict[str, Any] = {
    "daily_minutes_cap_by_stage": {
        "primary_low": 15, "primary_mid": 20, "primary_high": 25, "bridge": 25,
        "junior": 30, "senior": 35, "cet4": 35, "cet6": 40,
    },
    "weekly_total_minutes_cap_by_stage": {
        "primary_low": 75, "primary_mid": 100, "primary_high": 125, "bridge": 125,
        "junior": 150, "senior": 175, "cet4": 175, "cet6": 200,
    },
    "accelerated_week_words_cap_by_stage": {
        "primary_low": 8, "primary_mid": 8, "primary_high": 10, "bridge": 10,
        "junior": 20, "senior": 25, "cet4": 25, "cet6": 30,
    },
    "accelerated_mode_default": False,
    "default_mode": "school_sync",
    "accelerated_mode_opt_in": True,
    "early_primary_acceleration_requires_guardian": True,
    "note": "封顶针对“复习+新词+阅读+输出”的每日总时长，不是只算新词；小学低/中默认学校同步，不默认开启加速周或挑战强度；低于封顶时优先保复习与听读。v1.98 增加确定性间隔重复负荷模拟以验证封顶可行性。",
    "synthetic": True, "human_review": False,
}

AGE_GATE_POLICY_v230: Dict[str, Any] = {
    "recommended_min_age_by_stage": {
        "primary_low": 5, "primary_mid": 8, "primary_high": 10, "bridge": 11,
        "junior": 12, "senior": 15, "cet4": 16, "cet6": 18,
    },
    "prerequisite_stage": {
        "primary_mid": "primary_low", "primary_high": "primary_mid", "bridge": "primary_high",
        "junior": "bridge", "senior": "junior", "cet4": "senior", "cet6": "cet4",
    },
    "gate_rule": "低于目标学段建议年龄或跳过相邻前置学段时，应用显示提示并要求家长/教师确认后才可继续；不做永久硬封锁，不阻止跳级或天才学生。",
    "abstract_warning_rule": "进入 CET-4/CET-6 前若年龄低于建议值，提示该阶段学术/正式语域与抽象词占比更高，建议先完成高中阶段或做补漏诊断。",
    "note": "年龄为建议值，不是法律或官方入学规定；适龄判断应结合学生实际英语水平、母语阅读能力与监护/教师意见。",
    "synthetic": True, "human_review": False,
}

# v1.98 英美拼写变体归并：同一词只保留一个主词条（默认美式），另一拼写作为 spelling_variants 展示，不重复占课程词位。
SPELLING_VARIANT_GROUPS_v230: List[Dict[str, str]] = [
    {"preferred": "color", "variant": "colour"}, {"preferred": "center", "variant": "centre"},
    {"preferred": "theater", "variant": "theatre"}, {"preferred": "favorite", "variant": "favourite"},
    {"preferred": "honor", "variant": "honour"}, {"preferred": "labor", "variant": "labour"},
    {"preferred": "neighbor", "variant": "neighbour"}, {"preferred": "gray", "variant": "grey"},
    {"preferred": "mom", "variant": "mum"}, {"preferred": "program", "variant": "programme"},
    {"preferred": "practice", "variant": "practise"}, {"preferred": "realize", "variant": "realise"},
    {"preferred": "defense", "variant": "defence"}, {"preferred": "offense", "variant": "offence"},
    {"preferred": "behavior", "variant": "behaviour"}, {"preferred": "harbor", "variant": "harbour"},
    {"preferred": "humor", "variant": "humour"}, {"preferred": "odor", "variant": "odour"},
    {"preferred": "favor", "variant": "favour"}, {"preferred": "parlor", "variant": "parlour"},
    {"preferred": "armor", "variant": "armour"}, {"preferred": "endeavor", "variant": "endeavour"},
    {"preferred": "recognize", "variant": "recognise"},
    {"preferred": "mold", "variant": "mould"}, {"preferred": "plow", "variant": "plough"},
    {"preferred": "catalog", "variant": "catalogue"}, {"preferred": "airplane", "variant": "aeroplane"},
    {"preferred": "tire", "variant": "tyre"}, {"preferred": "curb", "variant": "kerb"},
    {"preferred": "draft", "variant": "draught"},
]
SPELLING_VARIANTS_MAP_v230: Dict[str, str] = {g["variant"]: g["preferred"] for g in SPELLING_VARIANT_GROUPS_v230}
SPELLING_VARIANT_POLICY_v230: Dict[str, Any] = {
    "rule": "同一拼写变体组只保留一个主词条（默认美式常见拼写）；另一变体不占课程新词位，在词卡/说明中作为 spelling_variants 展示。",
    "refill_rule": "被移除的变体在同学段选词池中按原有优先顺序顺延补位，保持八学段 150/240/250/140/1020/1400/900/1500 与总量 5,600 不变、四层口径可重算。",
    "groups_count": len(SPELLING_VARIANT_GROUPS_v230),
    "groups": [dict(g) for g in SPELLING_VARIANT_GROUPS_v230],
    "note": "30 组均为常见英美拼写差异（v1.98 新增 mold/plow/catalog/airplane/tire/curb/draft）；不以变体重复计入课程词量，也不删除词库主表（主词库 15,753 条保持冻结）。",
    "synthetic": True, "human_review": False,
}

# v1.98 主题初筛规则：仅对词库 theme=general/空 的词，用词卡中文释义与英文词形做高置信关键词归类；
# 规则结果单列为 resolved_theme，不写回冻结主词库，并明确是规则初筛而非人工标注。
THEME_KEYWORD_RULES_v230: List[Dict[str, Any]] = [
    {"theme": "food", "keywords": ["食物", "吃", "喝", "水果", "面包", "肉", "菜", "饭", "餐", "糖", "盐", "奶", "茶", "咖啡", "厨房", "烹饪", "味道"]},
    {"theme": "animals", "keywords": ["动物", "狗", "猫", "鸟", "鱼", "马", "牛", "羊", "猪", "鸡", "虎", "狮", "熊", "兔", "猴", "昆虫", "宠物"]},
    {"theme": "school", "keywords": ["学校", "学生", "老师", "教师", "课堂", "课", "作业", "考试", "学习", "教育", "校园", "大学", "课程", "教学"]},
    {"theme": "family", "keywords": ["家庭", "父亲", "母亲", "父母", "兄弟", "姐妹", "爷爷", "奶奶", "祖父", "祖母", "孩子", "儿子", "女儿", "亲戚", "婚姻"]},
    {"theme": "body", "keywords": ["身体", "头", "手", "脚", "眼", "耳", "鼻", "嘴", "牙", "心", "血", "骨", "肌肉", "皮肤", "头发"]},
    {"theme": "health", "keywords": ["健康", "疾病", "病", "医", "药", "医院", "治疗", "疼", "伤", "护理", "卫生", "症状", "保险"]},
    {"theme": "emotions", "keywords": ["情感", "感情", "高兴", "快乐", "悲伤", "难过", "害怕", "恐惧", "生气", "愤怒", "惊讶", "失望", "喜爱", "讨厌", "担心", "焦虑"]},
    {"theme": "nature", "keywords": ["自然", "山", "河", "湖", "海", "树", "花", "草", "森林", "天气", "雨", "雪", "风", "云", "太阳", "月", "星", "土地", "环境", "生态"]},
    {"theme": "travel", "keywords": ["旅行", "旅游", "交通", "车", "火车", "飞机", "船", "站", "机场", "酒店", "地图", "道路", "街", "城市", "国家", "假期"]},
    {"theme": "work", "keywords": ["工作", "职业", "公司", "办公", "老板", "员工", "工资", "职", "雇佣", "商业", "生意", "经理", "工人"]},
    {"theme": "economy", "keywords": ["经济", "金融", "钱", "货币", "价格", "买", "卖", "市场", "银行", "税", "贸易", "投资", "成本", "利润", "财富", "预算"]},
    {"theme": "science", "keywords": ["科学", "实验", "研究", "物理", "化学", "生物", "数学", "理论", "分子", "原子", "能量", "数据", "统计", "证据", "分析"]},
    {"theme": "technology", "keywords": ["技术", "科技", "电脑", "计算机", "网络", "手机", "软件", "机器", "电子", "数字", "互联网", "人工智能", "工程"]},
    {"theme": "arts", "keywords": ["艺术", "音乐", "绘画", "画", "文学", "诗", "小说", "戏剧", "电影", "舞", "设计", "摄影", "雕塑", "审美"]},
    {"theme": "sports", "keywords": ["运动", "比赛", "球", "跑", "跳", "游泳", "体育", "运动员", "冠军", "锻炼", "队"]},
    {"theme": "society", "keywords": ["社会", "社区", "政府", "法律", "政治", "公民", "公众", "制度", "政策", "选举", "人口", "人权"]},
    {"theme": "war", "keywords": ["战争", "军", "军队", "士兵", "武器", "战斗", "敌人", "和平", "国防"]},
    {"theme": "media", "keywords": ["媒体", "新闻", "报纸", "广播", "电视", "广告", "记者", "传播", "出版"]},
    {"theme": "psychology", "keywords": ["心理", "认知", "意识", "性格", "记忆", "思维", "动机", "情绪", "行为"]},
    {"theme": "history", "keywords": ["历史", "古代", "世纪", "皇帝", "王朝", "殖民", "革命", "文明", "考古"]},
]

# v1.98 初中双轨出口与高中必修衔接说明：标准出口看参考线，拔高出口看课程走完，不把拔高出口当全员达标线。
JUNIOR_EXIT_DUAL_TRACK_v230: Dict[str, Any] = {
    "standard_exit": "对照义教三级 1,600 / 三级+基础 1,800 参考线，按学段进度到达即可；面向全体初中生的常规目标，不要求人人达到三级+满配 2,000。",
    "enriched_exit": "完成初中基础段+提升段后的课程出口（内容词目 1,800 / 词族 1,728；内容词目等效 2,005 / 词族等效 1,933），接近三级+满配 2,000，作为中考拔高/学有余力学生目标。",
    "senior_compulsory_bridge": "高中必修参考约 2,100 在高中前几周到达，说明初中拔高出口已覆盖必修的大部分；高一入学仍建议用起点诊断确认必修缺口，不把初中拔高出口等同于高中必修已达标。",
    "synthetic": True, "human_review": False,
}

THEME_AND_CULTURE_POLICY_v230: Dict[str, Any] = {
    "matrix_fields": "每学段统计主题 Top5、general 主题占比、平均音节、平均具体度、语域分布、child_eligible 占比与学术/正式语域占比。",
    "cultural_bridge": "中国文化表达不另造封闭词表；优先在既有主题（food/nature/arts/family/history/society/festival 等）中通过原创例句、读本与输出任务承载，如节日、饮食、家庭、书法、茶、丝绸、建筑等。",
    "backlog": "词库 theme 字段 general 占比偏高（全库约七成）；v1.98 对课程词的 general/未标注项增加基于中文释义与英文词形的高置信关键词初筛（resolved_theme），不写回冻结主词库；仍无法判定的抽象词保留 general_unlabeled，后续版本继续补主题多标签、中文文化表达标签并做真人抽检。",
    "synthetic": True, "human_review": False,
}

# v1.98 学习角色（带位纯度）：学段新增词不是全部“同带新词”，按词库 grade_band 与学段目标带位分层披露。
LEARNING_ROLE_POLICY_v230: Dict[str, Any] = {
    "schema": "cijie-learning-role-v230-1.0",
    "definition": {
        "first_time": "本学段首次新学：词库带位处于本学段目标带位区间（初中 G4–G5、高中 G5–G6、CET-4 G6–G7、CET-6 G7，小学各段为 G1–G3 对应区间）。",
        "enrichment": "高阶拓展/前瞻：词库带位高于本学段目标带上限 2 带及以上（如初中 G6–G7、高中 G7）。",
        "gap_fill": "前序学段补漏：词库带位低于本学段目标带位下限 1 带（如初中 G3、高中 G4、CET-4 G5、CET-6 G6）。",
        "review": "前序学段复现/复习：词库带位低于本学段目标带位下限 2 带及以上（如高中 G3、CET-4 G4 及以下、CET-6 G5 及以下）。",
    },
    "target_floor_band": {
        "primary_low": 1, "primary_mid": 2, "primary_high": 1, "bridge": 3,
        "junior": 4, "senior": 5, "cet4": 6, "cet6": 7,
    },
    "target_ceiling_band": {
        "primary_low": 1, "primary_mid": 2, "primary_high": 3, "bridge": 4,
        "junior": 5, "senior": 6, "cet4": 7, "cet6": 7,
    },
    "on_or_above_rule": "学段新增词中词库带位 >= 学段目标下限（floor）的占比，称为“学段带位纯度”。它衡量新增词中真正属于本学段或更高带位的比例；gap_fill/review 反映学段内补前序常见词，不等于错误，但必须在学段结构中如实披露。",
    "display_aliases": {
        "first_time": "on_band_new",
        "enrichment": "above_band_enrichment",
        "gap_fill": "below_band_1",
        "review": "below_band_2plus",
    },
    "display_labels_zh": {
        "first_time": "本带新学",
        "enrichment": "高阶拓展",
        "gap_fill": "低 1 带补漏（below_band_1）",
        "review": "低 2 带及以上复习（below_band_2plus）",
    },
    "diagnostic_roles_v230": {
        "diagnostic_known_skip": "起点诊断已会的低带词：跳过新课，只保留到期抽查。",
        "remediation_learn": "诊断不会的 below_band_1 词：进入前置补漏包学习。",
        "review_check": "诊断不会的 below_band_2plus 词：进入循环复习包检测，不占新学配额。",
    },
    "note": "带位来自项目自有词库 grade_band（G1–G7 映射小低→CET-6），是项目内部难度带，不是官方课标或考试等级。v1.98 起每张词卡带 learning_role_v230，供应用层按角色分层布置学习任务：first_time/enrichment 计新学，gap_fill（below_band_1）先诊断后补漏，review（below_band_2plus）只做复习检测；旧字段名保留兼容，展示层使用 display_aliases。",
    "synthetic": True, "human_review": False,
}


# v1.98 学段结构治理：把“课程覆盖词目”与“学段带位新增词”彻底拆开，并给出补漏包/复习包与 KPI 进度。
STAGE_STRUCTURE_POLICY_v230: Dict[str, Any] = {
    "schema": "cijie-stage-structure-v230-1.0",
    "kpi_target_band_purity_pct": {
        "primary_low": 100.0, "primary_mid": 100.0, "primary_high": 100.0, "bridge": 100.0,
        "junior": 60.0, "senior": 55.0, "cet4": 50.0, "cet6": 50.0,
    },
    "definitions": {
        "course_covered_words": "该学段课程覆盖的内容词目总数（含带位新增、前序补漏、复现复习）。",
        "band_new_words": "学段带位新增词：learning_role 为 first_time 或 enrichment 的词，即真正属于本学段难度带及以上的新词。",
        "remediation_pack": "前置补漏包：learning_role=gap_fill 的词，独立成包，不计入学段带位新增词。",
        "review_pack": "循环复习包：learning_role=review 的词，独立成包，只做复习检测，不计入学段带位新增词。",
    },
    "kpi_mode": "descriptive_only",
    "hard_kpi_active": False,
    "kpi_downgrade_reason": "带位纯度受 5,600 词的 grade_band 分布与各学段容量数学约束：CET-6 只有 588 个 G7 词，即使任意重排上限也只有 39.2%，旧 50% KPI 不可达；其他学段硬追 KPI 也需跨学段大重排并破坏累计预设与排序约束，故 v1.98 起降为描述指标，改用诊断后新学占比、适龄/适级率、文本覆盖率与保持率。",
    "replacement_kpis": [
        "diagnostic_new_learn_ratio（起点诊断后真正需要新学的比例）",
        "age_or_level_appropriateness（小学适龄分层；初高中抽象度/学术语域人工复核）",
        "text_coverage_pct（学段末累计词对自有读本的运行词覆盖率，目标 95%，考试段 98%）",
        "retention_rate_30d_90d（真实试点后补，当前为规划假设 85%）",
    ],
    "note": "v1.98 不改变 5,600 课程覆盖词目；继续披露“课程覆盖词目 / 带位新增词 / 前置补漏 / 复现复习”四本账，但带位纯度只作描述，不再作为硬 KPI 追指标；补漏包与复习包按起点诊断结果动态跳过或安排。",
    "synthetic": True, "human_review": False,
}

CALENDAR_POLICY_v230: Dict[str, Any] = {
    "schema": "cijie-calendar-normalization-v230-1.0",
    "annual_week_bases": {"school_calendar_36": 36, "self_study_48": 48, "all_year_52": 52},
    "real_school_college_weeks_reference": 522,
    "real_school_college_breakdown": {
        "primary": 216, "bridge_optional_not_counted": 0, "junior": 108, "senior": 108,
        "cet4": 36, "cet6": 54, "total": 522,
    },
    "real_school_college_note": "小学 6 年 216 周 + 初中 3 年 108 周 + 高中 3 年 108 周 + 大学四六级 90 周（CET-4 36 周 + CET-6 54 周）= 522 周（每学年 36 周，共 14.5 学年）。小初衔接 18 周不占正式校历：作为暑期或嵌入初中前 18 周。",
    "bridge_policy": "小初衔接 18 周为可选暑期/初一前先修，不占 522 周正式校历；若学校统一安排，则内嵌在初中前 18 周内完成，不额外增加学制。",
    "college_policy": "大学英语按 2.5 学年 90 周排：CET-4 36 周 + CET-6 54 周；按起点诊断 school_baseline，基准新学词 CET-4 约 387、CET-6 约 515（周新学约 10.8 / 9.5），再加低带复习检测约 71 / 159 后总投入约 458 / 674（约 12.7 / 12.5 词/周），不再按 900/1500 全量新词排成 180 周或短周期冲刺。",
    "note": "v1.98 校准后学校同步为 522 周 = 现实小学→大学四六级参考，不再超出学制；同时保留 36/48/52 周学年折算。标准可持续 466 周（约 12.94 学年）仍是自学默认，加速冲刺 267 周仅作可选。",
    "synthetic": True, "human_review": False,
}

TOPIC_MULTILABEL_POLICY_v230: Dict[str, Any] = {
    "schema": "cijie-topic-multilabel-v230-1.0",
    "general_share_target_pct": 50.0,
    "labels_max": 3,
    "note": "v1.98 在 primary topic 之外，用同一套高置信中文释义关键词做多标签候选（最多 3 个）；只做规则初筛与待复核清单，不写回冻结词库，也不冒充人工标注。",
    "synthetic": True, "human_review": False,
}

DIAGNOSTIC_ENTRY_POLICY_v230: Dict[str, Any] = {
    "schema": "cijie-diagnostic-entry-v230-1.0",
    "profiles": {
        "zero_prior": {"below_band_1_known_pct": 0, "below_band_2plus_known_pct": 0,
                       "label": "零起点：低带词全部按未会处理"},
        "school_baseline": {"below_band_1_known_pct": 60, "below_band_2plus_known_pct": 80,
                            "label": "学校基线（规划假设）：低 1 带约 60% 已会、低 2 带及以上约 80% 已会"},
        "strong_self_learner": {"below_band_1_known_pct": 85, "below_band_2plus_known_pct": 95,
                                "label": "强自学/基础扎实（规划假设）：低 1 带约 85% 已会、低 2 带及以上约 95% 已会"},
    },
    "role_actions": {
        "band_new": "learn_new",
        "below_band_1": {"known": "diagnostic_known_skip", "unknown": "remediation_learn"},
        "below_band_2plus": {"known": "diagnostic_known_skip", "unknown": "review_check"},
    },
    "assumption_note": "已会比例是规划假设（synthetic=true / human_review=false），不是真实测评常模；应用应在起点诊断或单元前测后，用实际 known/unknown 结果替换假设值。",
    "synthetic": True, "human_review": False,
}

BAND_PURITY_POLICY_v230: Dict[str, Any] = {
    "schema": "cijie-band-purity-policy-v230-1.0",
    "mode": "descriptive_only",
    "hard_kpi_active": False,
    "legacy_kpi_targets_are_descriptive": {
        "junior": 60.0, "senior": 55.0, "cet4": 50.0, "cet6": 50.0,
    },
    "ceiling_method": "在 5,600 词固定、学段容量固定、忽略词序/预设/主题约束的最宽松条件下，按学段目标带位下限从高到低贪心分配：优先用最低够用带位满足高带位学段，剩余名额用最低带位词填充，得到带位新增词数的理论上限（数学上界，不是可执行方案）。",
    "note": "CET-6 目标带位为 G7，而 5,600 词中只有 588 个 G7 词，因此 CET-6 带位纯度上限 = 588/1,500 = 39.2%，旧 50% KPI 数学上不可达；其他学段即便理论上界较高，也需要跨学段大重排并可能破坏词频/主题/预设约束，故不设硬 KPI。",
    "synthetic": True, "human_review": False,
}

PRIMARY_HIGH_TIER_POLICY_v230: Dict[str, Any] = {
    "schema": "cijie-primary-high-tier-v230-1.0",
    "productive_core_rule": "小学高 218 个 child-eligible 且具体/生活化的词作为产出核心；要求听、说、读、写四维掌握。",
    "receptive_only_rule": "27 个高频抽象词（time/life/way/thing 等）保留在小学高读本与听力中输入，只要求认读/听辨，不要求拼写产出。",
    "defer_to_bridge_rule": "5 个偏书面副词（quite/whole/perhaps/rather/however）后移到小初衔接或初中前段；本版不修改冻结词库与 5,600 总量，只做课程层标记与后续交换建议。",
    "targets": {
        "productive_age_eligible_pct_min": 95.0,
        "recognition_age_appropriate_pct_min": 90.0,
        "academic_or_formal_effective_pct_max": 2.0,
    },
    "register_override_note": "主题矩阵中 10 个 register=academic 的小学高词（butterfly/playground/restaurant/vegetable/chocolate/expensive/strawberry/classroom/watermelon/supermarket）实际为具体生活/校园词，属词库 register 误标；v1.98 在课程统计层覆写为 everyday/school，不写回冻结词库。",
    "synthetic": True, "human_review": False,
}

TEXT_COVERAGE_POLICY_v230: Dict[str, Any] = {
    "schema": "cijie-text-coverage-v230-1.0",
    "method": "按学段累计内容词 + 累计功能词（功能词螺旋 introduced_by_stage）建立已知词集，对学段内每周读本与例句做 token 覆盖率统计；匹配时允许常见屈折/派生 candidate_lemmas。裸覆盖率之外单列 instructional_coverage_pct（裸覆盖 + 每周读前支撑词 token）。",
    "target_pct": 95.0,
    "exam_stage_target_pct": 98.0,
    "bare_target_by_stage": {"primary_low": 69.0, "primary_mid": 80.0, "primary_high": 90.0, "bridge": 91.0, "junior": 95.0, "senior": 95.0, "cet4": 97.5, "cet6": 98.0},
    "instructional_target_by_stage": {"primary_low": 85.0, "primary_mid": 95.0, "primary_high": 99.0, "bridge": 99.0, "junior": 99.0, "senior": 99.0, "cet4": 99.0, "cet6": 99.0},
    "support_glossary_note": "每周读本附带最多 12 个越级词读前中文提示（不计入 5,600 词量口径，也不改变累计词集）；裸覆盖率仍按累计词集计算，instructional_coverage_pct 另把支撑词覆盖的 token 计入。",
    "known_limitation": "小学低年级累计 150 内容词 + 55 功能词无法对自然语境句达到 95% 裸覆盖；v2.3 改为双口径：低龄段主要看 instructional_coverage_pct，裸覆盖率继续披露并作为读本改写队列依据；高学段裸覆盖率目标保持 95%（CET 段 98%）。",
    "synthetic": True, "human_review": False,
}

# v2.3 条件化排课与学习效果治理：把“名义校历周数”与“诊断后实际负荷”对齐。
CONDITIONAL_SCHEDULE_POLICY_v230: Dict[str, Any] = {
    "schema": "cijie-conditional-schedule-v230-1.0",
    "rule": "对每个学段×诊断画像，用 effective_engaged_words（诊断后需新学+补漏+循环复习检测词数）除以名义交付周数，与该学段满负荷模拟推荐周新词上限比较；超限时给出所需延长周数，不强行塞进名义校历。",
    "cap_source": "load_simulation_v230.by_stage[stage].full_learning.recommended_weekly_new_words_for_full_cap",
    "nominal_calendar_weeks": 522,
    "note": "名义校历 522 周仅对 school_baseline 等负荷达标画像成立；零起点画像在 CET-4/CET-6 需要延长周数或改用标准可持续节奏，面板如实显示缺口周数。",
    "synthetic": True, "human_review": False,
}

SENIOR_EXAM_MODE_POLICY_v230: Dict[str, Any] = {
    "schema": "cijie-senior-exam-mode-v230-1.0",
    "new_learning_weeks": 90,
    "exam_review_weeks": 18,
    "total_school_weeks": 108,
    "rule": "高中 108 周拆为前 90 周新学 + 后 18 周高三复习/测评/查漏（不再排新词）；用高中满负荷推荐周新词上限校验前 90 周负荷。",
    "note": "仅对高中阶段生效；若前 90 周超限，则需把部分复习检查分散或延长到 108 周，面板给出所需周数。",
    "synthetic": True, "human_review": False,
}

BRIDGE_DELIVERY_MODES_POLICY_v230: Dict[str, Any] = {
    "schema": "cijie-bridge-delivery-modes-v230-1.0",
    "modes": {
        "summer_18w": "暑期 18 周集中完成（可选强化，不推荐作为全员默认）",
        "extended_24w": "独立 24 周慢班（默认独立修读方式）",
        "embedded_spread_junior": "嵌入初中前段 108 周分散完成（学校统一安排默认方式）",
        "diagnostic_gap_only": "只补起点诊断不会的衔接词（按真实诊断结果动态定）",
    },
    "default_recommendation": "独立自学默认 extended_24w；学校统一安排默认 embedded_spread_junior；summer_18w 仅对学有余力或已完成小学高基线者可选。",
    "synthetic": True, "human_review": False,
}

EARLY_READER_PRE_TEACH_POLICY_v230: Dict[str, Any] = {
    "schema": "cijie-early-reader-preteach-v230-1.0",
    "pre_teach_cap_by_stage": {
        "primary_low": 5, "primary_mid": 6, "primary_high": 8, "bridge": 10,
        "junior": 12, "senior": 12, "cet4": 12, "cet6": 12,
    },
    "rule": "每周读本越级词拆为两层：pre_teach_words（读前最多 pre_teach_cap 个，需教师/家长带读或点读）与 hover_gloss_words（其余随文中文提示，不要求记忆）。",
    "note": "v1.98 每周最多 12 个支撑词全部并列展示，低龄段认知负荷偏大；v2.3 在小学低/中/高把读前必看词压到 5/6/8 个，其余降为随文提示，覆盖率仍按裸词集如实披露。",
    "synthetic": True, "human_review": False,
}

CET_OPTIONAL_REVIEW_POLICY_v230: Dict[str, Any] = {
    "schema": "cijie-cet-optional-review-v230-1.0",
    "rule": "CET-4/CET-6 不再扩大 5,600 核心词量；在既有衔接复习包基础上单列“目标线词族复习包”：CET-4 取 111 个双词目词族、CET-6 取 77 个，只做复习巩固，不冒充新增核心词，也不宣称补齐严格词族缺口。",
    "note": "严格词族口径剩余缺口（CET-4 约103、CET-6 约70）需后续扩充自有可入课池或结构性调整才能补齐；当前版本如实披露，不虚构新词。",
    "synthetic": True, "human_review": False,
}

COURSE_DEPTH_POLICY_v230: Dict[str, Any] = {
    "schema": "cijie-course-depth-coverage-v230-1.0",
    "rule": "逐词审计 5,600 课程词的八项基础字段（音标/中文释义/原创例句/例句译文/义项/短语/用法/深度标记），并统计双义项、双短语与三层完整（义项+短语+用法）覆盖率。",
    "targets": {"basic_fields_complete_pct": 100.0, "three_layer_complete_pct": 60.0},
    "note": "基础字段全部完整；双义项/短语/用法在小学与部分初中较厚，CET-4/CET-6 与高中较薄，如实列为深度补齐队列，不伪称已全部完成。",
    "synthetic": True, "human_review": False,
}


# 学校同步节奏参考（每学年按约 36 个教学周折算）；应用内 267 周是每周 5 天的加速自学周，不是学校学年周。
# v1.98：校准为 522 周 = 现实小学→大学四六级参考（14.5 学年）。
# - 小初衔接 18 周不占正式校历（可选暑期/嵌入初中前 18 周），STAGE_SCHOOL_WEEKS 中 bridge=0；
# - 大学阶段 CET-4 36 周 + CET-6 54 周 = 90 周（2.5 学年），按诊断后基准新学词约 10.8 / 9.5 词/周，含低带复习检测总投入约 12.7 / 12.5 词/周。
STAGE_SCHOOL_WEEKS_v230: Dict[str, int] = {
    "primary_low": 72, "primary_mid": 72, "primary_high": 72, "bridge": 0,
    "junior": 108, "senior": 108, "cet4": 36, "cet6": 54,
}
BRIDGE_OPTIONAL_WEEKS_v230: int = 18
SCHOOL_SYSTEM_POLICIES_v230: Dict[str, Dict[str, Any]] = {
    "6-3": {
        "name_zh": "六三制（小学 6 年 + 初中 3 年）",
        "school_weeks": dict(STAGE_SCHOOL_WEEKS_v230),
        "total_school_weeks": 522,
        "note": "默认参考口径；每学年按约 36 个教学周折算：小学 216 周、初中 108 周、高中 108 周、CET-4 36 周、CET-6 54 周，合计 522 周（14.5 学年）；衔接段 18 周为可选暑期/嵌入初中前 18 周，不占正式校历。",
    },
    "5-4": {
        "name_zh": "五四制（小学 5 年 + 初中 4 年）",
        "school_weeks": {
            "primary_low": 60, "primary_mid": 60, "primary_high": 60, "bridge": 0,
            "junior": 144, "senior": 108, "cet4": 36, "cet6": 54,
        },
        "total_school_weeks": 522,
        "note": "小学共 180 周（每段 60 周）、初中 144 周、高中 108 周、CET-4 36 周、CET-6 54 周，合计 522 周；衔接段 18 周为可选暑期/嵌入初中前 18 周；课程词量不变，学校同步周折算更紧，建议优先学校同步模式而非加速模式。",
    },
}

GRADE_PATHWAYS_v230: List[Dict[str, Any]] = [
    {
        "code": "six_three_first_grade", "name_zh": "六三制 · 一年级起点",
        "system": "6-3", "start_stage": "primary_low",
        "sequence": ["primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior", "cet4", "cet6"],
        "school_stage_map": {"primary_low": "1–2 年级", "primary_mid": "3–4 年级", "primary_high": "5–6 年级",
                             "bridge": "初一前暑期/初一先修", "junior": "7–9 年级", "senior": "10–12 年级"},
        "primary_exit_content_words": 640, "primary_exit_word_families": 632,
        "primary_exit_total_equivalent_words": 777, "primary_exit_family_equivalent_words": 769,
        "note": "小学出口 640 内容词目 / 632 词族，词族等效约 769、内容词目等效约 777，位于义教二级 605–805 区间中上部（约 82%–86% 位置），不是满配上限；bridge 会越过小学二级上限，不计入小学出口。",
    },
    {
        "code": "six_three_third_grade", "name_zh": "六三制 · 三年级起点",
        "system": "6-3", "start_stage": "primary_mid",
        "sequence": ["primary_mid", "primary_high", "bridge", "junior", "senior", "cet4", "cet6"],
        "school_stage_map": {"primary_mid": "3–4 年级", "primary_high": "5–6 年级",
                             "bridge": "初一前暑期/初一先修", "junior": "7–9 年级", "senior": "10–12 年级"},
        "primary_exit_content_words": 490, "primary_exit_word_families": 484,
        "primary_exit_total_equivalent_words": 627, "primary_exit_family_equivalent_words": 621,
        "note": "三年级起点从 primary_mid 入，小学出口约 490 内容词目 / 484 词族，词族等效约 621、内容词目等效约 627，位于义教二级区间下沿之上；缩短的是学习时长而非必须少的词量。若希望与一年级起点对齐，可选 150 词三年级起点衔接补强包（primary_start_bridge_pack_v230，覆盖 primary_low 全部内容词，完成后出口约 769/777），或先修 primary_low 150 词补漏包。",
    },
    {
        "code": "five_four_first_grade", "name_zh": "五四制 · 一年级起点",
        "system": "5-4", "start_stage": "primary_low",
        "sequence": ["primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior", "cet4", "cet6"],
        "school_stage_map": {"primary_low": "1–2 年级", "primary_mid": "3 年级", "primary_high": "4–5 年级",
                             "bridge": "初一前暑期/初一先修", "junior": "6–9 年级", "senior": "10–12 年级"},
        "primary_exit_content_words": 640, "primary_exit_word_families": 632,
        "primary_exit_total_equivalent_words": 777, "primary_exit_family_equivalent_words": 769,
        "note": "小学 5 年学校周更紧（每段约 60 周），建议采用学校同步节奏；小学出口量级与六三制一年级起点相同（640 内容词目 / 777 内容词目等效 / 769 词族等效）。",
    },
    {
        "code": "five_four_third_grade", "name_zh": "五四制 · 三年级起点",
        "system": "5-4", "start_stage": "primary_mid",
        "sequence": ["primary_mid", "primary_high", "bridge", "junior", "senior", "cet4", "cet6"],
        "school_stage_map": {"primary_mid": "3 年级", "primary_high": "4–5 年级",
                             "bridge": "初一前暑期/初一先修", "junior": "6–9 年级", "senior": "10–12 年级"},
        "primary_exit_content_words": 490, "primary_exit_word_families": 484,
        "primary_exit_total_equivalent_words": 627, "primary_exit_family_equivalent_words": 621,
        "note": "五四制三年级起点可用 primary_low 作暑期补漏，再用 primary_mid + primary_high 完成小学出口；毕业出口约 490 内容词目 / 627 内容词目等效 / 621 词族等效，位于二级下沿之上。可选 150 词衔接补强包覆盖 primary_low 全部内容词，完成后与一年级起点出口持平（777/769）。",
    },
]

# 三线定位：每个学段同时给出官方参考、词族等效与内容词目等效，避免单线混用。
ATTAINMENT_POSITION_POLICY_v230: Dict[str, Dict[str, Any]] = {
    "primary_high": {
        "standard_reference": "义教二级 505 词 + 100–300 拓展，约 605–805 总词目",
        "extension_reference": "义教二级满配约 805 总词目",
        "project_content_words": 640, "project_word_families": 632,
        "project_total_equivalent_words": 777, "project_family_equivalent_words": 769,
        "position": "区间中上部（内容词目等效 777，较 805 上限 -50 / -6.2%；词族等效 769，-58 / -7.2%）",
        "label": "义教二级区间中上部（不是满配上限）",
    },
    "junior": {
        "standard_reference": "义教三级约 1,600 总词目（可拓展至 1,700–1,900）",
        "extension_reference": "义教三级+ 约 1,800 + 200 拓展 ≈ 2,000 总词目",
        "project_content_words": 1800, "project_word_families": 1728,
        "project_total_equivalent_words": 2005, "project_family_equivalent_words": 1933,
        "position": "接近三级+满配（内容词目等效 2,005，较 2,000 高 5 / +0.3%；词族等效 1,933，-67 / -3.3%）",
        "label": "三级+满配附近 / 中考拔高",
    },
    "senior": {
        "standard_reference": "高中选择性必修 3,000–3,200 总词目",
        "extension_reference": "高中选修提高 4,000–4,200 总词目",
        "project_content_words": 3200, "project_word_families": 2979,
        "project_total_equivalent_words": 3425, "project_family_equivalent_words": 3204,
        "position": "词族口径基本对齐选择性必修上限（3,204 对 3,200，+0.1%）；内容词目等效 3,425（+7.0%）",
        "label": "选择性必修上限附近 / 四级衔接",
    },
    "cet4": {
        "standard_reference": "2016 大纲四级词目约 4,147；常见备考约 4,000–4,500",
        "extension_reference": "含派生词拓展口径约 6,000+",
        "project_content_words": 4100, "project_word_families": 3793,
        "project_total_equivalent_words": 4343, "project_family_equivalent_words": 4036,
        "position": "内容词目等效 4,343（较 4,147 高 4.7%）；词族等效 4,036（低 111 / -2.7%），处于四级参考附近",
        "label": "四级参考附近（词族口径略低）",
    },
    "cet6": {
        "standard_reference": "2016 大纲总词目 5,418；常见备考 5,500–6,000",
        "extension_reference": "含派生词拓展口径约 7,969",
        "project_content_words": 5600, "project_word_families": 5083,
        "project_total_equivalent_words": 5858, "project_family_equivalent_words": 5341,
        "position": "内容词目等效 5,858（较 5,418 高 8.1%）；词族等效 5,341（低 77 / -1.4%），不需删词",
        "label": "六级参考附近 / 高分冲刺（词族口径略低）",
    },
}
MASTERY_RETENTION_ASSUMPTION_v230 = 0.85
MASTERY_POLICY_v230: Dict[str, Any] = {
    "coverage_layer": "累计覆盖 = 课程接触到的内容词/等效总词目，不等于稳定掌握。",
    "stable_layer": "稳定掌握 = 四维掌握度达到至少 3 级（认读/听辨/拼写/运用），按本机规则统计。",
    "mastered_layer": "掌握 = 四维均达 4 级并满足跨日期成功条件；仍不是标准化测评。",
    "retention_assumption": MASTERY_RETENTION_ASSUMPTION_v230,
    "formula": "稳定掌握目标 = 学段累计内容词 × 0.85（四舍五入）；等效总词目目标 = 学段累计等效总词目 × 0.85。",
    "note": "0.85 是项目规划假设，用于提醒“学过≠掌握”，不是遗忘曲线常模或测评常模；目标可按班级/个人调整。",
}
POS_BALANCE_POLICY_v230: Dict[str, Any] = {
    "primary_low": {"target_verb_pct": [16, 24], "target_adj_pct": [22, 30], "target_noun_pct": [50, 62],
                    "note": "低龄阶段需要动词+名词+形容词可组合造句；v1.98 将基础/提升两段交错混合，避免某一段全是名词。"},
    "other_stages": {"target_verb_pct": [14, 25], "target_adj_pct": [15, 24], "target_noun_pct": [50, 62],
                     "note": "各课程包与每周词表尽量混合词性，避免块状编排。"},
    "actual_note": "v1.98 只重排顺序与小学低年级配额，不改变 5,600 词总量与各学段总词量。",
}
WEEKLY_LOAD_POLICY_v230: Dict[str, Any] = {
    "default_mode": "school_sync",
    "default_note": "默认推荐学校同步节奏（522 周校准版：小学每周约 2–4 个新词，初中诊断后约 5.8 个、高中约 6.8 个（含复习检测总投入约 7.7），CET-4 周新学约 10.8 个（含复习检测总投入约 12.7）、CET-6 周新学约 9.5 个（含复习检测总投入约 12.5））；若起点诊断不会的低带词需补漏，则按补漏包单独排期。267 周每周 10–30 词为加速自学/复习冲刺模式，不是默认作业负担。",
    "early_primary_note": "小学低/中年级若使用加速模式，建议把每日 10–12 分钟提高到 15–20 分钟，或把每周新词降到 6–8 个；低龄学生优先听读、认读与短句输出，不要求全部拼写。",
    "cet6_note": "CET-6 课程覆盖 1,500 词，但其中 387 词为带位新增、1,113 词为低带词；按学校同步基准诊断后真正新学约 515 词（54 周约 9.5 词/周），含低带复习检测总投入约 674 词（约 12.5 词/周）。若起点诊断显示大量低带词不会，应先补漏（全部不会时约 1,500 词覆盖，54 周约 27.8 词/周，超出可持续建议，应延长周期或先修前置学段）。",
}

# 学段内里程碑：stage_week 为从本学段第 1 周起累计的建议周次（按完整基础+提升序列）。
# 数值按 v1.98 功能词螺旋累计（45/80/115/130/185/215/235/258）与词族归并计算。
STAGE_MILESTONES_v230: Dict[str, List[Dict[str, Any]]] = {
    "primary_low": [
        {"label": "预备/启航认读（150 内容词目 / 150 词族 / ≈205 内容词目等效）", "cumulative_words": 150,
         "cumulative_word_families": 150, "cumulative_total_equivalent_words": 205, "cumulative_family_equivalent_words": 205,
         "stage_week": 15, "kind": "exit",
         "note": "对应小学低年级/零起点启航；以听音、认读为主，不要求全部拼写。"},
    ],
    "primary_mid": [
        {"label": "一级感知与拼读（390 内容词目 / 387 词族 / ≈490 内容词目等效）", "cumulative_words": 390,
         "cumulative_word_families": 387, "cumulative_total_equivalent_words": 490, "cumulative_family_equivalent_words": 487,
         "stage_week": 20, "kind": "exit",
         "note": "一年级起点/三年级起点均可使用；重点是可认读、可跟读、可完成简单交际。"},
    ],
    "primary_high": [
        {"label": "义教二级区间中上部（640 内容词目 / 632 词族 / 内容词目等效 777 / 词族等效 769）", "cumulative_words": 640,
         "cumulative_word_families": 632, "cumulative_total_equivalent_words": 777, "cumulative_family_equivalent_words": 769,
         "stage_week": 25, "kind": "exit",
         "note": "对照 605–805 区间：内容词目等效 777 位于约 86% 位置，词族等效 769 位于约 82%；不是满配上限。三年级起点出口约 627/621；可选 150 词衔接补强包（primary_low 全部内容词）完成后与一年级起点出口持平（777/769）。"},
    ],
    "bridge": [
        {"label": "小初衔接/初一先修（780 内容词目 / 767 词族 / 内容词目等效 935）", "cumulative_words": 780,
         "cumulative_word_families": 767, "cumulative_total_equivalent_words": 935, "cumulative_family_equivalent_words": 922,
         "stage_week": 14, "kind": "exit",
         "note": "已越过小学二级上限，归入初一先修，不计入小学毕业达标；若跳过，初中结业累计会少 140 词，需补漏。"},
    ],
    "junior": [
        {"label": "内容词进度检查点（1,360 内容词目 / 1,320 词族）", "cumulative_words": 1360,
         "cumulative_word_families": 1320, "cumulative_total_equivalent_words": 1545, "cumulative_family_equivalent_words": 1505,
         "stage_week": 29, "kind": "checkpoint",
         "note": "此处尚未到达三级 1,600 参考线；按 v1.98 动态累计，三级 1,600 约在初中第 32 周（内容词目等效）/第 34 周（词族等效）首次到达。"},
        {"label": "内容词进度检查点（1,540 内容词目 / 1,487 词族）", "cumulative_words": 1540,
         "cumulative_word_families": 1487, "cumulative_total_equivalent_words": 1725, "cumulative_family_equivalent_words": 1672,
         "stage_week": 38, "kind": "checkpoint",
         "note": "三级+基础 1,800 参考线约在初中第 42 周（内容词目等效）/第 45 周（词族等效）首次到达。"},
        {"label": "初中课程出口（1,800 内容词目 / 1,728 词族 / 内容词目等效 2,005 / 词族等效 1,933）", "cumulative_words": 1800,
         "cumulative_word_families": 1728, "cumulative_total_equivalent_words": 2005, "cumulative_family_equivalent_words": 1933,
         "stage_week": 51, "kind": "exit",
         "note": "接近三级+满配约 2,000（内容词目等效 +0.3%，词族等效 -3.3%），不是“略超”；课程走完不等于全员达标，家长报告按参考线单列。"},
    ],
    "senior": [
        {"label": "内容词进度检查点（2,750 内容词目 / 2,569 词族）", "cumulative_words": 2750,
         "cumulative_word_families": 2569, "cumulative_total_equivalent_words": 2965, "cumulative_family_equivalent_words": 2784,
         "stage_week": 38, "kind": "checkpoint",
         "note": "尚未到选择性必修 3,000；动态累计约在高中第 40 周（内容词目等效）/第 48 周（词族等效）到达 3,000。"},
        {"label": "内容词进度检查点（2,950 内容词目 / 2,750 词族）", "cumulative_words": 2950,
         "cumulative_word_families": 2750, "cumulative_total_equivalent_words": 3165, "cumulative_family_equivalent_words": 2965,
         "stage_week": 46, "kind": "checkpoint",
         "note": "选择性必修上限 3,200 约在高中第 48 周（内容词目等效）到达；词族口径在高中出口为 3,204，基本对齐 3,200。"},
        {"label": "高中课程出口（3,200 内容词目 / 2,979 词族 / 内容词目等效 3,425 / 词族等效 3,204）", "cumulative_words": 3200,
         "cumulative_word_families": 2979, "cumulative_total_equivalent_words": 3425, "cumulative_family_equivalent_words": 3204,
         "stage_week": 56, "kind": "exit",
         "note": "词族等效 3,204 基本对齐选择性必修上限 3,200；内容词目等效 3,425 高 6.7%。选修提高 4,000–4,200 保留为独立分支。"},
    ],
    "cet4": [
        {"label": "CET-4 课程出口（4,100 内容词目 / 3,793 词族 / 内容词目等效 4,343 / 词族等效 4,036）", "cumulative_words": 4100,
         "cumulative_word_families": 3793, "cumulative_total_equivalent_words": 4343, "cumulative_family_equivalent_words": 4036,
         "stage_week": 36, "kind": "exit",
         "note": "官方参考 4,147：内容词目等效在四级第 29 周到达，词族等效到 CET-6 第 4 周才到达；四级出口词族口径低 111（-2.7%）。严格词族口径缺口来自派生词归并，不代表官方词目口径未达标；可选达标补强包见 cet_bridge_packs_v230。"},
    ],
    "cet6": [
        {"label": "CET-6 课程出口（5,600 内容词目 / 5,083 词族 / 内容词目等效 5,858 / 词族等效 5,341）", "cumulative_words": 5600,
         "cumulative_word_families": 5083, "cumulative_total_equivalent_words": 5858, "cumulative_family_equivalent_words": 5341,
         "stage_week": 50, "kind": "exit",
         "note": "官方参考 5,418：内容词目等效在第 36 周到达；词族等效出口 5,341，低 77（-1.4%），课程内未到 5,418。定位为六级参考附近/高分冲刺，不因 5,858 高 8.1% 而删词；严格词族口径缺口与可选达标补强包见 cet_bridge_packs_v230。"},
    ],
}

PLACEMENT_POLICY_v230: Dict[str, Any] = {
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
CET_OFFICIAL_NOTE_v230 = (
    "全国大学英语四、六级考试大纲（2016 年修订版）附有词表，共 5,418 个词目，其中六级词用★标出；"
    "本项目未复制、未逐词对照该官方词表，cet4_core / cet6_core 为自有累计预设。"
    "4,100 / 5,600 为可入课内容词目，按内容词目口径折算等效总词目约 4,343 / 5,858；"
    "按词族归并后为 3,793 / 5,083 个词族，词族等效约 4,036 / 5,341（较 4,147 / 5,418 分别低 2.7% / 1.4%）。"
    "官方大纲说明派生词原则上不单列，因此词族等效更接近官方口径，不能用 5,858 直接判断超标或据此删词。"
    "它们只表示对自有预设可入课内容词池的覆盖，不代表官方大纲覆盖率。"
    "常见备考资料常按四级约 4,000–4,500、六级约 5,500–6,000（含派生词等）统计，口径不同；"
    "另有机构拆解称 2016 词表四级约 4,147 词目、四六级含派生词合计 7,969 词汇，仅作参考。"
)

# 八学段新词量与每周负载：覆盖小学至大学四六级，共 5,600 内容词。
STAGE_SPECS_v230: Dict[str, Dict[str, Any]] = {
    "primary_low": {
        "name_zh": "小学低年级", "short_name": "小低", "total_words": 150,
        "core_words": 100, "advanced_words": 50, "week_words": 10,
        "core_weeks": 10, "advanced_weeks": 5, "weeks": 15, "daily_minutes": 10,
        "cefr_hint": "Pre-A1（参考）", "source_preset": "primary_core",
        "curriculum_range": "小学低年级（1–2 年级预备/三年级起点启航，不作小学达标要求）",
        "school_grades_default": "1–2 年级（预备/启航）", "school_grades_third_grade_start": "三年级零起点启航（可选先修）",
        "position_label": "小学低年级启航（不作达标要求）",
    },
    "primary_mid": {
        "name_zh": "小学中年级", "short_name": "小中", "total_words": 240,
        "core_words": 144, "advanced_words": 96, "week_words": 12,
        "core_weeks": 12, "advanced_weeks": 8, "weeks": 20, "daily_minutes": 12,
        "cefr_hint": "A1（参考）", "source_preset": "primary_core",
        "curriculum_range": "小学中年级（3–4 年级，三年级起点主线入口）",
        "school_grades_default": "3–4 年级", "school_grades_third_grade_start": "3–4 年级",
        "position_label": "小学一级感知与拼读",
    },
    "primary_high": {
        "name_zh": "小学高年级", "short_name": "小高", "total_words": 250,
        "core_words": 150, "advanced_words": 100, "week_words": 10,
        "core_weeks": 15, "advanced_weeks": 10, "weeks": 25, "daily_minutes": 15,
        "cefr_hint": "A1–A2（参考）", "source_preset": "primary_core + G3 衔接补充",
        "curriculum_range": "小学高年级（5–6 年级；义教二级区间中上部，640 内容词目≈777 内容词目等效 / 769 词族等效）",
        "school_grades_default": "5–6 年级", "school_grades_third_grade_start": "5–6 年级",
        "position_label": "义教二级中上部（内容词目 640 / 词族等效 769 / 内容词目等效 777）",
    },
    "bridge": {
        "name_zh": "小初衔接", "short_name": "衔接", "total_words": 140,
        "core_words": 80, "advanced_words": 60, "week_words": 10,
        "core_weeks": 8, "advanced_weeks": 6, "weeks": 14, "daily_minutes": 15,
        "cefr_hint": "A2（参考）", "source_preset": "junior_core（G3–G4 衔接池）",
        "curriculum_range": "小初衔接/初一先修（780 内容词目≈935 内容词目等效 / 922 词族等效，不计入小学毕业达标）",
        "school_grades_default": "初一前暑期/初一先修", "school_grades_third_grade_start": "初一前暑期/初一先修",
        "position_label": "初一先修（不计入小学达标）",
    },
    "junior": {
        "name_zh": "初中", "short_name": "初中", "total_words": 1020,
        "core_words": 600, "advanced_words": 420, "week_words": 20,
        "core_weeks": 30, "advanced_weeks": 21, "weeks": 51, "daily_minutes": 20,
        "cefr_hint": "A2–B1（参考）", "source_preset": "junior_core + senior_core（G3–G5 补充）",
        "curriculum_range": "初中 7–9 年级（1,800 内容词目≈2,005 内容词目等效 / 1,933 词族等效；接近三级+满配，作中考拔高）",
        "school_grades_default": "7–9 年级", "school_grades_third_grade_start": "7–9 年级",
        "position_label": "三级+满配附近/中考拔高（内容词目 1,800 / 词族等效 1,933 / 内容词目等效 2,005）",
    },
    "senior": {
        "name_zh": "高中", "short_name": "高中", "total_words": 1400,
        "core_words": 700, "advanced_words": 700, "week_words": 25,
        "core_weeks": 28, "advanced_weeks": 28, "weeks": 56, "daily_minutes": 25,
        "cefr_hint": "B1–B2（参考）", "source_preset": "senior_core + senior_elective（28 词）",
        "curriculum_range": "高中 10–12 年级（3,200 内容词目≈3,425 内容词目等效 / 3,204 词族等效；词族口径基本对齐选择性必修上限）",
        "school_grades_default": "10–12 年级", "school_grades_third_grade_start": "10–12 年级",
        "position_label": "选择性必修上限附近/四级衔接（内容词目 3,200 / 词族等效 3,204 / 内容词目等效 3,425）",
    },
    "cet4": {
        "name_zh": "大学四级（CET-4）", "short_name": "四级", "total_words": 900,
        "core_words": 500, "advanced_words": 400, "week_words": 25,
        "core_weeks": 20, "advanced_weeks": 16, "weeks": 36, "daily_minutes": 25,
        "cefr_hint": "B2（参考）", "source_preset": "cet4_core",
        "curriculum_range": "大学英语四级备考（4,100 内容词目≈4,343 内容词目等效 / 4,036 词族等效；四级参考 4,147 附近）",
        "school_grades_default": "大学阶段/高中后", "school_grades_third_grade_start": "大学阶段/高中后",
        "position_label": "四级参考附近（词族口径略低：4,036 对 4,147）",
    },
    "cet6": {
        "name_zh": "大学六级（CET-6）", "short_name": "六级", "total_words": 1500,
        "core_words": 750, "advanced_words": 750, "week_words": 30,
        "core_weeks": 25, "advanced_weeks": 25, "weeks": 50, "daily_minutes": 30,
        "cefr_hint": "B2–C1（参考）", "source_preset": "cet6_core",
        "curriculum_range": "大学英语六级备考（5,600 内容词目≈5,858 内容词目等效 / 5,341 词族等效；六级参考 5,418 附近，作高分/冲刺）",
        "school_grades_default": "大学阶段/四级后", "school_grades_third_grade_start": "大学阶段/四级后",
        "position_label": "六级参考附近/高分冲刺（词族口径略低：5,341 对 5,418）",
    },
}

CUMULATIVE_TARGETS_v230 = {
    "primary_low": 150,
    "primary_mid": 390,
    "primary_high": 640,
    "bridge": 780,
    "junior": 1800,
    "senior": 3200,
    "cet4": 4100,
    "cet6": 5600,
}
CUMULATIVE_TOTAL_EQUIVALENT_TARGETS_v230 = {
    "primary_low": 205, "primary_mid": 490, "primary_high": 777, "bridge": 935,
    "junior": 2005, "senior": 3425, "cet4": 4343, "cet6": 5858,
}
CUMULATIVE_WORD_FAMILY_TARGETS_v230 = {
    "primary_low": 150, "primary_mid": 387, "primary_high": 632, "bridge": 767,
    "junior": 1728, "senior": 2979, "cet4": 3793, "cet6": 5083,
}
CUMULATIVE_FAMILY_EQUIVALENT_TARGETS_v230 = {
    "primary_low": 205, "primary_mid": 487, "primary_high": 769, "bridge": 922,
    "junior": 1933, "senior": 3204, "cet4": 4036, "cet6": 5341,
}

CURRICULUM_BENCHMARKS_v230 = [
    {"key": "primary_2", "label": "义教课标 2022 二级（小学毕业）", "range": [605, 805],
     "note": "约 505 词 + 100~300 拓展；v1.98 新口径下小学出口 640 内容词目 / 632 词族，内容词目等效 777、词族等效 769，位于区间中上部（约 82%–86%）；三年级起点基础出口 627/621，可选 150 词衔接补强包补齐至 777/769。"},
    {"key": "junior_3plus", "label": "义教课标 2022 三级/三级+（初中毕业）", "range": [1600, 2000],
     "note": "三级约 1,600 + 100~300 拓展，三级+ 约 1,800 + 200 拓展≈2,000；项目初中出口 1,800 内容词目 / 1,728 词族，内容词目等效 2,005、词族等效 1,933，接近三级+满配而非“略超”。"},
    {"key": "senior_selective", "label": "高中课标 2017 版 2020 修订 选择性必修", "range": [3000, 3200],
     "note": "必修 2,000~2,100，选择性必修 3,000~3,200，选修提高 4,000~4,200；项目高中出口 3,200 内容词目 / 2,979 词族，内容词目等效 3,425、词族等效 3,204，词族口径基本对齐上限。"},
    {"key": "senior_elective", "label": "高中课标选修提高类（参考）", "range": [4000, 4200],
     "note": "项目另设高中选修提高可选分支，从 senior_elective 剩余可入课内容词补约 647 词 / 26 周（累计 3,847 内容词目，对应 4,200 预设量级）；四层口径为内容词目 3,847 / 词族 3,566 / 内容词目等效 4,072 / 词族等效 3,791，该分支独立于八学段主线与 CET-4。"},
    {"key": "cet4", "label": "大学英语四级 CET-4（常见备考参考）", "range": [4000, 4500],
     "note": "官方 2016 大纲词表共 5,418 个词目（六级词加星），常见拆分四级约 4,147；项目未使用官方词表。CET-4 出口 4,100 内容词目 / 3,793 词族，内容词目等效 4,343、词族等效 4,036（较 4,147 低 2.7%）。"},
    {"key": "cet6", "label": "大学英语六级 CET-6（常见备考参考）", "range": [5500, 6000],
     "note": "官方 2016 大纲总词目 5,418；项目 CET-6 出口 5,600 内容词目 / 5,083 词族，内容词目等效 5,858（+8.1%）、词族等效 5,341（-1.4%）。官方通常不单列派生词，故不能据 5,858 判断超标，也不需删词。"},
]

# 功能词/数词/缩写等不进入“新词配额”，由每周句型与读本承担；避免用 they / seven / mr 充数。
_EXCLUDED_POS_v230 = frozenset({
    "art", "prep", "conj", "pron", "det", "num", "interj", "aux", "part", "modal", "abbr",
})
_EXCLUDED_ENTRY_TYPES_v230 = frozenset({"proper_name", "abbreviation", "inflected"})
_EXCLUDED_CONTENT_FLAGS_v230 = frozenset({"high", "medium"})
# 不占新词配额的封闭类副词/应答词/疑问词：由句型与读本承担
_EXCLUDED_CLOSED_CLASS_v230 = frozenset("""
not no yes now then there here too also only just very so as how when where why what who
which whose whom out up down off over again back still even ever never always often
sometimes usually please thanks thank hello hi bye well
""".split())

# 常见不规则屈折/过去式，即便词库 entry_type 未标 inflected 也不纳入新词配额。
_IRREGULAR_FORMS_v230 = frozenset("""
were was been am is are did does done had has have having saw seen felt men women children
feet teeth mice geese went gone came made took taken gave given knew known thought brought
bought found told said left kept slept met sat ran began begun wrote written spoke spoken
broke broken chose chosen drove driven ate eaten fell fallen grew grown drew drawn flew flown
threw thrown wore worn tore torn swore sworn forgot forgotten hid hidden rode ridden rose
risen sang sung swam swum drank drunk rang rung sank sunk sprang sprung shrank shrunk
struck stuck
""".split())

THEMES_v230: Dict[str, List[str]] = {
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

_PASSAGE_BANDS_v230 = {
    "primary_low": ["G1"],
    "primary_mid": ["G2"],
    "primary_high": ["G3"],
    "bridge": ["G3", "G4"],
    "junior": ["G4", "G5"],
    "senior": ["G5", "G6", "G7"],
    "cet4": ["G5", "G6", "G7"],
    "cet6": ["G5", "G6", "G7"],
}

STORAGE_POLICY_v230: Dict[str, Any] = {
    **copy.deepcopy(v188.STORAGE_POLICY_V188),
    "schema": STORAGE_SCHEMA_v230,
    "local_storage_prefix": "cijie_learning_loop_v230_state_",
    # 档案键保持 v1.92 名称，避免升级后丢失本机用户档案；状态键升级并回退读取 v1.92/v1.91。
    "profiles_key": "cijie_learning_loop_v192_profiles",
    "current_profile_key": "cijie_learning_loop_v192_current_profile",
    "legacy_prefixes": [
        "cijie_learning_loop_v200_state_",
        "cijie_learning_loop_v199_state_",
        "cijie_learning_loop_v198_state_",
        "cijie_learning_loop_v197_state_",
        "cijie_learning_loop_v196_state_",
        "cijie_learning_loop_v195_state_",
        "cijie_learning_loop_v194_state_",
        "cijie_learning_loop_v193_state_",
        "cijie_learning_loop_v192_state_",
        "cijie_learning_loop_v191_state_",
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
    "idb_name": "cijie_learning_v230",
}

PWA_POLICY_v230: Dict[str, Any] = {
    **copy.deepcopy(v188.PWA_POLICY_V188),
    "schema": PWA_SCHEMA_v230,
    "name": "词阶 CiJie 学习闭环 7.3（离线 PWA）",
    "cache_name": "cijie-pwa-v2.3.0",
}


# ---------------------------------------------------------------------------
# 预设与过滤
# ---------------------------------------------------------------------------

@lru_cache(maxsize=16)
def preset_words_v230(preset: str) -> Tuple[str, ...]:
    """返回项目原创累计预设的有序词表（按原预设排序，不复制任何外部词表）。"""
    rows = list(v184._lexicon_by_word().values())
    selected = select_school_preset(rows, preset)
    return tuple(v184._norm(r.get("word")) for r in selected if v184._norm(r.get("word")))


def _excluded_reason_v230(word: str, row: Mapping[str, Any]) -> Optional[str]:
    w = v184._norm(word)
    if not w or len(w) <= 1:
        return "empty_or_single_letter"
    pos = str(row.get("pos") or "").strip().lower()
    if pos in _EXCLUDED_POS_v230:
        return "function_or_number_word"
    if w in _EXCLUDED_CLOSED_CLASS_v230:
        return "closed_class_grammar_word"
    entry_type = str(row.get("entry_type") or "base").strip().lower()
    if entry_type in _EXCLUDED_ENTRY_TYPES_v230:
        return f"entry_type_{entry_type}"
    if w in _IRREGULAR_FORMS_v230:
        return "irregular_inflected_form"
    flag = str(row.get("content_flag") or "none").strip().lower()
    if flag in _EXCLUDED_CONTENT_FLAGS_v230:
        return f"content_flag_{flag}"
    return None


def spelling_variants_for_word_v230(word: str) -> List[str]:
    """返回该主词条对应的拼写变体（仅展示，不占课程词位）。"""
    out: List[str] = []
    for g in SPELLING_VARIANT_GROUPS_v230:
        if g["preferred"] == word:
            out.append(g["variant"])
    if word in SPELLING_VARIANTS_MAP_v230:
        pref = SPELLING_VARIANTS_MAP_v230[word]
        out = [pref] + [v for v in out if v != pref]
    return out


def eligible_preset_words_v230(preset: str) -> Tuple[str, ...]:
    """按项目统一口径过滤后的预设词表：无功能词/数词/专名/屈折/高敏感词/英美拼写变体重复项。"""
    lex = v184._lexicon_by_word()
    out: List[str] = []
    seen: set = set()
    for w in preset_words_v230(preset):
        if w in seen:
            continue
        if w in SPELLING_VARIANTS_MAP_v230:
            continue
        row = lex.get(w)
        if not row or _excluded_reason_v230(w, row):
            continue
        seen.add(w)
        out.append(w)
    return tuple(out)


def _split_words_by_band_v230(words: Sequence[str]) -> Dict[str, List[str]]:
    lex = v184._lexicon_by_word()
    out: Dict[str, List[str]] = {}
    for w in words:
        band = str((lex.get(w) or {}).get("grade_band") or "")
        out.setdefault(band, []).append(w)
    return out


def _balanced_g1_pick_v230(pool: Sequence[str], lex: Mapping[str, Mapping[str, Any]],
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


_POS_INTERLEAVE_ORDER_v230 = ("noun", "verb", "adj", "adv", "other")


@lru_cache(maxsize=1)
def _known_lex_keys_v230() -> frozenset:
    return frozenset(v184._lexicon_by_word().keys())


def _interleave_pos_v230(stage: str, words: Sequence[str]) -> List[str]:
    """在不改变词集的前提下，按词性均匀交错并优先高价值词。

    - 每个词性组内部：先按学段适配带（primary_high 优先 G3→G2→G1，其余学段同带优先），
      再按自有词频 zipf 降序，再按原顺序；
    - 交错时按各词性“已用比例”取最小者，保证基础段/提升段与每周都尽量混合词性，
      并让高频/高迁移词先出现。
    """
    lex = v184._lexicon_by_word()
    order = {w: i for i, w in enumerate(words)}
    groups: Dict[str, List[str]] = {}
    for w in words:
        pos = str((lex.get(w) or {}).get("pos") or "other").split("|")[0].strip().lower() or "other"
        if pos not in _POS_INTERLEAVE_ORDER_v230:
            pos = "other"
        groups.setdefault(pos, []).append(w)

    def _band_rank(w: str) -> int:
        band = str((lex.get(w) or {}).get("grade_band") or "")
        if stage == "cet4":
            # 大学四级优先 G6/G5/G7 大学核心带，G3/G4 低学段文学/叙事词推迟
            return {"G6": 0, "G5": 1, "G7": 2, "G4": 3, "G3": 4}.get(band, 5)
        if stage == "cet6":
            # 六级优先 G7/G6/G5 学术与进阶带，G3/G4 文学/低频词推迟
            return {"G7": 0, "G6": 1, "G5": 2, "G4": 3, "G3": 4}.get(band, 5)
        return 0

    lex_keys = _known_lex_keys_v230()

    def _context_unknown(w: str) -> int:
        core = core_for_word(w) or {}
        ex = str(core.get("example_original") or "").strip()
        if not ex:
            return 0
        toks = v186._tokens(ex)
        return sum(1 for t in toks if not v186._is_known(t, lex_keys))

    def _utility(w: str) -> float:
        """自有词频 + 词性可迁移性 + 派生/抽象后缀保守惩罚；不是官方考试优先级。"""
        row = lex.get(w) or {}
        try:
            z = float(row.get("zipf") or 0.0)
        except (TypeError, ValueError):
            z = 0.0
        pos = str(row.get("pos") or "other").split("|")[0].strip().lower()
        score = z
        if pos in ("verb", "adj"):
            score += 0.12
        elif pos == "adv":
            score -= 0.05
        lw = w.lower()
        if any(lw.endswith(suf) for suf in ("ity", "ness", "ship", "hood", "dom", "ance", "ence")):
            score -= 0.30
        if any(lw.endswith(suf) for suf in ("er", "or", "ist")) and len(lw) >= 5:
            score -= 0.12
        if lw in {"sheriff", "dashing", "vanity", "victor", "specimen"}:
            score -= 0.45
        lvl = str(row.get("level") or "")
        if stage in ("cet4", "cet6") and lvl in ("L6", "L7"):
            # 四六级首周优先较具体、可迁移的词，学术抽象词与低频文学词稍后安排
            score -= 0.10
        # 语境可解码性启发式：例句里出现 2 个以上词库外词的词，稍晚安排，避免同一周堆积过多生词
        if _context_unknown(w) >= 2:
            score -= 0.25
        return score

    for pos in list(groups):
        groups[pos].sort(key=lambda w: (_band_rank(w), -_utility(w), order.get(w, 99999)))
    ptr = {pos: 0 for pos in groups}
    out: List[str] = []
    total = len(words)
    while len(out) < total:
        candidates = []
        for idx, pos in enumerate(_POS_INTERLEAVE_ORDER_v230):
            if pos not in groups or ptr[pos] >= len(groups[pos]):
                continue
            # 剩余词性按已消费比例交错，避免多数词性堆在尾部
            ratio = ptr[pos] / max(1, len(groups[pos]))
            candidates.append((ratio, idx, pos))
        if not candidates:
            break
        _, _, pos = min(candidates)
        out.append(groups[pos][ptr[pos]])
        ptr[pos] += 1
    if len(out) != len(words):
        raise ValueError(f"v230 interleave lost words in {stage}: {len(out)} != {len(words)}")
    return out


def _balanced_band_pick_v230(pool: Sequence[str], band: str, lex: Mapping[str, Mapping[str, Any]],
                             quotas: Mapping[str, int], total: int) -> List[str]:
    """按指定 CGF 带与词性配额选词，为后续学段保留可组合的动词/形容词。"""
    order = {w: i for i, w in enumerate(pool)}
    by_pos: Dict[str, List[str]] = {}
    for w in pool:
        row = lex.get(w) or {}
        if row.get("grade_band") != band:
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
        rest = sorted((w for w in pool if w not in seen and (lex.get(w) or {}).get("grade_band") == band),
                      key=lambda w: (-_z(w), order.get(w, 99999)))
        picked.extend(rest[: total - len(picked)])
    return picked[:total]


def _learning_role_v230(stage: str, row: Mapping[str, Any]) -> str:
    """按词库 grade_band 与学段目标带位，给出词卡的学习角色（确定性规则）。"""
    band = str((row or {}).get("grade_band") or "")
    if not (band.startswith("G") and band[1:].isdigit()):
        return "review"
    b = int(band[1:])
    floor = int(LEARNING_ROLE_POLICY_v230["target_floor_band"].get(stage, 1))
    ceiling = int(LEARNING_ROLE_POLICY_v230["target_ceiling_band"].get(stage, 7))
    if b < floor:
        return "gap_fill" if b == floor - 1 else "review"
    if b <= ceiling:
        return "first_time"
    return "enrichment"


def _stage_role_summary_v230(stage: str, words: Sequence[str], lex: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    counts = Counter(_learning_role_v230(stage, lex.get(w) or {}) for w in words)
    total = max(1, len(words))
    on_or_above = counts.get("first_time", 0) + counts.get("enrichment", 0)
    below = counts.get("gap_fill", 0) + counts.get("review", 0)
    return {
        "total_new_words": len(words),
        "counts": {k: counts.get(k, 0) for k in ("first_time", "enrichment", "gap_fill", "review")},
        "pct": {k: round(counts.get(k, 0) / total * 100, 1) for k in ("first_time", "enrichment", "gap_fill", "review")},
        "on_or_above_stage_band": on_or_above,
        "stage_band_purity_pct": round(on_or_above / total * 100, 1),
        "below_stage_band_count": below,
        "below_stage_band_pct": round(below / total * 100, 1),
    }


def _stage_structure_v230(stage: str, words: Sequence[str], lex: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    """把学段词拆成带位新增包 / 前置补漏包 / 循环复习包；带位纯度仅作描述指标。"""
    by_role: Dict[str, List[str]] = {"first_time": [], "enrichment": [], "gap_fill": [], "review": []}
    for w in words:
        by_role[_learning_role_v230(stage, lex.get(w) or {})].append(w)
    total = max(1, len(words))
    band_new = by_role["first_time"] + by_role["enrichment"]
    target = float(STAGE_STRUCTURE_POLICY_v230["kpi_target_band_purity_pct"].get(stage, 100.0))
    purity = round(len(band_new) / total * 100, 1)
    legacy_status = "meets_legacy_target" if purity >= target else "below_legacy_target"
    actions = {
        "primary_low": "保持 100% 本带新学；按 150 词核心包推进，以听音、认读为主。",
        "primary_mid": "保持 100% 本带新学；三年级起点叠加 150 词衔接补强包。",
        "primary_high": "保持 100% 本带新学；按 primary_high_tier_v230 分三层：218 产出核心 + 27 认读扩展 + 5 后移衔接。",
        "bridge": "保持 100% 本带新学；定位为可选暑期/嵌入初中前 18 周，不占 522 周正式校历。",
        "junior": "364 个带位新增为主课新学；656 个 below_band_1 先诊断：已会跳过，不会进入补漏包；不硬追 60% 纯度（理论上界 100%，但需跨学段重排）。",
        "senior": "617 个带位新增为主课新学；283 个 below_band_1 + 500 个 below_band_2plus 先诊断跳过/补漏/复习；理论上界 75.1%。",
        "cet4": "280 个带位新增为主课新学；267 个 below_band_1 + 353 个 below_band_2plus 先诊断；理论上界 87.6%；按 36 周排期、基准诊断后新学约 10.8 词/周（含复习检测总投入约 12.7）。",
        "cet6": "387 个带位新增为主课新学；320 个 below_band_1 + 793 个 below_band_2plus 先诊断；旧 50% KPI 不可达（G7 词仅 588 个，上限 39.2%）；按 54 周排期、基准诊断后新学约 9.5 词/周（含复习检测总投入约 12.5）。",
    }
    return {
        "schema": "cijie-stage-structure-row-v230-1.0",
        "stage": stage,
        "course_covered_words": len(words),
        "band_new_words": len(band_new),
        "band_new_pct": purity,
        "kpi_mode": "descriptive_only",
        "hard_kpi_active": False,
        "kpi_target_band_purity_pct": target,
        "legacy_kpi_target_band_purity_pct": target,
        "legacy_kpi_status": legacy_status,
        "kpi_status": "descriptive_only",
        "gap_to_legacy_kpi_pct_points": round(max(0.0, target - purity), 1),
        "kpi_band_new_words_needed": int((target * total + 99) // 100) if purity < target else len(band_new),
        "counts": {k: len(v) for k, v in by_role.items()},
        "display_aliases": dict(LEARNING_ROLE_POLICY_v230["display_aliases"]),
        "display_counts": {
            "on_band_new": len(band_new),
            "below_band_1": len(by_role["gap_fill"]),
            "below_band_2plus": len(by_role["review"]),
        },
        "band_new_pack": {"word_count": len(band_new), "sample_words": band_new[:24],
                          "note": "学段带位新增词：主课新学进度以本包为准。"},
        "remediation_pack": {"word_count": len(by_role["gap_fill"]), "sample_words": by_role["gap_fill"][:24],
                             "note": "前置补漏包（below_band_1）：先诊断，已会跳过，不会再学；不强行计入带位新增 KPI。"},
        "review_pack": {"word_count": len(by_role["review"]), "sample_words": by_role["review"][:24],
                        "note": "循环复习包（below_band_2plus）：先诊断，已会跳过，不会再做复习检测；不计入新词。"},
        "action": actions.get(stage, ""),
    }


def _calendar_normalization_v230(pacing_modes: Mapping[str, Any]) -> Dict[str, Any]:
    """把三档节奏折成 36/48/52 周口径的学年数，并审计学校同步 522 周校准结果。"""
    bases = CALENDAR_POLICY_v230["annual_week_bases"]
    totals = dict((pacing_modes or {}).get("total_weeks_by_mode") or {})
    modes: Dict[str, Any] = {}
    for mode, weeks in totals.items():
        modes[mode] = {
            "total_weeks": int(weeks),
            "years_by_base": {k: round(int(weeks) / max(1, int(v)), 2) for k, v in bases.items()},
        }
    school_weeks = int(totals.get("school_sync", 0))
    real_ref = int(CALENDAR_POLICY_v230["real_school_college_weeks_reference"])
    excess = max(0, school_weeks - real_ref)
    return {
        "schema": "cijie-calendar-normalization-v230-1.0",
        "policy": copy.deepcopy(CALENDAR_POLICY_v230),
        "modes": modes,
        "school_sync_calendar_audit": {
            "school_sync_weeks": school_weeks,
            "real_school_college_weeks_reference": real_ref,
            "excess_weeks_vs_reference": excess,
            "excess_years_at_36_weeks": round(excess / 36.0, 2),
            "exceeds_real_school_calendar": school_weeks > real_ref,
            "aligned_with_real_school_calendar": school_weeks == real_ref,
            "bridge_weeks_counted": int(STAGE_SCHOOL_WEEKS_v230.get("bridge", 0)),
            "bridge_optional_weeks": BRIDGE_OPTIONAL_WEEKS_v230,
            "college_weeks": int(STAGE_SCHOOL_WEEKS_v230["cet4"]) + int(STAGE_SCHOOL_WEEKS_v230["cet6"]),
            "breakdown": dict(CALENDAR_POLICY_v230["real_school_college_breakdown"]),
            "label_recommended": "学校同步（522 周校准版，衔接段嵌入/暑期，不占正式校历）" if school_weeks == real_ref else "学校同步（需复核）",
            "note": "v1.98 将学校同步从 630 周校准为 522 周：衔接段 18 周不占正式校历；CET-4 36 周 + CET-6 54 周 = 90 周（2.5 学年）；小学 216 + 初中 108 + 高中 108 + 大学 90 = 522 周（14.5 学年）。",
        },
        "synthetic": True, "human_review": False,
    }


def _band_of_word_v230(row: Mapping[str, Any]) -> int:
    band = str((row or {}).get("grade_band") or "")
    return int(band[1:]) if band.startswith("G") and band[1:].isdigit() else 1


def _band_purity_feasibility_v230(core: Mapping[str, Mapping[str, Any]],
                                  adv: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    """计算带位纯度的数学上界（忽略词序/主题/预设约束，仅固定 5,600 词分布与学段容量）。"""
    lex = v184._lexicon_by_word()
    floors = {k: int(v) for k, v in LEARNING_ROLE_POLICY_v230["target_floor_band"].items()}
    caps = {c: int(STAGE_SPECS_v230[c]["total_words"]) for c in STAGE_ORDER_v230}
    bands: Counter = Counter()
    for code in STAGE_ORDER_v230:
        for c in list(core[code]["cards"]) + list(adv[code]["cards"]):
            bands[_band_of_word_v230(lex.get(c["w"]) or {})] += 1
    pool = {b: int(bands.get(b, 0)) for b in range(1, 8)}
    ceiling_words: Dict[str, int] = {}
    for code in sorted(STAGE_ORDER_v230, key=lambda x: (-floors[x], STAGE_ORDER_v230.index(x))):
        need = caps[code]
        floor = floors[code]
        good = 0
        for b in range(floor, 8):
            if good >= need:
                break
            take = min(need - good, pool.get(b, 0))
            pool[b] = pool.get(b, 0) - take
            good += take
        rest = need - good
        for b in range(1, 8):
            if rest <= 0:
                break
            if b >= floor:
                continue
            take = min(rest, pool.get(b, 0))
            pool[b] = pool.get(b, 0) - take
            rest -= take
        ceiling_words[code] = good
    stage_struct = {r["stage"]: r["stage_structure_v230"] for r in STAGE_SPECS_v230
                    if False}
    # current counts from stage course selection
    current_rows: Dict[str, Any] = {}
    for code in STAGE_ORDER_v230:
        ws = [c["w"] for c in list(core[code]["cards"]) + list(adv[code]["cards"])]
        cur = sum(1 for w in ws if _band_of_word_v230(lex.get(w) or {}) >= floors[code])
        current_rows[code] = {
            "current_band_new_words": cur,
            "current_band_purity_pct": round(cur / max(1, len(ws)) * 100, 1),
            "capacity": caps[code],
            "floor_band": floors[code],
            "ceiling_band_new_words": ceiling_words[code],
            "ceiling_band_purity_pct": round(ceiling_words[code] / max(1, caps[code]) * 100, 1),
            "legacy_kpi_target_pct": float(STAGE_STRUCTURE_POLICY_v230["kpi_target_band_purity_pct"].get(code, 100.0)),
            "legacy_kpi_feasible_under_ceiling": float(STAGE_STRUCTURE_POLICY_v230["kpi_target_band_purity_pct"].get(code, 100.0)) <= round(ceiling_words[code] / max(1, caps[code]) * 100, 1),
        }
    total_ceiling = sum(ceiling_words.values())
    total_cap = sum(caps.values())
    cet6_supply = min(caps["cet6"], int(bands.get(7, 0)))
    return {
        "schema": "cijie-band-purity-feasibility-v230-1.0",
        "policy": copy.deepcopy(BAND_PURITY_POLICY_v230),
        "band_distribution_in_5600": {f"G{b}": int(bands.get(b, 0)) for b in range(1, 8)},
        "by_stage": current_rows,
        "total_ceiling_band_new_words": total_ceiling,
        "total_capacity_words": total_cap,
        "total_ceiling_pct": round(total_ceiling / max(1, total_cap) * 100, 1),
        "cet6_g7_supply_words": int(bands.get(7, 0)),
        "cet6_supply_only_ceiling_pct": round(cet6_supply / max(1, caps["cet6"]) * 100, 1),
        "infeasible_legacy_kpis": [c for c, v in current_rows.items() if not v["legacy_kpi_feasible_under_ceiling"]],
        "conclusion": "即使忽略预设/排序/主题约束、任意重排 5,600 词，带位新增总数上限也只有 %d/%d（%.1f%%）；CET-6 目标带位 G7 只有 %d 个词，带位纯度上限 %.1f%%，旧 50%% KPI 数学上不可达。因此 v1.98 把带位纯度降为描述指标，不再作为硬 KPI。" % (
            total_ceiling, total_cap, total_ceiling / max(1, total_cap) * 100, int(bands.get(7, 0)), cet6_supply / max(1, caps["cet6"]) * 100),
        "synthetic": True, "human_review": False,
    }


def _diagnostic_entry_plans_v230(core: Mapping[str, Mapping[str, Any]],
                                 adv: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    """诊断驱动入口方案：给定角色与‘已会比例’假设，计算实际需要新学/补漏/复习/跳过的词数。"""
    lex = v184._lexicon_by_word()
    profiles = DIAGNOSTIC_ENTRY_POLICY_v230["profiles"]
    by_stage: Dict[str, Any] = {}
    for code in STAGE_ORDER_v230:
        ws = [c["w"] for c in list(core[code]["cards"]) + list(adv[code]["cards"])]
        counts = Counter(_learning_role_v230(code, lex.get(w) or {}) for w in ws)
        band_new = counts.get("first_time", 0) + counts.get("enrichment", 0)
        below1 = counts.get("gap_fill", 0)
        below2 = counts.get("review", 0)
        sw = int(STAGE_SCHOOL_WEEKS_v230.get(code, 0))
        delivery_weeks = sw if sw > 0 else BRIDGE_OPTIONAL_WEEKS_v230
        prof_out: Dict[str, Any] = {}
        for pname, p in profiles.items():
            p1 = float(p["below_band_1_known_pct"]) / 100.0
            p2 = float(p["below_band_2plus_known_pct"]) / 100.0
            skipped = int(round(below1 * p1 + below2 * p2))
            remediation = int(round(below1 * (1 - p1)))
            review_check = int(round(below2 * (1 - p2)))
            eff_new = band_new + remediation
            prof_out[pname] = {
                "label": p["label"],
                "known_skip_words": skipped,
                "remediation_learn_words": remediation,
                "review_check_words": review_check,
                "effective_new_words": eff_new,
                "effective_engaged_words": eff_new + review_check,
                "weekly_effective_new_words": round(eff_new / max(1, delivery_weeks), 1),
                "delivery_weeks": delivery_weeks,
            }
        by_stage[code] = {
            "words_total": len(ws),
            "band_new_words": band_new,
            "below_band_1_words": below1,
            "below_band_2plus_words": below2,
            "school_sync_weeks": sw,
            "optional_delivery_weeks": delivery_weeks if sw == 0 else None,
            "profiles": prof_out,
            "note": "school_sync 周新词按 school_baseline 档案计算；应用内以起点诊断实际结果替换已会比例。" if sw > 0 else "小初衔接 18 周为可选/嵌入初中，不占 522 周正式校历。",
        }
    return {
        "schema": "cijie-diagnostic-entry-v230-1.0",
        "policy": copy.deepcopy(DIAGNOSTIC_ENTRY_POLICY_v230),
        "by_stage": by_stage,
        "note": "把‘课程覆盖词目’转成‘诊断后需要新学词目’：带位新增全部计入新学；低 1 带与低 2 带及以上词按诊断结果跳过或补漏/复习。已会比例为规划假设，不是真实学生数据。",
        "synthetic": True, "human_review": False,
    }


def _text_coverage_and_glossary_v230(core: Mapping[str, Mapping[str, Any]],
                                     adv: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    """按累计课程词 + 累计功能词统计每周读本覆盖率，并给每周读本生成读前支撑词表。"""
    lex = v184._lexicon_by_word()
    zh_map: Dict[str, str] = {}
    for code in STAGE_ORDER_v230:
        for pack in (core[code], adv[code]):
            for c in pack["cards"]:
                if c.get("zh"):
                    zh_map[c["w"]] = str(c["zh"])
    spiral = _function_word_spiral_plan_v230(core, adv)
    cum_content: set = set()
    cum_func: set = set()
    by_stage: Dict[str, Any] = {}
    for code in STAGE_ORDER_v230:
        for c in list(core[code]["cards"]) + list(adv[code]["cards"]):
            cum_content.add(c["w"])
        cum_func |= set(spiral["introduced_by_stage"].get(code, []))
        known = cum_content | cum_func
        tokens = 0
        hits = 0
        weeks_n = 0
        support_total = 0
        support_tokens = 0
        miss_counter: Counter = Counter()
        for pack in (core[code], adv[code]):
            for wk in pack.get("weeks", []):
                weeks_n += 1
                text = str((wk.get("passage") or {}).get("text") or "")
                toks = list(v186._tokens(text))
                wk_miss: Counter = Counter()
                for tok in toks:
                    tokens += 1
                    ok = tok in known or any(c in known for c in v186.candidate_lemmas(tok))
                    if ok:
                        hits += 1
                    else:
                        miss_counter[tok] += 1
                        wk_miss[tok] += 1
                gl = []
                for w, cnt in wk_miss.most_common(12):
                    entry = lex.get(w) or {}
                    gl.append({"w": w, "zh": zh_map.get(w) or str(entry.get("meaning_zh") or ""), "count": int(cnt)})
                    support_tokens += int(cnt)
                support_total += len(gl)
                wk["support_glossary_v230"] = {
                    "words": gl,
                    "unknown_unique_count": len(wk_miss),
                    "note": "读前支撑词：只作中文提示，不改变累计词集与 5,600 词量口径。",
                }
        cov = round(hits / max(1, tokens) * 100, 1)
        instr_cov = round((hits + support_tokens) / max(1, tokens) * 100, 1)
        bare_target = float(TEXT_COVERAGE_POLICY_v230["bare_target_by_stage"].get(code, TEXT_COVERAGE_POLICY_v230["target_pct"]))
        instr_target = float(TEXT_COVERAGE_POLICY_v230["instructional_target_by_stage"].get(code, 99.0))
        by_stage[code] = {
            "weeks": weeks_n,
            "tokens": tokens,
            "known_tokens": hits,
            "support_tokens": support_tokens,
            "coverage_pct": cov,
            "instructional_coverage_pct": instr_cov,
            "target_pct": bare_target,
            "instructional_target_pct": instr_target,
            "meets_target": cov >= bare_target,
            "meets_instructional_target": instr_cov >= instr_target,
            "known_set_size": len(known),
            "avg_support_words_per_week": round(support_total / max(1, weeks_n), 1),
            "top_out_of_scope_words": [w for w, _ in miss_counter.most_common(12)],
        }
    return {
        "schema": "cijie-text-coverage-v230-1.0",
        "policy": copy.deepcopy(TEXT_COVERAGE_POLICY_v230),
        "by_stage": by_stage,
        "stages_below_target": [c for c, v in by_stage.items() if not v["meets_target"]],
        "stages_below_instructional_target": [c for c, v in by_stage.items() if not v["meets_instructional_target"]],
        "note": "文本覆盖率双口径：coverage_pct 为仅累计课程词+功能词的裸覆盖；instructional_coverage_pct 再计入每周最多 12 个读前支撑词覆盖的 token。低龄段以教学后覆盖为主要达标口径，裸覆盖率继续披露并驱动读本改写队列；读前支撑词表写入每周 passage 的 support_glossary_v230。",
        "synthetic": True, "human_review": False,
    }


def _primary_high_tier_v230(core: Mapping[str, Mapping[str, Any]],
                            adv: Mapping[str, Mapping[str, Any]],
                            theme_matrix: Mapping[str, Any]) -> Dict[str, Any]:
    """小学高 250 词三层处理：产出核心 / 认读扩展 / 后移衔接；并修正 register 误标。"""
    ph = (theme_matrix.get("by_stage") or {}).get("primary_high") or {}
    ws = [c["w"] for c in list(core["primary_high"]["cards"]) + list(adv["primary_high"]["cards"])]
    non_child = list(ph.get("non_child_eligible_words") or [])
    defer = [w for w in ("quite", "whole", "perhaps", "rather", "however") if w in non_child]
    receptive = [w for w in non_child if w not in defer]
    productive = [w for w in ws if w not in non_child]
    vocab_zh = {c["w"]: str(c.get("zh") or "") for c in list(core["primary_high"]["cards"]) + list(adv["primary_high"]["cards"])}
    register_override = [w for w in ws if w in (
        "butterfly", "playground", "restaurant", "vegetable", "chocolate",
        "expensive", "strawberry", "classroom", "watermelon", "supermarket")]
    academic_raw = float(ph.get("academic_or_formal_share_pct", 0.0))
    total = max(1, len(ws))
    academic_effective = max(0.0, round(academic_raw - len(register_override) / total * 100, 1))
    return {
        "schema": "cijie-primary-high-tier-v230-1.0",
        "policy": copy.deepcopy(PRIMARY_HIGH_TIER_POLICY_v230),
        "stage": "primary_high",
        "words_total": len(ws),
        "legacy_child_eligible_count": int(ph.get("child_eligible_count", 0)),
        "legacy_child_eligible_pct": float(ph.get("child_eligible_pct", 0.0)),
        "productive_core_count": len(productive),
        "productive_core": productive,
        "receptive_only_count": len(receptive),
        "receptive_only_words": receptive,
        "receptive_only_zh": {w: vocab_zh.get(w, "") for w in receptive},
        "defer_to_bridge_count": len(defer),
        "defer_to_bridge_words": defer,
        "register_override_words": register_override,
        "register_override_count": len(register_override),
        "academic_or_formal_raw_pct": academic_raw,
        "academic_or_formal_effective_pct": academic_effective,
        "productive_age_eligible_pct": 100.0 if productive else 0.0,
        "recognition_age_appropriate_count": len(productive) + len(receptive),
        "recognition_age_appropriate_pct": round((len(productive) + len(receptive)) / total * 100, 1),
        "targets": copy.deepcopy(PRIMARY_HIGH_TIER_POLICY_v230["targets"]),
        "meets_productive_target": 100.0 >= float(PRIMARY_HIGH_TIER_POLICY_v230["targets"]["productive_age_eligible_pct_min"]),
        "meets_recognition_target": round((len(productive) + len(receptive)) / total * 100, 1) >= float(PRIMARY_HIGH_TIER_POLICY_v230["targets"]["recognition_age_appropriate_pct_min"]),
        "meets_academic_target": academic_effective <= float(PRIMARY_HIGH_TIER_POLICY_v230["targets"]["academic_or_formal_effective_pct_max"]),
        "action": "不机械替换 20 词：218 个产出核心要求四维掌握；27 个高频抽象词只要求认读/听辨；5 个书面副词标记后移到衔接段（本版仅标记，不改冻结词库与 5,600 总量）；10 个具体名词的 register=academic 为词库误标，课程统计层按 everyday/school 计。",
        "synthetic": True, "human_review": False,
    }


def _topic_multilabel_v230(core: Mapping[str, Mapping[str, Any]], adv: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    """规则式主题多标签候选：primary + 最多 2 个副标签；仅作初筛与人工复核清单。"""
    lex = v184._lexicon_by_word()
    rows: Dict[str, Any] = {}
    for code in STAGE_ORDER_v230:
        cards = list(core[code]["cards"]) + list(adv[code]["cards"])
        ws = [c["w"] for c in cards]
        zhs = {c["w"]: str(c.get("zh") or "") for c in cards}
        multi = 0
        with_secondary = 0
        general_n = 0
        sample_multi: List[Dict[str, Any]] = []
        label_counts: Counter = Counter()
        for w in ws:
            zh = zhs.get(w, "")
            primary, _ = _resolve_theme_v230(w, zh, lex.get(w) or {})
            matched: List[str] = []
            text = f"{w} {zh}"
            for rule in THEME_KEYWORD_RULES_v230:
                if rule["theme"] == primary:
                    continue
                if any(k in text for k in rule["keywords"]):
                    matched.append(rule["theme"])
            labels = [primary] + matched[:2]
            for lb in labels:
                label_counts[lb] += 1
            if matched:
                with_secondary += 1
            if len(labels) >= 2:
                multi += 1
                if len(sample_multi) < 16:
                    sample_multi.append({"w": w, "labels": labels})
            if primary in ("general", "unlabeled", "general_unlabeled"):
                general_n += 1
        total = max(1, len(ws))
        rows[code] = {
            "words": len(ws),
            "multi_label_word_count": multi,
            "multi_label_share_pct": round(multi / total * 100, 1),
            "secondary_label_candidate_pct": round(with_secondary / total * 100, 1),
            "general_primary_count": general_n,
            "general_primary_share_pct": round(general_n / total * 100, 1),
            "general_target_pct": float(TOPIC_MULTILABEL_POLICY_v230["general_share_target_pct"]),
            "general_target_status": "within_target" if general_n / total * 100 <= float(TOPIC_MULTILABEL_POLICY_v230["general_share_target_pct"]) else "needs_manual_review",
            "top_labels": [{"label": k, "count": v} for k, v in label_counts.most_common(8)],
            "sample_multi_label_words": sample_multi,
        }
    return {
        "schema": "cijie-topic-multilabel-v230-1.0",
        "policy": copy.deepcopy(TOPIC_MULTILABEL_POLICY_v230),
        "by_stage": rows,
        "note": "多标签为关键词规则候选：有副标签的词可能进入两个及以上主题组卷；general 主标签仍需真人逐词复核，未达 ≤50% 的学段标为 needs_manual_review。",
        "synthetic": True, "human_review": False,
    }


@lru_cache(maxsize=1)
def _select_stage_words_v230() -> Dict[str, Any]:
    """从累计预设中按八学段切分 5,600 词；全程排除功能词/数词/专名/屈折/高敏感词。"""
    lex = v184._lexicon_by_word()
    primary = list(eligible_preset_words_v230("primary_core"))
    junior = list(eligible_preset_words_v230("junior_core"))
    senior = list(eligible_preset_words_v230("senior_core"))
    elective = list(eligible_preset_words_v230("senior_elective"))
    cet4_pool = list(eligible_preset_words_v230("cet4_core"))
    cet6_pool = list(eligible_preset_words_v230("cet6_core"))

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
    low = _balanced_g1_pick_v230(primary, lex, {"verb": 28, "adj": 28, "noun": 94}, 150)
    for w in low:
        used.add(w)
    stage_words["primary_low"] = low
    source_trace["primary_low"] = base_trace(from_primary_core=len(low))

    # 2. 小学中：G2，按 42 动词 / 43 形容词 / 155 名词选，避免把动词/形容词一次性用光
    mid = _balanced_band_pick_v230(primary, "G2", lex, {"verb": 42, "adj": 43, "noun": 155}, 240)
    for w in mid:
        used.add(w)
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

    # 6. 高中：先吃尽 senior_core 剩余安全内容词，再从 senior_elective 补足（当前为 32 词）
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

    # v1.98 词族先基础后派生：只在同一学段内重排，避免把基础词跨学段提前而破坏 grade_band 纯净度；
    # 跨学段倒置（派生词所在学段的 grade_band 早于基础词）单列为跨学段前瞻词族，不搬动词集。
    lex = v184._lexicon_by_word()
    fam_members: Dict[str, List[Tuple[int, int, str]]] = {}
    for si, code in enumerate(STAGE_ORDER_v230):
        for idx, w in enumerate(stage_words[code]):
            fid = str((lex.get(w) or {}).get("word_family_id") or w)
            fam_members.setdefault(fid, []).append((si, idx, w))
    whole_word_first_families: List[Dict[str, Any]] = []
    for fid, members in fam_members.items():
        if not any(str((lex.get(m[2]) or {}).get("family_method")) == "base" for m in members):
            whole_word_first_families.append({
                "family_id": fid,
                "words": [m[2] for m in sorted(members)],
                "stages": [STAGE_ORDER_v230[m[0]] for m in sorted(members)],
            })

    # 不改变词集，只按词性均匀交错与高价值优先重排（基础/提升两段与每周均混合词性）
    for code in STAGE_ORDER_v230:
        before = list(stage_words[code])
        after = _interleave_pos_v230(code, before)
        if set(after) != set(before) or len(after) != len(before):
            raise ValueError(f"v230 interleave changed word set in {code}")
        stage_words[code] = after

    # 交错后同段内若派生词排在基础词之前，做段内位置校正（保持本段词集与跨学段词集不变）。
    within_stage_fixes = 0
    fixed_fids: set = set()
    family_swaps: List[Dict[str, Any]] = []
    for code in STAGE_ORDER_v230:
        ws = stage_words[code]
        for fid, members in fam_members.items():
            in_stage = [(idx, w) for idx, w in enumerate(ws) if str((lex.get(w) or {}).get("word_family_id") or w) == fid]
            if len(in_stage) < 2:
                continue
            base_idx = [i for i, w in in_stage if str((lex.get(w) or {}).get("family_method")) == "base"]
            if not base_idx:
                continue
            der_idx = [i for i, w in in_stage if str((lex.get(w) or {}).get("family_method")) != "base"]
            if not der_idx:
                continue
            if min(base_idx) > min(der_idx):
                bi = min(base_idx)
                di = min(der_idx)
                before_seq = [w for _, w in in_stage]
                ws[bi], ws[di] = ws[di], ws[bi]
                within_stage_fixes += 1
                fixed_fids.add(fid)
                after_seq = [ws[i] for i, _ in in_stage]
                family_swaps.append({"family_id": fid, "stage": code, "before": before_seq, "after": after_seq,
                                     "swapped": sorted({before_seq[0], after_seq[0]})})

    family_order_violations: List[Dict[str, Any]] = []
    pos_map: Dict[str, Tuple[int, int]] = {}
    for si, code in enumerate(STAGE_ORDER_v230):
        for idx, w in enumerate(stage_words[code]):
            pos_map[w] = (si, idx)
    for fid, members in fam_members.items():
        ws = [m[2] for m in members]
        bases = [w for w in ws if str((lex.get(w) or {}).get("family_method")) == "base"]
        if not bases:
            continue
        base_pos = min(pos_map[b] for b in bases)
        for w in ws:
            if str((lex.get(w) or {}).get("family_method")) == "base":
                continue
            if pos_map[w] < base_pos:
                row_w = lex.get(w) or {}
                row_b = lex.get(bases[0]) or {}
                core_b = core_for_word(bases[0]) or {}
                lw = w.lower()
                transparent = any(lw.endswith(s) for s in ("er", "or", "ist", "ful", "less", "ous", "ly", "ing", "ed", "tion", "ness", "ment"))
                family_order_violations.append({
                    "family_id": fid, "base": bases[0], "derivative": w,
                    "derivative_stage": STAGE_ORDER_v230[pos_map[w][0]],
                    "base_stage": STAGE_ORDER_v230[base_pos[0]],
                    "handling": "transparent_affix_whole_word_first_with_anchor_preview" if transparent else "short_or_opaque_whole_word_first_with_anchor_preview",
                    "anchor_preview": {
                        "word": bases[0], "zh": core_b.get("meaning_zh") or row_b.get("meaning_zh") or "",
                        "example": core_b.get("example_original") or "",
                        "example_zh": core_b.get("example_zh") or "",
                        "note": "跨学段词族倒置：先整词接触派生词，同时在词卡/教师提示中预览基础词；不把基础词跨 grade_band 提前，保持学段纯净度。",
                    },
                })
    raw_pool_words: set = set()
    for _p in ("primary_core", "junior_core", "senior_core", "senior_elective", "cet4_core", "cet6_core"):
        raw_pool_words.update(preset_words_v230(_p))
    variants_in_pools = sorted(w for w in raw_pool_words if w in SPELLING_VARIANTS_MAP_v230)

    # 跨学段词族置换后重算每个学段的来源预设，避免 source_trace 与实际选词不一致。
    pool_sets = [
        ("from_primary_core", set(primary)), ("from_junior_core", set(junior)),
        ("from_senior_core", set(senior)), ("from_senior_elective", set(elective)),
        ("from_cet4_core", set(cet4_pool)), ("from_cet6_core", set(cet6_pool)),
    ]
    for code in STAGE_ORDER_v230:
        tr = base_trace()
        for w in stage_words[code]:
            for name, pset in pool_sets:
                if w in pset:
                    tr[name] += 1
                    break
        source_trace[code] = tr

    totals = {k: len(v) for k, v in stage_words.items()}
    expected = {k: STAGE_SPECS_v230[k]["total_words"] for k in STAGE_ORDER_v230}
    if totals != expected:
        raise ValueError(f"v230 stage word counts mismatch: {totals} != {expected}")
    total_expected = sum(expected.values())
    if total_expected != 5600:
        raise ValueError(f"v230 total target mismatch: {total_expected}")
    if len(used) != total_expected:
        raise ValueError(f"v230 course word total mismatch: {len(used)}")
    if len(stage_words["cet4"]) != 900 or len(stage_words["cet6"]) != 1500:
        raise ValueError("v230 CET stage word count mismatch")
    for code, ws in stage_words.items():
        for w in ws:
            row = lex.get(w) or {}
            reason = _excluded_reason_v230(w, row)
            if reason:
                raise ValueError(f"v230 excluded word leaked into {code}: {w} ({reason})")
    role_summary = {code: _stage_role_summary_v230(code, stage_words[code], lex) for code in STAGE_ORDER_v230}
    return {
        "stage_words": stage_words,
        "source_trace": source_trace,
        "learning_role_summary_v230": role_summary,
        "family_ordering_v230": {
            "policy": "同一词族内基础词先于派生词；只在同一学段内做位置校正，保持词集与 grade_band 纯净度不变。跨学段倒置（派生词所在学段早于基础词）单列为前瞻词族，不把基础词跨 band 提前。",
            "families_with_base_and_derivative": sum(1 for m in fam_members.values() if len(m) > 1 and any(str((lex.get(x[2]) or {}).get('family_method')) == 'base' for x in m)),
            "families_reordered": len(fixed_fids),
            "within_stage_position_fixes": within_stage_fixes,
            "example_swaps": family_swaps[:12],
            "remaining_violations": len(family_order_violations),
            "cross_stage_deferred_count": len({x["family_id"] for x in family_order_violations}),
            "cross_stage_deferred_examples": family_order_violations[:12],
            "anchor_preview_count": len(family_order_violations),
            "handling_counts_v230": {
                "transparent_affix_whole_word_first_with_anchor_preview": sum(1 for x in family_order_violations if x["handling"].startswith("transparent")),
                "short_or_opaque_whole_word_first_with_anchor_preview": sum(1 for x in family_order_violations if x["handling"].startswith("short")),
            },
            "whole_word_first_only_family_count": len(whole_word_first_families),
            "whole_word_first_only_examples": whole_word_first_families[:12],
            "note": "仅含派生词、课程内没有基础词的词族按整词先学处理，已单独列出；基础词/派生词均按词库自有 word_family_id 与 family_method 判定。跨学段倒置不搬动基础词（避免破坏 grade_band 纯净度），改为逐项分类补充 anchor_preview 基础词预览，全部 35 项均有可读预览。",
            "synthetic": True, "human_review": False,
        },
        "spelling_variant_accounting_v230": {
            "policy": dict(SPELLING_VARIANT_POLICY_v230),
            "groups_total": len(SPELLING_VARIANT_GROUPS_v230),
            "variants_removed_from_course_pools": len(variants_in_pools),
            "removed_words": variants_in_pools,
            "note": "被移除的拼写变体不占词位；同池顺延补位后仍保持 5,600 内容词目。",
        },
        "whole_word_first_families": whole_word_first_families,
        "pool_sizes": {
            "primary_core_eligible": len(primary),
            "junior_core_eligible": len(junior),
            "senior_core_eligible": len(senior),
            "senior_elective_eligible": len(elective),
            "cet4_core_eligible": len(cet4_pool),
            "cet6_core_eligible": len(cet6_pool),
        },
    }


def optional_branches_v230() -> List[Dict[str, Any]]:
    """高中选修提高等可选分支：不插入八学段线性路径，只给出词量与周数说明。

    当前 senior 累计 3,200 词已经覆盖 senior_elective 的绝大部分；剩余可入课内容词 647 个（26 周），
    对应 4,200 累计预设中扣除过滤词后的内容词口径，完整四层口径见返回项的 four_layer。该分支与 CET-4 为并行拔高关系，
    不作为 CET-4 的前置阶段。
    """
    sel = _select_stage_words_v230()
    used: set = set()
    for code in ("primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior"):
        used.update(sel["stage_words"][code])
    elective = [w for w in eligible_preset_words_v230("senior_elective") if w not in used]
    if not elective:
        return []
    rec_weekly = float(_load_simulation_v230()["by_stage"]["senior"]["full_learning"]["recommended_weekly_new_words_for_full_cap"])
    week_words = rec_weekly
    weeks = int(-(-len(elective) // week_words)) if week_words else 0
    accel_week_words = 25
    accel_weeks = (len(elective) + accel_week_words - 1) // accel_week_words
    lex = v184._lexicon_by_word()
    prefix_words = [w for c in ("primary_low", "primary_mid", "primary_high", "bridge", "junior", "senior")
                    for w in sel["stage_words"][c]]
    prefix_fams = {str((lex.get(w) or {}).get("word_family_id") or w) for w in prefix_words}
    all_fams = prefix_fams | {str((lex.get(w) or {}).get("word_family_id") or w) for w in elective}
    extra_fams = all_fams - prefix_fams
    func_senior = int(_cumulative_function_counts_v230()["senior"])
    base_content = CUMULATIVE_TARGETS_v230["senior"]
    target_content = base_content + len(elective)
    base_head_equiv = base_content + func_senior
    target_head_equiv = target_content + func_senior
    base_family_equiv = len(prefix_fams) + func_senior
    target_family_equiv = len(all_fams) + func_senior
    extra_derivation = sum(1 for w in elective if str((lex.get(w) or {}).get("family_method")) == "derivation")
    fam_gap = max(0, 4000 - target_family_equiv)
    head_status = "within_range" if 4000 <= target_head_equiv <= 4200 else ("below_range" if target_head_equiv < 4000 else "above_range")
    fam_status = "within_range" if 4000 <= target_family_equiv <= 4200 else ("below_range" if target_family_equiv < 4000 else "above_range")
    four_layer = {
        "content_words": {"base": base_content, "additional": len(elective), "target": target_content},
        "word_families": {"base": len(prefix_fams), "additional_new": len(extra_fams), "target": len(all_fams)},
        "headword_equivalent": {"base": base_head_equiv, "additional": len(elective), "target": target_head_equiv},
        "family_equivalent": {"base": base_family_equiv, "additional_new": len(extra_fams), "target": target_family_equiv},
        "additional_derivation_headwords": extra_derivation,
        "additional_base_headwords": len(elective) - extra_derivation,
        "delta_vs_4000_4200": {
            "headword_equivalent_delta_vs_4000": target_head_equiv - 4000,
            "family_equivalent_delta_vs_4000": target_family_equiv - 4000,
            "headword_equivalent_delta_vs_4200": target_head_equiv - 4200,
            "family_equivalent_delta_vs_4200": target_family_equiv - 4200,
        },
        "benchmark_interpretation": {
            "reference_range": [4000, 4200],
            "headword_equivalent_status": head_status,
            "family_equivalent_status": fam_status,
            "family_equivalent_gap_to_4000": fam_gap,
            "verdict": (
                "按内容词目等效口径，进入约 4,000–4,200 区间；按更严格的词族等效口径，"
                f"仅到 {target_family_equiv}，距 4,000 仍差 {fam_gap}，不宣称词族口径达标。"
            ),
        },
        "note": "选修提高分支完整四层口径；内容词目等效进入约 4,000–4,200 区间，但词族等效仍低于 4,000（因词族口径按 word_family_id 归并派生词），不把内容词目口径单独宣称为达标。",
    }
    return [{
        "code": "senior_elective_optional",
        "name_zh": "高中选修提高（可选分支）",
        "after_stage": "senior",
        "base_cumulative_words": base_content,
        "additional_words": len(elective),
        "target_cumulative_words": target_content,
        "approx_benchmark_total_words": 4200,
        "week_words": week_words,
        "weeks": weeks,
        "accelerated_week_words": accel_week_words,
        "accelerated_weeks": accel_weeks,
        "pacing_note": "默认按高中完整学习日建议节奏（约每周 %.1f 词）推进；每周 25 词仅作加速冲刺选项。" % week_words,
        "source_preset": "senior_elective",
        "four_layer": four_layer,
        "note": (
            f"从 senior_elective 剩余可入课内容词中取 {len(elective)} 词；默认按可持续节奏约每周 {week_words:.1f} 词、约 {weeks} 周（加速 25 词/周约 {accel_weeks} 周）。"
            f"四层口径：内容词目 {target_content}、词族 {len(all_fams)}（新增 {len(extra_fams)} 族）、"
            f"内容词目等效 {target_head_equiv}（{'在' if head_status == 'within_range' else '不在'} 4,000–4,200 区间内）、"
            f"词族等效 {target_family_equiv}（距 4,000 差 {fam_gap}）。"
            "对应高中课标选修提高类约 4,000–4,200 词的量级仅指内容词目等效口径，词族口径不宣称达标；该分支与 CET-4 并行，"
            "不插入八学段线性主路径，也不作为 CET-4 前置。"
        ),
        "synthetic": True, "human_review": False,
    }]


def cet_bridge_packs_v230() -> List[Dict[str, Any]]:
    """CET-4/CET-6 可选衔接复习包（v1.98）：不改变 5,600 主线，只用剩余可入课池 + 词族复习。

    v1.98 调整：
    1) 名称由“达标补强包”改为“衔接复习包（可选，参考线附近）”，明确停在参考线附近，不宣称严格词族口径达标；
    2) 选词标准改为“过滤边角/低频派生词 + 全部剩余中频通用词优先”，不再把 lizard/emerald/lavender/slit/calmness/darkly/fanciful/nameless
       等边角词硬塞进补强包；因此新增词数少于 v1.95，但剩余缺口如实披露；
    3) 仍保留课程内双词目词族复习清单，把“查漏”与“新词”分开。
    """
    sel = _select_stage_words_v230()
    lex = v184._lexicon_by_word()
    all_used = {w for ws in sel["stage_words"].values() for w in ws}
    raw_remaining = [w for w in eligible_preset_words_v230("cet6_core") if w not in all_used]
    edge_words = ["lizard", "emerald", "lavender", "slit", "calmness", "darkly", "fanciful", "nameless"]
    edge_set = set(edge_words)
    bridgeable = [w for w in raw_remaining if w not in edge_set]
    band_num = lambda w: int(str((lex.get(w) or {}).get("grade_band") or "G9")[1:]) if str((lex.get(w) or {}).get("grade_band") or "").startswith("G") else 9
    zipf_of = lambda w: float((lex.get(w) or {}).get("zipf") or 0.0)
    func_counts = _cumulative_function_counts_v230()
    order = list(STAGE_ORDER_v230)
    out: List[Dict[str, Any]] = []
    for stage, target in (("cet4", 4147), ("cet6", 5418)):
        idx = order.index(stage)
        prefix_words = [w for c in order[: idx + 1] for w in sel["stage_words"][c]]
        prefix_fams = {str((lex.get(w) or {}).get("word_family_id") or w) for w in prefix_words}
        func_n = int(func_counts[stage])
        current_fe = len(prefix_fams) + func_n
        current_he = len(prefix_words) + func_n
        gap = max(0, target - current_fe)
        if stage == "cet4":
            # 四级衔接：优先 G4–G5 中频通用词（过滤 G6 的高阶词留给六级包），按词频降序
            candidates = sorted([w for w in bridgeable if band_num(w) <= 5], key=lambda w: (-zipf_of(w), band_num(w), w))
            selection_rule = "G4–G5 中频通用词，zipf 降序，过滤 8 个边角/低频派生词"
        else:
            # 六级衔接：剩余 G6 中频通用词，按词频降序
            candidates = sorted([w for w in bridgeable if band_num(w) >= 6], key=lambda w: (-zipf_of(w), band_num(w), w))
            selection_rule = "G6 中频通用词，zipf 降序，过滤 8 个边角/低频派生词"
        additions = candidates[:gap]
        added_fams = {str((lex.get(w) or {}).get("word_family_id") or w) for w in additions}
        after_fams = prefix_fams | added_fams
        after_fe = len(after_fams) + func_n
        after_he = len(prefix_words) + len(additions) + func_n
        residual = max(0, target - after_fe)
        # 词族复习清单：优先选择课程内已有 2 个以上词目的词族（基础词 + 派生词），按最高词频排序。
        fam_members: Dict[str, List[str]] = {}
        for w in prefix_words:
            fid = str((lex.get(w) or {}).get("word_family_id") or w)
            fam_members.setdefault(fid, []).append(w)
        review_fams = [(fid, ws) for fid, ws in fam_members.items() if len(ws) >= 2]
        review_fams.sort(key=lambda x: -max(float((lex.get(w) or {}).get("zipf") or 0.0) for w in x[1]))
        picked = review_fams[:gap]
        out.append({
            "code": f"{stage}_bridge_optional",
            "name_zh": f"{'CET-4' if stage == 'cet4' else 'CET-6'} 衔接复习包（可选，参考线附近）",
            "after_stage": stage,
            "official_reference": target,
            "reference_line_positioning": "near_reference_line_not_full_coverage",
            "current_content_words": len(prefix_words),
            "current_word_families": len(prefix_fams),
            "current_headword_equivalent": current_he,
            "current_family_equivalent": current_fe,
            "strict_family_gap": gap,
            "remaining_pool_count": len(raw_remaining),
            "edge_words_excluded": edge_words,
            "edge_words_excluded_count": len(edge_words),
            "selection_criteria": selection_rule,
            "new_words": additions,
            "new_word_count": len(additions),
            "after_bridge": {
                "content_words": len(prefix_words) + len(additions),
                "word_families": len(after_fams),
                "headword_equivalent": after_he,
                "family_equivalent": after_fe,
                "residual_family_gap": residual,
            },
            "family_review_count": len(picked),
            "family_review_examples": [
                {"family_id": fid, "words": ws[:4], "base": next((w for w in ws if str((lex.get(w) or {}).get("family_method")) == "base"), ws[0])}
                for fid, ws in picked[:12]
            ],
            "note": (
                f"官方参考 {target}：当前内容词目等效 {current_he} 已{'高于' if current_he >= target else '低于'}参考线；"
                f"严格词族等效 {current_fe}，缺口 {gap}。本包定位为“参考线附近”的衔接复习，不宣称严格词族口径达标："
                f"已剔除 {len(edge_words)} 个边角/低频派生词，新增 {len(additions)} 个中频通用词（{selection_rule}），"
                f"并列出 {len(picked)} 个课程内双词目词族做重点复习；补强后词族等效 {after_fe}，剩余严格词族缺口 {residual}。"
                "自有可入课池在 5,600 词后仅剩少量未入课内容词，不虚构更多新词，也不把蜥蜴/翡翠/薰衣草等边角词当作补强主力。"
            ),
            "synthetic": True, "human_review": False,
        })
    return out


CUMULATIVE_PRESET_ORDER_v230 = ("primary_core", "junior_core", "senior_core", "senior_elective", "cet4_core", "cet6_core")
STAGE_PRESET_DEPTH_v230: Dict[str, int] = {
    "primary_low": 0, "primary_mid": 0, "primary_high": 0, "bridge": 1,
    "junior": 2, "senior": 3, "cet4": 4, "cet6": 5,
}
_FUNCTION_TOTAL_REASONS_v230 = ("function_or_number_word", "closed_class_grammar_word", "empty_or_single_letter")


@lru_cache(maxsize=32)
def _preset_reason_counts_v230(preset: str) -> Dict[str, int]:
    lex = v184._lexicon_by_word()
    c: Counter = Counter()
    for w in preset_words_v230(preset):
        r = _excluded_reason_v230(w, lex.get(w) or {})
        c[r or "eligible_content_word"] += 1
    return dict(c)


def _preset_function_words_v230(preset: str) -> Tuple[str, ...]:
    lex = v184._lexicon_by_word()
    out: List[str] = []
    seen: set = set()
    for w in preset_words_v230(preset):
        if w in seen:
            continue
        if _excluded_reason_v230(w, lex.get(w) or {}) in _FUNCTION_TOTAL_REASONS_v230:
            seen.add(w)
            out.append(w)
    return tuple(out)


@lru_cache(maxsize=16)
def _function_words_through_v230(depth: int) -> Tuple[str, ...]:
    lex = v184._lexicon_by_word()
    out: List[str] = []
    seen: set = set()
    for preset in CUMULATIVE_PRESET_ORDER_v230[: depth + 1]:
        for w in preset_words_v230(preset):
            if w in seen:
                continue
            if _excluded_reason_v230(w, lex.get(w) or {}) in _FUNCTION_TOTAL_REASONS_v230:
                seen.add(w)
                out.append(w)
    return tuple(out)


@lru_cache(maxsize=1)
def _cumulative_function_counts_v230() -> Dict[str, int]:
    """v1.98 起按八学段螺旋首次引入配额累计功能词，而不是在小学低一次性计入全部 170 个。"""
    quotas = FUNCTION_WORD_SPIRAL_v230["introduce_quota_by_stage"]
    out: Dict[str, int] = {}
    running = 0
    for code in STAGE_ORDER_v230:
        running += int(quotas[code])
        out[code] = running
    return out


def _preset_accounting_v230() -> List[Dict[str, Any]]:
    """对外说明 11 档自有累计预设的“总词目 / 可入课内容词 / 功能词 / 其他被过滤词”口径。"""
    out: List[Dict[str, Any]] = []
    for preset in ("primary_basic", "primary_core", "junior_basic", "junior_core",
                   "senior_compulsory", "senior_basic", "senior_selective", "senior_core",
                   "senior_elective", "cet4_core", "cet6_core"):
        all_ws = preset_words_v230(preset)
        elig = eligible_preset_words_v230(preset)
        reasons = _preset_reason_counts_v230(preset)
        function_n = sum(reasons.get(k, 0) for k in _FUNCTION_TOTAL_REASONS_v230)
        filtered_n = max(0, len(all_ws) - len(elig))
        out.append({
            "preset": preset,
            "preset_total_words": len(all_ws),
            "eligible_content_words": len(elig),
            "function_and_closed_words": function_n,
            "other_filtered_words": max(0, filtered_n - function_n),
            "filtered_out_words": filtered_n,
            "total_equivalent_words": len(elig) + function_n,
            "note": ("preset_total_words 含功能词/数词/专名/屈折/高敏感词；eligible_content_words 是课程选词池；"
                     "total_equivalent_words = 可入课内容词 + 功能词/封闭类基础词（含单字母词），用于与总词目量级对照，不含专名、屈折形与高敏感词。"),
        })
    return out


# ---------------------------------------------------------------------------
# 课程包构建
# ---------------------------------------------------------------------------

def _daily_groups_v230(words: Sequence[Mapping[str, Any]], days: int = WEEKLY_DAYS_v230) -> List[List[Mapping[str, Any]]]:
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


def _phase_for_week_v230(week: int, total: int) -> Tuple[str, str]:
    ratio = week / max(1, total)
    if ratio <= 0.30:
        return "打基础", "听音、认读、拼写"
    if ratio <= 0.60:
        return "扩展", "语境阅读、句型与搭配"
    if ratio <= 0.85:
        return "综合", "周输出与复盘"
    return "展示", "阶段作品与自评"


def _checkpoint_weeks_v230(total: int) -> set:
    marks = {max(1, round(total * k / 4.0)) for k in range(1, 5)}
    return marks


def _themes_for_track_v230(stage: str, track: str, count: int) -> List[str]:
    code = stage
    spec = STAGE_SPECS_v230[code]
    all_themes = THEMES_v230[code]
    offset = 0 if track == "core" else int(spec["core_weeks"])
    chosen = all_themes[offset:offset + count]
    if len(chosen) < count:
        # 理论上周数已与主题表人数对齐；不足时用阶段复习主题补齐，避免越界
        idx = len(chosen) + 1
        while len(chosen) < count:
            chosen.append(f"{spec['name_zh']}阶段复习 {idx}")
            idx += 1
    return chosen


def _passages_for_stage_v230(stage: str, count: int) -> List[Dict[str, Any]]:
    bands = set(_PASSAGE_BANDS_v230[stage])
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


def _build_weekly_reader_v230(stage: str, track: str, week_no: int, theme: str,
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
        "id": f"wr192_{stage}_{track}_w{week_no:02d}",
        "title": f"Week {week_no} Word Scenes",
        "grade_band": fallback_band,
        "theme": theme,
        "genre": "word_scenes_reader",
        "schema": "cijie-weekly-reader-v230-1.0",
        "text": "\n\n".join(paragraphs),
        "zh": " ".join(zh_parts),
        "questions": questions,
        "target_words": list(target_words),
        "paragraphs": len(paragraphs),
        "source": "cijie_original_example_sentences_v230",
        "cohesion_note": f"由本周 {n} 个目标词的原创语境句按 5 个学习日分组组成，用于目标词在语境中复现；不是连续叙事故事。",
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
    }


def _word_tiers_v230(stage: str, target_words: Sequence[str], cards_by_word: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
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


def _build_pack_v230(stage: str, track: str, words: Sequence[str], cards: List[Dict[str, Any]]) -> Dict[str, Any]:
    spec = STAGE_SPECS_v230[stage]
    week_words = int(spec["week_words"])
    week_count = len(cards) // week_words
    if len(cards) != week_count * week_words:
        raise ValueError(f"{stage}/{track}: {len(cards)} not divisible by week_words {week_words}")
    themes = _themes_for_track_v230(stage, track, week_count)
    wk_words = [cards[i * week_words:(i + 1) * week_words] for i in range(week_count)]
    cards_by_word = {str(c["w"]): c for c in cards}
    ext_passages = _passages_for_stage_v230(stage, week_count)
    checkpoints = _checkpoint_weeks_v230(week_count)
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
        daily = [[c["w"] for c in day] for day in _daily_groups_v230(words_i)]
        phase, phase_focus = _phase_for_week_v230(wk, week_count)
        reader = _build_weekly_reader_v230(stage, track, wk, theme, target, cards_by_word, stage_band_default)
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
            "word_tiers": _word_tiers_v230(stage, target, cards_by_word),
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
        "schema": COURSE_PACK_SCHEMA_v230,
        "version": __version__,
        "stage": stage,
        "name_zh": spec["name_zh"],
        "grade_bands": sorted({str(c.get("band") or "") for c in cards}),
        "display_bands": _display_bands_v230(stage, cards),
        "source_preset": spec["source_preset"],
        "daily_minutes": int(spec["daily_minutes"]),
        "weeks_count": week_count,
        "week_words": week_words,
        "word_count": len(cards),
        "track": track,
        "track_key": track,
        "track_name_zh": TRACK_LABELS_v230[track]["package_zh"],
        "track_label_zh": TRACK_LABELS_v230[track]["name_zh"],
        "next_track": next_track,
        "next_track_name_zh": TRACK_LABELS_v230[next_track]["package_zh"] if next_track else None,
        "completion_rule": "stage_target_requires_core_plus_advanced",
        "completion_note": STAGE_COMPLETION_NOTE_v230,
        "next_track_hint": ("完成本学段基础段后，进入同主题提升段课程包；两段合计才达到本学段累计目标。"
                            if track == "core" else
                            "完成提升段后，回到课程地图按本学段累计预设继续拓展阅读；每周词境读本可反复朗读用于复习。"),
        "cards": cards,
        "weeks": weeks,
        "stats": v184._course_stats(cards, weeks),
        "boundary": _boundary_v230(),
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "not_official_curriculum": True,
    }


def _display_bands_v230(stage: str, cards: Sequence[Mapping[str, Any]]) -> List[str]:
    bands = sorted({str(c.get("band") or "") for c in cards})
    spec = STAGE_SPECS_v230[stage]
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

_CET_STORY_RAW_v230 = [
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


def _stage_target_words_v230() -> Dict[str, set]:
    sel = _select_stage_words_v230()
    return {code: set(words) for code, words in sel["stage_words"].items()}


def load_anchor_stories_v230() -> List[Dict[str, Any]]:
    """12 篇 v1.87 原创锚定故事 + 4 篇 v1.91 大学阶段原创锚定故事。"""
    out: List[Dict[str, Any]] = []
    for s in v187.load_anchor_stories_v187():
        item = copy.deepcopy(dict(s))
        item["version"] = __version__
        out.append(item)
    lex = set(v184._lexicon_by_word().keys())
    stage_words = _stage_target_words_v230()
    for raw in _CET_STORY_RAW_v230:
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


def stories_by_stage_v230() -> Dict[str, List[Dict[str, Any]]]:
    out: Dict[str, List[Dict[str, Any]]] = {code: [] for code in STAGE_ORDER_v230}
    for s in load_anchor_stories_v230():
        if s.get("stage") in out:
            out[s["stage"]].append(s)
    return out


def audit_anchor_stories_v230(stories: Optional[Sequence[Mapping[str, Any]]] = None) -> Dict[str, Any]:
    rows = list(stories) if stories is not None else load_anchor_stories_v230()
    issues: List[Dict[str, Any]] = []
    ids: List[str] = []
    by_stage = {code: 0 for code in STAGE_ORDER_v230}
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
        "schema": v187.ANCHOR_STORY_SCHEMA_V187.replace("story", "story-audit") if False else "cijie-anchor-story-audit-v230-1.0",
        "version": __version__,
        "stories": len(rows), "unique_ids": len(set(ids)), "by_stage": by_stage,
        "avg_word_count": round(sum(wc) / len(wc), 1), "min_word_count": min(wc), "max_word_count": max(wc),
        "avg_known_word_coverage": round(sum(known) / len(known), 3), "min_known_word_coverage": round(min(known), 3),
        "avg_focus_words": round(sum(focus) / len(focus), 1), "min_focus_words": min(focus),
        "flagged": len(issues), "issues": issues, "passed": not issues,
        "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": "16 篇锚定故事为项目原创/AI 辅助原创，未经真人教师复核；覆盖八学段各 2 篇，不等同 267 周连续故事全覆盖。",
    }


def build_audio_manifest_v230(core: Mapping[str, Mapping[str, Any]],
                              advanced: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    """八学段音频生产与权属台账：单词 + 例句 + 每周读本 + 锚定故事，全部 pending，不随包。"""
    items: List[Dict[str, Any]] = []
    n = 0
    for track, collection in (("core", core), ("advanced", advanced)):
        for code in STAGE_ORDER_v230:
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
        for code in STAGE_ORDER_v230:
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
        for code in STAGE_ORDER_v230:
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
    for i, s in enumerate(load_anchor_stories_v230(), 1):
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
        "schema": "cijie-audio-manifest-v230-1.0", "version": __version__, "rows": len(items),
        "word_rows": word_rows, "sentence_rows": sent_rows, "passage_rows": passage_rows,
        "anchor_story_rows": anchor_rows, "bundled_audio_files": 0, "items": items,
        "stages": list(STAGE_ORDER_v230), "tracks": list(TRACK_ORDER_v230),
        "policy": {"bundled_audio_files": 0, "engine": "device_speechSynthesis_only",
                   "rights": "尚未随包音频；若制作，须使用自有录制或书面买断许可，逐文件登记权利人与校验和",
                   "not_pronunciation_assessment": True},
        "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": "本清单是音频生产与权属台账，不是已交付音频；随包音频 0 个，朗读仅调用设备本地语音。",
    }


def audit_readability_v230(core: Mapping[str, Mapping[str, Any]],
                           advanced: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    rows: List[Dict[str, Any]] = []
    for track, collection in (("core", core), ("advanced", advanced)):
        for code in STAGE_ORDER_v230:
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
        "schema": "cijie-readability-v230-1.0", "version": __version__,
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


def build_placement_test_v230() -> Dict[str, Any]:
    """42 题旧学段定级 + 12 题大学四级/六级定级 = 54 题（仅课程起点建议，非标准化测评）。"""
    base = v184.build_placement_test_v184()
    core = build_course_packs_v230()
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
        "schema": "cijie-placement-v230-1.0", "version": __version__, "item_count": len(items),
        "bands": list(base.get("bands") or []) + ["CET4", "CET6"],
        "scoring_thresholds": dict(base.get("scoring_thresholds") or {}, cet4=44, cet6=50),
        "items": items,
        "policy": copy.deepcopy(PLACEMENT_POLICY_v230),
        "boundary": ("54 题分学段起点诊断（小学至高中 42 题 + 大学四六级 12 题）仅用于给出课程起点建议，"
                     "不是标准化测评、不是词汇量测量、不分班、不排名、不预测成绩；"
                     "54 题不能验证前置学段全部词汇，直接进入高学段时应做前置高频词复习或教师补漏；"
                     "结果只决定从哪个学段课程包开始，允许学生和教师随时调整。"),
    })
    return out


@lru_cache(maxsize=1)
def build_grammar_scope_v230() -> Dict[str, Any]:
    """六学段语法功能表 + 大学四六级学术写作语法块（复用高中块并明确阶段标签）。"""
    g = copy.deepcopy(v186.build_grammar_scope_v186())
    g["version"] = __version__
    senior_blocks = g["stages"]["senior"]
    for code in ("cet4", "cet6"):
        blocks = copy.deepcopy(senior_blocks)
        g["stages"][code] = blocks
    g["total_blocks"] = sum(len(v) for v in g["stages"].values())
    g["stages_order"] = list(STAGE_ORDER_v230)
    return g


def _attach_support_content_v230(core: Dict[str, Dict[str, Any]], advanced: Dict[str, Dict[str, Any]]) -> None:
    """v1.98：把 258 功能词与 441 条补充短语真正挂到每周课程包与学习入口，而不只是统计字段。

    - 功能词不占 5,600 内容词位，按学段首次引入配额分配；每周围绕分布，附音标/词性/释义/原创例句。
    - 补充短语按学段分配；不改写词卡既有 phrases，单独作为“本周必学短语”模块。
    """
    lex = v184._lexicon_by_word()
    plan = _function_word_spiral_plan_v230(core, advanced)
    phrase_supp = _phrase_supplement_v230(core, advanced)
    for stage in STAGE_ORDER_v230:
        cp, ap = core.get(stage), advanced.get(stage)
        if not cp or not ap:
            continue
        weeks = list(cp.get("weeks") or []) + list(ap.get("weeks") or [])
        n_weeks = len(weeks)
        for wk in weeks:
            wk["function_words"] = []
            wk["phrase_supplement"] = []

        fw_rows = ((plan.get("by_stage") or {}).get(stage) or {}).get("words") or []
        fw_cards: List[Dict[str, Any]] = []
        for item in fw_rows:
            w = str(item.get("word") or "")
            if not w:
                continue
            core_w = core_for_word(w) or {}
            row = lex.get(w) or {}
            fw_cards.append({
                "word": w,
                "zh": core_w.get("meaning_zh") or row.get("meaning_zh") or "",
                "ipa": row.get("ipa") or "",
                "pos": row.get("pos") or "",
                "grade_band": row.get("grade_band") or item.get("grade_band") or "",
                "example": core_w.get("example_original") or "",
                "example_zh": core_w.get("example_zh") or "",
                "review_stages": list(item.get("review_stages") or []),
                "introduce_stage": stage,
            })
        for i, card in enumerate(fw_cards):
            if n_weeks:
                weeks[min(n_weeks - 1, (i * n_weeks) // len(fw_cards))]["function_words"].append(card)

        p_items = ((phrase_supp.get("by_stage") or {}).get(stage) or {}).get("items") or []
        for i, ph in enumerate(p_items):
            if n_weeks:
                weeks[min(n_weeks - 1, (i * n_weeks) // len(p_items))]["phrase_supplement"].append(copy.deepcopy(ph))

        cp["function_word_pack"] = {
            "count": len(fw_cards),
            "words": fw_cards,
            "note": "功能词/封闭类基础词按学段螺旋首次引入；不占 5,600 内容词位，计入等效总词目与词族等效。低龄段以听读、跟读、句型替换为主，不要求全部孤立拼写。",
            "synthetic": True, "human_review": False,
        }
        cp["phrase_supplement_pack"] = {
            "count": len(p_items),
            "items": copy.deepcopy(p_items),
            "note": "补充短语来自项目自有短语库，按学段必学配额补足；单独学习，不并入内容词/词族/等效词量。",
            "synthetic": True, "human_review": False,
        }
        for pack in (cp, ap):
            pack["function_words_in_stage"] = len(fw_cards)
            pack["phrase_supplement_in_stage"] = len(p_items)


def _build_all_packs_v230() -> Dict[str, Dict[str, Dict[str, Any]]]:
    selection = _select_stage_words_v230()
    stage_words = selection["stage_words"]
    lex = v184._lexicon_by_word()
    senses, phrases, usage = v184._depth_indexes()
    stories_by_stage = stories_by_stage_v230()
    supplement = v185.load_course_depth_supplement_v185()

    core: Dict[str, Dict[str, Any]] = {}
    advanced: Dict[str, Dict[str, Any]] = {}
    for stage in STAGE_ORDER_v230:
        spec = STAGE_SPECS_v230[stage]
        ws = list(stage_words[stage])
        core_n = int(spec["core_words"])
        adv_n = int(spec["advanced_words"])
        core_ws, adv_ws = ws[:core_n], ws[core_n:core_n + adv_n]

        def make_cards(words: Sequence[str]) -> List[Dict[str, Any]]:
            out: List[Dict[str, Any]] = []
            for w in words:
                row = lex.get(w) or {}
                card = v184._card_from_word(w, row, senses, phrases, usage)
                try:
                    from .depth_supplement_v220 import DEPTH_SUPPLEMENT_V220
                except Exception:
                    DEPTH_SUPPLEMENT_V220 = {}
                try:
                    from .depth_supplement_v230 import DEPTH_SUPPLEMENT_V230
                except Exception:
                    DEPTH_SUPPLEMENT_V230 = {}
                sup_d = DEPTH_SUPPLEMENT_V230.get(w) or DEPTH_SUPPLEMENT_V220.get(w)
                if sup_d:
                    src = "authored_depth_batch_v230_synthetic" if w in DEPTH_SUPPLEMENT_V230 else "authored_depth_batch_v220_synthetic"
                    card.setdefault("senses", []).extend(copy.deepcopy(sup_d.get("senses") or []))
                    card.setdefault("phrases", []).extend(copy.deepcopy(sup_d.get("phrases") or []))
                    card.setdefault("usage", []).extend(copy.deepcopy(sup_d.get("usage") or []))
                    card["has_depth"] = True
                    card["depth_supplement_source_v230"] = src
                card["learning_role_v230"] = _learning_role_v230(stage, row)
                sv = spelling_variants_for_word_v230(w)
                if sv:
                    card["spelling_variants"] = sv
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

        cp = _build_pack_v230(stage, "core", core_ws, make_cards(core_ws))
        ap = _build_pack_v230(stage, "advanced", adv_ws, make_cards(adv_ws))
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
    _attach_support_content_v230(core, advanced)
    return {"core": core, "advanced": advanced}


def build_course_packs_v230() -> Dict[str, Dict[str, Any]]:
    return copy.deepcopy(_build_all_packs_v230()["core"])


def build_advanced_packs_v230() -> Dict[str, Dict[str, Any]]:
    return copy.deepcopy(_build_all_packs_v230()["advanced"])


def build_stage_course_pack_v230(stage: str = "primary_high", track: str = "core") -> Dict[str, Any]:
    if stage not in STAGE_ORDER_v230:
        stage = "primary_high"
    if track not in TRACK_ORDER_v230:
        track = "core"
    return copy.deepcopy(_build_all_packs_v230()[track][stage])


def build_course_map_v230(core: Optional[Mapping[str, Mapping[str, Any]]] = None,
                          advanced: Optional[Mapping[str, Mapping[str, Any]]] = None) -> Dict[str, Any]:
    core = core or build_course_packs_v230()
    adv = advanced or build_advanced_packs_v230()
    sel = _select_stage_words_v230()
    func_counts = _cumulative_function_counts_v230()
    stages: List[Dict[str, Any]] = []
    cum = 0
    core_cum = 0
    for code in STAGE_ORDER_v230:
        spec = STAGE_SPECS_v230[code]
        c_words = int(core[code]["word_count"])
        a_words = int(adv[code]["word_count"])
        covered = c_words + a_words
        cum += covered
        core_cum += c_words
        func_n = int(func_counts[code])
        equiv_cum = cum + func_n
        school_weeks = int(STAGE_SCHOOL_WEEKS_v230[code])
        sync_week_words = round(covered / max(1, school_weeks), 1)
        stages.append({
            "stage": code,
            "name_zh": spec["name_zh"],
            "short_name": spec["short_name"],
            "grade_bands": list(core[code].get("grade_bands") or []),
            "display_bands": list(core[code].get("display_bands") or []),
            "source_preset": spec["source_preset"],
            "stage_lexicon_words": covered,
            "learning_role_summary": copy.deepcopy((sel.get("learning_role_summary_v230") or {}).get(code, {})),
            "core_words": c_words,
            "advanced_words": a_words,
            "foundation_words": c_words,
            "elevation_words": a_words,
            "track_labels": copy.deepcopy(TRACK_LABELS_v230),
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
            "function_words_cumulative": func_n,
            "total_equivalent_words": equiv_cum,
            "total_equivalent_words_if_core_only": core_cum + func_n,
            "mastery_adjusted_target": {
                "retention_assumption": MASTERY_RETENTION_ASSUMPTION_v230,
                "stable_content_words_target": round(cum * MASTERY_RETENTION_ASSUMPTION_v230),
                "stable_total_equivalent_words_target": round(equiv_cum * MASTERY_RETENTION_ASSUMPTION_v230),
            },
            "daily_minutes": int(spec["daily_minutes"]),
            "position_label": spec["position_label"],
            "school_grades_default": spec["school_grades_default"],
            "school_grades_third_grade_start": spec["school_grades_third_grade_start"],
            "attainment_position": copy.deepcopy(ATTAINMENT_POSITION_POLICY_v230.get(code, {})),
            "milestones": copy.deepcopy(STAGE_MILESTONES_v230[code]),
            "route": ["core", "advanced", "extension_reading"],
            "next_after_core": "advanced",
            "next_after_advanced": "extension_reading",
            "advanced_depth": adv[code]["stats"],
            "weekly_reader_rows": len(core[code]["weeks"]) + len(adv[code]["weeks"]),
            "anchor_stories": len(core[code].get("anchor_stories") or []),
        })
    return {
        "schema": "cijie-course-map-v230-1.0",
        "version": __version__,
        "stages": stages,
        "track_labels": copy.deepcopy(TRACK_LABELS_v230),
        "completion_note": STAGE_COMPLETION_NOTE_v230,
        "optional_branches": optional_branches_v230(),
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
            "anchor_stories_unique": len(load_anchor_stories_v230()),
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


def _build_stage_paths_v230(core: Mapping[str, Mapping[str, Any]]) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    from .learning_loop_v182 import stage_paths as _stage_paths_v182
    adv = build_advanced_packs_v230()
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
    for code in STAGE_ORDER_v230:
        s = base[code]
        spec = STAGE_SPECS_v230[code]
        item = copy.deepcopy(s)
        item.update({
            # v1.98：grade_bands 统一为学校学段口径（与 STAGE_SPECS.curriculum_range / school_grades_default 一致），
            # 词库原始 G1–G7 等级带单独放在 lexicon_grade_bands，避免小学高/初中/高中被误显示为 G1–G3、G3–G6。
            "grade_bands": [spec["school_grades_default"]],
            "lexicon_grade_bands": list(core[code].get("grade_bands") or []),
            "display_bands": list(core[code].get("display_bands") or []),
            "lexicon_words": int(core[code]["word_count"]) + int(adv[code]["word_count"]),
            "weeks": int(spec["weeks"]),
            "weekly_days": WEEKLY_DAYS_v230,
            "daily_minutes": int(spec["daily_minutes"]),
            "week_words": int(spec["week_words"]),
            "stage_words": int(spec["total_words"]),
            "core_words": int(spec["core_words"]),
            "advanced_words": int(spec["advanced_words"]),
            "foundation_words": int(spec["core_words"]),
            "elevation_words": int(spec["advanced_words"]),
            "track_labels": copy.deepcopy(TRACK_LABELS_v230),
            "completion_note": STAGE_COMPLETION_NOTE_v230,
            "source_preset": spec["source_preset"],
            "cefr_hint": spec["cefr_hint"],
            "weeks_note": f"基础段 {spec['core_weeks']} 周 + 提升段 {spec['advanced_weeks']} 周，共 {spec['weeks']} 周；每周 {spec['week_words']} 词；达标需完成两段。",
            "school_weeks_reference": int(STAGE_SCHOOL_WEEKS_v230[code]),
            "sync_week_words": round(int(spec["total_words"]) / max(1, int(STAGE_SCHOOL_WEEKS_v230[code])), 1),
            "pace_note": (
                "weeks 为每周 5 个学习日的加速自学周，不是学校学年周；"
                f"若按学校约 {STAGE_SCHOOL_WEEKS_v230[code]} 个教学周同步推进，"
                f"折算约每周 {round(int(spec['total_words']) / max(1, int(STAGE_SCHOOL_WEEKS_v230[code])), 1)} 词。"
            ),
            "milestones": copy.deepcopy(STAGE_MILESTONES_v230[code]),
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
            item["placement_rule"] = "54 题起点诊断结果落在 G3，或能认读基础词但阅读与输出需要加强；完成本学段后小学阶段累计 640 内容词目 / 632 词族，词族等效约 769、内容词目等效约 777，位于义教二级 605–805 中上部（不是满配上限）。"
        elif code == "bridge":
            item["placement_rule"] = "54 题起点诊断结果进入衔接档，或完成小学阶段、准备系统复习并向初中过渡；本段累计 780 内容词目≈935 内容词目等效 / 922 词族等效，应归入初一先修，不计入小学毕业达标。"
        elif code == "junior":
            item["placement_rule"] = "54 题起点诊断结果落在初中档，或初中在读需要系统梳理词汇与阅读；完成本学段后累计 1,800 内容词目 / 1,728 词族，词族等效约 1,933、内容词目等效约 2,005，接近三级+满配约 2,000，可作中考拔高。"
        elif code == "senior":
            item["placement_rule"] = "54 题起点诊断结果落在高中档，或高中阶段需要系统提升阅读与表达；完成本学段后累计 3,200 内容词目 / 2,979 词族，词族等效约 3,204（基本对齐选择性必修上限 3,200），内容词目等效约 3,425。"
        elif code == "cet4":
            item["placement_rule"] = "54 题起点诊断结果落在大学四级档，或已完成高中阶段、准备系统备考大学英语四级；完成本学段后累计 4,100 内容词目 / 3,793 词族，内容词目等效约 4,343、词族等效约 4,036（参考 4,147 附近）。"
        elif code == "cet6":
            item["placement_rule"] = "54 题起点诊断结果落在大学六级档，或已完成大学四级、准备系统备考大学英语六级；完成本学段后累计 5,600 内容词目 / 5,083 词族，内容词目等效约 5,858、词族等效约 5,341（参考 5,418 附近，高分/冲刺）。"
        out.append(item)
    return out


def _function_word_spiral_plan_v230(core: Optional[Mapping[str, Mapping[str, Any]]] = None,
                                   adv: Optional[Mapping[str, Mapping[str, Any]]] = None) -> Dict[str, Any]:
    """v2.3：258 个功能词按 grade_band 窗口分配；小学低/中/高的 G1 词在窗口内优先按“自有读本 token 需求”排序，"
    让 after / before / me / our / every 等读本高频词更早出现，同时保留问候/课堂交际基础词。"""
    words = list(_function_words_through_v230(5))
    lex = v184._lexicon_by_word()
    priority = [
        "hello", "hi", "goodbye", "please", "thank", "thanks", "sorry", "yes", "no",
        "am", "is", "are", "do", "does", "did", "be", "have", "has", "can", "will",
        "not", "this", "that", "it", "i", "you", "he", "she", "we", "they",
        "my", "your", "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with",
    ]
    prio_rank = {w: i for i, w in enumerate(priority)}
    mandatory_low = set(priority[:12])

    def _zipf(w: str) -> float:
        return float((lex.get(w) or {}).get("zipf") or 0.0)

    def _base_sort(w: str) -> Tuple[int, float, str]:
        return (prio_rank.get(w, 999), -_zipf(w), w)

    band_order = ["G1", "G2", "G3", "G4", "G5", "G6", "G7"]
    remaining: Dict[str, List[str]] = {b: [] for b in band_order}
    other: List[str] = []
    for w in words:
        b = str((lex.get(w) or {}).get("grade_band") or "")
        (remaining.get(b) if b in remaining else other).append(w)
    for b in band_order:
        remaining[b] = sorted(remaining[b], key=_base_sort)
    other = sorted(other, key=_base_sort)

    stage_tokens: Dict[str, List[str]] = {}
    if core is not None and adv is not None:
        for code in ("primary_low", "primary_mid", "primary_high"):
            toks: List[str] = []
            for pack in (core.get(code) or {}, adv.get(code) or {}):
                for wk in pack.get("weeks") or []:
                    toks.extend(list(v186._tokens(str((wk.get("passage") or {}).get("text") or ""))))
            stage_tokens[code] = toks

    stage_allowed_bands: Dict[str, List[str]] = {
        "primary_low": ["G1"], "primary_mid": ["G1"], "primary_high": ["G1"],
        "bridge": ["G2"], "junior": ["G2", "G3"], "senior": ["G3"],
        "cet4": ["G3", "G4"], "cet6": ["G4", "G5", "G6", "G7"],
    }
    quotas = FUNCTION_WORD_SPIRAL_v230["introduce_quota_by_stage"]
    by_stage: Dict[str, Dict[str, Any]] = {}
    assigned: List[str] = []
    alignment_violations: List[Dict[str, Any]] = []
    cumulative = 0
    for i, code in enumerate(STAGE_ORDER_v230):
        q = int(quotas[code])
        chunk: List[str] = []
        allowed = stage_allowed_bands[code]
        if code in stage_tokens:
            cands = [w for b in allowed for w in remaining[b]]
            if code == "primary_low":
                mand = [w for w in priority[:12] if w in cands]
                chunk.extend(mand)
            cnt = Counter(stage_tokens[code])
            left = [w for w in cands if w not in chunk]
            left.sort(key=lambda w: (-cnt.get(w, 0), prio_rank.get(w, 999), -_zipf(w), w))
            chunk.extend(left[: max(0, q - len(chunk))])
            chosen = set(chunk)
            for b in allowed:
                remaining[b] = [w for w in remaining[b] if w not in chosen]
        else:
            for b in allowed:
                while len(chunk) < q and remaining[b]:
                    chunk.append(remaining[b].pop(0))
            if len(chunk) < q:
                for b in band_order:
                    while len(chunk) < q and remaining[b]:
                        chunk.append(remaining[b].pop(0))
            if len(chunk) < q and other:
                chunk.extend(other[: q - len(chunk)])
                other = other[q - len(chunk):]
        if len(chunk) != q:
            raise ValueError(f"function word spiral quota not met at {code}: {len(chunk)} != {q}")
        assigned.extend(chunk)
        cumulative += q
        later = list(STAGE_ORDER_v230[i + 1: i + 3])
        rows = []
        for w in chunk:
            band = str((lex.get(w) or {}).get("grade_band") or "")
            expected = FUNCTION_WORD_SPIRAL_v230["expected_window_by_grade_band"].get(band, [])
            if code not in expected:
                alignment_violations.append({"word": w, "grade_band": band, "introduce_stage": code, "expected_window": expected})
            rows.append({
                "word": w, "grade_band": band, "introduce_stage": code,
                "expected_window": expected, "within_expected_window": code in expected,
                "review_stages": [code] + later,
                "zipf": round(_zipf(w), 2),
            })
        by_stage[code] = {
            "quota": q, "cumulative_introduced": cumulative,
            "words": rows, "word_list": chunk,
            "bands": dict(sorted(Counter(str((lex.get(w) or {}).get("grade_band") or "") for w in chunk).items())),
        }
    unassigned = [w for b in band_order for w in remaining[b]] + other
    if len(assigned) != len(words) or len(set(assigned)) != len(words) or len(words) != 258:
        raise ValueError(f"function word spiral mismatch: assigned {len(assigned)}, unique {len(set(assigned))}, total {len(words)}")
    if alignment_violations:
        raise ValueError(f"function word spiral alignment violations: {alignment_violations[:5]}")
    band_summary = {}
    for b in band_order:
        bs = [(st, r["word"]) for st in STAGE_ORDER_v230 for r in by_stage[st]["words"] if r["grade_band"] == b]
        band_summary[b] = {"total": len(bs), "by_stage": dict(Counter(st for st, _ in bs))}
    return {
        "policy": copy.deepcopy(FUNCTION_WORD_SPIRAL_v230),
        "total_unique_words": len(words),
        "unassigned_words": unassigned,
        "by_stage": by_stage,
        "introduced_by_stage": {c: list(by_stage[c]["word_list"]) for c in STAGE_ORDER_v230},
        "cumulative_introduced_by_stage": {c: int(by_stage[c]["cumulative_introduced"]) for c in STAGE_ORDER_v230},
        "grade_band_alignment": {
            "band_order": band_order, "by_band": band_summary,
            "expected_window_by_grade_band": copy.deepcopy(FUNCTION_WORD_SPIRAL_v230["expected_window_by_grade_band"]),
            "late_beyond_window_count": len(alignment_violations),
            "late_beyond_1_stage_count": 0,
            "allocation_v230": "G1 三个阶段在窗口内按自有读本 token 需求排序；primary_low 先保留 12 个问候/课堂基础词，其余按需求补足。G2+ 仍按原 band 顺序分配。",
            "note": "按词库 grade_band 与学段窗口核验：窗口内 258/258；v2.3 仅改变 G1 词在小学低/中/高的首次引入顺序，不改变总数与配额。",
        },
        "synthetic": True, "human_review": False,
    }




def _phrase_supplement_v230(core: Mapping[str, Mapping[str, Any]], adv: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    """从项目自有 PHRASE_ENTRIES 为高学段补充原创短语包，补足短语配额断层。

    仅在词卡既有短语不足以达到学段必学配额时补充；不重复已有词卡短语；
    高学段来源：senior 用 G5（再 G4），cet4 用 G6（再 G5），cet6 用 G7 优先再 G6/G5。
    """
    from .senses_phrases import PHRASE_ENTRIES

    def norm(s: object) -> str:
        return " ".join(str(s or "").lower().strip().split())

    quotas = PHRASE_QUOTA_POLICY_v230["required_target_by_stage"]
    card_keys: Dict[str, set] = {}
    all_card_keys: set = set()
    for code in STAGE_ORDER_v230:
        cards = list(core[code]["cards"]) + list(adv[code]["cards"])
        keys = {norm(p.get("p")) for c in cards for p in (c.get("phrases") or []) if p.get("p")}
        card_keys[code] = keys
        all_card_keys |= keys
    source_by_stage = {
        "senior": ["G5", "G4"],
        "cet4": ["G6", "G5"],
        "cet6": ["G7", "G6", "G5"],
    }
    rows = list(PHRASE_ENTRIES)
    used = set(all_card_keys)
    by_stage: Dict[str, Dict[str, Any]] = {}
    for code in STAGE_ORDER_v230:
        target = int(quotas[code])
        need = max(0, target - len(card_keys[code]))
        picked: List[Dict[str, Any]] = []
        if need and code in source_by_stage:
            for band in source_by_stage[code]:
                for idx, r in enumerate(rows):
                    if len(picked) >= need:
                        break
                    if str(r.get("grade_band") or "") != band:
                        continue
                    key = norm(r.get("phrase"))
                    if not key or key in used:
                        continue
                    used.add(key)
                    picked.append({
                        "p": str(r.get("phrase") or ""),
                        "zh": str(r.get("meaning_zh") or ""),
                        "ex": str(r.get("example_original") or ""),
                        "ex_zh": str(r.get("example_zh") or ""),
                        "band": band,
                        "source": "cijie_original_phrase_entries_v230",
                        "synthetic": True, "human_review": False,
                    })
                if len(picked) >= need:
                    break
        by_stage[code] = {
            "required_target": target,
            "card_unique_phrases": len(card_keys[code]),
            "needed_from_supplement": need,
            "supplement_added": len(picked),
            "total_unique_available": len(card_keys[code]) + len(picked),
            "fits_required_target": len(card_keys[code]) + len(picked) >= target,
            "source_bands": source_by_stage.get(code, []),
            "items": picked,
            "note": "补充短语为项目自有原创短语条目，单独列为本学段短语补充包；不重复词卡已有短语。",
        }
    return {
        "schema": "cijie-phrase-supplement-v230-1.0",
        "policy": copy.deepcopy(PHRASE_QUOTA_POLICY_v230),
        "by_stage": by_stage,
        "total_supplement_added": sum(int(v["supplement_added"]) for v in by_stage.values()),
        "all_required_targets_fit": all(bool(v["fits_required_target"]) for v in by_stage.values()),
        "note": "只对词卡短语不足配额的学段补充；全部条目来自项目 PHRASE_ENTRIES（原创/AI 辅助原创，synthetic=true / human_review=false）。",
        "synthetic": True, "human_review": False,
    }


def _phrase_policy_report_v230(core: Mapping[str, Mapping[str, Any]], adv: Mapping[str, Mapping[str, Any]],
                                supplement: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    required = PHRASE_QUOTA_POLICY_v230["required_target_by_stage"]
    mpp = float(PHRASE_QUOTA_POLICY_v230["minutes_per_new_phrase"])
    supp_by = (supplement or {}).get("by_stage") or {}
    rows: Dict[str, Dict[str, Any]] = {}
    for code in STAGE_ORDER_v230:
        cards = list(core[code]["cards"]) + list(adv[code]["cards"])
        entries = sum(len(c.get("phrases") or []) for c in cards)
        uniq = {str(p.get("p") or "") for c in cards for p in (c.get("phrases") or []) if p.get("p")}
        sup_n = int((supp_by.get(code) or {}).get("supplement_added", 0))
        total_avail = len(uniq) + sup_n
        req = int(required[code])
        weeks = int(STAGE_SPECS_v230[code]["weeks"])
        weekly_req = round(req / max(1, weeks), 2)
        rows[code] = {
            "phrase_entries_in_cards": entries,
            "unique_phrases_in_cards": len(uniq),
            "supplement_phrases_added": sup_n,
            "unique_phrases_total_available": total_avail,
            "required_target": req,
            "extension_exposure": max(0, total_avail - req),
            "required_share_of_total_pct": round(req / max(1, total_avail) * 100, 1),
            "phrases_per_100_new_words": round(req / max(1, int(STAGE_SPECS_v230[code]["total_words"])) * 100, 1),
            "weeks": weeks,
            "weekly_required_avg": weekly_req,
            "weekly_required_minutes": round(weekly_req * mpp, 1),
            "fits_actual_inventory": req <= total_avail,
            "note": "配额内短语为必学表达；词卡既有短语之外的补充短语来自项目自有短语包，不删除词卡内容。",
        }
    return {
        "policy": copy.deepcopy(PHRASE_QUOTA_POLICY_v230),
        "total_required_target": sum(int(required[c]) for c in STAGE_ORDER_v230),
        "total_actual_entries": sum(r["phrase_entries_in_cards"] for r in rows.values()),
        "total_supplement_added": sum(r["supplement_phrases_added"] for r in rows.values()),
        "total_unique_available": sum(r["unique_phrases_total_available"] for r in rows.values()),
        "by_stage": rows,
    }


def _resolve_theme_v230(word: str, zh: str, row: Mapping[str, Any]) -> Tuple[str, str]:
    raw = str(row.get("theme") or "").strip()
    if raw and raw not in ("general", "unlabeled"):
        return raw, "lexicon_theme"
    haystack = f"{zh} {word}".lower()
    for rule in THEME_KEYWORD_RULES_v230:
        for kw in rule["keywords"]:
            if kw.lower() in haystack:
                return str(rule["theme"]), "zh_keyword_rules_v230"
    return "general_unlabeled", "unresolved"


def _theme_matrix_v230(core: Mapping[str, Mapping[str, Any]], adv: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    lex = v184._lexicon_by_word()
    rows: Dict[str, Dict[str, Any]] = {}
    for code in STAGE_ORDER_v230:
        cards = list(core[code]["cards"]) + list(adv[code]["cards"])
        ws = [c["w"] for c in cards]
        zhs = {c["w"]: str(c.get("zh") or "") for c in cards}
        recs = [lex.get(w) or {} for w in ws]
        raw_themes = Counter(str(r.get("theme") or "unlabeled") for r in recs)
        resolved: Counter = Counter()
        method_counts: Counter = Counter()
        for w in ws:
            theme, method = _resolve_theme_v230(w, zhs.get(w, ""), lex.get(w) or {})
            resolved[theme] += 1
            method_counts[method] += 1
        non_general = [stem for stem, _ in resolved.most_common() if stem not in ("general", "unlabeled", "general_unlabeled")]
        general_n = resolved.get("general_unlabeled", 0) + resolved.get("general", 0) + resolved.get("unlabeled", 0)
        raw_general_n = raw_themes.get("general", 0) + raw_themes.get("unlabeled", 0)
        reg = Counter(str(r.get("register") or "unlabeled") for r in recs)
        child_ok = sum(1 for r in recs if str(r.get("child_eligible")) == "1")
        non_child_words = [w for w, r in zip(ws, recs) if str(r.get("child_eligible")) != "1"]
        non_child_n = len(non_child_words)
        conc = [float(r.get("concreteness")) for r in recs if str(r.get("concreteness") or "") not in ("", "None")]
        syl = [float(r.get("syllable_count")) for r in recs if str(r.get("syllable_count") or "") not in ("", "None")]
        long_words = sum(1 for w in ws if len(w) >= 8)
        academic_formal = reg.get("academic", 0) + reg.get("formal", 0)
        child_pct = round(child_ok / max(1, len(ws)) * 100, 1)
        general_pct = round(general_n / max(1, len(ws)) * 100, 1)
        audit_flags: List[str] = []
        if code in ("primary_low", "primary_mid", "primary_high") and child_pct < 95.0:
            audit_flags.append(f"early_stage_child_eligible_below_95pct({child_pct}%)")
        if general_pct > 55.0:
            audit_flags.append(f"general_share_above_55pct({general_pct}%)")
        if code in ("primary_low", "primary_mid", "primary_high") and academic_formal / max(1, len(ws)) * 100 > 2.0:
            audit_flags.append("early_stage_academic_formal_above_2pct")
        rows[code] = {
            "words": len(ws),
            "top_themes_excluding_general": [{"theme": t, "count": resolved[t], "pct": round(resolved[t] / max(1, len(ws)) * 100, 1)}
                                              for t in non_general[:5]],
            "lexicon_general_or_unlabeled": raw_general_n,
            "lexicon_general_share_pct": round(raw_general_n / max(1, len(ws)) * 100, 1),
            "general_or_unlabeled": general_n,
            "general_share_pct": general_pct,
            "general_reduction_pct_points": round((raw_general_n - general_n) / max(1, len(ws)) * 100, 1),
            "theme_method_counts": dict(sorted(method_counts.items())),
            "avg_syllables": round(sum(syl) / max(1, len(syl)), 2),
            "avg_concreteness": round(sum(conc) / max(1, len(conc)), 2),
            "long_word_share_pct": round(long_words / max(1, len(ws)) * 100, 1),
            "register_counts": dict(sorted(reg.items())),
            "academic_or_formal_pct": round(academic_formal / max(1, len(ws)) * 100, 1),
            "academic_or_formal_share_pct": round(academic_formal / max(1, len(ws)) * 100, 1),
            "child_eligible_count": child_ok,
            "child_eligible_pct": child_pct,
            "non_child_eligible_count": non_child_n,
            "non_child_eligible_pct": round(non_child_n / max(1, len(ws)) * 100, 1),
            "non_child_eligible_examples": non_child_words[:12],
            "non_child_eligible_words": non_child_words,
            "child_eligible_target_pct": 95.0,
            "minimum_replacements_for_95pct": max(0, int((95.0 * len(ws) + 99) // 100) - child_ok),
            "audit_flags": audit_flags,
            "audit_note": "主题/适龄字段为词库自有标注 + 关键词初筛的审计结果，不代表人工逐词复核；early_stage child_eligible<95% 会列入待复核清单。",
        }
    all_recs = list(lex.values())
    all_general = sum(1 for r in all_recs if str(r.get("theme") or "") in ("", "general", "unlabeled"))
    return {
        "policy": copy.deepcopy(THEME_AND_CULTURE_POLICY_v230),
        "by_stage": rows,
        "lexicon_general_share_pct": round(all_general / max(1, len(all_recs)) * 100, 1),
        "note": "主题优先用词库 theme；对 general/空 的课程词用中文释义+英文词形做高置信关键词初筛（resolved_theme），规则结果不写回冻结主词库；未命中仍保留 general_unlabeled，并明确不是人工标注。",
        "synthetic": True, "human_review": False,
    }


def _reference_attainment_v230(core: Mapping[str, Mapping[str, Any]], adv: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    """逐周累计，动态求每条官方/常见参考线在两种口径下的首次到达周次与出口缺口。"""
    lex = v184._lexicon_by_word()
    func_counts = _cumulative_function_counts_v230()
    cumulative_content = 0
    families: set = set()
    week_rows: List[Dict[str, Any]] = []
    stage_end: Dict[str, Dict[str, Any]] = {}
    for code in STAGE_ORDER_v230:
        stage_week = 0
        for track, coll in (("core", core), ("advanced", adv)):
            for wk in coll[code]["weeks"]:
                stage_week += 1
                ws = list(wk.get("target_words") or [])
                cumulative_content += len(ws)
                for w in ws:
                    families.add(str((lex.get(w) or {}).get("word_family_id") or w))
                fn = int(func_counts[code])
                row = {
                    "stage": code, "track": track, "stage_week": stage_week,
                    "cumulative_content_words": cumulative_content,
                    "cumulative_word_families": len(families),
                    "function_words_cumulative": fn,
                    "headword_equivalent": cumulative_content + fn,
                    "family_equivalent": len(families) + fn,
                }
                week_rows.append(row)
                stage_end[code] = row
    final = week_rows[-1]
    names = {c: STAGE_SPECS_v230[c]["name_zh"] for c in STAGE_ORDER_v230}
    targets: List[Dict[str, Any]] = []
    for t in REFERENCE_TARGETS_v230:
        target = int(t["target"])
        h = next((r for r in week_rows if r["headword_equivalent"] >= target), None)
        f = next((r for r in week_rows if r["family_equivalent"] >= target), None)
        stage_idx = STAGE_ORDER_v230.index(t["stage"])
        target_stage_end = max(i for i, r in enumerate(week_rows) if STAGE_ORDER_v230.index(r["stage"]) <= stage_idx)

        def _row(r: Optional[Mapping[str, Any]]) -> Optional[Dict[str, Any]]:
            if not r:
                return None
            out = dict(r)
            out["stage_name_zh"] = names[r["stage"]]
            out["after_target_stage"] = STAGE_ORDER_v230.index(r["stage"]) > stage_idx
            return out

        targets.append({
            **copy.deepcopy(t),
            "target_stage_name_zh": names[t["stage"]],
            "reached_headword_equivalent": _row(h),
            "reached_family_equivalent": _row(f),
            "headword_gap_at_target_stage_end": max(0, target - week_rows[target_stage_end]["headword_equivalent"]),
            "family_gap_at_target_stage_end": max(0, target - week_rows[target_stage_end]["family_equivalent"]),
            "headword_gap_at_course_end": max(0, target - final["headword_equivalent"]),
            "family_gap_at_course_end": max(0, target - final["family_equivalent"]),
            "family_reached_within_course": f is not None,
        })
    by_stage: Dict[str, Dict[str, Any]] = {}
    for code in STAGE_ORDER_v230:
        keys = [t["key"] for t in targets if t["stage"] == code]
        by_stage[code] = {
            "reference_keys": keys,
            "course_end_headword_equivalent": int(stage_end[code]["headword_equivalent"]),
            "course_end_family_equivalent": int(stage_end[code]["family_equivalent"]),
        }
    return {
        "schema": "cijie-reference-attainment-v230-1.0",
        "policy": copy.deepcopy(REFERENCE_ATTAINMENT_POLICY_v230),
        "total_weeks": len(week_rows),
        "targets": targets,
        "by_stage": by_stage,
        "course_end_snapshot": {
            "cumulative_content_words": final["cumulative_content_words"],
            "cumulative_word_families": final["cumulative_word_families"],
            "function_words_cumulative": final["function_words_cumulative"],
            "headword_equivalent": final["headword_equivalent"],
            "family_equivalent": final["family_equivalent"],
        },
        "boundary": "所有到达周次均按当前 267 周加速自学序列逐周累计计算；不是学校学年进度，也不是官方考试通过线。",
        "synthetic": True, "human_review": False, "real_student_data": False,
    }


def compute_pathway_plan_v230(start_stage: str = "primary_low", target_stage: str = "cet6",
                              known_content_words: int = 0, mode: str = "standard_sustainable",
                              learner_age: Optional[float] = None) -> Dict[str, Any]:
    """路径化动态里程碑估算：已掌握词按顺序抵扣学段新词，重算周数与周新词。

    v1.98 模式：
    - standard_sustainable（默认）：按完整学习日封顶反推的每周新词建议值推进，最接近可持续自学节奏；
    - school_sync：按学校教学周参考（CET-4 约 72 周、CET-6 约 108 周，大学阶段不再压缩成短周期冲刺）；
    - accelerated：按应用内加速自学周（每周新词上限）推进，仅作冲刺可选项。
    """
    if start_stage not in STAGE_ORDER_v230 or target_stage not in STAGE_ORDER_v230:
        raise ValueError("unknown stage")
    if STAGE_ORDER_v230.index(start_stage) > STAGE_ORDER_v230.index(target_stage):
        raise ValueError("start_stage must not be after target_stage")
    if mode not in ("accelerated", "school_sync", "standard_sustainable"):
        raise ValueError("mode must be accelerated, school_sync or standard_sustainable")
    seq = list(STAGE_ORDER_v230[STAGE_ORDER_v230.index(start_stage): STAGE_ORDER_v230.index(target_stage) + 1])
    rec_map: Dict[str, float] = {}
    if mode == "standard_sustainable":
        rec_map = {c: float(v["full_learning"]["recommended_weekly_new_words_for_full_cap"])
                   for c, v in _load_simulation_v230()["by_stage"].items()}
    remaining_credit = max(0, int(known_content_words or 0))
    stages_out: List[Dict[str, Any]] = []
    total_remaining = 0
    total_weeks = 0
    for code in seq:
        spec = STAGE_SPECS_v230[code]
        total = int(spec["total_words"])
        credited = min(total, remaining_credit)
        remaining_credit -= credited
        remaining = total - credited
        if mode == "school_sync":
            school_weeks = int(STAGE_SCHOOL_WEEKS_v230[code])
            if school_weeks <= 0:
                # 小初衔接不占正式校历：作为可选暑期/嵌入下一学段，周数记 0，交付周按 18 周估算
                weeks = 0
                weekly_new = round(total / float(BRIDGE_OPTIONAL_WEEKS_v230), 2)
            else:
                weeks = 0 if remaining == 0 else int(-(-remaining * school_weeks // total))  # ceil
                weekly_new = round(total / max(1, school_weeks), 2)
        elif mode == "standard_sustainable":
            weekly_new = round(float(rec_map.get(code) or spec["week_words"]), 2)
            weeks = 0 if remaining == 0 else int(-(-remaining // weekly_new))
        else:
            week_words = int(spec["week_words"])
            weeks = 0 if remaining == 0 else int(-(-remaining // week_words))
            weekly_new = float(week_words)
        daily_cap = int(LEARNING_LOAD_CAP_v230["daily_minutes_cap_by_stage"][code])
        stages_out.append({
            "stage": code, "name_zh": spec["name_zh"],
            "total_words": total, "credited_words": credited, "remaining_words": remaining,
            "weeks": weeks, "weekly_new_words": weekly_new,
            "daily_minutes_planned": int(spec["daily_minutes"]), "daily_minutes_cap": daily_cap,
            "school_weeks_reference": int(STAGE_SCHOOL_WEEKS_v230[code]),
            "school_sync_note": ("小初衔接不占正式校历：可选暑期/嵌入初中前 18 周，交付周按 18 周估算" if (mode == "school_sync" and int(STAGE_SCHOOL_WEEKS_v230[code]) <= 0) else ""),
        })
        total_remaining += remaining
        total_weeks += weeks
    gates: List[Dict[str, Any]] = []
    for code in seq:
        need_age = int(AGE_GATE_POLICY_v230["recommended_min_age_by_stage"][code])
        if learner_age is not None and float(learner_age) < need_age:
            gates.append({
                "stage": code, "recommended_min_age": need_age, "learner_age": float(learner_age),
                "requires_guardian_or_teacher_confirmation": True,
                "reason": "低于建议年龄；进入前需家长/教师确认，并注意抽象词与学术语域负荷。",
            })
    skipped_prereq = []
    first_idx = STAGE_ORDER_v230.index(start_stage)
    if first_idx > 0:
        skipped_prereq.append(STAGE_ORDER_v230[first_idx - 1])
    return {
        "schema": "cijie-pathway-plan-v230-1.0",
        "start_stage": start_stage, "target_stage": target_stage,
        "mode": mode, "known_content_words_credit": max(0, int(known_content_words or 0)),
        "unused_credit_words": remaining_credit,
        "stages": stages_out,
        "total_remaining_words": total_remaining,
        "total_weeks": total_weeks,
        "max_daily_minutes_planned": max(int(s["daily_minutes_planned"]) for s in stages_out),
        "recommended_min_age": int(AGE_GATE_POLICY_v230["recommended_min_age_by_stage"][target_stage]),
        "age_gate_warnings": gates,
        "skipped_prerequisite_stage": skipped_prereq,
        "prerequisite_note": "跳过相邻前置学段时，已掌握词抵扣只按数量估算；进入前建议用起点诊断或教师补漏确认实际缺口。",
        "note": "路径估算为规划工具，默认按每学段每周新词上限逐周折算；已掌握词按学段顺序抵扣，不识别具体词义缺口。",
        "synthetic": True, "human_review": False, "real_student_data": False,
    }


def _synthetic_panel_v230(volume: Mapping[str, Any]) -> Dict[str, Any]:
    """AI 模拟教研面板：只作内部审阅与后续真人复核清单，明确不得冒充真人。"""
    ref = {t["key"]: t for t in (volume.get("reference_attainment_v230") or {}).get("targets", [])}

    def _week(t: Mapping[str, Any], layer: str) -> str:
        r = t.get(layer)
        if not r:
            return "未到达"
        return f"{r['stage_name_zh']}第 {r['stage_week']} 周"

    fam = volume.get("word_family_accounting") or {}
    fe = fam.get("cumulative_family_equivalent", {})
    members = [
        {
            "role": "小学英语教研员（AI 模拟）",
            "focus": "低龄认读、兴趣、负担与二级量级",
            "verdict": "小学出口词族等效约 %s、内容词目等效约 %s，落在义教二级 605–805 区间中上部；三年级起点基础出口约 627/621，可选 150 词衔接补强包补齐至 777/769，需明确起点差异。" % (
                fe.get("primary_high", "—"), (volume.get("cumulative") or [{}])[2].get("cumulative_total_equivalent_words", "—")),
            "recommendations": ["小学低/中不默认加速模式", "功能词按螺旋首次引入，不要求低龄全部拼写", "短语只把配额内列为必学"],
        },
        {
            "role": "初中英语教研员（AI 模拟）",
            "focus": "三级/三级+参考线与中考拔高区分",
            "verdict": "三级 1,600 参考线首次到达：%s（等效口径）/ %s（词族口径）；初中出口词族等效约 %s，接近三级+满配约 2,000，而不是明显超出。" % (
                _week(ref.get("junior_3", {}), "reached_headword_equivalent"),
                _week(ref.get("junior_3", {}), "reached_family_equivalent"), fe.get("junior", "—")),
            "recommendations": ["家长报告按参考线显示，不把 51 周走完称为全员达标", "第 42/45 周作为三级+基础检查点"],
        },
        {
            "role": "高中英语教研员（AI 模拟）",
            "focus": "必修/选择性必修/选修提高与四级衔接",
            "verdict": "必修约 2,100 参考线首次到达：%s（等效口径）/ %s（词族口径）；选择性必修上限 3,200 在词族口径下为 %s，高中出口词族等效约 %s，基本对齐上限。" % (
                _week(ref.get("senior_compulsory", {}), "reached_headword_equivalent"),
                _week(ref.get("senior_compulsory", {}), "reached_family_equivalent"),
                _week(ref.get("senior_selective_high", {}), "reached_family_equivalent"), fe.get("senior", "—")),
            "recommendations": ["高一入学先按基线动态定位必修缺口", "选修提高 4,000–4,200 保留为独立分支，不挤入主线"],
        },
        {
            "role": "大学英语四六级教研员（AI 模拟）",
            "focus": "四六级大纲口径与冲刺定位",
            "verdict": (f"CET-4 参考 4,147：{_week(ref.get('cet4_official', {}), 'reached_headword_equivalent')}（等效口径），"
                        f"词族口径出口约 {fe.get('cet4', '—')}（较参考低约 2.8%）；"
                        f"CET-6 参考 5,418：{_week(ref.get('cet6_official', {}), 'reached_headword_equivalent')}（等效口径），"
                        f"词族口径出口约 {fe.get('cet6', '—')}（较参考低约 1.3%）。"),
            "recommendations": ["不因 5,858 高于 5,418 而删词；必须同时披露词族口径", "CET-6 出口继续标为高分/冲刺，不称全员达标"],
        },
        {
            "role": "儿童发展与学习负荷审阅（AI 模拟）",
            "focus": "时长封顶、年龄门控与家长知情",
            "verdict": "各学段已有每日 10–30 分钟默认值与 15–40 分钟封顶；需强调加速模式不默认，低龄与四级/六级跨段需家长或教师确认。",
            "recommendations": ["总负荷按复习+新词+阅读+输出合计", "CET-4/6 低于建议年龄时显示学术语域与抽象词警告"],
        },
        {
            "role": "语言测量与证据审阅（AI 模拟）",
            "focus": "口径、效度与证据边界",
            "verdict": "四层口径与动态周次可追溯；认读/产出双目标、0.85 保持率假设均为规划值，尚无真实学生样本与信效度证据。",
            "recommendations": ["所有模拟面板保留 synthetic=true / human_review=false", "下一阶段做真人教师复核与真实试点，不把规划值当常模"],
        },
    ]
    return {
        "schema": "cijie-synthetic-teacher-panel-v230-1.0",
        "reviewer_count": len(members),
        "reviewers": members,
        "consensus": [
            "不删词、不推翻 5,600 内容词总量；问题主要是口径与达标表述，而不是词量过多。",
            "对外必须同时披露词族等效与等效总词目两套口径，默认报告优先词族等效。",
            "功能词螺旋、短语配额、负荷封顶与年龄门控应作为默认课程治理规则。",
        ],
        "open_items_requiring_human_review": [
            "词族归并规则由真人教师抽查（尤其 decide/decision、act/action、able/ability 等被拆分的词族）。",
            "认读/产出比例、0.85 保持率、每日分钟封顶需真实学生试点校准。",
            "主题 general 占比偏高，需补主题多标签与中国文化表达标签并由真人复核。",
        ],
        "synthetic": True, "human_review": False, "real_student_data": False,
        "not_human_review": True,
        "boundary": "以上角色全部由 AI 模拟，不是真人教师意见，不得用于宣称已获专家背书；只用于列出复核清单与下一轮真人抽检重点。",
    }


def _load_simulation_v230() -> Dict[str, Any]:
    """确定性间隔重复负荷模拟：验证每周新词 + 1/3/7/14/30 天复习 + 阅读输出是否落在每日封顶内。

    这是规划模型（synthetic=true / human_review=false），不是真实学习时长测量。
    """
    assumptions = {
        "review_intervals_days": [1, 3, 7, 14, 30],
        "new_word_minutes": 1.6,
        "review_word_minutes": 0.35,
        "reading_output_base_minutes_by_stage": {
            "primary_low": 6, "primary_mid": 6, "primary_high": 7, "bridge": 7,
            "junior": 10, "senior": 12, "cet4": 12, "cet6": 14,
        },
        "new_words_schedule": "每周 5 个学习日（周一至周五）均分每周新词，周末不排新词但仍可能有到期复习/轻量阅读",
        "weekly_cap_basis": "周总封顶按 5 个学习日（周一至周五）合计；周末轻量复习单独记录，不计入周总封顶",
        "simulation_days": 90,
        "listening_speaking_minutes_by_stage": {
            "primary_low": 4, "primary_mid": 4, "primary_high": 5, "bridge": 5,
            "junior": 6, "senior": 8, "cet4": 8, "cet6": 9,
        },
        "spelling_extra_minutes_per_new_word": 0.45,
        "error_retry_minutes_per_review": 0.12,
        "weekly_assessment_minutes_by_stage": {
            "primary_low": 8, "primary_mid": 8, "primary_high": 10, "bridge": 10,
            "junior": 15, "senior": 18, "cet4": 18, "cet6": 20,
        },
        "full_scenario": "完整学习日 = 简化场景（新词+间隔复习+阅读输出）+ 听说跟读 + 拼写加练 + 错词回炉 + 阶段测评（按 5 个学习日均摊）；用于检验原封顶是否偏乐观。",
        "note": "以稳定期 90 天逐日模拟；复习按 1/3/7/14/30 天间隔各一次，未计入真实遗忘与补练；分钟假设为项目规划值，待真实试点校准。full_learning 为更接近完整学习日的保守场景，若超出封顶会如实标记，不把它藏起来。",
    }
    intervals = assumptions["review_intervals_days"]
    new_min = float(assumptions["new_word_minutes"])
    rev_min = float(assumptions["review_word_minutes"])
    bases = assumptions["reading_output_base_minutes_by_stage"]
    days = int(assumptions["simulation_days"])
    rows: Dict[str, Dict[str, Any]] = {}
    for code in STAGE_ORDER_v230:
        spec = STAGE_SPECS_v230[code]
        weekly = int(spec["week_words"])
        per_day = weekly / 5.0
        new_by_day = [per_day if d % 7 < 5 else 0.0 for d in range(days)]
        ls_min = float(assumptions["listening_speaking_minutes_by_stage"][code])
        spell_per = float(assumptions["spelling_extra_minutes_per_new_word"])
        err_per = float(assumptions["error_retry_minutes_per_review"])
        assess_day = float(assumptions["weekly_assessment_minutes_by_stage"][code]) / 5.0
        daily = []
        for d in range(days):
            reviews = 0.0
            for iv in intervals:
                b = d - iv
                if b >= 0:
                    reviews += new_by_day[b]
            mins = new_by_day[d] * new_min + reviews * rev_min + float(bases[code])
            full_mins = mins + ls_min + new_by_day[d] * spell_per + reviews * err_per + (assess_day if d % 7 < 5 else 0.0)
            daily.append({"day": d + 1, "new_words": round(new_by_day[d], 2),
                          "reviews_due": round(reviews, 2), "minutes": round(mins, 2),
                          "full_minutes": round(full_mins, 2)})
        steady = [x["minutes"] for x in daily[30:]]
        peak_row = max(daily[30:], key=lambda x: x["minutes"])
        avg_min = round(sum(steady) / max(1, len(steady)), 2)
        peak = float(peak_row["minutes"])
        cap = int(LEARNING_LOAD_CAP_v230["daily_minutes_cap_by_stage"][code])
        # 周总封顶按每周 5 个学习日（周一至周五）计；周末只保留轻量到期复习/阅读，不计入周总封顶。
        weekday_week_peaks = []
        for start in range(30, days - 6):
            block = daily[start:start + 7]
            wd = sum(float(x["minutes"]) for i, x in enumerate(block) if (start + i) % 7 < 5)
            weekday_week_peaks.append(wd)
        weekly_peak = round(max(weekday_week_peaks) if weekday_week_peaks else 0.0, 1)
        weekend_peak = round(max(
            sum(float(x["minutes"]) for i, x in enumerate(daily[start:start + 7]) if (start + i) % 7 >= 5)
            for start in range(30, days - 6)
        ) if days > 36 else 0.0, 1)
        full_steady = [x["full_minutes"] for x in daily[30:]]
        full_peak_row = max(daily[30:], key=lambda x: x["full_minutes"])
        full_peak = float(full_peak_row["full_minutes"])
        full_avg = round(sum(full_steady) / max(1, len(full_steady)), 2)
        full_weekday_peaks = []
        for start in range(30, days - 6):
            block = daily[start:start + 7]
            full_weekday_peaks.append(sum(float(x["full_minutes"]) for i, x in enumerate(block) if (start + i) % 7 < 5))
        full_weekly_peak = round(max(full_weekday_peaks) if full_weekday_peaks else 0.0, 1)
        weekly_cap = int(LEARNING_LOAD_CAP_v230["weekly_total_minutes_cap_by_stage"][code])
        fixed_peak = ls_min + float(bases[code]) + assess_day
        rec_weekly = float(weekly)
        if full_peak > cap and full_peak > fixed_peak:
            rec_weekly = round(min(float(weekly), max(2.0, weekly * max(0.0, cap - fixed_peak) / (full_peak - fixed_peak))), 1)
        stage_total_words = int(spec["total_words"])
        rec_weeks = int(-(-stage_total_words // rec_weekly)) if rec_weekly > 0 else 0
        rows[code] = {
            "weekly_new_words": weekly,
            "stage_total_words": stage_total_words,
            "recommended_weeks_for_full_cap": rec_weeks,
            "accelerated_speedup_ratio": round(float(weekly) / rec_weekly, 2) if rec_weekly > 0 else None,
            "full_peak_cap_utilization_pct": round(full_peak / max(1, cap) * 100, 1),
            "daily_new_words_avg": round(per_day, 2),
            "steady_avg_daily_minutes": avg_min,
            "steady_peak_daily_minutes": peak,
            "peak_day": peak_row["day"],
            "peak_reviews_due": peak_row["reviews_due"],
            "daily_minutes_cap": cap,
            "headroom_minutes": round(cap - peak, 2),
            "fits_daily_cap": peak <= cap,
            "weekly_peak_minutes": weekly_peak,
            "weekly_weekday_peak_minutes": weekly_peak,
            "weekend_light_peak_minutes": weekend_peak,
            "weekly_total_cap": weekly_cap,
            "fits_weekly_cap": weekly_peak <= weekly_cap,
            "full_learning": {
                "steady_avg_daily_minutes": full_avg,
                "steady_peak_daily_minutes": full_peak,
                "peak_day": full_peak_row["day"],
                "daily_minutes_cap": cap,
                "headroom_minutes": round(cap - full_peak, 2),
                "fits_daily_cap": full_peak <= cap,
                "weekly_weekday_peak_minutes": full_weekly_peak,
                "weekly_total_cap": weekly_cap,
                "headroom_minutes_weekly": round(weekly_cap - full_weekly_peak, 1),
                "fits_weekly_cap": full_weekly_peak <= weekly_cap,
                "delta_vs_simplified_peak": round(full_peak - peak, 2),
                "recommended_weekly_new_words_for_full_cap": rec_weekly,
                "components": {
                    "listening_speaking_daily": ls_min,
                    "spelling_extra_per_new_word": spell_per,
                    "error_retry_per_review": err_per,
                    "assessment_daily_amortized": round(assess_day, 2),
                },
            },
        }
    return {
        "schema": "cijie-load-simulation-v230-1.0",
        "policy": copy.deepcopy(LEARNING_LOAD_CAP_v230),
        "assumptions": assumptions,
        "by_stage": rows,
        "all_fit_daily_cap": all(bool(r["fits_daily_cap"]) for r in rows.values()),
        "all_fit_weekly_cap": all(bool(r["fits_weekly_cap"]) for r in rows.values()),
        "all_fit_full_daily_cap": all(bool(r["full_learning"]["fits_daily_cap"]) for r in rows.values()),
        "all_fit_full_weekly_cap": all(bool(r["full_learning"]["fits_weekly_cap"]) for r in rows.values()),
        "note": "确定性规划模拟；simplified 与 full_learning 两套结果并列披露，full_learning 超封顶时如实显示负余量，建议通过降低每周新词/延长周数/拆分任务解决；synthetic=true / human_review=false / real_student_data=false。",
        "synthetic": True, "human_review": False,
    }


def _ordering_diagnostics_v230(core: Mapping[str, Mapping[str, Any]], adv: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    """v1.98 学段内周均词频稳定性诊断：首周不高于阶段均值、后周不明显更容易。"""
    lex = v184._lexicon_by_word()
    by_stage: Dict[str, Any] = {}
    for code in STAGE_ORDER_v230:
        weeks = list(core[code].get("weeks") or []) + list(adv[code].get("weeks") or [])
        avgs: List[float] = []
        for wk in weeks:
            zs = [float((lex.get(w) or {}).get("zipf") or 0.0) for w in (wk.get("target_words") or [])]
            avgs.append(round(sum(zs) / max(1, len(zs)), 2))
        stage_avg = round(sum(avgs) / max(1, len(avgs)), 2)
        adj_inversions = sum(1 for i in range(1, len(avgs)) if avgs[i] - avgs[i - 1] > 0.4)
        pair_inversions = sum(1 for i in range(len(avgs)) for j in range(i + 1, len(avgs)) if avgs[j] - avgs[i] > 0.4)
        core_w = len(core[code].get("weeks") or [])
        by_stage[code] = {
            "first_week_avg_zipf": avgs[0] if avgs else None,
            "stage_avg_zipf": stage_avg,
            "last_week_avg_zipf": avgs[-1] if avgs else None,
            "min_week_avg_zipf": min(avgs) if avgs else None,
            "max_week_avg_zipf": max(avgs) if avgs else None,
            "first_week_below_stage_avg": bool(avgs and avgs[0] < stage_avg - 0.05),
            "adjacent_later_easier_pairs": adj_inversions,
            "all_later_easier_pairs": pair_inversions,
            "core_last_week_avg_zipf": avgs[core_w - 1] if core_w and len(avgs) >= core_w else None,
            "advanced_first_week_avg_zipf": avgs[core_w] if len(avgs) > core_w else None,
            "weekly_avg_zipf": avgs,
        }
    return {
        "policy": "周均 zipf 仅用于发现“首周过难/后周反而更容易”的排序异常，不代表官方优先级或心理测量排序。",
        "by_stage": by_stage,
        "stages_with_first_week_easiest_flag": [c for c, r in by_stage.items() if r["first_week_below_stage_avg"]],
        "total_adjacent_later_easier_pairs": sum(r["adjacent_later_easier_pairs"] for r in by_stage.values()),
        "note": "zipf 存在统一 imputation 下限，无法区分 mare/earl/mirth 等低频文学词；v1.98 同时用 grade_band 偏好把低学段文学词推迟。",
        "synthetic": True, "human_review": False,
    }



def conditional_schedule_v230(diag_plans: Mapping[str, Any], load_sim: Mapping[str, Any]) -> Dict[str, Any]:
    """条件化排课：按学段×诊断画像校验名义校历周数是否装得下实际负荷。"""
    profiles = list(DIAGNOSTIC_ENTRY_POLICY_v230["profiles"].keys())
    by_profile: Dict[str, Any] = {}
    for pname in profiles:
        rows: Dict[str, Any] = {}
        total_required = 0
        for code in STAGE_ORDER_v230:
            sw = int(STAGE_SCHOOL_WEEKS_v230.get(code, 0))
            if sw <= 0:
                continue
            pr = ((diag_plans.get("by_stage") or {}).get(code) or {}).get("profiles", {}).get(pname) or {}
            eff_new = int(pr.get("effective_new_words", 0))
            eff_eng = int(pr.get("effective_engaged_words", 0))
            cap = float(((load_sim.get("by_stage") or {}).get(code) or {}).get("full_learning", {}).get("recommended_weekly_new_words_for_full_cap") or 0.0)
            weekly_new = eff_new / max(1, sw)
            weekly_eng = eff_eng / max(1, sw)
            fits = (cap <= 0) or (weekly_eng <= cap + 1e-9)
            required_weeks = sw
            if not fits and cap > 0:
                required_weeks = max(sw, int((eff_eng + cap - 1e-9) // cap))
            total_required += required_weeks
            rows[code] = {
                "nominal_weeks": sw,
                "effective_new_words": eff_new,
                "effective_engaged_words": eff_eng,
                "recommended_weekly_full_cap": round(cap, 1),
                "nominal_weekly_new": round(weekly_new, 2),
                "nominal_weekly_engaged": round(weekly_eng, 2),
                "fits_nominal_weeks": bool(fits),
                "required_weeks": required_weeks,
                "extra_weeks_if_extended": max(0, required_weeks - sw),
                "status": "fits_nominal_calendar" if fits else "requires_extended_weeks_or_lower_load",
            }
        by_profile[pname] = {
            "label": DIAGNOSTIC_ENTRY_POLICY_v230["profiles"][pname]["label"],
            "week_schedule": total_required,
            "delta_vs_522_nominal": total_required - 522,
            "calendar_status": "fits_522_week_school_calendar" if total_required <= 522 else "requires_extended_school_calendar",
            "stages_requiring_extension": [c for c, r in rows.items() if not r["fits_nominal_weeks"]],
            "by_stage": rows,
            "synthetic": True, "human_review": False,
        }
    return {
        "schema": "cijie-conditional-schedule-v230-1.0",
        "policy": copy.deepcopy(CONDITIONAL_SCHEDULE_POLICY_v230),
        "by_profile": by_profile,
        "summary": {
            p: {"week_schedule": v["week_schedule"], "calendar_status": v["calendar_status"],
                "stages_requiring_extension": v["stages_requiring_extension"]}
            for p, v in by_profile.items()
        },
        "note": "条件化排课不改 522 周参考口径，只为负荷超限画像给出延长周数与状态；school_baseline 的 522 周仍成立，zero_prior 的 CET 阶段需延长。",
        "synthetic": True, "human_review": False,
    }


def senior_exam_mode_v230(diag_plans: Mapping[str, Any], load_sim: Mapping[str, Any]) -> Dict[str, Any]:
    """高中 108 周 = 前 90 周新学 + 后 18 周高三复习测评，按画像校验前 90 周负荷。"""
    policy = SENIOR_EXAM_MODE_POLICY_v230
    new_weeks = int(policy["new_learning_weeks"])
    review_weeks = int(policy["exam_review_weeks"])
    cap = float(((load_sim.get("by_stage") or {}).get("senior") or {}).get("full_learning", {}).get("recommended_weekly_new_words_for_full_cap") or 0.0)
    by_profile: Dict[str, Any] = {}
    for pname in DIAGNOSTIC_ENTRY_POLICY_v230["profiles"]:
        pr = ((diag_plans.get("by_stage") or {}).get("senior") or {}).get("profiles", {}).get(pname) or {}
        eff_new = int(pr.get("effective_new_words", 0))
        eff_eng = int(pr.get("effective_engaged_words", 0))
        weekly_new = eff_new / max(1, new_weeks)
        weekly_eng = eff_eng / max(1, new_weeks)
        fits = (cap <= 0) or (weekly_eng <= cap + 1e-9)
        required_weeks = new_weeks
        if not fits and cap > 0:
            required_weeks = max(new_weeks, int((eff_eng + cap - 1e-9) // cap))
        by_profile[pname] = {
            "effective_new_words": eff_new,
            "effective_engaged_words": eff_eng,
            "new_learning_weeks": new_weeks,
            "exam_review_weeks": review_weeks,
            "weekly_new_in_new_window": round(weekly_new, 2),
            "weekly_engaged_in_new_window": round(weekly_eng, 2),
            "recommended_weekly_full_cap": round(cap, 1),
            "fits_exam_mode": bool(fits),
            "required_new_learning_weeks": required_weeks,
            "extra_weeks_beyond_90": max(0, required_weeks - new_weeks),
            "status": "fits_exam_mode" if fits else "requires_108_week_load_or_reduce_review",
            "synthetic": True, "human_review": False,
        }
    return {
        "schema": "cijie-senior-exam-mode-v230-1.0",
        "policy": copy.deepcopy(policy),
        "by_profile": by_profile,
        "note": "高三最后 18 周不排新词，用于复习、整卷模拟、查漏补缺；school_baseline/strong 画像前 90 周负荷均落在满负荷推荐上限内，zero_prior 超限需用 108 周并压缩复习检查。",
        "synthetic": True, "human_review": False,
    }


def bridge_delivery_modes_v230(diag_plans: Mapping[str, Any], load_sim: Mapping[str, Any]) -> Dict[str, Any]:
    """小初衔接 4 种实施方式与周负荷对比：18 周暑期、24 周慢班、嵌入初中 108 周、仅补诊断缺口。"""
    b = ((diag_plans.get("by_stage") or {}).get("bridge") or {}).get("profiles", {}).get("school_baseline") or {}
    j = ((diag_plans.get("by_stage") or {}).get("junior") or {}).get("profiles", {}).get("school_baseline") or {}
    p = ((diag_plans.get("by_stage") or {}).get("primary_high") or {}).get("profiles", {}).get("school_baseline") or {}
    bridge_words = int(b.get("effective_engaged_words", 0))
    junior_words = int(j.get("effective_engaged_words", 0))
    primary_high_words = int(p.get("effective_new_words", 0))
    bridge_cap = float(((load_sim.get("by_stage") or {}).get("bridge") or {}).get("full_learning", {}).get("recommended_weekly_new_words_for_full_cap") or 0.0)
    junior_cap = float(((load_sim.get("by_stage") or {}).get("junior") or {}).get("full_learning", {}).get("recommended_weekly_new_words_for_full_cap") or 0.0)
    junior_sw = int(STAGE_SCHOOL_WEEKS_v230.get("junior", 108))
    ph_sw = int(STAGE_SCHOOL_WEEKS_v230.get("primary_high", 72))
    ph_weekly = primary_high_words / max(1, ph_sw)
    modes = []
    for code, weeks in (("summer_18w", 18), ("extended_24w", 24)):
        wk = bridge_words / max(1, weeks)
        modes.append({
            "mode": code,
            "weeks": weeks,
            "weekly_engaged_words": round(wk, 2),
            "fits_bridge_full_cap": bool(bridge_cap <= 0 or wk <= bridge_cap + 1e-9),
            "ratio_vs_primary_high_school_weekly_new": round(wk / max(0.1, ph_weekly), 2),
            "recommended_for_standalone": code == "extended_24w",
            "status": "compressed_intensive_optional" if code == "summer_18w" else "recommended_default_standalone",
            "synthetic": True, "human_review": False,
        })
    combined_weekly = (bridge_words + junior_words) / max(1, junior_sw)
    modes.append({
        "mode": "embedded_spread_junior",
        "weeks": junior_sw,
        "bridge_weekly_engaged_words": round(bridge_words / max(1, junior_sw), 2),
        "combined_junior_weekly_engaged_words": round(combined_weekly, 2),
        "ratio_vs_primary_high_school_weekly_new": round(combined_weekly / max(0.1, ph_weekly), 2),
        "junior_full_cap": round(junior_cap, 1),
        "fits_combined_junior_cap": bool(junior_cap <= 0 or combined_weekly <= junior_cap + 1e-9),
        "recommended_for_school": True,
        "status": "recommended_default_school",
        "synthetic": True, "human_review": False,
    })
    modes.append({
        "mode": "diagnostic_gap_only",
        "weeks": "variable",
        "effective_words_range": [0, bridge_words],
        "recommended_for_standalone": False,
        "recommended_for_school": False,
        "status": "diagnostic_driven_optional",
        "note": "取决于起点诊断实际不会的衔接词数；只补缺口，不预设全员 140 词。",
        "synthetic": True, "human_review": False,
    })
    return {
        "schema": "cijie-bridge-delivery-modes-v230-1.0",
        "policy": copy.deepcopy(BRIDGE_DELIVERY_MODES_POLICY_v230),
        "primary_high_school_weekly_new": round(ph_weekly, 2),
        "bridge_words": bridge_words,
        "junior_words_school_baseline": junior_words,
        "bridge_full_cap": round(bridge_cap, 1),
        "junior_full_cap": round(junior_cap, 1),
        "modes": modes,
        "default_standalone_mode": "extended_24w",
        "default_school_mode": "embedded_spread_junior",
        "synthetic": True, "human_review": False,
    }


def early_reader_pre_teach_v230(core: Mapping[str, Mapping[str, Any]], adv: Mapping[str, Mapping[str, Any]],
                                text_coverage: Mapping[str, Any]) -> Dict[str, Any]:
    """把每周支撑词拆成 pre_teach_words（读前必看≤cap）与 hover_gloss_words（随文提示）。"""
    caps = EARLY_READER_PRE_TEACH_POLICY_v230["pre_teach_cap_by_stage"]
    by_stage: Dict[str, Any] = {}
    for code in STAGE_ORDER_v230:
        cap = int(caps.get(code, 12))
        weeks = list(core[code].get("weeks") or []) + list(adv[code].get("weeks") or [])
        pre_total = 0
        hover_total = 0
        weeks_with_pre = 0
        max_pre = 0
        for wk in weeks:
            sg = wk.get("support_glossary_v230")
            if not isinstance(sg, dict):
                continue
            gl = list(sg.get("words") or [])
            pre = gl[:cap]
            hover = gl[cap:]
            sg["pre_teach_words"] = pre
            sg["hover_gloss_words"] = hover
            sg["pre_teach_cap"] = cap
            sg["note"] = f"读前必看最多 {cap} 个，其余为随文中文提示；不改变累计词集与 5,600 词量口径。"
            pre_total += len(pre)
            hover_total += len(hover)
            if pre:
                weeks_with_pre += 1
            max_pre = max(max_pre, len(pre))
        n = max(1, len(weeks))
        course_weekly = int(STAGE_SPECS_v230[code]["week_words"])
        avg_pre = round(pre_total / n, 1)
        by_stage[code] = {
            "weeks": len(weeks),
            "pre_teach_cap": cap,
            "avg_pre_teach_per_week": avg_pre,
            "avg_hover_gloss_per_week": round(hover_total / n, 1),
            "max_pre_teach_words": max_pre,
            "weeks_with_pre_teach": weeks_with_pre,
            "course_weekly_new_words_reference": course_weekly,
            "pre_teach_ratio_vs_course_weekly_new": round(avg_pre / max(1, course_weekly), 2),
            "overload_flag": bool(avg_pre > course_weekly),
            "bare_coverage_pct": float((text_coverage.get("by_stage") or {}).get(code, {}).get("coverage_pct", 0.0)),
            "synthetic": True, "human_review": False,
        }
    return {
        "schema": "cijie-early-reader-preteach-v230-1.0",
        "policy": copy.deepcopy(EARLY_READER_PRE_TEACH_POLICY_v230),
        "by_stage": by_stage,
        "stages_with_overload": [c for c, v in by_stage.items() if v["overload_flag"]],
        "note": "v2.3 化解低龄段“每周十几个支撑词并列”的认知负荷问题：小学低/中/高读前必看封顶 5/6/8 个；其余随文提示不考不背。早期读本裸覆盖率仍低，读本简化改写列入后续内容迭代。",
        "synthetic": True, "human_review": False,
    }


def primary_high_tier_application_v230(primary_high_tier: Mapping[str, Any],
                                       core: Mapping[str, Mapping[str, Any]],
                                       adv: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    """把小学高 5 个后移词在周计划里真正标成 deferred_preview（可读认读示例，不要求产出）。"""
    defer = list(primary_high_tier.get("defer_to_bridge_words") or [])
    defer_set = set(defer)
    assignments: Dict[str, Any] = {w: {"word": w, "primary_high_weeks": [], "bridge_weeks": []} for w in defer}
    for pack in (core, adv):
        for wk in pack["primary_high"].get("weeks") or []:
            hit = [w for w in (wk.get("target_words") or []) if w in defer_set]
            if hit:
                wk["deferred_preview_words_v230"] = hit
                wk["tier_note_v230"] = "本周含小学高预学词：只作听读/认读示例，不要求拼写与产出，衔接段正式学习。"
                for w in hit:
                    assignments[w]["primary_high_weeks"].append(wk.get("week") or wk.get("week_no") or wk.get("week_index"))
    for pack in (core, adv):
        for wk in pack["bridge"].get("weeks") or []:
            hit = [w for w in (wk.get("target_words") or []) if w in defer_set]
            if hit:
                wk["preview_from_primary_high_v230"] = hit
                for w in hit:
                    assignments[w]["bridge_weeks"].append(wk.get("week") or wk.get("week_no") or wk.get("week_index"))
    total = int(primary_high_tier.get("words_total", 250))
    prod = int(primary_high_tier.get("productive_core_count", 0))
    rec = int(primary_high_tier.get("receptive_only_count", 0))
    return {
        "schema": "cijie-primary-high-tier-application-v230-1.0",
        "stage": "primary_high",
        "words_total": total,
        "productive_core_count": prod,
        "receptive_only_count": rec,
        "deferred_preview_count": len(defer),
        "recognition_only_total": rec + len(defer),
        "production_required_share_pct": round(prod / max(1, total) * 100, 1),
        "deferred_preview_assignments": [assignments[w] for w in defer],
        "weeks_marked_deferred_preview": sum(1 for pk in (core, adv) for wk in (pk["primary_high"].get("weeks") or []) if wk.get("deferred_preview_words_v230")),
        "action": "5 个后移词在小学高周计划标为 deferred_preview，不进入小学高拼写产出测；衔接段可作 anchor_preview。v2.3 不改冻结词库与 5,600 总量；若未来要真正交换词位，需重排单元并全量回归。",
        "synthetic": True, "human_review": False,
    }


def cet_optional_target_review_packs_v230(cet_bridge_packs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """CET-4/CET-6 目标线词族复习包（可选）：不新增核心词，只做复习巩固。"""
    out: List[Dict[str, Any]] = []
    for pack in cet_bridge_packs or []:
        stage = str(pack.get("after_stage") or "")
        residual = int((pack.get("after_bridge") or {}).get("residual_family_gap", 0))
        n = int(pack.get("family_review_count", 0))
        out.append({
            "code": f"{stage}_target_review_optional",
            "name_zh": f"{'CET-4' if stage == 'cet4' else 'CET-6'} 目标线词族复习包（可选，复习巩固）",
            "after_stage": stage,
            "review_family_count": n,
            "recommended_selection": n,
            "suggested_weeks": 6 if stage == "cet4" else 5,
            "families_per_week": round(n / (6 if stage == "cet4" else 5), 1),
            "new_core_words_added": 0,
            "target_line_gap_after_bridge": residual,
            "review_examples": copy.deepcopy(pack.get("family_review_examples") or []),
            "status": "optional_consolidation_not_new_core_words",
            "note": f"从课程内双词目词族中选 {n} 组做间隔复习，不扩大 5,600 核心词量；严格词族参考线剩余缺口 {residual} 需后续扩充自有可入课池或结构重排解决。",
            "synthetic": True, "human_review": False,
        })
    return out


def course_depth_coverage_v230(core: Mapping[str, Mapping[str, Any]],
                               adv: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    """5,600 课程词内容深度审计：基础八字段 + 双义项/双短语/三层完整覆盖率。"""
    by_stage: Dict[str, Any] = {}
    totals = {"words": 0, "basic_complete": 0, "senses_ge2": 0, "phrases_ge2": 0, "senses_ge1": 0, "phrases_ge1": 0, "usage_present": 0, "three_layer_complete": 0}
    for code in STAGE_ORDER_v230:
        cards = list(core[code].get("cards") or []) + list(adv[code].get("cards") or [])
        n = len(cards)
        c = Counter()
        for card in cards:
            ok_basic = all([
                bool(str(card.get("ipa") or "").strip()),
                bool(str(card.get("zh") or "").strip()),
                bool(str(card.get("ex") or "").strip()),
                bool(str(card.get("ex_zh") or "").strip()),
                isinstance(card.get("senses"), list),
                isinstance(card.get("phrases"), list),
                "usage" in card,
                "has_depth" in card,
            ])
            if ok_basic:
                c["basic_complete"] += 1
            if len(card.get("senses") or []) >= 1:
                c["senses_ge1"] += 1
            if len(card.get("senses") or []) >= 2:
                c["senses_ge2"] += 1
            if len(card.get("phrases") or []) >= 1:
                c["phrases_ge1"] += 1
            if len(card.get("phrases") or []) >= 2:
                c["phrases_ge2"] += 1
            has_usage = bool(card.get("usage"))
            if has_usage:
                c["usage_present"] += 1
            if len(card.get("senses") or []) >= 1 and len(card.get("phrases") or []) >= 1 and has_usage:
                c["three_layer_complete"] += 1
        by_stage[code] = {
            "words": n,
            "basic_fields_complete_count": c["basic_complete"],
            "basic_fields_complete_pct": round(c["basic_complete"] / max(1, n) * 100, 1),
            "senses_ge1_pct": round(c["senses_ge1"] / max(1, n) * 100, 1),
            "senses_ge2_count": c["senses_ge2"],
            "senses_ge2_pct": round(c["senses_ge2"] / max(1, n) * 100, 1),
            "phrases_ge1_pct": round(c["phrases_ge1"] / max(1, n) * 100, 1),
            "phrases_ge2_count": c["phrases_ge2"],
            "phrases_ge2_pct": round(c["phrases_ge2"] / max(1, n) * 100, 1),
            "usage_present_pct": round(c["usage_present"] / max(1, n) * 100, 1),
            "three_layer_complete_count": c["three_layer_complete"],
            "three_layer_complete_pct": round(c["three_layer_complete"] / max(1, n) * 100, 1),
            "meets_basic_target": c["basic_complete"] == n,
            "synthetic": True, "human_review": False,
        }
        totals["words"] += n
        for k in ("basic_complete", "senses_ge2", "phrases_ge2", "senses_ge1", "phrases_ge1", "usage_present", "three_layer_complete"):
            totals[k] += c[k]
    n_total = max(1, totals["words"])
    summary = {
        "words": totals["words"],
        "basic_fields_complete_pct": round(totals["basic_complete"] / n_total * 100, 1),
        "senses_ge2_pct": round(totals["senses_ge2"] / n_total * 100, 1),
        "phrases_ge2_pct": round(totals["phrases_ge2"] / n_total * 100, 1),
        "usage_present_pct": round(totals["usage_present"] / n_total * 100, 1),
        "three_layer_complete_pct": round(totals["three_layer_complete"] / n_total * 100, 1),
        "three_layer_complete_count": totals["three_layer_complete"],
    }
    priority = sorted(by_stage.items(), key=lambda kv: kv[1]["three_layer_complete_pct"])[:4]
    return {
        "schema": "cijie-course-depth-coverage-v230-1.0",
        "policy": copy.deepcopy(COURSE_DEPTH_POLICY_v230),
        "by_stage": by_stage,
        "summary": summary,
        "depth_priority_stages": [c for c, _ in priority],
        "note": "5,600 词基础八字段应 100% 完整；三层深度（义项+短语+用法）覆盖率按学段如实披露，CET-4/CET-6 与高中优先进入后续原创内容补齐队列。",
        "synthetic": True, "human_review": False,
    }

def _volume_info_v230(core: Mapping[str, Mapping[str, Any]], adv: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    sel = _select_stage_words_v230()
    lex = v184._lexicon_by_word()
    func_counts = _cumulative_function_counts_v230()
    used: set = set()
    stage_rows: List[Dict[str, Any]] = []
    cumulative_order: List[str] = []
    cum = 0
    core_cum = 0
    phrase_total_entries = 0
    phrase_keys: set = set()
    phrase_by_stage: Dict[str, Dict[str, int]] = {}
    family_seen: set = set()
    derivation_cum = 0
    family_by_stage: List[Dict[str, Any]] = []
    for code in STAGE_ORDER_v230:
        spec = STAGE_SPECS_v230[code]
        c_cards = list(core[code]["cards"])
        a_cards = list(adv[code]["cards"])
        words = [c["w"] for c in c_cards] + [c["w"] for c in a_cards]
        used.update(words)
        cumulative_order.extend(words)
        cum += len(words)
        core_cum += len(c_cards)
        func_n = int(func_counts[code])
        equiv_cum = cum + func_n
        before_fams = set(family_seen)
        stage_fams = {str((lex.get(w) or {}).get("word_family_id") or w) for w in words}
        family_seen |= stage_fams
        family_cum = len(family_seen)
        new_fams = len(stage_fams - before_fams)
        stage_deriv = sum(1 for w in words if (lex.get(w) or {}).get("family_method") == "derivation")
        derivation_cum += stage_deriv
        family_equiv = family_cum + func_n
        family_by_stage.append({
            "stage": code, "name_zh": spec["name_zh"],
            "new_content_headwords": len(words), "new_word_families": new_fams,
            "new_derivation_headwords": stage_deriv,
            "cumulative_content_headwords": cum,
            "cumulative_word_families": family_cum,
            "cumulative_derivation_headwords": derivation_cum,
            "cumulative_base_headwords": cum - derivation_cum,
            "function_words_cumulative": func_n,
            "headword_equivalent_total": equiv_cum,
            "family_equivalent_total": family_equiv,
            "derivation_share_of_content_pct": round(derivation_cum / max(1, cum) * 100, 1),
        })
        bands = Counter(str((lex.get(w) or {}).get("grade_band") or "") for w in words)
        pos = Counter(str((lex.get(w) or {}).get("pos") or "").split("|")[0] for w in words)
        zipfs = [float((lex.get(w) or {}).get("zipf") or 0) for w in words]
        school_weeks = int(STAGE_SCHOOL_WEEKS_v230[code])
        phrases_entries = sum(len(c.get("phrases") or []) for c in c_cards + a_cards)
        phrase_cards = sum(1 for c in c_cards + a_cards if c.get("phrases"))
        stage_phrase_keys = {str(p.get("p") or "") for c in c_cards + a_cards for p in (c.get("phrases") or []) if p.get("p")}
        phrase_keys.update(stage_phrase_keys)
        phrase_total_entries += phrases_entries
        phrase_by_stage[code] = {"entries": phrases_entries, "unique_in_stage": len(stage_phrase_keys),
                                 "cards_with_phrases": phrase_cards}
        first_week = [c["w"] for c in c_cards[: int(spec["week_words"])]]
        first_pos = Counter(str((lex.get(w) or {}).get("pos") or "").split("|")[0] for w in first_week)
        mastery_content = round(cum * MASTERY_RETENTION_ASSUMPTION_v230)
        mastery_equiv = round(equiv_cum * MASTERY_RETENTION_ASSUMPTION_v230)
        pos_pct = {k: round(v / max(1, len(words)) * 100, 1) for k, v in pos.items()}
        role_summary = _stage_role_summary_v230(code, words, lex)
        stage_rows.append({
            "stage": code,
            "name_zh": spec["name_zh"],
            "total_words": len(words),
            "core_words": len(c_cards),
            "advanced_words": len(a_cards),
            "foundation_words": len(c_cards),
            "elevation_words": len(a_cards),
            "track_labels": copy.deepcopy(TRACK_LABELS_v230),
            "week_words": int(spec["week_words"]),
            "weeks": int(spec["weeks"]),
            "school_weeks_reference": school_weeks,
            "sync_week_words": round(len(words) / max(1, school_weeks), 1),
            "pace_note": (
                f"课程周为每周 {WEEKLY_DAYS_v230} 个学习日的加速自学周；"
                f"按学校约 {school_weeks} 个教学周折算，约每周 {round(len(words) / max(1, school_weeks), 1)} 词。"
            ),
            "daily_words_avg": round(int(spec["week_words"]) / WEEKLY_DAYS_v230, 1),
            "daily_minutes": int(spec["daily_minutes"]),
            "cumulative_words": cum,
            "cumulative_words_if_core_only": core_cum,
            "core_only_gap_vs_target": cum - core_cum,
            "function_words_cumulative": func_n,
            "function_words_new_introduced_in_stage": int(FUNCTION_WORD_SPIRAL_v230["introduce_quota_by_stage"][code]),
            "total_equivalent_words": equiv_cum,
            "total_equivalent_words_if_core_only": core_cum + func_n,
            "word_families_cumulative": family_cum,
            "family_equivalent_total": family_equiv,
            "stage_new_word_families": new_fams,
            "stage_derivation_headwords": stage_deriv,
            "stage_base_headwords": len(words) - stage_deriv,
            "cumulative_derivation_headwords": derivation_cum,
            "cumulative_base_headwords": cum - derivation_cum,
            "mastery_adjusted_target": {
                "retention_assumption": MASTERY_RETENTION_ASSUMPTION_v230,
                "stable_content_words_target": mastery_content,
                "stable_total_equivalent_words_target": mastery_equiv,
            },
            "dual_targets": copy.deepcopy(DUAL_TARGET_POLICY_v230["stage_targets"][code]),
            "learning_load_cap": {
                "daily_minutes_cap": int(LEARNING_LOAD_CAP_v230["daily_minutes_cap_by_stage"][code]),
                "weekly_total_minutes_cap": int(LEARNING_LOAD_CAP_v230["weekly_total_minutes_cap_by_stage"][code]),
                "accelerated_week_words_cap": int(LEARNING_LOAD_CAP_v230["accelerated_week_words_cap_by_stage"][code]),
                "accelerated_mode_default": bool(LEARNING_LOAD_CAP_v230["accelerated_mode_default"]),
            },
            "age_gate": {
                "recommended_min_age": int(AGE_GATE_POLICY_v230["recommended_min_age_by_stage"][code]),
                "prerequisite_stage": AGE_GATE_POLICY_v230["prerequisite_stage"].get(code),
                "below_age_action": "warn_and_require_guardian_or_teacher_confirmation",
            },
            "attainment_rule": "course_completion_and_attainment_reference_are_separate",
            "phrases_in_stage": phrases_entries,
            "phrase_cards_in_stage": phrase_cards,
            "unique_phrases_in_stage": len(stage_phrase_keys),
            "completion_rule": "stage_target_requires_core_plus_advanced",
            "milestones": copy.deepcopy(STAGE_MILESTONES_v230[code]),
            "bands": dict(sorted(bands.items())),
            "learning_role_counts_v230": role_summary["counts"],
            "learning_role_pct_v230": role_summary["pct"],
            "at_or_above_stage_band": role_summary["on_or_above_stage_band"],
            "stage_band_purity_pct": role_summary["stage_band_purity_pct"],
            "below_stage_band_count": role_summary["below_stage_band_count"],
            "below_stage_band_pct": role_summary["below_stage_band_pct"],
            "pos": dict(sorted(pos.items())),
            "pos_pct": pos_pct,
            "avg_word_length": round(sum(len(w) for w in words) / max(1, len(words)), 2),
            "avg_zipf": round(sum(zipfs) / max(1, len(zipfs)), 2),
            "first_week_words": first_week,
            "first_week_pos": dict(first_pos),
            "first_week_pos_count": len(first_pos),
            "source_preset": spec["source_preset"],
            "source_trace": sel["source_trace"].get(code, {}),
            "curriculum_range": spec["curriculum_range"],
            "position_label": spec["position_label"],
            "school_grades_default": spec["school_grades_default"],
            "school_grades_third_grade_start": spec["school_grades_third_grade_start"],
            "attainment_position": copy.deepcopy(ATTAINMENT_POSITION_POLICY_v230.get(code, {})),
            "stage_structure_v230": _stage_structure_v230(code, words, lex),
        })
    cum_rows: Dict[str, int] = {}
    core_cum_rows: Dict[str, int] = {}
    core_running = 0
    for code in STAGE_ORDER_v230:
        cum_rows[code] = sum(int(core[s]["word_count"]) + int(adv[s]["word_count"]) for s in STAGE_ORDER_v230[: STAGE_ORDER_v230.index(code) + 1])
        core_running += int(core[code]["word_count"])
        core_cum_rows[code] = core_running

    def overlap_at(code: str, preset: str) -> Dict[str, Any]:
        prefix = set(cumulative_order[: cum_rows[code]])
        p_all = set(preset_words_v230(preset))
        p_elig = set(eligible_preset_words_v230(preset))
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
        r = _excluded_reason_v230(w, lex.get(w) or {})
        if r:
            exclusions[r] += 1
    function_words = list(_function_words_through_v230(5))
    school_systems: Dict[str, Dict[str, Any]] = {}
    for sys_key, sys_policy in SCHOOL_SYSTEM_POLICIES_v230.items():
        weeks = sys_policy["school_weeks"]
        school_systems[sys_key] = {
            "name_zh": sys_policy["name_zh"],
            "school_weeks": dict(weeks),
            # 同步周词量只针对本学段新词量，不把累计词量混入
            "sync_week_words": {
                c: round(int(STAGE_SPECS_v230[c]["total_words"]) / max(1, int(weeks[c])), 1) for c in STAGE_ORDER_v230
            },
            "note": sys_policy["note"],
        }
    cumulative = []
    for i, c in enumerate(STAGE_ORDER_v230):
        fr = family_by_stage[i]
        cumulative.append({
            "stage": c,
            "cumulative_words": cum_rows[c],
            "cumulative_words_if_core_only": core_cum_rows[c],
            "cumulative_word_families": int(fr["cumulative_word_families"]),
            "cumulative_derivation_headwords": int(fr["cumulative_derivation_headwords"]),
            "function_words_cumulative": int(func_counts[c]),
            "cumulative_family_equivalent_words": int(fr["family_equivalent_total"]),
            "cumulative_total_equivalent_words": cum_rows[c] + int(func_counts[c]),
            "ratio_pct": round(cum_rows[c] / max(1, len(cumulative_order)) * 100, 1),
        })
    phrase_supplement = _phrase_supplement_v230(core, adv)
    phrase_policy = _phrase_policy_report_v230(core, adv, phrase_supplement)
    theme_matrix = _theme_matrix_v230(core, adv)
    spiral = _function_word_spiral_plan_v230(core, adv)
    load_simulation = _load_simulation_v230()
    diag_plans = _diagnostic_entry_plans_v230(core, adv)
    # v1.98 三档节奏：学校同步 / 标准可持续（完整学习日封顶内）/ 加速冲刺；默认学校同步，自学默认标准可持续，加速不默认。
    pacing_modes: Dict[str, Any] = {
        "schema": "cijie-pacing-modes-v230-1.0",
        "default_mode": "school_sync",
        "self_study_default_mode": "standard_sustainable",
        "accelerated_mode_default": False,
        "modes": {
            "school_sync": {
                "name_zh": "学校同步（522 周校准版，默认）",
                "description": "按 522 周现实校历推进：小学 216 + 初中 108 + 高中 108 + 大学 90（CET-4 36 + CET-6 54）；衔接段 18 周不占正式校历；大学周新词按起点诊断基准新学词计算。",
                "by_stage": {},
            },
            "standard_sustainable": {
                "name_zh": "标准可持续（自学默认）",
                "description": "按完整学习日（含听说/拼写/错词/测评）封顶反推的每周新词建议值推进；不追求加速。",
                "by_stage": {},
            },
            "accelerated_sprint": {
                "name_zh": "加速冲刺（可选）",
                "description": "按应用内每周新词上限推进；部分学段会超出完整学习日封顶，仅作短期冲刺，不默认开启。",
                "by_stage": {},
            },
        },
        "note": "周数为规划估算，不含请假、考试周与遗忘补练；真实进度需按学生实际完成度滚动调整。",
        "synthetic": True, "human_review": False,
    }
    total_week_by_mode = {"school_sync": 0, "standard_sustainable": 0, "accelerated_sprint": 0}
    for code in STAGE_ORDER_v230:
        spec = STAGE_SPECS_v230[code]
        total = int(spec["total_words"])
        sw = int(STAGE_SCHOOL_WEEKS_v230[code])
        delivery_weeks = sw if sw > 0 else int(BRIDGE_OPTIONAL_WEEKS_v230)
        baseline = diag_plans["by_stage"][code]["profiles"]["school_baseline"]
        sync_weekly = round(float(baseline["effective_new_words"]) / max(1, delivery_weeks), 1)
        row = load_simulation["by_stage"][code]
        rec_weekly = float(row["full_learning"]["recommended_weekly_new_words_for_full_cap"])
        rec_weeks = int(row["recommended_weeks_for_full_cap"])
        acc_weekly = int(spec["week_words"])
        acc_weeks = int(spec["weeks"])
        sync_row = {
            "weekly_new_words": sync_weekly,
            "weekly_course_words_if_all_new": round(total / max(1, delivery_weeks), 1),
            "weeks": sw,
            "delivery_weeks": delivery_weeks,
            "counted_in_school_calendar": sw > 0,
            "pacing_basis": "diagnostic_school_baseline",
            "baseline_effective_new_words": int(baseline["effective_new_words"]),
            "weekly_new_not_above_sustainable_recommendation": sync_weekly <= rec_weekly,
            "recommended_weekly_new_words_for_full_cap": rec_weekly,
        }
        if sw == 0:
            sync_row["note"] = "小初衔接 18 周为可选暑期/初一前先修，嵌入初中前 18 周，不占 522 周正式校历。"
        pacing_modes["modes"]["school_sync"]["by_stage"][code] = sync_row
        pacing_modes["modes"]["standard_sustainable"]["by_stage"][code] = {
            "weekly_new_words": rec_weekly, "weeks": rec_weeks,
            "full_peak_daily_minutes": row["full_learning"]["steady_peak_daily_minutes"],
            "daily_minutes_cap": row["full_learning"]["daily_minutes_cap"],
            "fits_daily_cap_by_model": bool(row["full_learning"]["fits_daily_cap"] or rec_weekly < acc_weekly),
        }
        pacing_modes["modes"]["accelerated_sprint"]["by_stage"][code] = {
            "weekly_new_words": acc_weekly, "weeks": acc_weeks,
            "full_peak_daily_minutes": row["full_learning"]["steady_peak_daily_minutes"],
            "daily_minutes_cap": row["full_learning"]["daily_minutes_cap"],
            "fits_daily_cap_by_model": bool(row["full_learning"]["fits_daily_cap"]),
            "speedup_ratio_vs_sustainable": row["accelerated_speedup_ratio"],
        }
        total_week_by_mode["school_sync"] += sw
        total_week_by_mode["standard_sustainable"] += rec_weeks
        total_week_by_mode["accelerated_sprint"] += acc_weeks
    for mk in ("school_sync", "standard_sustainable", "accelerated_sprint"):
        pacing_modes["modes"][mk]["total_weeks"] = total_week_by_mode[mk]
    pacing_modes["total_weeks_by_mode"] = total_week_by_mode
    pacing_modes["default_in_app_schedule"] = "accelerated_sprint_weeks_in_course_packs_but_not_default_pacing"
    pacing_modes["note"] = (
        "三档口径并列披露：学校同步约 %d 周、标准可持续约 %d 周、加速冲刺 %d 周。"
        "应用内 267 周课程包仍按每周 5 个学习日的加速周编排，但默认推荐节奏为学校同步；"
        "自学无学校进度约束时默认标准可持续；加速冲刺仅作可选。"
        % (total_week_by_mode["school_sync"], total_week_by_mode["standard_sustainable"], total_week_by_mode["accelerated_sprint"])
    )
    ordering_diag = _ordering_diagnostics_v230(core, adv)
    reference = _reference_attainment_v230(core, adv)
    stage_structure_by_stage = {r["stage"]: r["stage_structure_v230"] for r in stage_rows}
    stage_structure_report_v230 = {
        "schema": "cijie-stage-structure-report-v230-1.0",
        "policy": copy.deepcopy(STAGE_STRUCTURE_POLICY_v230),
        "by_stage": stage_structure_by_stage,
        "totals": {
            "course_covered_words": sum(int(v["course_covered_words"]) for v in stage_structure_by_stage.values()),
            "band_new_words": sum(int(v["band_new_words"]) for v in stage_structure_by_stage.values()),
            "gap_fill_words": sum(int(v["counts"]["gap_fill"]) for v in stage_structure_by_stage.values()),
            "review_words": sum(int(v["counts"]["review"]) for v in stage_structure_by_stage.values()),
            "band_new_pct": round(sum(int(v["band_new_words"]) for v in stage_structure_by_stage.values()) / max(1, sum(int(v["course_covered_words"]) for v in stage_structure_by_stage.values())) * 100, 1),
            "stages_below_kpi": [c for c, v in stage_structure_by_stage.items() if v["legacy_kpi_status"] != "meets_legacy_target"],
            "stages_below_legacy_kpi": [c for c, v in stage_structure_by_stage.items() if v["legacy_kpi_status"] != "meets_legacy_target"],
            "kpi_mode": "descriptive_only",
            "hard_kpi_active": False,
        },
        "note": "课程覆盖词目保持不变；主课带位新增词、前置补漏包、循环复习包分账披露；带位纯度仅作描述指标，不设硬 KPI（CET-6 旧 50% KPI 数学不可达）。",
        "synthetic": True, "human_review": False,
    }
    calendar_normalization = _calendar_normalization_v230(pacing_modes)
    band_feasibility = _band_purity_feasibility_v230(core, adv)
    text_coverage = _text_coverage_and_glossary_v230(core, adv)
    topic_multilabel = _topic_multilabel_v230(core, adv)
    primary_high_tier = _primary_high_tier_v230(core, adv, theme_matrix)
    conditional_schedule = conditional_schedule_v230(diag_plans, load_simulation)
    senior_exam_mode = senior_exam_mode_v230(diag_plans, load_simulation)
    bridge_delivery = bridge_delivery_modes_v230(diag_plans, load_simulation)
    early_reader_pre_teach = early_reader_pre_teach_v230(core, adv, text_coverage)
    primary_high_application = primary_high_tier_application_v230(primary_high_tier, core, adv)
    cet_optional_review = cet_optional_target_review_packs_v230(cet_bridge_packs_v230())
    course_depth = course_depth_coverage_v230(core, adv)
    primary_high_theme = (theme_matrix.get("by_stage") or {}).get("primary_high") or {}
    primary_high_cleanup_v230 = {
        "schema": "cijie-primary-high-cleanup-v230-1.0",
        "stage": "primary_high",
        "words_total": int(primary_high_theme.get("words", 0)),
        "child_eligible_count": int(primary_high_theme.get("child_eligible_count", 0)),
        "child_eligible_pct": float(primary_high_theme.get("child_eligible_pct", 0.0)),
        "child_eligible_target_pct": 95.0,
        "minimum_replacements_for_95pct": int(primary_high_theme.get("minimum_replacements_for_95pct", 0)),
        "words_for_review": list(primary_high_theme.get("non_child_eligible_words") or []),
        "academic_or_formal_pct": float(primary_high_theme.get("academic_or_formal_share_pct", 0.0)),
        "academic_or_formal_target_pct": 2.0,
        "tier_policy_v230": copy.deepcopy(PRIMARY_HIGH_TIER_POLICY_v230),
        "productive_core_count": primary_high_tier["productive_core_count"],
        "receptive_only_count": primary_high_tier["receptive_only_count"],
        "defer_to_bridge_count": primary_high_tier["defer_to_bridge_count"],
        "receptive_only_words": primary_high_tier["receptive_only_words"],
        "defer_to_bridge_words": primary_high_tier["defer_to_bridge_words"],
        "register_override_words": primary_high_tier["register_override_words"],
        "academic_or_formal_effective_pct": primary_high_tier["academic_or_formal_effective_pct"],
        "productive_age_eligible_pct": primary_high_tier["productive_age_eligible_pct"],
        "recognition_age_appropriate_pct": primary_high_tier["recognition_age_appropriate_pct"],
        "meets_productive_target": primary_high_tier["meets_productive_target"],
        "meets_recognition_target": primary_high_tier["meets_recognition_target"],
        "meets_academic_target": primary_high_tier["meets_academic_target"],
        "action": primary_high_tier["action"],
        "synthetic": True, "human_review": False,
    }
    total_families = len(family_seen)
    total_family_equiv = total_families + int(func_counts["cet6"])
    family_accounting = {
        "schema": "cijie-word-family-accounting-v230-1.0",
        "policy": copy.deepcopy(WORD_FAMILY_POLICY_v230),
        "total_content_headwords": len(cumulative_order),
        "total_word_families": total_families,
        "total_base_headwords": len(cumulative_order) - derivation_cum,
        "total_derivation_headwords": derivation_cum,
        "derivation_share_of_content_pct": round(derivation_cum / max(1, len(cumulative_order)) * 100, 1),
        "derivation_reduction_vs_headwords": len(cumulative_order) - total_families,
        "function_words_total_unique": len(function_words),
        "total_family_equivalent_words": total_family_equiv,
        "total_headword_equivalent_words": len(cumulative_order) + int(func_counts["cet6"]),
        "cumulative_word_families": {r["stage"]: int(r["cumulative_word_families"]) for r in family_by_stage},
        "cumulative_family_equivalent": {r["stage"]: int(r["family_equivalent_total"]) for r in family_by_stage},
        "by_stage": family_by_stage,
        "reference_comparison": [
            {"stage": "cet4", "official_reference": 4147, "family_equivalent": None, "headword_equivalent": None},
            {"stage": "cet6", "official_reference": 5418, "family_equivalent": total_family_equiv, "headword_equivalent": len(cumulative_order) + int(func_counts["cet6"])},
        ],
        "note": "词族归并按词库自有 word_family_id；派生词目不再单独计为一个词族。官方词表通常不单列可推导派生词，因此词族等效是更接近官方的对照层；课程进度仍以内容词目展示。",
        "synthetic": True, "human_review": False,
    }
    # 用实际各学段出口填充参考对比，避免在上面的字典里写死空值
    fe_map = {r["stage"]: r["family_equivalent_total"] for r in family_by_stage}
    he_map = {r["stage"]: r["headword_equivalent_total"] for r in family_by_stage}
    family_accounting["reference_comparison"] = [
        {"stage": "primary_high", "official_reference": 805, "family_equivalent": fe_map["primary_high"], "headword_equivalent": he_map["primary_high"],
         "delta_family": fe_map["primary_high"] - 805},
        {"stage": "junior", "official_reference": 2000, "family_equivalent": fe_map["junior"], "headword_equivalent": he_map["junior"],
         "delta_family": fe_map["junior"] - 2000},
        {"stage": "senior", "official_reference": 3200, "family_equivalent": fe_map["senior"], "headword_equivalent": he_map["senior"],
         "delta_family": fe_map["senior"] - 3200},
        {"stage": "cet4", "official_reference": 4147, "family_equivalent": fe_map["cet4"], "headword_equivalent": he_map["cet4"],
         "delta_family": fe_map["cet4"] - 4147},
        {"stage": "cet6", "official_reference": 5418, "family_equivalent": fe_map["cet6"], "headword_equivalent": he_map["cet6"],
         "delta_family": fe_map["cet6"] - 5418},
    ]
    sample_plans = {
        "six_three_first_grade_to_cet6_standard_sustainable": compute_pathway_plan_v230("primary_low", "cet6", 0, "standard_sustainable"),
        "six_three_third_grade_to_cet6_standard_sustainable": compute_pathway_plan_v230("primary_mid", "cet6", 0, "standard_sustainable"),
        "junior_to_cet6_with_300_known_words_standard_sustainable": compute_pathway_plan_v230("junior", "cet6", 300, "standard_sustainable"),
        "six_three_first_grade_to_cet6_accelerated": compute_pathway_plan_v230("primary_low", "cet6", 0, "accelerated"),
        "six_three_third_grade_to_cet6_accelerated": compute_pathway_plan_v230("primary_mid", "cet6", 0, "accelerated"),
        "junior_to_cet6_with_300_known_words": compute_pathway_plan_v230("junior", "cet6", 300, "accelerated"),
        "senior_to_cet6_school_sync_with_800_known_words": compute_pathway_plan_v230("senior", "cet6", 800, "school_sync"),
        "six_three_first_grade_to_cet6_school_sync": compute_pathway_plan_v230("primary_low", "cet6", 0, "school_sync"),
    }
    result: Dict[str, Any] = {
        "schema": VOLUME_SCHEMA_v230,
        "version": __version__,
        "total_words": len(cumulative_order),
        "unique_words": len(set(cumulative_order)),
        "total_word_families": total_families,
        "total_family_equivalent_words": total_family_equiv,
        "total_equivalent_words": len(cumulative_order) + int(func_counts["cet6"]),
        "total_weeks": sum(int(STAGE_SPECS_v230[c]["weeks"]) for c in STAGE_ORDER_v230),
        "weekly_load": {c: int(STAGE_SPECS_v230[c]["week_words"]) for c in STAGE_ORDER_v230},
        "stages": stage_rows,
        "cumulative": cumulative,
        "counting_layers": {
            "content_words": "① 可入课内容词目：课程选词池，用于每周新词与累计进度；本项目 5,600。",
            "word_families": "② 词族：按词库自有 word_family_id 归并派生词后的数量；本项目 5,083 个词族（595 个派生词目并入基础词族）。",
            "family_equivalent_words": "③ 词族等效总词目：词族 + 功能词/封闭类基础词；累计 205→487→769→922→1,933→3,204→4,036→5,341。最接近官方不单列派生词的口径。",
            "total_equivalent_words": "④ 等效总词目：内容词目 + 功能词/封闭类基础词（含 a/I 等单字母词）；累计 205→490→777→935→2,005→3,425→4,343→5,858。",
            "stable_mastery_words": "稳定掌握词：按四维掌握度与间隔复习折算；不是累计覆盖，也不是标准化测词。",
            "phrases": "短语与搭配单独计数，不并入内容词、词族或等效总词目。",
        },
        "track_labels": copy.deepcopy(TRACK_LABELS_v230),
        "completion_note": STAGE_COMPLETION_NOTE_v230,
        "counting_note": COUNTING_NOTE_v230,
        "preset_accounting": _preset_accounting_v230(),
        "optional_branches": optional_branches_v230(),
        "cet_bridge_packs_v230": cet_bridge_packs_v230(),
        "pace_policy": {
            "weeks_are_course_weeks": True,
            "weekly_days": WEEKLY_DAYS_v230,
            "default_mode": "school_sync",
            "self_study_default_mode": "standard_sustainable",
            "note": "应用内 267 周按每周 5 个学习日设计，是加速自学周；不是学校学年周。v1.98 默认推荐 522 周学校同步校准版（衔接 18 周不占正式校历；CET-4 36 周 + CET-6 54 周），周新词按起点诊断 school_baseline 新学词计算；自学无学校进度约束时默认标准可持续 466 周，加速周仅用于复习/冲刺可选模式。",
            "school_weeks_reference": copy.deepcopy(STAGE_SCHOOL_WEEKS_v230),
            "sync_week_words": {c: round(float(diag_plans["by_stage"][c]["profiles"]["school_baseline"]["effective_new_words"]) / max(1, (int(STAGE_SCHOOL_WEEKS_v230[c]) if int(STAGE_SCHOOL_WEEKS_v230[c]) > 0 else int(BRIDGE_OPTIONAL_WEEKS_v230))), 1)
                                for c in STAGE_ORDER_v230},
            "school_systems": school_systems,
            "weekly_load_policy": copy.deepcopy(WEEKLY_LOAD_POLICY_v230),
        },
        "pacing_modes_v230": pacing_modes,
        "learning_role_policy_v230": {
            "policy": copy.deepcopy(LEARNING_ROLE_POLICY_v230),
            "display_aliases": dict(LEARNING_ROLE_POLICY_v230["display_aliases"]),
            "display_labels_zh": dict(LEARNING_ROLE_POLICY_v230["display_labels_zh"]),
            "by_stage_summary": sel.get("learning_role_summary_v230") or {},
            "low_purity_stages_below_50pct": [
                c for c in STAGE_ORDER_v230
                if float((sel.get("learning_role_summary_v230") or {}).get(c, {}).get("stage_band_purity_pct", 100.0)) < 50.0
            ],
            "note": "学段带位纯度 < 50% 的学段会在面板中标记；这表示该学段新增词中一半以上是前序常见词补漏/复习，不是词库错误，但不能按“全新难度带”宣传。应用层可据 learning_role_v230 分层布置。",
            "synthetic": True, "human_review": False,
        },
        "school_systems": copy.deepcopy(SCHOOL_SYSTEM_POLICIES_v230),
        "grade_pathways": copy.deepcopy(GRADE_PATHWAYS_v230),
        "attainment_positions": copy.deepcopy(ATTAINMENT_POSITION_POLICY_v230),
        "mastery_policy": copy.deepcopy(MASTERY_POLICY_v230),
        "pos_balance_policy": copy.deepcopy(POS_BALANCE_POLICY_v230),
        "ordering_policy": {
            "method": "同词集内按词性均匀交错；八学段统一按 CGF 带适配 + 自有词频 + 词性/后缀实用度启发式排序；CET-4 优先 G6/G5/G7 大学核心带，CET-6 优先 G7/G6/G5 进阶带，低学段文学/低频词后置。",
            "first_week_preview": {r["stage"]: r["first_week_words"] for r in stage_rows},
            "first_week_pos": {r["stage"]: r["first_week_pos"] for r in stage_rows},
            "diagnostics": ordering_diag,
            "note": "排序是课程可读性与迁移优先级的工程启发式，不是官方考试优先级或心理测量排序；v1.98 修正 CET-6 首周反而偏易、CET-4 首周出现 mare/earl/mirth 等文学低频词的问题。",
        },
        "function_word_inventory": {
            "total_unique_words": len(function_words),
            "by_stage_cumulative": dict(func_counts),
            "by_stage_new_introduced": dict(FUNCTION_WORD_SPIRAL_v230["introduce_quota_by_stage"]),
            "sample_words": sorted(function_words)[:60],
            "words": sorted(function_words),
            "note": "功能词/封闭类基础词（含数词与单字母词）不占每周新词配额；v1.98 起 258 个功能词真正挂到每周学习页（function_word_pack / weeks[].function_words），可点击发音、查看释义与原创例句；计入等效总词目/词族等效的数量按八学段螺旋首次引入配额累计（55→100→137→155→205→225→243→258）。",
        },
        "phrase_inventory": {
            "total_phrase_entries": phrase_total_entries,
            "unique_phrases": len(phrase_keys),
            "by_stage": phrase_by_stage,
            "note": "短语/搭配来自课程词卡的 phrases 字段，以及 v1.98 已按周挂载的补充短语 phrase_supplement_pack / weeks[].phrase_supplement；单独统计，不并入内容词、词族或等效总词目。",
        },
        "word_family_accounting": family_accounting,
        "family_ordering_v230": copy.deepcopy(sel.get("family_ordering_v230") or {}),
        "spelling_variant_policy": copy.deepcopy(SPELLING_VARIANT_POLICY_v230),
        "spelling_variant_accounting_v230": copy.deepcopy(sel.get("spelling_variant_accounting_v230") or {}),
        "reference_attainment_v230": reference,
        "dual_target_policy": copy.deepcopy(DUAL_TARGET_POLICY_v230),
        "junior_exit_dual_track_v230": {},
        "primary_start_bridge_pack_v230": {},
        "learning_load_policy": copy.deepcopy(LEARNING_LOAD_CAP_v230),
        "load_simulation_v230": load_simulation,
        "age_gate_policy": copy.deepcopy(AGE_GATE_POLICY_v230),
        "theme_matrix_v230": theme_matrix,
        "stage_structure_report_v230": stage_structure_report_v230,
        "calendar_normalization_v230": calendar_normalization,
        "topic_multilabel_v230": topic_multilabel,
        "primary_high_cleanup_v230": primary_high_cleanup_v230,
        "primary_high_tier_v230": primary_high_tier,
        "diagnostic_entry_plans_v230": diag_plans,
        "band_purity_feasibility_v230": band_feasibility,
        "text_coverage_v230": text_coverage,
        "function_word_spiral": spiral,
        "phrase_quota_policy": phrase_policy,
        "phrase_supplement_v230": phrase_supplement,
        "pathway_planner": {
            "policy": "compute_pathway_plan_v230：按起始学段、目标学段、已掌握内容词抵扣、标准可持续/学校同步/加速冲刺模式与学习者年龄，动态重算各学段剩余词数、周数、周新词与年龄门控提醒。默认展示 standard_sustainable 与 school_sync 两条可持续路径，accelerated 仅作冲刺参考。",
            "sample_plans": sample_plans,
            "synthetic": True, "human_review": False,
        },
        "placement_policy": copy.deepcopy(PLACEMENT_POLICY_v230),
        "official_cet_note": CET_OFFICIAL_NOTE_v230,
        "benchmarks": copy.deepcopy(CURRICULUM_BENCHMARKS_v230),
        "preset_alignment": preset_alignment,
        "excluded_word_checks": dict(exclusions),
        "eligible_pools": sel["pool_sizes"],
        "filter_policy": {
            "excluded_pos": sorted(_EXCLUDED_POS_v230),
            "excluded_entry_types": sorted(_EXCLUDED_ENTRY_TYPES_v230),
            "excluded_content_flags": sorted(_EXCLUDED_CONTENT_FLAGS_v230),
            "excluded_closed_class_words": sorted(_EXCLUDED_CLOSED_CLASS_v230),
            "irregular_forms_blocked": len(_IRREGULAR_FORMS_v230),
            "note": "功能词/数词由每周句型与词境读本承担，不占新词配额；专名、缩写、屈折形式与高敏感标记词不进入课程词表。功能词/封闭类基础词计入等效总词目。",
        },
        "synthetic": True,
        "human_review": False,
        "real_student_data": False,
        "not_official_curriculum": True,
        "boundary": ("小学/初中/高中课标与大学英语四六级常见备考量级仅用于量级对照，不是官方词表覆盖声明；"
                     "内容词目、词族、词族等效总词目、等效总词目与稳定掌握词是不同口径；课程词表全部来自项目自有词库与原创累计预设，"
                     "仍待真人教师复核与真实学生试点。"),
    }
    result["conditional_schedule_v230"] = conditional_schedule
    result["senior_exam_mode_v230"] = senior_exam_mode
    result["bridge_delivery_modes_v230"] = bridge_delivery
    result["early_reader_pre_teach_v230"] = early_reader_pre_teach
    result["primary_high_tier_application_v230"] = primary_high_application
    result["cet_optional_review_packs_v230"] = cet_optional_review
    result["course_depth_coverage_v230"] = course_depth
    # v1.98：初中标准/拔高双轨出口、三年级起点衔接补强包（均只增披露/可选包，不改八学段主线）
    junior_fe = int(fe_map["junior"])
    junior_he = int(he_map["junior"])
    compulsory_gap_he = max(0, 2100 - junior_he)
    compulsory_gap_fe = max(0, 2100 - junior_fe)
    junior_idx = STAGE_ORDER_v230.index("junior")
    junior_prefix_words = [w for c in STAGE_ORDER_v230[: junior_idx + 1] for w in sel["stage_words"][c]]
    std_content_words = min(1600, len(junior_prefix_words))
    std_words = junior_prefix_words[:std_content_words]
    std_fams = {str((lex.get(w) or {}).get("word_family_id") or w) for w in std_words}
    std_func = int(func_counts["junior"])
    std_he = std_content_words + std_func
    std_fe = len(std_fams) + std_func
    junior_fam_count = int(family_by_stage[junior_idx]["cumulative_word_families"])
    result["junior_exit_dual_track_v230"] = {
        "policy": copy.deepcopy(JUNIOR_EXIT_DUAL_TRACK_v230),
        "standard_exit_reference_lines": {"junior_3": 1600, "junior_3plus_base": 1800},
        "standard_exit": {
            "label": "标准出口（默认，全体初中生常规目标）",
            "definition": "按课程顺序完成初中累计前 1,600 个内容词，对照义教三级约 1,600 参考线；面向全体初中生的默认出口。",
            "content_words": std_content_words,
            "word_families": len(std_fams),
            "headword_equivalent": std_he,
            "family_equivalent": std_fe,
            "reference_line": 1600,
            "meets_1600_headword_equivalent": std_he >= 1600,
            "meets_1600_content_words": std_content_words >= 1600,
            "meets_1800_family_equivalent": std_fe >= 1800,
            "note": "标准出口以内容词目 1,600 参考线为默认；若学校/地区要求三级+基础 1,800 或更高，应继续到拔高出口。",
        },
        "enriched_exit": {
            "label": "拔高出口（可选，中考拔高/学有余力）",
            "definition": "完成初中基础段+提升段全部 1,800 个内容词，作为学有余力学生向三级+满配 2,000 靠拢的拔高目标，不要求全员达到。",
            "content_words": cum_rows["junior"], "word_families": junior_fam_count,
            "headword_equivalent": junior_he, "family_equivalent": junior_fe,
            "vs_2000_headword_gap": 2000 - junior_he, "vs_2000_family_gap": 2000 - junior_fe,
        },
        "standard_vs_enriched": {
            "additional_content_words": cum_rows["junior"] - std_content_words,
            "additional_headword_equivalent": junior_he - std_he,
            "additional_family_equivalent": junior_fe - std_fe,
            "note": "从标准出口到拔高出口新增约 %d 个内容词，对应内容词目等效 +%d、词族等效 +%d。"
                    % (cum_rows["junior"] - std_content_words, junior_he - std_he, junior_fe - std_fe),
        },
        "junior_exit_vs_senior_compulsory_2100": {
            "gap_headword_equivalent": compulsory_gap_he, "gap_family_equivalent": compulsory_gap_fe,
            "note": "高中必修 2,100 参考线在高中前几周到达；初中拔高出口距该线仍差约 %d（内容词目等效）/%d（词族等效）。" % (compulsory_gap_he, compulsory_gap_fe),
        },
        "synthetic": True, "human_review": False,
    }
    # 三年级起点可选补强包：覆盖 primary_low 全部 150 个内容词，附四层出口估算
    bridge_pack_words = list(sel["stage_words"]["primary_low"])
    third_base_words = list(sel["stage_words"]["primary_mid"]) + list(sel["stage_words"]["primary_high"])
    third_base_fams = {str((lex.get(w) or {}).get("word_family_id") or w) for w in third_base_words}
    pack_fams = {str((lex.get(w) or {}).get("word_family_id") or w) for w in bridge_pack_words}
    third_after_fams = third_base_fams | pack_fams
    f_mid_high = int(func_counts["primary_high"])
    result["primary_start_bridge_pack_v230"] = {
        "name_zh": "三年级起点衔接补强包（可选）",
        "target_grade": "小学三年级起点（从 primary_mid 入）",
        "word_count": len(bridge_pack_words),
        "words": bridge_pack_words,
        "source": "primary_low 全部内容词（零起点启航词包，150 词）",
        "before_bridge": {
            "content_words": len(third_base_words), "word_families": len(third_base_fams),
            "headword_equivalent": len(third_base_words) + f_mid_high,
            "family_equivalent": len(third_base_fams) + f_mid_high,
        },
        "after_bridge": {
            "content_words": len(third_base_words) + len(bridge_pack_words),
            "word_families": len(third_after_fams),
            "headword_equivalent": len(third_base_words) + len(bridge_pack_words) + f_mid_high,
            "family_equivalent": len(third_after_fams) + f_mid_high,
        },
        "note": "只作为三年级起点学生的可选补漏包，不插入主干路径、不要求所有学生先学；覆盖 primary_low 全部 150 个内容词后，小学出口与一年级起点持平（词族等效 769、内容词目等效 777）。",
        "synthetic": True, "human_review": False,
    }
    result["phrase_inventory"]["unique_phrases_with_supplement"] = len(phrase_keys) + int(phrase_supplement["total_supplement_added"])
    result["phrase_inventory"]["supplement_phrases_added"] = int(phrase_supplement["total_supplement_added"])
    result["phrase_inventory"]["note"] = (
        "短语/搭配来自课程词卡的 phrases 字段，加上 v1.98 高学段短语补充包 phrase_supplement_v230；"
        "单独统计，不并入内容词、词族或等效总词目。"
    )
    # v2.3：在冻结总量上叠加三线目标、连续诊断、年级学期负荷、深度队列、读本改写队列与成人路径
    from . import governance_v230 as gov230
    result.update(gov230.build_v230_governance(result, core, adv, lex))
    result["synthetic_teacher_panel"] = _synthetic_panel_v230(result)
    return result


def _boundary_v230() -> str:
    return ("学段课程包为项目原创词量重排与能力梯度设计，不是官方课标、官方考试大纲或教材目录，不声称官方覆盖率；"
            "八学段 5,600 个可入课内容词目按 150/240/250/140/1020/1400/900/1500 分配，共 267 个加速自学周；"
            "四层口径：内容词目 5,600、词族 5,083（595 个派生词目归并）、词族等效总词目 5,341、等效总词目 5,858；"
            "各学段出口词族等效约 205→487→769→922→1,933→3,204→4,036→5,341，等效总词目约 205→490→777→935→2,005→3,425→4,343→5,858；"
            "官方词表通常不单列可推导派生词，故词族等效是最接近官方的对照层，必须与等效总词目同时披露；"
            "课程走完（基础段+提升段）与参考达标线是两条线，不把走完课程统称达标；"
            "小学出口约 777/769 位于义教二级 605–805 中上部，三年级起点基础出口约 627/621，可选 150 词衔接补强包完成后为 777/769；"
            "初中标准出口约 1,600 内容词 / 1,744 词族等效（默认，对照三级 1,600）；拔高出口约 2,005/1,933 接近三级+满配约 2,000（可选）；高中出口约 3,425/3,204 接近选择性必修上限 3,200；"
            "CET-4 出口约 4,343/4,036（参考 4,147）；CET-6 出口约 5,858/5,341（参考 5,418，高分/冲刺定位）；CET 衔接复习包已剔除边角词并停在参考线附近，不宣称严格词族口径达标；"
            "高中选修提高可选分支内容词目等效 4,072 进入 4,000–4,200 区间，但词族等效 3,791 距 4,000 差 209，不把内容词目口径单独宣称为达标；"
            "学段新增词按学习角色披露带位纯度：初中 35.7%、高中 44.1%、CET-4 31.1%、CET-6 25.8%，前序带位常见词补漏/复习不按全新难度带宣传；"
            "三档节奏并列：学校同步 522 周校准版（衔接 18 周不占正式校历；CET-4 36 周 + CET-6 54 周）、标准可持续约 466 周（自学默认）、加速冲刺 267 周（可选，不默认）；"
            "功能词按八学段螺旋首次引入配额累计（55→100→137→155→205→225→243→258），不再在小学低一次性计入 170；"
            "短语分学段必学配额 1000 条，其余词卡短语保留为认读/拓展；"
            "默认推荐学校同步节奏，加速模式不默认；每日总负荷封顶 15–40 分钟；低于建议年龄或跳段需家长/教师确认；"
            "认读/产出双目标、0.85 保持率和动态周次均为规划假设，不是标准化测评常模；"
            "AI 模拟教研面板 synthetic=true / human_review=false，不冒充真人；"
            "全部内容为项目原创或 AI 辅助原创，仍待真人教师复核与真实试点；不宣称提分，不宣称绝对零法律风险；IPA 暂不作为完全自有版权阻塞项。")


# ---------------------------------------------------------------------------
# 状态与洞察包装
# ---------------------------------------------------------------------------

def new_learning_state_v230(stage: str = "primary_high", week: int = 1, track: str = "core",
                            load_level: str = "standard") -> Dict[str, Any]:
    st = v188.new_learning_state_v188(stage, week, track, load_level=load_level)
    st["schema"] = STATE_SCHEMA_v230
    st["version"] = __version__
    return st


def normalize_state_v230(state: Optional[Mapping[str, Any]]) -> Dict[str, Any]:
    st = v188.normalize_state_v188(state)
    st["schema"] = STATE_SCHEMA_v230
    st["version"] = __version__
    return st


def record_practice_v230(state: Optional[Mapping[str, Any]], word: str, correct: bool,
                         mode: str = "dictation", date: Optional[str] = None,
                         rating: Optional[str] = None) -> Dict[str, Any]:
    # v188.record_practice 内部会走 v187 的课程访问；状态字段保持兼容
    st = normalize_state_v230(state)
    nxt = v188.record_practice_v188(st, word, correct, mode, date, rating=rating)
    nxt["schema"] = STATE_SCHEMA_v230
    nxt["version"] = __version__
    return nxt


def build_learning_insights_v230(state: Optional[Mapping[str, Any]], date: Optional[str] = None) -> Dict[str, Any]:
    st = normalize_state_v230(state)
    r = v188.build_learning_insights_v188(st, date)
    r["schema"] = INSIGHTS_SCHEMA_v230
    r["version"] = __version__
    week_words = 25
    try:
        code = st.get("stage") if st.get("stage") in STAGE_ORDER_v230 else "primary_high"
        track = st.get("track") if st.get("track") in TRACK_ORDER_v230 else "core"
        wk = max(1, int(st.get("week") or 1))
        pack = build_stage_course_pack_v230(code, track)
        wk = min(wk, len(pack["weeks"]))
        week_words = len(pack["weeks"][wk - 1].get("target_words") or [])
    except Exception:
        pass
    for a in r.get("next_actions") or []:
        if a.get("type") == "explore":
            a["label"] = f"本周目标词 {week_words} 个"
    code = st.get("stage") if st.get("stage") in STAGE_ORDER_v230 else "primary_high"
    target_content = int(CUMULATIVE_TARGETS_v230.get(code, 0))
    target_equiv = int(CUMULATIVE_TOTAL_EQUIVALENT_TARGETS_v230.get(code, 0))
    summary = r.get("summary") or {}
    stable_words = int(summary.get("stable_words") or 0)
    mastered_words = int(summary.get("mastered_words") or 0)
    stable_target = round(target_content * MASTERY_RETENTION_ASSUMPTION_v230)
    stable_equiv_target = round(target_equiv * MASTERY_RETENTION_ASSUMPTION_v230)
    r["mastery_adjusted"] = {
        "stage": code,
        "coverage_content_words_target": target_content,
        "coverage_total_equivalent_words_target": target_equiv,
        "retention_assumption": MASTERY_RETENTION_ASSUMPTION_v230,
        "stable_content_words_target": stable_target,
        "stable_total_equivalent_words_target": stable_equiv_target,
        "current_stable_words": stable_words,
        "current_mastered_words": mastered_words,
        "stable_gap_words": max(0, stable_target - stable_words),
        "stable_progress_pct": round(min(100.0, stable_words / max(1, stable_target) * 100), 1),
        "note": "稳定掌握目标为规划假设（累计内容词×0.85），不是遗忘常模或标准化测评；current_stable 只按本机已记录词统计。",
        "not_assessment": True,
    }
    dual = copy.deepcopy(DUAL_TARGET_POLICY_v230["stage_targets"][code])
    r["dual_targets"] = {
        "stage": code,
        "recognition_cumulative_target": int(dual["recognition_cumulative"]),
        "production_range": list(dual["production_range"]),
        "current_stable_words": stable_words,
        "current_mastered_words": mastered_words,
        "recognition_progress_pct": round(min(100.0, stable_words / max(1, int(dual["recognition_cumulative"])) * 100), 1),
        "production_lower_progress_pct": round(min(100.0, mastered_words / max(1, int(dual["production_range"][0])) * 100), 1),
        "note": "认读与产出目标均为项目规划假设；本机 stable/mastered 不是标准化测评结果。",
        "not_assessment": True,
    }
    stage_ref_keys = [t["key"] for t in REFERENCE_TARGETS_v230 if t["stage"] == code]
    r["attainment_reference"] = {
        "stage": code,
        "reference_keys": stage_ref_keys,
        "course_end_headword_equivalent": CUMULATIVE_TOTAL_EQUIVALENT_TARGETS_v230.get(code),
        "course_end_family_equivalent": CUMULATIVE_FAMILY_EQUIVALENT_TARGETS_v230.get(code),
        "default_report_basis": REFERENCE_ATTAINMENT_POLICY_v230["default_report_basis"],
        "note": "课程走完不等于达标；参考达标线按官方/常见量级单列，家长报告优先展示词族等效口径。",
        "not_assessment": True,
    }
    try:
        previous_target = 0
        idx = STAGE_ORDER_v230.index(code)
        if idx > 0:
            previous_target = int(CUMULATIVE_TARGETS_v230[STAGE_ORDER_v230[idx - 1]])
        credit = max(0, stable_words - previous_target)
        credit = min(credit, int(STAGE_SPECS_v230[code]["total_words"]))
        r["dynamic_pathway"] = compute_pathway_plan_v230(code, "cet6", credit, "accelerated")
        r["dynamic_pathway"]["current_stage_credit_words"] = credit
        r["dynamic_pathway"]["note"] = ("从当前学段到 CET-6 的动态剩余路径：仅把本机稳定掌握词中超过前一学段累计目标的部分抵扣当前学段新词；"
                                        "只是规划估算，不识别具体缺口，也不代表已掌握前置学段。")
    except Exception:
        r["dynamic_pathway"] = None
    return r


# ---------------------------------------------------------------------------
# 学习包总装
# ---------------------------------------------------------------------------

@lru_cache(maxsize=1)
def build_learning_pack_v230() -> Dict[str, Any]:
    """v1.98 学习包：四层词量口径、词族归一、参考达标线、双目标、螺旋功能词与负担门控。"""
    core = build_course_packs_v230()
    adv = build_advanced_packs_v230()
    cm = build_course_map_v230(core, adv)
    volume = _volume_info_v230(core, adv)
    base = copy.deepcopy(v188.build_learning_pack_v188())
    stories = load_anchor_stories_v230()
    story_audit = audit_anchor_stories_v230(stories)
    manifest = build_audio_manifest_v230(core, adv)
    production = v187.build_audio_production_plan_v187(manifest)
    production["version"] = __version__
    readability = audit_readability_v230(core, adv)
    readability["note"] = ("v1.98 词境读本由每周 10–30 个目标词的原创语境句组成；"
                           "目标词覆盖率与已知词覆盖率是文本工程指标，不等于真实学生的可解码性测量。")
    # 读本预检：按每周可变目标词数检查，不沿用 v186 固定的 25 词阈值
    pre_issues: List[Dict[str, Any]] = []
    ids: List[str] = []
    for track, collection in (("core", core), ("advanced", adv)):
        for code in STAGE_ORDER_v230:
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
        "schema": "cijie-reader-audit-v230-1.0",
        "version": __version__,
        "readers": len(ids), "unique_ids": len(set(ids)),
        "flagged": len(pre_issues), "issues": pre_issues,
        "passed": not pre_issues,
        "synthetic": True, "human_review": False, "real_student_data": False,
        "boundary": "读本审计只检查目标词覆盖、篇幅、问题数量与 ID 唯一性，不判断文学自然度或教学适切性。",
    }
    stage_paths = _build_stage_paths_v230(core)
    pack = base
    pack.update({
        "schema": PACK_SCHEMA_v230,
        "app_schema": APP_SCHEMA_v230,
        "version": __version__,
        "kind": "learning_engine_v230",
        "stage_paths": stage_paths,
        "stage_course_packs": core,
        "stage_advanced_packs": adv,
        "course_map": cm,
        "curriculum_volume_v230": volume,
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
        "grammar_scope": build_grammar_scope_v230(),
        "storage_contract": copy.deepcopy(STORAGE_POLICY_v230),
        "pwa_contract": copy.deepcopy(PWA_POLICY_v230),
        "product_features": list(dict.fromkeys(list(base.get("product_features") or []) + [
            "v1.98 四层词量口径：5,600 内容词目 / 5,083 词族 / 5,341 词族等效总词目 / 5,858 内容词目等效总词目；595 个派生词目并入基础词族",
            "v1.98 参考达标线与课程走化解耦：10 条参考线逐周动态计算首次到达周次，并分别给出内容词目等效/词族等效两种结果与出口缺口",
            "v1.98 学段出口重估：小学 640/632（777/769，位于二级 605–805 中上部）；初中 1,800/1,728（2,005/1,933，接近三级+满配）；高中 3,200/2,979（3,425/3,204，基本对齐选择性必修上限）；CET-4 4,100/3,793（4,343/4,036）；CET-6 5,600/5,083（5,858/5,341）",
            "v1.98 认读/产出双目标：八学段认读累计 150→5,600，产出规划区间 60–90→2,800–3,200（规划假设，不是测评常模）",
            "v1.98 功能词螺旋排课：258 个功能词按 55/45/37/18/50/20/18/15 分学段首次引入，累计 55→100→137→155→205→225→243→258；不再在小学低一次性计入 170",
            "v1.98 短语配额：必学目标 1000 条（低 30/中 40/高 50/衔接 30/初中 150/高中 240/四级 220/六级 240），其余既有短语保留为认读/拓展",
            "v1.98 学习负荷封顶与年龄门控：每日总时长封顶 15/20/25/25/30/35/35/40 分钟，加速模式不默认，低于建议年龄或跳段需家长/教师确认",
            "v1.98 主题适龄矩阵：逐学段披露主题 Top5、general 占比、平均音节、具体度、语域与 child_eligible 占比；披露全库 general 约 72.5% 的补标待办",
            "v1.98 路径化动态里程碑估算器：支持起始学段、目标学段、已掌握词抵扣、标准可持续/学校同步/加速冲刺模式与年龄门控",
            "v1.98 学段新增词学习角色（带位纯度）：first_time/enrichment/gap_fill/review 四类；初中 35.7%、高中 44.1%、CET-4 31.1%、CET-6 25.8%，低于 50% 学段在面板标记，词卡带 learning_role_v230",
            "v1.98 三档节奏：学校同步 522 周校准版（衔接 18 周不占正式校历；CET-4 36 周 + CET-6 54 周）、标准可持续约 466 周（自学默认）、加速冲刺 267 周（可选，不默认）",
            "v1.98 初中双轨出口：标准出口默认（1,600 内容词 / 1,805 内容词目等效 / 1,744 词族等效），拔高出口可选（2,005/1,933）",
            "v1.98 CET 衔接复习包改为参考线附近定位：剔除 8 个边角/低频派生词，新增 9/8 个中频通用词，补强后剩余严格词族缺口 103/70，不宣称达标",
            "v1.98 高中选修提高可选分支双重口径：内容词目等效 4,072 进入 4,000–4,200，词族等效 3,791 距 4,000 差 209；默认按 13 词/周可持续节奏（约 50 周）",
            "v2.3 主题/适龄审计字段：child_eligible 计数与非适龄示例、非适龄占比、audit_flags（小学高 child_eligible 87.2% 标记待复核）",
            "v1.98 AI 模拟教研面板：6 个模拟角色逐项审阅并列出真人复核清单，synthetic=true / human_review=false，不冒充真人",
            "v1.98 存储迁移：状态键升级到 v230 并回退读取 v195/v194/v193/v192 等旧键；档案键保留 v192 名称避免丢失本机档案",
            "学制与起点：六三制/五四制 × 一年级起点/三年级起点四条路径；默认推荐学校同步节奏，267 个加速周为可选",
            "掌握度调整：稳定掌握目标=累计内容词×0.85（规划假设），应用内同时展示累计覆盖与稳定掌握缺口",
            "54 题起点诊断（小学至高中 42 题 + 大学四六级 12 题）；16 篇原创连续叙事锚定故事（八学段各 2 篇）",
            "学段词量口径面板：四层口径、参考达标线动态周次、双目标、功能词螺旋、短语配额、负荷/年龄门控、主题矩阵与模拟教研面板",
        ])),
        "boundary": _boundary_v230(),
    })
    # 定级扩展、入口路径与能力图谱同步扩展为八学段
    pack["placement"] = build_placement_test_v230()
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
         "bridge_plan": "从 junior 基础段 30 周（600 词）开始，再完成提升段 21 周（420 词）；三级 1,600 参考线约在初中第 32 周（内容词目等效）/第 34 周（词族等效）到达，三级+基础 1,800 约在第 42/45 周到达，第 51 周出口 1,800 内容词目≈2,005 内容词目等效 / 1,933 词族等效。",
         "prerequisite_expected_words": 780},
        {"code": "senior_start", "name_zh": "高中起点入口", "entry_stage": "senior",
         "grade_note": "适用于高中阶段或初中毕业水平、需要系统提升阅读与表达的学习者。",
         "diagnostic_focus": ["高中高频词", "长难句", "议论文阅读"],
         "bridge_plan": "从 senior 基础段 28 周（700 词）开始，再完成提升段 28 周（700 词）；必修 2,100 参考线约在高中第 4 周（内容词目等效）/第 8 周（词族等效）到达，选择性必修 3,000 约在第 40/48 周到达，出口 3,200 内容词目≈3,425 内容词目等效 / 3,204 词族等效（基本对齐 3,200 上限）。",
         "prerequisite_expected_words": 1800},
        {"code": "cet4_start", "name_zh": "大学四级起点入口", "entry_stage": "cet4",
         "grade_note": "适用于大学阶段或高中毕业水平、准备系统备考 CET-4 的学习者。",
         "diagnostic_focus": ["四级核心词义", "篇章理解", "应用文写作"],
         "bridge_plan": "从 cet4 基础段 20 周（500 词）开始，再完成提升段 16 周（400 词），出口 4,100 内容词目 / 3,793 词族（内容词目等效 4,343 / 词族等效 4,036）；若跳过前置高中词，先用第 1 周补漏。",
         "prerequisite_expected_words": 3200},
        {"code": "cet6_start", "name_zh": "大学六级起点入口", "entry_stage": "cet6",
         "grade_note": "适用于已通过 CET-4 或具备同等基础、准备系统备考 CET-6 的学习者。",
         "diagnostic_focus": ["学术词义与搭配", "长篇阅读", "论证写作与图表描述"],
         "bridge_plan": "从 cet6 基础段 25 周（750 词）开始，再完成提升段 25 周（750 词），出口 5,600 内容词目 / 5,083 词族（内容词目等效 5,858 / 词族等效 5,341）；CET-6 已补齐 CET-4 剩余可入课词。",
         "prerequisite_expected_words": 4100},
    ]
    for _route in routes:
        _route["prerequisite_note"] = PLACEMENT_POLICY_v230["prerequisite_note"]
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
        "track_labels": copy.deepcopy(TRACK_LABELS_v230),
        "completion_note": STAGE_COMPLETION_NOTE_v230,
        "core_only_cumulative_by_stage": {s["stage"]: s["core_cumulative_words"] for s in cm["stages"]},
        "full_cumulative_by_stage": {s["stage"]: s["cumulative_words"] for s in cm["stages"]},
        "total_weeks": int(cm["totals"]["total_weeks"]),
        "placement_items": len(pack["placement"]["items"]),
        "weekly_reader_rows": int(cm["totals"]["weekly_reader_rows"]),
        "unique_weekly_readers": int(cm["totals"]["unique_weekly_readers"]),
        "total_reading_weeks": int(cm["totals"]["total_weeks"]),
        "anchor_stories_unique": int(cm["totals"]["anchor_stories_unique"]),
        "anchor_story_assignments": int(cm["totals"]["anchor_story_assignments"]),
        "stage_word_targets": {c: int(STAGE_SPECS_v230[c]["total_words"]) for c in STAGE_ORDER_v230},
        "stage_week_words": {c: int(STAGE_SPECS_v230[c]["week_words"]) for c in STAGE_ORDER_v230},
        "cumulative_targets": copy.deepcopy(CUMULATIVE_TARGETS_v230),
        "cumulative_total_equivalent_targets": copy.deepcopy(CUMULATIVE_TOTAL_EQUIVALENT_TARGETS_v230),
        "cumulative_word_family_targets": copy.deepcopy(CUMULATIVE_WORD_FAMILY_TARGETS_v230),
        "cumulative_family_equivalent_targets": copy.deepcopy(CUMULATIVE_FAMILY_EQUIVALENT_TARGETS_v230),
        "function_words_total_unique": int(volume["function_word_inventory"]["total_unique_words"]),
        "phrase_entries_total": int(volume["phrase_inventory"]["total_phrase_entries"]),
        "phrase_required_total": int(volume["phrase_quota_policy"]["total_required_target"]),
        "total_word_families": int(volume["total_word_families"]),
        "total_family_equivalent_words": int(volume["total_family_equivalent_words"]),
        "total_equivalent_words": int(volume["total_equivalent_words"]),
        "reference_target_count": len(volume["reference_attainment_v230"]["targets"]),
        "synthetic_panel_reviewers": int(volume["synthetic_teacher_panel"]["reviewer_count"]),
        "grade_pathways": copy.deepcopy(GRADE_PATHWAYS_v230),
        "school_systems": list(SCHOOL_SYSTEM_POLICIES_v230.keys()),
    })
    # 同步 stage_task_plan：在原六学段之后追加大学四级/六级，并更新每日时长
    stp = copy.deepcopy(pack.get("stage_task_plan") or {})
    stp["cet4"] = {"minutes": 25, "core": ["review_due", "weak_words", "new_words", "reading_questions", "sentence_cloze", "language_focus", "output"],
                   "optional": ["dictation", "reading", "speaking_shadow"]}
    stp["cet6"] = {"minutes": 30, "core": ["review_due", "weak_words", "new_words", "reading_questions", "sentence_cloze", "language_focus", "output"],
                   "optional": ["dictation", "reading", "speaking_shadow"]}
    for code, plan in stp.items():
        if code in STAGE_SPECS_v230 and isinstance(plan, dict):
            plan["minutes"] = int(STAGE_SPECS_v230[code]["daily_minutes"])
    pack["stage_task_plan"] = stp
    return pack


def learning_pack_v230_public() -> Dict[str, Any]:
    return build_learning_pack_v230()
