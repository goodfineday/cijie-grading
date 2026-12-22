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
        education educate educational teaching knowledge skill curriculum syllabus
        pedagogy instruction literacy numeracy assessment evaluation progress achievement
        degree diploma certificate scholarship graduate graduation tutor tutoring
        professor faculty dean lecture seminar research academic thesis dissertation
        learner learning training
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

# v1.16 扩展：新增 12 个主题，并为既有主题补充词根与高频搭配，提升核心词覆盖。
# 这些仍是学习主题标签（用于选词/资料生成），不是官方语义分类或教材单元。
_RAW.update({
    "agriculture": """
        farm farmer farming agriculture agricultural crop harvest seed soil plow plough
        sow grow growth livestock cattle poultry irrigation fertilizer pesticide tractor
        barn orchard greenhouse grain wheat corn rice field rural cultivation cultivate
        pasture hay dairy breed breeding herd flock harvest seasonal organic
    """,
    "military": """
        army navy military soldier troop war warfare battle fight combat weapon gun rifle
        missile bomb tank artillery fleet captain general officer commander strategy tactic
        defense defence attack enemy ally truce peace treaty veteran guard patrol siege
        invade invasion conquer conquest surrender retreat recruit recruitment drill
    """,
    "politics": """
        government govern governance politics political president election vote voter
        parliament congress senate policy minister mayor citizen state nation republic
        democracy campaign reform party leader leadership authority official administration
        constitution law legislation legislate representative delegate council municipal
        federal local public opinion protest demonstration diplomacy ambassador
    """,
    "religion": """
        god godly religion religious faith belief believe prayer pray church temple mosque
        priest bishop pastor monk nun worship sacred ritual ceremony sermon soul spirit
        holy divine heaven hell sin bless blessing bible scripture gospel angel saint
        pilgrim pilgrimage meditation spiritual theology theological secular
    """,
    "philosophy": """
        philosophy philosopher logic logical ethics ethical moral morality truth reality
        existence existential knowledge reason reasoning rational mind consciousness
        metaphysics epistemology ontology dialectic paradox dilemma principle axiom
        skepticism skepticism empiricism rationalism idealism materialism absurd virtue
        wisdom wise justice free freedom liberty determinism causation perception
    """,
    "psychology": """
        psychology psychological cognition cognitive emotion emotional behavior behaviour
        personality memory perception motivation motive intelligence stress anxiety depression
        therapy therapist counseling mental mindset attitude impulse instinct subconscious
        unconscious conscious awareness attention focus habit phobia trauma resilience
        empathy sympathy self-esteem confidence temperament mood feeling sensation
    """,
    "literature": """
        literature literary novel poem poetry poet author writer story fiction narrative
        character plot theme metaphor symbol symbolism prose essay drama tragedy comedy
        verse rhyme rhythm stanza chapter preface epilogue manuscript publish publisher
        edition editor critic criticism review classic romantic realism fantasy mystery
        biography autobiography memoir legend myth fable folklore tale narrator
    """,
    "housing": """
        house housing apartment flat room kitchen bedroom bathroom roof wall floor door
        window furniture bed table chair sofa couch desk shelf cupboard cabinet drawer
        rent tenant landlord lease mortgage property estate residence resident dwell
        dwelling shelter accommodation backyard yard garage basement attic balcony
        corridor hallway stairs elevator lift ceiling carpet curtain
    """,
    "tools": """
        tool hammer screwdriver wrench spanner saw knife scissors drill nail screw bolt
        nut rope ladder machine device instrument equipment apparatus gadget lever pulley
        blade axe axe shovel spade bucket basket rope chain clamp glue tape measure
        ruler pliers vice blade engine motor pump pipe wire cable
    """,
    "materials": """
        material metal steel iron gold silver copper bronze brass alloy wood wooden
        plastic rubber glass glassy paper cloth fabric leather stone rock concrete cement
        brick clay sand gravel marble granite ceramic porcelain cotton wool silk nylon
        polyester aluminum aluminium titanium fiber fibre synthetic compound substance
    """,
    "weather": """
        weather climate temperature temperature rain rainy snow snowy wind windy storm
        stormy cloud cloudy sun sunny sunlight fog foggy thunder lightning humidity humid
        forecast precipitation drought flood breeze hurricane tornado cyclone monsoon
        seasonal season frost hail ice icy heatwave rainbow sky atmosphere
    """,
    "economy": """
        economy economic economics finance financial bank banking market trade trading
        currency money cash capital wealth income revenue tax taxation budget investment
        invest profit loss debt loan credit mortgage inflation recession depression growth
        output productivity industry industrial manufacture factory commerce commercial
        supply demand price cost value exchange export import tariff subsidy stock share
    """,
    "architecture": """
        architecture architect building structure construction construct design blueprint
        foundation pillar column beam arch dome tower castle palace temple church mosque
        museum stadium bridge tunnel dam monument statue skyscraper apartment cathedral
        fortress mansion villa cabin cottage hall chamber corridor facade courtyard
    """,
})

