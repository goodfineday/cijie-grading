"""v1.66 语义与适龄性定点修复（AI 模拟教师复审发现）。

- ostler：旧时用语，明确标注“旧时用语”，例句放入“古老故事”语境降低突兀感；
- cistern：改为村庄储雨水的实用场景，避免阴森联想；
- excellently：替换被指“搭配略显生硬”的 handled the soup excellently；
- lapidary/cobble/federally/mocha/pueblo：AI 模拟双评抽检中发现的释义与例句义项不匹配或中文生硬，逐条修订。
"""

from __future__ import annotations

CORE_CONTENT_OVERRIDES_V166 = [
    {
        "word": "ostler",
        "meaning_zh": "马夫（旧时用语）",
        "example_original": "In the old story, the ostler fed the horses before sunrise.",
        "example_zh": "在那个古老的故事里，马夫在日出前喂马。",
    },
    {
        "word": "cistern",
        "meaning_zh": "蓄水池；储水箱",
        "example_original": "During the dry summer, the village saved rainwater in a stone cistern.",
        "example_zh": "干旱的夏天，村里把雨水储存在石砌蓄水池里。",
    },
    {
        "word": "excellently",
        "meaning_zh": "极好地；出色地",
        "example_original": "She performed excellently in the school play and won warm applause.",
        "example_zh": "她在校园剧中表演得非常出色，赢得了热烈掌声。",
    },
    {
        "word": "lapidary",
        "meaning_zh": "宝石匠；宝石加工的",
    },
    {
        "word": "cobble",
        "meaning_zh": "用圆石铺（路）；鹅卵石",
    },
    {
        "word": "federally",
        "meaning_zh": "由联邦政府（资助或管理）",
    },
    {
        "word": "mocha",
        "meaning_zh": "摩卡咖啡",
    },
    {
        "word": "pueblo",
        "meaning_zh": "普韦布洛（美洲原住民传统村落）",
    },
]