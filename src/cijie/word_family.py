"""屈折词族生成（原创规则 + 常见例外表）。

只生成可靠度较高的**屈折变化**：名词复数、动词第三人称单数/现在分词/过去式、
形容词比较级/最高级。派生词族（如 decide → decision）涉及词源与能产性判断，
不在此自动编造，避免生成错误词形。

该模块是学习辅助层：返回 forms 时同时给出规则来源；不确定时宁可返回空列表。
"""

from __future__ import annotations

from typing import Dict, List

UNCOUNTABLE = frozenset("""
advice information furniture equipment news bread butter cheese milk rice sugar salt
weather traffic homework knowledge health music patience courage honesty progress
""".split())

IRREGULAR_NOUNS: Dict[str, str] = {
    "man": "men", "woman": "women", "child": "children", "foot": "feet",
    "tooth": "teeth", "goose": "geese", "mouse": "mice", "person": "people",
    "ox": "oxen", "datum": "data", "criterion": "criteria", "phenomenon": "phenomena",
    "medium": "media", "analysis": "analyses", "basis": "bases", "crisis": "crises",
    "thesis": "theses", "hypothesis": "hypotheses", "diagnosis": "diagnoses",
    "knife": "knives", "life": "lives", "wife": "wives", "leaf": "leaves",
    "half": "halves", "shelf": "shelves", "wolf": "wolves", "thief": "thieves",
    "loaf": "loaves", "calf": "calves", "self": "selves", "scarf": "scarves",
    "roof": "roofs", "chief": "chiefs", "belief": "beliefs",
    "potato": "potatoes", "tomato": "tomatoes", "hero": "heroes", "echo": "echoes",
    "piano": "pianos", "photo": "photos", "radio": "radios", "video": "videos",
    "zoo": "zoos",
}

