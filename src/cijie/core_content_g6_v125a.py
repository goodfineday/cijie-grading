"""v1.25 G6 原创释义/例句（第 2 批 A，100 条）。"""

from __future__ import annotations

from typing import List, Tuple

_G6_V125A_TSV = """
unexpected	出乎意料的	The early rain was unexpected but welcome.
affordable	负担得起的	The town needs more affordable housing.
completion	完成	The bridge is near completion.
explosion	爆炸；激增	The rapid explosion of online learning changed teaching.
imagination	想象力	Children need time and space for imagination.
integration	整合；融合	The integration of data took several weeks.
integrity	诚信；完整	The judge is known for her integrity.
interpretation	解释；口译	His interpretation of the poem was fresh.
legitimate	合法的；合理的	The group raised a legitimate concern.
motivation	动机；动力	Clear goals can boost student motivation.
productive	富有成效的	The afternoon meeting was short and productive.
unemployment	失业	The center offers training to people facing unemployment.
continuous	持续的；连续的	The machine makes a continuous humming sound.
correctly	正确地	Please check that the address is correctly written.
detective	侦探	A detective questioned the witnesses.
disability	残疾；障碍	The library has services for every disability.
evaluation	评估	The evaluation will take place in June.
gradually	逐渐地	The weather gradually improved.
identical	完全相同的	The two vases look almost identical.
manufacturer	制造商	The manufacturer offers a two-year warranty.
operational	可运行的；运营的	The new line became operational last month.
repeatedly	反复地	The alarm rang repeatedly.
scientist	科学家	A young scientist explained the results.
transaction	交易；处理	The bank confirmed the transaction by email.
transformation	转变；转型	The old factory began its transformation into a gallery.
vulnerable	脆弱的；易受影响的	Young plants are vulnerable to frost.
communicate	交流；传达	Good diagrams communicate ideas quickly.
demonstrate	证明；演示	The teacher will demonstrate the experiment first.
distinguished	杰出的；有区别的	The university invited a distinguished scholar.
implement	实施；工具	The team will implement the new rules next week.
occupation	职业；占领	Her occupation is forest ranger.
pollution	污染	The city monitors air pollution daily.
precisely	精确地	Measure the liquid precisely.
commentary	评论；解说	The radio commentary described the match.
confusion	困惑；混乱	The unclear sign caused confusion.
electronics	电子学；电子产品	The shop repairs small electronics.
nightmare	噩梦	The long delay became a traveler's nightmare.
overnight	一夜之间；过夜的	The package arrived overnight.
partially	部分地	The road is partially closed for repairs.
respective	各自的	The two teams returned to their respective rooms.
restricted	受限的	The old path is restricted to walkers.
widespread	广泛的	The app gained widespread use among teachers.
animation	动画；活力	The studio produces short animation for children.
conscious	有意识的；清醒的	The patient remained conscious during the scan.
physician	内科医生	The physician checked her breathing.
structural	结构的	Engineers found a structural problem in the roof.
anonymous	匿名的	The donation came from an anonymous reader.
substitute	替代；替代品	You can substitute honey for sugar.
underlying	潜在的；根本的	The underlying cause was a loose wire.
apologize	道歉	He called to apologize for the late reply.
gentleman	先生；绅士	A gentleman offered her his seat.
halloween	万圣节	The children wore paper hats at Halloween.
liability	责任；负债	The company accepted liability for the damage.
moreover	此外	The room is small; moreover, it is dark.
strictly	严格地	Phones are strictly limited to the quiet room.
admission	入场；承认	Admission is free for children under five.
compromise	妥协；折中	The two sides reached a compromise.
convenient	方便的	The new stop is convenient for commuters.
earthquake	地震	The earthquake shook the shelves but caused little damage.
eliminate	消除；淘汰	The test helps eliminate simple errors.
mathematics	数学	Mathematics is important for engineering.
portfolio	作品集；投资组合	She added three drawings to her portfolio.
southeast	东南部	A warm wind blew from the southeast.
violation	违反；违规	The report noted a safety violation.
addiction	成瘾；沉迷	The clinic supports people seeking help for addiction.
depressed	沮丧的；萧条的	He felt depressed after the rain ruined the trip.
inflation	通货膨胀	Inflation made basic goods more expensive.
intensity	强度	The storm grew in intensity.
inventory	库存；清单	The shop checked its inventory every month.
judicial	司法的	The judicial review begins next week.
meaningful	有意义的	The talk was short but meaningful.
migration	迁移；迁徙	The map shows bird migration routes.
northwest	西北部	The northwest coast is known for strong winds.
provision	供应；条款	The contract includes a provision for repairs.
wrestling	摔跤	The school offers wrestling in winter.
companion	同伴	Her dog is a loyal companion.
consultant	顾问	The museum hired a design consultant.
controller	控制器；主管	The controller keeps the speed steady.
demanding	要求高的；费力的	The job is demanding but rewarding.
helicopter	直升机	A helicopter carried supplies to the village.
phenomenon	现象	A rainbow is a familiar natural phenomenon.
protective	保护的	Workers wore protective gloves.
publisher	出版商	The publisher released a new edition.
curriculum	课程	A new curriculum starts this fall.
excessive	过度的	The report warns against excessive waste.
interface	界面；接口	The new interface is easy to use.
bankruptcy	破产	The firm filed for bankruptcy last year.
cognitive	认知的	Cognitive training can support memory.
editorial	社论；编辑的	The newspaper published an editorial on library funding.
locally	当地；局部	The fruit is grown locally.
molecular	分子的	The lab studies molecular structure.
promising	有希望的	She is a promising young violinist.
consensus	共识	The group reached a consensus quickly.
genuinely	真诚地；真正地	He seemed genuinely pleased with the gift.
hurricane	飓风	The hurricane closed the port for two days.
nutrition	营养	Good nutrition helps children learn.
southwest	西南部	The village lies in the southwest of the island.
unlimited	不受限制的	The pass offers unlimited bus travel.
delighted	高兴的	She was delighted by the surprise visit.
disappear	消失	The fog will disappear by noon.
"""


def _parse() -> List[Tuple[str, str, str]]:
    rows: List[Tuple[str, str, str]] = []
    for line in _G6_V125A_TSV.strip().splitlines():
        if not line.strip():
            continue
        w, zh, ex = line.split("\t")
        rows.append((w.strip(), zh.strip(), ex.strip()))
    return rows


CORE_G6_V125A_ENTRIES: List[Tuple[str, str, str]] = _parse()
