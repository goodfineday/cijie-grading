"""v1.18 全库词性复核修正表。

只收录可明确判断的高置信修正，优先修复 v1.17 抽查发现的规则误标：
- 短词后缀阈值导致的 awful/naive/waive/pious/lily/edible/usable/viable/
  liable/stable 等误判；
- -en 结尾一律判动词导致的 children/grandchildren/abdomen/allergen/
  oxygen/golden/barren 等误判；
- -ent 一律判形容词导致的 moment/cement 等误判。

该表不宣称覆盖全库所有多词性现象；多词性信息单独放入 POS_SECONDARY，
供资料生成与词性标注使用。
"""

from __future__ import annotations

from typing import Dict

POS_FIXES: Dict[str, str] = {
    # -en 结尾的名词/形容词/分词（原规则优先命中 VERB_SUFFIXES["en"]）
    "abdomen": "noun", "acumen": "noun", "allergen": "noun", "androgen": "noun",
    "antigen": "noun", "bracken": "noun", "canteen": "noun", "carcinogen": "noun",
    "children": "noun", "collagen": "noun", "denizen": "noun", "estrogen": "noun",
    "glycogen": "noun", "grandchildren": "noun", "hydrogen": "noun", "hyphen": "noun",
    "kindergarten": "noun", "kitten": "noun", "lichen": "noun", "linden": "noun",
    "mangosteen": "noun", "mitten": "noun", "nitrogen": "noun", "oxygen": "noun",
    "pathogen": "noun", "pigpen": "noun", "pollen": "noun", "specimen": "noun",
    "stamen": "noun", "warden": "noun", "woman": "noun", "women": "noun",
    "barren": "adj", "brazen": "adj", "crestfallen": "adj", "evergreen": "adj",
    "golden": "adj", "rotten": "adj", "uneven": "adj", "unbroken": "adj",
    "unseen": "adj", "woollen": "adj", "driven": "adj", "forbidden": "adj",
    "hidden": "adj", "mistaken": "adj",
    # 短词后缀阈值导致
    "awful": "adj", "naive": "adj", "pious": "adj", "edible": "adj",
    "usable": "adj", "viable": "adj", "liable": "adj", "stable": "adj",
    "waive": "verb", "lily": "noun", "pity": "noun", "moment": "noun",
    "cement": "noun", "lament": "verb", "shoot": "verb", "kill": "verb",
    # 高频多词性词的主词性校正
    "attack": "verb", "battle": "noun", "bar": "noun", "beer": "noun",
    "children": "noun", "cent": "noun", "eraser": "noun", "glasses": "noun",
    "grandma": "noun", "noodles": "noun", "rainy": "adj", "snowy": "adj",
    "windy": "adj",
}

# 高频多词性（主词性 + 次词性）；不改变主 pos 的既有用法，但让资料生成不再只有单标签。
POS_SECONDARY: Dict[str, str] = {
    "attack": "noun", "battle": "verb", "bar": "verb", "beer": "noun",
    "court": "verb", "credit": "verb", "design": "verb", "dream": "verb",
    "drink": "noun", "play": "noun", "run": "noun", "study": "verb",
    "work": "noun", "love": "noun", "help": "noun", "watch": "noun",
    "walk": "noun", "talk": "noun", "swim": "noun", "sing": "noun",
    "dance": "noun", "read": "noun", "write": "noun", "answer": "verb",
    "question": "verb", "change": "verb", "light": "adj", "right": "noun",
    "left": "noun", "kind": "noun", "hard": "adv", "fast": "adv",
    "clean": "verb", "close": "adj", "open": "adj", "free": "verb",
    "full": "adj", "long": "verb", "short": "adj", "high": "adv",
    "low": "adv", "new": "adj", "old": "adj", "good": "noun",
    "bad": "noun", "best": "adv", "better": "adv", "worse": "adv",
    "worst": "adv", "sound": "verb", "water": "verb", "fire": "verb",
    "book": "verb", "paper": "verb", "phone": "verb", "email": "verb",
    "test": "verb", "plan": "verb", "order": "verb", "record": "verb",
    "present": "noun", "produce": "noun", "object": "verb", "subject": "adj",
    "project": "verb", "contract": "verb", "address": "verb", "increase": "noun",
    "decrease": "noun", "permit": "noun", "progress": "verb", "focus": "noun",
}

# 词元映射（仅当目标词也在词库内才使用；避免 always→alway 之类误还原）
LEMMA_OVERRIDES: Dict[str, str] = {
    "children": "child", "men": "man", "women": "woman", "people": "person",
    "better": "good", "best": "good", "worse": "bad", "worst": "bad",
    "am": "be", "is": "be", "are": "be", "was": "be", "were": "be",
    "been": "be", "being": "be", "did": "do", "does": "do", "done": "do",
    "went": "go", "gone": "go", "saw": "see", "seen": "see",
    "made": "make", "gave": "give", "given": "give", "took": "take",
    "taken": "take", "came": "come", "found": "find", "thought": "think",
    "told": "tell", "became": "become", "felt": "feel", "brought": "bring",
    "began": "begin", "begun": "begin", "kept": "keep", "held": "hold",
    "wrote": "write", "written": "write", "stood": "stand", "heard": "hear",
    "meant": "mean", "met": "meet", "ran": "run", "paid": "pay",
    "sat": "sit", "spoke": "speak", "spoken": "speak", "led": "lead",
    "grew": "grow", "grown": "grow", "lost": "lose", "fell": "fall",
    "fallen": "fall", "sent": "send", "built": "build", "understood": "understand",
    "drew": "draw", "drawn": "draw", "broke": "break", "broken": "break",
    "spent": "spend", "rose": "rise", "risen": "rise", "drove": "drive",
    "driven": "drive", "bought": "buy", "wore": "wear", "worn": "wear",
    "chose": "choose", "chosen": "choose", "ate": "eat", "eaten": "eat",
    "drank": "drink", "drunk": "drink", "slept": "sleep", "swam": "swim",
    "swum": "swim", "threw": "throw", "thrown": "throw", "sang": "sing",
    "sung": "sing", "flew": "fly", "flown": "fly", "caught": "catch",
    "taught": "teach", "fought": "fight", "sought": "seek", "sold": "sell",
    "won": "win", "knew": "know", "known": "know", "lay": "lie", "lain": "lie",
    "lying": "lie", "laid": "lay", "died": "die", "dying": "die",
    "tied": "tie", "tying": "tie", "shot": "shoot", "woke": "wake",
    "woken": "wake", "rode": "ride", "ridden": "ride", "rang": "ring",
    "rung": "ring", "sank": "sink", "sunk": "sink", "stole": "steal",
    "stolen": "steal", "hid": "hide", "hidden": "hide", "bit": "bite",
    "bitten": "bite", "blew": "blow", "blown": "blow", "fed": "feed",
    "froze": "freeze", "frozen": "freeze",
}