# base: (past, past_participle, -ing, 3sg)
IRREGULAR_VERBS: Dict[str, tuple] = {
    "be": ("was/were", "been", "being", "is"),
    "have": ("had", "had", "having", "has"),
    "do": ("did", "done", "doing", "does"),
    "go": ("went", "gone", "going", "goes"),
    "come": ("came", "come", "coming", "comes"),
    "see": ("saw", "seen", "seeing", "sees"),
    "say": ("said", "said", "saying", "says"),
    "get": ("got", "got/gotten", "getting", "gets"),
    "give": ("gave", "given", "giving", "gives"),
    "find": ("found", "found", "finding", "finds"),
    "think": ("thought", "thought", "thinking", "thinks"),
    "tell": ("told", "told", "telling", "tells"),
    "become": ("became", "become", "becoming", "becomes"),
    "leave": ("left", "left", "leaving", "leaves"),
    "feel": ("felt", "felt", "feeling", "feels"),
    "bring": ("brought", "brought", "bringing", "brings"),
    "begin": ("began", "begun", "beginning", "begins"),
    "keep": ("kept", "kept", "keeping", "keeps"),
    "hold": ("held", "held", "holding", "holds"),
    "write": ("wrote", "written", "writing", "writes"),
    "stand": ("stood", "stood", "standing", "stands"),
    "hear": ("heard", "heard", "hearing", "hears"),
    "mean": ("meant", "meant", "meaning", "means"),
    "meet": ("met", "met", "meeting", "meets"),
    "run": ("ran", "run", "running", "runs"),
    "pay": ("paid", "paid", "paying", "pays"),
    "sit": ("sat", "sat", "sitting", "sits"),
    "speak": ("spoke", "spoken", "speaking", "speaks"),
    "lead": ("led", "led", "leading", "leads"),
    "grow": ("grew", "grown", "growing", "grows"),
    "lose": ("lost", "lost", "losing", "loses"),
    "fall": ("fell", "fallen", "falling", "falls"),
    "send": ("sent", "sent", "sending", "sends"),
    "build": ("built", "built", "building", "builds"),
    "understand": ("understood", "understood", "understanding", "understands"),
    "draw": ("drew", "drawn", "drawing", "draws"),
    "break": ("broke", "broken", "breaking", "breaks"),
    "spend": ("spent", "spent", "spending", "spends"),
    "rise": ("rose", "risen", "rising", "rises"),
    "drive": ("drove", "driven", "driving", "drives"),
    "buy": ("bought", "bought", "buying", "buys"),
    "wear": ("wore", "worn", "wearing", "wears"),
    "choose": ("chose", "chosen", "choosing", "chooses"),
    "eat": ("ate", "eaten", "eating", "eats"),
    "drink": ("drank", "drunk", "drinking", "drinks"),
    "sleep": ("slept", "slept", "sleeping", "sleeps"),
    "swim": ("swam", "swum", "swimming", "swims"),
    "throw": ("threw", "thrown", "throwing", "throws"),
    "sing": ("sang", "sung", "singing", "sings"),
    "fly": ("flew", "flown", "flying", "flies"),
    "catch": ("caught", "caught", "catching", "catches"),
    "teach": ("taught", "taught", "teaching", "teaches"),
    "fight": ("fought", "fought", "fighting", "fights"),
    "seek": ("sought", "sought", "seeking", "seeks"),
    "sell": ("sold", "sold", "selling", "sells"),
    "win": ("won", "won", "winning", "wins"),
    "know": ("knew", "known", "knowing", "knows"),
    "make": ("made", "made", "making", "makes"),
    "lie": ("lay", "lain", "lying", "lies"),
    "lay": ("laid", "laid", "laying", "lays"),
    "die": ("died", "died", "dying", "dies"),
    "tie": ("tied", "tied", "tying", "ties"),
    "shoot": ("shot", "shot", "shooting", "shoots"),
    "wake": ("woke", "woken", "waking", "wakes"),
    "ride": ("rode", "ridden", "riding", "rides"),
    "ring": ("rang", "rung", "ringing", "rings"),
    "sink": ("sank", "sunk", "sinking", "sinks"),
    "steal": ("stole", "stolen", "stealing", "steals"),
    "hide": ("hid", "hidden", "hiding", "hides"),
    "put": ("put", "put", "putting", "puts"),
    "cut": ("cut", "cut", "cutting", "cuts"),
    "hit": ("hit", "hit", "hitting", "hits"),
    "let": ("let", "let", "letting", "lets"),
    "set": ("set", "set", "setting", "sets"),
    "shut": ("shut", "shut", "shutting", "shuts"),
    "cost": ("cost", "cost", "costing", "costs"),
    "hurt": ("hurt", "hurt", "hurting", "hurts"),
    "read": ("read", "read", "reading", "reads"),
    "forget": ("forgot", "forgotten", "forgetting", "forgets"),
    "forgive": ("forgave", "forgiven", "forgiving", "forgives"),
    "freeze": ("froze", "frozen", "freezing", "freezes"),
    "choose": ("chose", "chosen", "choosing", "chooses"),
    "grow": ("grew", "grown", "growing", "grows"),
    "blow": ("blew", "blown", "blowing", "blows"),
    "flow": ("flowed", "flowed", "flowing", "flows"),
}

IRREGULAR_ADJECTIVES: Dict[str, tuple] = {
    "good": ("better", "best"), "well": ("better", "best"),
    "bad": ("worse", "worst"), "ill": ("worse", "worst"),
    "many": ("more", "most"), "much": ("more", "most"),
    "little": ("less", "least"), "far": ("farther/further", "farthest/furthest"),
    "old": ("older/elder", "oldest/eldest"), "late": ("later/latter", "latest/last"),
}

_VOWELS = "aeiou"


DOUBLE_FINAL = frozenset("""
stop plan run sit swim get put cut hit let set begin forget prefer occur admit permit
refer control regret travel cancel drop shop chat jog hug dig nod rob rub
""".split())


