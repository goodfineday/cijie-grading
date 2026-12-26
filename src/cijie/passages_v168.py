"""v1.68 原创分级短文/对话 14 篇（G1–G7 每学段 2 篇，累计 91 篇）。

全部文本为独立虚构场景，不改编任何教材课文、角色或练习；
G1/G2 优先使用低学段高频词并控制篇幅；每篇附原创中文译文与带答案理解题。
"""
from __future__ import annotations

from typing import Any, Dict, List

EXTRA_TEXTS_V168: List[Dict[str, Any]] = [
    {
        "id": "g1_red_kite",
        "grade_band": "G1",
        "kind": "passage",
        "title": "The Red Kite",
        "title_zh": "红风筝",
        "theme": "weather",
        "text": (
            "It is a windy day. Ben has a red kite. He runs to the park with his dad. "
            "The kite goes up, up, up. A bird looks at it. Then the wind stops. "
            "The kite comes down on the grass. Ben says, \"Let's run again!\" "
            "The wind blows, and the red kite goes up again."
        ),
        "zh": (
            "今天刮风。本有一只红风筝。他和爸爸一起跑到公园。"
            "风筝飞呀飞，越飞越高。一只小鸟看着它。后来风停了。"
            "风筝落在草地上。本说：“我们再跑一次吧！”"
            "风又吹起来，红风筝再次飞上天空。"
        ),
        "questions": [
            {"q": "What color is Ben's kite?", "answer": "Red."},
            {"q": "Where does the kite come down?", "answer": "On the grass."},
        ],
    },
    {
        "id": "g1_two_tea_cups",
        "grade_band": "G1",
        "kind": "dialogue",
        "title": "Two Cups of Tea",
        "title_zh": "两杯茶",
        "theme": "family",
        "text": (
            "Mia: Grandma, are you thirsty?\n"
            "Grandma: Yes, I am. May I have some tea?\n"
            "Mia: Here is a cup. It is hot!\n"
            "Grandma: Thank you. Please be careful.\n"
            "Mia: I have a cup too. I have some milk.\n"
            "Grandma: Good. Let's sit by the window.\n"
            "Mia: Okay. The warm tea is nice!"
        ),
        "zh": (
            "米娅：奶奶，您渴吗？\n"
            "奶奶：是的，我渴了。我可以喝点茶吗？\n"
            "米娅：给您一个杯子。它很烫！\n"
            "奶奶：谢谢你。请小心。\n"
            "米娅：我也有一个杯子。我喝点牛奶。\n"
            "奶奶：好。我们坐在窗边吧。\n"
            "米娅：好的。热热的茶真好喝！"
        ),
        "questions": [
            {"q": "What does Grandma want to drink?", "answer": "Some tea."},
            {"q": "What does Mia have in her cup?", "answer": "Some milk."},
        ],
    },
    {
        "id": "g2_weather_chart",
        "grade_band": "G2",
        "kind": "passage",
        "title": "Our Weather Chart",
        "title_zh": "我们的天气图",
        "theme": "school",
        "text": (
            "Every morning, our class looks out of the window. We draw the weather on a big chart. "
            "A yellow sun means a sunny day. A gray cloud means a cloudy day. "
            "Blue lines mean rain. On windy days, we draw a small kite. "
            "On Friday, the chart shows rain in the morning and sun in the afternoon. "
            "We say, \"What a busy day!\""
        ),
        "zh": (
            "每天早上，我们班都会望向窗外。我们在大图表上画出天气。"
            "黄色的太阳表示晴天。灰色的云表示多云。蓝色的线表示下雨。"
            "刮风的日子，我们画一只小风筝。"
            "星期五，图表显示上午下雨，下午出太阳。"
            "我们说：“多么忙碌的一天啊！”"
        ),
        "questions": [
            {"q": "What does a gray cloud mean on the chart?", "answer": "A cloudy day."},
            {"q": "What was the weather on Friday afternoon?", "answer": "Sunny."},
        ],
    },
    {
        "id": "g2_lunch_note",
        "grade_band": "G2",
        "kind": "dialogue",
        "title": "A Note in the Lunch Box",
        "title_zh": "午餐盒里的纸条",
        "theme": "family",
        "text": (
            "Anna: Look, there is a note in my lunch box.\n"
            "Liam: What does it say?\n"
            "Anna: It says, \"Have a good day. Share the grapes.\"\n"
            "Liam: That is sweet. I have some grapes too.\n"
            "Anna: Then we can share with everyone at the table.\n"
            "Liam: Good idea! Let's put them in one bowl.\n"
            "Anna: Mom will be happy when I tell her."
        ),
        "zh": (
            "安娜：看，我的午餐盒里有张纸条。\n"
            "利亚姆：上面写了什么？\n"
            "安娜：上面写着：“祝你今天愉快。把葡萄分给大家。”\n"
            "利亚姆：真贴心。我也有一些葡萄。\n"
            "安娜：那我们可以和桌边的每个人分享。\n"
            "利亚姆：好主意！我们把葡萄放进一个碗里吧。\n"
            "安娜：我告诉妈妈时，她会很高兴的。"
        ),
        "questions": [
            {"q": "What does the note ask Anna to share?", "answer": "The grapes."},
            {"q": "What do the children put the grapes in?", "answer": "One bowl."},
        ],
    },
    {
        "id": "g3_shelf_map",
        "grade_band": "G3",
        "kind": "passage",
        "title": "The Shelf Map",
        "title_zh": "书架地图",
        "theme": "school",
        "text": (
            "Nora wants to find a book about birds, but the library shelves look like a maze. "
            "The librarian gives her a simple map. Each row has a number, and each shelf has a letter. "
            "Nora reads the map and walks to row four, shelf B. "
            "She finds three bird books there. She chooses the one with the clearest pictures. "
            "Before she leaves, she writes the row and shelf number in her notebook. "
            "Next time, she will find it in a minute."
        ),
        "zh": (
            "诺拉想找一本关于鸟类的书，但图书馆的书架看起来像迷宫。"
            "图书管理员给了她一张简单的地图。每一排有编号，每个书架有字母。"
            "诺拉看着地图，走到第四排 B 架。"
            "她在那里找到了三本关于鸟类的书，挑了图片最清楚的那一本。"
            "离开前，她把排号和架号记在本子上。"
            "下次，她一分钟就能找到。"
        ),
        "questions": [
            {"q": "What kind of book does Nora want?", "answer": "A book about birds."},
            {"q": "Where does she find the books?", "answer": "Row four, shelf B."},
        ],
    },
    {
        "id": "g3_bean_tent",
        "grade_band": "G3",
        "kind": "passage",
        "title": "The Bean Tent",
        "title_zh": "豆苗帐篷",
        "theme": "nature",
        "text": (
            "Our class plants beans in four pots. We put three sticks in each pot and tie their tops together. "
            "The sticks make a small tent for the beans. Every two days, we measure the tallest plant and write the number on a card. "
            "On day ten, the first plant reaches the top of its tent. "
            "We open the window a little so the plants get fresh air. "
            "The bean tent becomes green and leafy before the holiday."
        ),
        "zh": (
            "我们班在四个花盆里种豆子。每个盆里插三根小棍，把棍子的顶端绑在一起。"
            "这些棍子为豆苗搭起一个小帐篷。每隔两天，我们量一量最高的植株，并把数字写在卡片上。"
            "第十天，第一株豆苗爬到了帐篷顶。"
            "我们把窗户打开一点，让植株呼吸新鲜空气。"
            "假期前，豆苗帐篷变得绿油油的，长满了叶子。"
        ),
        "questions": [
            {"q": "What do the sticks make for the beans?", "answer": "A small tent."},
            {"q": "How often does the class measure the tallest plant?", "answer": "Every two days."},
        ],
    },
    {
        "id": "g4_battery_box",
        "grade_band": "G4",
        "kind": "passage",
        "title": "The Battery Box",
        "title_zh": "废电池回收盒",
        "theme": "environment",
        "text": (
            "Old batteries do not belong in the usual rubbish bin. "
            "Our class decides to put a small red box beside the school office. "
            "Each student brings used batteries from home and drops them into the box. "
            "We weigh the box every Friday and record the result on a chart. "
            "After four weeks, the box is heavy. A volunteer takes the batteries to a special collection point. "
            "Our teacher says, \"Small habits can protect a big place.\""
        ),
        "zh": (
            "旧电池不应该扔进普通垃圾桶。"
            "我们班决定在学校办公室旁放一个红色小盒子。"
            "每个学生从家里带来用过的电池，投进盒子里。"
            "我们每周五称一次盒子的重量，把结果记在图表上。"
            "四周后，盒子变得很重。一位志愿者把电池送到专门的回收点。"
            "老师说：“小小的习惯也能保护大大的地方。”"
        ),
        "questions": [
            {"q": "Where do the students put the red box?", "answer": "Beside the school office."},
            {"q": "What do they do every Friday?", "answer": "They weigh the box and record the result on a chart."},
        ],
    },
    {
        "id": "g4_quiet_hour",
        "grade_band": "G4",
        "kind": "passage",
        "title": "A Quiet Hour",
        "title_zh": "安静的一小时",
        "theme": "family",
        "text": (
            "On Sunday evenings, the Chen family turns off their phones for one hour. "
            "They call it the quiet hour. At first, the children feel bored. "
            "Then they take out books, a puzzle and a box of colored pencils. "
            "The mother reads a story aloud, and the father draws the family cat. "
            "After the hour, they share one thing they enjoyed. "
            "The children still miss their screens sometimes, but they ask for a quiet hour every week."
        ),
        "zh": (
            "每逢周日晚上，陈家都会把手机静音一小时。"
            "他们把它称为“安静的一小时”。一开始，孩子们觉得很无聊。"
            "后来，他们拿出书、拼图和一盒彩色铅笔。"
            "妈妈大声读故事，爸爸画家里的猫。"
            "一小时后，大家分享一件自己享受的事。"
            "孩子们有时仍会想念屏幕，但每周都会主动要求过一个安静的一小时。"
        ),
        "questions": [
            {"q": "What does the Chen family turn off on Sunday evenings?", "answer": "Their phones."},
            {"q": "What does the father draw?", "answer": "The family cat."},
        ],
    },
    {
        "id": "g5_bread_not_wasted",
        "grade_band": "G5",
        "kind": "passage",
        "title": "The Bread That Was Not Wasted",
        "title_zh": "没有被浪费的面包",
        "theme": "food",
        "text": (
            "Every lunch, our canteen throws away several pieces of bread. "
            "A group of students counts the waste for one week and puts the numbers on a poster. "
            "They learn that most bread is left because the pieces are too large for younger children. "
            "The cook agrees to cut smaller slices. The group also sets a \"clean plate\" chart beside the bins. "
            "After two weeks, bread waste drops by half. The poster now says, \"Take what you can finish, and finish what you take.\""
        ),
        "zh": (
            "每天午餐，我们食堂都会扔掉好几块面包。"
            "一群学生连续一周统计浪费情况，并把数据画在海报上。"
            "他们发现，大多数面包被剩下，是因为对低年级孩子来说分量太大。"
            "厨师同意把面包片切小一些。小组还在垃圾桶旁贴了一张“光盘”图表。"
            "两周后，面包浪费减少了一半。海报上现在写着：“吃多少拿多少，拿了就吃完。”"
        ),
        "questions": [
            {"q": "Why is most bread left?", "answer": "Because the pieces are too large for younger children."},
            {"q": "By how much does bread waste drop after two weeks?", "answer": "By half."},
        ],
    },
    {
        "id": "g5_creek_marker",
        "grade_band": "G5",
        "kind": "passage",
        "title": "The Creek Marker",
        "title_zh": "小溪水位标尺",
        "theme": "science",
        "text": (
            "Our science group wants to know how the water level in the town creek changes. "
            "We fix a white ruler to a strong post beside the bridge. "
            "Every school day, one student reads the ruler and writes the number in a shared notebook. "
            "After a heavy rain, the level rises quickly; during a dry week, it falls slowly. "
            "We also draw the creek in our notebook and mark where the water meets the post. "
            "The data helps the town plan a small garden that can hold extra rainwater."
        ),
        "zh": (
            "我们的科学小组想知道镇上的小溪水位如何变化。"
            "我们在桥边一根结实的木桩上固定了一把白色尺子。"
            "每个上学日，都会有一名学生读取尺子上的数字，写进共享笔记本。"
            "大雨过后，水位上升得很快；干燥的一周里，水位则慢慢下降。"
            "我们还在笔记本上画小溪，标出水与木桩相接的位置。"
            "这些数据帮助镇上规划一个小花园，用来容纳多余的雨水。"
        ),
        "questions": [
            {"q": "Where do the students fix the ruler?", "answer": "To a strong post beside the bridge."},
            {"q": "What happens to the water level after a heavy rain?", "answer": "It rises quickly."},
        ],
    },
    {
        "id": "g6_chatbot_wrong",
        "grade_band": "G6",
        "kind": "passage",
        "title": "When the Chatbot Was Wrong",
        "theme": "technology",
        "title_zh": "当聊天机器人出错时",
        "text": (
            "Last week, Leo used a chatbot to check a fact for his history poster. "
            "The chatbot gave a clear answer with a date, so Leo almost copied it. "
            "Then he remembered his teacher's rule: check the source. "
            "The school library had a book about the same event, and the date in the book was different. "
            "Leo searched two more reliable websites and found that the chatbot had mixed up two events. "
            "He corrected his poster and added a short note explaining how he checked the fact. "
            "The class agreed that a helpful tool still needs a careful user."
        ),
        "zh": (
            "上周，利奥用聊天机器人核对历史海报上的一个事实。"
            "聊天机器人给出了一个清楚的答案和日期，利奥差点直接照抄。"
            "随后他想起老师的规定：核对来源。"
            "学校图书馆有一本讲同一事件的书，书中的日期却不一样。"
            "利奥又查了两个更可靠的网站，发现聊天机器人把两件事混在了一起。"
            "他改正了海报，还加了一条简短说明，解释自己是如何核对事实的。"
            "全班一致认为，再有用的工具也需要细心的使用者。"
        ),
        "questions": [
            {"q": "Why did Leo almost copy the chatbot's answer?", "answer": "Because it gave a clear answer with a date."},
            {"q": "What did the chatbot get wrong?", "answer": "It mixed up two events."},
        ],
    },
    {
        "id": "g6_early_bus",
        "grade_band": "G6",
        "kind": "passage",
        "title": "The Bus That Left Early",
        "title_zh": "提前开走的公交车",
        "theme": "community",
        "text": (
            "Some students in our town said the early bus often left before the timetable said. "
            "Instead of complaining, our class decided to collect evidence. "
            "For five mornings, two volunteers stood at the stop and wrote down the time the bus arrived and left. "
            "They also counted how many passengers were waiting. "
            "The class put the results in a simple chart and sent it to the bus company with a polite letter. "
            "A week later, the company added a mirror at the stop and asked drivers to wait until the listed time. "
            "The students learned that clear data can make a conversation more useful."
        ),
        "zh": (
            "我们镇上有些学生说，早班公交车经常比时刻表上写的时间提前开走。"
            "我们班没有抱怨，而是决定收集证据。"
            "连续五个早晨，两名志愿者站在车站，记下公交车到站和离站的时间。"
            "他们还数了等车的人数。"
            "全班把结果整理成一张简单图表，并附上一封礼貌的信，寄给了公交公司。"
            "一周后，公司在车站装了一面后视镜，并要求司机等到时刻表上的时间再开。"
            "学生们明白，清晰的数据能让对话更有用。"
        ),
        "questions": [
            {"q": "What did the volunteers write down?", "answer": "The time the bus arrived and left."},
            {"q": "What did the company do after receiving the chart?", "answer": "It added a mirror at the stop and asked drivers to wait until the listed time."},
        ],
    },
    {
        "id": "g7_cool_roof",
        "grade_band": "G7",
        "kind": "passage",
        "title": "The Cooling Roof",
        "title_zh": "降温屋顶",
        "theme": "environment",
        "text": (
            "In summer, the streets near our school become very hot after sunset. "
            "Our geography group measured the temperature in three places: a dark roof, a white roof and a shaded courtyard. "
            "On the hottest afternoon, the dark roof was more than ten degrees warmer than the white one. "
            "The group proposed painting the school's flat roof white, but the budget was limited. "
            "So they suggested a smaller trial: paint one classroom roof and compare the electricity use before and after. "
            "The trial showed a modest saving, and the school decided to include the idea in its next three-year plan. "
            "The students concluded that good evidence does not always lead to a big step; sometimes it leads to a smart first step."
        ),
        "zh": (
            "夏天，我们学校附近的街道在日落后仍然很热。"
            "我们的地理小组测量了三个地方的温度：深色屋顶、白色屋顶和一片阴凉的院子。"
            "在最热的下午，深色屋顶比白色屋顶高出十摄氏度以上。"
            "小组提议把学校的平屋顶刷成白色，但预算有限。"
            "于是他们建议做一次更小的试验：只给一间教室的屋顶刷白，比较试验前后的用电量。"
            "试验显示出一定程度的节电，学校决定把这个想法纳入下一个三年规划。"
            "学生们得出结论：好的证据不一定带来一大步，有时它会带来明智的第一步。"
        ),
        "questions": [
            {"q": "Which roof was hottest on the hottest afternoon?", "answer": "The dark roof."},
            {"q": "Why did the group suggest a smaller trial?", "answer": "Because the budget was limited."},
        ],
    },
    {
        "id": "g7_headline_question",
        "grade_band": "G7",
        "kind": "passage",
        "title": "Who Wrote This Headline?",
        "title_zh": "这条标题是谁写的？",
        "theme": "media",
        "text": (
            "Two newspapers reported the same town meeting. One headline said, \"New Park Approved After Long Debate.\" "
            "The other said, \"Residents Divided Over Cost of Park.\" Both headlines were based on facts, yet they gave readers different first impressions. "
            "Our English class compared the opening paragraphs and underlined the words that carried judgment. "
            "We then wrote a neutral headline of our own: \"Town Council Votes to Build Park; Cost Debate Continues.\" "
            "The exercise taught us to ask who chose the words, which details were left out, and what evidence supported each claim. "
            "A headline is not a summary of the whole truth; it is a door that someone has chosen to open."
        ),
        "zh": (
            "两家报纸报道了同一场镇民会议。一家标题写着“经长时间辩论，新公园获批”，"
            "另一家写着“居民因公园成本产生分歧”。两条标题都基于事实，却给读者不同的第一印象。"
            "我们的英语课比较了两篇报道的开头段落，并在带有判断色彩的词下画线。"
            "随后我们写了一条自己的中性标题：“镇议会投票决定建公园，成本争论继续。”"
            "这次练习教会我们追问：是谁选择了这些词，哪些细节被省略，每条说法有什么证据支持。"
            "标题不是全部真相的总结，而是一扇有人选择打开的窗。"
        ),
        "questions": [
            {"q": "What did the two headlines have in common?", "answer": "Both were based on facts."},
            {"q": "What neutral headline did the class write?", "answer": "Town Council Votes to Build Park; Cost Debate Continues."},
        ],
    },
]