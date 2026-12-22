"""轻量英文词形还原（原创规则 + 常见不规则表）。

用途：文本画像、资料选词时把 ``likes / running / children`` 等词形映射回
词库中的原形。它不是完整形态学分析器，只覆盖 K12 高频屈折变化；不确定时
宁可保留原词，避免过度还原。
"""

from __future__ import annotations

from typing import List

IRREGULAR_LEMMAS = {
    # be / have / do
    "am": "be", "is": "be", "are": "be", "was": "be", "were": "be", "been": "be", "being": "be",
    "has": "have", "had": "have", "having": "have",
    "does": "do", "did": "do", "done": "do", "doing": "do",
    # 高频不规则名词复数
    "children": "child", "people": "person", "men": "man", "women": "woman",
    "mice": "mouse", "geese": "goose", "feet": "foot", "teeth": "tooth",
    "oxen": "ox", "lives": "life", "knives": "knife", "wives": "wife",
    "leaves": "leaf", "halves": "half", "wolves": "wolf", "shelves": "shelf",
    "thieves": "thief", "loaves": "loaf", "scarves": "scarf",
    # 高频不规则动词（过去式/过去分词）
    "went": "go", "gone": "go", "goes": "go",
    "took": "take", "taken": "take",
    "came": "come",
    "saw": "see", "seen": "see",
    "said": "say",
    "got": "get", "gotten": "get",
    "gave": "give", "given": "give",
    "found": "find",
    "thought": "think",
    "told": "tell",
    "became": "become",
    "left": "leave",
    "felt": "feel",
    "brought": "bring",
    "began": "begin", "begun": "begin",
    "kept": "keep",
    "held": "hold",
    "wrote": "write", "written": "write",
    "stood": "stand",
    "heard": "hear",
    "meant": "mean",
    "met": "meet",
    "ran": "run",
    "paid": "pay",
    "sat": "sit",
    "spoke": "speak", "spoken": "speak",
    "led": "lead",
    "grew": "grow", "grown": "grow",
    "lost": "lose",
    "fell": "fall", "fallen": "fall",
    "sent": "send",
    "built": "build",
    "understood": "understand",
    "drew": "draw", "drawn": "draw",
    "broke": "break", "broken": "break",
    "spent": "spend",
    "rose": "rise", "risen": "rise",
    "drove": "drive", "driven": "drive",
    "bought": "buy",
    "wore": "wear", "worn": "wear",
    "chose": "choose", "chosen": "choose",
    "ate": "eat", "eaten": "eat",
    "drank": "drink", "drunk": "drink",
    "slept": "sleep",
    "swam": "swim", "swum": "swim",
    "threw": "throw", "thrown": "throw",
    "sang": "sing", "sung": "sing",
    "flew": "fly", "flown": "fly",
    "caught": "catch",
    "taught": "teach",
    "fought": "fight",
    "sought": "seek",
    "sold": "sell",
    "won": "win",
    "knew": "know", "known": "know",
    "made": "make",
    "lay": "lie", "lain": "lie", "lying": "lie",
    "laid": "lay",
    "died": "die", "dying": "die",
    "tied": "tie", "tying": "tie",
    "shot": "shoot",
    "woke": "wake", "woken": "wake",
    "rode": "ride", "ridden": "ride",
    "rang": "ring", "rung": "ring",
    "sank": "sink", "sunk": "sink",
    "stole": "steal", "stolen": "steal",
    "hid": "hide", "hidden": "hide",
    "bit": "bite", "bitten": "bite",
    "blew": "blow", "blown": "blow",
    "fed": "feed",
    "froze": "freeze", "frozen": "freeze",
    # 原表遗漏的高频不规则变化
    "shown": "show", "showed": "show",
    "forgot": "forget", "forgotten": "forget",
    "stuck": "stick",
    "beaten": "beat",
    "dealt": "deal",
    "lit": "light",
    "hung": "hang",
    "torn": "tear", "tore": "tear",
    "fled": "flee",
    "shook": "shake", "shaken": "shake",
    "struck": "strike",
    "swept": "sweep",
    "burnt": "burn", "burned": "burn",
    "dug": "dig",
    "bred": "breed",
    "proven": "prove", "proved": "prove",
    "dreamt": "dream", "dreamed": "dream",
    "spelt": "spell", "spelled": "spell",
    "smelt": "smell", "smelled": "smell",
    "spilt": "spill", "spilled": "spill",
    "spoilt": "spoil", "spoiled": "spoil",
    "learnt": "learn", "learned": "learn",
    "leant": "lean", "leaned": "lean",
    "leapt": "leap", "leaped": "leap",
    "dwelt": "dwell",
    "crept": "creep",
    "knelt": "kneel",
    "wove": "weave", "woven": "weave",
    "sewn": "sew", "sowed": "sow", "sown": "sow",
    "sawn": "saw", "sawed": "saw",
    "strewn": "strew",
    "strode": "stride", "stridden": "stride",
    "strove": "strive", "striven": "strive",
    "swore": "swear", "sworn": "swear",
    "swollen": "swell", "swelled": "swell",
    "shrunk": "shrink", "shrank": "shrink",
    "sprang": "spring", "sprung": "spring",
    "stung": "sting",
    "stank": "stink", "stunk": "stink",
    "spun": "spin",
    "slid": "slide",
    "clung": "cling",
    "slung": "sling",
    "slunk": "slink",
    "snuck": "sneak", "sneaked": "sneak",
    "spat": "spit",
    "swung": "swing",
    "shone": "shine", "shined": "shine",
    "strove": "strive", "striven": "strive",
    "withdrawn": "withdraw", "withdrew": "withdraw",
    "withheld": "withhold",
    "withstood": "withstand",
    "undertaken": "undertake", "undertook": "undertake",
    "overtaken": "overtake", "overtook": "overtake",
    "overcame": "overcome",
    "overheard": "overhear",
    "oversaw": "oversee", "overseen": "oversee",
    "outgrew": "outgrow", "outgrown": "outgrow",
    "outran": "outrun",
    "outdid": "outdo", "outdone": "outdo",
    "misled": "mislead",
    "misunderstood": "misunderstand",
    "mistook": "mistake", "mistaken": "mistake",
    "rebuilt": "rebuild",
    "retold": "retell",
    "resold": "resell",
    "remade": "remake",
    "rewrote": "rewrite", "rewritten": "rewrite",
    "reran": "rerun",
    "repaid": "repay",
    "outsold": "outsell",
    "arose": "arise", "arisen": "arise",
    "awoke": "awake", "awoken": "awake",
    "bore": "bear", "borne": "bear",
    "mown": "mow", "mowed": "mow",
    "outshone": "outshine",
    "slain": "slay", "slew": "slay",
    # 高频不规则比较级/最高级
    "better": "good", "best": "good",
    "worse": "bad", "worst": "bad",
    "further": "far", "furthest": "far", "farther": "far", "farthest": "far",
}


