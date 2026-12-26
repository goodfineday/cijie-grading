"""v1.64 定点优化：消除跨词条同译重复，提升例句与中文译文的语义区分度。

所有改写句与译文均为本项目独立原创，不含任何教材、词典或第三方例句。
仅覆盖核心层；用法层去重由 scripts/export_usage_v164.py 处理。
"""

from __future__ import annotations

CORE_CONTENT_OVERRIDES_V164 = [
    {"word": "center", "example_original": "The clock in the center of the hall keeps good time.", "example_zh": "大厅正中的那座钟走得很准。", "reason": "与 centre 例句同译；且不与该词义项例句重复，改写场景"},
    {"word": "yell", "example_original": "The boy yelled for help across the river.", "example_zh": "那个男孩隔着河大声呼救。", "reason": "与 shout 例句同译，改写为自然呼救场景"},
    {"word": "pouch", "example_original": "The young kangaroo stays in its mother's pouch.", "example_zh": "小袋鼠待在妈妈的育儿袋里。", "reason": "与 kangaroo 例句同译，改从 pouch 视角成句"},
    {"word": "subject", "example_original": "My favourite subject at school is art.", "example_zh": "我在学校最喜欢的科目是美术。", "reason": "与 math 例句同译，替换科目场景"},
    {"word": "meaning", "example_original": "The meaning of this word is easy to guess.", "example_zh": "这个单词的意思很容易猜。", "reason": "与 mean 例句同译，改写为陈述句"},
    {"word": "fairly", "example_original": "The first test was fairly easy for the class.", "example_zh": "对全班来说，第一次测验相当简单。", "reason": "与 quite 例句同译，区分程度副词场景"},
    {"word": "probably", "example_original": "My brother will probably arrive before dinner.", "example_zh": "我哥哥很可能会在晚饭前到。", "reason": "与 likely 例句同译，改写人物到达场景"},
    {"word": "color", "example_original": "What color is your new schoolbag?", "example_zh": "你的新书包是什么颜色？", "reason": "与 favorite/favourite 例句同译，改问句"},
    {"word": "favourite", "example_original": "Her favourite colour is green.", "example_zh": "她最喜欢的颜色是绿色。", "reason": "与 favorite/color 例句同译，改人物与颜色"},
    {"word": "corps", "example_original": "The medical corps set up a tent beside the village.", "example_zh": "医疗队在村子旁边搭起了一顶帐篷。", "reason": "与 medical 例句同译，改具体动作场景"},
    {"word": "labour", "example_original": "The harvest requires extra labour in autumn.", "example_zh": "秋天收获时需要额外的人工。", "reason": "与 labor 例句同译，改丰收季节场景"},
    {"word": "motion", "example_original": "The gentle motion of the boat made us sleepy.", "example_zh": "小船轻轻晃动，让我们昏昏欲睡。", "reason": "原句不自然且与 movement 同译，改写"},
    {"word": "movement", "example_original": "The slow movement of the clouds surprised everyone.", "example_zh": "云朵缓慢的移动让每个人都感到惊讶。", "reason": "与 motion 例句同译，改云朵场景"},
    {"word": "significant", "example_original": "The new medicine brought a significant improvement.", "example_zh": "新药带来了显著的改善。", "reason": "与 marked 例句同译，改医疗场景"},
    {"word": "pillar", "example_original": "The old pillar was carved with flowers.", "example_zh": "那根古老的石柱上雕着花。", "reason": "与 column 例句同译，改雕刻细节"},
    {"word": "touchdown", "example_original": "The pilot announced a safe touchdown in the rain.", "example_zh": "飞行员宣布在雨中安全着陆。", "reason": "与 landing 例句同译，改飞行员视角"},
    {"word": "critical", "example_original": "The doctor said the patient was in critical condition.", "example_zh": "医生说病人情况危急。", "reason": "与 crucial 例句同译，改危急语义场景"},
    {"word": "anytime", "example_original": "You can visit the museum anytime this week.", "example_zh": "本周你随时可以参观博物馆。", "reason": "与 whenever 例句同译，改参观场景"},
    {"word": "herald", "example_original": "The singing birds herald the arrival of spring.", "example_zh": "鸟儿的歌唱预示着春天的到来。", "reason": "与 bode/threaten 例句同译，改春天场景"},
    {"word": "bode", "example_original": "The clear sky bodes well for the picnic.", "example_zh": "晴朗的天空预示着野餐会很顺利。", "reason": "与 herald/threaten 例句同译，改野餐场景"},
    {"word": "imbibe", "example_original": "The roots imbibe water from the damp soil.", "example_zh": "根从潮湿的土壤中吸取水分。", "reason": "与 absorb 例句同译，改根部视角"},
    {"word": "inmate", "example_original": "The inmate read a book in his cell.", "example_zh": "那名囚犯在牢房里读一本书。", "reason": "与 prisoner 例句同译，改读书细节"},
    {"word": "prisoner", "example_original": "The prisoner wrote a letter to his family.", "example_zh": "那名囚犯给家人写了一封信。", "reason": "与 inmate 例句同译，改写主题"},
    {"word": "frustration", "example_original": "The repeated delays caused great frustration among the passengers.", "example_zh": "一再延误在乘客中引起了极大的懊恼。", "reason": "与 dismay 例句同译，改乘客场景"},
    {"word": "supposedly", "example_original": "Supposedly, the castle was built by a king.", "example_zh": "据说这座城堡是一位国王建造的。", "reason": "与 allegedly 例句同译，改城堡场景"},
    {"word": "nevertheless", "example_original": "It was raining heavily; nevertheless, the match went on.", "example_zh": "雨下得很大；然而，比赛还是继续进行。", "reason": "与 nonetheless 例句同译，改比赛场景"},
    {"word": "imminence", "example_original": "The dark clouds showed the imminence of a storm.", "example_zh": "乌云显示暴风雨即将来临。", "reason": "与 impending 例句同译，改名词主语结构"},
    {"word": "bipedal", "example_original": "Kangaroos are bipedal animals that hop on two legs.", "example_zh": "袋鼠是用两条腿跳跃的两足动物。", "reason": "与 biped 例句同译，改袋鼠场景"},
    {"word": "fertilize", "example_original": "Farmers fertilize the apple trees with compost in spring.", "example_zh": "春天，农民用堆肥给苹果树施肥。", "reason": "与 pollinate 例句同译，改施肥语义场景"},
    {"word": "playground", "example_original": "The new playground has two swings and a slide.", "example_zh": "新操场有两个秋千和一个滑梯。", "reason": "与 run 短句同译，改写设施场景"},
    {"word": "salt", "example_original": "Too much salt is bad for your health.", "example_zh": "盐吃太多对健康有害。", "reason": "与 bit 短句同译，改写健康场景"},
    {"word": "semester", "example_original": "She plans to study abroad next semester.", "example_zh": "她计划下学期出国学习。", "reason": "与 september 短句同译，改写留学场景"},
    {"word": "toss", "example_original": "Toss the keys to me, please.", "example_zh": "请把钥匙扔给我。", "reason": "与 throw 短句同译，改动物品"},
    {"word": "dwell", "example_original": "Wild rabbits dwell in this quiet valley.", "example_zh": "野兔住在这片安静的山谷里。", "reason": "与 many 短句同译，改主语与地点"},
    {"word": "tough", "example_original": "The final question was tough for everyone.", "example_zh": "最后一道题对大家来说都很难。", "reason": "与 difficult 短句同译，改评价对象"},
    {"word": "fierce", "example_original": "A fierce wind blew all night.", "example_zh": "狂风刮了一整夜。", "reason": "与 violent 短句同译，改时长细节"},
    {"word": "absolute", "example_original": "The old house stood in absolute silence.", "example_zh": "那栋老房子静得一点声音也没有。", "reason": "与 silent 短句同译，改场景主语"},
]
