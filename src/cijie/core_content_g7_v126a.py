"""v1.26 G7 学科主题迷你包（科学方法/社会议题，20 条）。"""

from __future__ import annotations

from typing import List, Tuple

_G7_V126A_TSV = """
manipulate	操纵；操作	The software lets users manipulate the data safely.
underestimate	低估	Do not underestimate the time a careful survey takes.
disastrous	灾难性的	A single spill can be disastrous for a small pond.
exaggerated	夸大的	The headline gave an exaggerated account of the storm.
exclusion	排除；排斥	The rule led to the exclusion of late entries.
investigative	调查性的	Her investigative report checked every invoice.
procurement	采购	The agency published its procurement rules online.
rehearsal	排练；彩排	The choir held a final rehearsal before the concert.
reinforce	加强；强化	The new evidence helped reinforce the argument.
skeptical	怀疑的	Readers should be skeptical of unsourced numbers.
suppression	压制；抑制	Firefighters aim at the suppression of small blazes.
terminology	术语	Medical terminology can confuse new patients.
validation	验证；确认	The model needs validation on fresh samples.
absorption	吸收	The sponge's absorption depends on its fiber.
accelerate	加速	Warmer water can accelerate the growth of algae.
circumstance	情况；环境	Under that circumstance, postponing the test is fair.
collateral	附带的；抵押品	The dam project caused collateral damage to wetlands.
congestion	拥堵；充血	The new bus lane reduced congestion at noon.
dependence	依赖	The study measures dependence on imported fuel.
optimization	优化	Route optimization cut the delivery distance.
"""


def _parse() -> List[Tuple[str, str, str]]:
    rows: List[Tuple[str, str, str]] = []
    for line in _G7_V126A_TSV.strip().splitlines():
        if not line.strip():
            continue
        w, zh, ex = line.split("\t")
        rows.append((w.strip(), zh.strip(), ex.strip()))
    return rows


CORE_G7_V126A_ENTRIES: List[Tuple[str, str, str]] = _parse()