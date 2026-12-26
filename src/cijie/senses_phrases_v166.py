"""v1.66 高学段学术义项与逻辑短语扩展（全部原创，AI 辅助，synthetic=true）。

新增 40 条学术多义义项与 40 条阅读写作常用搭配/逻辑短语，聚焦 G5–G7
说明文与议论文中的学术动词、形容词和连接结构；不复制任何词典或教材。
"""

from __future__ import annotations

from typing import Any, Dict, List

_SENSE_RAW = [
    ("adapt", "adapt.1", "verb", "适应", "Students adapt quickly to the new lunch schedule.", "G6", "学生们很快适应了新的午餐时间安排。"),
    ("adapt", "adapt.2", "verb", "改编", "The writer adapted the old folk tale for young readers.", "G7", "这位作家把古老的民间故事改编给了年轻读者。"),
    ("advocate", "advocate.1", "verb", "提倡；主张", "Many doctors advocate walking to school for exercise.", "G6", "许多医生提倡步行上学来锻炼身体。"),
    ("advocate", "advocate.2", "noun", "倡导者；拥护者", "She became an advocate for cleaner village water.", "G7", "她成为清洁村庄水源的倡导者。"),
    ("allocate", "allocate.1", "verb", "分配；拨给", "The teacher allocated ten minutes for each group to present.", "G7", "老师给每组分配了十分钟来展示。"),
    ("ambiguous", "ambiguous.1", "adj", "含糊的；有歧义的", "The last sentence of the letter is ambiguous.", "G7", "这封信的最后一句含义含糊。"),
    ("arbitrary", "arbitrary.1", "adj", "任意的；武断的", "The order of the teams was arbitrary, not based on skill.", "G6", "队伍的出场顺序是任意定的，并非按水平排列。"),
    ("assess", "assess.1", "verb", "评估；评定", "Teachers assess our progress through projects as well as tests.", "G7", "老师既通过考试也通过项目来评估我们的进步。"),
    ("assess", "assess.2", "verb", "估算；估价", "Workers assessed the old bridge before the repair.", "G7", "工人们在维修前对旧桥做了评估。"),
    ("attribute", "attribute.1", "verb", "把……归因于", "Scientists attribute the lake's change to warmer winters.", "G6", "科学家把湖泊的变化归因于更温暖的冬天。"),
    ("attribute", "attribute.2", "noun", "属性；特质", "Patience is an important attribute of a good guide.", "G7", "耐心是一名优秀向导的重要特质。"),
    ("coherent", "coherent.1", "adj", "连贯的；有条理的", "A coherent report links each idea to the next.", "G6", "一份连贯的报告会把每个观点与下一个衔接起来。"),
    ("coincide", "coincide.1", "verb", "同时发生；相符", "The school fair will coincide with the town's book festival.", "G6", "学校游园会将与镇上的图书节同时举行。"),
    ("commodity", "commodity.1", "noun", "商品；有用的东西", "Clean water is a precious commodity in the dry region.", "G7", "在干旱地区，干净的水是珍贵的资源。"),
    ("compensate", "compensate.1", "verb", "弥补；补偿", "The extra bus service compensates for the delay.", "G7", "增加的公交班次弥补了延误。"),
    ("compile", "compile.1", "verb", "汇编；编纂", "The students compiled a booklet of local stories.", "G6", "学生们汇编了一本当地故事小册子。"),
    ("comprehend", "comprehend.1", "verb", "理解；领会", "Young readers can comprehend the story through the pictures.", "G6", "小读者可以通过图画理解这个故事。"),
    ("concentrate", "concentrate.1", "verb", "集中；专心", "It is hard to concentrate when the room is noisy.", "G7", "房间吵闹时很难集中注意力。"),
    ("consecutive", "consecutive.1", "adj", "连续的；接连的", "The team won three consecutive matches.", "G7", "这支队伍连续赢了三场比赛。"),
    ("considerable", "considerable.1", "adj", "相当大的；相当多的", "The library received a considerable number of new books.", "G6", "图书馆收到了相当多的新书。"),
    ("constitute", "constitute.1", "verb", "构成；组成", "Girls constitute half of the science club.", "G7", "女生占科学俱乐部成员的一半。"),
    ("contradict", "contradict.1", "verb", "反驳；与……矛盾", "The new data contradict the earlier conclusion.", "G7", "新数据与先前的结论相矛盾。"),
    ("controversial", "controversial.1", "adj", "有争议的", "The plan to close the old cinema was controversial.", "G7", "关闭老电影院的计划引发了争议。"),
    ("convert", "convert.1", "verb", "转换；改造", "They converted an old barn into a small library.", "G5", "他们把旧谷仓改造成了一座小图书馆。"),
    ("deteriorate", "deteriorate.1", "verb", "恶化；变坏", "Roads deteriorate quickly when heavy trucks pass daily.", "G7", "重型卡车每天经过时，道路会迅速损坏。"),
    ("deviate", "deviate.1", "verb", "偏离；背离", "The ship deviated from its usual route to avoid the storm.", "G6", "这艘船偏离常规航线以避开风暴。"),
    ("diminish", "diminish.1", "verb", "减弱；减少", "The noise began to diminish after the train left.", "G6", "火车开走后，噪音开始减弱。"),
    ("discriminate", "discriminate.1", "verb", "歧视；区别对待", "No club may discriminate against students by gender or income.", "G7", "任何社团都不得因性别或收入歧视学生。"),
    ("displace", "displace.1", "verb", "使离开家园；取代", "The flood displaced many families along the river.", "G6", "洪水使河沿岸许多家庭离开家园。"),
    ("distort", "distort.1", "verb", "歪曲；扭曲", "Rumors can distort what really happened.", "G6", "谣言会歪曲真实发生的事情。"),
    ("diverse", "diverse.1", "adj", "多样的；不同的", "The school garden grows diverse plants from dry areas.", "G5", "学校花园种植了来自干旱地区的多种植物。"),
    ("dominate", "dominate.1", "verb", "支配；占主导", "One tall tree dominates the small garden.", "G6", "一棵高树在小花园里格外显眼。"),
    ("eliminate", "eliminate.1", "verb", "消除；淘汰", "The village aims to eliminate plastic bags from the market.", "G7", "这个村庄力争从市场上消除塑料袋。"),
    ("emerge", "emerge.1", "verb", "出现；显露", "New shoots emerge from the soil after the rain.", "G5", "雨后新芽从土壤中冒出来。"),
    ("empirical", "empirical.1", "adj", "实证的；以观察为依据的", "The claim needs empirical evidence from careful observations.", "G7", "这一说法需要来自细致观察的实证证据。"),
    ("encompass", "encompass.1", "verb", "包含；涵盖", "The course encompasses reading, writing and speaking.", "G7", "这门课程涵盖阅读、写作和口语。"),
    ("enhance", "enhance.1", "verb", "提升；增强", "A clear title can enhance the cover of a student magazine.", "G6", "清晰的标题可以提升学生杂志封面的效果。"),
    ("evaluate", "evaluate.1", "verb", "评价；评估", "The judges will evaluate each model on design and function.", "G6", "评委将从设计和功能两方面评价每个模型。"),
    ("evident", "evident.1", "adj", "明显的；显然的", "It was evident from the tracks that a fox had visited.", "G3", "从脚印可以明显看出有只狐狸来过。"),
    ("exceed", "exceed.1", "verb", "超过；超出", "The number of visitors exceeded our guess by many.", "G5", "参观人数远远超出了我们的估计。"),
    ("dominate", "dominate.2", "verb", "高耸于；俯视", "The church tower dominates the skyline of the small town.", "G7", "教堂塔楼高耸于小镇的天际线之上。"),
]

