"""v1.17 补词词性核定表（历法、国籍/语言、国家/城市、节日、称谓、感叹词）。

覆盖 v1.17 新增的 94 个事实性名称/常用感叹称谓词，以及 38 个原低置信度
且无词性样本；这些词若依赖后缀启发式会被误判（例如 Monday/January 被标成
形容词），因此逐词显式核定。
"""

from __future__ import annotations


def _build() -> dict[str, str]:
    table: dict[str, str] = {}
    groups = {
        "noun": (
            "monday tuesday wednesday thursday friday saturday sunday "
            "january february april june july september october november december "
            "china america britain england france germany japan korea russia italy spain india "
            "australia canada mexico brazil egypt greece netherlands sweden switzerland "
            "thailand vietnam singapore malaysia indonesia africa europe "
            "beijing shanghai london paris tokyo "
            "christmas thanksgiving halloween easter "
            "mr mrs ms dr madam"
        ),
        "adj": (
            "chinese american british french german japanese korean russian italian spanish "
            "indian australian canadian mexican brazilian egyptian greek dutch swedish swiss "
            "thai vietnamese singaporean malaysian indonesian african european asian"
        ),
        "interj": "thanks oh ah hmm oops ouch yay hooray",
    }
    # v1.17 低置信度样本（全部覆盖，避免“低置信且无词性”的双重不确定）。
    groups_extra = {
        "noun": (
            "airplane analyst backyard boyfriend comeback daylight dioxide favourite freshman "
            "girlfriend grandpa grandson healthcare lesbian mankind meantime mindset newborn "
            "nickname nominee personnel platinum podcast prophet shotgun startup sunlight "
            "sunshine treason vampire workout"
        ),
        "adj": "homemade interim offshore",
        "adv": "anytime sometime",
        "num": "trillion twelfth",
    }
    for mapping in (groups, groups_extra):
        for pos, text in mapping.items():
            for word in text.split():
                if word in table:
                    raise ValueError(f"补词词性重复：{word}")
                table[word] = pos
    return table


EXPLICIT_WORD_POS: dict[str, str] = _build()