_RAW["school"] += """
    teach teaching educate education educational learner learning knowledge skill
    assignment lecture seminar curriculum syllabus enrollment graduate graduation degree
    diploma certificate scholarship tutor tutoring professor faculty dean campus dormitory
    dorm laboratory lab essay thesis dissertation research academic score mark pass fail
    revise revision review quiz assessment evaluate evaluation progress achievement
""".strip()
_RAW["education"] += """
    teaching educate educational learner learning knowledge skill assignment lecture
    seminar curriculum syllabus enrollment graduate graduation degree diploma certificate
    scholarship tutor tutoring professor faculty dean research academic assessment
    evaluate evaluation progress achievement literacy numeracy pedagogy instruction
""".strip()
_RAW["work"] += """
    employ employment employer employee worker staff personnel colleague coworker manager
    management supervisor director executive assistant secretary clerk accountant engineer
    technician mechanic operator labor labour shift career profession professional occupation
    vocational resign resignation retire retirement dismiss dismissal hire recruit recruitment
    interview resume salary wage bonus pension benefit workplace office factory workshop
""".strip()
_RAW["business"] += """
    enterprise corporation corporate entrepreneur entrepreneurship startup venture stakeholder
    shareholder partner partnership merger acquisition subsidiary brand branding marketing
    advertise advertisement promotion retail wholesale invoice receipt audit accounting
    asset liability equity revenue expenditure transaction negotiate negotiation deal dealer
    commerce commercial industry industrial manufacture manufacturer supplier distributor
    consumer consumption demand supply logistics warehouse inventory export import tariff
""".strip()
_RAW["science"] += """
    scientific scientist research researcher experiment experimental laboratory hypothesis
    theory theoretical evidence data analyze analysis observe observation measurement measure
    method methodology model variable constant control sample specimen microscope telescope
    biology biological chemistry chemical physics physical astronomy geology ecology genetics
    genome molecule molecular atom atomic particle electron proton neutron nucleus energy
    gravity magnetic magnetism electricity electric circuit voltage current radiation
""".strip()
_RAW["society"] += """
    social society societal community communitarian public private citizen citizenship
    civil civilian civic urban suburban rural population demographic culture cultural
    tradition traditional custom norm value moral ethics inequality equality equity poverty
    welfare charity volunteer nonprofit organization institution class status mobility
    diversity inclusion migration immigrant refugee minority majority integration
""".strip()
_RAW["history"] += """
    historic historical ancient medieval modern contemporary century millennium era epoch
    period dynasty empire kingdom monarchy republic revolution revolt rebellion reform
    independence colonization colony colonial exploration discover discovery expedition
    pioneer migration settlement civilization heritage relic artifact archaeology
    historian archive document manuscript chronology timeline
""".strip()
_RAW["health"] += """
    health healthy healthcare illness disease disorder sickness symptom pain ache fever
    infection virus bacteria germ immunity immune vaccine vaccination medicine medication
    drug pharmacy prescription pill dose treatment therapy therapist surgery operation
    hospital clinic ward doctor physician surgeon nurse patient diagnosis diagnose recovery
    rehabilitation nutrition nutritious diet dietary vitamin mineral protein calorie
""".strip()
_RAW["technology"] += """
    technological technical technology engineer engineering invention invent innovate
    innovation device gadget apparatus mechanism machine automated automation robot robotics
    digital electronic electronics circuit chip hardware software program programming code
    algorithm data database network internet online offline website webpage browser server
    cloud platform application app interface user username password security cybersecurity
    encryption firewall backup storage memory processor CPU screen display keyboard mouse
    printer scanner camera sensor satellite wireless signal bandwidth
""".strip()
_RAW["emotions"] += """
    emotional sentiment mood temperament feeling affection passion compassion sympathy empathy
    anxiety anxious fear afraid terror horror panic worry worried stress stressed relief
    comfort discomfort joy joyful delight pleasure happy happiness sad sadness sorrow grief
    angry anger rage furious frustrated frustration annoyed irritation jealous jealousy envy
    pride proud shame guilty guilt embarrassed embarrassment lonely loneliness hope hopeful
    despair courage brave encourage encouragement confidence confident shy nervous calm
""".strip()
_RAW["travel"] += """
    travel traveler tourist tourism journey trip tour voyage excursion destination itinerary
    passport visa baggage luggage suitcase backpack reservation booking ticket fare route
    direction map navigation navigate transport transportation vehicle automobile car bus
    coach train railway rail subway metro taxi cab bicycle bike motorcycle ferry ship cruise
    airplane flight airport runway terminal station platform hotel motel hostel resort
    accommodation sightseeing attraction landmark monument museum guide escort depart departure
""".strip()
_RAW["food"] += """
    food meal dish cuisine recipe ingredient flavor flavour taste delicious tasty nutrition
    nutritious diet dieting restaurant cafe cafeteria canteen menu order waiter waitress
    chef kitchen cook cooking bake baking boil boiling fry frying roast grilling steam
    breakfast lunch dinner supper snack dessert appetizer soup salad sandwich burger pizza
    pasta noodle rice grain bread loaf toast butter cheese milk yogurt cream egg meat beef
""".strip()
_RAW["body"] += """
    body human anatomy organ tissue cell skin bone skeleton muscle joint nerve blood artery
    vein brain heart lung stomach liver kidney intestine digestive respiratory circulatory
    head face forehead eye eyebrow eyelid ear nose nostril mouth lip tooth teeth tongue chin
    cheek jaw neck throat shoulder arm elbow wrist hand palm finger thumb nail chest back
    waist hip leg thigh knee calf ankle foot heel toe posture gesture expression
""".strip()
_RAW["arts"] += """
    art artist artistic craft craftwork design designer paint painter painting draw drawing
    sketch outline portrait sculpture statue pottery ceramic gallery museum exhibition exhibit
    display collection canvas brush palette color colour shade tone texture pattern motif
    aesthetic aesthetics style composition perspective proportion form shape visual performing
""".strip()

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
    for suffix in (
        "er", "or", "ist", "ian", "ness", "ment", "ly", "al", "ial", "ic", "ical",
        "ically", "ity", "ize", "ise", "ization", "isation", "ive", "ous", "ful",
        "less", "ship", "hood", "dom", "ance", "ence", "ant", "ent", "ary", "ory",
        "ate", "ify", "fy", "en", "ish", "ward", "wise", "like", "ism",
    ):
        if len(word) > len(suffix) + 2 and word.endswith(suffix):
            base = word[: -len(suffix)]
            out.append(base)
            if base.endswith("i"):
                out.append(base[:-1] + "y")
            if len(base) > 2 and base[-1] == base[-2]:
                out.append(base[:-1])
            out.append(base + "e")
    return [b for b in dict.fromkeys(out) if b and b != word]


