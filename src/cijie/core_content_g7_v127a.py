"""v1.27 G7 学科主题包第二批（科学方法/社会议题/学术表达，40 条）。"""

from __future__ import annotations

from typing import List, Tuple

_G7_V127A_TSV = """
alternatively	或者；作为替代	Alternatively, the team could test the soil in three smaller plots.
sufficiently	充分地	The sample was not sufficiently large to support a firm conclusion.
professionally	专业地；职业地	The archive was professionally scanned and indexed.
unusually	不同寻常地	The lake froze unusually early this year.
internally	内部地；在心里	The committee reviewed the results internally before publishing.
comfortably	舒适地；轻松地	The old train seats are surprisingly comfortably padded.
presently	目前；不久	Presently, the station records rainfall every fifteen minutes.
negatively	负面地；消极地	The chemical reacts negatively to light and must be stored dark.
theatrical	戏剧的；夸张的	The museum uses theatrical lighting for the night tour.
unpredictable	不可预测的	Mountain weather is unpredictable even in late spring.
astonishing	惊人的	The restoration revealed an astonishing level of detail.
commercially	商业上	The new material is not yet commercially available.
disappoint	使失望	The early results may disappoint those expecting a quick fix.
enlightenment	启蒙；启发	The lecture offered a quiet enlightenment about how maps distort distance.
irresponsible	不负责任的	It is irresponsible to publish numbers without checking them.
malicious	恶意的	The team blocked malicious links in the shared document.
neutrality	中立；中和	Editors must protect the neutrality of the review process.
partition	分隔；隔断	A glass partition separates the reading room from the corridor.
protagonist	主角；主要人物	The protagonist of the story is a young mapmaker.
statistically	统计上；在统计意义下	The difference was small and not statistically significant.
strangely	奇怪地	Strangely, the oldest sample gave the clearest reading.
susceptible	易受影响的；易感的	Young trees are susceptible to frost in early spring.
translator	译者；翻译器	A skilled translator preserves tone as well as meaning.
disagreement	分歧；争议	The disagreement concerned how to measure the river's flow.
disregard	忽视；不理会	The report warns against disregard for safety margins.
imperative	必要的；祈使的	Clear labeling is imperative when chemicals share a shelf.
ineffective	无效的；低效的	The old filter proved ineffective against fine dust.
peripheral	外围的；次要的	The village lies on the peripheral edge of the flood plain.
prevalence	普遍；患病率	The survey measured the prevalence of mobile use among teenagers.
provisional	临时的；初步的	The provisional schedule will be confirmed after the holiday.
unofficial	非官方的；非正式的	The unofficial guide was written by local volunteers.
anthropology	人类学	Anthropology students compared gift-giving customs in two villages.
deception	欺骗；伪装	The insect's deception fools predators that avoid wasps.
derivative	衍生的；缺乏原创性的	The essay was criticized as derivative of older arguments.
exemption	豁免；免除	Small libraries may apply for an exemption from the fee.
fashionable	流行的；时髦的	Solar roofs have become fashionable on newer houses.
formidable	强大的；艰巨的	The team faced a formidable task in restoring the wetland.
inaccurate	不准确的	The first draft was inaccurate about the bridge's height.
inception	开端；创立	Since its inception, the clinic has trained local nurses.
incompetent	不称职的；无能的	The inquiry found the contractor incompetent rather than dishonest.
"""


def _parse() -> List[Tuple[str, str, str]]:
    rows: List[Tuple[str, str, str]] = []
    for line in _G7_V127A_TSV.strip().splitlines():
        if not line.strip():
            continue
        w, zh, ex = line.split("\t")
        rows.append((w.strip(), zh.strip(), ex.strip()))
    return rows


CORE_G7_V127A_ENTRIES: List[Tuple[str, str, str]] = _parse()