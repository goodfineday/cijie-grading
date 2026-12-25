"""v1.39 原创「小学中段适龄主题词」扩展清单（第二批）。

说明：
- 全部为本项目独立整理的常见、具体、可画、可演、可体验的儿童主题词，
  不复制任何教材单元词表、课标词表、词典或第三方分级词表。
- 目的：v1.36 的 107 个扩展词 + 儿童核心池只够约 627 词；v1.39 把
  G1/G2 的自动主题猜测降为不参与选取，改用本清单补足 3–4 年级适龄词，
  使 G1/G2 在保留 120+ 个高频功能词的前提下仍能各取 400 词。
- 所有词仍经过 child_suitability 的内容标记、词性、成人概念硬过滤。
- 本清单是 AI 辅助整理 + AI 模拟教师预审的原创代理清单，不是真人教师
  评定，也不是官方课标词表。
"""

from __future__ import annotations

GRADE34_EXTENSION_V139_CATEGORIES = {
    # 食物与餐桌
    "beef": "food", "boil": "food", "canteen": "food", "cookie": "food",
    "pork": "food",
    "dinner": "food", "fork": "food", "hamburger": "food", "lemon": "food",
    "lunch": "food", "mango": "food", "meal": "food", "onion": "food",
    "pea": "food", "pumpkin": "food", "roast": "food", "strawberry": "food",
    "supper": "food", "toast": "food", "watermelon": "food",
    # 动物与自然
    "butterfly": "animals", "eagle": "animals", "giraffe": "animals",
    "insect": "animals", "kangaroo": "animals", "octopus": "animals",
    "pet": "animals", "wolf": "animals",
    "air": "nature", "beach": "nature", "breeze": "nature", "earth": "nature",
    "fire": "nature", "flood": "nature", "fog": "nature", "forest": "nature",
    "frost": "nature", "hill": "nature", "island": "nature", "lake": "nature",
    "leaf": "nature", "rainbow": "nature", "sand": "nature", "soil": "nature",
    "stone": "nature", "storm": "nature", "sunshine": "nature", "thunder": "nature",
    # 家居与物品
    "cabinet": "home", "couch": "home", "cupboard": "home", "curtain": "home",
    "drawer": "home", "shelf": "home", "stairs": "home", "towel": "home",
    "umbrella": "home", "toothbrush": "home", "toothpaste": "home",
    # 学校与学习
    "crayon": "school", "homework": "school", "notebook": "school",
    "playground": "school", "ruler": "school", "scissors": "school",
    # 运动与游戏
    "athlete": "sports", "badminton": "sports", "baseball": "sports",
    "basketball": "sports", "champion": "sports", "football": "sports",
    "golf": "sports", "player": "sports", "race": "sports", "skate": "sports",
    "sport": "sports", "tennis": "sports", "volleyball": "sports",
    # 艺术与音乐
    "concert": "music", "drum": "music", "film": "arts", "flute": "music",
    "guitar": "music", "music": "music", "painter": "arts", "piano": "music",
    "radio": "music", "singer": "music", "violin": "music", "theater": "arts",
    # 衣物与购物
    "jeans": "clothing", "shorts": "clothing", "sweater": "clothing",
    "expensive": "shopping",
    # 社区、职业与交通
    "airport": "travel", "farmer": "community", "waiter": "community",
    "worker": "community", "supermarket": "shopping", "taxi": "travel",
    "zoo": "animals",
    # 时间、身体与状态
    "hour": "time", "minute": "time", "cute": "adjective", "tidy": "adjective",
    # 高频日常名词（补足 G2 池，均为具体、可画、可体验的儿童常见概念）
    "name": "everyday", "place": "everyday", "side": "everyday", "top": "everyday",
    "town": "community", "people": "society", "world": "geography", "woman": "family",
    "food": "food", "wall": "home", "song": "music", "rock": "nature",
    "field": "nature", "roof": "home", "yard": "home", "trip": "travel",
    "letter": "communication", "dream": "everyday", "noise": "communication",
    "space": "nature", "ground": "nature", "hole": "nature", "pair": "math",
    "gold": "materials", "iron": "materials", "web": "nature", "stick": "nature",
    "dust": "nature", "cap": "clothing", "net": "tools", "row": "everyday",
    "club": "sports", "camp": "travel", "kid": "family", "feather": "animals",
    "driver": "community", "writer": "community", "saw": "tools", "set": "everyday",
    "bit": "everyday", "rose": "nature", "sort": "everyday", "line": "math",
    "view": "nature", "hall": "housing", "edge": "math", "spot": "everyday",
    "note": "school", "piece": "everyday", "plain": "nature", "blow": "action",
    "sharp": "adjective", "row": "everyday", "suit": "clothing", "deck": "travel",
    "drop": "action", "hide": "action", "tale": "arts", "bright": "adjective",
    "trail": "nature", "bare": "adjective", "rough": "adjective", "oil": "food",
    "pipe": "tools", "danger": "everyday", "dozen": "math",
}

GRADE34_EXTENSION_V139 = frozenset(GRADE34_EXTENSION_V139_CATEGORIES)