# 常见「去 e 加 -ing/-ed」动词词干；只用于 lemma_form 的首选判断，
# 不参与 candidate_lemmas 的召回（candidate_lemmas 始终返回全部候选）。
_ING_E_BASES = frozenset(
    """
    make take come give have live love write drive ride use close move save care
    share hope smile dance change choose lose wake hide bite rise shake shine
    leave believe receive achieve create describe decide divide invite provide
    require suppose surprise taste waste hate bake race face place serve notice
    practice exercise manage imagine improve include increase introduce produce
    reduce refuse remove replace require revise survive translate house cause
    pause raise measure
    """.split()
)


def _regular_candidates(token: str) -> List[str]:
    out: List[str] = []
    if len(token) > 3 and token.endswith("ies"):
        out.append(token[:-3] + "y")
    if len(token) > 3 and token.endswith("ves"):
        out.extend([token[:-3] + "f", token[:-3] + "fe"])
    if len(token) > 3 and token.endswith("es"):
        out.append(token[:-2])
        out.append(token[:-1])
    if len(token) > 2 and token.endswith("s") and not token.endswith("ss"):
        out.append(token[:-1])
    if len(token) > 4 and token.endswith("ied"):
        out.append(token[:-3] + "y")
    if len(token) > 3 and token.endswith("ed"):
        out.append(token[:-1])  # liked -> like
        out.append(token[:-2])
        if len(token) > 4 and token[-3] == token[-4]:
            out.append(token[:-3])  # stopped -> stop
    if len(token) > 4 and token.endswith("ing"):
        base = token[:-3]
        out.append(base)
        out.append(base + "e")  # making -> make
        if len(base) > 2 and base[-1] == base[-2]:
            out.append(base[:-1])  # running -> run
    # 形容词/副词的规则比较级与最高级（仅用于候选召回，不直接改词）。
    if len(token) > 4 and token.endswith("ier"):
        out.append(token[:-3] + "y")  # earlier -> early
    if len(token) > 5 and token.endswith("iest"):
        out.append(token[:-4] + "y")  # earliest -> early
    if len(token) > 3 and token.endswith("er"):
        if len(token) > 4 and token[-3] == token[-4]:
            out.append(token[:-3])  # bigger -> big
        out.append(token[:-2])  # longer -> long
        out.append(token[:-1])  # larger -> large
    if len(token) > 4 and token.endswith("est"):
        if len(token) > 5 and token[-4] == token[-5]:
            out.append(token[:-4])  # biggest -> big
        out.append(token[:-3])  # longest -> long
        out.append(token[:-2])  # largest -> large
    # 去重且保持顺序
    seen = set()
    unique: List[str] = []
    for c in out:
        if c and c != token and c not in seen:
            seen.add(c)
            unique.append(c)
    return unique


