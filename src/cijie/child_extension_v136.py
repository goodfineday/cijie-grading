"""v1.36 原创「小学中段（3–4 年级）适龄扩展词」清单。

说明：
- 这是一份**本项目独立整理**的校园与日常生活主题词清单，不复制任何教材
  单元词表、课标词表、词典或第三方分级词表；主题与选词理由均为原创。
- 用途：v1.35 的儿童适龄池（child_language.py）只有 674 个 `child_tier<3`
  的词，导致 G1 拿满 400 后 G2 只剩 274。v1.36 为这些常见、具体、可画可演
  的 3–4 年级主题词增加 `tier 2` 候选，使儿童池达到 800，G1/G2 各 400。
- 安全约束：所有词在进入清单前均检查 `content_flag == none`、词性为儿童
  可接受词类、无成人主题；实际分配时仍经过 `child_suitability` 的硬过滤。
- 局限：这是 AI 辅助整理 + AI 模拟教师预审的原创代理清单，不是真人教师
  评定，也不是官方课标词表；学校正式使用前建议由本地教师复核。
"""

from __future__ import annotations

# 词 -> 原创主题分组（仅用于审校与统计，不参与打分）
GRADE34_EXTENSION_CATEGORIES = {
    # 食物与饮品
    "breakfast": "food", "hamburger": "food", "cookie": "food", "pie": "food",
    "onion": "food", "pumpkin": "food", "pea": "food", "nut": "food",
    # 餐具与家居
    "bottle": "home", "bowl": "home", "fork": "home", "pot": "home", "pan": "home",
    "mirror": "home", "towel": "home", "blanket": "home", "pillow": "home",
    "soap": "home", "toothbrush": "home", "toothpaste": "home", "comb": "home",
    # 身体与颜色
    "tongue": "body", "color": "body", "thousand": "math",
    # 常用形容词与副词
    "friendly": "adjective", "busy": "adjective", "free": "adjective",
    "funny": "adjective", "heavy": "adjective", "answer": "school",
    "up": "preposition", "down": "preposition", "in": "preposition",
    "on": "preposition", "under": "preposition", "behind": "preposition",
    "between": "preposition", "near": "preposition",
    # 学校生活与学科
    "class": "school", "pupil": "school", "photo": "school", "math": "school",
    "english": "school", "chinese": "school", "art": "school", "science": "school",
    # 运动与交通
    "basketball": "sports", "volleyball": "sports", "badminton": "sports",
    "bicycle": "transport", "taxi": "transport",
    # 社区与职业
    "doctor": "community", "worker": "community", "police": "community",
    "policeman": "community",
    # 身边的具体名词（自然、动物、场所、物品）
    "shore": "nature", "path": "nature", "seat": "object", "gate": "object",
    "board": "object", "sign": "object", "skin": "body", "mile": "measure",
    "bell": "object", "rope": "object", "tent": "object", "mud": "nature",
    "cave": "nature", "corn": "nature", "bush": "nature", "cart": "object",
    "lamb": "animal", "stream": "nature", "van": "transport", "flag": "object",
    "hotel": "place", "square": "math", "ocean": "nature", "joke": "everyday",
    "dig": "action", "shadow": "nature", "fence": "object", "wheel": "object",
    "bone": "body", "hen": "animal", "circle": "math", "pool": "place",
    "shell": "nature", "mail": "communication", "lip": "body",
    "stove": "object", "sheet": "object", "basket": "object", "belt": "clothing",
    "prize": "school", "cheer": "action", "fetch": "action", "sink": "object",
    "lend": "action", "spell": "school", "coach": "community", "candle": "object",
    "sunset": "nature", "thumb": "body", "flour": "food", "excuse": "everyday",
    "pepper": "food",
}

# 供 child_language.py 快速判断；保持 frozenset 不可变。
GRADE34_EXTENSION = frozenset(GRADE34_EXTENSION_CATEGORIES)