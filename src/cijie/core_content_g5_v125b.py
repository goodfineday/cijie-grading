"""v1.25 G5 原创释义/例句（第 4 批 B，73 条）。"""

from __future__ import annotations

from typing import List, Tuple

_G5_V125B_TSV = """
gripe	抱怨；腹痛	He likes to gripe about the weather.
humpback	座头鲸；驼背	A humpback whale surfaced beside the boat.
jeweler	珠宝商	The jeweler examined the broken clasp.
jumble	混杂；杂乱	The drawer holds a jumble of old keys.
liqueur	利口酒	She served coffee with a small liqueur.
mallard	绿头鸭	A mallard landed on the pond.
midlife	中年	A midlife career change can be rewarding.
mumps	腮腺炎	The child missed school with mumps.
scold	责骂	The teacher did not scold him for asking.
subtype	亚型	Doctors identified a rare subtype of the tumor.
bobcat	短尾猫	A bobcat crossed the dirt road at dusk.
buffoon	丑角；小丑	The play includes a comic buffoon.
cassava	木薯	Farmers harvest cassava in the dry season.
chaste	纯洁的；朴素的	The poem uses chaste and simple language.
geyser	间歇泉	The geyser erupts every few hours.
hyena	鬣狗	A hyena called in the distance.
ooze	渗出；缓慢流动	Warm mud began to ooze between her toes.
oregano	牛至	Add dried oregano to the tomato sauce.
sculpt	雕刻	The artist likes to sculpt in clay.
sloop	单桅帆船	A small sloop sailed into the harbor.
squint	眯眼看；斜视	He had to squint in the bright sun.
throng	人群；挤满	Crowds throng the square on market day.
tongs	夹子	Use tongs to lift the hot bread.
wallow	打滚；沉溺	A buffalo likes to wallow in the mud.
allot	分配；拨给	The teacher will allot ten minutes for questions.
bellow	怒吼；大声喊	The bull began to bellow in the field.
bonsai	盆景	He grows a small bonsai on the balcony.
bushel	蒲式耳	A bushel of apples filled the cart.
centaur	半人马	The story features a wise centaur.
chiffon	雪纺	The scarf is made of pale chiffon.
conch	海螺	A large conch lay on the beach.
doorman	门童	The doorman greeted every guest.
jute	黄麻	Bags made of jute are strong and cheap.
levee	防洪堤	The levee held back the rising river.
lucerne	紫花苜蓿	The field is planted with lucerne.
meringue	蛋白霜	The pie is topped with sweet meringue.
osmosis	渗透；潜移默化	Water moves through the membrane by osmosis.
pail	桶	He filled the pail at the spring.
pare	削皮；削减	She used a knife to pare the apple.
poncho	斗篷	A wool poncho kept him warm.
ruffle	弄皱；使不安	The wind began to ruffle the pages.
scoot	快速移动	The squirrel began to scoot up the tree.
secede	退出；脱离	The club voted to secede from the league.
seep	渗出；渗漏	Water can seep through the stone wall.
strobe	频闪灯	The strobe flashed during the concert.
uncool	不酷的	He thought the old joke was uncool.
uptick	上升；增长	The shop reported an uptick in sales.
urchin	海胆；顽童	A sea urchin hid in the rock pool.
wok	炒锅	She tossed the noodles in a hot wok.
bracken	蕨类	A thick patch of bracken covered the slope.
bridle	马笼头；约束	She placed a bridle on the quiet horse.
chowder	浓汤	The harbor cafe serves fish chowder.
elude	躲避；使不解	The answer seemed to elude him.
etch	蚀刻；铭刻	The artist used acid to etch the plate.
geisha	艺伎	The novel describes a geisha in old Kyoto.
glade	林间空地	Sunlight filled the small glade.
irate	愤怒的	The irate customer demanded a refund.
maggot	蛆	The compost bin was full of maggot.
pamper	娇惯；宠爱	They like to pamper their old dog.
pewter	锡镴	A pewter mug stood on the counter.
rotunda	圆形大厅	The library's rotunda has a glass roof.
savour	品味；享受	She paused to savour the fresh tea.
scarab	圣甲虫	A carved scarab appears on the ring.
scoff	嘲笑；狼吞虎咽	Do not scoff at ideas you have not tried.
scythe	长柄镰刀	The farmer sharpened his scythe.
squirm	扭动	The worm began to squirm in his hand.
termite	白蚁	A termite colony can damage wooden beams.
unease	不安	A sense of unease spread through the room.
uptime	正常运行时间	The server reports ninety-nine percent uptime.
amass	积累；聚集	He managed to amass a large map collection.
babble	喋喋不休；潺潺声	The brook will babble over the stones.
credo	信条	Her credo is to listen before judging.
entree	主菜；入场资格	The entree comes with rice and greens.

"""

def _parse() -> List[Tuple[str, str, str]]:
    rows: List[Tuple[str, str, str]] = []
    for line in _G5_V125B_TSV.strip().splitlines():
        if not line.strip():
            continue
        w, zh, ex = line.split("\t")
        rows.append((w.strip(), zh.strip(), ex.strip()))
    return rows


CORE_G5_V125B_ENTRIES: List[Tuple[str, str, str]] = _parse()



