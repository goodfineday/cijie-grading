"""v1.26 G6 学科主题迷你包（科学/技术/社会，20 条）。"""

from __future__ import annotations

from typing import List, Tuple

_G6_V126A_TSV = """
aggregate	总计的；聚合	The report gives an aggregate figure for all three schools.
automobile	汽车	The first automobile in the town drew a crowd.
composite	合成的；复合材料	The panel is a composite of wood fiber and resin.
generator	发电机；发生器	The backup generator started when the power failed.
illusion	错觉；幻觉	The mirror creates the illusion of a longer hall.
incorrect	不正确的	The first answer was incorrect but useful.
junction	交叉口；接合处	The new sign makes the junction safer.
profound	深刻的；深远的	The book had a profound effect on her thinking.
rebellion	叛乱；反抗	The novel describes a quiet rebellion against waste.
workforce	劳动力；全体员工	The company trained its workforce in digital skills.
directory	目录；电话号码簿	The library keeps a directory of local archives.
discharge	排放；释放	The factory must measure its discharge into the river.
overhead	头顶上的；管理费用	The train runs on overhead wires.
readily	容易地；乐意地	Salt dissolves readily in warm water.
sanctuary	保护区；避难所	The island is a sanctuary for nesting birds.
soundtrack	配乐；声轨	The film's soundtrack uses local folk instruments.
translate	翻译；转化	The app can translate simple signs offline.
treasurer	财务主管；司库	The treasurer read the club's annual accounts.
affection	喜爱；感情	She spoke of the old teacher with affection.
competent	有能力的；称职的	The team is competent and careful.
"""


def _parse() -> List[Tuple[str, str, str]]:
    rows: List[Tuple[str, str, str]] = []
    for line in _G6_V126A_TSV.strip().splitlines():
        if not line.strip():
            continue
        w, zh, ex = line.split("\t")
        rows.append((w.strip(), zh.strip(), ex.strip()))
    return rows


CORE_G6_V126A_ENTRIES: List[Tuple[str, str, str]] = _parse()