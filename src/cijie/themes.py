"""原创主题标签（轻量、可扩展，v1.15 扩充至 22 个主题）。

只用于学习资料选词和展示，不是完整语义分类体系；未命中的词归为 ``general``。
每个主题词集均为本项目按通用英语学习主题原创整理，不来自任何教材单元或考纲词表。
"""

from __future__ import annotations

from typing import Dict, FrozenSet

_RAW: Dict[str, str] = {
    "family": """
        mother father parent sister brother family home baby child son daughter
        grandmother grandfather aunt uncle cousin husband wife relative neighbor
        neighbour parents grandma grandpa twin nephew niece adult teenager
    """,
    "school": """
        school teacher student classroom lesson book pen pencil desk chair
        homework exam test grade subject library study learn read write paper
        ruler eraser blackboard bag schoolbag uniform campus classmate principal
        headmaster college university academy course term semester
    """,
    "food": """
        apple bread rice milk water egg meat fruit vegetable cake sugar salt soup
        noodle breakfast lunch dinner hungry thirsty cook kitchen restaurant menu
        order dish meal snack candy chocolate coffee tea juice cheese butter jam
        banana orange pear grape peach strawberry potato tomato carrot onion bean
        fish chicken beef pork sandwich hamburger pizza salad dessert
    """,
    "animals": """
        cat dog bird fish horse tiger lion elephant monkey rabbit panda snake sheep
        cow duck chicken animal insect butterfly bee ant spider whale dolphin shark
        bear wolf fox deer mouse frog turtle penguin owl eagle parrot camel goat pig
        pet wild zoo farm
    """,
    "nature": """
        tree flower grass river mountain sea sun moon star sky cloud rain snow wind
        forest lake island earth weather season spring summer autumn winter storm
        thunder rainbow sunshine wave beach desert valley hill field plant leaf
        seed stone rock sand ice fire air light water soil
    """,
    "body": """
        head hand foot eye ear nose mouth face arm leg finger hair heart tooth
        shoulder knee back body health neck lip tongue cheek chin forehead skin
        bone brain stomach lung liver blood muscle wrist ankle elbow thumb
    """,
    "travel": """
        bus train car plane ship bike station ticket airport hotel map road
        street travel journey trip visit city country tour tourist luggage passport
        guide sightseeing destination bridge tunnel highway subway taxi boat
    """,
    "technology": """
        computer phone internet email robot screen keyboard software hardware
        network data program digital machine engine electricity battery screen
        video camera laptop tablet app website online download upload password
        account device technology engineer invention science
    """,
    "emotions": """
        happy sad angry afraid love fear joy hope worry proud lonely excited calm
        nervous surprised kind feeling emotion smile laugh cry tears anger sadness
        pleasure comfort brave courage shy confidence mood jealous sorry
    """,
    "work": """
        job office doctor nurse farmer worker engineer teacher manager company
        factory business meeting project salary career work boss employee employer
        staff team customer service product market trade sale factory tool
    """,
    "science": """
        science experiment energy atom cell gravity molecule biology chemistry
        physics research theory evidence system process laboratory lab scientist
        data observe observation hypothesis microscope telescope planet universe
        matter element oxygen carbon electricity magnet force sound light heat
    """,
    "society": """
        city country law government citizen community culture society public policy
        economy history tradition value rule right duty responsibility society
        population family neighborhood volunteer charity organization
    """,
    "sports": """
        sport sports ball football basketball tennis volleyball baseball golf
        swim swimming race run running jump team player coach match game win lose
        score goal exercise gym stadium athlete champion medal practice training
        bike ride skate ski climb dance
    """,
    "arts": """
        art artist paint painting draw drawing color colour shape line design craft
        museum gallery sculpture portrait photo photograph camera film movie theater
        theatre drama stage act actor actress dance music song
    """,
    "music": """
        music song sing singer band piano guitar violin drum flute concert radio
        record album melody rhythm sound voice listen instrument
    """,
    "health": """
        health healthy illness sick disease pain ache hurt medicine doctor nurse
        hospital clinic exercise sleep rest diet nutrition vitamin injury wound fever
        cough cold medicine pill treatment patient
    """,
    "shopping": """
        shop store buy sell price cost cheap expensive money cash card wallet market
        mall customer pay change receipt sale discount order product goods basket
        shopping purchase
    """,
    "environment": """
        environment pollution recycle reuse waste litter clean green forest tree plant
        earth planet climate weather energy solar wind water air protect conservation
        nature resource
    """,
    "geography": """
        map globe world country city town village river mountain sea ocean lake
        island desert forest north south east west capital continent region area
        valley coast border
    """,
    "history": """
        history ancient modern past century king queen empire revolution discover
        discovery invent invention explorer pioneer tradition culture trade custom
        museum monument
    """,
    "education": """
        school college university student teacher class lesson course subject study
        learn teach exam test grade degree knowledge skill homework library campus
        education training
    """,
    "law": """
        law legal court judge lawyer police crime rule right duty justice fair trial
        witness evidence contract prison arrest guilty
    """,
    "business": """
        business company firm office manager worker employee employer market trade
        sale buy sell profit loss invest investment bank money finance budget cost
        price customer product service contract meeting project
    """,
    "media": """
        media news newspaper magazine report reporter interview television tv radio
        internet website social post message video channel program broadcast press
        article story
    """,
    "clothing": """
        clothes clothing shirt dress coat jacket trousers pants skirt hat shoe shoes
        sock glove scarf uniform wear pocket button cloth cotton silk
    """,
    "communication": """
        language word letter sentence story speak talk say tell ask answer listen
        hear read write translate message conversation dialogue discuss speech
    """,
    "time": """
        time hour minute second day week month year today tomorrow yesterday morning
        afternoon evening night season spring summer autumn winter calendar clock
        date weekend
    """,
    "math": """
        number count add subtract plus minus equal half double math mathematics total
        sum average measure size shape angle line point
    """,
}

