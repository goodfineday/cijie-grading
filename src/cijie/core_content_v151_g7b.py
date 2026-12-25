"""v1.51 原创核心内容：G7 高频缺口补齐（B 组 56 词）。

中文释义与英文例句均为本项目独立撰写，不复制任何词典、教材或题库例句。
每个例句均包含词头本身，长度控制在 4–16 词，避免复用旧条目句式。
"""

from __future__ import annotations

from typing import Dict, List

_RAW = [
    ("predominate", "占主导；占优势", "Small family shops still predominate in this old quarter."),
    ("confectioner", "糖果商", "The confectioner shaped sugar into tiny birds."),
    ("asceticism", "禁欲主义；苦行", "The monk's asceticism impressed the visiting students."),
    ("ambiguity", "歧义；模糊", "The contract's ambiguity led to a long dispute."),
    ("marketable", "有销路的；可销售的", "The students learned to turn a craft into a marketable product."),
    ("incidence", "发生率；发病率", "The clinic tracks the incidence of seasonal flu."),
    ("autocracy", "独裁统治；专制制度", "The history book traces the rise and fall of autocracy."),
    ("bombastic", "夸夸其谈的", "The mayor's bombastic speech was long on promises and short on details."),
    ("projector", "投影仪", "The teacher turned on the projector for the slides."),
    ("outstrip", "超过；胜过", "Demand for fresh bread can outstrip supply on holidays."),
    ("colonnade", "列柱；柱廊", "A long colonnade shaded the museum courtyard."),
    ("somnolent", "困倦的；催眠的", "The somnolent afternoon made the lecture hard to follow."),
    ("essayist", "随笔作家", "The essayist wrote warmly about small-town bookshops."),
    ("pellucid", "清澈的；明晰的", "The pellucid lake showed every stone below."),
    ("characterise", "描述；是……的特征", "Sharp winds characterise the early winter here."),
    ("archaeology", "考古学", "She chose archaeology after visiting the old excavation."),
    ("condemnatory", "谴责的", "The report was strongly condemnatory of the unsafe practices."),
    ("exhalation", "呼气；散发", "A slow exhalation helped the runner relax."),
    ("indecisive", "优柔寡断的；不明确的", "The indecisive meeting ended without choosing a site."),
    ("resonance", "共鸣；共振", "The glass produced a clear resonance when tapped."),
    ("insulator", "绝缘体；隔热物", "Rubber is a common insulator used around wires."),
    ("disparage", "贬低；轻视", "It is unfair to disparage work you have not tried."),
    ("antecedent", "先行的；前事", "The pronoun must clearly refer to its antecedent."),
    ("rectangle", "长方形", "The garden bed forms a neat rectangle."),
    ("anathema", "令人厌恶的人或事", "For the tidy librarian, lost books were anathema."),
    ("screed", "冗长的文章；长篇大论", "The blog post grew into an angry screed."),
    ("charioteer", "战车驭者", "The painting shows a charioteer driving two horses."),
    ("inscribe", "刻写；题写", "They will inscribe the date on the stone plaque."),
    ("nightshade", "茄属植物；龙葵", "The garden's nightshade berries were left untouched by the children."),
    ("emission", "排放；散发", "The new stove cuts emission of smoke inside the home."),
    ("symbolically", "象征地", "The mayor symbolically planted the first tree of the new park."),
    ("reincarnation", "转世；再生", "The story presents a village legend about reincarnation."),
    ("idiosyncrasy", "个人特质；怪癖", "One idiosyncrasy of his writing is the love of long lists."),
    ("rationalism", "理性主义", "The course explains how rationalism shaped modern science."),
    ("determinate", "确定的；决定性的", "The judge sought a determinate answer from the witness."),
    ("speciality", "专长；特产", "Fresh crab is a speciality of this coastal town."),
    ("legality", "合法性", "The council checked the legality of the building permit."),
    ("chimerical", "空想的；不切实际的", "The chimerical plan depended on impossible weather."),
    ("adversely", "不利地；有害地", "Late frost can adversely affect young fruit trees."),
    ("hairdresser", "理发师", "The hairdresser cut the boy's hair neatly."),
    ("anecdotal", "轶事的；传闻的", "Anecdotal evidence is weaker than a careful survey."),
    ("smokeless", "无烟的", "A smokeless stove keeps the small kitchen bright."),
    ("bicycling", "骑自行车", "Bicycling to school is common in this flat town."),
    ("lithograph", "石版画", "The exhibition includes a rare lithograph of the harbor."),
    ("centurion", "百夫长", "A stone inscription names a Roman centurion."),
    ("affidavit", "宣誓书；书面陈述", "She signed an affidavit describing what she saw."),
    ("memorize", "记住；背诵", "Students need not memorize every date in the chapter."),
    ("transmutation", "转变；嬗变", "The old legend tells of a transmutation of stone into gold."),
    ("professionalism", "专业精神", "The young doctor showed quiet professionalism under pressure."),
    ("disinfection", "消毒", "Regular disinfection keeps the shared kitchen safe."),
    ("assertiveness", "自信；坚定", "A short course in assertiveness helped him speak up."),
    ("clairvoyance", "千里眼；洞察力", "The novel's plot relies on a mysterious clairvoyance."),
    ("confiscation", "没收；充公", "The law allows confiscation of banned fishing nets."),
    ("foreshadowing", "伏笔；预示", "The storm in chapter one is clever foreshadowing."),
    ("dissection", "解剖；剖析", "The biology students watched a virtual dissection of a frog."),
    ("unhygienic", "不卫生的", "Leaving food uncovered is unhygienic in summer."),
]

CORE_V151_G7B_ENTRIES: List[Dict[str, str]] = [
    {"word": w, "meaning_zh": m, "example_original": ex, "grade_band": "G7"}
    for w, m, ex in _RAW
]