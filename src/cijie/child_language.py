"""儿童语言适龄层（Child-Language Suitability, CLS-1.0）。

v1.18 新增。GAI 衡量“这个词有多难”，但仅靠 GAI 排序会把 access、debt、
beer 这类高频成人词推入 G1。本模块提供一个**原创建构的儿童语义场与
适龄代理**，只用于 G1/G2 的候选池与排序，不改变 CJI 的难度定义，也不
复制任何教材目录、课标词表或教材单元。

设计原则：
1. 基础语义场优先：颜色、数字、家庭、动物、食物、身体、学校、玩具、
   天气、衣物、动作、常用形容词、星期月份、礼貌用语；
2. 内容敏感词一律不进入儿童池；
3. 主题 + 具象度 + 词频 + 词长 + 词性作为可解释代理；
4. 每个词输出 tier 与 reasons，便于复核，不假装是人工评级。
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, Mapping

from .child_extension_v136 import GRADE34_EXTENSION

# 第一层：低龄启蒙最核心的词（尽量覆盖儿童早期交流的高频概念）
EARLY_CORE_WORDS = frozenset(
    """
    red blue green yellow black white brown pink orange purple grey gray
    one two three four five six seven eight nine ten
    mother father mom mum dad sister brother grandma grandpa grandmother grandfather
    family baby boy girl child friend
    cat dog bird fish pig duck cow sheep horse monkey panda rabbit tiger lion elephant
    bear mouse frog bee ant chicken
    apple banana orange egg rice bread cake juice milk water meat noodle noodles
    soup tea fruit vegetable candy biscuit chocolate
    head hand eye ear nose mouth leg arm foot face hair body tooth
    school teacher student pen pencil book bag chair desk window door room classroom
    eraser ruler schoolbag blackboard
    home house bed table lamp clock toy ball kite doll bike car bus train plane boat
    shirt dress skirt coat hat shoe sock trousers glasses
    sun moon star sky rain snow wind cloud tree flower grass river mountain sea
    hello hi bye goodbye please thanks thank you sorry yes no okay
    day night morning afternoon evening week month year today tomorrow yesterday
    happy sad angry afraid tired hungry thirsty
    big small long short old new hot cold warm cool good bad nice kind
    fast slow easy hard clean dirty quiet loud beautiful tall thin young strong
    be do get go come have make play read write draw sing dance jump swim run walk
    eat drink sleep open close listen speak help clean wash look see watch want
    like love need put take give find think know show tell ask say
    """.split()
)

# 第二层：小学阶段常见的扩展儿童词（仍以具体、可画、可演、可体验为主）
CHILD_CORE_WORDS = EARLY_CORE_WORDS | frozenset(
    """
    eleven twelve twenty thirty forty fifty sixty seventy eighty ninety hundred
    aunt uncle cousin son daughter grandparents parent parents
    goat deer fox owl butterfly spider snake turtle penguin giraffe kangaroo dolphin
    whale shark crab octopus
    grape pear peach strawberry watermelon lemon mango tomato potato carrot bean
    cheese butter jam burger sandwich pizza hotdog milk tea coffee
    rice soup salad dessert
    shoulder finger knee toe neck cheek chin back stomach heart
    classroom lesson homework paper notebook crayon paint brush glue scissors
    library playground gym office toilet bathroom bedroom kitchen livingroom garden
    park zoo farm shop store market supermarket hospital station airport museum
    restaurant bank post office street road corner busstop
    coat jacket sweater pants shorts jeans pocket button scarf glove shoes
    spring summer autumn winter season weather sunny rainy cloudy windy snowy
    Monday Tuesday Wednesday Thursday Friday Saturday Sunday
    January February March April May June July August September October November December
    morning noon afternoon evening night weekend holiday birthday
    father mother sister brother baby family friend
    open closed start stop begin finish try choose remember forget understand
    bring carry climb cook cut drink drive fall feel fly grow hear hold keep
    laugh learn leave live look make meet move need nurse paint pass pay
    pick plant pull push ride ring rise sail sell send shake shine shout
    show sing sit sleep smile stand stay study swim take talk teach tell
    think throw touch turn understand use visit wait wake walk want wash
    watch wave wear win work write
    afraid angry beautiful brave careful cheerful clean clear clever close
    cloudy cold cool cruel cute dangerous dark dear deep different dirty dry
    early easy empty expensive famous far fast fat fine hot hungry important
    kind large late lazy light little long loud lovely low lucky modern
    new nice noisy old open polite poor pretty quick quiet rich right safe
    sad short slow small soft special strong sweet tall thick thin thirsty
    tidy tiny tired true ugly warm weak wet wide young
    ball bat bike boat book box bus car card cat chair clock cup desk doll door
    drum duck egg fan fish flower frog game garden gift glass hat house kite
    lamp map mat milk monkey moon nest nose orange pen pencil picture pig plane
    plate rabbit rain ring river robot ruler sea ship shoe sky sock sofa spoon
    star sun table tail tea tiger toy train tree truck umbrella watch water
    window wing wood
    """.split()
)

# v1.36：统一小写，修复 Monday/January 等首字母大写词无法命中小写词条的问题。
EARLY_CORE_WORDS = frozenset(w.lower() for w in EARLY_CORE_WORDS)
CHILD_CORE_WORDS = frozenset(w.lower() for w in CHILD_CORE_WORDS)

# 适合儿童的主题（主题名来自 themes.py；不把 work/law/politics 等放入）
CHILD_THEMES = frozenset(
    {
        "family",
        "food",
        "animals",
        "clothing",
        "sports",
        "music",
        "weather",
        "time",
        "math",
        "communication",
        "housing",
        "arts",
        "nature",
    }
)

# 主题本身偏儿童、但仍混入少量成人/抽象概念的词，显式排除。
CHILD_EXCLUDE_WORDS = frozenset(
    """
    adult bacteria disease disorder cancer virus pill dose symptom therapy diagnosis
    surgery patient anatomy artery cell digestive circulatory nervous tissue organ
    ballot election parliament senate congress government president minister
    backlash baseline bias bulk commodity crisis debate debut decade dean degree
    diploma draft estate formula gender gene handicap headline heritage ideology
    implication incentive income index inequality inflation initiative innovation
    institution insurance intellectual interior intervention investigation judicial
    jurisdiction labor legislation legitimate liberal license literally mechanism
    median medium mental merger methodology minimum ministry minority mode monitor
    mortgage motive multiple municipal mutual narrative negative neglect negotiate
    neutral norm notion objective obligation obstacle occupation offense offset
    ongoing option orientation outcome overall oversee panel paradigm parameter
    participation particle partly passion passive patent pathway perception
    permanent permit perspective phase phenomenon philosophy pilot pitch platform
    plead plot poll portion pose positive possess potential practitioner precise
    predict preliminary premise prescribe preserve previous primary principal
    principle prior priority procedure proceed process professional prohibit
    projection promote proportion proposal prospect protocol psychology publication
    pursue qualitative quote racial radical random range ratio rational reaction
    realm reasonable recession recognition recommend recovery recruit reduce refer
    reference reform regard regime region register regulate reject relate relative
    release relevant reliable relief religion reluctant rely remark remote remove
    render repair repeat replace represent reproduce reputation require research
    resemble reserve resident resist resolve resource respond restore restrict
    retain retire retreat reveal revenue reverse review revise revolution reward
    rhythm rigid risk ritual routine rural sample scenario scheme scholar
    behalf deadline disgrace firearm gasoline landlord lease linear lineup
    loser meantime midfield overtime pipeline pointer market deadline
    """.split()
)

CHILD_EXCLUDE_WORDS = frozenset(w.lower() for w in CHILD_EXCLUDE_WORDS)

# 对儿童明显不合适的主题（作为负向信号；敏感词仍由 content_flag 硬过滤）
ADULT_THEMES = frozenset(
    {
        "work",
        "law",
        "politics",
        "economy",
        "business",
        "military",
        "philosophy",
        "psychology",
        "religion",
        "history",
        "science",
        "technology",
    }
)

_ABSTRACT_SUFFIXES = (
    "ation", "ition", "sion", "tion", "ment", "ness", "ity", "ance", "ence",
    "ism", "ist", "ology", "graphy", "ability", "ibility", "ship", "hood", "dom",
)

_CHILD_POS = frozenset({"noun", "verb", "adj", "adv", "num", "art", "pron", "prep", "conj", "det", "aux", "modal", "interj"})


def _f(row: Mapping[str, Any], key: str, default: float = 3.0) -> float:
    try:
        text = str(row.get(key, "")).strip()
        return float(text) if text else default
    except (TypeError, ValueError):
        return default


def child_suitability(row: Mapping[str, Any]) -> Dict[str, Any]:
    """返回儿童适龄代理结果：eligible / tier / score / reasons。"""
    word = str(row.get("word", "")).strip().lower()
    theme = str(row.get("theme", "")).strip().lower() or "general"
    pos = str(row.get("pos", "")).strip().lower()
    flag = str(row.get("content_flag", "none")).strip().lower() or "none"
    concreteness = _f(row, "concreteness", 3.0)
    zipf = _f(row, "zipf", 3.0)
    # v1.32：词频证据不充分（形态回退/缺失）时，不凭弱先验把词推入低龄儿童池。
    evidence = str(row.get("frequency_evidence", "")).strip().lower()
    freq_reliable = evidence in ("", "corpus_measured", "supplemental_corpus")

    reasons = []
    if flag in {"high", "medium"}:
        return {"eligible": False, "tier": 9, "score": -1.0, "reasons": [f"content_flag={flag}"]}
    if word in CHILD_EXCLUDE_WORDS:
        return {"eligible": False, "tier": 9, "score": -1.0, "reasons": ["adult_concept_excluded"]}
    if pos not in _CHILD_POS:
        return {"eligible": False, "tier": 9, "score": -1.0, "reasons": [f"pos={pos or 'missing'}"]}

    early = word in EARLY_CORE_WORDS
    core = word in CHILD_CORE_WORDS
    ext = word in GRADE34_EXTENSION
    themed = theme in CHILD_THEMES
    adult_theme = theme in ADULT_THEMES
    abstractish = any(word.endswith(s) and len(word) - len(s) >= 3 for s in _ABSTRACT_SUFFIXES)

    if early:
        tier = 0
        reasons.append("early_core")
    elif core:
        tier = 1
        reasons.append("child_core")
    elif ext:
        # v1.36：原创 3–4 年级主题扩展词，仅补足儿童池；仍受上面的
        # content_flag / 成人词 / 词性硬过滤约束。
        tier = 2
        reasons.append("grade34_curated_extension")
    elif themed and concreteness >= 3.5 and zipf >= 3.6 and freq_reliable:
        tier = 2
        reasons.append("child_theme")
    elif (not adult_theme) and concreteness >= 4.0 and zipf >= 4.2 and len(word) <= 7 and freq_reliable:
        tier = 3
        reasons.append("concrete_high_freq")
    else:
        return {
            "eligible": False,
            "tier": 9,
            "score": -1.0,
            "reasons": ["not_child_eligible"],
        }

    score = 0.0
    if early:
        score += 1.0
    elif core:
        score += 0.65
    elif themed:
        score += 0.30
    else:
        score += 0.10
    if themed:
        score += 0.20
    if concreteness >= 4.0:
        score += 0.25
    elif concreteness >= 3.0:
        score += 0.10
    else:
        score -= 0.25
        reasons.append("low_concreteness")
    if zipf >= 4.5:
        score += 0.20
    elif zipf >= 3.8:
        score += 0.10
    if 3 <= len(word) <= 7:
        score += 0.10
    elif len(word) >= 10:
        score -= 0.20
        reasons.append("long_word")
    if adult_theme:
        score -= 0.35
        reasons.append(f"adult_theme:{theme}")
    if abstractish:
        score -= 0.30
        reasons.append("abstract_suffix")
    if pos == "noun":
        score += 0.05
    elif pos in {"verb", "adj"}:
        score += 0.08
    return {"eligible": True, "tier": tier, "score": round(score, 4), "reasons": reasons}


def is_child_eligible(row: Mapping[str, Any]) -> bool:
    return bool(child_suitability(row)["eligible"])


def child_pool(rows: Iterable[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """返回带 child_* 字段的儿童候选池（按 tier, score 降序, gai 升序）。"""
    out: list[dict[str, Any]] = []
    for r in rows:
        info = child_suitability(r)
        if not info["eligible"]:
            continue
        d = dict(r)
        d["child_tier"] = info["tier"]
        d["child_score"] = info["score"]
        d["child_reasons"] = ",".join(info["reasons"])
        out.append(d)
    out.sort(
        key=lambda r: (
            int(r.get("child_tier", 9)),
            -float(r.get("child_score", 0.0)),
            float(r.get("gai", 100.0)),
            -_f(r, "zipf", 0.0),
            str(r.get("word", "")),
        )
    )
    return out