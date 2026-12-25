"""v1.63 核心内容质量修正（例句—词义匹配与译文对齐）。

只做定点修正，不新增或删除词条：
- buff：原释义“缓冲”与例句“擦亮”不匹配，改为“擦亮；爱好者”；
- dislike / maroon：原例句语境不自然，改写为贴近学生生活、能体现词义的句子；
- cubit / clatter：修正不地道或时态不自然的例句，使其与已撰写的原创译文一致。

所有内容仍为 AI 辅助原创，synthetic=true / human_review=false。
"""

from __future__ import annotations

from typing import Any, Dict, List

CORE_CONTENT_OVERRIDES_V163: List[Dict[str, Any]] = [
    {
        "word": "buff",
        "meaning_zh": "擦亮；爱好者",
        "example_original": "A soft cloth can buff the shoe.",
        "example_zh": "一块软布能把鞋擦亮。",
        "reason": "词义与例句匹配（擦亮义）",
    },
    {
        "word": "dislike",
        "example_original": "The child showed a clear dislike of cold rain.",
        "example_zh": "这个孩子明显不喜欢冷雨。",
        "reason": "原句语境不自然，改写为清晰的名词用法",
    },
    {
        "word": "maroon",
        "example_original": "The team wore maroon shirts for the final.",
        "example_zh": "这支球队在决赛中穿了栗色球衣。",
        "reason": "原句搭配不自然，改写为颜色义的自然语境",
    },
    {
        "word": "cubit",
        "example_original": "One cubit was the length from the elbow to the fingertip.",
        "example_zh": "一腕尺是从手肘到指尖的长度。",
        "reason": "原句量词用法不地道，改写为定义式例句",
    },
    {
        "word": "clatter",
        "example_original": "The wooden blocks clattered onto the floor.",
        "example_zh": "木块哗啦啦地掉到了地板上。",
        "reason": "时态与语境更自然",
    },
]