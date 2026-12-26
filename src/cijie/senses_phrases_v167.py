"""v1.67 原创多义义项与动词/学术短语扩展。

- 40 条新增义项：聚焦高频多义词尚未覆盖的词性或义项（名词/动词/形容词转换）；
- 40 条新增短语：聚焦中国学生写作与阅读常遇到的动词介词搭配及逻辑短语。

全部英文例句与中文译文均为本项目原创、AI 辅助撰写并经规则校验；
provenance 标注 synthetic=true / human_review=false，不冒充真人审校。
"""
from __future__ import annotations

from typing import Any, Dict, List

_SENSE_RAW = [
    ("practice", "practice.v167.1", "noun", "练习；实践", "Daily practice helped the girl improve her handwriting.", "G4", "每天练习帮助女孩提高了书法。"),
    ("range", "range.v167.1", "verb", "（在一定范围内）变化；排列", "Prices range from five to twenty yuan at the school market.", "G5", "学校集市上的价格从五元到二十元不等。"),
    ("scale", "scale.v167.1", "noun", "规模；比例；刻度", "The school planted trees on a scale that surprised the whole town.", "G6", "学校植树的规模让全镇都很惊讶。"),
    ("sign", "sign.v167.1", "verb", "签名；示意", "Please sign your name at the bottom of the form.", "G4", "请在表格底部签上你的名字。"),
    ("spare", "spare.v167.1", "verb", "抽出；饶恕", "Can you spare ten minutes to help me check the poster?", "G5", "你能抽出十分钟帮我检查海报吗？"),
    ("waste", "waste.v167.1", "noun", "浪费；废物", "Leaving the taps running is a waste of clean water.", "G4", "让水龙头一直流着是浪费清水。"),
    ("force", "force.v167.1", "verb", "迫使；强迫", "The heavy rain forced the team to change its plan.", "G4", "大雨迫使球队改变了计划。"),
    ("balance", "balance.v167.1", "verb", "使平衡；权衡", "She learned to balance study, sport and rest during the term.", "G5", "她学会了在学期中平衡学习、运动和休息。"),
    ("benefit", "benefit.v167.1", "verb", "使受益；得益于", "Both the school and the village benefit from the new library.", "G5", "学校和村庄都从新图书馆中受益。"),
    ("border", "border.v167.1", "verb", "与……接壤；给……镶边", "The small town borders a wide river to the north.", "G5", "这个小镇北面与一条宽阔的河流相邻。"),
    ("brush", "brush.v167.1", "verb", "刷；拂去", "He brushed the dust off his coat before entering the hall.", "G3", "进礼堂前，他刷掉了外套上的灰尘。"),
    ("camp", "camp.v167.1", "verb", "露营；扎营", "The students camped by the lake and watched the stars.", "G3", "学生们在湖边露营并看星星。"),
    ("challenge", "challenge.v167.1", "verb", "向……挑战；质疑", "The young speaker challenged the old idea with clear numbers.", "G4", "这位年轻发言人用清晰的数字质疑了旧观点。"),
    ("character", "character.v167.1", "noun", "性格；角色；文字", "The main character in the story is a brave young sailor.", "G4", "故事的主角是一位勇敢的年轻水手。"),
    ("comfort", "comfort.v167.1", "verb", "安慰；抚慰", "A kind word can comfort a friend after a difficult day.", "G4", "一句友善的话能在艰难的一天后安慰朋友。"),
    ("complete", "complete.v167.1", "adj", "完整的；完全的", "The museum keeps a complete collection of local stones.", "G4", "博物馆收藏着一套完整的本地石头标本。"),
    ("concern", "concern.v167.1", "verb", "涉及；使担忧", "The rising noise from the street concerns the people nearby.", "G5", "街上越来越大的噪音让附近的人担忧。"),
    ("copy", "copy.v167.1", "noun", "副本；复印件", "The teacher kept a copy of the letter for the school file.", "G4", "老师把信件复印件留在学校档案里。"),
    ("cross", "cross.v167.1", "adj", "生气的；恼怒的", "The boy looked cross when his model boat sank.", "G5", "模型船沉下去时，男孩看起来很生气。"),
    ("cure", "cure.v167.1", "noun", "疗法；解药", "Scientists are still looking for a cure for the disease.", "G5", "科学家们仍在寻找这种疾病的疗法。"),
    ("damage", "damage.v167.1", "noun", "损害；损失", "The storm caused damage to several roofs in the village.", "G4", "暴风雨给村里的几处屋顶造成了损坏。"),
    ("date", "date.v167.1", "verb", "注明日期；与……约会", "Remember to date your poster before you hand it in.", "G4", "交海报前记得注明日期。"),
    ("debate", "debate.v167.1", "verb", "辩论；仔细考虑", "The class debated whether the town needed a new park.", "G5", "全班就是否需要新公园展开了辩论。"),
    ("defeat", "defeat.v167.1", "verb", "击败；战胜", "Our team defeated the visitors in the final round.", "G4", "我们队在最后一轮击败了客队。"),
    ("deliver", "deliver.v167.1", "verb", "递送；发表", "The postman delivered a small parcel to our door.", "G5", "邮递员把一个小包裹送到我们家门口。"),
    ("deserve", "deserve.v167.1", "verb", "值得；应得", "After weeks of practice, the actors deserve warm applause.", "G5", "经过数周练习，演员们值得热烈的掌声。"),
    ("desire", "desire.v167.1", "noun", "渴望；愿望", "Her desire to protect the old trees moved the whole class.", "G5", "她保护老树的愿望打动了全班。"),
    ("destroy", "destroy.v167.1", "verb", "摧毁；毁坏", "The fire destroyed the empty shed behind the farm.", "G4", "大火烧毁了农场后面的空棚屋。"),
    ("double", "double.v167.1", "verb", "使加倍；双打", "The library doubled its opening hours during the holiday.", "G4", "假期期间图书馆把开放时间增加了一倍。"),
    ("draft", "draft.v167.1", "verb", "起草；拟订", "The students drafted a short plan for the garden project.", "G5", "学生们为菜园项目起草了一份简短计划。"),
    ("duty", "duty.v167.1", "noun", "责任；关税", "It is the duty of every citizen to keep the river clean.", "G4", "保持河流清洁是每个公民的责任。"),
    ("encourage", "encourage.v167.1", "verb", "鼓励；促进", "The teacher encouraged us to ask more questions in class.", "G4", "老师鼓励我们在课堂上多提问。"),
    ("establish", "establish.v167.1", "verb", "建立；确立", "The villagers established a small reading room beside the station.", "G5", "村民们在车站旁建立了一个小阅览室。"),
    ("estimate", "estimate.v167.1", "verb", "估计；估价", "Workers estimated that the bridge would take two years to build.", "G5", "工人们估计这座桥需要两年建成。"),
    ("expand", "expand.v167.1", "verb", "扩大；膨胀", "The school plans to expand its science lab next year.", "G5", "学校计划明年扩建科学实验室。"),
    ("fight", "fight.v167.1", "noun", "战斗；争吵", "The two brothers had a short fight over the last cake.", "G3", "两兄弟为最后一块蛋糕吵了一架。"),
    ("function", "function.v167.1", "noun", "功能；函数", "The main function of the new machine is to sort paper.", "G5", "新机器的主要功能是分拣纸张。"),
    ("generation", "generation.v167.1", "noun", "一代人；产生", "This story has been passed down from one generation to the next.", "G5", "这个故事一代代传了下来。"),
    ("glance", "glance.v167.1", "verb", "瞥一眼", "She glanced at the clock and hurried to the classroom.", "G5", "她瞥了一眼钟，匆匆赶往教室。"),
    ("greet", "greet.v167.1", "verb", "问候；迎接", "The students greeted the visiting teacher with a warm song.", "G3", "学生们用一首温暖的歌迎接来访的老师。"),
]

