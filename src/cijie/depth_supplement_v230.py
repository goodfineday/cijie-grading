# -*- coding: utf-8 -*-
"""v2.3.0 高学段深度补充第二批（36 词，项目原创/AI 辅助原创）。

来源：v2.2.0 `depth_priority_queue_v220` 高优先级缺口词（senior / cet4 / cet6 各 12 词）。
本文件不修改冻结主词库与主内容库，只作为学习端课程深度补充层。
全部条目 synthetic=true / human_review=false / real_student_data=false，仍需真人教师逐词复核。
"""
from __future__ import annotations

DEPTH_SUPPLEMENT_V230 = {
    # ------------------------------------------------------------------
    # senior (12)
    # ------------------------------------------------------------------
    "beard": {
        "senses": [{"pos": "noun", "zh": "胡须；络腮胡", "ex": "My grandfather's beard turned gray last winter.", "ex_zh": "我祖父的胡须去年冬天变灰了。"}],
        "phrases": [{"p": "a long beard", "zh": "长胡须", "ex": "The old sailor had a long beard and a kind smile.", "ex_zh": "老水手留着长胡须，笑容和蔼。"}],
        "usage": [{"c": "beard / mustache", "zh": "络腮胡 / 上唇胡须", "tip": "beard 指下巴和脸颊的胡须；mustache 仅指上唇的胡子。", "ex": "He stroked his beard while thinking about the question.", "ex_zh": "他思考问题时捋着胡须。"}],
    },
    "rank": {
        "senses": [{"pos": "noun", "zh": "等级；军衔；v. 排名", "ex": "Soldiers saluted the officer of higher rank.", "ex_zh": "士兵向军衔更高的军官敬礼。"}],
        "phrases": [{"p": "high rank", "zh": "高军衔；高等级", "ex": "The general reached high rank after many years of service.", "ex_zh": "将军服役多年后晋升到高军衔。"}],
        "usage": [{"c": "rank among", "zh": "位列……之中", "tip": "表示“在……中排名”用 rank among / rank as，不直接接介词 in。", "ex": "The city ranks among the safest places to live in the region.", "ex_zh": "这座城市位列该地区最安全的居住地之一。"}],
    },
    "rid": {
        "senses": [{"pos": "verb", "zh": "摆脱；使去掉", "ex": "We opened the windows to rid the room of smoke.", "ex_zh": "我们打开窗户让房间散去烟味。"}],
        "phrases": [{"p": "get rid of", "zh": "摆脱；处理掉", "ex": "It took the family a week to get rid of the old boxes.", "ex_zh": "这家人花了一周处理掉旧箱子。"}],
        "usage": [{"c": "rid ... of ...", "zh": "使……摆脱……", "tip": "rid 常与 of 连用；过去式和过去分词都是 rid。", "ex": "The new filter helps rid the water of harmful metals.", "ex_zh": "新过滤器有助于去除水中的有害金属。"}],
    },
    "chimney": {
        "senses": [{"pos": "noun", "zh": "烟囱", "ex": "Smoke rose slowly from the kitchen chimney.", "ex_zh": "烟从厨房烟囱里缓缓升起。"}],
        "phrases": [{"p": "chimney smoke", "zh": "烟囱冒出的烟", "ex": "Chimney smoke hung over the village on winter mornings.", "ex_zh": "冬天的早晨，烟囱冒出的烟笼罩着村庄。"}],
        "usage": [{"c": "chimney / fireplace", "zh": "烟囱 / 壁炉", "tip": "chimney 是排烟的烟囱；fireplace 是室内的壁炉。", "ex": "They sat by the fireplace while the chimney kept the smoke outside.", "ex_zh": "他们坐在壁炉旁，烟囱把烟排到屋外。"}],
    },
    "purse": {
        "senses": [{"pos": "noun", "zh": "钱包；手提包", "ex": "She kept the bus ticket in a small purse.", "ex_zh": "她把公交票放在一个小钱包里。"}],
        "phrases": [{"p": "a coin purse", "zh": "零钱包", "ex": "The shop sold leather coin purses in three colors.", "ex_zh": "这家店出售三种颜色的皮革零钱包。"}],
        "usage": [{"c": "purse / wallet", "zh": "女式钱包 / 折叠钱包", "tip": "purse 多指女式小钱包或手提包；wallet 多指折叠式钱包。", "ex": "He put his ID card back into his wallet.", "ex_zh": "他把身份证放回钱包。"}],
    },
    "railroad": {
        "senses": [{"pos": "noun", "zh": "铁路；铁路公司", "ex": "The railroad runs along the river for ten miles.", "ex_zh": "这条铁路沿着河边延伸十英里。"}],
        "phrases": [{"p": "railroad station", "zh": "火车站", "ex": "The old railroad station is now a small library.", "ex_zh": "老火车站现在成了一个小图书馆。"}],
        "usage": [{"c": "railroad / railway", "zh": "美式铁路 / 英式铁路", "tip": "美式英语常用 railroad，英式英语常用 railway。", "ex": "The railway line was closed for repairs last month.", "ex_zh": "这条铁路线因维修于上个月关闭。"}],
    },
    "stir": {
        "senses": [
            {"pos": "verb", "zh": "搅拌；搅动", "ex": "Stir the soup slowly so it does not stick to the pot.", "ex_zh": "慢慢搅拌汤，以免它粘锅。"},
            {"pos": "verb", "zh": "激起；触动", "ex": "The speech stirred the audience to think about their own habits.", "ex_zh": "这场演讲激起听众反思自己的习惯。"},
        ],
        "phrases": [{"p": "stir up", "zh": "激起；挑起", "ex": "The newspaper story stirred up a lively discussion among parents.", "ex_zh": "这篇新闻报道在家长中激起了热烈讨论。"}],
        "usage": [{"c": "stir / stir up", "zh": "搅拌 / 激起", "tip": "stir 后直接接液体；表示“激起情绪或讨论”常用 stir up。", "ex": "The teacher stirred the paint before the class began.", "ex_zh": "上课前老师把颜料搅了搅。"}],
    },
    "verse": {
        "senses": [{"pos": "noun", "zh": "诗句；诗节；韵文", "ex": "The poem has four verses, each with a clear rhythm.", "ex_zh": "这首诗有四节，每节节奏清晰。"}],
        "phrases": [{"p": "a line of verse", "zh": "一行诗", "ex": "She wrote a line of verse on the back of her notebook.", "ex_zh": "她在笔记本背面写下了一行诗。"}],
        "usage": [{"c": "verse / poem", "zh": "诗节；韵文 / 一首诗", "tip": "verse 可指诗节或韵文；poem 指一首完整的诗。", "ex": "The students read the poem aloud in class.", "ex_zh": "学生们在课堂上朗读这首诗。"}],
    },
    "victim": {
        "senses": [{"pos": "noun", "zh": "受害者；牺牲品", "ex": "The flood left many families as victims of sudden loss.", "ex_zh": "洪水使许多家庭成为突发损失的受害者。"}],
        "phrases": [{"p": "fall victim to", "zh": "成为……的受害者", "ex": "Small shops can fall victim to rising rents.", "ex_zh": "小店可能因租金上涨而成为受害者。"}],
        "usage": [{"c": "victim / victimize", "zh": "受害者 / 使受害", "tip": "victim 是名词；victimize 是动词，意为“使成为受害者”。", "ex": "The report warns that cheap tricks can victimize older people.", "ex_zh": "报告警告说，廉价骗术可能使老年人受害。"}],
    },
    "troop": {
        "senses": [{"pos": "noun", "zh": "部队；一群；v. 成群而行", "ex": "A troop of visitors followed the guide into the hall.", "ex_zh": "一群参观者跟着导游走进大厅。"}],
        "phrases": [{"p": "a troop of", "zh": "一群；一队", "ex": "A troop of students marched onto the playground.", "ex_zh": "一队学生列队走进操场。"}],
        "usage": [{"c": "troop / troupe", "zh": "部队；一群 / 剧团", "tip": "troop 多指部队或一群；troupe 专指剧团、演出队。", "ex": "The theater troupe performed a new play in the town hall.", "ex_zh": "剧团在市政厅演出了新剧。"}],
    },
    "grammar": {
        "senses": [{"pos": "noun", "zh": "语法", "ex": "Good grammar helps readers follow your ideas more easily.", "ex_zh": "良好的语法帮助读者更容易理解你的想法。"}],
        "phrases": [{"p": "grammar rules", "zh": "语法规则", "ex": "The app explains grammar rules with short original examples.", "ex_zh": "这个应用用简短的原创例句讲解语法规则。"}],
        "usage": [{"c": "grammar / grammatical", "zh": "语法 / 语法上的", "tip": "grammar 是名词；grammatical 是形容词，意为“语法上的”。", "ex": "The teacher marked the sentence grammatical but too long.", "ex_zh": "老师标记这个句子语法正确但太长。"}],
    },
    "pillow": {
        "senses": [{"pos": "noun", "zh": "枕头", "ex": "She put a soft pillow behind her back while reading.", "ex_zh": "她阅读时在背后放了一个软枕头。"}],
        "phrases": [{"p": "pillow case", "zh": "枕套", "ex": "I changed the pillow case before the guests arrived.", "ex_zh": "客人到来前我换了枕套。"}],
        "usage": [{"c": "pillow / cushion", "zh": "枕头 / 靠垫", "tip": "pillow 多指床上枕头；cushion 指沙发或椅子上的靠垫。", "ex": "The cat slept on a yellow cushion near the window.", "ex_zh": "猫睡在窗边的黄色靠垫上。"}],
    },
    # ------------------------------------------------------------------
    # cet4 (12)
    # ------------------------------------------------------------------
    "boot": {
        "senses": [
            {"pos": "noun", "zh": "靴子", "ex": "He wiped the mud off his boots before entering the house.", "ex_zh": "进屋前他擦掉靴子上的泥。"},
            {"pos": "verb", "zh": "启动（计算机）", "ex": "Press the button to boot the computer again.", "ex_zh": "按这个按钮重新启动电脑。"},
        ],
        "phrases": [{"p": "a pair of boots", "zh": "一双靴子", "ex": "She bought a pair of boots for the rainy season.", "ex_zh": "她为雨季买了一双靴子。"}],
        "usage": [{"c": "boot / shoe", "zh": "靴子 / 鞋", "tip": "boot 通常覆盖脚踝以上；shoe 泛指鞋，不强调鞋帮高度。", "ex": "These walking shoes are light enough for long trips.", "ex_zh": "这双步行鞋很轻，适合长途旅行。"}],
    },
    "crawl": {
        "senses": [{"pos": "verb", "zh": "爬行；缓慢行进", "ex": "The baby began to crawl toward the toy box.", "ex_zh": "婴儿开始朝玩具箱爬去。"}],
        "phrases": [{"p": "crawl along", "zh": "沿着……缓慢移动", "ex": "Traffic began to crawl along the narrow road after the accident.", "ex_zh": "事故后，车辆开始沿窄路缓慢移动。"}],
        "usage": [{"c": "crawl / climb", "zh": "爬行 / 攀爬", "tip": "crawl 指贴近地面爬；climb 指着力向上攀爬。", "ex": "The children climbed the hill to watch the sunrise.", "ex_zh": "孩子们爬上山看日出。"}],
    },
    "crystal": {
        "senses": [
            {"pos": "noun", "zh": "水晶；结晶", "ex": "The museum displayed a clear crystal shaped like a drop of water.", "ex_zh": "博物馆展出一块水滴形透明水晶。"},
            {"pos": "adjective", "zh": "水晶般的；清澈的", "ex": "The lake water was crystal clear in the morning sun.", "ex_zh": "晨光下湖水清澈如水晶。"},
        ],
        "phrases": [{"p": "crystal clear", "zh": "清澈透明；一清二楚", "ex": "The speaker made the rules crystal clear to everyone.", "ex_zh": "演讲者把规则向每个人解释得一清二楚。"}],
        "usage": [{"c": "crystal / crystalline", "zh": "水晶 / 结晶的", "tip": "crystal 是名词，也可作定语；crystalline 是形容词，意为“结晶的”。", "ex": "The salt formed a crystalline layer at the bottom of the dish.", "ex_zh": "盐在盘底形成了一层结晶。"}],
    },
    "hostile": {
        "senses": [{"pos": "adjective", "zh": "敌对的；不友好的", "ex": "The hostile crowd refused to listen to the visitors.", "ex_zh": "不友好的群众拒绝听来访者说话。"}],
        "phrases": [{"p": "hostile attitude", "zh": "敌对态度", "ex": "A hostile attitude makes teamwork almost impossible.", "ex_zh": "敌对态度让团队合作几乎不可能。"}],
        "usage": [{"c": "hostile / hostility", "zh": "敌对的 / 敌意", "tip": "hostile 是形容词；hostility 是名词，表示敌意。", "ex": "The two sides finally agreed to talk after years of hostility.", "ex_zh": "多年敌对之后，双方终于同意会谈。"}],
    },
    "inferior": {
        "senses": [
            {"pos": "adjective", "zh": "较差的；下级的", "ex": "The cheap copy was clearly inferior to the original.", "ex_zh": "廉价仿品明显不如原版。"},
            {"pos": "noun", "zh": "下属；下级", "ex": "The manager treated each team member as a partner, not an inferior.", "ex_zh": "经理把每位团队成员当伙伴，而不是下属。"},
        ],
        "phrases": [{"p": "be inferior to", "zh": "比……差", "ex": "This old phone is inferior to the new model in battery life.", "ex_zh": "这部旧手机在续航上不如新款。"}],
        "usage": [{"c": "inferior / superior", "zh": "较差的 / 更好的", "tip": "inferior 后接 to，不接 than；反义词是 superior。", "ex": "The new design is superior to the old one in both safety and comfort.", "ex_zh": "新设计在安全和舒适上都优于旧款。"}],
    },
    "jar": {
        "senses": [{"pos": "noun", "zh": "罐子；广口瓶", "ex": "She kept the honey in a glass jar on the shelf.", "ex_zh": "她把蜂蜜放在架子上的玻璃罐里。"}],
        "phrases": [{"p": "a glass jar", "zh": "玻璃罐", "ex": "The children filled a glass jar with colorful buttons.", "ex_zh": "孩子们把彩色纽扣装进玻璃罐。"}],
        "usage": [{"c": "jar / bottle", "zh": "广口罐 / 瓶子", "tip": "jar 通常口大、无细颈；bottle 通常有细颈和瓶盖。", "ex": "Please bring an empty bottle for the water experiment.", "ex_zh": "请带一个空瓶子来做水实验。"}],
    },
    "liquid": {
        "senses": [{"pos": "noun", "zh": "液体；adj. 液体的", "ex": "Pour the liquid into the bowl slowly.", "ex_zh": "把液体慢慢倒入碗中。"}],
        "phrases": [{"p": "liquid soap", "zh": "洗手液；液体皂", "ex": "The school installed liquid soap dispensers in every washroom.", "ex_zh": "学校在每个洗手间装了洗手液器。"}],
        "usage": [{"c": "liquid / fluid", "zh": "液体 / 流体", "tip": "liquid 常指常温下可流动的液体；fluid 更广，可指气体或液体。", "ex": "Water is a liquid at room temperature.", "ex_zh": "水在室温下是液体。"}],
    },
    "package": {
        "senses": [
            {"pos": "noun", "zh": "包裹", "ex": "A small package arrived at the office this morning.", "ex_zh": "今天早上办公室收到一个小包裹。"},
            {"pos": "noun", "zh": "套装；套餐", "ex": "The course package includes cards, audio scripts and practice sheets.", "ex_zh": "这套课程包包含词卡、音频脚本和练习纸。"},
        ],
        "phrases": [{"p": "a package of", "zh": "一包；一套", "ex": "She bought a package of paper for the printer.", "ex_zh": "她为打印机买了一包纸。"}],
        "usage": [{"c": "package / packaging", "zh": "包裹 / 包装材料", "tip": "package 指包裹或套装；packaging 指包装材料或包装方式。", "ex": "The company reduced its packaging to cut waste.", "ex_zh": "公司减少包装材料以减少浪费。"}],
    },
    "prompt": {
        "senses": [
            {"pos": "verb", "zh": "促使；提示", "ex": "The question prompted students to share their own stories.", "ex_zh": "这个问题促使学生分享自己的故事。"},
            {"pos": "adjective", "zh": "迅速的；及时的", "ex": "She gave a prompt reply to the email.", "ex_zh": "她迅速回复了邮件。"},
        ],
        "phrases": [{"p": "prompt someone to do", "zh": "促使某人做……", "ex": "The rainy weather prompted us to change our picnic plan.", "ex_zh": "雨天促使我们改变野餐计划。"}],
        "usage": [{"c": "prompt / promptly", "zh": "促使 / 迅速地", "tip": "prompt 可作动词或形容词；promptly 是副词，意为“迅速地”。", "ex": "The nurse promptly checked the child's temperature.", "ex_zh": "护士迅速检查了孩子的体温。"}],
    },
    "statue": {
        "senses": [{"pos": "noun", "zh": "雕像", "ex": "A bronze statue of a scientist stands in the square.", "ex_zh": "广场上矗立着一座科学家铜像。"}],
        "phrases": [{"p": "a stone statue", "zh": "石雕像", "ex": "Tourists stopped to take photos of the stone statue.", "ex_zh": "游客停下来给石雕像拍照。"}],
        "usage": [{"c": "statue / sculpture", "zh": "雕像 / 雕塑", "tip": "statue 多指人物或动物雕像；sculpture 泛指雕塑作品或雕塑艺术。", "ex": "The gallery showed a sculpture made of recycled metal.", "ex_zh": "画廊展出一件用回收金属做的雕塑。"}],
    },
    "alley": {
        "senses": [{"pos": "noun", "zh": "小巷；胡同", "ex": "The alley behind the hotel is quiet at night.", "ex_zh": "酒店后面的小巷夜里很安静。"}],
        "phrases": [{"p": "a narrow alley", "zh": "窄巷", "ex": "Two cafés share a narrow alley in the old town.", "ex_zh": "老城区两家咖啡馆共用一条窄巷。"}],
        "usage": [{"c": "alley / street", "zh": "小巷 / 街道", "tip": "alley 指建筑之间较窄的通道；street 通常较宽，可通行车辆。", "ex": "The street in front of the school is closed in the morning.", "ex_zh": "学校前面的街道早上封闭。"}],
    },
    "elegant": {
        "senses": [
            {"pos": "adjective", "zh": "优雅的；高雅的", "ex": "She wore an elegant blue dress to the concert.", "ex_zh": "她穿了一条优雅的蓝裙子去听音乐会。"},
            {"pos": "adjective", "zh": "简洁巧妙的", "ex": "The engineer found an elegant solution to the complex problem.", "ex_zh": "工程师为复杂问题找到了一个简洁巧妙的解法。"},
        ],
        "phrases": [{"p": "an elegant design", "zh": "优雅的设计", "ex": "The library is known for its elegant design and quiet reading rooms.", "ex_zh": "这家图书馆以优雅的设计和安静的阅览室闻名。"}],
        "usage": [{"c": "elegant / graceful", "zh": "优雅的 / 动作优美的", "tip": "elegant 可形容人、服装、设计或解法；graceful 多形容动作、姿态优美。", "ex": "The dancer made a graceful turn across the stage.", "ex_zh": "舞者优雅地转身穿过舞台。"}],
    },
    # ------------------------------------------------------------------
    # cet6 (12)
    # ------------------------------------------------------------------
    "beetle": {
        "senses": [{"pos": "noun", "zh": "甲虫", "ex": "A black beetle climbed slowly up the garden wall.", "ex_zh": "一只黑色甲虫慢慢爬上花园的墙。"}],
        "phrases": [{"p": "a beetle shell", "zh": "甲虫外壳", "ex": "The child compared a beetle shell with a tiny shield.", "ex_zh": "孩子把甲虫外壳比作一面小盾牌。"}],
        "usage": [{"c": "beetle / bug", "zh": "甲虫 / 虫子", "tip": "beetle 特指甲虫；bug 泛指小昆虫，口语中也可指程序漏洞。", "ex": "The gardener found a tiny bug on the leaf.", "ex_zh": "园丁在叶子上发现了一只小虫。"}],
    },
    "click": {
        "senses": [{"pos": "verb", "zh": "点击；发出咔嗒声；n. 点击", "ex": "Click the button to save your progress.", "ex_zh": "点击按钮保存进度。"}],
        "phrases": [{"p": "click on", "zh": "点击", "ex": "You can click on any word to hear its pronunciation.", "ex_zh": "你可以点击任意单词听发音。"}],
        "usage": [{"c": "click / clock", "zh": "点击 / 时钟", "tip": "click 是点击或咔嗒声；clock 是时钟，拼写不要混淆。", "ex": "The clock on the wall struck eight.", "ex_zh": "墙上的钟敲了八下。"}],
    },
    "commence": {
        "senses": [{"pos": "verb", "zh": "开始；着手", "ex": "The ceremony will commence at nine o'clock.", "ex_zh": "仪式将在九点开始。"}],
        "phrases": [{"p": "commence work", "zh": "开始工作", "ex": "The team will commence work on the new bridge next month.", "ex_zh": "团队下个月开始新桥施工。"}],
        "usage": [{"c": "commence / start", "zh": "开始（正式）/ 开始（通用）", "tip": "commence 更正式，多用于公告、仪式；日常口语多用 start。", "ex": "The meeting will start after lunch.", "ex_zh": "会议将在午饭后开始。"}],
    },
    "excess": {
        "senses": [{"pos": "noun", "zh": "过量；超额；adj. 过量的", "ex": "Excess salt in food can raise blood pressure.", "ex_zh": "食物中过量的盐会使血压升高。"}],
        "phrases": [{"p": "in excess of", "zh": "超过", "ex": "The repair cost was in excess of the original estimate.", "ex_zh": "维修费用超出了最初估算。"}],
        "usage": [{"c": "excess / excessive", "zh": "过量 / 过度的", "tip": "excess 是名词或定语；excessive 是形容词，意为“过度的”。", "ex": "The report criticized excessive use of plastic packaging.", "ex_zh": "报告批评过度使用塑料包装。"}],
    },
    "exposure": {
        "senses": [
            {"pos": "noun", "zh": "暴露；接触", "ex": "Long exposure to strong sunlight can hurt your skin.", "ex_zh": "长时间暴露在强阳光下会伤害皮肤。"},
            {"pos": "noun", "zh": "曝光；公开露面", "ex": "The young writer gained exposure after her story appeared online.", "ex_zh": "年轻作家的故事在网上出现后获得了曝光。"},
        ],
        "phrases": [{"p": "exposure to", "zh": "接触；暴露于", "ex": "Children need careful protection from exposure to harmful content.", "ex_zh": "儿童需要小心保护，避免接触有害内容。"}],
        "usage": [{"c": "exposure / expose", "zh": "暴露 / 使暴露", "tip": "exposure 是名词；expose 是动词，常与 to 连用。", "ex": "The storm exposed the weak parts of the old roof.", "ex_zh": "暴风雨暴露了旧屋顶的薄弱处。"}],
    },
    "identity": {
        "senses": [{"pos": "noun", "zh": "身份；特征", "ex": "The library card proves the student's identity.", "ex_zh": "图书馆证证明学生身份。"}],
        "phrases": [{"p": "identity card", "zh": "身份证", "ex": "Please bring your identity card to the test center.", "ex_zh": "请带身份证到考试中心。"}],
        "usage": [{"c": "identity / identification", "zh": "身份 / 身份证明", "tip": "identity 指身份本身；identification 指证明身份的文件或过程。", "ex": "The guard asked for identification at the gate.", "ex_zh": "保安在门口要求出示身份证明。"}],
    },
    "luggage": {
        "senses": [{"pos": "noun", "zh": "行李", "ex": "Our luggage arrived safely after the long flight.", "ex_zh": "长途飞行后我们的行李安全到达。"}],
        "phrases": [{"p": "a piece of luggage", "zh": "一件行李", "ex": "Each passenger may carry one piece of luggage onto the train.", "ex_zh": "每位乘客可带一件行李上火车。"}],
        "usage": [{"c": "luggage / bag", "zh": "行李（不可数）/ 包", "tip": "luggage 是不可数名词，不能说 a luggage；可用 a piece of luggage。", "ex": "She packed her bags the night before the trip.", "ex_zh": "旅行前一晚她收拾好了包。"}],
    },
    "pigeon": {
        "senses": [{"pos": "noun", "zh": "鸽子", "ex": "A gray pigeon landed on the windowsill.", "ex_zh": "一只灰鸽子落在窗台上。"}],
        "phrases": [{"p": "homing pigeon", "zh": "信鸽", "ex": "Homing pigeons can find their way home over long distances.", "ex_zh": "信鸽能长距离找到回家的路。"}],
        "usage": [{"c": "pigeon / dove", "zh": "鸽子 / 白鸽", "tip": "pigeon 常指城市里的普通鸽子；dove 多指白鸽或象征和平的鸽子。", "ex": "A white dove flew over the lake.", "ex_zh": "一只白鸽飞过湖面。"}],
    },
    "smash": {
        "senses": [{"pos": "verb", "zh": "打碎；猛撞；n. 猛击", "ex": "The falling branch smashed a flower pot on the balcony.", "ex_zh": "掉落的树枝砸碎了阳台上的花盆。"}],
        "phrases": [{"p": "smash into", "zh": "猛撞", "ex": "The truck nearly smashed into the fence at the corner.", "ex_zh": "卡车在拐角几乎撞上栅栏。"}],
        "usage": [{"c": "smash / break", "zh": "粉碎 / 打破", "tip": "smash 强调猛烈打碎；break 更通用，可指任何打破。", "ex": "Be careful not to break the glass.", "ex_zh": "小心别打破玻璃。"}],
    },
    "vivid": {
        "senses": [{"pos": "adjective", "zh": "生动的；鲜明的", "ex": "She gave a vivid description of the mountain village.", "ex_zh": "她生动地描述了那个山村。"}],
        "phrases": [{"p": "vivid memory", "zh": "鲜明的记忆", "ex": "He still has a vivid memory of his first school trip.", "ex_zh": "他对第一次学校旅行仍有鲜明记忆。"}],
        "usage": [{"c": "vivid / vividness", "zh": "生动的 / 生动性", "tip": "vivid 是形容词；vividness 是名词，意为“生动性”。", "ex": "The vividness of the painting surprised the visitors.", "ex_zh": "这幅画的鲜明生动让参观者惊讶。"}],
    },
    "maximum": {
        "senses": [{"pos": "noun", "zh": "最大值；adj. 最大的", "ex": "The maximum score on this test is 100.", "ex_zh": "这次测试最高分是100分。"}],
        "phrases": [{"p": "at the maximum", "zh": "在最大程度", "ex": "The elevator can carry eight people at the maximum.", "ex_zh": "电梯最多可载八人。"}],
        "usage": [{"c": "maximum / minimum", "zh": "最大 / 最小", "tip": "maximum 表示最大；minimum 表示最小，两者常成对出现。", "ex": "Please keep the noise to a minimum after ten o'clock.", "ex_zh": "十点后请把噪音降到最低。"}],
    },
    "packet": {
        "senses": [{"pos": "noun", "zh": "小包；数据包", "ex": "She opened a packet of biscuits during the break.", "ex_zh": "课间她打开了一小包饼干。"}],
        "phrases": [{"p": "a packet of", "zh": "一包", "ex": "The teacher handed each group a packet of cards.", "ex_zh": "老师给每组一包卡片。"}],
        "usage": [{"c": "packet / package", "zh": "小包装 / 包裹", "tip": "packet 通常指扁平的小包装；package 指较大的包裹或套装。", "ex": "The package was too big to fit in the mailbox.", "ex_zh": "包裹太大，放不进邮箱。"}],
    },
}
