"""v1.52 原创义项扩充：高频多义词的核心义项与中国学生常考用法（100 条）。

每条中文释义与英文例句均为本项目独立撰写，不复制任何词典、教材或题库例句。
"""

from __future__ import annotations

from typing import Dict, List

SENSE_V152_ENTRIES: List[Dict[str, str]] = [
    # see
    {"word": "see", "sense_id": "see.v152.1", "pos": "verb", "meaning_zh": "看见；看到", "example_original": "I can see the mountains from my window.", "grade_band": "G1"},
    {"word": "see", "sense_id": "see.v152.2", "pos": "verb", "meaning_zh": "明白；理解", "example_original": "Now I see why you chose that answer.", "grade_band": "G1"},
    # come
    {"word": "come", "sense_id": "come.v152.1", "pos": "verb", "meaning_zh": "来；到来", "example_original": "Please come to the library after lunch.", "grade_band": "G1"},
    {"word": "come", "sense_id": "come.v152.2", "pos": "verb", "meaning_zh": "出现；发生", "example_original": "A good idea came to me on the bus.", "grade_band": "G1"},
    # go
    {"word": "go", "sense_id": "go.v152.1", "pos": "verb", "meaning_zh": "去；离开", "example_original": "We go to school by bike every day.", "grade_band": "G1"},
    {"word": "go", "sense_id": "go.v152.2", "pos": "verb", "meaning_zh": "变得；进展", "example_original": "The milk may go bad in warm weather.", "grade_band": "G1"},
    # put
    {"word": "put", "sense_id": "put.v152.1", "pos": "verb", "meaning_zh": "放；放置", "example_original": "Put the clean cups on the top shelf.", "grade_band": "G1"},
    {"word": "put", "sense_id": "put.v152.2", "pos": "verb", "meaning_zh": "表达；表述", "example_original": "Can you put your idea in simple words?", "grade_band": "G1"},
    # give
    {"word": "give", "sense_id": "give.v152.1", "pos": "verb", "meaning_zh": "给；给予", "example_original": "Please give this note to your teacher.", "grade_band": "G1"},
    {"word": "give", "sense_id": "give.v152.2", "pos": "verb", "meaning_zh": "举办；举行", "example_original": "The school will give a concert next Friday.", "grade_band": "G1"},
    # need
    {"word": "need", "sense_id": "need.v152.1", "pos": "verb", "meaning_zh": "需要；必须", "example_original": "We need more paper for the art lesson.", "grade_band": "G1"},
    {"word": "need", "sense_id": "need.v152.2", "pos": "noun", "meaning_zh": "需求；必要", "example_original": "There is a real need for a quiet study room.", "grade_band": "G1"},
    # fish
    {"word": "fish", "sense_id": "fish.v152.1", "pos": "noun", "meaning_zh": "鱼", "example_original": "A small fish swam under the bridge.", "grade_band": "G1"},
    {"word": "fish", "sense_id": "fish.v152.2", "pos": "verb", "meaning_zh": "钓鱼；捕鱼", "example_original": "My grandfather likes to fish beside the lake.", "grade_band": "G1"},
    # day
    {"word": "day", "sense_id": "day.v152.1", "pos": "noun", "meaning_zh": "一天；一日", "example_original": "We spent a full day at the science museum.", "grade_band": "G1"},
    {"word": "day", "sense_id": "day.v152.2", "pos": "noun", "meaning_zh": "白天；日间", "example_original": "The owl sleeps during the day.", "grade_band": "G1"},
    # night
    {"word": "night", "sense_id": "night.v152.1", "pos": "noun", "meaning_zh": "夜晚；夜间", "example_original": "The stars looked bright last night.", "grade_band": "G1"},
    # room
    {"word": "room", "sense_id": "room.v152.1", "pos": "noun", "meaning_zh": "房间；屋子", "example_original": "My room has a desk beside the window.", "grade_band": "G1"},
    {"word": "room", "sense_id": "room.v152.2", "pos": "noun", "meaning_zh": "空间；余地", "example_original": "There is room for one more chair at the table.", "grade_band": "G1"},
    # family
    {"word": "family", "sense_id": "family.v152.1", "pos": "noun", "meaning_zh": "家庭", "example_original": "Every family has its own small traditions.", "grade_band": "G1"},
    {"word": "family", "sense_id": "family.v152.2", "pos": "noun", "meaning_zh": "家人；家庭成员", "example_original": "My family often walks together after supper.", "grade_band": "G1"},
    # mother
    {"word": "mother", "sense_id": "mother.v152.1", "pos": "noun", "meaning_zh": "母亲；妈妈", "example_original": "My mother teaches music at a primary school.", "grade_band": "G1"},
    {"word": "mother", "sense_id": "mother.v152.2", "pos": "verb", "meaning_zh": "像母亲般照顾", "example_original": "The older girls mother the new pupils kindly.", "grade_band": "G1"},
    # father
    {"word": "father", "sense_id": "father.v152.1", "pos": "noun", "meaning_zh": "父亲；爸爸", "example_original": "His father repairs bicycles in the village.", "grade_band": "G1"},
    {"word": "father", "sense_id": "father.v152.2", "pos": "noun", "meaning_zh": "神父；牧师", "example_original": "The old church was built by Father John.", "grade_band": "G1"},
    # child
    {"word": "child", "sense_id": "child.v152.1", "pos": "noun", "meaning_zh": "孩子；儿童", "example_original": "Every child in the class chose a book.", "grade_band": "G1"},
    {"word": "child", "sense_id": "child.v152.2", "pos": "noun", "meaning_zh": "子女", "example_original": "They treat the young student like their own child.", "grade_band": "G1"},
    # life
    {"word": "life", "sense_id": "life.v152.1", "pos": "noun", "meaning_zh": "生命；生存", "example_original": "Clean water is necessary for all life.", "grade_band": "G3"},
    {"word": "life", "sense_id": "life.v152.2", "pos": "noun", "meaning_zh": "生活；人生", "example_original": "City life can be busy but also exciting.", "grade_band": "G3"},
    # people
    {"word": "people", "sense_id": "people.v152.1", "pos": "noun", "meaning_zh": "人们；人", "example_original": "Many people came early to get good seats.", "grade_band": "G2"},
    {"word": "people", "sense_id": "people.v152.2", "pos": "noun", "meaning_zh": "民族；国民", "example_original": "The book describes the history of three peoples.", "grade_band": "G2"},
    # sun
    {"word": "sun", "sense_id": "sun.v152.1", "pos": "noun", "meaning_zh": "太阳", "example_original": "The sun rose behind the eastern hills.", "grade_band": "G1"},
    {"word": "sun", "sense_id": "sun.v152.2", "pos": "noun", "meaning_zh": "阳光；日照", "example_original": "The tomatoes need plenty of sun to ripen.", "grade_band": "G1"},
    # moon
    {"word": "moon", "sense_id": "moon.v152.1", "pos": "noun", "meaning_zh": "月亮；月球", "example_original": "A full moon hung above the quiet harbor.", "grade_band": "G1"},
    # same
    {"word": "same", "sense_id": "same.v152.1", "pos": "adj", "meaning_zh": "相同的；同样的", "example_original": "We chose the same colour for our posters.", "grade_band": "G3"},
    {"word": "same", "sense_id": "same.v152.2", "pos": "adj", "meaning_zh": "同一个的；上述的", "example_original": "She wore the same dress to the concert.", "grade_band": "G3"},
    # young
    {"word": "young", "sense_id": "young.v152.1", "pos": "adj", "meaning_zh": "年轻的；年幼的", "example_original": "The young trees were planted near the gate.", "grade_band": "G1"},
    {"word": "young", "sense_id": "young.v152.2", "pos": "adj", "meaning_zh": "初期的；新近的", "example_original": "The country is still young and growing fast.", "grade_band": "G1"},
    # quiet
    {"word": "quiet", "sense_id": "quiet.v152.1", "pos": "adj", "meaning_zh": "安静的；寂静的", "example_original": "The library stays quiet in the early morning.", "grade_band": "G1"},
    {"word": "quiet", "sense_id": "quiet.v152.2", "pos": "noun", "meaning_zh": "宁静；安静", "example_original": "We enjoyed the quiet of the snow-covered garden.", "grade_band": "G1"},

    # existing words: additional senses
    {"word": "take", "sense_id": "take.v152.1", "pos": "verb", "meaning_zh": "花费（时间）", "example_original": "The walk will take about twenty minutes.", "grade_band": "G1"},
    {"word": "get", "sense_id": "get.v152.1", "pos": "verb", "meaning_zh": "变得；成为", "example_original": "The sky can get dark before a storm.", "grade_band": "G1"},
    {"word": "make", "sense_id": "make.v152.1", "pos": "verb", "meaning_zh": "赚得；获得", "example_original": "The club will make enough money for new books.", "grade_band": "G1"},
    {"word": "tell", "sense_id": "tell.v152.1", "pos": "verb", "meaning_zh": "分辨；看出", "example_original": "I could not tell which twin was taller.", "grade_band": "G1"},
    {"word": "look", "sense_id": "look.v152.1", "pos": "verb", "meaning_zh": "看；瞧", "example_original": "Look at the map before you choose a path.", "grade_band": "G1"},
    {"word": "look", "sense_id": "look.v152.2", "pos": "verb", "meaning_zh": "看起来；显得", "example_original": "You look happy after the morning run.", "grade_band": "G1"},
    {"word": "draw", "sense_id": "draw.v152.1", "pos": "verb", "meaning_zh": "拉；拖；牵引", "example_original": "The farmer used a horse to draw the heavy cart.", "grade_band": "G1"},
    {"word": "like", "sense_id": "like.v152.1", "pos": "prep", "meaning_zh": "像；相似", "example_original": "The kite looks like a bright butterfly.", "grade_band": "G1"},
    {"word": "wish", "sense_id": "wish.v152.1", "pos": "noun", "meaning_zh": "愿望；祝福", "example_original": "The child made a secret wish on her birthday.", "grade_band": "G3"},
    {"word": "feel", "sense_id": "feel.v152.1", "pos": "verb", "meaning_zh": "摸起来；给人……感觉", "example_original": "The wool scarf feels soft against my neck.", "grade_band": "G2"},
    {"word": "keep", "sense_id": "keep.v152.1", "pos": "verb", "meaning_zh": "饲养；经营", "example_original": "They keep a few rabbits behind the school.", "grade_band": "G2"},
    {"word": "call", "sense_id": "call.v152.1", "pos": "verb", "meaning_zh": "呼唤；喊；召集", "example_original": "The coach called the players together for a talk.", "grade_band": "G3"},
    {"word": "hold", "sense_id": "hold.v152.1", "pos": "verb", "meaning_zh": "认为；怀有（想法）", "example_original": "Many students hold the view that reading helps writing.", "grade_band": "G2"},
    {"word": "move", "sense_id": "move.v152.1", "pos": "verb", "meaning_zh": "搬家；迁移", "example_original": "They will move to a quieter street next month.", "grade_band": "G2"},
    {"word": "fall", "sense_id": "fall.v152.1", "pos": "verb", "meaning_zh": "落下；跌倒", "example_original": "Yellow leaves fall onto the wet path.", "grade_band": "G2"},
    {"word": "fall", "sense_id": "fall.v152.2", "pos": "verb", "meaning_zh": "变成；进入（某种状态）", "example_original": "Tired children fall asleep quickly after a long day.", "grade_band": "G2"},
    {"word": "house", "sense_id": "house.v152.1", "pos": "noun", "meaning_zh": "房子；住宅", "example_original": "A white house stood at the corner of the lane.", "grade_band": "G1"},
    {"word": "fire", "sense_id": "fire.v152.1", "pos": "verb", "meaning_zh": "解雇；开除", "example_original": "The company did not fire the honest clerk.", "grade_band": "G2"},
    {"word": "sound", "sense_id": "sound.v152.1", "pos": "adj", "meaning_zh": "合理的；健全的", "example_original": "The teacher gave us sound advice about study habits.", "grade_band": "G3"},
    {"word": "high", "sense_id": "high.v152.1", "pos": "noun", "meaning_zh": "高峰；高点", "example_original": "Sales reached a new high during the winter holiday.", "grade_band": "G3"},
    {"word": "low", "sense_id": "low.v152.1", "pos": "noun", "meaning_zh": "低点；低处", "example_original": "The river fell to a record low after the dry summer.", "grade_band": "G2"},
    {"word": "sharp", "sense_id": "sharp.v152.1", "pos": "adv", "meaning_zh": "准时地；整点", "example_original": "The meeting will begin at eight o'clock sharp.", "grade_band": "G3"},
    {"word": "soft", "sense_id": "soft.v152.1", "pos": "adv", "meaning_zh": "轻柔地；轻轻地", "example_original": "The music played soft in the quiet room.", "grade_band": "G2"},
    {"word": "clear", "sense_id": "clear.v152.1", "pos": "adv", "meaning_zh": "清楚地；完全地", "example_original": "The bell rang clear across the empty playground.", "grade_band": "G2"},
    {"word": "long", "sense_id": "long.v152.1", "pos": "adv", "meaning_zh": "长久地；很久", "example_original": "We did not have to wait long for the bus.", "grade_band": "G1"},
    {"word": "run", "sense_id": "run.v152.1", "pos": "noun", "meaning_zh": "跑步；一段路程", "example_original": "The morning run along the river was refreshing.", "grade_band": "G2"},
    {"word": "stand", "sense_id": "stand.v152.1", "pos": "noun", "meaning_zh": "立场；看台", "example_original": "The school took a clear stand against bullying.", "grade_band": "G2"},
    {"word": "rush", "sense_id": "rush.v152.1", "pos": "noun", "meaning_zh": "匆忙；高峰时段", "example_original": "Try to avoid the rush at the station on Monday.", "grade_band": "G3"},
    {"word": "work", "sense_id": "work.v152.1", "pos": "verb", "meaning_zh": "起作用；奏效", "example_original": "This simple study plan can work for busy students.", "grade_band": "G2"},
    {"word": "rest", "sense_id": "rest.v152.1", "pos": "noun", "meaning_zh": "休息；歇息", "example_original": "A short rest after lunch helps us focus.", "grade_band": "G2"},

    # new high-frequency verbs
    {"word": "ask", "sense_id": "ask.v152.1", "pos": "verb", "meaning_zh": "问；询问", "example_original": "May I ask a question about the homework?", "grade_band": "G1"},
    {"word": "ask", "sense_id": "ask.v152.2", "pos": "verb", "meaning_zh": "请求；要求", "example_original": "She will ask her mother for some advice.", "grade_band": "G1"},
    {"word": "become", "sense_id": "become.v152.1", "pos": "verb", "meaning_zh": "变成；成为", "example_original": "The shy boy wants to become a confident speaker.", "grade_band": "G3"},
    {"word": "become", "sense_id": "become.v152.2", "pos": "verb", "meaning_zh": "发生；演变（常用于 become of）", "example_original": "What will become of the old bookshop?", "grade_band": "G3"},
    {"word": "begin", "sense_id": "begin.v152.1", "pos": "verb", "meaning_zh": "开始", "example_original": "The concert will begin at seven this evening.", "grade_band": "G2"},
    {"word": "begin", "sense_id": "begin.v152.2", "pos": "verb", "meaning_zh": "着手；开创", "example_original": "Our club will begin a new reading program.", "grade_band": "G2"},
    {"word": "bring", "sense_id": "bring.v152.1", "pos": "verb", "meaning_zh": "带来；拿来", "example_original": "Please bring your notebook to the meeting.", "grade_band": "G2"},
    {"word": "bring", "sense_id": "bring.v152.2", "pos": "verb", "meaning_zh": "引起；促成", "example_original": "A kind word can bring comfort to a friend.", "grade_band": "G2"},
    {"word": "build", "sense_id": "build.v152.1", "pos": "verb", "meaning_zh": "建造；建立", "example_original": "Workers will build a small bridge over the stream.", "grade_band": "G3"},
    {"word": "build", "sense_id": "build.v152.2", "pos": "verb", "meaning_zh": "增强；培养", "example_original": "Daily reading helps build a wide vocabulary.", "grade_band": "G3"},
    {"word": "buy", "sense_id": "buy.v152.1", "pos": "verb", "meaning_zh": "购买；买入", "example_original": "We need to buy some fruit before dinner.", "grade_band": "G3"},
    {"word": "buy", "sense_id": "buy.v152.2", "pos": "verb", "meaning_zh": "相信；接受（非正式）", "example_original": "I do not buy that excuse about the lost keys.", "grade_band": "G3"},
    {"word": "choose", "sense_id": "choose.v152.1", "pos": "verb", "meaning_zh": "选择；挑选", "example_original": "You may choose one book from the shelf.", "grade_band": "G2"},
    {"word": "choose", "sense_id": "choose.v152.2", "pos": "verb", "meaning_zh": "决定；宁愿", "example_original": "They may choose to walk home instead of taking the bus.", "grade_band": "G2"},
    {"word": "eat", "sense_id": "eat.v152.1", "pos": "verb", "meaning_zh": "吃；食用", "example_original": "We usually eat rice and vegetables for lunch.", "grade_band": "G1"},
    {"word": "eat", "sense_id": "eat.v152.2", "pos": "verb", "meaning_zh": "侵蚀；消耗", "example_original": "Rust can eat away the thin metal cover.", "grade_band": "G1"},
    {"word": "forget", "sense_id": "forget.v152.1", "pos": "verb", "meaning_zh": "忘记；遗忘", "example_original": "Do not forget to bring your umbrella today.", "grade_band": "G2"},
    {"word": "forget", "sense_id": "forget.v152.2", "pos": "verb", "meaning_zh": "忽略；不再想", "example_original": "Forget the past argument and enjoy the game.", "grade_band": "G2"},
    {"word": "hear", "sense_id": "hear.v152.1", "pos": "verb", "meaning_zh": "听见；听到", "example_original": "Did you hear the bell ring just now?", "grade_band": "G2"},
    {"word": "hear", "sense_id": "hear.v152.2", "pos": "verb", "meaning_zh": "听说；得知", "example_original": "I hear that the library will open on Sunday.", "grade_band": "G2"},
    {"word": "pay", "sense_id": "pay.v152.1", "pos": "verb", "meaning_zh": "支付；付钱", "example_original": "You can pay for the tickets at the gate.", "grade_band": "G2"},
    {"word": "pay", "sense_id": "pay.v152.2", "pos": "verb", "meaning_zh": "付出代价；得到回报", "example_original": "Hard practice will pay off in the final match.", "grade_band": "G2"},
    {"word": "remember", "sense_id": "remember.v152.1", "pos": "verb", "meaning_zh": "记得；记起", "example_original": "I still remember my first day at school.", "grade_band": "G2"},
    {"word": "remember", "sense_id": "remember.v152.2", "pos": "verb", "meaning_zh": "纪念；缅怀", "example_original": "The town gathered to remember its brave sailors.", "grade_band": "G2"},
    {"word": "say", "sense_id": "say.v152.1", "pos": "verb", "meaning_zh": "说；讲", "example_original": "She did not say a word during dinner.", "grade_band": "G1"},
    {"word": "say", "sense_id": "say.v152.2", "pos": "verb", "meaning_zh": "写着；显示", "example_original": "The sign says the shop closes at six.", "grade_band": "G1"},
    {"word": "send", "sense_id": "send.v152.1", "pos": "verb", "meaning_zh": "发送；寄出", "example_original": "Please send the letter before Friday afternoon.", "grade_band": "G2"},
    {"word": "send", "sense_id": "send.v152.2", "pos": "verb", "meaning_zh": "派遣；使前往", "example_original": "The school will send two students to the contest.", "grade_band": "G2"},
    {"word": "speak", "sense_id": "speak.v152.1", "pos": "verb", "meaning_zh": "说话；讲话", "example_original": "Please speak slowly so everyone can follow.", "grade_band": "G1"},
    {"word": "speak", "sense_id": "speak.v152.2", "pos": "verb", "meaning_zh": "演讲；发言", "example_original": "She will speak about ocean protection tomorrow.", "grade_band": "G1"},
]