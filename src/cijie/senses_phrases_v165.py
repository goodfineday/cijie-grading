"""v1.65 高学段义项与学术搭配短语扩展（全部原创，AI 辅助，synthetic=true）。

内容聚焦 G6/G7 学术阅读与写作中常见的多义词义项、抽象搭配和逻辑连接短语，
所有英文例句与中文译文均为本项目独立撰写，不复制任何词典、教材或第三方语料。
"""

from __future__ import annotations

from typing import Any, Dict, List

_SENSE_RAW = [
    ("consequence", "consequence.1", "noun", "结果；后果", "The flood was a consequence of several days of heavy rain.", "G6", "这场洪水是连续几天大雨造成的结果。"),
    ("consequence", "consequence.2", "noun", "重要性；重大意义", "The choice of material is of consequence in bridge design.", "G7", "材料的选择在桥梁设计中具有重要意义。"),
    ("consideration", "consideration.1", "noun", "仔细考虑；斟酌", "After much consideration, the team chose the safer route.", "G6", "经过仔细考虑，团队选择了更安全的路线。"),
    ("consideration", "consideration.2", "noun", "需要考虑的因素", "Cost is only one consideration when we choose a school project.", "G6", "我们选择学校项目时，成本只是需要考虑的一个因素。"),
    ("constitution", "constitution.1", "noun", "宪法；章程", "The club wrote a constitution that every member signed.", "G6", "俱乐部制定了一份每位成员都签字的章程。"),
    ("constitution", "constitution.2", "noun", "体质；体格", "Long training improved the runner's constitution.", "G7", "长期训练改善了这位跑步者的体质。"),
    ("factor", "factor.1", "noun", "因素；要素", "Weather was an important factor in the experiment's result.", "G6", "天气是影响实验结果的一个重要因素。"),
    ("factor", "factor.2", "noun", "因数；因子", "In this equation, three is a factor of twelve.", "G6", "在这个等式中，三是十二的一个因数。"),
    ("minor", "minor.1", "adj", "较小的；次要的；不严重的", "A minor change in the route saved ten minutes.", "G6", "路线上的一个小改动节省了十分钟。"),
    ("novel", "novel.1", "adj", "新颖的；新奇的", "The pupils produced a novel solution to the waste problem.", "G6", "学生们提出了一个解决垃圾问题的新颖方案。"),
    ("novel", "novel.2", "noun", "长篇小说", "She read a novel about a family living beside a lighthouse.", "G6", "她读了一本关于一家人住在灯塔旁的长篇小说。"),
    ("complex", "complex.1", "adj", "复杂的；难懂的", "The city has a complex network of bus routes.", "G6", "这座城市有着复杂的公交线路网络。"),
    ("complex", "complex.2", "noun", "综合体；建筑群", "The sports complex includes a pool and two halls.", "G6", "这座体育综合体包括一个游泳池和两个场馆。"),
    ("critical", "critical.1", "adj", "关键的；至关重要的", "Clean water is critical to public health.", "G6", "干净的水对公共健康至关重要。"),
    ("critical", "critical.2", "adj", "批判性的；审慎判断的", "A critical reader checks the source before sharing a claim.", "G7", "有批判意识的读者在转发说法前会核查来源。"),
    ("resource", "resource.1", "noun", "资源；物力", "The island has few natural resources but strong wind.", "G6", "这座岛自然资源很少，但风力很强。"),
    ("transport", "transport.1", "noun", "交通运输；交通系统", "Public transport is cheap and reliable in this town.", "G6", "这个镇的公共交通便宜又可靠。"),
    ("transport", "transport.2", "verb", "运输；运送", "The trucks transport fresh vegetables to the city each morning.", "G6", "卡车每天早晨把新鲜蔬菜运往城里。"),
    ("valid", "valid.1", "adj", "有效的；合法有效的", "Your ticket is valid for two days.", "G6", "你的票两天内有效。"),
    ("valid", "valid.2", "adj", "有根据的；站得住脚的", "Both sides offered valid arguments during the debate.", "G7", "辩论中双方都提出了有根据的论点。"),
    ("capacity", "capacity.1", "noun", "容量；容纳量", "The new tank has the capacity to hold ten thousand litres.", "G6", "新水箱能容纳一万升水。"),
    ("capacity", "capacity.2", "noun", "能力；才能", "She has a remarkable capacity for solving puzzles.", "G7", "她有着非凡的解谜能力。"),
    ("claim", "claim.2", "noun", "说法；主张", "The report supports the claim with three clear examples.", "G6", "这份报告用三个清晰的例子支持这一说法。"),
    ("claim", "claim.3", "verb", "索取；认领", "You can claim your lost umbrella at the front desk.", "G6", "你可以到前台认领丢失的雨伞。"),
    ("concrete", "concrete.1", "adj", "具体的；明确的", "Please give a concrete example to explain your idea.", "G6", "请举一个具体的例子来解释你的想法。"),
    ("concrete", "concrete.2", "noun", "混凝土", "The bridge is made of steel and concrete.", "G6", "这座桥由钢和混凝土建成。"),
    ("conflict", "conflict.1", "noun", "冲突；矛盾", "The story describes a conflict between two villages over water.", "G6", "这个故事讲述了两个村庄因水而起的冲突。"),
    ("conflict", "conflict.2", "verb", "相冲突；抵触", "The new timetable may conflict with the music lesson.", "G7", "新课程表可能与音乐课冲突。"),
    ("contrast", "contrast.1", "noun", "对比；反差", "The contrast between the two charts is easy to see.", "G6", "两张图表之间的反差很容易看出。"),
    ("contrast", "contrast.2", "verb", "形成对比；对照", "The quiet library contrasts with the busy street outside.", "G7", "安静的图书馆与外面繁忙的街道形成对比。"),
    ("decline", "decline.2", "verb", "下降；减少", "Fish numbers declined after the river became polluted.", "G6", "河流被污染后，鱼的数量下降了。"),
    ("decline", "decline.3", "verb", "婉拒；谢绝", "He declined the invitation because he had a match that day.", "G6", "他婉拒了邀请，因为那天他有比赛。"),
    ("distinct", "distinct.1", "adj", "截然不同的；有区别的", "The two languages are distinct in both sound and grammar.", "G7", "这两种语言在语音和语法上都截然不同。"),
    ("distinct", "distinct.2", "adj", "明显的；清晰的", "There is a distinct smell of rain in the air.", "G6", "空气中有明显的雨水气味。"),
    ("domestic", "domestic.1", "adj", "家庭的；家用的", "The shop sells domestic tools for small repairs.", "G6", "这家店出售用于小修小补的家用工具。"),
    ("domestic", "domestic.2", "adj", "国内的；本国的", "The airline added two domestic routes this summer.", "G7", "这家航空公司今年夏天增设了两条国内航线。"),
    ("elaborate", "elaborate.1", "adj", "精心制作的；复杂的", "The museum has an elaborate model of the ancient city.", "G7", "博物馆里有一座精心制作的古城模型。"),
    ("elaborate", "elaborate.2", "verb", "详细阐述；进一步说明", "The speaker elaborated on her plan after the questions.", "G7", "回答问题后，演讲者进一步阐述了她的计划。"),
    ("grant", "grant.1", "verb", "授予；准予", "The school granted the students permission to use the lab.", "G6", "学校准予学生使用实验室。"),
    ("grant", "grant.2", "noun", "拨款；补助金", "The team applied for a grant to buy rain-measuring equipment.", "G7", "团队申请了一笔补助金来购买测雨设备。"),
    ("initial", "initial.1", "adj", "最初的；开始的", "Our initial plan was to walk, but the rain changed it.", "G6", "我们最初的计划是步行，但下雨改变了计划。"),
]

