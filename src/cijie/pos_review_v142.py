"""v1.42 词性体系审计修正（原创人工归类）。

针对 v1.41 词库中由启发式规则造成的系统性误标：
1. ``-y`` 结尾一律判形容词，导致大量名词（agony/balcony/botany）与动词（annoy/deploy）误标；
2. ``-ed`` 一律判动词，导致大量已形容词化的分词（abashed/advanced/qualified）误标；
3. ``-ing`` 一律判动词，导致 boring/challenging/underlying 等形容词与 awning/duckling 等名词误标；
4. ``-al`` 一律判形容词，导致 acquittal/admiral/burial 等名词误标；
5. 短词默认名词，导致 abase/abide/absorb/accuse 等常用动词误标。

本表只规定“首要词性”（primary POS），多词性词并不表示只有一种词性。
所有归类由本项目按通用英语词汇事实独立整理，不来自任何词典、教材或商业词库。
"""

from __future__ import annotations

POS_FIXES_V142: dict[str, str] = {}


def _add(pos: str, text: str) -> None:
    for word in text.split():
        POS_FIXES_V142.setdefault(word, pos)


_add(
    "noun",
    "acrimony actuary adversary agony alchemy allegory allergy alloy anarchy anchovy antibody "
    "antipathy apathy archery armory artery artistry atrophy augury autopsy aviary balcony barley "
    "belfry beneficiary biochemistry blasphemy botany brandy breviary bribery burglary burgundy buoy "
    "cacophony calumny canary canopy capillary carpentry cassowary celery centenary chemotherapy "
    "chicanery chicory chimney chivalry chutney circuitry citizenry clergy conservatory convoy "
    "cosmogony crony daisy dandy debauchery dichotomy dinghy disarray disharmony dismay dispensary "
    "documentary dormitory dowry duchy dummy ecstasy eddy elegy emery empathy enquiry enthalpy entropy "
    "envoy epilepsy estuary eulogy felony gallantry galley gantry gentry glossary granary granny gravy "
    "gurney hackney hearsay hegemony heresy hickory hierarchy hominy husbandry hypocrisy infirmary "
    "inlay intermediary interplay jealousy jockey laboratory lamprey landlady lapidary lavatory lorry "
    "lullaby luminary mahogany mainstay malady mercenary metallurgy microarray midcentury monarchy "
    "monastery monotony mummy nappy obituary odyssey oligarchy osprey outcry ovary pansy pantry parody "
    "parsley pastry pedagogy pituitary polyphony poppy prehistory pulley purgatory quandary quarry quay "
    "query rediscovery reentry refinery rivalry rosemary satay scrutiny scullery sentry smithy "
    "soliloquy stingray storey subcategory subsidy surrey symphony tabby taffy tapestry trajectory "
    "trolley undersecretary understory understudy valedictory volley whiskey winery "
    # -al 名词
    "acquittal admiral appeal appraisal arsenal betrayal betrothal burial cabal cannibal carnival "
    "cathedral cereal charcoal committal coral cornmeal corral credential crystal cymbal deferral "
    "denial disapproval dismissal dispersal disposal funeral gimbal jackal mammal marshal medal missal "
    "mistrial mural numeral oatmeal ordeal pedal pedestal petal portal portrayal recital referral "
    "refusal rehearsal removal renewal rental repeal retrial retrieval reversal revival rival sandal "
    "semifinal shoal subtotal sundial tribunal withdrawal "
    # -ed / -ing 名词
    "biped bloodshed cottonseed creed deed hatred hotbed moped reed seaweed seed sled speed steed "
    "tweed duckweed awning bunting coupling duckling dumpling etching fastening gilding hireling "
    "kindling legging lemming outbuilding seedling sibling starling upswing whiting printmaking",
)