# v1.17 补入的历法、地理、称谓与感叹词：精确覆盖，避免 europe→rope 之类子串误判。
_THEME_OVERRIDES = {}
for _w in "monday tuesday wednesday thursday friday saturday sunday january february april june july september october november december christmas thanksgiving halloween easter".split():
    _THEME_OVERRIDES[_w] = "time"
for _w in "chinese american british french german japanese korean russian italian spanish indian australian canadian mexican brazilian egyptian greek dutch swedish swiss thai vietnamese singaporean malaysian indonesian african european asian china america britain england france germany japan korea russia italy spain india australia canada mexico brazil egypt greece netherlands sweden switzerland thailand vietnam singapore malaysia indonesia africa europe beijing shanghai london paris tokyo".split():
    _THEME_OVERRIDES[_w] = "geography"
for _w in "mr mrs ms dr madam".split():
    _THEME_OVERRIDES[_w] = "society"
for _w in "thanks oh ah hmm oops ouch yay hooray".split():
    _THEME_OVERRIDES[_w] = "communication"


def theme_for_word(word: str) -> str:
    """返回单词所属主题；未命中返回 ``general``。

    先精确匹配主题种子词，再用轻量屈折/派生还原与复合词包含关系扩展；
    这仍是种子启发式，不是完整语义分类器。
    """
    w = (word or "").strip().lower()
    if not w:
        return "general"
    if w in _THEME_OVERRIDES:
        return _THEME_OVERRIDES[w]
    # 先直接、再一层词形/派生还原；仍无命中再试复合词包含关系。
    bases = list(dict.fromkeys([w] + _inflection_bases(w)))
    # education 先于 school，避免“教育研究/课程论”类词全部被 general school 吸走；
    # 通用校园词（school/teacher/class 等）不在 education 种子中，仍归 school。
    ordered_themes = ["education"] + [t for t in THEME_WORDS if t != "education"]
    for theme in ordered_themes:
        if any(b in THEME_WORDS[theme] for b in bases):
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