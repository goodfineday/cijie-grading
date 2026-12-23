"""v1.25 G7 原创释义/例句（第 3 批 A，100 条）。"""

from __future__ import annotations

from typing import List, Tuple

_G7_V125A_TSV = """
successive	连续的	Three successive storms changed the coastline.
therapeutic	治疗的；有疗效的	The garden offers a therapeutic quiet.
undergraduate	本科生	She is an undergraduate studying geology.
advertisement	广告	The advertisement lists weekend opening hours.
atmospheric	大气的；氛围的	The room has a warm, atmospheric light.
commanding	指挥的；威严的	His commanding voice quieted the hall.
enthusiastic	热情的	Students were enthusiastic about the field trip.
exploitation	开发；剥削	The report examines the exploitation of rare timber.
nationally	全国性地	The campaign was launched nationally in May.
activation	激活；启动	The sensor needs activation before use.
afterward	之后	The meeting ended, and afterward we walked home.
breakthrough	突破	The team announced a breakthrough in battery design.
diagnostic	诊断的；诊断工具	The clinic added a new diagnostic test.
differential	差别的；微分的	The study compares differential rates of adoption.
economically	经济上	The region is economically dependent on fishing.
innocence	无辜；天真	The letter convinced the court of his innocence.
investigator	调查员	An investigator reviewed the missing files.
justification	正当理由	The report offers a clear justification for the change.
notorious	臭名昭著的	The junction is notorious for long delays.
organizational	组织的	The firm hired a consultant for organizational change.
straightforward	简单的；直接的	The instructions are straightforward.
thoughtful	深思熟虑的；体贴的	She wrote a thoughtful reply.
accidental	意外的	The accidental spill was cleaned up quickly.
bibliography	参考书目	The paper includes a full bibliography.
collectively	共同地	The residents collectively repaired the footbridge.
compression	压缩	The software uses compression to save space.
congregation	会众；聚集	The congregation met in the small hall.
coordinate	协调；坐标	The two teams coordinate their schedules.
decoration	装饰	A paper lantern hung as decoration.
deliberate	故意的；深思的	The delay was a deliberate choice.
evolutionary	进化的	Coral reefs show an evolutionary response to heat.
geological	地质的	Geological maps show layers of ancient rock.
inadequate	不充分的	The old drainage was inadequate for heavy rain.
intentionally	故意地	He did not intentionally damage the book.
methodology	方法论	The paper explains its methodology clearly.
predecessor	前任；前身	The new model is lighter than its predecessor.
redemption	救赎；弥补	The story ends with a moment of redemption.
unprecedented	前所未有的	The heat wave set an unprecedented record.
vocabulary	词汇量；词汇	A broad vocabulary helps reading.
willingness	意愿	Her willingness to help surprised us.
advancement	进步；晋升	The grant supports career advancement.
assurance	保证；信心	The company gave an assurance of safety.
competitor	竞争者	Each competitor received a map.
enjoyment	享受；乐趣	The garden adds to the enjoyment of the view.
fundraising	筹款	The school held a fundraising concert.
infectious	传染性的；有感染力的	Laughter proves infectious in a small room.
privileged	有特权的；幸运的	The scholarship supports privileged access to science.
respiratory	呼吸的	The machine tracks respiratory rate.
sympathetic	同情的；支持的	She gave a sympathetic nod.
automation	自动化	Automation speeded up the sorting process.
decorative	装饰性的	The tiles are decorative but also useful.
definitive	决定性的；权威的	The book is the definitive guide to local birds.
extraction	提取；开采	Modern extraction methods use less water.
inheritance	继承；遗产	The farm came through inheritance.
predominantly	主要地	The area is predominantly farmland.
psychologist	心理学家	A psychologist studies memory and attention.
reproductive	生殖的；繁殖的	The lab studies reproductive patterns in fish.
coordinated	协调的	A coordinated response limited the damage.
distribute	分发；分布	Volunteers distribute clean water.
efficiently	高效地	The new pump moves water efficiently.
encouragement	鼓励	The note offered quiet encouragement.
grandchildren	孙辈	Her grandchildren visited during the holiday.
inconsistent	不一致的	The results were inconsistent across trials.
kindergarten	幼儿园	A new kindergarten opened in September.
projection	预测；投影	The projection suggests demand will rise.
reproduction	复制；繁殖	The archive produces a high-quality reproduction.
subjective	主观的	Beauty is a subjective judgment.
aboriginal	原住民的；土著的	The museum works with aboriginal communities.
collaborative	合作的	The project is a collaborative effort.
compensate	补偿；弥补	The fund will compensate affected farmers.
constructive	建设性的	He offered constructive feedback.
developmental	发展的；发育的	The center tracks developmental milestones.
distraction	分心；干扰	A noisy phone is a constant distraction.
ecological	生态的	The park protects several ecological zones.
fertility	肥沃度；生育力	The soil's fertility depends on organic matter.
lightweight	轻量的；轻便的	The club sells lightweight walking sticks.
metabolism	新陈代谢	Exercise can affect metabolism.
negotiation	谈判；协商	The negotiation lasted two days.
participant	参与者	Each participant signed a consent form.
questionable	可疑的；有问题的	The claim rests on questionable evidence.
sociology	社会学	She studied sociology and urban planning.
visibility	可见度；曝光度	Fog reduced visibility on the road.
comparative	比较的	The course uses a comparative approach.
complement	补充；互补	The two studies complement each other.
continuity	连续性	The archive offers continuity across decades.
delightful	令人愉快的	The path ends at a delightful pond.
embarrassment	尴尬	He laughed to hide his embarrassment.
fundamentally	根本地	The rule is fundamentally about fairness.
insufficient	不足的	The sleep was insufficient for a long hike.
kidnapping	绑架	The novel opens with a kidnapping case.
modification	修改；调整	A small modification improved the fit.
objection	反对；异议	The committee raised no objection.
occurrence	发生；出现	A power cut is a rare occurrence here.
outrageous	令人愤慨的；离谱的	The price seemed outrageous for a small tea.
prohibition	禁止；禁令	The city lifted its prohibition on street music.
remarkably	显著地	The old bridge remained remarkably strong.
sustainability	可持续性	The plan balances growth with sustainability.
vegetation	植被	Dense vegetation covers the hillside.
calculation	计算；估算	The calculation shows the cost per household.
cancellation	取消	The storm led to the cancellation of the ferry.
"""


def _parse() -> List[Tuple[str, str, str]]:
    rows: List[Tuple[str, str, str]] = []
    for line in _G7_V125A_TSV.strip().splitlines():
        if not line.strip():
            continue
        w, zh, ex = line.split("\t")
        rows.append((w.strip(), zh.strip(), ex.strip()))
    return rows


CORE_G7_V125A_ENTRIES: List[Tuple[str, str, str]] = _parse()
