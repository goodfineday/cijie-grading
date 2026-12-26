"""v1.64 分级短文扩展：原有 18 篇中文译文 + 17 篇原创新文本（G1–G7 每学段 5 篇）。

全部文本与译文均为本项目独立创作；角色、场景、情节与题目均为原创虚构，
不对应任何教材单元、课文或练习。中文译文为本项目原创译文，用于家校沟通与理解辅助。
"""

from __future__ import annotations

from typing import Any, Dict, List

PASSAGE_ZH: Dict[str, str] = {
    "g1_garden_window": (
        "米娜从厨房的窗户向外看。房子后面有一座小菜园。绿豆苗顺着细竹竿往上爬。"
        "一朵红花在阳光下绽开。米娜把蓝色的水壶装满水。她给豆苗和花浇水。"
        "一只蜜蜂飞到红花上。米娜笑着说：“早上好，小菜园。”"
    ),
    "g1_new_pencil": (
        "凯：诺拉，你有一支红色的铅笔吗？\n"
        "诺拉：有，我有两支。给你一支。\n"
        "凯：谢谢！我想画一个红太阳。\n"
        "诺拉：我可以画一颗黄星星。我们一起画一幅画吧。\n"
        "凯：好主意。太阳可以画在山坡上方。\n"
        "诺拉：我的星星可以画在月亮旁边。\n"
        "凯：看，我们的画里满是光亮！"
    ),
    "g1_morning_sounds": (
        "早上好，孩子们。坐在窗边听一听。首先，你听到屋顶上有一只鸟。它唱了三个短音。"
        "接着，一辆公交车驶过街道。然后一扇门开了又关上。最后，大门口的一只小铃铛响了。"
        "你听到了哪些声音？请为每一种声音画一幅画。"
    ),
    "g2_library_map": (
        "托比从图书馆书架上取下一本书。一张折起来的纸掉了出来。那是一张画着虚线小路的小地图。"
        "小路从窗户开始，在故事书那儿向左拐。托比沿着虚线走到阅读角。在一块软垫子下面，他找到一张卡片。"
        "上面写着：“继续探索。”托比笑了，把地图放回书里，留给下一位读者。"
    ),
    "g2_lost_umbrella": (
        "莉娜：萨姆，你看这雨。我找不到我的雨伞了。\n"
        "萨姆：我有一把蓝色的大伞。我们可以一起走。\n"
        "莉娜：谢谢你。你家在公交站附近吗？\n"
        "萨姆：是的，就在街对面。你呢？\n"
        "莉娜：我家在面包店后面。我下了车可以跑回去。\n"
        "萨姆：那我们走吧。雨越来越大了。\n"
        "莉娜：你的伞就像两个人共用的小屋顶！"
    ),
    "g2_weekend_market": (
        "听米娅讲她的周六早晨。米娅和爸爸八点钟步行去市场。"
        "他们先买了一篮甜甜的桃子，然后挑了一条热乎乎的面包。"
        "在最后一个摊位，米娅给奶奶买了一小罐蜂蜜。"
        "他们沿着河边走回家，在树下分吃了一个桃子。"
    ),
    "g3_science_fair_boat": (
        "诺拉想为科技节做一艘小船。她用旧塑料瓶做船身，用一块布做船帆。"
        "起初，小船在水槽里翻了。诺拉仔细观察，把船帆稍微向左移了一点。"
        "现在小船稳稳地向前走了。诺拉把她的改动记录下来。"
        "科技节那天，她对全班说：“小小的改变也能带来很大的不同。”"
    ),
    "g3_balcony_bird": (
        "凯：妈妈，我们阳台上有一只小鸟。它一动不动。\n"
        "妈妈：我们从门口看看。它的翅膀好像受伤了。\n"
        "凯：我们应该摸它吗？\n"
        "妈妈：不，我们应该保持安静。我这就给动物救助站打电话。\n"
        "凯：我能在它旁边放一个有透气孔的盒子吗？\n"
        "妈妈：可以，这是个好主意。里面再放一块软布。\n"
        "凯：救助人员很快就到。我希望小鸟能再次飞起来。"
    ),
    "g3_school_concert": (
        "请听学校音乐会的通知。音乐会于星期五下午两点在学校礼堂开始。"
        "乐队将演奏三首歌曲，合唱团将在中间唱一首歌。请提前十分钟到达并找到自己的座位。"
        "音乐会后，家长们可以在院子里和学生们见面，一起分享蛋糕。"
    ),
    "g4_bridge_repair": (
        "暴风雨过后，小溪上的步行桥不安全了。三块木板松了，扶手也弯了。"
        "星期六早上，邻居们聚在一起修桥。一位当工程师的阿姨检查了每一颗螺栓，还教孩子们怎样安全地使用工具。"
        "有人搬木头，有人给扶手刷漆，还有人端来热茶。"
        "到傍晚时分，桥又稳稳当当的了。孩子们慢慢走过桥，为自己的一双小手也出了力而感到自豪。"
    ),
    "g4_repair_cafe": (
        "本：这盏台灯上周不亮了。我们能在这里修一下吗？\n"
        "志愿者：我们看看。插头没事，但这根电线松了。\n"
        "本：继续用会有危险吗？\n"
        "志愿者：会，修好之前不要插电。我教你怎样安全地把它拧紧。\n"
        "本：我要先拔掉插头吗？\n"
        "志愿者：一定要。想得很周到。现在看电线是怎样卡在位置上的。\n"
        "本：亮了！谢谢你教我，而不是只帮我做完。"
    ),
    "g4_weather_warning": (
        "这是一则星期六的天气通知。午饭后将出现大雨和大风。"
        "运动场附近的河水可能上涨，所以请远离水边。下雨前，请把小花盆搬进屋里，并关好窗户。"
        "给手机充满电，并在门边放一只手电筒。"
        "如果不需要出门，就待在家里，和家人一起读本书吧。"
    ),
    "g5_tide_pool_survey": (
        "每次退潮，一群学生志愿者都会来到岩石海岸，调查潮池。"
        "他们不采集动物，而是数蜗牛、观察寄居蟹，并把看到的情况记在防水记录板上。"
        "他们还会记下卡在岩石间的塑料瓶或钓鱼线。"
        "之后，他们把发现绘成图，交给镇上的海岸保护小组。"
        "这项工作很慢，但这些记录帮助大家了解海岸一年之中是怎样变化的。"
    ),
    "g5_choosing_project": (
        "玛雅：科技展我们得选一个项目。我喜欢太阳能小车这个主意。\n"
        "利奥：很激动人心，但我们只有两周时间，预算也很少。\n"
        "玛雅：做一个简易净水器怎么样？我们可以用沙子和布来测试。\n"
        "利奥：听起来很实用。我们可以测量水变清了多少。\n"
        "玛雅：我们还可以解释为什么干净的水对每个家庭都很重要。\n"
        "利奥：那就选净水器吧。我带瓶子，你来做检查清单。\n"
        "玛雅：一言为定。清晰的计划胜过没有时间完成的花哨点子。"
    ),
    "g5_museum_night": (
        "欢迎来到博物馆之夜。讲解员将于六点半在主大厅与大家会合。"
        "首先，请参观一楼古代陶器展厅。请慢慢走，轻声说话。"
        "七点十五分，天文馆将放映一部关于星星的短片。"
        "最后一项活动八点开始：在鲸鱼展厅旁上绘画课。"
        "服务台可以免费领取纸和铅笔。博物馆九点闭馆。"
    ),
    "g6_seed_library": (
        "在公共图书馆的一角，一只木柜里排着一行行小纸包。每个纸包里都装着一种当地花卉或蔬菜的种子。"
        "读者可以在春天借走几包，回家种下，到了秋天再送回新收的种子。"
        "这只木柜由志愿者管理，他们相信，当人们分享长得好的作物时，邻里会变得更紧密。"
        "今年，图书馆新增了一个本子，让种植者记录土壤、天气和收成。"
        "这些简单的笔记如今成了下一季园丁的活指南。"
    ),
    "g6_garden_interview": (
        "主任：你为什么想加入我们的社区花园团队？\n"
        "学生：我喜欢种菜，也想学会怎样为许多家庭规划花园。\n"
        "主任：你组织过集体工作吗？\n"
        "学生：组织过。在学校，我负责安排班级的清洁值日表，有人缺席时我会调整。\n"
        "主任：这份工作开始得很早，每周两次。你能兼顾学习吗？\n"
        "学生：能。我会在前一天晚上完成作业，并按时到岗。\n"
        "主任：很好。我们看重可靠的人，胜过完美的答案。"
    ),
    "g6_council_meeting": (
        "这是周二晚上镇议会会议的报道。"
        "一群居民提出了在集市街修建一条窄自行车道并种二十棵遮阴树的计划。"
        "支持者说，这条车道会让上学路更安全。店主们询问施工期间送货如何进行。"
        "工程师回答说，大部分工程会在周日进行，街道将保持通行。"
        "议会当晚没有投票。议员们将研究成本，并于下周邀请居民参加第二次会议。"
    ),
}