THEME_WORDS: Dict[str, FrozenSet[str]] = {
    theme: frozenset(text.split()) for theme, text in _RAW.items()
}


def _inflection_bases(word: str) -> list[str]:
    out: list[str] = []
    if len(word) > 3 and word.endswith("ies"):
        out.append(word[:-3] + "y")
    if len(word) > 3 and word.endswith("es"):
        out.extend([word[:-2], word[:-1]])
    if len(word) > 2 and word.endswith("s") and not word.endswith("ss"):
        out.append(word[:-1])
    if len(word) > 4 and word.endswith("ing"):
        base = word[:-3]
        out.append(base)
        if len(base) > 2 and base[-1] == base[-2]:
            out.append(base[:-1])
        out.append(base + "e")
    if len(word) > 3 and word.endswith("ed"):
        base = word[:-2]
        out.append(base)
        if len(base) > 2 and base[-1] == base[-2]:
            out.append(base[:-1])
        out.append(base + "e")
    for suffix in ("er", "or", "ist", "ian", "ness", "ment", "ly"):
        if len(word) > len(suffix) + 2 and word.endswith(suffix):
            out.append(word[: -len(suffix)])
    return [b for b in out if b and b != word]


def theme_for_word(word: str) -> str:
    """返回单词所属主题；未命中返回 ``general``。

    先精确匹配主题种子词，再用轻量屈折/派生还原与复合词包含关系扩展；
    这仍是种子启发式，不是完整语义分类器。
    """
    w = (word or "").strip().lower()
    if not w:
        return "general"
    for theme, words in THEME_WORDS.items():
        if w in words:
            return theme
    for base in _inflection_bases(w):
        for theme, words in THEME_WORDS.items():
            if base in words:
                return theme
    # 复合词：先看后缀（football→ball），再看前缀（schoolbag→school）。
    if len(w) >= 6:
        for mode in ("suffix", "prefix"):
            best_theme = None
            best_len = 0
            for theme, words in THEME_WORDS.items():
                for seed in words:
                    if len(seed) < 4 or seed == w:
                        continue
                    hit = w.endswith(seed) if mode == "suffix" else w.startswith(seed)
                    if hit and len(seed) > best_len:
                        best_theme = theme
                        best_len = len(seed)
            if best_theme:
                return best_theme
    return "general"


def theme_counts(words) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for w in words:
        t = theme_for_word(w)
        counts[t] = counts.get(t, 0) + 1
    return counts