"""v1.73 原创义项与短语增强 D 组（G5-G6 高阶学习与表达实词）。

所有英文例句与中文译文均为本项目原创、AI 辅助撰写；
provenance 标注 synthetic=true / human_review=false，不冒充真人审校。
"""

SENSE_RAW = [
    ("literature", "literature.v173.1", "noun", "文学；文学作品", "She studies modern literature and writes short stories in her spare time.", "G5", "她研究现代文学，业余时间写短篇小说。"),
    ("imagination", "imagination.v173.1", "noun", "想象力", "Drawing pictures helps children develop their imagination.", "G6", "画画有助于孩子发展想象力。"),
    ("impossible", "impossible.v173.1", "adj", "不可能的；办不到的", "It is impossible to finish the whole book in one afternoon.", "G6", "一个下午读完这本书是不可能的。"),
    ("expression", "expression.v173.1", "noun", "表达；表述", "A letter is a useful form of expression for shy students.", "G6", "对害羞的学生来说，写信是一种有用的表达方式。"),
    ("expression", "expression.v173.2", "noun", "表情；神情", "A puzzled expression appeared on the boy's face.", "G6", "男孩脸上露出了困惑的表情。"),
    ("satisfaction", "satisfaction.v173.1", "noun", "满足；满意", "She looked at her finished model with great satisfaction.", "G6", "她非常满意地看着自己完成的模型。"),
]

PHRASE_RAW = [
    ("modern literature", "现代文学", "The professor gave a talk on modern literature and the city.", "G6", "教授作了一场关于现代文学与城市的讲座。", "literature"),
    ("children's literature", "儿童文学", "The festival celebrates children's literature from around the world.", "G5", "这个节日推广来自世界各地的儿童文学。", "literature"),
    ("use your imagination", "发挥想象力", "Use your imagination and tell me what the cloud looks like.", "G5", "发挥你的想象力，告诉我那朵云像什么。", "imagination"),
    ("a rich imagination", "丰富的想象力", "The young writer has a rich imagination and invents lively characters.", "G6", "这位年轻作家想象力丰富，塑造出鲜活的人物。", "imagination"),
    ("nothing is impossible", "没有什么不可能", "The coach told us that nothing is impossible with steady practice.", "G6", "教练告诉我们，只要坚持练习，没有什么不可能。", "impossible"),
    ("seem impossible", "看似不可能", "The task may seem impossible until we try.", "G5", "这项任务在尝试之前可能看似不可能。", "impossible"),
    ("facial expression", "面部表情", "His facial expression showed that he was puzzled.", "G5", "他的面部表情表明他很困惑。", "expression"),
    ("a polite expression", "礼貌的表达", "She used a polite expression to disagree.", "G6", "她用礼貌的表达方式表示了不同意见。", "expression"),
    ("job satisfaction", "工作满意度", "The nurse said her greatest reward was job satisfaction.", "G6", "这位护士说，她最大的回报是工作带来的满足感。", "satisfaction"),
    ("with satisfaction", "满意地", "The teacher nodded with satisfaction at the tidy classroom.", "G6", "老师满意地对整洁的教室点了点头。", "satisfaction"),
]