_PHRASE_RAW = [
    ("accuse of", "指控；指责", "The shopkeeper accused the boy of breaking the window by mistake.", "G5", "店主误以为男孩打破了窗户而指责他。"),
    ("apologize for", "为……道歉", "You should apologize for arriving late without calling first.", "G4", "你应该为没有先打电话就迟到而道歉。"),
    ("assure of", "向……保证", "The coach assured the players of his full support before the final.", "G6", "决赛前教练向队员保证全力支持。"),
    ("beware of", "当心；谨防", "Beware of wet steps when you enter the old building.", "G5", "进入旧楼时要当心湿滑的台阶。"),
    ("blame for", "因……责备", "Do not blame the young player for one missed pass.", "G4", "不要因为一次传球失误就责备这位年轻球员。"),
    ("condemn for", "因……谴责", "The town condemned the factory for pouring waste into the river.", "G7", "镇上谴责工厂向河里排放废物。"),
    ("convict of", "判定……有罪", "The court convicted the man of stealing ancient coins.", "G7", "法院判定该男子盗窃古钱币罪名成立。"),
    ("cure of", "治愈……的疾病", "The doctor cured the farmer of a fever with careful treatment.", "G5", "医生通过细心治疗治好了农民的发烧。"),
    ("distinguish from", "把……与……区分开", "Young readers should learn to distinguish fact from opinion.", "G6", "年轻读者应学会区分事实与观点。"),
    ("excuse for", "为……找借口", "He made a poor excuse for forgetting the team meeting.", "G4", "他为忘记队会找了一个蹩脚的借口。"),
    ("exempt from", "免除；豁免", "Students with a medical note are exempt from the long run.", "G7", "有医疗证明的学生可免于长跑。"),
    ("forgive for", "原谅……的过错", "She forgave her brother for losing her favourite book.", "G4", "她原谅了弟弟弄丢她最喜欢的书。"),
    ("hesitate about", "对……犹豫", "Do not hesitate about asking the librarian for help.", "G5", "向图书管理员求助时不要犹豫。"),
    ("inquire about", "询问；打听", "A visitor inquired about the opening time of the science hall.", "G5", "一位访客询问科学馆的开放时间。"),
    ("insure against", "为……投保", "The school insured the instruments against damage during the trip.", "G7", "学校为乐器在旅途中的损坏投保。"),
    ("occupy with", "使忙于；占据", "The students occupied themselves with preparing the exhibition.", "G6", "学生们忙于准备展览。"),
    ("praise for", "因……赞扬", "The neighbours praised the children for cleaning the riverside.", "G4", "邻居们因孩子们清理河岸而赞扬他们。"),
    ("punish for", "因……惩罚", "The referee punished the team for breaking the game rules.", "G5", "裁判因球队违反比赛规则而处罚他们。"),
    ("rescue from", "从……救出", "Two fishermen rescued a small boat from the stormy sea.", "G5", "两名渔民从暴风雨中的海里救回一条小船。"),
    ("restrain from", "阻止；抑制", "She could hardly restrain herself from laughing during the play.", "G7", "演出时她几乎忍不住笑出来。"),
    ("suspect of", "怀疑……犯有", "The guard suspected the stranger of hiding a stolen bag.", "G6", "警卫怀疑陌生人藏着一个偷来的包。"),
    ("thank for", "因……感谢", "Let us thank the volunteers for their help on sports day.", "G3", "让我们感谢志愿者在运动日的帮助。"),
    ("warn of", "警告；提醒", "Dark clouds warned the farmers of the coming storm.", "G5", "乌云提醒农民暴风雨要来了。"),
    ("allude to", "暗指；提及", "The speaker alluded to an old story without naming it.", "G7", "演讲者暗指一个古老故事，但没有点名。"),
    ("dispense with", "省去；无需", "We can dispense with paper cups by bringing our own bottles.", "G7", "我们可以自带水杯，省去纸杯。"),
    ("grapple with", "努力应对；设法解决", "The small team grappled with a difficult question for hours.", "G7", "这个小组花了数小时努力解决一个难题。"),
    ("hinge on", "取决于", "The success of the trip hinges on careful preparation.", "G7", "这次旅行的成功取决于周密的准备。"),
    ("impose on", "把……强加于", "We should not impose our own habits on other people.", "G6", "我们不应把自己的习惯强加给别人。"),
    ("indulge in", "沉迷于；尽情享受", "On rainy days she likes to indulge in a long novel.", "G7", "下雨天她喜欢沉浸在一本长篇小说里。"),
    ("infer from", "从……推断", "We can infer from the map that the village lies near a river.", "G6", "我们可以从地图推断出村庄靠近河流。"),
    ("inhibit from", "抑制；阻止", "Fear of failure should not inhibit us from trying new ideas.", "G7", "对失败的恐惧不应阻止我们尝试新想法。"),
    ("partake in", "参加；参与", "Every class may partake in the school garden competition.", "G7", "每个班级都可以参加学校菜园比赛。"),
    ("preside over", "主持；掌管", "The head teacher presided over the opening ceremony.", "G7", "校长主持了开幕式。"),
    ("revolve around", "围绕……转动；以……为中心", "The new story revolves around a girl and her old bicycle.", "G6", "这个新故事围绕一个女孩和她的旧自行车展开。"),
    ("speculate on", "推测；思考", "Scientists continue to speculate on how the bridge was built.", "G7", "科学家们继续推测这座桥是如何建成的。"),
    ("strive for", "努力争取", "The young athletes strive for steady progress rather than quick fame.", "G6", "年轻运动员努力争取稳步进步，而不是快速成名。"),
    ("subscribe to", "订阅；赞同", "Our class subscribes to a science magazine for the reading corner.", "G6", "我们班为阅读角订阅了一本科学杂志。"),
    ("in light of", "鉴于；考虑到", "In light of the heavy rain, the sports day was moved to Friday.", "G7", "鉴于大雨，运动会被改到星期五。"),
    ("on the threshold of", "即将；在……开端", "The town stands on the threshold of a greener future.", "G7", "这个小镇正站在更绿色未来的门槛上。"),
    ("in keeping with", "与……一致", "Her calm answer was in keeping with her character.", "G7", "她冷静的回答与她的性格一致。"),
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
        "origin": "cijie_original_ai_assisted_v1.67",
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
        "origin": "cijie_original_ai_assisted_v1.67",
        "synthetic": True,
        "human_review": False,
    }


SENSE_V167_ENTRIES: List[Dict[str, Any]] = [_sense(r) for r in _SENSE_RAW]
PHRASE_V167_ENTRIES: List[Dict[str, Any]] = [_phrase(r) for r in _PHRASE_RAW]