"""原创整理的常见词词性白名单（语言事实 + 人工归纳，不来自任何词典或教材）。

用途：在「自动标注」中兜底修正纯形态规则对高频不规则词的明显误判
（例如 bed 被 -ed 规则判为动词、garden 被 -en 规则判为动词、
family 被 -ly 规则判为副词）。这些列表是本项目原创编排的常见词类别，
不是对任何第三方词库/词典的复制；规则本身仍是低可靠性预标注，
不能替代逐词人工复核。

说明：多词性词按常见首要词性归入一类（如 work/study/answer 归名词，
get/make/think 归动词），以避免一个词被随意摇摆；这是预标注约定，
不是宣称该词只有一种词性。
"""

from __future__ import annotations


def _words(text: str) -> tuple[str, ...]:
    return tuple(text.split())


CURATED_POS: dict[str, str] = {}


def _add(pos: str, text: str) -> None:
    for word in _words(text):
        CURATED_POS.setdefault(word, pos)


_add(
    "prep",
    "as after before since until till like unlike versus plus minus except regarding "
    "including concerning following opposite round past throughout underneath alongside "
    "amid amidst onto unto despite per via beneath",
)
_add(
    "conj",
    "that than whether once so yet nor because although though if unless while whereas when "
    "whenever where wherever",
)
_add(
    "pron",
    "everyone everything nothing something anything nobody somebody anybody everybody none "
    "oneself",
)
_add(
    "det",
    "all both either neither every each another other some any no many much more most few "
    "little several enough such",
)
_add(
    "adv",
    "not just also now then very too here there always never again ever already today "
    "tomorrow yesterday maybe almost rather soon quite instead perhaps together away back "
    "well still even forward often sometimes usually finally especially exactly probably "
    "really however moreover therefore thus hence otherwise meanwhile anyway somehow somewhat "
    "somewhere anywhere everywhere nowhere yes how why else anymore elsewhere tonight upstairs "
    "downstairs downtown worldwide backward overnight overseas",
)
_add(
    "adj",
    "red blue green yellow purple brown gray grey pink black white big small good bad "
    "new old young high low long short hot cold warm cool fast slow hard soft easy difficult "
    "strong weak right wrong sure real true false full empty free open main whole great little "
    "nice fine late early alone certain similar perfect complete private public common general "
    "natural economic serious poor able capable available possible impossible simple single "
    "double multiple mobile noble pale gentle humble subtle terrible visible suitable valuable "
    "variable reasonable remarkable responsible reliable sensible wooden broken sudden "
    "inner outer elder former later better bitter clever eager proper prior senior junior major "
    "minor superior outdoor alive aware asleep awake afraid unfair unable incredible "
    "inevitable comfortable considerable flexible sustainable "
    "interesting excited tired scared pleased ashamed crowded detailed limited skilled "
    "surprised unexpected sophisticated amazing exciting outstanding willing missing existing "
    "according regarding surrounding including growing latter "
    "friendly lovely lonely costly elderly likely unlikely daily weekly monthly yearly "
    "only silly ugly holy chilly lively orderly timely deadly keen implicit profound due entire "
    "foreign born left popular modern huge deep dark recent fair safe heavy wide thick thin "
    "rich sick glad fresh smart sad fat basic complex slow northern southern western eastern "
    "overall regular secret primary civil executive content physical successful independent "
    "additional previous necessary powerful religious royal traditional digital critical "
    "mental famous wonderful absolute abstract awkward backward concrete correct distinct "
    "diverse extreme familiar genuine handmade intense nuclear shallow sincere straight "
    "strange uniform parallel particular underground",
)
_add(
    "verb",
    "get know see make think want take say look use come find help give keep put let feel "
    "become leave mean tell call try ask show run believe understand move wait stay buy turn "
    "bring meet read write learn follow send eat live save stand provide include continue "
    "increase remain add allow appear build decide die expect grow happen hear pay pull raise "
    "reach remember require sell serve sit sleep speak spend teach win worry create describe "
    "develop discover improve organize communicate prepare suggest protect contribute establish "
    "evaluate interpret maintain assume derive imply indicate emerge emphasize corroborate "
    "disseminate apply rely reply supply fly cry carry clarify deny destroy convey decay employ "
    "enjoy bury accompany accomplish distinguish finish polish publish punish vanish arrive "
    "deceive dive drive forgive receive survive enable resemble settle handle smile struggle "
    "tackle whistle cycle fasten frighten listen strengthen threaten deepen broaden sharpen "
    "widen shorten soften harden darken weaken tighten loosen lighten brighten quicken sweeten "
    "consider deliver differ enter gather offer cover bother filter recover refer prefer alter "
    "encounter lower further please found lose seem forget agree imagine choose doubt explain "
    "accept avoid catch wear throw touch count realize begin separate direct fit hurt join "
    "cross beat travel welcome search claim judge lack wonder lie ride drink click land mark "
    "trust guide achieve acknowledge acquire analyze announce approve arrange attract breathe "
    "collapse collect combine compare compete complain compose conclude conduct confirm "
    "confuse connect construct consult consume contain contest contrast convert convince "
    "correspond declare decline decrease deserve determine disagree disappear disappoint "
    "discuss dismiss distribute disturb embrace encourage enforce examine exclude execute "
    "exhaust exhibit explode explore express forecast guarantee highlight impress inspire "
    "install interrupt introduce involve neglect observe overcome overlook overtake perform "
    "persuade possess predict preserve pretend produce promote propose protest recommend "
    "recruit reflect release reproduce request reserve resolve respond restore restrict "
    "suppose surround suspect sustain transform transport undergo underline undertake "
    "upgrade withdraw download replace scratch stretch",
)
_add(
    "noun",
    "bed garden kitchen morning evening building ceiling wedding meeting feeling painting "
    "drawing reading meaning warning training housing engineering marketing shopping cooking "
    "beginning thing king ring wing spring string swing chicken citizen burden heaven oven pen "
    "queen screen dozen animal hospital festival capital metal signal trial survival "
    "arrival proposal approval journal canal interval material mineral scandal family city "
    "country story party body baby army agency anniversary anxiety battery beauty biology "
    "birthday candy category century ceremony charity chemistry copy county day delivery "
    "democracy diary dictionary difficulty dignity discovery duty economy efficiency "
    "electricity emergency energy enemy entry essay facility factory galaxy gallery geography "
    "history holiday industry injury journey lady library memory monkey mystery navy novelty "
    "opportunity policy poverty privacy property quality quantity reality salary security "
    "society strategy summary technology theory treaty university variety victory vocabulary "
    "worry ability activity authority capacity community company competition data media "
    "series species people person child man woman boy girl mother father brother sister son "
    "daughter friend house home school work study answer change report design plan "
    "check trade vote return share hold break pick show call look use help start stop watch "
    "love need wish test review experience influence practice exercise fire play word name "
    "night time day way year life world part state point number group problem question "
    "business system week case water paper letter flower river finger feather fever "
    "fiber leather ladder layer leader matter member minister professor sector senator "
    "visitor doctor teacher actor author director editor factor error favor flavor harbor "
    "honor horror humor labor mayor mirror motor neighbor rumor sailor sponsor terror color "
    "border corner danger daughter dinner disaster disorder drawer driver employer engineer "
    "farmer grandfather grandmother helicopter hunger kilometer lawyer manager manner master "
    "murder newspaper officer owner painter partner passenger pepper player powder power "
    "prayer producer quarter reader reporter researcher rubber ruler semester table apple "
    "angle battle bicycle bottle bubble cable candle castle cattle circle couple cycle "
    "example female file handle hole middle mile miracle pile pole principle puzzle rifle "
    "role rule sale sample scale schedule smile style tale title triangle trouble uncle "
    "vehicle vegetable mountain breakfast restaurant message program subject language knowledge "
    "opinion advantage analysis approach concept hypothesis framework phenomenon paradigm "
    "perspective initiative orange money thought support service football music college process "
    "project account interest average article council website race staff union career figure "
    "voice version earth goal internet sea sir success access base risk truth box card "
    "district note percent piece visit wall culture growth pain respect response standard "
    "album charge effect eye network peace store student track weight addition association "
    "committee conference difference gas island population pressure radio station text "
    "treatment campaign credit husband ice region section sort contact kid link tour minute "
    "nature construction income justice movement photo safety scene statement sun coach "
    "collection gun search train author hotel lady leader letter material secretary unit bar "
    "brain contract degree floor image insurance majority cancer direction master ship stock "
    "band beach cash effort fan impact operation organization address commission dream luck "
    "marriage skin damage disease doubt fish machine notice trip captain crime plant spot "
    "winter advice agreement award block challenge comment equipment nation purpose shop "
    "teacher camera cell coast drug environment foot hall mass mission politics pop status "
    "trial weather coffee condition division flight freedom heat interview library location "
    "murder queen attempt channel distance exchange glass protection ride screen speech "
    "traffic tree airport bottom demand engine investment partner solution square structure "
    "wind brand bus lake mouth owner scale score surface wedding budget click estate benefit "
    "afternoon alcohol athlete atmosphere attitude background bacteria balloon baseball "
    "basketball bathroom bedroom blanket calendar chairman champion cigarette circuit "
    "classroom clothes colleague comfort command comparison complaint concert conflict "
    "context countryside courage criterion cupboard curriculum database deadline defense "
    "diagram dialogue diamond discipline discount divorce earthquake emphasis employee "
    "envelope expense fashion favorite formula fortune garbage gentleman grammar guideline "
    "habitat hardware harvest headache headline headquarters heritage historian homework "
    "horizon household hurricane insight keyboard kilogram landscape license magazine "
    "mathematics maximum medicine midnight minimum mistake nonsense notebook offense outcome "
    "outline package paragraph passage passport pattern percentage photograph physics "
    "platform politician product progress prospect protein province purchase railroad "
    "religion resource revenue routine sandwich satellite scholar scissors seminar shortage "
    "software statistics stomach storage strength supermarket symptom technique telephone "
    "telescope textbook underwear universe vaccine veteran village vitamin weekend welfare "
    "bargain concern control institute research substitute",
)
_add(
    "num",
    "one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
    "fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy "
    "eighty ninety hundred thousand million billion first second third fourth fifth sixth "
    "seventh eighth ninth tenth",
)