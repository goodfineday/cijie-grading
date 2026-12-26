"""原创核心释义、例句种子库（v1.15）。

所有中文释义与英文例句均由本项目独立撰写，不复制任何词典释义、教材课文、
练习册例句或教材角色。它是「可商用原创内容」的种子层，按同一格式可持续扩充。
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

CORE_ENTRIES: List[Dict[str, str]] = []

CORE_ENTRIES += [
    {"word": "apple", "meaning_zh": "苹果", "example_original": "I put a red apple in my lunch box.", "grade_band": "G1"},
    {"word": "book", "meaning_zh": "书；书本", "example_original": "This book has a map of the stars.", "grade_band": "G1"},
    {"word": "cat", "meaning_zh": "猫", "example_original": "The cat sleeps under the wooden chair.", "grade_band": "G1"},
    {"word": "dog", "meaning_zh": "狗", "example_original": "Our dog waits by the garden gate.", "grade_band": "G1"},
    {"word": "bird", "meaning_zh": "鸟", "example_original": "A small bird sings on the windowsill.", "grade_band": "G1"},
    {"word": "fish", "meaning_zh": "鱼；钓鱼", "example_original": "Five fish swim near the quiet rocks.", "grade_band": "G1"},
    {"word": "water", "meaning_zh": "水", "example_original": "Please bring a bottle of water to the park.", "grade_band": "G1"},
    {"word": "milk", "meaning_zh": "牛奶", "example_original": "Warm milk tastes good on a cold night.", "grade_band": "G1"},
    {"word": "bread", "meaning_zh": "面包", "example_original": "We shared warm bread after the walk.", "grade_band": "G1"},
    {"word": "rice", "meaning_zh": "米饭；稻米", "example_original": "The bowl of rice is still steaming.", "grade_band": "G1"},
    {"word": "egg", "meaning_zh": "蛋；鸡蛋", "example_original": "She cooked an egg for breakfast.", "grade_band": "G1"},
    {"word": "cake", "meaning_zh": "蛋糕", "example_original": "The lemon cake smells wonderful.", "grade_band": "G1"},
    {"word": "family", "meaning_zh": "家庭；家人", "example_original": "My family plays cards on rainy evenings.", "grade_band": "G1"},
    {"word": "mother", "meaning_zh": "母亲；妈妈", "example_original": "My mother grows herbs by the kitchen door.", "grade_band": "G1"},
    {"word": "father", "meaning_zh": "父亲；爸爸", "example_original": "My father fixes my bike on Sundays.", "grade_band": "G1"},
    {"word": "sister", "meaning_zh": "姐妹", "example_original": "My sister paints bright flowers on old boxes.", "grade_band": "G1"},
    {"word": "brother", "meaning_zh": "兄弟", "example_original": "Her brother builds small boats from paper.", "grade_band": "G1"},
    {"word": "friend", "meaning_zh": "朋友", "example_original": "A good friend listens before giving advice.", "grade_band": "G1"},
    {"word": "home", "meaning_zh": "家；住所", "example_original": "After the trip, home felt warm and safe.", "grade_band": "G1"},
    {"word": "house", "meaning_zh": "房子", "example_original": "A white house stands beside the river.", "grade_band": "G1"},
    {"word": "school", "meaning_zh": "学校", "example_original": "Our school has a small garden behind it.", "grade_band": "G1"},
    {"word": "teacher", "meaning_zh": "教师；老师", "example_original": "The teacher drew a simple map on the board.", "grade_band": "G1"},
    {"word": "student", "meaning_zh": "学生", "example_original": "Each student chose one word for the poster.", "grade_band": "G1"},
    {"word": "class", "meaning_zh": "班级；课", "example_original": "Our class meets in the bright room upstairs.", "grade_band": "G1"},
    {"word": "lesson", "meaning_zh": "课；教训", "example_original": "Today's lesson is about asking for help.", "grade_band": "G1"},
    {"word": "pen", "meaning_zh": "钢笔；笔", "example_original": "I lent him my blue pen for the form.", "grade_band": "G1"},
    {"word": "pencil", "meaning_zh": "铅笔", "example_original": "The pencil rolled under the desk.", "grade_band": "G1"},
    {"word": "desk", "meaning_zh": "书桌；课桌", "example_original": "A small lamp sits on my desk.", "grade_band": "G1"},
    {"word": "chair", "meaning_zh": "椅子", "example_original": "Please pull the chair closer to the table.", "grade_band": "G1"},
    {"word": "bag", "meaning_zh": "包；袋子", "example_original": "My bag is light because I packed only two books.", "grade_band": "G1"},
    {"word": "ball", "meaning_zh": "球", "example_original": "The ball bounced off the garden wall.", "grade_band": "G1"},
    {"word": "game", "meaning_zh": "游戏；比赛", "example_original": "We made a word game for the whole class.", "grade_band": "G1"},
    {"word": "play", "meaning_zh": "玩；演奏；比赛", "example_original": "They play chess after dinner on Fridays.", "grade_band": "G1"},
    {"word": "read", "meaning_zh": "读；阅读", "example_original": "I read one short story before bed.", "grade_band": "G1"},
    {"word": "write", "meaning_zh": "写；书写", "example_original": "I write three sentences in my diary each night.", "grade_band": "G1"},
    {"word": "listen", "meaning_zh": "听；倾听", "example_original": "Listen carefully to the second question.", "grade_band": "G1"},
    {"word": "speak", "meaning_zh": "说；讲话", "example_original": "She can speak clearly in front of the class.", "grade_band": "G1"},
    {"word": "walk", "meaning_zh": "走；步行", "example_original": "We walk to the library every Wednesday.", "grade_band": "G1"},
    {"word": "run", "meaning_zh": "跑；运行", "example_original": "The children run across the playground.", "grade_band": "G1"},
    {"word": "jump", "meaning_zh": "跳；跳跃", "example_original": "The rabbit can jump over the small box.", "grade_band": "G1"},
    {"word": "swim", "meaning_zh": "游泳", "example_original": "I swim in the pool before breakfast.", "grade_band": "G1"},
    {"word": "sing", "meaning_zh": "唱歌", "example_original": "We sing a short song at the end of the party.", "grade_band": "G1"},
    {"word": "dance", "meaning_zh": "跳舞；舞蹈", "example_original": "They dance together when the music starts.", "grade_band": "G1"},
    {"word": "eat", "meaning_zh": "吃", "example_original": "Eat some fruit before you go outside.", "grade_band": "G1"},
    {"word": "drink", "meaning_zh": "喝；饮料", "example_original": "Drink water after the long race.", "grade_band": "G1"},
    {"word": "sleep", "meaning_zh": "睡觉；睡眠", "example_original": "The baby will sleep after the story.", "grade_band": "G1"},
    {"word": "happy", "meaning_zh": "快乐的；高兴的", "example_original": "I feel happy when my friends arrive.", "grade_band": "G1"},
    {"word": "sad", "meaning_zh": "难过的；悲伤的", "example_original": "He looked sad when the bird flew away.", "grade_band": "G1"},
    {"word": "angry", "meaning_zh": "生气的", "example_original": "She was angry for a moment, then smiled.", "grade_band": "G1"},
    {"word": "afraid", "meaning_zh": "害怕的", "example_original": "My little cousin is afraid of loud thunder.", "grade_band": "G1"},
    {"word": "love", "meaning_zh": "爱；喜爱", "example_original": "I love the smell of rain on dry earth.", "grade_band": "G1"},
    {"word": "help", "meaning_zh": "帮助", "example_original": "Can you help me carry these chairs?", "grade_band": "G1"},
    {"word": "kind", "meaning_zh": "友善的；种类", "example_original": "It was kind of you to share your umbrella.", "grade_band": "G1"},
    {"word": "good", "meaning_zh": "好的", "example_original": "That is a good idea for the class project.", "grade_band": "G1"},
    {"word": "bad", "meaning_zh": "坏的；糟糕的", "example_original": "The weather turned bad before noon.", "grade_band": "G1"},
    {"word": "big", "meaning_zh": "大的", "example_original": "A big cloud moved over the hill.", "grade_band": "G1"},
    {"word": "small", "meaning_zh": "小的", "example_original": "She keeps a small notebook in her pocket.", "grade_band": "G1"},
    {"word": "long", "meaning_zh": "长的；长时间", "example_original": "The bridge is long and narrow.", "grade_band": "G1"},
    {"word": "short", "meaning_zh": "短的；矮的", "example_original": "We took a short break after lunch.", "grade_band": "G1"},
    {"word": "old", "meaning_zh": "旧的；年老的", "example_original": "An old clock hangs in the hall.", "grade_band": "G1"},
    {"word": "new", "meaning_zh": "新的", "example_original": "My new shoes are comfortable.", "grade_band": "G1"},
]

CORE_ENTRIES += [
    {"word": "hot", "meaning_zh": "热的", "example_original": "The soup is too hot to drink now.", "grade_band": "G1"},
    {"word": "cold", "meaning_zh": "冷的；感冒", "example_original": "The cold wind pushed the door shut.", "grade_band": "G1"},
    {"word": "day", "meaning_zh": "天；白天", "example_original": "It was a clear day with a light breeze.", "grade_band": "G1"},
    {"word": "night", "meaning_zh": "夜晚", "example_original": "The moon looked bright last night.", "grade_band": "G1"},
    {"word": "morning", "meaning_zh": "早晨；上午", "example_original": "I drink tea every morning.", "grade_band": "G1"},
    {"word": "week", "meaning_zh": "星期；周", "example_original": "We have art class twice a week.", "grade_band": "G1"},
    {"word": "year", "meaning_zh": "年；年份", "example_original": "This year we planted three young trees.", "grade_band": "G1"},
    {"word": "time", "meaning_zh": "时间；次数", "example_original": "Do we have time to visit the museum?", "grade_band": "G1"},
    {"word": "sun", "meaning_zh": "太阳", "example_original": "The sun came out after the rain.", "grade_band": "G1"},
    {"word": "moon", "meaning_zh": "月亮", "example_original": "A thin moon hung above the trees.", "grade_band": "G1"},
    {"word": "star", "meaning_zh": "星星；明星", "example_original": "One star was visible above the roof.", "grade_band": "G1"},
    {"word": "sky", "meaning_zh": "天空", "example_original": "The sky turned orange at sunset.", "grade_band": "G1"},
    {"word": "rain", "meaning_zh": "雨；下雨", "example_original": "The rain tapped softly on the window.", "grade_band": "G1"},
    {"word": "snow", "meaning_zh": "雪；下雪", "example_original": "Snow covered the quiet street.", "grade_band": "G1"},
    {"word": "wind", "meaning_zh": "风", "example_original": "A warm wind came through the open window.", "grade_band": "G1"},
    {"word": "tree", "meaning_zh": "树", "example_original": "A tall tree shades the bench.", "grade_band": "G1"},
    {"word": "flower", "meaning_zh": "花", "example_original": "This flower opens in the early morning.", "grade_band": "G1"},
    {"word": "grass", "meaning_zh": "草；草地", "example_original": "The grass is wet with morning dew.", "grade_band": "G1"},
    {"word": "river", "meaning_zh": "河；河流", "example_original": "A small boat moved down the river.", "grade_band": "G1"},
    {"word": "mountain", "meaning_zh": "山；山脉", "example_original": "The mountain looks blue from far away.", "grade_band": "G1"},
    {"word": "sea", "meaning_zh": "海；海洋", "example_original": "We watched the sea from the hill.", "grade_band": "G1"},
    {"word": "city", "meaning_zh": "城市", "example_original": "The city is busy in the evening.", "grade_band": "G1"},
    {"word": "road", "meaning_zh": "路；道路", "example_original": "The road leads to a small farm.", "grade_band": "G1"},
    {"word": "car", "meaning_zh": "汽车", "example_original": "Their car is parked beside the gate.", "grade_band": "G1"},
    {"word": "bus", "meaning_zh": "公共汽车", "example_original": "The bus stops near the post office.", "grade_band": "G1"},
    {"word": "train", "meaning_zh": "火车；训练", "example_original": "The train arrived five minutes late.", "grade_band": "G1"},
    {"word": "bike", "meaning_zh": "自行车", "example_original": "My bike has a new bell.", "grade_band": "G1"},
    {"word": "plane", "meaning_zh": "飞机；平面", "example_original": "The plane flew above the clouds.", "grade_band": "G1"},
    {"word": "boat", "meaning_zh": "小船", "example_original": "A wooden boat rested on the lake.", "grade_band": "G1"},
    {"word": "map", "meaning_zh": "地图", "example_original": "The map shows a path to the beach.", "grade_band": "G1"},
    {"word": "phone", "meaning_zh": "电话；手机", "example_original": "My phone is on the table.", "grade_band": "G1"},
    {"word": "computer", "meaning_zh": "计算机；电脑", "example_original": "The computer needs a new password.", "grade_band": "G2"},
    {"word": "internet", "meaning_zh": "互联网", "example_original": "We used the internet to check the bus time.", "grade_band": "G2"},
    {"word": "money", "meaning_zh": "钱；货币", "example_original": "She saved money for a new dictionary.", "grade_band": "G2"},
    {"word": "shop", "meaning_zh": "商店；购物", "example_original": "The shop closes at six on Sundays.", "grade_band": "G1"},
    {"word": "buy", "meaning_zh": "购买", "example_original": "I want to buy a notebook and two pens.", "grade_band": "G1"},
    {"word": "sell", "meaning_zh": "卖；出售", "example_original": "They sell fresh fruit at the corner.", "grade_band": "G2"},
    {"word": "price", "meaning_zh": "价格", "example_original": "The price is lower than I expected.", "grade_band": "G2"},
    {"word": "cheap", "meaning_zh": "便宜的", "example_original": "This bag is cheap but very strong.", "grade_band": "G2"},
    {"word": "expensive", "meaning_zh": "昂贵的", "example_original": "The red coat is too expensive for me.", "grade_band": "G2"},
    {"word": "doctor", "meaning_zh": "医生", "example_original": "The doctor told him to rest for two days.", "grade_band": "G1"},
    {"word": "nurse", "meaning_zh": "护士", "example_original": "The nurse checked the boy's temperature.", "grade_band": "G2"},
    {"word": "hospital", "meaning_zh": "医院", "example_original": "The new hospital is near the station.", "grade_band": "G2"},
    {"word": "medicine", "meaning_zh": "药；医学", "example_original": "Take the medicine after dinner.", "grade_band": "G2"},
    {"word": "healthy", "meaning_zh": "健康的", "example_original": "Walking daily helps me stay healthy.", "grade_band": "G2"},
    {"word": "sick", "meaning_zh": "生病的；不适的", "example_original": "He felt sick after the long bus ride.", "grade_band": "G2"},
    {"word": "head", "meaning_zh": "头；头部", "example_original": "She nodded her head and smiled.", "grade_band": "G1"},
    {"word": "hand", "meaning_zh": "手", "example_original": "Raise your hand if you know the answer.", "grade_band": "G1"},
    {"word": "foot", "meaning_zh": "脚；英尺", "example_original": "He hurt his foot while playing football.", "grade_band": "G1"},
    {"word": "eye", "meaning_zh": "眼睛", "example_original": "Keep an eye on the soup for a minute.", "grade_band": "G1"},
    {"word": "ear", "meaning_zh": "耳朵", "example_original": "The rabbit's long ear moved slightly.", "grade_band": "G2"},
    {"word": "nose", "meaning_zh": "鼻子", "example_original": "The cold air made my nose red.", "grade_band": "G2"},
    {"word": "mouth", "meaning_zh": "嘴；口", "example_original": "He opened his mouth to speak.", "grade_band": "G1"},
    {"word": "heart", "meaning_zh": "心脏；内心", "example_original": "Her heart beat fast before the race.", "grade_band": "G2"},
    {"word": "red", "meaning_zh": "红色的；红色", "example_original": "She wore a red scarf in winter.", "grade_band": "G1"},
    {"word": "blue", "meaning_zh": "蓝色的；蓝色", "example_original": "The sky is deep blue today.", "grade_band": "G1"},
    {"word": "green", "meaning_zh": "绿色的；绿色", "example_original": "The hills are green after the rain.", "grade_band": "G1"},
    {"word": "yellow", "meaning_zh": "黄色的；黄色", "example_original": "A yellow leaf fell on the path.", "grade_band": "G1"},
    {"word": "black", "meaning_zh": "黑色的；黑色", "example_original": "He carried a black umbrella.", "grade_band": "G1"},
    {"word": "white", "meaning_zh": "白色的；白色", "example_original": "The white board is clean now.", "grade_band": "G1"},
    {"word": "music", "meaning_zh": "音乐", "example_original": "Soft music played in the hall.", "grade_band": "G1"},
]

CORE_ENTRIES += [
    {"word": "song", "meaning_zh": "歌曲", "example_original": "This song makes me think of summer.", "grade_band": "G1"},
    {"word": "picture", "meaning_zh": "图画；照片", "example_original": "A picture of the sea hangs by the door.", "grade_band": "G1"},
    {"word": "story", "meaning_zh": "故事", "example_original": "Grandpa told a story about a clever fox.", "grade_band": "G1"},
    {"word": "question", "meaning_zh": "问题", "example_original": "That question is harder than it looks.", "grade_band": "G2"},
    {"word": "answer", "meaning_zh": "回答；答案", "example_original": "Write your answer in a full sentence.", "grade_band": "G1"},
    {"word": "open", "meaning_zh": "打开；开放的", "example_original": "Please open the window for some fresh air.", "grade_band": "G1"},
    {"word": "close", "meaning_zh": "关闭；接近的", "example_original": "Close the book and look at the board.", "grade_band": "G1"},
    {"word": "give", "meaning_zh": "给；提供", "example_original": "Give me a minute to find the key.", "grade_band": "G1"},
    {"word": "take", "meaning_zh": "拿；带走；乘坐", "example_original": "Please take this box to the reading room.", "grade_band": "G1"},
    {"word": "make", "meaning_zh": "制作；使成为", "example_original": "We make fresh juice every Sunday.", "grade_band": "G1"},
    {"word": "find", "meaning_zh": "找到；发现", "example_original": "I hope we find the missing glove.", "grade_band": "G1"},
    {"word": "think", "meaning_zh": "想；认为", "example_original": "I think the blue one looks better.", "grade_band": "G1"},
    {"word": "know", "meaning_zh": "知道；认识", "example_original": "Do you know the way to the station?", "grade_band": "G1"},
    {"word": "understand", "meaning_zh": "理解；明白", "example_original": "I understand the rule now.", "grade_band": "G2"},
    {"word": "remember", "meaning_zh": "记得；记住", "example_original": "Remember to bring your notebook tomorrow.", "grade_band": "G2"},
    {"word": "forget", "meaning_zh": "忘记", "example_original": "Don't forget your key.", "grade_band": "G2"},
    {"word": "choose", "meaning_zh": "选择", "example_original": "Choose one topic for your short talk.", "grade_band": "G2"},
    {"word": "try", "meaning_zh": "尝试；努力", "example_original": "Try again after a short rest.", "grade_band": "G1"},
    {"word": "practice", "meaning_zh": "练习；实践", "example_original": "Daily practice makes speaking easier.", "grade_band": "G2"},
    {"word": "learn", "meaning_zh": "学习；学会", "example_original": "We learn new words through short stories.", "grade_band": "G1"},
    {"word": "teach", "meaning_zh": "教；讲授", "example_original": "She will teach us a simple song.", "grade_band": "G2"},
    {"word": "study", "meaning_zh": "学习；研究", "example_original": "I study best in the quiet library.", "grade_band": "G1"},
    {"word": "work", "meaning_zh": "工作；作品；起作用", "example_original": "My aunt will work from home today.", "grade_band": "G1"},
    {"word": "job", "meaning_zh": "工作；职业", "example_original": "He found a job near the river.", "grade_band": "G1"},
    {"word": "office", "meaning_zh": "办公室", "example_original": "The office is on the third floor.", "grade_band": "G2"},
    {"word": "meeting", "meaning_zh": "会议；集会", "example_original": "The meeting starts at nine.", "grade_band": "G2"},
    {"word": "travel", "meaning_zh": "旅行；行进", "example_original": "They travel by train every summer.", "grade_band": "G2"},
    {"word": "ticket", "meaning_zh": "票；车票", "example_original": "Keep your ticket until the ride ends.", "grade_band": "G2"},
    {"word": "hotel", "meaning_zh": "旅馆；酒店", "example_original": "Our hotel is close to the beach.", "grade_band": "G2"},
    {"word": "holiday", "meaning_zh": "假日；节日", "example_original": "The holiday passed too quickly.", "grade_band": "G2"},
    {"word": "weather", "meaning_zh": "天气", "example_original": "The weather changed during our walk.", "grade_band": "G1"},
    {"word": "spring", "meaning_zh": "春天；泉水", "example_original": "In spring, the garden fills with birds.", "grade_band": "G1"},
    {"word": "summer", "meaning_zh": "夏天", "example_original": "We swim every summer afternoon.", "grade_band": "G1"},
    {"word": "autumn", "meaning_zh": "秋天", "example_original": "Autumn leaves covered the path.", "grade_band": "G2"},
    {"word": "winter", "meaning_zh": "冬天", "example_original": "Winter mornings are dark and quiet.", "grade_band": "G1"},
]

from .core_content_g1 import G1_ENTRIES
from .core_content_g1_plus import G1_PLUS_ENTRIES
from .core_content_g1_v118 import G1_V118_ENTRIES
from .core_content_v118 import CORE_V118_ENTRIES
from .core_content_g2_v118 import CORE_G2_V118_ENTRIES
from .core_content_g3_v119 import CORE_G3_V119_ENTRIES
from .core_content_g3_v120 import CORE_G3_V120_ENTRIES
from .core_content_g3_v121a import CORE_G3_V121A_ENTRIES
from .core_content_g3_v121b import CORE_G3_V121B_ENTRIES
from .core_content_g3_v121c import CORE_G3_V121C_ENTRIES
from .core_content_g3_v121d import CORE_G3_V121D_ENTRIES
from .core_content_g4_v120 import CORE_G4_V120_ENTRIES
from .core_content_g4_v121 import CORE_G4_V121_ENTRIES
from .core_content_g4_v121b import CORE_G4_V121B_ENTRIES
from .core_content_g5_v121 import CORE_G5_V121_ENTRIES
from .core_content_g5_v121b import CORE_G5_V121B_ENTRIES
from .core_content_g2_v121 import CORE_G2_V121_ENTRIES
from .core_content_g4_v122a import CORE_G4_V122A_ENTRIES
from .core_content_g4_v122b import CORE_G4_V122B_ENTRIES
from .core_content_g4_v122c import CORE_G4_V122C_ENTRIES
from .core_content_g4_v122d import CORE_G4_V122D_ENTRIES
from .core_content_g4_v122e import CORE_G4_V122E_ENTRIES
from .core_content_g5_v122a import CORE_G5_V122A_ENTRIES
from .core_content_g5_v122b import CORE_G5_V122B_ENTRIES
from .core_content_g5_v122c import CORE_G5_V122C_ENTRIES
from .core_content_g5_v122d import CORE_G5_V122D_ENTRIES
from .core_content_g5_v123a import CORE_G5_V123A_ENTRIES
from .core_content_g5_v123b import CORE_G5_V123B_ENTRIES
from .core_content_g5_v123c import CORE_G5_V123C_ENTRIES
from .core_content_g6_v123a import CORE_G6_V123A_ENTRIES
from .core_content_g7_v123a import CORE_G7_V123A_ENTRIES
from .core_content_g5_v124a import CORE_G5_V124A_ENTRIES
from .core_content_g5_v124b import CORE_G5_V124B_ENTRIES
from .core_content_g5_v124c import CORE_G5_V124C_ENTRIES
from .core_content_g6_v124a import CORE_G6_V124A_ENTRIES
from .core_content_g7_v124a import CORE_G7_V124A_ENTRIES
from .core_content_g5_v125a import CORE_G5_V125A_ENTRIES
from .core_content_g5_v125b import CORE_G5_V125B_ENTRIES
from .core_content_g5_v125c import CORE_G5_V125C_ENTRIES
from .core_content_g5_v125d import CORE_G5_V125D_ENTRIES
from .core_content_g6_v125a import CORE_G6_V125A_ENTRIES
from .core_content_g6_v125b import CORE_G6_V125B_ENTRIES
from .core_content_g7_v125a import CORE_G7_V125A_ENTRIES
from .core_content_g7_v125b import CORE_G7_V125B_ENTRIES
from .core_content_v119 import CORE_V119_ENTRIES
from .core_content_g6_v126a import CORE_G6_V126A_ENTRIES
from .core_content_g7_v126a import CORE_G7_V126A_ENTRIES
from .core_content_g6_v127a import CORE_G6_V127A_ENTRIES
from .core_content_g7_v127a import CORE_G7_V127A_ENTRIES
from .core_content_v131 import (
    CORE_G5_V131_ENTRIES,
    CORE_G6_V131_ENTRIES,
    CORE_G7_V131_ENTRIES,
)
from .core_content_v132 import (
    CORE_G5_V132_ENTRIES,
    CORE_G6_V132_ENTRIES,
    CORE_G7_V132_ENTRIES,
)
from .core_content_v133 import (
    CORE_G6_V133_ENTRIES,
    CORE_G7_V133_ENTRIES,
)
from .core_content_v135 import (
    CORE_G6_V135_ENTRIES,
    CORE_G7_V135_ENTRIES,
)
from .core_content_v136 import CORE_G2_V136_ENTRIES
from .core_content_v137 import CORE_G3_V137_ENTRIES, CORE_G4_V137_ENTRIES
from .core_content_v138 import CORE_G5_V138_ENTRIES
from .core_content_v141 import CORE_V141_ENTRIES
from .core_content_v142 import CORE_V142_ENTRIES
from .core_content_v142_g67 import CORE_V142_G67_ENTRIES
from .core_content_v143 import ENTRIES as CORE_V143_ENTRIES
from .core_content_v144 import ENTRIES as CORE_V144_ENTRIES
from .core_content_v145 import ENTRIES as CORE_V145_ENTRIES
from .core_content_v146 import ENTRIES as CORE_V146_ENTRIES
from .core_content_v147 import ENTRIES as CORE_V147_ENTRIES
from .core_content_v148 import CORE_V148_ENTRIES
from .core_content_v149 import CORE_V149_ENTRIES
from .core_content_v150 import CORE_V150_ENTRIES
from .core_content_v151 import CORE_V151_ENTRIES
from .core_content_v160 import CORE_V160_ENTRIES

_existing_words = {e["word"] for e in CORE_ENTRIES}
for _w, _meaning, _example in list(G1_ENTRIES) + list(G1_PLUS_ENTRIES) + list(G1_V118_ENTRIES) + list(CORE_V118_ENTRIES):
    if _w not in _existing_words:
        CORE_ENTRIES.append(
            {
                "word": _w,
                "meaning_zh": _meaning,
                "example_original": _example,
                "grade_band": "G1",
            }
        )
        _existing_words.add(_w)

for _w, _meaning, _example in CORE_G2_V118_ENTRIES:
    if _w not in _existing_words:
        CORE_ENTRIES.append(
            {
                "word": _w,
                "meaning_zh": _meaning,
                "example_original": _example,
                "grade_band": "G2",
            }
        )
        _existing_words.add(_w)

for _w, _meaning, _example in CORE_V119_ENTRIES:
    if _w not in _existing_words:
        CORE_ENTRIES.append(
            {
                "word": _w,
                "meaning_zh": _meaning,
                "example_original": _example,
                "grade_band": "G2",
            }
        )
        _existing_words.add(_w)

for _w, _meaning, _example in CORE_G2_V136_ENTRIES:
    if _w not in _existing_words:
        CORE_ENTRIES.append(
            {
                "word": _w,
                "meaning_zh": _meaning,
                "example_original": _example,
                "grade_band": "G2",
            }
        )
        _existing_words.add(_w)

for _w, _meaning, _example in list(CORE_G3_V137_ENTRIES):
    if _w not in _existing_words:
        CORE_ENTRIES.append(
            {"word": _w, "meaning_zh": _meaning, "example_original": _example, "grade_band": "G3"}
        )
        _existing_words.add(_w)

for _w, _meaning, _example in list(CORE_G4_V137_ENTRIES):
    if _w not in _existing_words:
        CORE_ENTRIES.append(
            {"word": _w, "meaning_zh": _meaning, "example_original": _example, "grade_band": "G4"}
        )
        _existing_words.add(_w)

for _w, _meaning, _example in list(CORE_G5_V138_ENTRIES):
    if _w not in _existing_words:
        CORE_ENTRIES.append(
            {"word": _w, "meaning_zh": _meaning, "example_original": _example, "grade_band": "G5"}
        )
        _existing_words.add(_w)

for _w, _meaning, _example in CORE_G3_V119_ENTRIES:
    if _w not in _existing_words:
        CORE_ENTRIES.append(
            {
                "word": _w,
                "meaning_zh": _meaning,
                "example_original": _example,
                "grade_band": "G3",
            }
        )
        _existing_words.add(_w)

for _entries, _grade in ((CORE_G3_V120_ENTRIES, "G3"), (CORE_G4_V120_ENTRIES, "G4")):
    for _w, _meaning, _example in _entries:
        if _w not in _existing_words:
            CORE_ENTRIES.append(
                {
                    "word": _w,
                    "meaning_zh": _meaning,
                    "example_original": _example,
                    "grade_band": _grade,
                }
            )
            _existing_words.add(_w)

for _entries in (
    CORE_G3_V121A_ENTRIES,
    CORE_G3_V121B_ENTRIES,
    CORE_G3_V121C_ENTRIES,
    CORE_G3_V121D_ENTRIES,
):
    for _w, _meaning, _example in _entries:
        if _w not in _existing_words:
            CORE_ENTRIES.append(
                {
                    "word": _w,
                    "meaning_zh": _meaning,
                    "example_original": _example,
                    "grade_band": "G3",
                }
            )
            _existing_words.add(_w)

for _entries, _grade in ((CORE_G2_V121_ENTRIES, "G2"), (CORE_G4_V121_ENTRIES, "G4"), (CORE_G4_V121B_ENTRIES, "G4"), (CORE_G5_V121_ENTRIES, "G5"), (CORE_G5_V121B_ENTRIES, "G5")):
    for _w, _meaning, _example in _entries:
        if _w not in _existing_words:
            CORE_ENTRIES.append(
                {
                    "word": _w,
                    "meaning_zh": _meaning,
                    "example_original": _example,
                    "grade_band": _grade,
                }
            )
            _existing_words.add(_w)

for _entries, _grade in (
    (CORE_G4_V122A_ENTRIES, "G4"), (CORE_G4_V122B_ENTRIES, "G4"),
    (CORE_G4_V122C_ENTRIES, "G4"), (CORE_G4_V122D_ENTRIES, "G4"),
    (CORE_G4_V122E_ENTRIES, "G4"),
):
    for _w, _meaning, _example in _entries:
        if _w not in _existing_words:
            CORE_ENTRIES.append(
                {
                    "word": _w,
                    "meaning_zh": _meaning,
                    "example_original": _example,
                    "grade_band": _grade,
                }
            )
            _existing_words.add(_w)

for _entries, _grade in (
    (CORE_G5_V122A_ENTRIES, "G5"), (CORE_G5_V122B_ENTRIES, "G5"),
    (CORE_G5_V122C_ENTRIES, "G5"), (CORE_G5_V122D_ENTRIES, "G5"),
    (CORE_G5_V123A_ENTRIES, "G5"), (CORE_G5_V123B_ENTRIES, "G5"),
    (CORE_G5_V123C_ENTRIES, "G5"), (CORE_G6_V123A_ENTRIES, "G6"),
    (CORE_G7_V123A_ENTRIES, "G7"),
    (CORE_G5_V124A_ENTRIES, "G5"), (CORE_G5_V124B_ENTRIES, "G5"),
    (CORE_G5_V124C_ENTRIES, "G5"), (CORE_G6_V124A_ENTRIES, "G6"),
    (CORE_G7_V124A_ENTRIES, "G7"),
    (CORE_G5_V125A_ENTRIES, "G5"), (CORE_G5_V125B_ENTRIES, "G5"),
    (CORE_G5_V125C_ENTRIES, "G5"), (CORE_G5_V125D_ENTRIES, "G5"),
    (CORE_G6_V125A_ENTRIES, "G6"), (CORE_G6_V125B_ENTRIES, "G6"),
    (CORE_G7_V125A_ENTRIES, "G7"), (CORE_G7_V125B_ENTRIES, "G7"),
    (CORE_G6_V126A_ENTRIES, "G6"), (CORE_G7_V126A_ENTRIES, "G7"),
    (CORE_G6_V127A_ENTRIES, "G6"), (CORE_G7_V127A_ENTRIES, "G7"),
    (CORE_G5_V131_ENTRIES, "G5"), (CORE_G6_V131_ENTRIES, "G6"), (CORE_G7_V131_ENTRIES, "G7"),
    (CORE_G5_V132_ENTRIES, "G5"), (CORE_G6_V132_ENTRIES, "G6"), (CORE_G7_V132_ENTRIES, "G7"),
    (CORE_G6_V133_ENTRIES, "G6"), (CORE_G7_V133_ENTRIES, "G7"),
    (CORE_G6_V135_ENTRIES, "G6"), (CORE_G7_V135_ENTRIES, "G7"),
):
    for _w, _meaning, _example in _entries:
        if _w not in _existing_words:
            CORE_ENTRIES.append(
                {
                    "word": _w,
                    "meaning_zh": _meaning,
                    "example_original": _example,
                    "grade_band": _grade,
                }
            )
            _existing_words.add(_w)

# v1.30 补全：新进入 G2 的两名儿童适龄词（自有词频切换后）原创释义与例句
CORE_ENTRIES += [
    {"word": "fireside", "meaning_zh": "炉边；壁炉旁", "example_original": "We read a story by the fireside on winter nights.", "grade_band": "G2"},
    {"word": "overcoat", "meaning_zh": "大衣；外套", "example_original": "He hung his warm overcoat behind the door.", "grade_band": "G2"},
]

for _entry in CORE_V141_ENTRIES:
    _w = str(_entry.get("word", "")).strip().lower()
    if _w and _w not in _existing_words:
        CORE_ENTRIES.append(dict(_entry))
        _existing_words.add(_w)

for _entry in CORE_V142_ENTRIES:
    _w = str(_entry.get("word", "")).strip().lower()
    if _w and _w not in _existing_words:
        CORE_ENTRIES.append(dict(_entry))
        _existing_words.add(_w)

for _entry in CORE_V142_G67_ENTRIES:
    _w = str(_entry.get("word", "")).strip().lower()
    if _w and _w not in _existing_words:
        CORE_ENTRIES.append(dict(_entry))
        _existing_words.add(_w)

for _entry in CORE_V143_ENTRIES:
    _w = str(_entry.get("word", "")).strip().lower()
    if _w and _w not in _existing_words:
        CORE_ENTRIES.append(dict(_entry))
        _existing_words.add(_w)

for _entry in CORE_V144_ENTRIES:
    _w = str(_entry.get("word", "")).strip().lower()
    if _w and _w not in _existing_words:
        CORE_ENTRIES.append(dict(_entry))
        _existing_words.add(_w)

for _entry in CORE_V145_ENTRIES:
    _w = str(_entry.get("word", "")).strip().lower()
    if _w and _w not in _existing_words:
        CORE_ENTRIES.append(dict(_entry))
        _existing_words.add(_w)

for _entry in CORE_V146_ENTRIES:
    _w = str(_entry.get("word", "")).strip().lower()
    if _w and _w not in _existing_words:
        CORE_ENTRIES.append(dict(_entry))
        _existing_words.add(_w)


for _entry in CORE_V147_ENTRIES:
    _w = str(_entry.get("word", "")).strip().lower()
    if _w and _w not in _existing_words:
        CORE_ENTRIES.append(dict(_entry))
        _existing_words.add(_w)

for _entry in CORE_V148_ENTRIES:
    _w = str(_entry.get("word", "")).strip().lower()
    if _w and _w not in _existing_words:
        CORE_ENTRIES.append(dict(_entry))
        _existing_words.add(_w)

for _entry in CORE_V149_ENTRIES:
    _w = str(_entry.get("word", "")).strip().lower()
    if _w and _w not in _existing_words:
        CORE_ENTRIES.append(dict(_entry))
        _existing_words.add(_w)

for _entry in CORE_V150_ENTRIES:
    _w = str(_entry.get("word", "")).strip().lower()
    if _w and _w not in _existing_words:
        CORE_ENTRIES.append(dict(_entry))
        _existing_words.add(_w)

for _entry in CORE_V151_ENTRIES:
    _w = str(_entry.get("word", "")).strip().lower()
    if _w and _w not in _existing_words:
        CORE_ENTRIES.append(dict(_entry))
        _existing_words.add(_w)

for _entry in CORE_V160_ENTRIES:
    _w = str(_entry.get("word", "")).strip().lower()
    if _w and _w not in _existing_words:
        CORE_ENTRIES.append(dict(_entry))
        _existing_words.add(_w)

# v1.58：同形词/多义词核心释义与原创例句覆盖（原地替换，不改变条目总量）。
try:
    from .content_overrides_v158 import CORE_CONTENT_OVERRIDES_V158 as _OV_V158
except Exception:  # pragma: no cover - 候选验证/裁剪环境
    _OV_V158 = []
_ov_map = {str(e.get("word", "")).strip().lower(): e for e in _OV_V158}
for _entry in CORE_ENTRIES:
    _ov = _ov_map.get(str(_entry.get("word", "")).strip().lower())
    if _ov:
        for _k in ("meaning_zh", "example_original"):
            if _ov.get(_k):
                _entry[_k] = _ov[_k]

# v1.63：定点质量修正（例句—词义匹配、不自然句改写、译文同步）。
try:
    from .content_overrides_v163 import CORE_CONTENT_OVERRIDES_V163 as _OV_V163
except Exception:  # pragma: no cover - 候选验证/裁剪环境
    _OV_V163 = []
_ov163_map = {str(e.get("word", "")).strip().lower(): e for e in _OV_V163}
for _entry in CORE_ENTRIES:
    _ov = _ov163_map.get(str(_entry.get("word", "")).strip().lower())
    if _ov:
        for _k in ("meaning_zh", "example_original", "example_zh"):
            if _ov.get(_k):
                _entry[_k] = _ov[_k]

# v1.63：加载逐词原创中文译文（word -> example_zh），与例句一并随包分发。
def _load_example_zh() -> Dict[str, str]:
    import csv

    path = Path(__file__).with_name("data") / "cijie_example_zh.tsv"
    out: Dict[str, str] = {}
    if not path.exists():
        return out
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            w = str(row.get("word", "") or "").strip().lower()
            zh = str(row.get("example_zh", "") or "").strip()
            if w and zh:
                out[w] = zh
    return out


_EXAMPLE_ZH_MAP = _load_example_zh()
for _entry in CORE_ENTRIES:
    _zh = _EXAMPLE_ZH_MAP.get(str(_entry.get("word", "")).strip().lower())
    if _zh:
        _entry["example_zh"] = _zh

# v1.64：消除跨词条同译重复的定点改写（例句 + 译文一起覆盖，位于译文合并之后）。
try:
    from .content_overrides_v164 import CORE_CONTENT_OVERRIDES_V164 as _OV_V164
except Exception:  # pragma: no cover - 候选验证/裁剪环境
    _OV_V164 = []
_ov164_map = {str(e.get("word", "")).strip().lower(): e for e in _OV_V164}
for _entry in CORE_ENTRIES:
    _ov = _ov164_map.get(str(_entry.get("word", "")).strip().lower())
    if _ov:
        for _k in ("meaning_zh", "example_original", "example_zh"):
            if _ov.get(_k):
                _entry[_k] = _ov[_k]

# v1.66：AI 模拟教师复审后的 3 条适龄性/搭配定点修复。
try:
    from .content_overrides_v166 import CORE_CONTENT_OVERRIDES_V166 as _OV_V166
except Exception:  # pragma: no cover
    _OV_V166 = []
_ov166_map = {str(e.get("word", "")).strip().lower(): e for e in _OV_V166}
for _entry in CORE_ENTRIES:
    _ov = _ov166_map.get(str(_entry.get("word", "")).strip().lower())
    if _ov:
        for _k in ("meaning_zh", "example_original", "example_zh"):
            if _ov.get(_k):
                _entry[_k] = _ov[_k]

# v1.69：代词一致性修复 + 模板化开头定点改写（AI 模拟教师复审发现）。
try:
    from .content_overrides_v169 import CORE_CONTENT_OVERRIDES_V169 as _OV_V169
except Exception:  # pragma: no cover
    _OV_V169 = []
_ov169_map = {str(e.get("word", "")).strip().lower(): e for e in _OV_V169}
for _entry in CORE_ENTRIES:
    _ov = _ov169_map.get(str(_entry.get("word", "")).strip().lower())
    if _ov:
        for _k in ("meaning_zh", "example_original", "example_zh"):
            if _ov.get(_k):
                _entry[_k] = _ov[_k]

CORE_BY_WORD: Dict[str, Dict[str, str]] = {e["word"]: e for e in CORE_ENTRIES}


def _sync_grade_bands() -> None:
    """让核心内容的 grade_band 与随包词库保持一致，避免历史 G1 标签残留。"""
    import csv
    from pathlib import Path

    path = Path(__file__).with_name("data") / "cijie_lexicon.tsv"
    if not path.exists():
        return
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as fh:
            grades = {
                str(r.get("word", "")).strip().lower(): str(r.get("grade_band", "")).strip()
                for r in csv.DictReader(fh, delimiter="\t")
                if r.get("word") and r.get("grade_band")
            }
    except OSError:
        return
    for entry in CORE_ENTRIES:
        g = grades.get(entry["word"].strip().lower())
        if g:
            entry["grade_band"] = g


_sync_grade_bands()


def core_for_word(word: str) -> Optional[Dict[str, str]]:
    return CORE_BY_WORD.get((word or "").strip().lower())


def core_coverage(lexicon_rows) -> Dict[str, Any]:
    """统计种子释义对词库的覆盖，供报告诚实披露。"""
    lex = {str(r.get("word", "")).strip().lower(): r for r in lexicon_rows if r.get("word")}
    covered = [w for w in CORE_BY_WORD if w in lex]
    total = len(lex)
    return {
        "core_entries": len(CORE_ENTRIES),
        "core_in_lexicon": len(covered),
        "lexicon_words": total,
        "coverage_ratio": round(len(covered) / total, 4) if total else 0.0,
        "note": "种子层只覆盖部分高频词；未覆盖词不编造释义，可继续按同一格式扩充或由教师按合法来源补充。",
    }
