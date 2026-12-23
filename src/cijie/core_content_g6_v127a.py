"""v1.27 G6 学科主题包第二批（科学/社会/学术，40 条）。"""

from __future__ import annotations

from typing import List, Tuple

_G6_V127A_TSV = """
enabling	使能够的；赋能的	Open data is enabling smaller towns to plan better bus routes.
gratitude	感激	The note expressed gratitude to everyone who helped after the flood.
indicator	指标；指示物	Average attendance is a useful indicator of student engagement.
luckily	幸运的是	Luckily, the archive had kept a copy of the original map.
manuscript	手稿；原稿	The editor compared three versions of the manuscript before printing.
recognise	认出；认可	The software can recognise handwritten numbers quite reliably.
researcher	研究人员	A researcher tested the water at six points along the stream.
sculpture	雕塑	The garden's stone sculpture was carved from a single block.
underwater	水下的	An underwater camera recorded the movement of the fish.
velocity	速度	The device measures the velocity of wind above the bridge.
ambition	抱负；雄心	Her ambition is to design safer batteries for electric buses.
catalogue	目录；编目	The museum will catalogue every coin in the collection.
collector	收藏者；收集器	A solar collector warms the water before it reaches the tank.
exterior	外部的；外观	We painted the exterior of the hall before the rainy season.
immunity	免疫力；豁免	Sleep and nutrition both support the body's immunity.
optional	可选的	The lab offers an optional session on microscope repair.
renewable	可再生的	Renewable sources now supply a third of the island's power.
aftermath	后果；余波	Volunteers cleared the streets in the aftermath of the storm.
arguably	可以说；有争议地	This is arguably the most detailed survey of the valley.
cardinal	主要的；基本的	Good records are a cardinal rule of careful science.
elevation	海拔；提升	At this elevation, water boils at a lower temperature.
historian	历史学家	A local historian traced the bridge's name to an old ferry.
monument	纪念碑；遗迹	The stone monument marks the site of the first market.
obsession	痴迷；执念	His obsession with accuracy made the report slow but reliable.
persistent	持续的；坚持不懈的	A persistent cough should be checked by a doctor.
petroleum	石油	The factory replaced petroleum-based glue with a plant-based one.
reservoir	水库；储备	The reservoir supplies drinking water to three nearby towns.
sensation	感觉；轰动	The medicine may cause a brief sensation of warmth.
spotlight	聚光灯；关注点	The new library brought a spotlight to the town's reading clubs.
terrific	极好的；巨大的	The team did a terrific job repairing the footbridge.
withdrawn	撤回的；内向的	The proposal was withdrawn after the public meeting.
biography	传记	She wrote a short biography of the engineer who built the canal.
embedded	嵌入的；根深蒂固的	The sensor is embedded in the concrete block.
sharply	急剧地；尖锐地	Prices rose sharply after the main road closed.
specialty	专长；特色	The restaurant's specialty is a lentil soup with lemon.
trademark	商标；特征	The baker registered the trademark for her family's bread.
interfere	干扰；妨碍	Do not let loud music interfere with the recording.
pointless	无意义的；徒劳的	It is pointless to water the field before the rain arrives.
selective	有选择性的；严格筛选的	The school runs a selective program for advanced math.
stressful	有压力的；紧张的	Public speaking can be stressful even for experienced teachers.
"""


def _parse() -> List[Tuple[str, str, str]]:
    rows: List[Tuple[str, str, str]] = []
    for line in _G6_V127A_TSV.strip().splitlines():
        if not line.strip():
            continue
        w, zh, ex = line.split("\t")
        rows.append((w.strip(), zh.strip(), ex.strip()))
    return rows


CORE_G6_V127A_ENTRIES: List[Tuple[str, str, str]] = _parse()