_PHRASE_RAW = [
    ("adapt to", "适应", "New students usually adapt to the school routine within a week.", "G6", "新学生通常一周内就能适应学校的作息。"),
    ("advocate for", "倡导；为……呼吁", "The students advocated for a safer crossing near the school.", "G7", "学生们呼吁在学校附近设置更安全的过街通道。"),
    ("allocate something to", "把……分配给", "The club allocated half its budget to books.", "G7", "俱乐部把一半预算拨给了图书。"),
    ("an arbitrary decision", "武断的决定", "Forbidding all games was an arbitrary decision.", "G7", "禁止所有游戏是一个武断的决定。"),
    ("assess the impact of", "评估……的影响", "The study assesses the impact of new street lights.", "G7", "这项研究评估了新路灯的影响。"),
    ("attribute A to B", "把 A 归因于 B", "Historians attribute the town's growth to the new railway.", "G6", "历史学家把小镇的发展归因于新铁路。"),
    ("a coherent argument", "连贯的论证", "A good essay presents a coherent argument from start to finish.", "G7", "一篇好文章从头到尾呈现连贯的论证。"),
    ("coincide with", "与……同时发生", "This year's sports day will coincide with the first day of spring.", "G6", "今年的运动日恰逢春天的第一天。"),
    ("compensate for", "弥补；补偿", "The shorter break cannot compensate for the longer lesson.", "G7", "缩短的课间无法弥补加长的课堂。"),
    ("compile a report", "汇编一份报告", "The committee compiled a report on water use in the town.", "G6", "委员会汇编了一份关于镇上用水情况的报告。"),
    ("comprehend the complexity of", "理解……的复杂性", "Few visitors comprehend the complexity of the ancient clock.", "G7", "很少有参观者能理解这座古钟的复杂之处。"),
    ("concentrate on", "集中精力于", "Please concentrate on the main question in the text.", "G7", "请集中精力思考文中的主要问题。"),
    ("consecutive days", "连续几天", "It rained for five consecutive days.", "G7", "雨连续下了五天。"),
    ("a considerable amount of", "相当大量的", "A considerable amount of old paper was recycled.", "G6", "相当多的旧纸被回收利用。"),
    ("constitute a threat to", "构成对……的威胁", "Plastic waste constitutes a threat to sea birds.", "G7", "塑料垃圾对海鸟构成威胁。"),
    ("contradict the evidence", "与证据矛盾", "His explanation contradicts the evidence found at the scene.", "G7", "他的解释与现场发现的证据相矛盾。"),
    ("a controversial issue", "有争议的问题", "School uniforms remain a controversial issue in town.", "G7", "校服在镇上仍是一个有争议的问题。"),
    ("convert A into B", "把 A 改造成 B", "The town converted the old station into a community hall.", "G5", "镇上把旧车站改造成了社区礼堂。"),
    ("deteriorate rapidly", "迅速恶化", "The old roof deteriorated rapidly after a wet winter.", "G7", "经历一个潮湿的冬天后，旧屋顶迅速损坏。"),
    ("deviate from the plan", "偏离计划", "Bad weather forced us to deviate from the original plan.", "G6", "恶劣天气迫使我们偏离了原计划。"),
    ("diminish over time", "随着时间减弱", "The star's light will diminish over time.", "G6", "这颗恒星的光会随着时间减弱。"),
    ("discriminate against", "歧视", "It is unfair to discriminate against people because of their accent.", "G7", "因为口音而歧视别人是不公平的。"),
    ("be displaced by", "被……取代；因……离开家园", "The oldest bridge was displaced by a wider road.", "G6", "最老的桥被一条更宽的路取代了。"),
    ("distort the truth", "歪曲事实", "A single photo can distort the truth when taken out of context.", "G6", "脱离语境的一张照片就可能歪曲事实。"),
    ("a diverse range of", "各种各样的", "The museum offers a diverse range of activities for children.", "G5", "博物馆为孩子们提供各种各样的活动。"),
    ("dominate the market", "主导市场", "Two companies dominate the market for small electric cars.", "G7", "两家公司主导着小型电动汽车市场。"),
    ("eliminate the need for", "消除对……的需要", "Online forms eliminate the need for paper applications.", "G7", "在线表格消除了纸质申请的需要。"),
    ("emerge from", "从……中出现", "A small rainbow emerged from behind the cloud.", "G5", "一道小彩虹从云后出现。"),
    ("empirical evidence", "实证证据", "The theory is supported by empirical evidence from surveys.", "G7", "这一理论得到了调查实证证据的支持。"),
    ("be encompassed by", "被……涵盖", "All the lessons are encompassed by one clear theme.", "G7", "所有课时都围绕一个清晰的主题展开。"),
    ("enhance the quality of", "提升……的质量", "Good lighting can enhance the quality of a photograph.", "G6", "良好的光线可以提升照片质量。"),
    ("evaluate the effectiveness of", "评估……的有效性", "The school evaluated the effectiveness of its reading program.", "G7", "学校评估了阅读计划的有效性。"),
    ("evident from", "从……中明显看出", "It was evident from the silence that everyone was listening.", "G3", "从寂静中明显看出每个人都在听。"),
    ("exceed expectations", "超出预期", "The small play exceeded all our expectations.", "G5", "这部小剧超出了我们所有人的预期。"),
    ("in the face of", "面对", "She stayed calm in the face of difficulty.", "G6", "面对困难，她保持冷静。"),
    ("in response to", "回应；作为对……的反应", "The school added bike racks in response to students' requests.", "G6", "学校回应学生的请求，增加了自行车架。"),
    ("with respect to", "关于；就……而言", "The two plans are similar with respect to cost.", "G7", "就成本而言，这两个计划很相似。"),
    ("in contrast to", "与……形成对比", "In contrast to last year, the river is much cleaner.", "G6", "与去年相比，这条河干净多了。"),
    ("as a consequence of", "作为……的结果", "Many birds returned as a consequence of the restored wetland.", "G7", "由于湿地得到修复，许多鸟回来了。"),
    ("take into account", "考虑到；顾及", "The judge must take every detail into account.", "G6", "评委必须考虑到每一个细节。"),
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
        "origin": "cijie_original_ai_assisted_v1.66",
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
        "origin": "cijie_original_ai_assisted_v1.66",
        "synthetic": True,
        "human_review": False,
    }


SENSE_V166_ENTRIES: List[Dict[str, Any]] = [_sense(r) for r in _SENSE_RAW]
PHRASE_V166_ENTRIES: List[Dict[str, Any]] = [_phrase(r) for r in _PHRASE_RAW]