EXTRA_TEXTS: List[Dict[str, Any]] = [
    {
        "id": "g1_rain_boots",
        "grade_band": "G1",
        "kind": "passage",
        "title": "The Rain Boots",
        "title_zh": "雨靴",
        "theme": "daily",
        "text": (
            "It is raining. Ana puts on her yellow boots. She jumps in a small puddle. "
            "Splash! Her little brother laughs. He wants a turn too. "
            "Ana holds his hand. They jump together. Splash, splash! "
            "Mom calls them to the door. Two pairs of boots wait by the mat."
        ),
        "zh": (
            "下雨了。安娜穿上她的黄雨靴。她跳进一个小水坑。哗啦！她的弟弟笑了。他也想玩一玩。"
            "安娜牵着他的手。他们一起跳。哗啦，哗啦！妈妈在门口叫他们。门垫旁摆着两双雨靴。"
        ),
        "questions": [
            {"q": "What color are Ana's boots?", "answer": "Yellow."},
            {"q": "Who jumps with Ana?", "answer": "Her little brother."},
        ],
    },
    {
        "id": "g1_breakfast_eggs",
        "grade_band": "G1",
        "kind": "dialogue",
        "title": "Breakfast for Two",
        "title_zh": "两个人的早餐",
        "theme": "food",
        "text": (
            "Bo: Dad, I can help with breakfast.\n"
            "Dad: Thank you, Bo. Please bring two eggs.\n"
            "Bo: Here they are. Are they for us?\n"
            "Dad: Yes. One for you and one for me.\n"
            "Bo: I like my egg with bread.\n"
            "Dad: Good. The bread is on the table.\n"
            "Bo: Yum! Breakfast is ready!"
        ),
        "zh": (
            "博：爸爸，我可以帮忙做早餐。\n"
            "爸爸：谢谢你，博。请拿两个鸡蛋来。\n"
            "博：给你。是给我们的吗？\n"
            "爸爸：是的。一个给你，一个给我。\n"
            "博：我喜欢鸡蛋配面包。\n"
            "爸爸：好。面包在桌子上。\n"
            "博：真香！早餐做好啦！"
        ),
        "questions": [
            {"q": "How many eggs does Bo bring?", "answer": "Two."},
            {"q": "What does Bo like with his egg?", "answer": "Bread."},
        ],
    },
    {
        "id": "g2_bean_pot",
        "grade_band": "G2",
        "kind": "passage",
        "title": "The Class Bean Pot",
        "title_zh": "班级豆苗盆",
        "theme": "school",
        "text": (
            "Our class has a bean pot by the window. Each child gets one bean. "
            "I put my bean in the soil and give it a little water. "
            "Days pass. My bean sends up a green stem with two small leaves. "
            "The pot is on the sunlit side, so the plants lean toward the glass. "
            "We draw them every Friday. It is fun to watch them grow."
        ),
        "zh": (
            "我们班在窗边放了一个豆苗盆。每个孩子分到一颗豆子。"
            "我把豆子放进土里，给它浇了一点水。几天过去了。我的豆子长出了一根绿茎，上面有两片小叶子。"
            "花盆放在向阳的一侧，所以小苗都朝着玻璃长。我们每周五画一次豆苗。看着它们长大真有趣。"
        ),
        "questions": [
            {"q": "Where is the bean pot?", "answer": "By the window."},
            {"q": "How often do the children draw the plants?", "answer": "Every Friday."},
        ],
    },
    {
        "id": "g2_bus_stop_sign",
        "grade_band": "G2",
        "kind": "dialogue",
        "title": "The Bus Stop Sign",
        "title_zh": "公交站牌",
        "theme": "travel",
        "text": (
            "Ella: Look, the sign says Bus 12. Is that our bus?\n"
            "Grandpa: Yes. It goes to the park.\n"
            "Ella: How many stops?\n"
            "Grandpa: Only four. We get off at the last stop.\n"
            "Ella: My feet are tired.\n"
            "Grandpa: Then the bus is a good friend today.\n"
            "Ella: Here it comes! It is green and white."
        ),
        "zh": (
            "艾拉：看，站牌上写着12路。那是我们的车吗？\n"
            "爷爷：是的。它开往公园。\n"
            "艾拉：有几站？\n"
            "爷爷：只有四站。我们在终点站下车。\n"
            "艾拉：我的脚累了。\n"
            "爷爷：那今天公交车就是好朋友了。\n"
            "艾拉：车来了！它是绿白相间的。"
        ),
        "questions": [
            {"q": "Which bus do they take?", "answer": "Bus 12."},
            {"q": "Where do they get off?", "answer": "At the last stop."},
        ],
    },
    {
        "id": "g3_library_card",
        "grade_band": "G3",
        "kind": "passage",
        "title": "The Lost Library Card",
        "title_zh": "丢失的借书证",
        "theme": "community",
        "text": (
            "On Monday, Owen could not find his library card. He looked in his schoolbag and under his bed, but it was not there. "
            "He walked back to the library and told the librarian. She showed him a small box of lost cards. "
            "His card was inside, with a note from a neighbor who had found it near the bus stop. "
            "Owen thanked the librarian and wrote a thank-you note for the box. Since then, he keeps his card in a bright red pocket."
        ),
        "zh": (
            "星期一，欧文找不到他的借书证了。他翻遍了书包和床底下，都没有。"
            "他走回图书馆告诉了图书管理员。管理员给他看了一个装失物的小盒子。"
            "他的借书证就在里面，旁边附着一张便条，是位邻居在公交站附近捡到的。"
            "欧文谢过管理员，又为失物盒写了一封感谢信。从那以后，他把借书证放在一个鲜红的口袋里。"
        ),
        "questions": [
            {"q": "Where was Owen's card found?", "answer": "Near the bus stop."},
            {"q": "Where does Owen keep his card now?", "answer": "In a bright red pocket."},
        ],
    },
    {
        "id": "g3_kite_afternoon",
        "grade_band": "G3",
        "kind": "listening",
        "title": "A Kite in the Afternoon",
        "title_zh": "下午的风筝",
        "theme": "weather",
        "text": (
            "Good afternoon, boys and girls. Today the wind is soft and the sky is clear. "
            "After class, we will fly our paper kites on the field. "
            "Hold the string and run a few steps. When the wind lifts the kite, let the string go slowly. "
            "If the kite turns down, pull the string a little. "
            "Please stay away from the trees and the road. We will meet back at the gate at four."
        ),
        "zh": (
            "孩子们，下午好。今天风很柔和，天空晴朗。下课后，我们要去操场上放纸风筝。"
            "握住线，跑几步。风把风筝托起来时，就慢慢放线。如果风筝往下栽，就稍微收一收线。"
            "请远离树木和马路。我们四点在大门口集合。"
        ),
        "questions": [
            {"q": "What is the weather like today?", "answer": "The wind is soft and the sky is clear."},
            {"q": "What should you do if the kite turns down?", "answer": "Pull the string a little."},
            {"q": "Where will they meet at four?", "answer": "At the gate."},
        ],
    },
    {
        "id": "g4_river_cleanup",
        "grade_band": "G4",
        "kind": "passage",
        "title": "The River Cleanup",
        "title_zh": "清理河岸",
        "theme": "environment",
        "text": (
            "Last Sunday, forty students and their families met at the river bridge. They wore gloves and carried large bags. "
            "Their goal was simple: pick up rubbish along the bank before it reached the water. "
            "Some students found plastic bottles inside the reeds. Others pulled paper and old rope out of the mud. "
            "A local shop sent warm drinks, and a teacher kept a count of each kind of rubbish. "
            "By noon, the bank looked clean. The count was shared with the town so that more bins could be placed near the path."
        ),
        "zh": (
            "上周日，四十名学生和家长在河桥边集合。他们戴着手套，提着大袋子。"
            "他们的目标很简单：在垃圾进入河水之前，把河岸上的垃圾捡干净。"
            "有些学生在芦苇丛里发现了塑料瓶，还有些人从泥里拽出了纸片和旧绳子。"
            "当地一家商店送来了热饮，一位老师负责统计每种垃圾的数量。"
            "到中午，河岸变得干干净净。统计结果交给了镇里，以便在小路旁增设更多垃圾桶。"
        ),
        "questions": [
            {"q": "What was the group's goal?", "answer": "To pick up rubbish along the bank before it reached the water."},
            {"q": "Why was the rubbish count shared with the town?", "answer": "So that more bins could be placed near the path."},
        ],
    },
    {
        "id": "g4_corner_mirror",
        "grade_band": "G4",
        "kind": "dialogue",
        "title": "The Corner Mirror",
        "title_zh": "拐角处的凸面镜",
        "theme": "safety",
        "text": (
            "Ivy: Dad, why is there a round mirror on that pole?\n"
            "Dad: It helps drivers see around the blind corner.\n"
            "Ivy: I see a van in it! It looks so small.\n"
            "Dad: Yes, the mirror makes things look farther away, so we must be careful.\n"
            "Ivy: Should we cross here?\n"
            "Dad: Let's use the crossing. The mirror is for drivers, not a stop sign.\n"
            "Ivy: I will look both ways and listen too."
        ),
        "zh": (
            "艾薇：爸爸，那根杆子上为什么有一面圆镜子？\n"
            "爸爸：它能让司机看到盲弯另一边的情况。\n"
            "艾薇：我在里面看到一辆货车！它看上去好小。\n"
            "爸爸：是的，镜子会让东西看起来更远，所以我们必须小心。\n"
            "艾薇：我们要在这里过马路吗？\n"
            "爸爸：我们走人行横道吧。这面镜子是给司机看的，不是停车标志。\n"
            "艾薇：我会左右看，也会用耳朵听。"
        ),
        "questions": [
            {"q": "What does the round mirror help drivers do?", "answer": "See around the blind corner."},
            {"q": "Why must people be careful when looking in the mirror?", "answer": "Because the mirror makes things look farther away."},
        ],
    },
    {
        "id": "g5_bird_migration",
        "grade_band": "G5",
        "kind": "passage",
        "title": "Watching the Birds Move",
        "title_zh": "观鸟迁徙",
        "theme": "science",
        "text": (
            "Every autumn, a nature club visits the hills to watch birds on their way south. The students do not chase the birds. "
            "They sit quietly, write down the time, and count how many birds pass each hour. "
            "They also note the weather and the direction of the wind. "
            "When the wind comes from the north, the birds often fly lower and rest by the lake. "
            "Over three years, the club's records show that the first big group arrives about a week later than it did before. "
            "Students say the data does not give a simple answer, but it gives a real question."
        ),
        "zh": (
            "每年秋天，自然社团都会去山里观察南飞的鸟。学生们不会追逐鸟群。"
            "他们安静地坐着，记下时间，数一数每小时飞过多少只鸟。他们还会记录天气和风向。"
            "当风从北方吹来时，鸟儿常常飞得更低，在湖边休息。"
            "三年来，社团的记录显示，第一批大群鸟的出现时间比过去晚了大约一周。"
            "学生们说，这些数据给不出简单的答案，却引出了一个真实的问题。"
        ),
        "questions": [
            {"q": "How do the students watch the birds without disturbing them?", "answer": "They sit quietly and record what they see."},
            {"q": "What do the students note besides the number of birds?", "answer": "The time, the weather, and the direction of the wind."},
            {"q": "What does the three-year record show?", "answer": "The first big group arrives about a week later than before."},
        ],
    },
    {
        "id": "g5_lantern_calendar",
        "grade_band": "G5",
        "kind": "listening",
        "title": "The Lantern Calendar",
        "title_zh": "灯笼日历",
        "theme": "culture",
        "text": (
            "Welcome to the community hall. Before you is a long wall of paper lanterns made by local families. "
            "Each lantern shows one festival and one family activity. "
            "The red lantern near the door shows the Spring Festival and a picture of making dumplings. "
            "The blue one in the middle shows a summer lantern boat and a bowl of rice cakes. "
            "The yellow one at the end shows a moon-viewing night and a small table of fruit. "
            "Look closely: these are not the only ways to celebrate. A small box by the wall invites you to add your own family tradition."
        ),
        "zh": (
            "欢迎来到社区活动室。你们面前是一整面纸灯笼墙，都是当地家庭制作的。"
            "每盏灯笼展示一个节日和一项家庭活动。"
            "门边那盏红灯笼展示的是春节，画着包饺子的场景。"
            "中间那盏蓝灯笼展示的是夏日的灯船，配着一碗米糕。"
            "最后那盏黄灯笼展示的是赏月之夜，配着一小桌水果。"
            "请仔细看：这些并不是庆祝的唯一方式。墙边的小盒子邀请你写下自己家的传统。"
        ),
        "questions": [
            {"q": "What does the red lantern show?", "answer": "The Spring Festival and making dumplings."},
            {"q": "What are visitors invited to do with the small box?", "answer": "Add their own family tradition."},
        ],
    },
    {
        "id": "g6_robot_arm",
        "grade_band": "G6",
        "kind": "passage",
        "title": "The Robot That Sorted Bottles",
        "title_zh": "分拣瓶子的机器人",
        "theme": "technology",
        "text": (
            "In the school technology room, a small robot arm stands beside a box of empty bottles. The team built it to separate clear bottles from colored ones. "
            "At first, the arm sent every bottle into the same bin. The students found the problem: a thin clear bottle let the light pass through, so the sensor treated it like glass. "
            "They added a second light and wrote a new rule for the controller. "
            "After many tests, the arm sorted forty bottles with only two mistakes. "
            "Their teacher asked a harder question: what should the robot do when it cannot decide? The team decided that it should stop and call a person, not guess."
        ),
        "zh": (
            "在学校科技室里，一只小机械臂立在一箱空瓶子旁边。团队造它是为了把透明瓶和有色瓶分开。"
            "起初，机械臂把所有的瓶子都送进了同一个箱子。学生们找到了问题：薄薄的透明瓶会让光线透过去，传感器便把它当成了玻璃。"
            "他们加了第二盏灯，并为控制器写了一条新规则。"
            "经过多次测试，机械臂分拣了四十个瓶子，只出了两次错。"
            "老师又提出了一个更难的问题：当机器人无法判断时，它该怎么做？团队决定，它应该停下来请人来处理，而不是去猜。"
        ),
        "questions": [
            {"q": "What was the robot arm built to do?", "answer": "Separate clear bottles from colored ones."},
            {"q": "Why did the sensor mistake a thin clear bottle for glass?", "answer": "Because light passed through it."},
            {"q": "What did the team decide the robot should do when it cannot decide?", "answer": "Stop and call a person, not guess."},
        ],
    },
    {
        "id": "g6_school_debate",
        "grade_band": "G6",
        "kind": "dialogue",
        "title": "The School Debate",
        "title_zh": "学校辩论会",
        "theme": "school",
        "text": (
            "Ms. Lin: Our topic today is: should our school start a weekly repair hour?\n"
            "Aron: I agree. Broken chairs and lamps fill our storage room. Repairing them saves money and teaches skills.\n"
            "Bea: I worry about time. We already have many lessons, and repairs can be dangerous.\n"
            "Aron: We could begin with simple things, like button sewing and book mending, and work with a teacher.\n"
            "Bea: That sounds safer. But who decides what is too dangerous?\n"
            "Ms. Lin: A good point. A clear list of safe tasks and a trained adult could answer both concerns.\n"
            "Aron: Then let's test it for four weeks and bring back the results."
        ),
        "zh": (
            "林老师：今天的辩题是：我们学校要不要每周设一节维修课？\n"
            "阿伦：我同意。坏椅子和坏台灯塞满了储藏室。修理既能省钱，又能教我们技能。\n"
            "比娅：我担心时间。我们的课已经很多了，而且修理可能有危险。\n"
            "阿伦：我们可以从简单的事情开始，比如钉纽扣、补图书，并由老师带着做。\n"
            "比娅：那样更安全。但谁来判定什么算太危险？\n"
            "林老师：说得好。一份明确的安全任务清单，加上一位受过培训的成年人，可以回应双方的担忧。\n"
            "阿伦：那我们就试四周，再把结果带回来。"
        ),
        "questions": [
            {"q": "What is the debate topic?", "answer": "Whether the school should start a weekly repair hour."},
            {"q": "Why is Bea worried about the idea?", "answer": "Because of time and safety."},
            {"q": "What do they agree to do in the end?", "answer": "Test the idea for four weeks and bring back the results."},
        ],
    },
    {
        "id": "g7_island_energy_plan",
        "grade_band": "G7",
        "kind": "passage",
        "title": "The Island Energy Plan",
        "title_zh": "海岛能源计划",
        "theme": "science",
        "text": (
            "For decades, the small island depended on diesel shipped across the sea, a costly habit that left the town exposed whenever storms delayed the supply boats. "
            "Last spring, the council asked residents to compare three paths: keep the old system, build a wind farm on the northern ridge, or combine wind power with a battery store and a limited diesel backup. "
            "The wind farm promised cheap electricity on windy days, yet it could not calmly cover still summer evenings, and some farmers objected that the turbines would ruin the view. "
            "The combined plan cost more at the start, but the battery could hold afternoon wind until the evening cooking peak, cutting fuel use by nearly two thirds. "
            "After six public meetings, the council chose the combined path and added a condition: a local committee would publish monthly figures on cost, output, and downtime. "
            "The island's experience suggests that energy choices are never purely technical; they reflect what a community values and whom it trusts to keep score."
        ),
        "zh": (
            "几十年来，这座小岛一直依赖渡海运来的柴油。这种昂贵的方式让全镇在暴风雨延误补给船时格外被动。"
            "去年春天，议会请居民比较三条路线：维持旧系统；在北面山脊建风电场；或把风电与电池储能结合起来，再保留有限的柴油备用。"
            "风电场承诺在大风天提供廉价电力，却难以从容应对无风的夏夜；一些农民还反对，认为风机会破坏景色。"
            "组合方案初期花费更高，但电池可以把午后的风能储存到晚间做饭高峰，把燃料使用量削减近三分之二。"
            "经过六次公开会议，议会选择了组合路线，并附加一个条件：由当地委员会每月公布成本、发电量和停机时间的数据。"
            "这座海岛的经历说明，能源选择从来不只是技术问题；它反映了一个社区看重什么，以及信任谁来如实记录成绩。"
        ),
        "questions": [
            {"q": "What were the three paths compared by residents?", "answer": "Keep the old system, build a wind farm, or combine wind power with a battery store and limited diesel backup."},
            {"q": "Why did some farmers object to the wind farm?", "answer": "They thought the turbines would ruin the view."},
            {"q": "What condition did the council add to its choice?", "answer": "A local committee would publish monthly figures on cost, output, and downtime."},
        ],
    },
    {
        "id": "g7_market_ledger",
        "grade_band": "G7",
        "kind": "passage",
        "title": "The Old Market Ledger",
        "title_zh": "旧集市账本",
        "theme": "history",
        "text": (
            "When a local history club opened the archive of the town's old market, they expected tax records and little else. "
            "Instead, they found a leather-bound ledger kept by a fruit seller in the late nineteenth century. "
            "Alongside prices for pears and plums, the seller noted small remarks: which road was muddy, which bridge needed repair, and which family had lost its roof in a spring flood. "
            "The remarks are brief, yet they allow historians to see the market as a place where weather, transport, and ordinary fortune met. "
            "One entry records that a basket of fruit was given to miners returning from a strike, a line that raises questions about debt, sympathy, and the limits of written evidence. "
            "The club is now scanning the ledger and inviting residents to help read names that time has faded."
        ),
        "zh": (
            "当当地的历史社团打开小镇旧集市档案时，他们原以为只有税务记录。"
            "没想到，他们发现了一本十九世纪末由一位水果商保存的皮面账本。"
            "除了梨和李子的价格，这位商人还写下简短的备注：哪条路泥泞，哪座桥需要修，哪户人家在春汛中失去了屋顶。"
            "这些备注很短，却让历史学者看到，集市是一个天气、交通与普通人的际遇交汇的地方。"
            "有一条记录说，一篮水果被送给罢工归来的矿工；这一行字引出了关于债务、同情以及书面证据限度的疑问。"
            "社团现在正把账本扫描存档，并邀请居民一起辨认那些被时间磨淡的姓名。"
        ),
        "questions": [
            {"q": "What did the history club expect to find in the archive?", "answer": "Tax records and little else."},
            {"q": "What kinds of details did the fruit seller note besides prices?", "answer": "Which road was muddy, which bridge needed repair, and which family had lost its roof in a spring flood."},
            {"q": "Why is the entry about the miners important to historians?", "answer": "It raises questions about debt, sympathy, and the limits of written evidence."},
        ],
    },
    {
        "id": "g7_letter_to_editor",
        "grade_band": "G7",
        "kind": "dialogue",
        "title": "A Letter to the Editor",
        "title_zh": "给编辑的一封信",
        "theme": "media",
        "text": (
            "Editor: Your letter contains a strong claim. You say the town should turn the empty station into a young people's space. What is your evidence?\n"
            "Writer: I spent three Saturdays counting visitors at the station. Fewer than ten people passed each hour, while the youth center nearby turned away children every afternoon.\n"
            "Editor: That is useful, but a single station does not prove the whole town needs a new center.\n"
            "Writer: True. That is why I also interviewed six families and two shop owners. All six families said they needed a quiet place for homework after school.\n"
            "Editor: Will you include the families who disagreed?\n"
            "Writer: Yes. One shop owner feared noise and litter. I will report his concern honestly and suggest a trial period with clear rules.\n"
            "Editor: Good. A fair letter does not hide the other side; it explains why the writer still reached a different conclusion."
        ),
        "zh": (
            "编辑：你的来信提出了一个很有力度的主张。你说镇里应该把空置的车站改造成青少年活动空间。你的依据是什么？\n"
            "作者：我花了三个星期六在车站数人流。每小时经过的人不到十个，而附近的青少年中心每天下午都因为人满而把孩子拒之门外。\n"
            "编辑：这很有用，但仅凭一个车站并不能证明全镇都需要一个新中心。\n"
            "作者：确实。所以我还访谈了六个家庭和两位店主。六个家庭都说，他们需要放学后能安静写作业的地方。\n"
            "编辑：你会把不同意的家庭也写进去吗？\n"
            "作者：会。有一位店主担心噪音和垃圾。我会如实写出他的顾虑，并建议设一个规则明确的试用期。\n"
            "编辑：很好。一封公正的信不会隐藏另一方，而是解释作者为何仍然得出了不同的结论。"
        ),
        "questions": [
            {"q": "What evidence did the writer first give for the proposal?", "answer": "He counted visitors at the station on three Saturdays."},
            {"q": "What did the six families say they needed?", "answer": "A quiet place for homework after school."},
            {"q": "How does the writer plan to treat the shop owner's concern?", "answer": "Report it honestly and suggest a trial period with clear rules."},
        ],
    },
    {
        "id": "g7_rain_gauge",
        "grade_band": "G7",
        "kind": "listening",
        "title": "Reading the Rain Gauge",
        "title_zh": "读雨量器",
        "theme": "science",
        "text": (
            "Today's lab report comes from our weather station on the school roof. Every morning at seven, two students read the rain gauge and write the number on a shared chart. "
            "This month the chart shows something odd: total rainfall is close to the ten-year average, yet the number of days without rain has risen. "
            "In other words, the rain is arriving in shorter, heavier showers rather than gentle spells. "
            "Heavy showers can wash soil off bare slopes and fill drains faster than they can carry the water away. "
            "Our teacher warns us not to draw a large conclusion from one month. We will compare the chart with the soil-moisture readings collected by the older classes. "
            "If the pattern continues, the school may plant deeper-rooted grass along the edge of the field."
        ),
        "zh": (
            "今天的实验报告来自设在学校屋顶的气象站。每天早上七点，两名学生读取雨量器，并把数字记在一张共享图表上。"
            "这个月的图表显示出一点反常：总降雨量接近十年平均值，但无雨天数却增加了。"
            "换句话说，雨水变成了更短、更猛的阵雨，而不是连绵的细雨。"
            "强阵雨会从光秃的坡地冲走土壤，还会让排水沟来不及排走积水。"
            "老师提醒我们，不要凭一个月的数据就下大结论。我们会把这张图表和高年级收集的土壤湿度读数作比较。"
            "如果这种趋势持续下去，学校可能会在操场边缘种一些扎根更深的草。"
        ),
        "questions": [
            {"q": "What does the chart show this month?", "answer": "Total rainfall is close to the ten-year average, but the number of dry days has risen."},
            {"q": "Why does the teacher warn against a large conclusion?", "answer": "Because one month of data is not enough."},
            {"q": "What may the school do if the pattern continues?", "answer": "Plant deeper-rooted grass along the edge of the field."},
        ],
    },
    {
        "id": "g7_quiet_volunteer",
        "grade_band": "G7",
        "kind": "passage",
        "title": "The Quiet Volunteer",
        "title_zh": "安静的志愿者",
        "theme": "society",
        "text": (
            "Nobody in the neighborhood could say exactly when Mr. Shen began tending the small garden beside the bus shelter. "
            "He watered the plants early, swept the broken glass after windy nights, and left a wooden bench repaired before anyone had asked. "
            "When students from the nearby school started a volunteer club, they invited him to speak. He arrived with a faded notebook and read out a list of tasks he had done for years. "
            "The students were surprised by how little of his work had been noticed. "
            "Their club then made a simple schedule so that no one would have to carry the quiet tasks alone. "
            "Mr. Shen said only that a place becomes yours when you begin to care for it without waiting to be praised."
        ),
        "zh": (
            "街区里没有人说得清，沈先生究竟是从什么时候开始照料公交站旁那块小园的。"
            "他清早浇水，大风夜里过后扫掉碎玻璃，还在没人开口之前修好了一张木凳。"
            "附近学校的学生办起志愿者社团后，邀请他来讲一讲。他带着一本褪色的笔记本来了，念出一串他做了多年的活儿。"
            "学生们很惊讶，他的许多付出原来一直没被注意到。"
            "于是社团排了一张简单的轮值表，好让那些安静的活儿不再只由一个人承担。"
            "沈先生只说了一句：当你开始不图夸奖地去照料一个地方，那里就成了你的地方。"
        ),
        "questions": [
            {"q": "What tasks did Mr. Shen do for the neighborhood?", "answer": "He watered the plants, swept broken glass, and repaired a bench."},
            {"q": "What did the students' club do after hearing him?", "answer": "Made a simple schedule so no one would carry the quiet tasks alone."},
            {"q": "What did Mr. Shen mean by his last sentence?", "answer": "Caring for a place without waiting for praise makes it yours."},
        ],
    },
]