_PHRASE_RAW = [
    ("take into consideration", "考虑到；把……纳入考虑", "The planners took the safety of younger children into consideration.", "G6", "规划者把年幼儿童的安全纳入了考虑。"),
    ("a factor in", "……的一个因素", "Regular sleep is a factor in good concentration.", "G6", "规律睡眠是保持良好专注力的一个因素。"),
    ("in conflict with", "与……相冲突", "The new road is in conflict with the town's green plan.", "G6", "新道路与镇上的绿色计划相冲突。"),
    ("in decline", "在下降；在衰退", "The number of wild bees has been in decline for years.", "G6", "野生蜜蜂的数量多年来一直在下降。"),
    ("distinct from", "与……截然不同", "This kind of rock is distinct from the one we saw yesterday.", "G7", "这种岩石与我们昨天看到的那种截然不同。"),
    ("elaborate on", "详细说明；进一步阐述", "Could you elaborate on how the machine saves water?", "G7", "你能详细说明这台机器如何节水吗？"),
    ("grant access to", "准许进入；授予访问权限", "The librarian granted access to the rare map room.", "G7", "图书馆员准许进入珍贵地图室。"),
    ("vary from", "与……不同；因……而异", "Meal times vary from family to family.", "G6", "各家的用餐时间不尽相同。"),
    ("aside from", "除……之外（还包括/不考虑）", "Aside from the noise, the new library is very comfortable.", "G6", "除了有点吵，新图书馆非常舒适。"),
    ("by far", "到目前为止；显然；……得多", "This is by far the oldest tree in our village.", "G6", "这显然是我们村里最老的树。"),
    ("anything but", "根本不；一点也不", "The exam was anything but easy.", "G7", "这次考试一点也不容易。"),
    ("nothing but", "只有；只不过", "The old box contained nothing but letters and photos.", "G6", "旧盒子里只有信件和照片。"),
    ("have an effect on", "对……产生影响", "The colour of a room can have an effect on how people feel.", "G6", "房间的颜色会影响人的感受。"),
    ("make a difference to", "对……产生影响；对……有意义", "One small act of kindness can make a difference to someone's day.", "G6", "一个小小的善举就能影响某人的一天。"),
    ("take possession of", "占有；接管；拿到", "The new owner will take possession of the house next week.", "G7", "新房东下周将接管这所房子。"),
    ("be conscious of", "意识到；察觉到", "Good writers are conscious of their readers' needs.", "G6", "好作者会意识到读者的需求。"),
    ("be essential to", "对……至关重要", "Trust is essential to a healthy team.", "G6", "信任对健康的团队至关重要。"),
    ("be linked to", "与……有联系", "The old songs are linked to the town's fishing history.", "G6", "这些老歌与镇上的捕鱼历史有联系。"),
    ("be connected with", "与……有关联", "The accident was connected with a broken traffic light.", "G6", "这起事故与一个坏掉的交通灯有关。"),
    ("be associated with", "与……相关联", "The disease is associated with polluted drinking water.", "G7", "这种疾病与受污染的饮用水有关。"),
    ("be comparable to", "可与……相比；与……相当", "The new bridge is comparable to the old one in length.", "G7", "新桥在长度上可与旧桥相比。"),
    ("be superior to", "优于；比……好", "This method is superior to the old one because it wastes less.", "G7", "这种方法比旧方法好，因为浪费更少。"),
    ("be inferior to", "不如；低于", "The first model was inferior to the second in speed.", "G7", "第一个模型在速度上不如第二个。"),
    ("be subject to change", "可能发生变化；以变化为准", "The meeting time is subject to change if the hall is closed.", "G7", "如果大厅关闭，会议时间可能会改变。"),
    ("in proportion to", "与……成比例；与……相称", "The shadow grows longer in proportion to the height of the pole.", "G7", "影子随杆高的增加按比例变长。"),
    ("with the exception of", "除……之外", "All the students joined the walk, with the exception of two who were ill.", "G6", "除了两个生病的学生，所有学生都参加了徒步。"),
    ("with a view to", "为了；着眼于", "The town planted trees with a view to cooling the main street.", "G7", "镇上种树是为了给主街降温。"),
    ("for the purpose of", "为了……目的", "The survey was carried out for the purpose of improving bus routes.", "G6", "这项调查是为了改善公交线路。"),
    ("for the benefit of", "为了……的利益", "The new path was built for the benefit of older residents.", "G6", "新小路是为了年长居民的利益而修建的。"),
    ("in the light of", "鉴于；根据", "In the light of the new evidence, the team changed its conclusion.", "G7", "鉴于新证据，团队改变了结论。"),
    ("despite the fact that", "尽管……这一事实", "Despite the fact that it was raining, the match continued.", "G6", "尽管下着雨，比赛还是继续了。"),
    ("as though", "好像；仿佛", "She spoke as though she had seen the whole event herself.", "G6", "她说话的样子好像亲眼见过整个事件。"),
    ("even if", "即使；哪怕", "We will walk to school even if it is cold.", "G6", "即使天冷，我们也会步行上学。"),
    ("such that", "如此……以至于；使得", "The shelves were arranged such that every book was easy to reach.", "G7", "书架摆放得使每本书都很容易拿到。"),
    ("unless otherwise stated", "除非另有说明", "All measurements are in metres unless otherwise stated.", "G7", "除非另有说明，所有测量值均以米为单位。"),
    ("if necessary", "如有必要", "You may borrow a ruler if necessary.", "G6", "如有必要，你可以借一把尺子。"),
    ("if possible", "如有可能", "Please send your reply by Friday if possible.", "G6", "如有可能，请在周五前回复。"),
    ("if anything", "如果要说有什么区别的话；反倒", "The second test was, if anything, harder than the first.", "G7", "如果要说有什么区别，第二次测试反倒比第一次更难。"),
    ("more than ever", "比以往任何时候都更", "After the storm, the village needed help more than ever.", "G6", "风暴过后，这个村庄比以往任何时候都需要帮助。"),
    ("less than", "少于；不到", "The journey took less than an hour.", "G6", "这段路程用了不到一个小时。"),
    ("no more than", "不超过；仅仅", "The repair cost no more than twenty yuan.", "G6", "修理费不超过二十元。"),
    ("no less than", "不少于；多达", "The old tree is no less than three hundred years old.", "G7", "这棵老树至少有三百岁了。"),
    ("not only ... but also", "不仅……而且……", "The project not only saved water but also made the garden greener.", "G6", "这个项目不仅节约了水，还让花园更绿了。"),
    ("either ... or", "要么……要么……；或者……或者……", "You can either walk or take the bus to the museum.", "G6", "你可以步行或乘公交车去博物馆。"),
    ("neither ... nor", "既不……也不……", "Neither the map nor the sign showed the small path.", "G6", "地图和路标都没有标出那条小路。"),
    ("both ... and", "既……又……；两者都", "Both the teacher and the students enjoyed the visit.", "G6", "老师和学生都很喜欢这次参观。"),
    ("together with", "连同；和……一起", "The report, together with the charts, was sent to the head teacher.", "G6", "报告连同图表一起交给了校长。"),
    ("apart from that", "除此之外", "Apart from that small error, the plan is excellent.", "G6", "除了那个小错误，计划非常出色。"),
    ("that is to say", "也就是说；换言之", "The road is closed; that is to say, we must take another route.", "G6", "道路封闭了，也就是说，我们必须走另一条路线。"),
    ("to put it simply", "简单地说", "To put it simply, the machine turns sunlight into electricity.", "G6", "简单地说，这台机器把阳光转化为电能。"),
    ("to be precise", "准确地说", "The trip takes two hours, or to be precise, one hour and fifty minutes.", "G6", "行程需要两小时，准确地说，是一小时五十分钟。"),
    ("to conclude", "最后；总而言之", "To conclude, the experiment showed that shade helps young plants.", "G6", "总而言之，实验表明遮阴有助于幼苗生长。"),
    ("in most cases", "在大多数情况下", "In most cases, the library books are returned on time.", "G6", "大多数情况下，图书馆的书都能按时归还。"),
    ("in some cases", "在某些情况下", "In some cases, heavy rain can close the mountain road.", "G6", "某些情况下，大雨会封闭山路。"),
    ("in no case", "决不；在任何情况下都不", "In no case should visitors feed the animals in the park.", "G7", "游客决不能给公园里的动物喂食。"),
    ("under no circumstances", "在任何情况下都不", "Under no circumstances should the laboratory door be left open.", "G7", "在任何情况下都不应让实验室的门开着。"),
    ("by the end of", "到……结束时；在……结束前", "We hope to finish the garden by the end of the month.", "G6", "我们希望在月底前完成花园。"),
    ("behind schedule", "落后于计划；延期", "The bridge repair is two weeks behind schedule.", "G7", "桥梁维修比计划落后两周。"),
    ("in depth", "深入地；详细地", "The class studied the water problem in depth.", "G6", "全班深入研究了水资源问题。"),
    ("regardless of whether", "不管是否……", "The game will go ahead regardless of whether the stands are full.", "G7", "不管看台是否坐满，比赛都会进行。"),
]


def _sense(row: tuple[str, ...]) -> Dict[str, Any]:
    return {
        "word": row[0],
        "sense_id": row[1],
        "pos": row[2],
        "meaning_zh": row[3],
        "example_original": row[4],
        "grade_band": row[5],
        "example_zh": row[6],
        "origin": "cijie_original_ai_assisted_v1.65",
        "synthetic": True,
        "human_review": False,
    }


def _phrase(row: tuple[str, ...]) -> Dict[str, Any]:
    return {
        "phrase": row[0],
        "meaning_zh": row[1],
        "example_original": row[2],
        "grade_band": row[3],
        "example_zh": row[4],
        "origin": "cijie_original_ai_assisted_v1.65",
        "synthetic": True,
        "human_review": False,
    }


SENSE_V165_ENTRIES: List[Dict[str, Any]] = [_sense(r) for r in _SENSE_RAW]
PHRASE_V165_ENTRIES: List[Dict[str, Any]] = [_phrase(r) for r in _PHRASE_RAW]