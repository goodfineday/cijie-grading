"""补充的高频/高阶词首要词性表（原创人工归类，用于降低自动词性弃权率）。

说明：每个词只给一个常见首要词性；多词性词并不表示只有一种词性。
本表只覆盖 v1.10 词库中词性规则未能判定的低置信度词，按英语词汇事实归类，
不来自任何教材、词典或商业词库。
"""

from __future__ import annotations

EXTRA_POS: dict[str, str] = {}


def _add(pos: str, text: str) -> None:
    for word in text.split():
        EXTRA_POS.setdefault(word, pos)


_add(
    "adv",
    "afterwards enroute furthermore hitherto therein thereof wherein downhill downward "
    "downwind overhead outright upstream outward beforehand",
)

_add(
    "adj",
    "adverse agrarian airborne angular annular antitank apposite apropos asinine austere "
    "baroque bilinear bipolar bizarre bohemian brusque brittle cardiac carefree cellular "
    "circular comatose contrite corrupt crimson debonair decrepit definite defunct "
    "derelict diploid discreet discrete elegiac erudite explicit extinct feminine fertile "
    "foremost fragile germane gruesome hostile illicit immense immobile immodest inboard "
    "indirect inexact infinite inflight inhouse inhuman inhumane inshore insipid insular "
    "invalid inverse jocular juvenile laminar languid mediocre modular mundane muscular "
    "nonfarm nonhuman nonstick nonstop nonzero oblique obsolete orthodox outboard "
    "overcast overhand pellucid perverse postgame precast pregame preterm pristine "
    "profane profuse protean puerile replete resolute sanguine secular servile singular "
    "soluble splendid squalid staunch stellar sterile stubborn subhuman sublime subprime "
    "suburban subzero succinct taciturn tactile thorough tiresome tranquil unafraid "
    "uncivil unclean unclear uncommon unsound untoward upfront upmarket upright upscale "
    "uptight verbose volatile voluble winsome",
)

_add(
    "verb",
    "abandon abridge abscond absolve abstain acclaim accustom acquaint afflict aggrieve "
    "appease applaud appoint arraign ascribe assemble astound backfire bedazzle bedevil "
    "befriend begrudge beguile belittle bequeath beseech besiege bewitch bludgeon bombard "
    "boycott browbeat bulldoze burgeon canvass carouse chortle chuckle cleanse coalesce "
    "coincide collide commend commute compile compress compute concede concoct condemn "
    "condense condole condone confess confide confine confound confront conjoin connote "
    "conserve consign conspire construe contend contort convene converge converse convict "
    "convoke corrode crackle crinkle cripple crochet crumble crumple curtail debrief "
    "declaim decouple deflect defraud defrost degrade denounce deplete deplore depress "
    "descend destine dethrone detract devalue devolve diagnose diffuse digress disabuse "
    "disallow disavow disband discard discern disclaim dishevel dislike dislodge dismount "
    "dispatch dispense disperse displace dispose disprove disrupt dissect dissolve "
    "dissuade distill distort distract disunite diverge divulge dovetail dwindle embezzle "
    "emblazon embroil encircle enclose encroach endorse engrave enlarge ennoble ensconce "
    "enshrine enslave ensnare entangle enthrall entitle entreat entrench entrust entwine "
    "envelop espouse estrange exclaim expedite exploit expound expunge extract foresee "
    "foretell forfeit forsake fulfill grapple grumble impeach imperil implode implore "
    "impound imprison indulge inflame inflect inflict infringe inhabit inherit inhibit "
    "inquire inscribe inspect instill instruct interact intrigue intrude jettison lambaste "
    "lampoon misfire mishear misjudge mislead misplace misread misspell misspoke mistreat "
    "obstruct occlude oppress outgrow outlast outpace outrank outsell outshine outsmart "
    "outstrip outvote outweigh overeat overflow overhaul overhear overheat overlap "
    "overlie overload override overrule overrun oversee overshot overstep overturn "
    "overwork perplex perspire pertain perturb pervade plummet pollute portend postpone "
    "prattle precede preclude preempt preform preheat preload preside presume prevail "
    "proclaim profess prohibit prolong protrude provoke quibble ransack readjust realign "
    "reappear reassert reassess reassign reattach rebound rebrand rebuild recharge "
    "recheck reclaim recommit recount recycle redefine redesign redirect redouble redress "
    "reelect reenact refocus refract refrain reframe refresh regress regroup rehearse "
    "reignite reinvest reissue rejoice rekindle relapse relaunch relearn remodel renounce "
    "repaint rephrase repress reprint reproach reprove repulse reroute rescind resettle "
    "reshape resound respire restart restock restrain resubmit rethink retrace retract "
    "retrain retreat retrieve reunite revisit revolve rewatch rewrite ridicule scavenge "
    "scramble shamble shrivel shuffle sidestep smuggle snuggle solicit sparkle squabble "
    "squeeze startle straddle straggle strangle stumble subside subtract subvert succumb "
    "suffice suppress surmount surpass suspend swallow swindle trample transact transmit "
    "traverse tremble trespass trounce twinkle unblock uncheck underpin undress unearth "
    "unfollow unfriend unlearn unleash unravel unscrew unsettle untangle upbraid wheedle "
    "whittle withhold wrestle wriggle",
)

