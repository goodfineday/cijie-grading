"""v1.67 原创分级短文/对话/听力脚本 14 篇（每学段各 2 篇）。

全部文本为独立虚构场景，不改编任何教材课文、角色或练习；
难度按 CGF/GAI 学段梯度编写，并附原创中文译文与理解题。
"""
from __future__ import annotations

from typing import Any, Dict, List

EXTRA_TEXTS_V167: List[Dict[str, Any]] = [
    {
        "id": "g1_puddle_frog",
        "grade_band": "G1",
        "kind": "passage",
        "title": "The Frog by the Gate",
        "title_zh": "门边的小青蛙",
        "theme": "weather",
        "text": (
            "Lily has new yellow boots. She wants to walk in the rain. "
            "Then the rain stops and the sun comes out. Lily sees water by the gate. "
            "She jumps into the water. A small green frog jumps out! "
            "Lily laughs and says, \"Hello, frog!\" "
            "The frog jumps into the grass and is gone."
        ),
        "zh": (
            "莉莉有一双新的黄雨靴。她想在雨中走路。"
            "后来雨停了，太阳出来了。莉莉看见门边有一片水。"
            "她跳进水坑，一只绿色的小青蛙跳了出来！"
            "莉莉笑着说：“你好，青蛙！”"
            "青蛙跳进草丛，不见了。"
        ),
        "questions": [
            {"q": "What color are Lily's boots?", "answer": "Yellow."},
            {"q": "What jumps out of the water?", "answer": "A small green frog."},
        ],
    },
    {
        "id": "g1_two_cakes",
        "grade_band": "G1",
        "kind": "dialogue",
        "title": "A Good Lunch",
        "title_zh": "一顿好午餐",
        "theme": "food",
        "text": (
            "Tom: I have a red apple.\n"
            "Mia: I have two small cakes.\n"
            "Tom: Let's share.\n"
            "Mia: Good! I like apples.\n"
            "Tom: And I like cakes.\n"
            "Mia: Here is one cake for you.\n"
            "Tom: Thank you! Here is half an apple for you.\n"
            "Mia: What a good lunch!"
        ),
        "zh": (
            "汤姆：我有一个红苹果。\n"
            "米娅：我有两块小蛋糕。\n"
            "汤姆：我们分着吃吧。\n"
            "米娅：好！我喜欢苹果。\n"
            "汤姆：我喜欢蛋糕。\n"
            "米娅：这块蛋糕给你。\n"
            "汤姆：谢谢！这半个苹果给你。\n"
            "米娅：多好的一顿午餐啊！"
        ),
        "questions": [
            {"q": "What does Tom have?", "answer": "A red apple."},
            {"q": "Who has two cakes?", "answer": "Mia."},
        ],
    },
    {
        "id": "g2_fresh_garden",
        "grade_band": "G2",
        "kind": "passage",
        "title": "The Garden After Rain",
        "title_zh": "雨后的菜园",
        "theme": "nature",
        "text": (
            "After the rain, the school garden looks fresh. "
            "We pick up wet leaves from the path. A small bird sits on the fence. "
            "It shakes water from its wings. Our teacher gives us a box of seeds. "
            "We plant them in two long rows. Then we put a sign by the gate: "
            "\"Please walk here slowly.\" "
            "Before lunch, everyone has dirty hands and a happy smile."
        ),
        "zh": (
            "雨后，学校菜园看起来清新极了。"
            "我们捡起小路上的湿叶子。一只小鸟停在篱笆上，抖落翅膀上的水。"
            "老师给我们一盒种子。我们把种子种成两长排。"
            "然后我们在门边立了一块牌子：“请在这里慢慢走。”"
            "午饭前，每个人都弄脏了手，却带着开心的笑容。"
        ),
        "questions": [
            {"q": "Where does the small bird sit?", "answer": "On the fence."},
            {"q": "What does the sign ask people to do?", "answer": "Walk there slowly."},
        ],
    },
    {
        "id": "g2_librarian_note",
        "grade_band": "G2",
        "kind": "dialogue",
        "title": "The Lost Card",
        "title_zh": "丢失的借书卡",
        "theme": "school",
        "text": (
            "Ben: Excuse me, I lost my library card.\n"
            "Ms. Chen: When did you last use it?\n"
            "Ben: I read a book here on Monday.\n"
            "Ms. Chen: I see a card behind the computer.\n"
            "Ben: Oh! That is mine. Thank you!\n"
            "Ms. Chen: Please keep it in your bag.\n"
            "Ben: I will. May I borrow this book now?\n"
            "Ms. Chen: Yes. Bring it back in two weeks."
        ),
        "zh": (
            "本：打扰一下，我的借书卡丢了。\n"
            "陈老师：你上次用它是什么时候？\n"
            "本：我星期一来这里读过书。\n"
            "陈老师：我看到电脑后面有一张卡。\n"
            "本：哦！那是我的。谢谢您！\n"
            "陈老师：请把它放在书包里。\n"
            "本：我会的。现在我可以借这本书吗？\n"
            "陈老师：可以。两周后还回来。"
        ),
        "questions": [
            {"q": "Where did Ms. Chen see the card?", "answer": "Behind the computer."},
            {"q": "When must Ben bring the book back?", "answer": "In two weeks."},
        ],
    },
    {
        "id": "g3_paper_arch",
        "grade_band": "G3",
        "kind": "passage",
        "title": "The Paper Arch",
        "title_zh": "纸拱桥",
        "theme": "science",
        "text": (
            "Our class built a bridge from paper and tape. Each group had only ten minutes. "
            "My group rolled old pages into thick tubes. We joined the tubes to make a strong arch. "
            "Then we put coins on top, one by one. Our bridge held twenty coins before the middle went down. "
            "The teacher asked why it failed. We looked at the broken part and said, "
            "\"The tape was too soft.\" Next time we will add more tubes at the center."
        ),
        "zh": (
            "我们班用纸和胶带搭桥。每个小组只有十分钟。"
            "我们组把旧纸卷成粗纸筒，再把纸筒连接起来，做成结实的拱形。"
            "然后我们把硬币一枚一枚地放上去。桥撑住了二十枚硬币，中间才塌下来。"
            "老师问为什么会失败。我们看着断开的地方说：“胶带太软了。”"
            "下次我们要在中间多加几根纸筒。"
        ),
        "questions": [
            {"q": "What did the group roll old pages into?", "answer": "Thick tubes."},
            {"q": "Why did the bridge go down?", "answer": "The tape was too soft."},
        ],
    },
    {
        "id": "g3_saturday_stall",
        "grade_band": "G3",
        "kind": "passage",
        "title": "The Saturday Book Stall",
        "title_zh": "星期六的旧书摊",
        "theme": "community",
        "text": (
            "On Saturday morning, our class sold old books at a small stall near the park. "
            "We put picture books on the left and science books on the right. "
            "A young father bought three books for his son. "
            "A girl paid ten yuan and got two yuan back. "
            "By noon, we had forty yuan for the animal shelter. "
            "Counting the money together was more exciting than the sale itself."
        ),
        "zh": (
            "星期六上午，我们班在公园附近的小摊卖旧书。"
            "我们把图画书放在左边，把科学书放在右边。"
            "一位年轻爸爸给儿子买了三本书。一个女孩付了十元，找回了二元。"
            "到中午，我们为动物收容所筹到了四十元。"
            "大家一起数钱，比卖书本身还令人兴奋。"
        ),
        "questions": [
            {"q": "Where did the class sell old books?", "answer": "At a small stall near the park."},
            {"q": "How much money did they have for the animal shelter?", "answer": "Forty yuan."},
        ],
    },
    {
        "id": "g4_garden_plan",
        "grade_band": "G4",
        "kind": "passage",
        "title": "A Plan Before Planting",
        "title_zh": "先规划，再种植",
        "theme": "environment",
        "text": (
            "The school gave our class a small piece of land behind the dining hall. "
            "We drew a plan before doing any work. First, we marked the sunny side for tomatoes and beans. "
            "Next, we put the herbs near the path so their smell would reach the door. "
            "We also left a narrow corner for wild flowers. Our teacher asked us to count the cost of seeds and tools. "
            "The budget was tight, so we decided to borrow tools from the science room "
            "and start seeds in old cups instead of buying new pots."
        ),
        "zh": (
            "学校在食堂后面给了我们班一小块地。"
            "动工前，我们先画了一张规划图。首先，我们标出向阳的一侧种西红柿和豆角。"
            "接着，我们把香草种在小路旁，让香气能飘到门口。"
            "我们还留出一个窄角种野花。老师让我们计算种子和工具的费用。"
            "预算很紧，所以我们决定向科学教室借工具，并用旧杯子育苗，而不是买新花盆。"
        ),
        "questions": [
            {"q": "Where is the piece of land?", "answer": "Behind the dining hall."},
            {"q": "Why did they put the herbs near the path?", "answer": "So their smell would reach the door."},
            {"q": "How did they save money on pots?", "answer": "They started seeds in old cups."},
        ],
    },
    {
        "id": "g4_bike_clinic",
        "grade_band": "G4",
        "kind": "passage",
        "title": "The Wednesday Bike Clinic",
        "title_zh": "星期三修车角",
        "theme": "community",
        "text": (
            "Every Wednesday afternoon, two volunteers open a bike clinic outside the sports hall. "
            "Students bring bicycles with soft tires or loose chains. "
            "The volunteers show them how to check the brakes and add air. "
            "They do not repair a bike for others; they teach the owner to do it. "
            "One boy learned to fix his chain in ten minutes. He rode around the playground with a big smile. "
            "The clinic is popular because every rider leaves with a safer bike and a new skill."
        ),
        "zh": (
            "每周三下午，两名志愿者会在体育馆外开设修车角。"
            "学生们把轮胎没气或链条松动的自行车推来。"
            "志愿者教他们怎样检查刹车、给轮胎打气。"
            "他们不替别人修车，而是教车主自己动手。"
            "一个男孩十分钟就学会了修链条。他笑容满面地绕着操场骑行。"
            "修车角很受欢迎，因为每位骑行者离开时都带着更安全的车和一项新技能。"
        ),
        "questions": [
            {"q": "When is the bike clinic open?", "answer": "Every Wednesday afternoon."},
            {"q": "What do the volunteers teach students to do?", "answer": "Check the brakes, add air, and fix their bikes themselves."},
            {"q": "Why is the clinic popular?", "answer": "Every rider leaves with a safer bike and a new skill."},
        ],
    },
    {
        "id": "g5_solar_oven",
        "grade_band": "G5",
        "kind": "passage",
        "title": "Cooking With Sunlight",
        "title_zh": "用阳光加热",
        "theme": "science",
        "text": (
            "For the science fair, four students designed a simple solar oven from a cardboard box, foil and a sheet of glass. "
            "They aimed the open side at the sun and placed a small pot of water inside. "
            "After twenty minutes, the water was warm enough to make tea. "
            "The group recorded the temperature every five minutes and drew a line graph. "
            "Their result showed that the oven worked best when the foil was clean and the box stood away from the wind. "
            "They also explained one limitation: on a cloudy day, the oven could not reach the same heat."
        ),
        "zh": (
            "为了科学展，四名学生用纸箱、锡箔和一片玻璃设计了一个简易太阳灶。"
            "他们把开口朝向太阳，在里面放了一小锅水。"
            "二十分钟后，水已经热得可以泡茶。"
            "小组每五分钟记录一次温度，并画了折线图。"
            "结果显示，锡箔干净且纸箱避开风时，太阳灶效果最好。"
            "他们还说明了一个局限：阴天时，太阳灶达不到同样的温度。"
        ),
        "questions": [
            {"q": "What materials did the students use?", "answer": "A cardboard box, foil and a sheet of glass."},
            {"q": "How often did they record the temperature?", "answer": "Every five minutes."},
            {"q": "What was one limitation of the oven?", "answer": "It could not reach the same heat on a cloudy day."},
        ],
    },
    {
        "id": "g5_museum_guides",
        "grade_band": "G5",
        "kind": "passage",
        "title": "Young Guides at the Museum",
        "title_zh": "博物馆里的小讲解员",
        "theme": "culture",
        "text": (
            "The town museum invited twelve students to serve as weekend guides. "
            "Before starting, each guide chose one object and wrote a short explanation in clear language. "
            "On Saturday, a group of younger children stopped in front of an old wooden boat. "
            "One guide told them how farmers once used it to cross the river. "
            "The children asked why the boat did not sink. Instead of giving a long answer, "
            "the guide lifted a model and showed them the hollow inside. "
            "At the end of the day, the museum staff praised the guides for listening carefully to visitors' questions."
        ),
        "zh": (
            "镇博物馆邀请十二名学生担任周末讲解员。"
            "上岗前，每位讲解员选一件展品，用清晰的语言写一段简短说明。"
            "星期六，一群年纪较小的孩子停在一条旧木船前。"
            "一位讲解员告诉他们，农民过去怎样用这条船过河。"
            "孩子们问船为什么不会沉。讲解员没有长篇大论，而是举起一个模型，让他们看中空的部分。"
            "一天结束时，博物馆工作人员表扬讲解员认真倾听参观者的提问。"
        ),
        "questions": [
            {"q": "How many students were invited to be guides?", "answer": "Twelve."},
            {"q": "What did the guide use to show the hollow inside?", "answer": "A model."},
            {"q": "Why did the museum staff praise the guides?", "answer": "For listening carefully to visitors' questions."},
        ],
    },
    {
        "id": "g6_route_survey",
        "grade_band": "G6",
        "kind": "passage",
        "title": "Who Rides the Morning Bus?",
        "title_zh": "谁在乘坐早班公交？",
        "theme": "society",
        "text": (
            "Students from two classes carried out a bus route survey for the town's transport office. "
            "For three mornings, they counted passengers at four stops during the school journey. "
            "They also asked older residents whether the route was convenient for going to the hospital. "
            "The data showed that the bus was crowded between seven and seven thirty, "
            "while later buses carried very few people. "
            "Based on these findings, the students suggested running one extra morning bus and changing the afternoon timetable. "
            "They reminded officials that numbers alone cannot show everything, so a public meeting would help. "
            "The office thanked them and promised to compare their report with its own records before making a decision."
        ),
        "zh": (
            "两个班的学生为镇交通办公室开展了一项公交线路调查。"
            "连续三个早晨，他们在四个站点统计上学时段乘客人数。"
            "他们还询问年长居民，这条线路去医院是否方便。"
            "数据显示，七点到七点半之间公交车很拥挤，而之后的班次乘客很少。"
            "基于这些发现，学生们建议早晨加开一班车，并调整下午的时刻表。"
            "他们提醒官员，数字本身不能说明一切，召开一次公开会议会有帮助。"
            "办公室感谢了他们，并承诺在作决定前把报告与自己的记录作比较。"
        ),
        "questions": [
            {"q": "What did the students count at four stops?", "answer": "Passengers during the school journey."},
            {"q": "What did the data show about the bus between seven and seven thirty?", "answer": "It was crowded."},
            {"q": "What did the students suggest?", "answer": "Running one extra morning bus and changing the afternoon timetable."},
        ],
    },
    {
        "id": "g6_pool_test",
        "grade_band": "G6",
        "kind": "passage",
        "title": "A Year of Water Tests",
        "title_zh": "一整年的水质检测",
        "theme": "environment",
        "text": (
            "A local environmental club tested the water in the stream each Friday for a year. "
            "Members collected two samples, one above the small factory and one below it. "
            "They measured temperature, clearness and the number of tiny animals in each sample. "
            "Most weeks, the two sites were similar. However, after a heavy rain in July, "
            "the water below the factory turned grey and very few animals were found. "
            "The club sent the results to the town office and asked for an inspection. "
            "Later, workers found a broken pipe and repaired it. "
            "The club continues to test the stream every month to check whether the water has returned to normal."
        ),
        "zh": (
            "一个本地环保社团在一整年里每周五检测小溪水质。"
            "成员们采集两份样本，一份来自小工厂上游，一份来自下游。"
            "他们测量每份样本的温度、清澈度和微小动物的数量。"
            "大多数星期，两处情况相似。然而七月一场大雨后，工厂下游的水变灰了，几乎找不到微小动物。"
            "社团把结果送到镇办公室，要求进行检查。"
            "后来，工人发现一根破裂的管道并修好了它。"
            "社团继续每月检测小溪，以确认水质是否恢复正常。"
        ),
        "questions": [
            {"q": "How often did the club test the stream during the year?", "answer": "Every Friday."},
            {"q": "What did they find after the heavy rain in July?", "answer": "The water below the factory turned grey and very few animals were found."},
            {"q": "What was wrong with the pipe?", "answer": "It was broken."},
        ],
    },
    {
        "id": "g7_ai_tutor_debate",
        "grade_band": "G7",
        "kind": "passage",
        "title": "Should a Machine Mark My Essay?",
        "title_zh": "机器该给我的作文打分吗？",
        "theme": "technology",
        "text": (
            "Last month, our school tested an AI writing tutor that marks grammar and suggests clearer sentences. "
            "At Friday's debate, one side argued that the tool gives students quick feedback and lets teachers focus on deeper ideas. "
            "A student pointed out that a machine can spot repeated mistakes that a busy teacher might miss. "
            "The other side raised two serious concerns. First, an AI tutor may reward long sentences and rare words "
            "even when the meaning is weak. Second, it cannot truly understand a writer's experience or purpose. "
            "One speaker suggested a practical middle path: use the tool for grammar practice, but let a teacher decide the final grade. "
            "The debate ended without a clear winner. Still, almost everyone agreed that students should know how the tool works "
            "and be allowed to challenge a mark they think is unfair."
        ),
        "zh": (
            "上个月，我们学校试用了一款人工智能写作辅导工具，它能批改语法并建议更清晰的句子。"
            "在星期五的辩论中，一方认为这个工具能给学生快速反馈，让老师专注于更深层的思想。"
            "一名学生指出，机器能发现忙碌的老师可能漏掉的重复错误。"
            "另一方提出两点严肃担忧。第一，人工智能辅导工具可能奖励长句和生僻词，即使意思很薄弱。"
            "第二，它无法真正理解作者的体验或写作目的。"
            "一位发言者提出了一条切实可行的中间路线：用工具练习语法，但由老师决定最终成绩。"
            "辩论没有明确的赢家。不过，几乎所有人都同意，学生应当了解这个工具如何工作，"
            "并且有权对自己认为不公平的分数提出异议。"
        ),
        "questions": [
            {"q": "What did the school test last month?", "answer": "An AI writing tutor that marks grammar and suggests clearer sentences."},
            {"q": "What was one serious concern about the AI tutor?", "answer": "It may reward long sentences and rare words even when the meaning is weak, and it cannot truly understand a writer's experience or purpose."},
            {"q": "What middle path did one speaker suggest?", "answer": "Use the tool for grammar practice, but let a teacher decide the final grade."},
        ],
    },
    {
        "id": "g7_weekly_gazette",
        "grade_band": "G7",
        "kind": "passage",
        "title": "What Goes on the Front Page?",
        "title_zh": "头版该登什么？",
        "theme": "media",
        "text": (
            "The student newspaper meets every Tuesday to plan its Friday edition. "
            "This week, the editors had three stories: a new bike lane, a prize-winning science project, and the closing of a small bookshop. "
            "The science editor wanted the project on the front page, arguing that it would inspire readers. "
            "The news editor preferred the bike lane because it would affect every family crossing the bridge. "
            "A third writer reminded the group that the bookshop story had the clearest human voice: an old owner saying goodbye to his customers. "
            "After a long discussion, they chose the bike lane for the front page and placed the other two stories on page two. "
            "The editor explained the decision in a short note to readers, adding that the paper would follow all three stories in the coming weeks."
        ),
        "zh": (
            "学生报社每周二开会，策划星期五的报纸。"
            "本周，编辑们有三条新闻：一条新自行车道、一个获奖的科学项目，以及一家小书店关门。"
            "科学版编辑希望把科学项目放上头版，认为它能启发读者。"
            "新闻版编辑更倾向自行车道，因为它会影响每个过桥的家庭。"
            "第三位作者提醒大家，书店新闻具有最清晰的人情味：一位老店主正在向顾客道别。"
            "经过长时间讨论，他们把自行车道放上头版，其余两篇放在第二版。"
            "主编在给读者的简短说明中解释了这一决定，并补充说，本报将在接下来几周持续关注这三条新闻。"
        ),
        "questions": [
            {"q": "How often does the student newspaper publish?", "answer": "Every Friday."},
            {"q": "Which story did the editors choose for the front page?", "answer": "The new bike lane."},
            {"q": "Why did the news editor prefer the bike lane story?", "answer": "Because it would affect every family crossing the bridge."},
            {"q": "How did the editor explain the decision to readers?", "answer": "In a short note to readers."},
        ],
    },
]