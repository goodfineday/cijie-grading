"""v1.19 新增儿童学段词的原创释义与例句（7 条）。"""

from __future__ import annotations

from typing import List, Tuple

_V119_TSV = """
goodbye\t再见\tWe waved goodbye to our teacher at the gate.
cabinet\t橱柜；陈列柜\tThe plates are kept in the wooden cabinet.
lifetime\t一生；终生\tHe spent a lifetime teaching children.
portrait\t肖像；画像\tShe painted a portrait of her grandmother.
theatre\t剧院\tWe watched a puppet show at the theatre.
watermelon\t西瓜\tWe shared a sweet watermelon after lunch.
wildlife\t野生动物\tThe park protects local wildlife.
tenant\t租户；房客\tThe tenant paid the rent on time.
"""


def _parse() -> List[Tuple[str, str, str]]:
    out: List[Tuple[str, str, str]] = []
    for raw in _V119_TSV.strip().splitlines():
        parts = raw.split("\t")
        if len(parts) != 3:
            raise ValueError(f"原创 v1.19 内容行格式错误：{raw!r}")
        out.append((parts[0].strip(), parts[1].strip(), parts[2].strip()))
    return out


CORE_V119_ENTRIES: List[Tuple[str, str, str]] = _parse()