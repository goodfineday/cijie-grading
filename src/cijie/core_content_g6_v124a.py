"""v1.24 G6 学术词汇原创释义/例句（第 2 批，100 条）。"""

from __future__ import annotations

from typing import List, Tuple

_G6_V124A_TSV = """
progressive	渐进的；进步的	The course takes a progressive approach to writing.
punishment	惩罚	The school favors repair over harsh punishment.
representation	代表；表现	The chart gives a clear representation of the data.
compensation	补偿	The company offered compensation for the delay.
composition	构成；写作	The composition of the soil affects plant growth.
conservation	保护；节约	Water conservation begins with small daily habits.
constitutional	宪法的	The court reviewed the constitutional question carefully.
difficulty	困难	The difficulty of the task surprised the new team.
elementary	初级的；基本的	An elementary rule explains the whole process.
fundamental	根本的	Trust is fundamental to any research team.
infection	感染	Washing hands helps prevent infection.
intention	意图	The author states her intention in the first line.
mechanical	机械的；力学的	The clock has a simple mechanical design.
participation	参与	Participation in the survey was completely voluntary.
residential	住宅的	A quiet residential street lies behind the school.
substantial	大量的；实质的	The report shows a substantial rise in reading time.
transmission	传输；传播	The tower handles data transmission for the region.
aggressive	强烈的；侵略性的	The company adopted an aggressive growth plan.
diversity	多样性	Forest diversity supports many rare insects.
innovation	创新	The award recognizes innovation in public transport.
legislative	立法的	The legislative committee will review the draft.
preparation	准备	Good preparation makes the experiment safer.
registration	注册	Online registration closes on Friday.
sufficient	足够的	We have sufficient time to check every section.
underground	地下的	The underground library stays cool in summer.
announcement	公告	The announcement lists the new opening hours.
biological	生物的	The lab studies a biological response to light.
discrimination	歧视；辨别	The law prohibits discrimination in hiring.
distributed	分布的	The map shows how rainfall is distributed.
documentary	纪录片	A short documentary explains the river's history.
engagement	参与；订婚	Student engagement rose after the project began.
implementation	实施	The implementation of the plan starts in June.
investigate	调查	The team will investigate the sudden power loss.
laboratory	实验室	The laboratory keeps every sample labeled.
presentation	展示；演讲	Her presentation included three clear charts.
psychology	心理学	He studies the psychology of learning and memory.
stability	稳定	The bridge design improves stability in strong wind.
collective	集体的	The decision reflects a collective effort.
cooperation	合作	International cooperation helped map the storm.
intellectual	智力的；知识分子的	The debate offers real intellectual challenge.
involvement	参与	Parent involvement strengthened the reading program.
physically	身体上	The task is physically demanding but safe.
similarly	同样地	The two towns are similarly placed near a river.
celebration	庆祝	The festival ended with a quiet celebration.
celebrity	名人	The charity event attracted one local celebrity.
certificate	证书	Each runner received a certificate at the finish.
execution	执行；处决	The execution of the plan took two weeks.
intelligent	聪明的	An intelligent reader asks about the source.
interaction	互动	The exhibit encourages interaction between visitors.
overseas	海外的	The school welcomes overseas students each fall.
remarkable	非凡的	The team made remarkable progress in one month.
collaboration	合作	The book is a collaboration between two historians.
consideration	考虑	Safety deserves careful consideration at every step.
experimental	实验性的	The treatment is still at an experimental stage.
netherlands	荷兰	The Netherlands is known for its cycling paths.
photographer	摄影师	A local photographer captured the morning mist.
prevention	预防	Disease prevention begins with clean water.
specialist	专家	The specialist explained the scan in simple terms.
surprising	令人惊讶的	The survey produced a surprising result.
acceptable	可接受的	The noise stayed within an acceptable range.
challenging	有挑战性的	The final problem is challenging but fair.
concentration	浓度；专注	The concentration of salt in the lake is low.
hilarious	非常滑稽的	The mime's act was hilarious and gentle.
psychological	心理的	The study measures psychological stress during exams.
radiation	辐射	The thin shield blocks harmful radiation.
acquisition	获得；习得	Vocabulary acquisition needs repeated exposure.
classical	古典的	She studied classical music for six years.
conspiracy	阴谋	The story builds around a quiet conspiracy.
controversy	争议	The new rule caused considerable controversy.
encounter	遇到	Travelers may encounter heavy rain in July.
examination	考试；检查	The examination includes a practical section.
federation	联邦；联合会	A national federation sets the safety rules.
instrument	仪器；乐器	The instrument measures air pressure precisely.
intervention	干预	Early intervention can prevent small problems from growing.
requirement	要求	The main requirement is a short written report.
virtually	几乎	The two designs are virtually identical.
arrangement	安排	The seating arrangement changed before the guests arrived.
considerable	相当的	The project required considerable patience.
conventional	传统的；常规的	Conventional farming uses less equipment here.
nevertheless	尽管如此	The task was difficult; nevertheless, they completed it.
artificial	人造的	Artificial light can affect sleep patterns.
celebrated	著名的	The celebrated author visited the village school.
conversion	转换	The conversion from coal to gas reduced smoke.
destination	目的地	The island is a popular destination in summer.
exclusively	专门地	The room is used exclusively for quiet study.
functional	功能性的	The vase is decorative but also functional.
municipal	市政的	The municipal library offers free after-school clubs.
popularity	人气	The trail's popularity grew after the new map appeared.
suspension	暂停；悬浮	The suspension of the ferry service lasted two days.
terrorism	恐怖主义	The unit works to prevent terrorism through intelligence.
coalition	联盟	A coalition of local groups cleaned the park.
controversial	有争议的	The controversial statue sparked a long debate.
differently	不同地	Each student approached the problem differently.
disgusting	令人厌恶的	The spoiled food had a disgusting smell.
furthermore	此外	Furthermore, the plan would save both water and money.
instantly	立即	The message appeared instantly on every screen.
reception	接待； Reception	The hotel reception is open all night.
regulatory	监管的	The agency issued a new regulatory guide.
suggestion	建议	Her suggestion improved the group's schedule.
switzerland	瑞士	Switzerland is famous for its mountain railways.
"""


def _parse() -> List[Tuple[str, str, str]]:
    rows: List[Tuple[str, str, str]] = []
    for line in _G6_V124A_TSV.strip().splitlines():
        if not line.strip():
            continue
        w, zh, ex = line.split("\t")
        rows.append((w.strip(), zh.strip(), ex.strip()))
    return rows


CORE_G6_V124A_ENTRIES: List[Tuple[str, str, str]] = _parse()
