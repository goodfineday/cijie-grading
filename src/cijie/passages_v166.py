"""v1.66 分级短文扩展：新增 14 篇原创文本（G1–G7 每学段 +2，共 63 篇）。

全部英文、中文译文、人物与题目均为本项目独立创作，场景虚构，不对应任何教材或练习。
低学段有意控制超纲词；人物名仍为虚构原创。
"""

from __future__ import annotations

from typing import Any, Dict, List

EXTRA_TEXTS_V166: List[Dict[str, Any]] = [
    {
        "id": "g1_cup_bean",
        "grade_band": "G1",
        "kind": "passage",
        "title": "The Bean in the Cup",
        "title_zh": "杯子里的豆子",
        "theme": "nature",
        "text": (
            "Ben has a paper cup. He puts wet paper in the cup. "
            "He puts one bean on the paper. The cup sits by the sunny window. "
            "Ben gives it water each day. One week later, Ben sees a small green leaf. "
            "He shows the cup to his class. \"It is a little plant!\" says Ben."
        ),
        "zh": (
            "本有一个纸杯。他把湿纸放进杯里，又在纸上放了一颗豆子。"
            "杯子放在阳光照着的窗边。本每天给它浇水。"
            "一周后，本看见了一片小小的绿叶。他把杯子拿给全班看。"
            "“它是一棵小植物！”本说。"
        ),
        "questions": [
            {"q": "What does Ben put in the cup?", "answer": "Wet paper and one bean."},
            {"q": "Where does the cup sit?", "answer": "By the sunny window."},
        ],
    },
    {
        "id": "g1_sock_hat",
        "grade_band": "G1",
        "kind": "dialogue",
        "title": "A Hat for Pip",
        "title_zh": "给皮普的帽子",
        "theme": "weather",
        "text": (
            "Mina: Look! Snow is falling.\n"
            "Sam: I have my red hat. Do you have a hat?\n"
            "Mina: Yes, I do. But Pip has no hat.\n"
            "Sam: Pip is a dog! Dogs do not wear hats.\n"
            "Mina: It is cold. Here is an old sock.\n"
            "Sam: Ha! Now Pip has a warm hat too."
        ),
        "zh": (
            "米娜：看！下雪了。\n"
            "萨姆：我戴着红帽子。你有帽子吗？\n"
            "米娜：有的。可皮普没有帽子。\n"
            "萨姆：皮普是只狗呀！狗不戴帽子。\n"
            "米娜：天很冷。这里有一只旧袜子。\n"
            "萨姆：哈！现在皮普也有暖和的帽子了。"
        ),
        "questions": [
            {"q": "What is falling?", "answer": "Snow."},
            {"q": "What does Mina give Pip?", "answer": "An old sock."},
        ],
    },
    {
        "id": "g2_lost_mitten",
        "grade_band": "G2",
        "kind": "passage",
        "title": "The Lost Mitten",
        "title_zh": "丢失的手套",
        "theme": "school",
        "text": (
            "Nora lost one blue mitten at school. She looked in her desk and under the chairs. "
            "Her friend Leo helped her look in the hall. Then Nora saw something blue in the lost-and-found box. "
            "It was her mitten! A teacher had found it near the art room. "
            "Nora wrote a thank-you note and put it on the box."
        ),
        "zh": (
            "诺拉在学校丢了一只蓝手套。她找了课桌里和椅子下面。"
            "她的朋友利奥帮她在走廊里找。后来诺拉在失物招领箱里看见了蓝色的东西。"
            "正是她的手套！是一位老师在美术教室附近捡到的。"
            "诺拉写了一张感谢条，贴在箱子上。"
        ),
        "questions": [
            {"q": "What color is the lost mitten?", "answer": "Blue."},
            {"q": "Where did a teacher find it?", "answer": "Near the art room."},
        ],
    },
    {
        "id": "g2_shopping_list",
        "grade_band": "G2",
        "kind": "dialogue",
        "title": "The Shopping List",
        "title_zh": "购物清单",
        "theme": "food",
        "text": (
            "Dad: We need soup for dinner. Can you read the list?\n"
            "Lily: Yes. We have carrots, but we need two potatoes.\n"
            "Dad: And what else?\n"
            "Lily: We need a small bag of rice. Oh, the list says one tomato too.\n"
            "Dad: Good. Let's find a basket and pick them together.\n"
            "Lily: I will put the tomato on top so it does not get hurt."
        ),
        "zh": (
            "爸爸：我们晚饭需要做汤。你能读一下清单吗？\n"
            "莉莉：好的。我们有胡萝卜，但还需要两个土豆。\n"
            "爸爸：还有别的吗？\n"
            "莉莉：我们需要一小袋米。哦，清单上还写着一个西红柿。\n"
            "爸爸：好。我们找个篮子，一起挑吧。\n"
            "莉莉：我把西红柿放在最上面，这样它就不会被压坏。"
        ),
        "questions": [
            {"q": "How many potatoes do they need?", "answer": "Two."},
            {"q": "Where does Lily put the tomato?", "answer": "On top."},
        ],
    },
    {
        "id": "g3_honey_jar",
        "grade_band": "G3",
        "kind": "passage",
        "title": "The Honey Jar",
        "title_zh": "蜂蜜罐",
        "theme": "nature",
        "text": (
            "Grandpa keeps four beehives behind the garden. One morning he found the lid off one jar of honey. "
            "A little bear could not reach the garden, so everyone guessed a thief had come at night. "
            "Grandpa laughed and pointed at the muddy footprints. They led to the pond, not to the road. "
            "A badger had smelled the sweet honey and pushed the jar over. "
            "Grandpa put a heavy stone on every lid after that."
        ),
        "zh": (
            "爷爷在花园后面养了四箱蜜蜂。一天早晨，他发现一罐蜂蜜的盖子开了。"
            "一只小熊够不到花园，所以大家都猜是夜里来了小偷。"
            "爷爷笑着指了指泥脚印。脚印通向池塘，而不是大路。"
            "原来是一只獾闻到了甜甜的蜂蜜，把罐子推倒了。"
            "从那以后，爷爷在每只盖子上都压了一块大石头。"
        ),
        "questions": [
            {"q": "How many beehives does Grandpa keep?", "answer": "Four."},
            {"q": "What animal pushed the jar over?", "answer": "A badger."},
        ],
    },
    {
        "id": "g3_paper_bridge",
        "grade_band": "G3",
        "kind": "passage",
        "title": "The Paper Bridge",
        "title_zh": "纸桥",
        "theme": "science",
        "text": (
            "Our science teacher gave each group one sheet of paper and ten small stones. "
            "We had to build a bridge between two books. At first our bridge bent in the middle. "
            "Then Ada folded the paper again and again. The folds made the bridge much stronger. "
            "It held all ten stones without falling. We learned that a simple fold can carry a big weight."
        ),
        "zh": (
            "科学老师给每组一张纸和十颗小石子。我们要在两本书之间搭一座桥。"
            "起初，我们搭的桥从中间弯了下去。后来艾达把纸反复折叠。"
            "折痕让桥结实了许多。它托住了全部十颗石子，没有塌。"
            "我们明白了，一个简单的折叠就能承受很大的重量。"
        ),
        "questions": [
            {"q": "What did each group get?", "answer": "One sheet of paper and ten small stones."},
            {"q": "What made the bridge stronger?", "answer": "Folding the paper again and again."},
        ],
    },
    {
        "id": "g4_old_radio",
        "grade_band": "G4",
        "kind": "passage",
        "title": "The Old Radio",
        "title_zh": "旧收音机",
        "theme": "family",
        "text": (
            "In the corner of our kitchen sits an old radio. My grandfather says it is older than my father. "
            "Last Saturday it suddenly went silent. Everyone thought it was broken for good. "
            "Grandpa opened the back and found a little dust inside. He cleaned it gently with a soft brush and changed one wire. "
            "Then music filled the kitchen again. Now we turn it on every breakfast, and Grandpa tells us what songs he heard as a boy."
        ),
        "zh": (
            "我家厨房的角落里放着一台旧收音机。爷爷说它比我爸爸年纪还大。"
            "上周六，它突然不响了。大家都以为它彻底坏了。"
            "爷爷打开后盖，发现里面有些灰尘。他用软刷轻轻清理，还换了一根线。"
            "接着，音乐又充满了厨房。现在我们每天早饭时都打开它，爷爷会讲他小时候听过的歌。"
        ),
        "questions": [
            {"q": "What did Grandpa find inside the radio?", "answer": "A little dust."},
            {"q": "When do they turn the radio on now?", "answer": "Every breakfast."},
        ],
    },
    {
        "id": "g4_seed_swap",
        "grade_band": "G4",
        "kind": "passage",
        "title": "The Seed Swap",
        "title_zh": "交换种子",
        "theme": "community",
        "text": (
            "Every spring our town holds a seed swap in the park. People bring seeds from their gardens and trade them with neighbors. "
            "This year I brought sunflower seeds and received three small packets of tomato and bean seeds. "
            "An older gardener showed me how to write the planting date on each packet. "
            "By the end of the morning, the long table was almost empty. "
            "I cannot wait to see what grows from my new seeds."
        ),
        "zh": (
            "每年春天，我们镇都会在公园举办种子交换活动。人们带来自家花园的种子，和邻居交换。"
            "今年我带了向日葵种子，换到了三小包西红柿和豆子种子。"
            "一位年长的园丁教我如何在每个包上写播种日期。"
            "到上午结束时，长桌几乎空了。我迫不及待想看看新种子会长出什么。"
        ),
        "questions": [
            {"q": "Where does the seed swap take place?", "answer": "In the park."},
            {"q": "What did the writer receive?", "answer": "Three small packets of tomato and bean seeds."},
        ],
    },
    {
        "id": "g5_bee_hotel",
        "grade_band": "G5",
        "kind": "passage",
        "title": "The Bee Hotel",
        "title_zh": "蜜蜂旅馆",
        "theme": "science",
        "text": (
            "Our class built a bee hotel for the school garden. We used a wooden box filled with short tubes of different widths. "
            "Solo bees lay their eggs inside the tubes and seal them with mud. At first we were afraid the bees would sting us. "
            "Our teacher explained that these gentle bees rarely sting and are important pollinators. "
            "For three weeks we recorded visitors in a small notebook. By May, nearly half the tubes were sealed. "
            "The garden soon had more flowers than before, and we had our first real field data."
        ),
        "zh": (
            "我们班为学校花园建了一座蜜蜂旅馆。我们用了一个木箱，里面塞满粗细不同的短管。"
            "独居蜂在管子里产卵，再用泥封住。起初我们怕蜜蜂会蜇人。"
            "老师解释说，这些温和的蜂很少蜇人，还是重要的传粉者。"
            "连续三周，我们在小本子上记录访客。到五月时，近一半的管子被封住了。"
            "花园很快开出了比以前更多的花，我们也第一次拥有了真正的实地数据。"
        ),
        "questions": [
            {"q": "What materials did the class use for the bee hotel?", "answer": "A wooden box and short tubes of different widths."},
            {"q": "How did the class know bees had used the hotel?", "answer": "Nearly half the tubes were sealed."},
        ],
    },
    {
        "id": "g5_solar_cooker",
        "grade_band": "G5",
        "kind": "passage",
        "title": "The Solar Cooker Test",
        "title_zh": "太阳能灶测试",
        "theme": "science",
        "text": (
            "The science club wanted to know whether a simple solar cooker could warm water on a cloudy day. "
            "We covered a small box with black paper, placed a glass jar of water inside, and put the cooker near the window. "
            "We measured the water every ten minutes and wrote the results in a table. "
            "On the sunny test day the water rose by six degrees. On the cloudy day it rose by only one. "
            "Our conclusion was clear: sunlight is the main factor, and black paper helps the box take in more heat."
        ),
        "zh": (
            "科学社团想知道，一个简单的太阳能灶在阴天是否也能把水加热。"
            "我们用黑纸包住一个小盒子，在里面放一玻璃罐水，再把太阳能灶放在窗边。"
            "我们每十分钟测一次水温，并把结果记进表格。"
            "晴天测试那天，水温上升了六度；阴天只上升了一度。"
            "我们的结论很清楚：阳光是主要因素，黑纸能帮助盒子吸收更多热量。"
        ),
        "questions": [
            {"q": "How often did the students measure the water?", "answer": "Every ten minutes."},
            {"q": "How much did the water rise on the cloudy day?", "answer": "Only one degree."},
        ],
    },
    {
        "id": "g6_library_of_things",
        "grade_band": "G6",
        "kind": "passage",
        "title": "The Library of Things",
        "title_zh": "物品图书馆",
        "theme": "community",
        "text": (
            "A new library opened in our town last month, but it does not lend only books. "
            "It also lends tools that families rarely use: a ladder, a sewing machine, a set of garden spades and two small tents. "
            "The idea is simple. Instead of buying an item that will sit in a cupboard for years, residents borrow it for a few days. "
            "During its first month, the library lent out 120 items and received only three late returns. "
            "The librarian says the next step is to add repair tools so that visitors can fix broken things instead of throwing them away."
        ),
        "zh": (
            "上个月，我们镇新开了一家图书馆，但它不只借书。"
            "它还借出家庭很少用到的工具：梯子、缝纫机、一套园艺铲和两顶小帐篷。"
            "想法很简单。与其买一件会在柜子里放很多年的物品，居民不如借几天。"
            "开业第一个月，图书馆借出了120件物品，只有三次逾期归还。"
            "图书管理员说，下一步是增加维修工具，让来访者能修好破损的东西，而不是把它们扔掉。"
        ),
        "questions": [
            {"q": "What does the library lend besides books?", "answer": "Tools such as a ladder, a sewing machine, garden spades and tents."},
            {"q": "What is the library's next step?", "answer": "To add repair tools."},
        ],
    },
    {
        "id": "g6_river_cleanup_data",
        "grade_band": "G6",
        "kind": "passage",
        "title": "What the River Cleanup Showed",
        "title_zh": "清理河流带来的发现",
        "theme": "environment",
        "text": (
            "Last Sunday, forty volunteers collected rubbish along the river. Their goal was not only to clean the bank but also to understand where the waste came from. "
            "Every bag was weighed and recorded. Most of the waste was plastic bottles, followed by food wrappers and fishing line. "
            "The volunteers then marked each collection point on a map. The results showed that two new bins near the footbridge reduced litter by nearly half. "
            "Based on this evidence, the town plans to place more bins along the busiest walking paths before the summer holiday."
        ),
        "zh": (
            "上周日，四十名志愿者沿河收集垃圾。他们的目标不仅是清理河岸，还想了解垃圾从哪里来。"
            "每个垃圾袋都称了重并记录。垃圾大多是塑料瓶，其次是食品包装和钓鱼线。"
            "随后，志愿者把每个收集点标在地图上。结果显示，人行桥附近新增的两个垃圾桶让垃圾减少了近一半。"
            "基于这些证据，镇上计划在暑假前在步道人流最多的路段增设垃圾桶。"
        ),
        "questions": [
            {"q": "What was most of the waste?", "answer": "Plastic bottles."},
            {"q": "What did the map results show?", "answer": "Two new bins near the footbridge reduced litter by nearly half."},
        ],
    },
    {
        "id": "g7_clock_tower_debate",
        "grade_band": "G7",
        "kind": "passage",
        "title": "The Clock Tower Debate",
        "title_zh": "钟楼之争",
        "theme": "community",
        "text": (
            "For a century, the clock tower has stood above the market square. Its face is cracked, and the old bell no longer rings on the hour. "
            "At a town meeting last week, residents debated how to spend a limited repair budget. "
            "One group argued that the tower should be restored first because it is the town's most recognizable landmark and attracts visitors. "
            "Another group pointed out that the roof of the primary school leaks whenever it rains heavily. "
            "A third proposal suggested repairing the tower in stages while using the square for weekend markets to raise additional funds. "
            "In the end, the committee agreed to request a detailed cost report before making a final decision."
        ),
        "zh": (
            "一个世纪以来，钟楼一直矗立在集市广场上方。它的钟面裂了，老大钟也不再整点敲响。"
            "上周的镇民大会上，居民们讨论了如何花一笔有限的维修预算。"
            "一方认为应优先修复钟楼，因为它是镇上最容易辨认的地标，还能吸引游客。"
            "另一方指出，每逢大雨，小学的屋顶就会漏水。"
            "还有一项提议是分期修复钟楼，同时把广场用于周末市集来筹集额外资金。"
            "最后，委员会同意先要求一份详细的费用报告，再作最终决定。"
        ),
        "questions": [
            {"q": "Why did one group want to restore the tower first?", "answer": "Because it is the town's most recognizable landmark and attracts visitors."},
            {"q": "What will the committee do before making a final decision?", "answer": "Request a detailed cost report."},
        ],
    },
    {
        "id": "g7_night_train_letter",
        "grade_band": "G7",
        "kind": "passage",
        "title": "The Night Train Letter",
        "title_zh": "夜班列车的来信",
        "theme": "society",
        "text": (
            "Dear Editor, I am writing about the plan to close the night train to our valley. Some officials say the line loses money and carries too few passengers. "
            "However, the numbers tell only part of the story. The train takes students home after evening classes and brings night-shift workers to the factory. "
            "If it stops running, these people will depend on late buses that are often delayed by mountain fog. "
            "A better solution would be to keep one night train and link it with a bus that collects passengers from nearby villages. "
            "I urge the council to publish the full passenger data and hold a public meeting before closing the line."
        ),
        "zh": (
            "尊敬的编辑：我写信谈谈关闭通往我们山谷的夜班列车的计划。一些官员说这条线路亏损，乘客太少。"
            "然而，数字只能说明部分问题。这趟列车送学生晚课回家，也把夜班工人送到工厂。"
            "如果停运，这些人将依赖常常因山雾而延误的晚间公交。"
            "更好的办法是保留一趟夜班列车，并与从附近村庄接客的公交衔接。"
            "我呼吁议会先公布完整的乘客数据，并在线路关闭前举行公开会议。"
        ),
        "questions": [
            {"q": "Who depends on the night train according to the writer?", "answer": "Students going home after evening classes and night-shift workers."},
            {"q": "What is the writer's suggested solution?", "answer": "Keep one night train and link it with a bus collecting passengers from nearby villages."},
        ],
    },
]