_add(
    "noun",
    "aardvark abalone abattoir apostle apparel appendix appetite applause delight despair dragoon inertia mistrust musician abscess abscissa absentee accolade addendum adenine "
    "adjunct aerosol albacore algebra aliquot allegro almanac alphabet aluminum amalgam "
    "amaranth amethyst ammonia amnesia amphora amylase anaconda analogue anecdote anemone "
    "aneurysm anorexia antelope antenna anthill antidote antihero antique apricot aquatint "
    "aqueduct arachnid archaea armchair arpeggio artifact artisan artwork arugula asbestos "
    "asphalt asphyxia aspirin assassin asterisk asteroid auspices autotune avarice avocado "
    "backlash backlog backpack bailiff bailout ballast banquet barbecue baritone barracks "
    "bassoon bayonet bedrock beetroot begonia behaviour behemoth bellhop bellows bequest "
    "billiard biofuel biomass biplane biscuit bivouac blizzard blockade blossom bluebell "
    "boatman bollard bonanza bonfire bookcase bookshop borough boudoir bouquet boutique "
    "bracket brakeman bramble breadth brigade brisket bristle broadcast brocade broccoli "
    "bromide bronchus brownie buffalo buffoon bugbear bulletin bulwark bumpkin bungalow "
    "burglar burnout burrito buttress buzzard cabaret caboose caesura calamari calculus "
    "caldera calibre calorie camellia candour cantata caprice capstan capsule capybara "
    "caramel carapace caravan caravel carbine carcass cardamom cardigan caribou carousel "
    "carrion cartoon cascade cassava cassock catacomb catalog catalyst catapult cataract "
    "cathode catwalk cauldron cayenne cenotaph centaur chagrin chalice chaplain charade "
    "chariot charisma chateau cheddar cheetah chestnut chevron chickpea chiffon chipmunk "
    "chlorine cholera cilantro cinnamon cistern citadel clamour clarinet clavicle clematis "
    "cocaine cochlea cockpit cocktail coconut codicil coenzyme coercion coiffeur coleslaw "
    "coliseum colloid colossus comedian commonwealth compass compost compound "
    "comrade concerto concord conduit confetti conquest console consort contempt contour "
    "copilot coppice copyright corncob cornice coronet corsair cortege cortisol costume "
    "counsel countess coxcomb coxswain crevice critique crossbow crowbar crucifix crumpet "
    "crusade cubicle cufflink cuisine culprit culvert cupcake curtain cushion custard "
    "customs cuticle cutlass cyclone cymbals cypress daffodil dandruff daydream deadlock "
    "debacle decibel deckhand decorum deficit dementia demerit dendrite deportee derrick "
    "desktop dessert dewdrop diabetes dialect diarrhea diatribe digraph dilemma dinosaur "
    "diocese diplomat diptych disciple discord disdain disgrace disgust dispute disquiet "
    "distaste distress distrust dividend dockyard doctrine dolphin domicile dominion "
    "doorman doorstep dopamine dormouse doughnut downbeat downlink downpour downside "
    "downtime downturn drawback drizzle drought drunkard duchess dungeon duodenum dustpan "
    "earlobe echidna eclipse edifice electron ellipse embargo emerald enclave engadget "
    "ensemble epilogue epitaph epithet epitome equinox escapade ethanol ethernet ethylene "
    "euphoria excerpt exemplar eyebrow eyelash eyesight falafel fallout farewell fatigue "
    "fermion ferryman filbert filigree firearm fireman fireside firewall firework fishhook "
    "flamingo flannel flavour flywheel foghorn folklore follicle foothold footman footnote "
    "footpath footwear forehand forehead foreman foreword forklift fortress fountain "
    "foxglove freewill freight frisbee fuchsia fulcrum furnace galleon ganglion gargoyle "
    "garrison gaslight gasworks gazelle genotype gherkin gimmick giraffe glamour glimpse "
    "glucose glutton goddess goggles gondola goodwill gorilla gouache gourmet grandeur "
    "granite granola graphite grenade griffin grimace gunboat gunfire gunsmith hacienda "
    "hacksaw haddock haircut halberd halibut halyard hammock handbag handcart handcuff "
    "handgun handicap handrail harangue harbour haricot harpoon hatchet hawthorn hayloft "
    "hazelnut hedgehog helipad helmsman hemlock herdsman heroine hexagon hibiscus hillock "
    "homicide honeybee hormone horseman hospice hostess humanoid hummock humpback huntsman "
    "hyacinth hygiene hypoxia hysteria iceberg impasto impetus imprint impulse incense "
    "infidel infield inkwell insignia insomnia instinct insulin intaglio invoice isotope "
    "isthmus jackdaw jackpot jasmine javelin jejunum jonquil jubilee junkyard kangaroo "
    "keepsake keratin kerchief kerosene kestrel ketchup keyhole knapsack knuckle kohlrabi "
    "kumquat lactose ladybug lambskin landfill landlord lantern lasagna latrine lattice "
    "lawsuit lectern lemonade leopard lettuce leukemia liaison lifeboat lifestyle limekiln "
    "limerick lingerie linoleum liqueur lockout lollipop loophole lozenge lucerne luncheon "
    "macaque macaroni machete mackerel mailman mainstream malaria mallard manatee mandarin "
    "mandolin mangrove manhole marathon marigold marjoram marquee marzipan mascara massacre "
    "mastiff matchbox mattock mattress maverick measles meatball meerkat melanin membrane "
    "meringue mermaid mesquite metadata methane microbe midlife midpoint midrange midterm "
    "midtown midweek midwife midyear migraine militia minaret minstrel mischief mismatch "
    "misstep missile moccasin modulus molasses molecule mollusk momentum monarch mongoose "
    "monsoon moraine morpheme mosquito mouflon muskrat mustard necklace neophyte neutrino "
    "neutron nightjar nirvana nucleus oatcake obelisk oblivion obstacle octagon octopus "
    "omnivore opossum optician orchard oregano ostrich outback outbreak outburst outcast "
    "outcrop outflow outgroup outlook outpost outreach outtake overcoat overdose overhang "
    "overkill overlord overpass overtime overtone overview oxymoron paddock padlock "
    "palisade panache pancake pancetta pancreas pangolin panorama paprika paradox paragon "
    "parakeet parasite parlour parsnip particle partisan password pastiche pastime "
    "pavilion pawnshop payload peacock pelican pendulum penguin peptide perfume pergola "
    "persona petunia phantom phoneme pickaxe pilchard pilgrim pimento pinafore pincers "
    "pinnacle pizzeria placard placenta plankton plantain plateau platoon platypus plethora "
    "polecat polygon pontoon popcorn porridge porthole portico positron postbox postcard "
    "postcode postman pothole poultice prairie precinct preface prelude premises presale "
    "prestige pretext pretzel preview primrose privilege programme prologue pronoun "
    "protocol protozoa proverb pumpkin pursuit pyramid quagmire quantum quarrel quartet "
    "quatrain quinine quintet raccoon ragtime rainbow raincoat rampart rancour rebirth "
    "receipt recourse redoubt referee refugee regrowth rematch replica reptile requiem "
    "residue respite reunion reverend rhubarb ribosome risotto rooftop rosebud rostrum "
    "rotunda rowboat runtime sacrifice saffron samphire sapphire sardine satchel savanna "
    "sawmill scabbard scaffold scallion scallop scenario sceptre scorpion scourge seagull "
    "seahorse seamount seaplane seashell seawall semolina sequoia setback shallot shampoo "
    "shamrock sheepdog shepherd sheriff shingle shipyard shoelace shortcut showcase "
    "shrapnel shuttle sidecar sidewalk sirloin skeleton skylark smallpox snorkel snowdrop "
    "snowman snowplow soapbox soprano sorghum soutane souvenir spaniel sparrow spatula "
    "spectre spinach spindle spyglass squirrel stallion statute steeple stencil stepson "
    "steward stiletto stimulus stirrup stockade stomata stratum strudel sturgeon subclass "
    "subgenre subgenus subgroup subplot subpoena subsoil subspace subtext subtitle subtype "
    "subunit succour sucrose suitcase sulphur sunbeam surgeon surplus sweetpea sycamore "
    "synapse syringe tadpole tamarind tandoori tankard tarragon teardrop teaspoon tempura "
    "termite terrace terrain terrapin textile theorem thicket thimble thistle tilapia "
    "timpani tinsmith titmouse tobacco topcoat tornado torpedo tortilla trachea trainee "
    "treacle trefoil trellis tremolo tricycle trinket triptych triumph trombone trousers "
    "truffle trumpet tsunami tugboat turbine turnpike twilight typhoon ukulele umbrella "
    "unbelief untruth upstart uptrend utensil vacuole vanilla venison veranda verdict "
    "vestige viaduct vibrato villain vinegar vineyard virtuoso viscount volcano wainscot "
    "waitress wardrobe warfare watchman waveform windmill windsock wisteria woodcock "
    "woodcut woodwind woodwork workshop zucchini",
)

