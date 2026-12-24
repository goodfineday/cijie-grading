"""G1 小学低段核心词词性人工复核层（v1.17）。

覆盖当前 G1 的全部 400 个核心词，按本项目原创例句与首个中文义项核定
「首要词性」。多词性词仍可能有其他常见词性，这里只固定一个主词性，
以便生成初级学习资料时避免把 ago/clean/cut/go 等词误标为名词。

本表由项目独立整理，不来自任何教材、词典或商业词表。
"""

from __future__ import annotations

CORE_G1_POS: dict[str, str] = {}


def _add(pos: str, text: str) -> None:
    for word in text.split():
        if word in CORE_G1_POS:
            raise ValueError(f"G1 词性表重复词：{word} ({CORE_G1_POS[word]} / {pos})")
        CORE_G1_POS[word] = pos


_add("art", "a an the")
_add("prep", "as at by for from in of on to with")
_add("conj", "and but if or so when")
_add(
    "pron",
    "he her him his i it its me my our she they us we who what you your",
)
_add("det", "all less more no that this")
_add("aux", "are be had has have is was were")
_add("modal", "can will")
_add("num", "first five four one second six third three two")
_add("interj", "ah hi oh ok thanks wow yeah")
_add("noun", "april canada china dr europe france india japan june london mr mrs ms paris")
_add("adv", "ago ahead least not out up")
_add(
    "adj",
    "bad best big clean clear dear due far french free full good great high ill "
    "kind large last left long lost low male new next old online only own "
    "quick rare right same sure super worth",
)
_add(
    "verb",
    "aid bet check close cost cut do fall felt fix focus gain get guess hit "
    "hold hope know lead like love make miss need pass pick post press push "
    "rise say see share shut start stop thank use visit vote walk want work",
)
_add(
    "noun",
    "act action air album answer area arm art bag ball band bank bar base "
    "beach bed bill bit board book box break bus car card care case cash cat "
    "cause cell center chance change chief child church class club coach code "
    "couple course court cup dad data date day deal dog drop earth east end "
    "event eye face fact fan father field film fire fish food foot force form "
    "friend front fun fund future game gas girl goal gold ground group hair "
    "half hall hand head health heart heat hill home hour house human idea "
    "issue job kid lake law league leg level life light line link list lord "
    "loss lot luck man map march market mass match matter means media men "
    "middle mind model mom month mother movie music name net news night north "
    "note number oil order pain paper park part peace people period person "
    "phone photo piece place plan point pop power race range rate reason "
    "record report rest risk river road rock role room rose rule sale saw "
    "scene school sea season seat self sense series set ship shop side sign "
    "sir site size skin son song sort soul sound source south space spot "
    "staff star state step store street stuff style summer sun table talk tax "
    "tea team term test text time title top tour town track trade train tree "
    "trip truth tv type union unit value van video view wall watch water way "
    "web week west wife wind wish woman women word world year",
)

# v1.17 补词与词性修正后进入 G1 的常用词（与原 400 词合并为完整 G1 首要词性表）。
_add("prep", "about off")
_add("conj", "than")
_add("pron", "their them which")
_add("det", "any much some")
_add("adj", "young")
_add("aux", "am been did")
_add("modal", "cannot may would")
_add("num", "eight nine seven ten")
_add("adv", "how just now")
_add(
    "adj",
    "extra fake female flat grand hard late mid nice prime raw red sweet true "
    "weird wet white wild worse worst hot",
)
_add(
    "verb",
    "ban cast charge come dance draw find give go kick let look mix open pack "
    "put return review rid roll support take think tie trump wake waste",
)
_add(
    "noun",
    "centre hip leader mile nick program",
)
_add(
    "adj",
    "cute proud pure used whole",
)
_add(
    "verb",
    "cook fail fill hang jump prove",
)
_add(
    "noun",
    "award basis battle design effect fee fuel gap hero horse jail metal milk "
    "owner shape snow stick task trial",
)
_add(
    "noun",
    "access aim amount app attack august bear beer block blog boat boss bowl "
    "brain brand camp cap career coast core credit crew debt dream edge era "
    "evil faith farm figure file firm flow fox gift glass grade growth "
    "hat hole host hotel iron island joke loan mail meat member minute mode "
    "moon mouth nature neck pair path plant pool port queen radio rain region "
    "result row scale score smith stock stone suit tip user wave wood zone",
)

# 仅覆盖抽象/集合名词的具象度修正（1 抽象 ~ 5 具体）；其余仍由启发式给出。
CORE_G1_CONCRETENESS: dict[str, float] = {
    w: 2.0
    for w in (
        "action aid answer art base bet break care case cause chance change "
        "check class code cost course data deal east end event fact fall focus "
        "force form front fun fund future gain goal group half health heat hope "
        "idea issue job law league level life link loss lot luck mass matter "
        "means media middle mind news north number order pain part peace period "
        "plan point power range rate reason report rest risk role rule sale "
        "season self sense series share size soul source south state step style "
        "tax team term test time title trade truth type union unit value vote "
        "way west wish word work worth"
    ).split()
}
CORE_G1_CONCRETENESS.update(
    {
        "fact": 1.5,
        "care": 1.5,
        "chance": 1.5,
        "future": 1.5,
        "health": 1.5,
        "hope": 1.5,
        "idea": 1.5,
        "luck": 1.5,
        "mind": 1.5,
        "peace": 1.5,
        "reason": 1.5,
        "risk": 1.5,
        "sense": 1.5,
        "soul": 1.5,
        "time": 1.5,
        "truth": 1.5,
        "value": 1.5,
        "wish": 1.5,
        "worth": 1.5,
    }
)
# v1.39: G1 高频词词性修正（原表词性按旧例句口径，按当前原创例句首义修正）
CORE_G1_POS["only"] = "adv"
CORE_G1_POS["talk"] = "verb"
CORE_G1_POS["watch"] = "verb"

CORE_G1_CONCRETENESS["only"] = 1.0
CORE_G1_CONCRETENESS["talk"] = 2.5
CORE_G1_CONCRETENESS["watch"] = 3.0
