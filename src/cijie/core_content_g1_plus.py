"""G1 扩充词原创中文释义与原创例句（v1.17）。

当 v1.17 修正核心词词性并补入 go/ten 等基础词后，G1 配额内进入了一批
更基础的常用词（about/any/come/how/just/let/look/some/their/them 等）。
本文件为这批词补充独立撰写的中文释义与英文例句，保持 G1 全量覆盖。
不使用任何教材课文、词典释义或第三方例句。
"""

from __future__ import annotations

from typing import List, Tuple

_G1_PLUS_TSV = """
about\t关于；大约\tWe talked about the new library map during lunch.
access\t通道；使用权\tThe new ramp gives everyone easy access to the hall.
aim\t目标；瞄准\tOur aim is to finish the garden sign before Friday.
am\t是（be 的第一人称单数现在式）\tI am ready to carry the box upstairs.
amount\t数量；总额\tA small amount of glue fixed the torn page.
any\t任何；一些\tDo you have any chalk left for the board?
app\t应用程序\tThis app helps us practice new words in pairs.
attack\t攻击；进攻\tThe team practiced a simple attack during practice.
august\t八月\tThe school garden is fullest in August.
ban\t禁止；取缔\tThe park will ban bikes on the narrow path.
bear\t熊\tA brown bear walked along the far riverbank.
been\t是（be 的过去分词）\tThe cookies have been cooling on the rack.
beer\t啤酒\tThis drink is called beer, and it is only for adults.
block\t积木；街区\tWe built a small bridge from each wooden block.
blog\t博客\tShe wrote a short blog about the class garden.
boss\t老板；负责人\tThe shop boss thanked us for fixing the sign.
bowl\t碗\tHe filled the blue bowl with warm soup.
brain\t大脑\tA puzzle can make your brain work in new ways.
brand\t品牌；牌子\tThis brand of pencil sharpens without breaking.
camp\t营地\tOur camp sits beside a quiet stream.
cannot\t不能；不会\tYou cannot enter the lab without an adult.
cap\t帽子；盖子\tA red cap hung on the hook by the door.
career\t职业；生涯\tShe hopes to build a career in marine biology.
cast\t投掷；投射\tThe tall tree cast a cool shadow over the bench.
charge\t充电；收费\tPlease charge the lamp before we leave.
coast\t海岸\tWe collected shells along the rocky coast.
come\t来；到达\tCome to the garden gate after the bell rings.
core\t核心；果核\tThe core of the apple holds the seeds.
credit\t信用；学分；赞扬\tThe class earned credit for cleaning the trail.
crew\t全体工作人员；团队\tThe stage crew moved the chairs quietly.
debt\t债务；欠款\tHe paid his small debt to the library.
did\t做（do 的过去式）\tShe did her homework before dinner.
draw\t画；拉\tDraw a simple map of the playground.
dream\t梦；梦想\tMy dream is to sail across the bay.
edge\t边缘\tA row of flowers grew along the edge of the path.
eight\t八\tEight birds landed on the fence at once.
era\t时代；纪元\tThe old mill belongs to a slower era.
evil\t邪恶；恶\tThe story shows how kindness can defeat evil.
extra\t额外的；多余的\tWe packed an extra pair of socks for the hike.
faith\t信任；信念\tShe kept faith in her team even after a loss.
fake\t假的；伪造的\tThe fake coin looked real until we weighed it.
farm\t农场\tA small farm grows corn behind the school.
female\t女性的；雌性的\tA female cardinal sang from the pine tree.
figure\t数字；人物；图形\tThe final figure on the board was ninety-two.
file\t文件；档案\tPlease put the permission form in this file.
firm\t公司；商行\tThe small firm repairs bicycles and scooters.
flat\t平的\tThe field is flat enough for a soccer game.
flow\t流动；流量\tThe steady flow of the creek turned the little wheel.
fox\t狐狸\tA red fox crossed the field at dusk.
gift\t礼物\tHer gift was a hand-drawn bookmark.
glass\t玻璃；玻璃杯\tHe poured water into a tall glass.
grade\t年级；等级\tOur class planted beans for our science grade.
grand\t宏伟的；盛大的\tThe old hall has a grand wooden staircase.
growth\t成长；增长\tThe chart shows the growth of our garden plants.
hard\t困难的；硬的\tThe wooden bench felt hard after a long walk.
hat\t帽子\tHer straw hat shaded her face from the sun.
hole\t洞；孔\tRainwater filled the small hole near the fence.
host\t主人；主持人\tOur host showed us where to leave our shoes.
hot\t热的；辣的\tThe soup was still hot when we sat down.
hotel\t旅馆；酒店\tThe hotel has a quiet garden behind it.
how\t怎样；如何\tShow me how the new pump works.
iron\t铁；熨斗\tThe old gate was made of heavy iron.
island\t岛\tA tiny island sat in the middle of the lake.
joke\t笑话；玩笑\tHis silly joke made the whole table laugh.
just\t刚刚；只是\tI just finished sharpening my pencil.
kick\t踢\tKick the ball gently toward your partner.
late\t迟到的；晚的\tThe late bus arrived after the rain stopped.
let\t让；允许\tLet the paint dry before you add another color.
loan\t贷款；借出\tThe library gave her a loan of the rare book.
look\t看；看起来\tLook at the clouds before we leave.
mail\t邮件；邮政\tThe mail arrives before noon on weekdays.
may\t可以；可能\tYou may borrow my ruler for this task.
meat\t肉\tThe soup contains potatoes, carrots, and meat.
member\t成员\tEvery member of the club brought a book to share.
mid\t中间的；中部的\tThe mid section of the bridge has a bench.
minute\t分钟\tPlease wait one minute while I find the key.
mix\t混合；搅拌\tMix the flour and water until smooth.
mode\t模式；方式\tThe camera has a special mode for night photos.
moon\t月亮\tThe moon rose above the dark hills.
mouth\t嘴\tHe wiped his mouth after drinking the juice.
nature\t自然；本性\tWe learned to observe nature without disturbing it.
neck\t脖子\tA warm scarf wrapped around her neck.
nice\t友好的；令人愉快的\tOur neighbors are nice to every new family.
nine\t九\tNine students carried the chairs to the hall.
now\t现在\tNow the garden needs water before sunset.
off\t离开；从……脱离\tThe lid came off the jar with one twist.
pack\t打包；收拾\tPack your notebook and pencil case before lunch.
pair\t一双；一对\tI found a pair of gloves on the bench.
path\t小路；路径\tA narrow path leads through the apple trees.
plant\t植物\tThis plant grows well near a sunny window.
pool\t水池；池塘\tThe rain filled the shallow pool by the steps.
port\t港口\tA fishing boat returned to the port at dawn.
prime\t首要的；最好的\tPrime time for picking apples is early autumn.
put\t放；放置\tPut the clean cups back on the shelf.
queen\t女王；王后\tThe queen in the story invited the villagers to a feast.
radio\t收音机；广播\tWe listened to the weather report on the radio.
rain\t雨\tThe gentle rain smelled fresh on the dry soil.
raw\t生的；未加工的\tWash your hands after touching raw dough.
region\t地区；区域\tThis region is known for its windy coast.
result\t结果；成绩\tThe result of the test surprised everyone.
return\t返回；归还\tPlease return the borrowed book by Friday.
review\t复习；回顾\tWe review new words with a quick game.
rid\t摆脱；除去\tWe must get rid of the weeds around the gate.
roll\t滚动；卷\tThe ball began to roll down the slope.
row\t一排；行\tA row of lanterns lit the walkway.
scale\t规模；刻度；天平\tThe map has a scale that shows real distance.
score\t分数；得分\tShe checked her score after the spelling game.
seven\t七\tSeven kites danced above the beach.
smith\t铁匠\tThe village smith repaired the broken plow.
some\t一些；某些\tSome students stayed to water the plants.
stock\t库存；储备\tThe shop keeps extra chalk in stock.
stone\t石头\tA flat stone made a good stepping spot.
suit\t套装；西装\tHe wore a blue suit to the ceremony.
support\t支持；支撑\tWooden posts support the young tree.
sweet\t甜的\tThe ripe peach tasted sweet and juicy.
than\t比；比……更\tThe river is wider than the road beside it.
their\t他们的；她们的\tThe children placed their bags under the tree.
them\t他们；她们；它们（宾格）\tThe guide led them through the quiet garden.
tie\t系；打结\tTie the ribbon around the box before hiding it.
tip\t提示；尖端；小费\tThe first tip helped me solve the puzzle.
true\t真的；真实的\tThis story is based on a true event.
trump\t胜过；打出王牌\tThe final card can trump every other card in play.
user\t用户；使用者\tEvery user should log out after the lesson.
wake\t醒来；唤醒\tThe birds wake us before sunrise.
waste\t浪费\tDo not waste water while brushing your teeth.
wave\t波浪；挥手\tA small wave carried the leaf to the shore.
weird\t奇怪的\tA weird noise came from the old clock.
wet\t湿的\tMy shoes were wet after the walk in the rain.
which\t哪一个；哪些\tWhich of these two roads leads to the station?
wild\t野生的；狂野的\tWild flowers covered the hillside in May.
wood\t木头；树林\tThe table is made of smooth wood.
worse\t更差的；更糟的\tThe second path was worse than the first.
worst\t最差的；最糟的\tThat was the worst storm of the season.
would\t会；将\tI would bring a jacket if I were you.
zone\t区域；地带\tThe reading zone is quiet and bright.
used\t用过的；二手的\tShe donated her used books to the library.
basis\t基础；依据\tThe graph is the basis for our report.
fuel\t燃料\tThe bus needs fuel before the long trip.
hero\t英雄；主角\tThe young hero returned the lost puppy.
fee\t费用\tThere is a small fee for the swimming class.
whole\t全部的；完整的\tWe read the whole story before lunch.
design\t设计；图案\tThe kite has a bright design on its tail.
effect\t影响；效果\tThe new lamp had a warm effect on the room.
trial\t试验；审判\tThe class ran a trial of the new game.
task\t任务\tOur first task is to sort the colored paper.
gap\t缺口；间隔\tA narrow gap in the fence let the cat through.
battle\t战斗；斗争\tThe story tells of a long battle against the storm.
award\t奖项；奖品\tThe team won an award for its clean-up project.
owner\t主人；所有者\tThe owner of the red bike left a note.
metal\t金属\tThe old key is made of metal.
horse\t马\tA brown horse trotted along the fence.
stick\t棍；枝\tHe used a thin stick to support the seedling.
shape\t形状\tThe cloud changed its shape in the wind.
jail\t监狱\tThe sheriff led the thief to the small jail.
mile\t英里\tThe race begins one mile from the park.
nick\t小缺口；刻痕\tA small nick on the cup showed its age.
hip\t髋部；臀部\tShe carried the basket against her hip.
much\t许多；大量\tWe did not have much time before the bell.
young\t年轻的；年幼的\tA young calf slept beside its mother.
program\t节目；程序\tThe school program starts with a short song.
centre\t中心；中央\tA fountain stands in the centre of the square.
leader\t领导者；领队\tThe group leader checked the map before we left.
ah\t啊（表示惊讶或想起）\tAh, I left my umbrella on the bus.
april\t四月\tOur sports day is in April this year.
canada\t加拿大\tMy pen friend in Canada sends me maple-leaf photos.
china\t中国\tChina has long rivers and high mountains.
dr\t博士；医生（称谓）\tDr Lin checked the children's eyes in the school clinic.
europe\t欧洲\tMany old castles stand across Europe.
france\t法国\tA letter from France arrived this morning.
french\t法国的；法语的\tWe learned a short French song in music class.
india\t印度\tIndia is known for its spicy food and colorful festivals.
japan\t日本\tJapan is a country made up of many islands.
june\t六月\tThe summer holiday begins in late June.
london\t伦敦\tThe red double-decker bus is a familiar sight in London.
mr\t先生（称谓）\tMr Wang teaches us how to plant tomatoes.
mrs\t夫人；太太（称谓）\tMrs Green reads us a story every Friday.
ms\t女士（称谓）\tMs Chen leads our after-school art club.
oh\t哦；啊（表示惊讶或明白）\tOh, the moon looks so bright tonight!
paris\t巴黎\tThe Eiffel Tower stands in Paris.
thanks\t谢谢\tThanks for helping me carry the books.
"""


def _parse() -> List[Tuple[str, str, str]]:
    out: List[Tuple[str, str, str]] = []
    for raw in _G1_PLUS_TSV.strip().splitlines():
        parts = raw.split("\t")
        if len(parts) != 3:
            raise ValueError(f"原创 G1 扩充内容行格式错误：{raw!r}")
        out.append((parts[0].strip(), parts[1].strip(), parts[2].strip()))
    return out


G1_PLUS_ENTRIES: List[Tuple[str, str, str]] = _parse()