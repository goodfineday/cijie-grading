"""v1.20 词性误标复核：修复 -y / -ent / -ant / -ing 等形态规则把名词误判为形容词/动词的高频词。

本表为 AI 模拟人工逐词核定的单一主词性；只覆盖高置信、常见词，不声称穷尽全部屈折/多词性。
"""

from __future__ import annotations

from typing import Dict

# 全部为高置信单一主词性修正；避免占位符，直接显式映射。
POS_FIXES_V120: Dict[str, str] = {
    # --- G1/G2 ---
    "elephant": "noun", "parent": "noun",
    # --- 常见名词：-y / -ent / -ant / -ing 被形态规则误判 ---
    "academy": "noun", "accident": "noun", "accountant": "noun", "alley": "noun",
    "anatomy": "noun", "applicant": "noun", "array": "noun", "artillery": "noun",
    "assistant": "noun", "attorney": "noun", "abbey": "noun", "berry": "noun",
    "buddy": "noun", "bunny": "noun", "cavalry": "noun", "cemetery": "noun",
    "cherry": "noun", "client": "noun", "colony": "noun", "comedy": "noun",
    "consent": "noun", "consultant": "noun", "content": "noun", "controversy": "noun",
    "courtesy": "noun", "cowboy": "noun", "curry": "noun", "custody": "noun",
    "dairy": "noun", "destiny": "noun", "directory": "noun", "embassy": "noun",
    "envy": "noun", "extent": "noun", "fairy": "noun", "fantasy": "noun",
    "ferry": "noun", "fury": "noun", "glory": "noun", "grocery": "noun",
    "harmony": "noun", "hobby": "noun", "hockey": "noun", "honey": "noun",
    "imagery": "noun", "immigrant": "noun", "incident": "noun", "infantry": "noun",
    "inhabitant": "noun", "inquiry": "noun", "intent": "noun", "inventory": "noun",
    "irony": "noun", "ivory": "noun", "jersey": "noun", "judiciary": "noun",
    "jury": "noun", "kidney": "noun", "laundry": "noun", "levy": "noun",
    "lieutenant": "noun", "lobby": "noun", "lottery": "noun", "luxury": "noun",
    "machinery": "noun", "melody": "noun", "merchant": "noun", "mercury": "noun",
    "ministry": "noun", "misery": "noun", "missionary": "noun", "nursery": "noun",
    "opponent": "noun", "participant": "noun", "patent": "noun", "patient": "noun",
    "peasant": "noun", "penny": "noun", "philosophy": "noun", "poetry": "noun",
    "pony": "noun", "prey": "noun", "puppy": "noun", "recovery": "noun",
    "relay": "noun", "remedy": "noun", "resident": "noun", "robbery": "noun",
    "rugby": "noun", "sanctuary": "noun", "servant": "noun", "subsidiary": "noun",
    "surgery": "noun", "survey": "noun", "sympathy": "noun", "talent": "noun",
    "teddy": "noun", "tenant": "noun", "territory": "noun", "therapy": "noun",
    "tragedy": "noun", "tray": "noun", "treasury": "noun", "trophy": "noun",
    "turkey": "noun", "valley": "noun", "warrant": "noun",
    # --- -ing 名词（此前被 endswith('ing') 判为动词）---
    "writing": "noun", "opening": "noun", "ending": "noun", "finding": "noun",
    "hearing": "noun", "learning": "noun", "teaching": "noun", "thinking": "noun",
    "farming": "noun", "landing": "noun", "parking": "noun", "driving": "noun",
    "living": "noun",
    # --- 常见 -y 动词（此前被 endswith('y') 判为形容词）---
    "marry": "verb", "pray": "verb", "delay": "verb", "spray": "verb",
    "obey": "verb", "satisfy": "verb", "verify": "verb", "occupy": "verb",
    "modify": "verb", "purify": "verb", "notify": "verb", "portray": "verb",
    "betray": "verb", "defy": "verb", "rely": "verb", "reply": "verb",
    "apply": "verb", "deny": "verb", "vary": "verb", "hurry": "verb",
    # --- 其他高频修正 ---
    "president": "noun", "gay": "adj", "according": "prep", "display": "noun",
}