def candidate_lemmas(token: str) -> List[str]:
    """返回可能的原形候选（不含原词本身，按优先级排序）。"""
    t = (token or "").strip().lower().replace("’", "'")
    if not t:
        return []
    cands: List[str] = []
    if t in IRREGULAR_LEMMAS:
        cands.append(IRREGULAR_LEMMAS[t])
    if t.endswith("'s"):
        base = t[:-2]
        if base:
            cands.append(IRREGULAR_LEMMAS.get(base, base))
    if t.endswith("s'"):
        base = t[:-2]
        if base:
            cands.append(IRREGULAR_LEMMAS.get(base, base))
    cands.extend(_regular_candidates(t))
    if t in IRREGULAR_LEMMAS and IRREGULAR_LEMMAS[t] not in cands:
        cands.insert(0, IRREGULAR_LEMMAS[t])
    seen = set()
    unique: List[str] = []
    for c in cands:
        if c and c != t and c not in seen:
            seen.add(c)
            unique.append(c)
    return unique


def lemma_form(token: str) -> str:
    """返回首选原形；没有把握时返回小写原词。"""
    t = (token or "").strip().lower().replace("’", "'")
    if not t:
        return t
    if t in IRREGULAR_LEMMAS:
        return IRREGULAR_LEMMAS[t]
    if t.endswith("'s") and len(t) > 2:
        return IRREGULAR_LEMMAS.get(t[:-2], t[:-2])
    for suffix in ("ies", "ied"):
        if len(t) > 3 and t.endswith(suffix):
            return t[:-3] + "y"
    if len(t) > 4 and t.endswith("ing"):
        base = t[:-3]
        if len(base) > 2 and base[-1] == base[-2]:
            return base[:-1]
        if base + "e" in _ING_E_BASES:
            return base + "e"
        return base
    if len(t) > 3 and t.endswith("ed"):
        base = t[:-2]
        if len(base) > 2 and base[-1] == base[-2]:
            return base[:-1]
        if base + "e" in _ING_E_BASES:
            return base + "e"
        return base
    if len(t) > 3 and t.endswith("es"):
        base = t[:-2]
        if base.endswith(("s", "x", "z", "ch", "sh")):
            return base
        # likes -> like 由下一行处理；boxes/watches 等去 es 更合理
        if base + "e" in _ING_E_BASES or t[:-1] in _ING_E_BASES:
            return t[:-1]
        return base
    if len(t) > 2 and t.endswith("s") and not t.endswith("ss"):
        return t[:-1]
    cands = candidate_lemmas(t)
    return cands[0] if cands else t