_add("noun", "apostle apparel appendix appetite applause delight despair dragoon inertia mistrust musician affront")
_add("adj", "compact downcast earnest ductile impolite")
_add("verb", "disclose disjoint immerse throttle unwind")


_add("verb", "unwound acquiesce")
_add("noun", "accordion actress affidavit aftermath albatross algorithm altarpiece appendicitis")
_add("adj", "alright")

_add("noun", "accrual")

_add("noun", "anathema panacea surfeit stalwart")


# v1.12: part35/36 高阶词人工复查后的首要词性修正（覆盖早期后缀规则/补充表的误判）。
POS_OVERRIDES: dict[str, str] = {
    "bellicose": "adj", "conundrum": "noun", "daunt": "verb", "effrontery": "noun",
    "fickle": "adj", "flout": "verb", "gauche": "adj", "glib": "adj",
    "hackneyed": "adj", "iconoclast": "noun", "idiosyncrasy": "noun", "inane": "adj",
    "inept": "adj", "inured": "adj", "invective": "noun", "irresolute": "adj",
    "jaded": "adj", "lethargy": "noun", "malinger": "verb", "misanthrope": "noun",
    "morose": "adj", "obstinate": "adj", "penchant": "noun", "penury": "noun",
    "polemic": "noun", "profligate": "adj", "prolix": "adj", "proximate": "adj",
    "quotidian": "adj", "raconteur": "noun", "rarefied": "adj", "recondite": "adj",
    "ribald": "adj", "rife": "adj", "saturnine": "adj", "scathing": "adj",
    "scintillating": "adj", "screed": "noun", "sequester": "verb", "sordid": "adj",
    "spendthrift": "noun", "staid": "adj", "stanch": "verb", "stentorian": "adj",
    "stolid": "adj", "suave": "adj", "subterfuge": "noun", "sycophant": "noun",
    "tacit": "adj", "tantamount": "adj", "tepid": "adj", "terse": "adj",
    "torpid": "adj", "trite": "adj", "turbid": "adj", "turgid": "adj",
    "ulterior": "adj", "unfeigned": "adj", "urbane": "adj", "usury": "noun",
    "vagary": "noun", "vapid": "adj", "variegated": "adj", "wan": "adj",
    "wanton": "adj", "watershed": "noun", "arcane": "adj", "daunting": "adj",
    "exhort": "verb", "fecund": "adj", "florid": "adj", "inveterate": "adj",
    "rhapsody": "noun", "torrid": "adj", "reprobate": "noun",
    # v1.13: reviewed primary POS corrections
    "stalwart": "adj", "crumbly": "adj", "gosling": "noun",
    "ablate": "verb", "forecourt": "noun",
    # v1.37: 中小学基础学段明显词性误判修正（原后缀/短词默认名词规则）
    "aglow": "adj", "bleat": "verb", "clatter": "verb", "cunning": "adj",
    "furnish": "verb", "jeer": "verb",
    "abrade": "verb", "demote": "verb", "rehire": "verb", "resize": "verb",
    "retool": "verb", "costar": "noun", "prefab": "noun", "mynah": "noun",
    # v1.38: 高频长词/后缀误判修正（-ate 默认动词、-al 默认名词等）
    "accurate": "adj", "adequate": "adj", "climate": "noun", "delicate": "adj",
    "desolate": "adj", "desperate": "adj", "fortunate": "adj", "frigate": "noun",
    "immediate": "adj", "ultimate": "adj", "heal": "verb", "dual": "adj",
    "oral": "adj", "intimate": "adj", "moderate": "adj",
    # v1.39: 小学 G1/G2 高频词与学段边界词的明显词性误标修正
    "bare": "adj", "blow": "verb", "boil": "verb", "brave": "adj",
    "bright": "adj", "bye": "interj", "chocolate": "noun", "climb": "verb",
    "cruel": "adj", "dirty": "adj", "dry": "adj", "hello": "interj",
    "hide": "verb", "laugh": "verb", "loud": "adj", "only": "adv",
    "paint": "verb", "play": "verb", "please": "interj", "polite": "adj",
    "pretty": "adj", "quiet": "adj", "rough": "adj", "sharp": "adj",
    "shine": "verb", "shout": "verb", "skate": "verb", "study": "verb",
    "swim": "verb", "talk": "verb", "tall": "adj", "thirsty": "adj",
    "wash": "verb", "watch": "verb",
    "alight": "verb", "incline": "verb", "thence": "adv",
    # v1.40: 高频动词/形容词被“短词默认名词/后缀”规则误标的系统性修正
    # （G3–G5 及初中探针中反复出现的 admit/advise/manage/mention/reduce 等）
    "admit": "verb", "advise": "verb", "afford": "verb", "assure": "verb",
    "attend": "verb", "beg": "verb", "behold": "verb", "belong": "verb",
    "bless": "verb", "bury": "verb", "chase": "verb", "depend": "verb",
    "donate": "verb", "earn": "verb", "elect": "verb", "excite": "verb",
    "greet": "verb", "inform": "verb", "injure": "verb", "insist": "verb",
    "invite": "verb", "invent": "verb", "manage": "verb", "mention": "verb",
    "reduce": "verb", "refuse": "verb", "relax": "verb", "remind": "verb",
    "remove": "verb", "repair": "verb", "repeat": "verb", "reveal": "verb",
    "revise": "verb", "select": "verb", "solve": "verb", "steal": "verb",
    "suffer": "verb", "warn": "verb", "wrap": "verb",
    "calm": "adj", "dead": "adj", "exact": "adj", "honest": "adj",
    "loose": "adj", "mad": "adj", "narrow": "adj", "rapid": "adj",
    "rude": "adj", "shy": "adj", "solid": "adj", "stupid": "adj",
    "tight": "adj", "wise": "adj",
}
EXTRA_POS.update(POS_OVERRIDES)