_add(
    "verb",
    "abase abate abide abduct abort abound absorb abuse accede accost accrue accuse acquit adapt "
    "adhere adjoin adjust admire adopt adorn affect affirm affix allege allot allude amass amend "
    "amuse annex annul anoint appall append argue arise arrest ascend aspire assail assess assign "
    "assist attach attain attempt attest avert avow awake babble baffle bail bait bake balk bandage "
    "banish banter bathe batter bawl beckon befall beget behave behead belie bellow bemoan bend "
    "bestow bevel beware bid bind bisect blab blame blanch blare blast bleach blend blight blind "
    "blink bloom blot blunder boast bode bolster boost bore borrow bounce bound bow brace brag "
    "braid brake brand breach brew brief brim broach bruise brush bubble buckle buffet bulge bully "
    "bump bunch bundle burden burn burrow burst bust bustle buzz camouflage cancel capture carve "
    "cater cease cement censor cheat cherish chew choke chop churn cite clasp clean clench cloak "
    "clog clone clutch coax comfort command commence commit compel complement complete compliment "
    "compound conceal conceive concern confer conflict conquer consent consist console contract "
    "contrive control cool cope correct couch crack crave crawl crease creep crouch crush curb cure "
    "curl curse curve dash dazzle deduce deem defeat defend defer define delete demand denote dent "
    "depart depict deploy deposit deprive desert desire detach detain detect devise devote dig "
    "digest dim diminish dine disarm discourage disdain disgust dispel dispute divert divide divorce "
    "dock dodge doom double douse drag dread drift dub ease echo edit elicit elude embark embody "
    "emit empty enact encase enchant encode end endure engage enhance enlist enrich enroll ensure "
    "entail entice envisage envy equip erase erect erode erupt escape escort evade evoke evolve "
    "exchange excuse exert exhale exile exist exit expand expel expend experience expire export "
    "expose extend extinguish face fade faint fake falter fancy fashion fence fetch fight flee flip "
    "float flush forge foster freeze frown fuel gaze gesture glance glare gleam glide glimpse "
    "glitter glow govern grace grasp grate graze grieve grin grind grip groan growl harbor harness "
    "hatch haul hoist hook hop howl hum hurl hustle ignore impair impart impede implement impose "
    "imprint incur induce infer influence inject insert insure intend invade invest jam kid kneel "
    "knit linger locate loose lure manufacture marvel menace mend merge mimic moan mob mock moor "
    "mourn mumble murder murmur muster nap narrow near nod nourish oblige obtain occur omit oppose "
    "orbit orient outline outpace outrun owe own paddle pave pedal peel peer perceive permit persist "
    "photograph pile pity plead please pledge plunge ponder pore position pour practice preach "
    "present profit prompt purchase pursue quit rally react rear rebel recall reckon reel regard "
    "register reign reject relate render renew report rescue resent reside resign resist resort "
    "resume retain retire reverse revive ring roam roar roast rob rub ruin rumble sanction scare "
    "scatter schedule scold scoop scorn scout scrape scream screen screw seal secure seek sew shade "
    "shake shape shave shelter shock shove shrink shrug sigh sign sink sip skip slam slip slit slow "
    "smash snap snatch sneeze sniff soak soar sob sort sow spawn spin spoil sprint sprout squash "
    "stab staff stagger stall stammer stare starve steer stitch strain strand strap stray stream "
    "stride strive stroll stun submit suck surface surrender sweep swell swirl tailor tame tend "
    "thrive thrash thread thrash thrive thrust thumb toss transition triumph tutor uncover undo "
    "unfold unify unite unlock unpack update upload urge utter venture volunteer wage yank "
    # -y 结尾动词
    "annoy codify defray deploy disobey downplay edify embody fray liquefy outplay overlay overpay "
    "pacify parry prophesy rarefy ratify redeploy remarry repay replay scurry sway typify unify "
    "vilify vivify stray "
    # 短 -ate 动词
    "aerate berate curate dilate elate equate mutate relate vacate "
    # 其他短动词
    "abase abash abhor abate abduct abort",
)

_add(
    "adj",
    "abashed accustomed addicted advanced afflicted alleged amazed animated appointed assorted "
    "assumed astounded attenuated attired augmented battered beloved bewildered bigoted blessed "
    "blighted bloated bored burnished celebrated certified chagrined charmed cherished cluttered "
    "collected committed compelled complicated concealed conceited concerned confined congested "
    "connected constrained contented convinced convoluted coordinated coveted crabbed cracked "
    "cramped crippled crooked curved decentralized decided dedicated defeated deformed dejected "
    "delighted demented demoralized depraved depressed deprived deranged deserted detached "
    "determined devoted dignified dilapidated dimwitted disabled disappointed disciplined "
    "discolored discomfited disconnected discontented discouraged diseased disenchanted disgruntled "
    "disguised disheveled disillusioned disinclined disintegrated disinterested disjointed dismayed "
    "disordered dispersed displeased disqualified dissatisfied dissipated distorted distracted "
    "distressed disturbed disunited disused dogged downhearted drenched drilled elated elevated "
    "emaciated embarrassed embedded embodied emboldened empowered enamored encrusted enraged "
    "enriched enslaved entangled entrenched established esteemed exaggerated exalted exasperated "
    "exhausted experienced extended faded flawed fragmented frightened gifted guarded inexperienced "
    "inflamed interested involved isolated learned lopsided marked misused naked opinionated "
    "overcrowded overexcited overextended overused polluted privileged pronounced refined relieved "
    "renowned restricted retired rugged sacred satisfied saturated secluded spirited talented "
    "thrilled unaccustomed unashamed uncommitted uncomplicated unconcerned unconvinced "
    "uncoordinated uncovered undecided underdeveloped underprivileged underused undetermined "
    "undeveloped undisciplined undistinguished unemployed unfinished unguarded uninterested "
    "uninvolved unlearned unlimited unmarked unprecedented unrefined unrelated unrestricted "
    "unsatisfied unsaturated unskilled unsophisticated unused unwanted varied wicked worried "
    "adoring agonizing amusing appalling appealing aspiring astonishing baffling becoming "
    "befitting blistering boring brooding burgeoning bustling calculating captivating challenging "
    "charming commanding compelling condescending conflicting convincing corresponding crippling "
    "daring dashing dazzling degrading demanding demeaning deserving developing disconcerting "
    "disgusting distracting distressing diverting domineering embarrassing enchanting enduring "
    "engaging enterprising entertaining enticing excruciating exhilarating fascinating fleeting "
    "frustrating glaring gleaming hardworking impending insulting misleading menacing outbuilding "
    "overbearing overwhelming pending perplexing piercing preexisting promising puzzling rewarding "
    "roaring sparkling stimulating striking stunning surprising threatening unappealing underlying "
    "unfeeling uninteresting unsurprising unthinking unwilling upcoming upsetting tidy",
)

_add(
    "adv",
    "someday thereby whereby",
)

# v1.42.1：clean / face 在 G1 儿童核心中分别以形容词、名词为首要词性；
# 交给 CORE_G1_POS 处理，避免被本轮短词动词归类覆盖。
POS_FIXES_V142.pop("clean", None)
POS_FIXES_V142.pop("face", None)
