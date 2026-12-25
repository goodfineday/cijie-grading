"""v1.50 原创核心内容：G6 高频缺口补齐（C 组 50 词）。

中文释义与英文例句均为本项目独立撰写，不复制任何词典、教材或题库例句。
每个例句均包含词头本身，长度控制在 4–16 词，避免复用旧条目句式。
"""

from __future__ import annotations

from typing import Dict, List

_RAW = [
    ("soulful", "深情的；充满感情的", "The soulful violinist played a slow, tender melody."),
    ("bastion", "堡垒；堡垒式建筑", "The old fort served as a bastion above the harbor."),
    ("unwind", "放松；解开", "After exams, she likes to unwind by walking by the river."),
    ("embitter", "使痛苦；使怨恨", "Years of unfair criticism can embitter even a patient person."),
    ("oleander", "夹竹桃", "A tall oleander with pink flowers grew beside the gate."),
    ("pacifier", "安抚奶嘴；安抚者", "The baby fell asleep with a soft pacifier in her mouth."),
    ("ferryman", "摆渡人", "The old ferryman rowed us across the quiet river."),
    ("remedial", "补救的；辅导的", "The school offers remedial reading classes for new students."),
    ("sediment", "沉积物；沉淀", "A layer of fine sediment settled at the bottom of the jar."),
    ("waterway", "水道；航道", "Boats carried rice along the busy waterway for centuries."),
    ("entrap", "使陷入；诱捕", "Thin nets entrap fish without harming the river plants."),
    ("bewitch", "施魔法于；迷住", "The beautiful landscape seemed to bewitch every visiting photographer."),
    ("ratify", "批准；正式认可", "The members voted to ratify the new club rules."),
    ("typist", "打字员", "The typist finished the report before lunchtime."),
    ("gantry", "龙门架；台架", "A steel gantry lifted the engine above the railway track."),
    ("burnish", "擦亮；磨光", "He used a soft cloth to burnish the brass railing."),
    ("inlay", "镶嵌；镶嵌物", "The table's top had a delicate inlay of mother-of-pearl."),
    ("foxglove", "毛地黄", "Tall foxglove bells nodded along the edge of the garden."),
    ("evacuate", "撤离；疏散", "Teachers helped students evacuate the building during the drill."),
    ("exhort", "劝告；激励", "The coach continued to exhort the runners toward the finish line."),
    ("cryptic", "神秘的；隐晦的", "His cryptic note left everyone guessing what he meant."),
    ("outlast", "比……持久", "Sturdy stone walls outlast wooden fences by many years."),
    ("hydrate", "使水合；补水", "Runners should hydrate properly before a long race."),
    ("tabby", "虎斑猫；虎斑纹的", "A sleepy tabby stretched across the sunny windowsill."),
    ("overhang", "悬垂；悬垂物", "A rocky overhang sheltered the climbers from the rain."),
    ("misstep", "失足；失误", "One careless misstep on the trail can cause a painful ankle sprain."),
    ("probity", "正直；廉洁", "Voters valued the judge's reputation for probity."),
    ("oculist", "眼科医生", "The oculist checked my eyes and prescribed new glasses."),
    ("serfdom", "农奴制；农奴身份", "The history chapter explains how serfdom slowly ended in Europe."),
    ("compile", "编写；汇编", "Students compile their favorite poems into a small booklet."),
    ("immodest", "不谦虚的；不得体的", "His immodest boast about winning embarrassed his teammates."),
    ("coinage", "铸币；新造词语", "The museum displays ancient coinage beside pottery and tools."),
    ("terrapin", "水龟", "A diamondback terrapin swam near the salt marsh."),
    ("wingless", "无翅的", "The wingless insect crawled slowly under the fallen leaf."),
    ("lineal", "直系的；线性的", "The family traced its lineal descent through records kept in the parish."),
    ("plantain", "车前草；芭蕉", "A broad plantain leaf shaded the small frog by the path."),
    ("spatter", "溅；洒", "Oil began to spatter from the hot frying pan."),
    ("textual", "文本的；原文的", "The editor compared two textual versions of the ancient poem."),
    ("vapid", "乏味的；无生气的", "The vapid speech left the audience checking their watches."),
    ("belittle", "贬低；看不起", "A good coach should never belittle a student's first efforts."),
    ("atheism", "无神论", "The philosophy class discussed atheism alongside several religious traditions."),
    ("bludgeon", "用重器打；恫吓", "The museum displays a wooden bludgeon used by medieval watchmen."),
    ("disband", "解散；遣散", "The club voted to disband after ten successful years."),
    ("bombard", "轰炸；连续提问", "Reporters continued to bombard the coach with questions about the final play."),
    ("collide", "碰撞；相撞", "Two carts may collide if the brakes fail on the hill."),
    ("fishery", "渔业；渔场", "The coastal fishery supports dozens of local families."),
    ("legging", "绑腿；紧身裤", "One legging slipped down during the morning run."),
    ("marjoram", "马郁兰（香料）", "Fresh marjoram added a mild fragrance to the tomato soup."),
    ("denizen", "居民；栖息者", "The fox is a common denizen of these wooded hills."),
    ("vitiate", "损害；使失效", "A few false details can vitiate the credibility of a report."),
]

CORE_V150_G6C_ENTRIES: List[Dict[str, str]] = [
    {"word": w, "meaning_zh": m, "example_original": ex, "grade_band": "G6"}
    for w, m, ex in _RAW
]