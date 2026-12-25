"""v1.50 原创核心内容：G7 高频缺口补齐（C 组 50 词）。

中文释义与英文例句均为本项目独立撰写，不复制任何词典、教材或题库例句。
每个例句均包含词头本身，长度控制在 4–16 词，避免复用旧条目句式。
"""

from __future__ import annotations

from typing import Dict, List

_RAW = [
    ("relativity", "相对性；相对论", "Einstein's theory of relativity changed our view of time."),
    ("consolatory", "安慰的；慰藉的", "She offered a consolatory smile after the team lost."),
    ("complaisant", "顺从的；讨好的", "The complaisant assistant agreed with every manager's suggestion."),
    ("symbolize", "象征；代表", "White doves symbolize peace in many stories."),
    ("divergent", "分歧的；发散的", "The two studies reached divergent conclusions about the same data."),
    ("galvanic", "电流的；激励的", "A galvanic reaction appeared when the two metals touched the liquid."),
    ("pronouncement", "公告；声明", "The committee's final pronouncement clarified the new rules."),
    ("dereliction", "玩忽职守；遗弃", "The report blamed the accident on dereliction of safety checks."),
    ("complementary", "互补的；补充的", "The two colors are complementary and look bright side by side."),
    ("appendicitis", "阑尾炎", "The doctor suspected appendicitis and sent the boy to the hospital."),
    ("modulation", "调制；调节；变调", "The musician made subtle modulation from one key to another."),
    ("emancipate", "解放；使摆脱", "Education can emancipate people from the limits of ignorance."),
    ("corrosive", "腐蚀性的；有害的", "Corrosive chemicals must be stored in strong glass bottles."),
    ("underrate", "低估；轻视", "Never underrate the value of a good night's sleep."),
    ("harpsichord", "拨弦古钢琴", "A harpsichord gave the old dance a bright, plucked sound."),
    ("rearrange", "重新排列；重新安排", "We had to rearrange the chairs for the visiting choir."),
    ("compatriot", "同胞；同国人", "The runner's compatriot cheered from the front row."),
    ("redundant", "多余的；累赘的", "The second sentence is redundant because it repeats the first."),
    ("sporadic", "零星的；偶发的", "Sporadic rain fell through the afternoon but never grew heavy."),
    ("dachshund", "腊肠犬", "A cheerful dachshund trotted beside the baker's bicycle."),
    ("expressiveness", "表现力；表达能力", "The pianist's expressiveness moved the audience to silence."),
    ("predisposition", "倾向；易感性", "A family history can reveal a predisposition to certain allergies."),
    ("interrogative", "疑问的；疑问句的", "An interrogative sentence usually ends with a question mark."),
    ("derangement", "精神错乱；紊乱", "The engineer noticed a derangement in the gear's timing."),
    ("informally", "非正式地", "Students informally shared notes in the courtyard after class."),
    ("enrichment", "丰富；充实；富集", "Reading regularly offers lasting enrichment for growing minds."),
    ("escarpment", "悬崖；陡坡", "A long escarpment rises above the coastal plain."),
    ("inversely", "相反地；成反比地", "The two quantities vary inversely in the simple formula."),
    ("inversion", "倒置；反转；倒装", "The poem uses inversion to place the verb before its subject."),
    ("exemplify", "举例说明；是……的典范", "Her careful notes exemplify the habits of a strong student."),
    ("expending", "花费；耗费（expend 的现在分词）", "The team kept expending energy on tasks that added little value."),
    ("improvise", "即兴创作；临时凑成", "The actor had to improvise when his script fell off the stage."),
    ("captivate", "迷住；吸引", "The young storyteller managed to captivate the entire library audience."),
    ("fortuitous", "偶然的；幸运的", "A fortuitous meeting at the station led to a lasting friendship."),
    ("substratum", "底层；基础", "The archaeologist found a layer of clay beneath the rocky substratum."),
    ("felicitous", "恰当的；巧妙的", "The speaker's felicitous choice of words put everyone at ease."),
    ("profligate", "挥霍的；放荡的", "The novel follows a profligate heir who finally learns to work."),
    ("beatitude", "至福；幸福", "The monks spoke of a quiet beatitude found in simple service."),
    ("amplitude", "振幅；幅度", "The sound wave's amplitude determines how loud it seems."),
    ("dictatorship", "独裁统治；独裁国家", "The history book explains how a republic can slide into dictatorship."),
    ("materialist", "唯物主义者；物质主义者", "The philosopher was a materialist who studied only physical causes."),
    ("sublimation", "升华；净化", "The dry ice underwent sublimation and turned directly into gas."),
    ("convertible", "可转换的；敞篷车", "The landlord drove a small convertible along the coastal road."),
    ("repayment", "偿还；还款", "The bank allows early repayment without any extra fee."),
    ("capillary", "毛细管；毛细血管", "Water rose through a thin capillary tube."),
    ("grenadier", "掷弹兵；精锐步兵", "The opera's chorus dressed as a grenadier from the eighteenth century."),
    ("bookstore", "书店", "A small bookstore on the corner sells secondhand maps."),
    ("sublimate", "使升华；净化", "The artist tried to sublimate his anger into careful paintings."),
    ("brazenly", "厚颜无耻地；公然地", "The thief brazenly carried the stolen bicycle past the camera."),
    ("dramatization", "改编；戏剧化表现", "The radio dramatization brought the old legend to life."),
]

CORE_V150_G7C_ENTRIES: List[Dict[str, str]] = [
    {"word": w, "meaning_zh": m, "example_original": ex, "grade_band": "G7"}
    for w, m, ex in _RAW
]