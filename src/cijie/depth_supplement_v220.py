# -*- coding: utf-8 -*-
"""v2.2 高学段首批人工原创深度样批（synthetic=true / human_review=false）。

覆盖 senior / cet-4 / cet-6 各 8 个零深度高频词，每个词补：
1 条义项（含原创例句与译文）、1 条短语搭配、1 条用法提示。
不改动 5,600 核心词量，不冒充真人审校；后续批次仍需按队列继续原创补齐。
"""

DEPTH_SUPPLEMENT_V220 = {
    # senior
    "earnestly": {
        "senses": [{"pos": "adv", "zh": "认真地；诚挚地", "ex": "She earnestly explained why the plan mattered to the village.", "ex_zh": "她诚恳地解释了这项计划为什么对村子很重要。"}],
        "phrases": [{"p": "ask earnestly", "zh": "恳切地询问", "ex": "The students asked earnestly for a chance to present their idea.", "ex_zh": "学生们恳切地请求给他们一次展示想法的机会。"}],
        "usage": [{"c": "speak earnestly", "zh": "恳切地说", "tip": "earnestly 是副词，修饰动词；不要写成 speak earnest。", "ex": "He spoke earnestly about the need for clean water.", "ex_zh": "他恳切地谈到对干净用水的需要。"}],
    },
    "violent": {
        "senses": [{"pos": "adj", "zh": "猛烈的；强烈的", "ex": "A violent storm delayed the evening ferry.", "ex_zh": "一场猛烈的风暴使晚间渡轮延误了。"}],
        "phrases": [{"p": "violent wind", "zh": "狂风", "ex": "The violent wind bent the young trees.", "ex_zh": "狂风把小树压弯了。"}],
        "usage": [{"c": "a violent change in temperature", "zh": "气温骤变", "tip": "violent 不只表示暴力，也可修饰风暴、变化等，语域偏正式。", "ex": "The region saw a violent change in temperature.", "ex_zh": "该地区经历了气温骤变。"}],
    },
    "tax": {
        "senses": [{"pos": "noun", "zh": "税；税款", "ex": "A small tax on plastic bags helped the town reduce waste.", "ex_zh": "对塑料袋征收小额税帮助小镇减少了垃圾。"}],
        "phrases": [{"p": "income tax", "zh": "所得税", "ex": "The new clerk learned how income tax is calculated.", "ex_zh": "新职员学习了所得税如何计算。"}],
        "usage": [{"c": "impose a tax on", "zh": "对……征税", "tip": "表示“对……征税”用 impose a tax on，不用 impose a tax to。", "ex": "The city imposed a tax on empty offices.", "ex_zh": "该市对空置办公室征税。"}],
    },
    "poet": {
        "senses": [{"pos": "noun", "zh": "诗人", "ex": "The poet read a short poem about the river.", "ex_zh": "这位诗人朗读了一首关于河流的短诗。"}],
        "phrases": [{"p": "a famous poet", "zh": "著名诗人", "ex": "A famous poet visited the school library.", "ex_zh": "一位著名诗人参观了学校图书馆。"}],
        "usage": [{"c": "poet vs poem", "zh": "诗人 vs 诗", "tip": "poet 是人（诗人），poem 是作品（诗）；不要混用。", "ex": "The poet wrote a poem for the school anniversary.", "ex_zh": "那位诗人为校庆写了一首诗。"}],
    },
    "online": {
        "senses": [{"pos": "adj", "zh": "在线的；网上的", "ex": "The museum offers an online tour for classes that cannot visit.", "ex_zh": "博物馆为无法到访的班级提供在线参观。"}],
        "phrases": [{"p": "online course", "zh": "在线课程", "ex": "She completed an online course in basic design.", "ex_zh": "她完成了基础设计的在线课程。"}],
        "usage": [{"c": "go online", "zh": "上网", "tip": "online 作形容词放在名词前；作状语可用 go online，不加 to。", "ex": "Thousands of readers go online to check the library catalogue.", "ex_zh": "成千上万的读者上网查看图书馆目录。"}],
    },
    "ladder": {
        "senses": [{"pos": "noun", "zh": "梯子", "ex": "He held the ladder while his sister painted the wall.", "ex_zh": "姐姐刷墙时，他扶着梯子。"}],
        "phrases": [{"p": "climb the ladder", "zh": "爬梯子", "ex": "The workers climbed the ladder to fix the roof light.", "ex_zh": "工人们爬上梯子修理屋顶的灯。"}],
        "usage": [{"c": "career ladder", "zh": "职业晋升阶梯", "tip": "career ladder 比喻职业晋升阶梯，属常见搭配。", "ex": "Part-time jobs can be the first step on a career ladder.", "ex_zh": "兼职工作可以成为职业晋升阶梯的第一步。"}],
    },
    "cliff": {
        "senses": [{"pos": "noun", "zh": "悬崖；峭壁", "ex": "A lighthouse stands on the cliff above the harbor.", "ex_zh": "一座灯塔矗立在港口上方的悬崖上。"}],
        "phrases": [{"p": "cliff edge", "zh": "悬崖边缘", "ex": "The path stops near the cliff edge, so visitors must stay back.", "ex_zh": "小路在悬崖边缘附近中断，因此游客必须退后。"}],
        "usage": [{"c": "cliff / hill / mountain", "zh": "悬崖 / 山丘 / 高山", "tip": "cliff 是陡峭的崖壁，hill 是山丘，mountain 是高山。", "ex": "The cliff is too steep for a family walk.", "ex_zh": "这处悬崖太陡，不适合全家散步。"}],
    },
    "capture": {
        "senses": [
            {"pos": "verb", "zh": "拍摄；捕捉", "ex": "The photographer waited an hour to capture the sunrise over the lake.", "ex_zh": "摄影师等了一个小时，拍下湖上的日出。"},
            {"pos": "noun", "zh": "捕获；俘获", "ex": "The capture of the escaped parrot surprised the neighborhood.", "ex_zh": "捉回那只逃跑的鹦鹉让邻居们很惊讶。"},
        ],
        "phrases": [{"p": "capture attention", "zh": "吸引注意力", "ex": "Her opening story captured the attention of the whole class.", "ex_zh": "她开场的故事吸引了全班同学的注意力。"}],
        "usage": [{"c": "capture a moment", "zh": "记录一个瞬间", "tip": "capture 可指用相机记录；日常“拍照”更常说 take a photo。", "ex": "He used his phone to capture the moment the train arrived.", "ex_zh": "他用手机记录下火车进站的瞬间。"}],
    },
    # cet4
    "gravity": {
        "senses": [
            {"pos": "noun", "zh": "重力；地心引力", "ex": "Gravity pulls rainwater down the mountain slopes.", "ex_zh": "重力把雨水拉下山坡。"},
            {"pos": "noun", "zh": "严重性", "ex": "The gravity of the situation required a careful response.", "ex_zh": "事态的严重性需要谨慎应对。"},
        ],
        "phrases": [{"p": "the force of gravity", "zh": "重力", "ex": "The force of gravity keeps the moon in orbit.", "ex_zh": "重力使月球保持在轨道上。"}],
        "usage": [{"c": "gravity / grave", "zh": "重力 / 严重的", "tip": "gravity 是名词“重力、严重性”；grave 是形容词“严重的”或名词“坟墓”。", "ex": "The report treats the problem with due gravity.", "ex_zh": "报告对这个问题给予了应有的重视。"}],
    },
    "worker": {
        "senses": [{"pos": "noun", "zh": "工人；工作者", "ex": "A road worker guided the children across the repair zone.", "ex_zh": "一名道路工人引导孩子们穿过维修区域。"}],
        "phrases": [{"p": "office worker", "zh": "办公室职员", "ex": "Many office workers eat lunch in the park.", "ex_zh": "许多办公室职员在公园吃午饭。"}],
        "usage": [{"c": "worker / employer", "zh": "劳动者 / 雇主", "tip": "worker 是劳动者，employer 是雇主；不要混用。", "ex": "The worker asked the employer for a clear schedule.", "ex_zh": "工人请雇主给出明确的时间表。"}],
    },
    "computer": {
        "senses": [{"pos": "noun", "zh": "计算机；电脑", "ex": "The school computer was old but still fast enough for coding club.", "ex_zh": "学校的电脑虽然旧，但运行编程社团活动仍然够快。"}],
        "phrases": [{"p": "computer screen", "zh": "电脑屏幕", "ex": "She cleaned the computer screen before the class.", "ex_zh": "上课前她擦干净了电脑屏幕。"}],
        "usage": [{"c": "on the computer", "zh": "在电脑上", "tip": "用电脑做某事用 on the computer，不用 in the computer。", "ex": "He wrote his report on the computer.", "ex_zh": "他在电脑上写了报告。"}],
    },
    "employer": {
        "senses": [{"pos": "noun", "zh": "雇主；用人单位", "ex": "The employer offered a fair wage and a safe workshop.", "ex_zh": "雇主提供了公平的工资和安全的车间。"}],
        "phrases": [{"p": "employer and employee", "zh": "雇主与雇员", "ex": "A clear contract protects both the employer and the employee.", "ex_zh": "清晰的合同保护雇主和雇员双方。"}],
        "usage": [{"c": "employer / employee", "zh": "雇主 / 雇员", "tip": "employer 是雇人的人或单位，employee 是被雇用的员工。", "ex": "The company is one of the town's largest employers.", "ex_zh": "这家公司是镇上最大的雇主之一。"}],
    },
    "hopeful": {
        "senses": [{"pos": "adj", "zh": "抱有希望的；令人有希望的", "ex": "We are hopeful that the library will reopen next month.", "ex_zh": "我们对图书馆下个月重新开放抱有希望。"}],
        "phrases": [{"p": "be hopeful about", "zh": "对……抱有希望", "ex": "The farmers feel hopeful about the harvest.", "ex_zh": "农民们对收成抱有希望。"}],
        "usage": [{"c": "hopeful / hopeless", "zh": "有希望的 / 没有希望的", "tip": "be hopeful about/of 表示对……抱有希望；hopeless 语气更强。", "ex": "The students were hopeful of winning a place in the final.", "ex_zh": "学生们希望能在决赛中获得一席之地。"}],
    },
    "amendment": {
        "senses": [{"pos": "noun", "zh": "修正；修正案", "ex": "The club voted on an amendment to its meeting rules.", "ex_zh": "俱乐部就其会议规则的修正案进行了表决。"}],
        "phrases": [{"p": "propose an amendment", "zh": "提出修正案", "ex": "A member proposed an amendment to the budget plan.", "ex_zh": "一名成员对预算计划提出了一项修正案。"}],
        "usage": [{"c": "amendment to", "zh": "对……的修正", "tip": "表示“对……的修正”用 amendment to，不用 amendment of。", "ex": "The committee approved an amendment to the library policy.", "ex_zh": "委员会批准了对图书馆政策的修正。"}],
    },
    "tray": {
        "senses": [{"pos": "noun", "zh": "托盘；盘子", "ex": "The cook set a warm tray of bread on the counter.", "ex_zh": "厨师把一盘热面包放在柜台上。"}],
        "phrases": [{"p": "a tray of", "zh": "一盘/一托盘……", "ex": "She carried a tray of glasses into the dining hall.", "ex_zh": "她端着一托盘玻璃杯走进餐厅。"}],
        "usage": [{"c": "tray / plate", "zh": "托盘 / 餐盘", "tip": "tray 是端送物品的托盘，plate 是吃饭用的盘子。", "ex": "He put the cups on the tray before serving.", "ex_zh": "上饮料前他把杯子放在托盘上。"}],
    },
    "specific": {
        "senses": [{"pos": "adj", "zh": "具体的；特定的", "ex": "The teacher asked for a specific example from the text.", "ex_zh": "老师要求从文中举一个具体的例子。"}],
        "phrases": [{"p": "specific to", "zh": "特定于……的", "ex": "These rules are specific to the science lab.", "ex_zh": "这些规则只适用于科学实验室。"}],
        "usage": [{"c": "specific / special", "zh": "具体的 / 特别的", "tip": "specific 强调具体明确；special 强调特别、特殊。", "ex": "Please give a specific reason for your choice.", "ex_zh": "请为你的选择给出具体理由。"}],
    },
    # cet6
    "humorous": {
        "senses": [{"pos": "adj", "zh": "幽默的；诙谐的", "ex": "The speaker's humorous remarks put the audience at ease.", "ex_zh": "演讲者幽默的话语让听众放松下来。"}],
        "phrases": [{"p": "a humorous tone", "zh": "幽默的语气", "ex": "The article uses a humorous tone to discuss exam stress.", "ex_zh": "这篇文章用幽默的语气讨论考试压力。"}],
        "usage": [{"c": "humorous / humor", "zh": "幽默的 / 幽默", "tip": "humorous 是形容词，humor 是名词；美式拼写 humor/humorous，英式 humour/humourous。", "ex": "Her humorous story made the long journey feel short.", "ex_zh": "她幽默的故事让漫长的旅程显得很短。"}],
    },
    "purity": {
        "senses": [{"pos": "noun", "zh": "纯度；纯洁", "ex": "The laboratory tests the purity of drinking water.", "ex_zh": "实验室检测饮用水的纯度。"}],
        "phrases": [{"p": "high purity", "zh": "高纯度", "ex": "The factory needs metals of high purity for the new chip.", "ex_zh": "工厂需要高纯度金属来制造新芯片。"}],
        "usage": [{"c": "purity / pure", "zh": "纯度 / 纯的", "tip": "purity 是名词，pure 是形容词；表示纯度用 purity，不用 pureness。", "ex": "The report measures the purity of the oil.", "ex_zh": "报告测量了这种油的纯度。"}],
    },
    "operator": {
        "senses": [{"pos": "noun", "zh": "操作员；接线员", "ex": "The crane operator stopped work when the wind grew strong.", "ex_zh": "风变大时，起重机操作员停止了作业。"}],
        "phrases": [{"p": "machine operator", "zh": "机器操作员", "ex": "A trained machine operator checks the settings every morning.", "ex_zh": "受过培训的机器操作员每天早上检查设置。"}],
        "usage": [{"c": "operator / company", "zh": "操作人员 / 运营商", "tip": "operator 可指操作人员，也可指运营公司；阅读时注意上下文。", "ex": "The phone operator transferred my call to the right office.", "ex_zh": "电话接线员把我的来电转到了正确的办公室。"}],
    },
    "simultaneously": {
        "senses": [{"pos": "adv", "zh": "同时地", "ex": "Two research teams announced similar results simultaneously.", "ex_zh": "两个研究团队同时公布了相似的结果。"}],
        "phrases": [{"p": "simultaneously with", "zh": "与……同时", "ex": "The alarm sounded simultaneously with the power cut.", "ex_zh": "警报与停电同时发生。"}],
        "usage": [{"c": "simultaneous / simultaneously", "zh": "同时的 / 同时地", "tip": "simultaneous 是形容词；修饰动词用 simultaneously，不要写成 simultaneous。", "ex": "The two systems can run simultaneously without extra power.", "ex_zh": "这两个系统可以同时运行而不增加耗电。"}],
    },
    "expressive": {
        "senses": [{"pos": "adj", "zh": "富于表情的；表现力强的", "ex": "The actor's expressive face carried the emotion of the scene.", "ex_zh": "演员富有表情的脸传达了这场戏的情感。"}],
        "phrases": [{"p": "expressive language", "zh": "富有表现力的语言", "ex": "Poetry often uses expressive language to suggest feelings.", "ex_zh": "诗歌常用富有表现力的语言来暗示情感。"}],
        "usage": [{"c": "expressive / expression", "zh": "有表现力的 / 表达", "tip": "expressive 是形容词，expression 是名词；形容语言用 expressive language。", "ex": "Her expressive writing made the short essay memorable.", "ex_zh": "她富有表现力的文字让这篇短文令人难忘。"}],
    },
    "confidently": {
        "senses": [{"pos": "adv", "zh": "自信地；有把握地", "ex": "The new student walked confidently to the front of the class.", "ex_zh": "新同学自信地走到教室前面。"}],
        "phrases": [{"p": "speak confidently", "zh": "自信地说", "ex": "Practice helps you speak confidently in an interview.", "ex_zh": "练习能帮助你在面试中自信地表达。"}],
        "usage": [{"c": "confident / confidently", "zh": "自信的 / 自信地", "tip": "confident 是形容词，confidently 是副词；修饰动词用 confidently。", "ex": "He answered the question confidently after checking his notes.", "ex_zh": "核对笔记后，他自信地回答了问题。"}],
    },
    "intensity": {
        "senses": [{"pos": "noun", "zh": "强度；强烈", "ex": "The intensity of the storm surprised the fishing village.", "ex_zh": "风暴的强度让渔村感到意外。"}],
        "phrases": [{"p": "the intensity of", "zh": "……的强度", "ex": "The intensity of the competition pushed the team to train harder.", "ex_zh": "竞争的激烈程度促使球队更加刻苦训练。"}],
        "usage": [{"c": "intensity / intense", "zh": "强度 / 强烈的", "tip": "intensity 是名词，intense 是形容词；“强烈的情感”用 intense emotion。", "ex": "The debate increased in intensity as the evening went on.", "ex_zh": "随着夜晚推进，辩论的激烈程度不断增加。"}],
    },
    "economic": {
        "senses": [{"pos": "adj", "zh": "经济的；经济上的", "ex": "The port brought steady economic growth to the region.", "ex_zh": "港口给该地区带来了稳定的经济增长。"}],
        "phrases": [{"p": "economic growth", "zh": "经济增长", "ex": "Small farms and tourism both support economic growth.", "ex_zh": "小农场和旅游业都支持经济增长。"}],
        "usage": [{"c": "economic / economical", "zh": "经济的 / 节约的", "tip": "economic 是“经济的、经济方面的”；economical 是“节约的、划算的”。", "ex": "The family chose an economical car rather than a large one.", "ex_zh": "这家人选了一辆省油的车，而不是大车。"}],
    },
}
