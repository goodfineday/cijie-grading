"""v1.18 基础词补缺的原创释义与例句（8 条）。"""

from __future__ import annotations

from typing import List, Tuple

_V118_TSV = """
cent\t分；美分\tI found a shiny cent under the bench.
eraser\t橡皮\tThe eraser rubbed out the small mistake.
glasses\t眼镜\tMy glasses help me read the small words.
grandma\t奶奶；外婆\tGrandma bakes a warm loaf on Sundays.
noodles\t面条\tWe cooked noodles with fresh vegetables.
rainy\t下雨的；多雨的\tIt was a rainy morning, so we stayed inside.
snowy\t下雪的；多雪的\tThe snowy path looked quiet and white.
windy\t有风的；多风的\tA windy afternoon carried our kite high.
"""


def _parse() -> List[Tuple[str, str, str]]:
    out: List[Tuple[str, str, str]] = []
    for raw in _V118_TSV.strip().splitlines():
        parts = raw.split("\t")
        if len(parts) != 3:
            raise ValueError(f"原创 v1.18 内容行格式错误：{raw!r}")
        out.append((parts[0].strip(), parts[1].strip(), parts[2].strip()))
    return out


CORE_V118_ENTRIES: List[Tuple[str, str, str]] = _parse()