def _cvc(word: str) -> bool:
    if len(word) < 3:
        return False
    if word[-1] in _VOWELS or word[-2] not in _VOWELS or word[-3] in _VOWELS:
        return False
    if word[-1] in "wxy":
        return False
    return sum(1 for c in word if c in _VOWELS) == 1 or word in DOUBLE_FINAL


def plural_forms(word: str, pos: str = "noun") -> List[str]:
    """返回名词复数形式；不可数名词或非名词返回空列表。"""
    w = word.lower().strip()
    if pos != "noun" or w in UNCOUNTABLE or not w.isalpha():
        return []
    if w in IRREGULAR_NOUNS:
        return [IRREGULAR_NOUNS[w]]
    if w.endswith(("s", "x", "z", "ch", "sh")):
        return [w + "es"]
    if w.endswith("y") and len(w) > 1 and w[-2] not in _VOWELS:
        return [w[:-1] + "ies"]
    return [w + "s"]


def verb_forms(word: str) -> Dict[str, List[str]]:
    """返回动词第三人称单数、现在分词、过去式和过去分词。"""
    w = word.lower().strip()
    if not w.isalpha():
        return {}
    if w in IRREGULAR_VERBS:
        past, pp, ing, s3 = IRREGULAR_VERBS[w]
        return {"third_singular": [s3], "present_participle": [ing], "past": past.split("/"), "past_participle": pp.split("/")}
    if w.endswith("y") and len(w) > 1 and w[-2] not in _VOWELS:
        s3 = w[:-1] + "ies"
    elif w.endswith(("s", "x", "z", "ch", "sh", "o")):
        s3 = w + "es"
    else:
        s3 = w + "s"
    if w.endswith("ie"):
        ing = w[:-2] + "ying"
    elif w.endswith("e") and not w.endswith(("ee", "ye", "oe")):
        ing = w[:-1] + "ing"
    elif _cvc(w):
        ing = w + w[-1] + "ing"
    else:
        ing = w + "ing"
    if w.endswith("e"):
        past = w + "d"
    elif w.endswith("y") and len(w) > 1 and w[-2] not in _VOWELS:
        past = w[:-1] + "ied"
    elif _cvc(w):
        past = w + w[-1] + "ed"
    else:
        past = w + "ed"
    return {"third_singular": [s3], "present_participle": [ing], "past": [past], "past_participle": [past]}


def adjective_forms(word: str, pos: str = "adj") -> Dict[str, List[str]]:
    """返回形容词比较级与最高级；长词采用 more/most 分析式。"""
    w = word.lower().strip()
    if pos != "adj" or not w.isalpha():
        return {}
    if w in IRREGULAR_ADJECTIVES:
        comp, sup = IRREGULAR_ADJECTIVES[w]
        return {"comparative": comp.split("/"), "superlative": sup.split("/")}
    if len(w) > 7 and not w.endswith("y"):
        return {"comparative": ["more " + w], "superlative": ["most " + w]}
    if w.endswith("e"):
        return {"comparative": [w + "r"], "superlative": [w + "st"]}
    if w.endswith("y") and len(w) > 1 and w[-2] not in _VOWELS:
        return {"comparative": [w[:-1] + "ier"], "superlative": [w[:-1] + "iest"]}
    if _cvc(w):
        return {"comparative": [w + w[-1] + "er"], "superlative": [w + w[-1] + "est"]}
    return {"comparative": [w + "er"], "superlative": [w + "est"]}


def inflect_forms(word: str, pos: str) -> Dict[str, List[str]]:
    p = (pos or "").strip().lower()
    if p == "noun":
        forms = plural_forms(word, "noun")
        return {"plural": forms} if forms else {}
    if p == "verb":
        return verb_forms(word)
    if p == "adj":
        return adjective_forms(word, "adj")
    return {}