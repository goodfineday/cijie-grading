"""v1.51 原创核心内容：G7 高频缺口补齐（A 组 56 词）。

中文释义与英文例句均为本项目独立撰写，不复制任何词典、教材或题库例句。
每个例句均包含词头本身，长度控制在 4–16 词，避免复用旧条目句式。
"""

from __future__ import annotations

from typing import Dict, List

_RAW = [
    ("conciliation", "调解；和解", "A mediator helped bring about conciliation between the two families."),
    ("customarily", "习惯上；通常", "The shop customarily closes for an hour at noon."),
    ("oscillation", "振荡；摆动", "The fan's gentle oscillation cooled the whole room."),
    ("understudy", "替补演员", "The understudy learned every line before opening night."),
    ("disconnect", "断开；脱节", "Please disconnect the charger before cleaning the lamp."),
    ("awfulness", "糟糕；可怕", "The awfulness of the weather kept every boat in port."),
    ("bluntness", "直率；钝", "The bluntness of her reply surprised the whole meeting."),
    ("officiate", "主持；行使职责", "A retired judge will officiate at the spelling final."),
    ("dramatize", "改编成戏剧；夸张表现", "The students chose to dramatize a local legend."),
    ("agnostic", "不可知论的；中立的", "The engineer remained agnostic about which design would win."),
    ("tantamount", "等同于；相当于", "Ignoring the warning was tantamount to inviting trouble."),
    ("heartbeat", "心跳", "The doctor listened to the steady heartbeat."),
    ("marginal", "边缘的；微小的", "The change brought only a marginal improvement in speed."),
    ("confederation", "联盟；邦联", "The small towns formed a confederation for flood defense."),
    ("extemporaneous", "即兴的；临时的", "Her extemporaneous speech charmed the entire hall."),
    ("embellishment", "装饰；润色", "A little embellishment made the plain cake look festive."),
    ("distillation", "蒸馏", "Simple distillation can separate a liquid from dissolved salts."),
    ("objectively", "客观地", "A good referee judges each play objectively."),
    ("downloadable", "可下载的", "The museum offers a downloadable map of its galleries."),
    ("objectivity", "客观性", "Good journalism depends on accuracy and objectivity."),
    ("appallingly", "骇人地；极其", "The kitchen was appallingly untidy after the party."),
    ("preventable", "可预防的", "Most household falls are preventable with simple care."),
    ("beneficiary", "受益人", "The library was the main beneficiary of the generous gift."),
    ("radicalism", "激进主义", "The history course compares radicalism with gradual reform."),
    ("reorganize", "重组；重新整理", "The manager plans to reorganize the stockroom by size."),
    ("invigorate", "使振奋；使有活力", "A short walk can invigorate a tired mind."),
    ("linguistics", "语言学", "She studies linguistics to understand how children learn language."),
    ("sterility", "不育；无菌", "The lab checks sterility before every experiment."),
    ("longevity", "长寿；持久", "Good diet and daily movement support longevity."),
    ("generalise", "概括；推广", "It is risky to generalise from one small sample."),
    ("tardiness", "迟到；缓慢", "The coach fined players for tardiness to practice."),
    ("camaraderie", "友情；同志情谊", "Camping together built lasting camaraderie among the students."),
    ("amorphous", "无定形的", "The amorphous cloud slowly changed shape."),
    ("chaparral", "灌木丛；浓密的小树丛", "Low chaparral covered the dry California hills."),
    ("visualise", "想象；使形象化", "Try to visualise the route before you start driving."),
    ("gladiator", "角斗士", "The museum displays a bronze helmet once worn by a gladiator."),
    ("saturnine", "阴郁的；严肃的", "His saturnine expression softened when he saw the puppy."),
    ("panache", "神气十足；洒脱", "She answered every question with style and panache."),
    ("cornbread", "玉米面包", "Warm cornbread accompanied the bean stew."),
    ("uniquely", "独特地", "Each snowflake is uniquely shaped."),
    ("houseboat", "船屋", "They spent the summer on a narrow houseboat."),
    ("serially", "连续地；按顺序", "Please number the pages serially from front to back."),
    ("contributory", "促成的；贡献的", "Poor lighting was a contributory cause of the accident."),
    ("pusillanimous", "胆小的；优柔寡断的", "The pusillanimous official avoided every difficult choice."),
    ("visualize", "设想；使可见", "Athletes often visualize a successful race before it begins."),
    ("chinchilla", "毛丝鼠；龙猫", "A chinchilla slept inside its soft wooden house."),
    ("underside", "底面；下侧", "The underside of the mushroom was pale and ridged."),
    ("vagary", "变幻无常；奇想", "We packed extra food for every vagary of mountain weather."),
    ("improbability", "不可能性；不大可能的事", "The improbability of such a coincidence amused the scientist."),
    ("exhaustively", "彻底地；详尽地", "The committee exhaustively reviewed each application."),
    ("inconsequential", "无关紧要的", "An inconsequential detail should not delay the whole project."),
    ("encroachment", "侵占；侵犯", "The fence marks a clear boundary against encroachment."),
    ("attributable", "可归因于", "The bright colors are attributable to natural minerals in the clay."),
    ("installment", "分期付款；连载的一部分", "The final installment of the story arrives next month."),
    ("materialize", "实现；具体化", "Our plans began to materialize after the grant arrived."),
    ("contentious", "有争议的", "The most contentious issue was the new parking rule."),
]

CORE_V151_G7A_ENTRIES: List[Dict[str, str]] = [
    {"word": w, "meaning_zh": m, "example_original": ex, "grade_band": "G7"}
    for w, m, ex in _RAW
]