"""v1.65 分级短文扩展：新增 14 篇原创文本（G1–G7 每学段 +2，共 49 篇）。

全部英文文本、中文译文、人物与题目均为本项目独立创作，校园与生活场景均为虚构，
不对应任何教材单元、课文或练习。文本长度与句法复杂度按 G1–G7 梯度控制。
"""

from __future__ import annotations

from typing import Any, Dict, List

EXTRA_TEXTS_V165: List[Dict[str, Any]] = [
    {
        "id": "g1_sunflower_measure",
        "grade_band": "G1",
        "kind": "passage",
        "title": "How Tall Is It?",
        "title_zh": "它有多高？",
        "theme": "nature",
        "text": (
            "Ivy has a sunflower by the wall. She wants to know its height. "
            "She lines up five blocks beside the stem. The flower is taller than the blocks. "
            "Ivy adds one more block. Now the blocks reach the top leaf. "
            "Tom draws a blue line on the wall. "
            "Two weeks later, Ivy checks the line. The sunflower is taller again!"
        ),
        "zh": (
            "艾薇在墙边种了一棵向日葵。她想知道它有多高。"
            "她在茎旁排了五块积木。花比积木高。"
            "艾薇又加了一块积木。现在积木够到了最上面的叶子。"
            "汤姆在墙上画了一条蓝线。"
            "两周后，艾薇看了看那条线。向日葵又长高了！"
        ),
        "questions": [
            {"q": "How many blocks does Ivy use at first?", "answer": "Five."},
            {"q": "What does Tom draw on the wall?", "answer": "A blue line."},
        ],
    },
    {
        "id": "g1_shared_apple",
        "grade_band": "G1",
        "kind": "dialogue",
        "title": "One Apple, Two Halves",
        "title_zh": "一个苹果，两半",
        "theme": "food",
        "text": (
            "Rosa: Look, I have one red apple.\n"
            "Hugo: It looks sweet. I have no fruit today.\n"
            "Rosa: We can share it. I will cut it in two.\n"
            "Hugo: Thank you! Here is a clean plate.\n"
            "Rosa: This half is for you. That half is for me.\n"
            "Hugo: Let's eat by the window.\n"
            "Rosa: Good idea. A shared apple tastes better!"
        ),
        "zh": (
            "罗莎：看，我有一个红苹果。\n"
            "雨果：它看起来真甜。我今天没带水果。\n"
            "罗莎：我们可以分着吃。我把它切成两半。\n"
            "雨果：谢谢！这里有一个干净的盘子。\n"
            "罗莎：这一半给你，那一半给我。\n"
            "雨果：我们到窗边吃吧。\n"
            "罗莎：好主意。分着吃的苹果更甜！"
        ),
        "questions": [
            {"q": "Who has an apple?", "answer": "Rosa."},
            {"q": "Where do they eat?", "answer": "By the window."},
        ],
    },
    {
        "id": "g2_class_pet_rota",
        "grade_band": "G2",
        "kind": "passage",
        "title": "The Class Pet Rota",
        "title_zh": "班级宠物值日表",
        "theme": "school",
        "text": (
            "Class 2B has a small grey hamster called Pip. Every Friday, the teacher writes a new rota on the board. "
            "Two children feed Pip and clean the water bottle. One child checks the cage door. "
            "This week, it is Lena's turn to check the door. She looks twice before she goes home. "
            "On Monday, the class finds a note from the teacher: \"Pip had a quiet weekend. Thank you, Lena.\""
        ),
        "zh": (
            "二班有一只灰色的小仓鼠，名叫皮普。每周五，老师都会在板上写一张新的值日表。"
            "两个孩子给皮普喂食并清洗水壶。一个孩子检查笼门。"
            "这周轮到莉娜检查笼门。回家前她检查了两遍。"
            "周一，全班看到老师留的一张纸条：“皮普周末很安静。谢谢你，莉娜。”"
        ),
        "questions": [
            {"q": "What is the hamster's name?", "answer": "Pip."},
            {"q": "What does Lena check?", "answer": "The cage door."},
            {"q": "When does the teacher write a new rota?", "answer": "Every Friday."},
        ],
    },
    {
        "id": "g2_bus_stop_sign",
        "grade_band": "G2",
        "kind": "listening",
        "title": "The New Bus Stop",
        "title_zh": "新公交站",
        "theme": "travel",
        "text": (
            "Listen to the school announcement. The number seven bus has a new stop this week. "
            "It stops in front of the post office, not behind the bank. "
            "Students who go to the sports hall should get off at the third stop. "
            "The walk from there is only two minutes. "
            "Please wait on the pavement and do not cross the road behind the bus."
        ),
        "zh": (
            "请听学校通知。七路公交车本周有了新站点。"
            "它停在邮局前面，而不是银行后面。"
            "去体育馆的学生应该在第三站下车。"
            "从那里步行只需两分钟。"
            "请在人行道上等候，不要在公交车后面横穿马路。"
        ),
        "questions": [
            {"q": "Where does the number seven bus stop now?", "answer": "In front of the post office."},
            {"q": "Which stop should students use for the sports hall?", "answer": "The third stop."},
            {"q": "How long is the walk from the stop?", "answer": "Two minutes."},
        ],
    },
    {
        "id": "g3_solar_kettle",
        "grade_band": "G3",
        "kind": "passage",
        "title": "The Sun Warms the Water",
        "title_zh": "太阳把水晒热",
        "theme": "science",
        "text": (
            "Owen wanted to see how sunlight warms water. He filled two small bottles with the same amount of water. "
            "He put one bottle in the sun and the other in the shade. Every ten minutes, he wrote down the temperature of each bottle. "
            "After an hour, the water in the sun was warmer by six degrees. "
            "Owen drew a simple line graph and showed it to his class. "
            "\"The shade kept the water cool,\" he said. \"That is why the garden bench has a roof.\""
        ),
        "zh": (
            "欧文想看看阳光如何把水晒热。他把两个小瓶子装上了同样多的水。"
            "他把一个瓶子放在阳光下，另一个放在阴凉处。每隔十分钟，他记下每个瓶子的温度。"
            "一小时后，阳光下的水高了六度。"
            "欧文画了一张简单的折线图，拿给全班看。"
            "“阴凉处让水保持凉爽，”他说，“这就是花园长椅有顶棚的原因。”"
        ),
        "questions": [
            {"q": "What does Owen write down every ten minutes?", "answer": "The temperature of each bottle."},
            {"q": "How much warmer is the water in the sun?", "answer": "Six degrees."},
            {"q": "Why does the garden bench have a roof?", "answer": "To keep the shade cool."},
        ],
    },
    {
        "id": "g3_lost_library_card",
        "grade_band": "G3",
        "kind": "dialogue",
        "title": "The Library Card",
        "title_zh": "借书卡",
        "theme": "school",
        "text": (
            "Priya: Daniel, I cannot find my library card.\n"
            "Daniel: When did you last use it?\n"
            "Priya: After lunch. I borrowed a book about volcanoes.\n"
            "Daniel: Did you put it in your coat pocket?\n"
            "Priya: I think so. Wait, I changed my coat before games.\n"
            "Daniel: Let's check the classroom hook.\n"
            "Priya: Here it is! The card fell out when I hung up my coat.\n"
            "Daniel: Good. Keep it in your bag next time."
        ),
        "zh": (
            "普里娅：丹尼尔，我找不到我的借书卡了。\n"
            "丹尼尔：你最后一次用它是什么时候？\n"
            "普里娅：午饭后。我借了一本关于火山的书。\n"
            "丹尼尔：你把它放进外套口袋了吗？\n"
            "普里娅：我想是的。等等，我在上体育课前换了外套。\n"
            "丹尼尔：我们去看看教室的挂钩。\n"
            "普里娅：在这儿！我挂外套时卡掉出来了。\n"
            "丹尼尔：太好了。下次把它放在书包里。"
        ),
        "questions": [
            {"q": "What book did Priya borrow?", "answer": "A book about volcanoes."},
            {"q": "Where was the library card?", "answer": "At the classroom hook."},
            {"q": "What does Daniel suggest for next time?", "answer": "Keep the card in her bag."},
        ],
    },
    {
        "id": "g4_seed_paper",
        "grade_band": "G4",
        "kind": "passage",
        "title": "Paper That Grows",
        "title_zh": "会生长的纸",
        "theme": "environment",
        "text": (
            "Our class made paper that can grow. First, we tore old newspapers into small pieces and soaked them in water. "
            "Then we added a few flower seeds and pressed the soft pulp flat. "
            "We left the sheets on a windowsill to dry for two days. "
            "On Friday, we gave the sheets to visitors at our science show. "
            "A week later, our teacher received a photo: tiny green shoots were pushing through the paper in a garden. "
            "We learned that waste can become a home for new life."
        ),
        "zh": (
            "我们班制作了会生长的纸。首先，我们把旧报纸撕成小片，泡在水里。"
            "然后加入几粒花种，把柔软的纸浆压平。"
            "我们把纸放在窗台上晾了两天。"
            "周五，我们把纸送给科学展上的参观者。"
            "一周后，老师收到一张照片：小绿芽正从花园里的纸中钻出来。"
            "我们明白了，废弃物也可以成为新生命的家。"
        ),
        "questions": [
            {"q": "What did the class add to the wet paper?", "answer": "A few flower seeds."},
            {"q": "How long did the sheets dry?", "answer": "Two days."},
            {"q": "What did the teacher receive a week later?", "answer": "A photo of tiny green shoots."},
        ],
    },
    {
        "id": "g4_repair_cafe_radio",
        "grade_band": "G4",
        "kind": "dialogue",
        "title": "The Old Radio",
        "title_zh": "旧收音机",
        "theme": "community",
        "text": (
            "Sofia: My grandfather's old radio makes a buzzing sound.\n"
            "Ethan: Does it still play any stations?\n"
            "Sofia: Only one, and it is very quiet.\n"
            "Ethan: Let's look at the back. Is the wire loose?\n"
            "Sofia: Yes! This thin wire is not touching the metal part.\n"
            "Ethan: We can clean the contact first. Then we can fix the wire carefully.\n"
            "Sofia: Should we plug it in while we work?\n"
            "Ethan: No. Safety first. Unplug it and wait a minute.\n"
            "Sofia: Now let's try. Oh, the music is clear again!"
        ),
        "zh": (
            "索菲亚：我爷爷的旧收音机有嗡嗡声。\n"
            "伊桑：它还能收到电台吗？\n"
            "索菲亚：只能收到一个，而且声音很小。\n"
            "伊桑：我们看看后面。电线松了吗？\n"
            "索菲亚：是的！这根细线没有碰到金属部分。\n"
            "伊桑：我们可以先清洁触点，再小心接好电线。\n"
            "索菲亚：我们修的时候要插电吗？\n"
            "伊桑：不。安全第一。拔掉插头，等一分钟。\n"
            "索菲亚：现在试试。哦，音乐又清晰了！"
        ),
        "questions": [
            {"q": "What problem does the radio have?", "answer": "It makes a buzzing sound."},
            {"q": "What is wrong inside the radio?", "answer": "A thin wire is loose."},
            {"q": "What do they do before repairing it?", "answer": "Unplug it and wait a minute."},
        ],
    },
    {
        "id": "g5_bridge_model",
        "grade_band": "G5",
        "kind": "passage",
        "title": "The Paper Bridge Challenge",
        "title_zh": "纸桥挑战",
        "theme": "science",
        "text": (
            "Our team had thirty minutes to build a bridge from newspaper and tape. The bridge had to hold a pile of books above a gap of forty centimetres. "
            "Our first design bent in the middle after only two books. Instead of giving up, we studied the problem. "
            "The flat sheet had no strength, so we rolled the paper into tight tubes. "
            "The tubes acted like pillars and carried the weight down to the tables. "
            "Our second bridge held seven books. It was not the strongest bridge in the class, but we could explain every change we made."
        ),
        "zh": (
            "我们小组有三十分钟，用报纸和胶带搭一座桥。桥必须在四十厘米的缺口上托住一摞书。"
            "我们的第一个设计只放了两本书，中间就弯了。我们没有放弃，而是研究问题。"
            "平整的纸没有支撑力，于是我们把纸卷成紧实的纸筒。"
            "纸筒像柱子一样，把重量传到桌面上。"
            "我们的第二座桥托住了七本书。它不是班里最强的桥，但我们能解释自己做的每一次改动。"
        ),
        "questions": [
            {"q": "What materials did the team use?", "answer": "Newspaper and tape."},
            {"q": "How many books did the first design hold?", "answer": "Two."},
            {"q": "Why did the team roll the paper into tubes?", "answer": "To give the bridge strength like pillars."},
        ],
    },
    {
        "id": "g5_water_audit",
        "grade_band": "G5",
        "kind": "listening",
        "title": "The Water Audit",
        "title_zh": "用水量调查",
        "theme": "environment",
        "text": (
            "Good morning, everyone. Our school will carry out a water audit next week. "
            "Each class will read the water meter on Monday morning and Friday afternoon. "
            "Students will also check for dripping taps in the toilets and the science room. "
            "A dripping tap can waste more than thirty litres a day. "
            "Please write down every leak on the green sheet by the office door. "
            "At the end of the month, we will compare the results and present the most useful ideas to the head teacher."
        ),
        "zh": (
            "大家早上好。我们学校下周将开展用水量调查。"
            "每个班将在周一早晨和周五下午读取水表。"
            "学生还会检查厕所和科学教室里的滴水龙头。"
            "一个滴水的水龙头每天可能浪费三十多升水。"
            "请在办公室门边的绿纸上记下每一处漏水。"
            "月底，我们将比较结果，并向校长介绍最有用的建议。"
        ),
        "questions": [
            {"q": "When will each class read the water meter?", "answer": "On Monday morning and Friday afternoon."},
            {"q": "How much water can a dripping tap waste in a day?", "answer": "More than thirty litres."},
            {"q": "Where should students write down leaks?", "answer": "On the green sheet by the office door."},
        ],
    },
    {
        "id": "g6_night_train",
        "grade_band": "G6",
        "kind": "passage",
        "title": "The Night Train",
        "title_zh": "夜行列车",
        "theme": "travel",
        "text": (
            "The night train left the station at ten and moved slowly through the dark fields. "
            "Mei could not sleep, so she sat by the window and watched small stations slide past. "
            "At one stop, a farmer loaded three boxes of fresh mushrooms, and the smell of damp earth filled the carriage. "
            "At another, a student boarded with a bicycle and a violin. "
            "Mei wrote in her notebook: \"A train at night is a moving village.\" "
            "By dawn, the mountains had appeared, pale and quiet under the first light. "
            "She folded the note into her pocket and felt ready for the long walk ahead."
        ),
        "zh": (
            "夜行列车十点离开车站，缓缓穿过漆黑的田野。"
            "梅睡不着，便坐在窗边，看一个个小站滑过。"
            "在一个站，一位农民把三箱新鲜蘑菇搬上车，车厢里弥漫着潮湿泥土的气味。"
            "在另一个站，一名学生带着一辆自行车和一把小提琴上了车。"
            "梅在笔记本上写道：“夜晚的火车是一座移动的村庄。”"
            "到黎明时，群山已经出现，在晨光下苍白而安静。"
            "她把纸条折好放进口袋，觉得已经为前面的长途步行做好了准备。"
        ),
        "questions": [
            {"q": "Why does Mei sit by the window?", "answer": "She cannot sleep."},
            {"q": "What does the farmer load onto the train?", "answer": "Three boxes of fresh mushrooms."},
            {"q": "What does Mei write in her notebook?", "answer": "A train at night is a moving village."},
        ],
    },
    {
        "id": "g6_debate_school_lights",
        "grade_band": "G6",
        "kind": "dialogue",
        "title": "Should the Lights Stay On?",
        "title_zh": "灯应该一直开着吗？",
        "theme": "society",
        "text": (
            "Chair: Our question today is whether the school should keep all corridor lights on until midnight.\n"
            "Alex: I think we should. A brightly lit corridor feels safer for evening clubs.\n"
            "Rina: I understand that concern, but the corridors are empty after nine. Leaving every light on wastes a lot of energy.\n"
            "Alex: What if we keep only the lights near the main entrance on?\n"
            "Rina: That could work. Motion sensors could turn on the other lights when someone walks through.\n"
            "Chair: Can we check the energy bill from last month before we decide?\n"
            "Rina: Yes. I have the figure here: lighting is the second largest cost in the school.\n"
            "Chair: Then let us test the sensor plan for two weeks and compare the results."
        ),
        "zh": (
            "主席：今天的问题是，学校是否应该让所有走廊灯一直亮到午夜。\n"
            "亚历克斯：我认为应该。对晚间社团来说，明亮的走廊让人感觉更安全。\n"
            "里娜：我理解这个顾虑，但九点以后走廊就没人了。让每盏灯都亮着会浪费很多能源。\n"
            "亚历克斯：如果我们只让正门附近的灯亮着呢？\n"
            "里娜：那可能可行。感应器可以在有人经过时打开其他灯。\n"
            "主席：我们决定前能查一下上个月的电费单吗？\n"
            "里娜：可以。数字在这里：照明是学校第二大支出。\n"
            "主席：那我们试行感应器方案两周，再比较结果。"
        ),
        "questions": [
            {"q": "What is the debate question?", "answer": "Whether all corridor lights should stay on until midnight."},
            {"q": "Why does Alex want the lights on?", "answer": "A lit corridor feels safer for evening clubs."},
            {"q": "What will they do before deciding?", "answer": "Test the sensor plan for two weeks and compare results."},
        ],
    },
    {
        "id": "g7_weather_diaries",
        "grade_band": "G7",
        "kind": "passage",
        "title": "The Old Weather Diaries",
        "title_zh": "旧天气日记",
        "theme": "science",
        "text": (
            "For over a century, a family in the valley kept a daily diary of the weather. "
            "The entries were brief: the first frost, the height of the river, the direction of the wind, and the date the swallows returned. "
            "When the last diary was donated to the town archive, a group of secondary students began to digitize it. "
            "At first, they treated the notes as charming records of ordinary life. "
            "Then they plotted the dates of the first frost on a graph and noticed a clear trend: over the past forty years, the first frost had arrived about nine days later on average. "
            "The diaries were not scientific instruments, and the students were careful not to claim more than the data could show. "
            "Yet their project demonstrated that careful observation, recorded consistently over many years, can become evidence. "
            "Their teacher put it simply: \"A single note describes one morning; a long series of notes describes a changing world.\""
        ),
        "zh": (
            "一百多年来，山谷里的一户人家每天都记天气日记。"
            "记录很简短：初霜的日期、河水的高度、风向，以及燕子归来的日子。"
            "最后一本日记捐给镇档案馆后，一群中学生开始将它数字化。"
            "起初，他们把这些笔记当作普通生活的迷人记录。"
            "后来，他们把初霜日期画在图表上，发现了一个明显趋势：过去四十年里，初霜平均晚了大约九天。"
            "这些日记并不是科学仪器，学生们也很谨慎，不宣称超出数据能支持的结论。"
            "然而，他们的项目表明，持续多年、记录细致的观察可以成为证据。"
            "老师简单地说：“一条记录描述一个早晨；一长串记录描述一个变化的世界。”"
        ),
        "questions": [
            {"q": "What four things did the family record in the diaries?", "answer": "The first frost, the height of the river, the wind direction, and the date the swallows returned."},
            {"q": "What trend did the students find?", "answer": "The first frost arrived about nine days later on average over forty years."},
            {"q": "Why were the students careful about their claim?", "answer": "The diaries were not scientific instruments, so the data had limits."},
        ],
    },
    {
        "id": "g7_greeting_map",
        "grade_band": "G7",
        "kind": "listening",
        "title": "A Map of Greetings",
        "title_zh": "问候语地图",
        "theme": "culture",
        "text": (
            "Welcome to our radio report from the town library. This month, a student team has been building a map of greetings. "
            "They interviewed shopkeepers, bus drivers and older residents, asking one simple question: \"How did people greet a neighbor when you were a child?\" "
            "The answers revealed more than twenty expressions, some still common and others known only to a few families. "
            "The team marked each expression on a map of the town and recorded short notes about when it is used. "
            "They were surprised to discover that two neighboring villages once used different words for a morning greeting. "
            "The project will become a small exhibition next month, and the recordings will be stored in the local archive. "
            "The students hope that the map will encourage more people to share the words they remember."
        ),
        "zh": (
            "欢迎收听来自镇图书馆的广播报道。这个月，一个学生小组一直在制作一张问候语地图。"
            "他们采访了店主、公交车司机和年长居民，只问一个简单的问题：“您小时候，人们怎样向邻居问好？”"
            "答案中出现了二十多种表达，有些仍然常见，有些只有少数家庭知道。"
            "小组把每种表达标在镇地图上，并记录简短的说明，写明使用场合。"
            "他们惊讶地发现，两个相邻的村庄过去竟用不同的词表示早晨的问候。"
            "这个项目下个月将变成一个小型展览，录音会存入当地档案馆。"
            "学生们希望这张地图能鼓励更多人分享他们记得的词语。"
        ),
        "questions": [
            {"q": "What question did the students ask?", "answer": "How did people greet a neighbor when you were a child?"},
            {"q": "How many expressions did the answers reveal?", "answer": "More than twenty."},
            {"q": "What will happen to the recordings?", "answer": "They will be stored in the local archive."},
        ],
    },
]