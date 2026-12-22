"""G1 小学低段 400 词原创中文释义与原创例句（v1.16）。

所有释义与例句由本项目独立撰写，不使用任何教材课文、词典释义或第三方例句。
条目格式：word<TAB>meaning_zh<TAB>example_original
"""

from __future__ import annotations

from typing import List, Tuple

_G1_TSV = """
a\t一个（用于辅音音素开头的词前）\tA red boat rested by the lake.
go\t去；走；进行\tWe go to the park after school on Fridays.
ten\t十\tTen small lanterns hung along the garden path.
act\t行动；行为；表演\tOne small act of kindness changed her morning.
action\t行动；动作\tThe team made a plan and put it into action.
ago\t以前\tWe moved to this town two years ago.
ahead\t在前面；向前；提前\tThe road curves ahead, so please drive slowly.
aid\t帮助；援助\tA first-aid kit can aid someone in a minor accident.
air\t空气；空中\tFresh air filled the room when we opened the window.
album\t专辑；相册\tShe put our summer photos in a blue album.
all\t全部；所有\tAll the students brought a pencil to class.
an\t一个（用于元音音素开头的词前）\tAn orange rolled under the table.
and\t和；并且\tTom opened the box and found a small note.
are\t是（be 的复数或第二人称现在式）\tThe keys are on the hook by the door.
area\t地区；区域；面积\tKeep your lunch in a dry area of the bag.
arm\t手臂\tHe carried the box under his right arm.
art\t艺术；美术；技艺\tThe wall is covered with art made by local children.
as\t作为；像；当……时\tAs the sun rose, the fog slowly disappeared.
at\t在（某处或某时）\tWe will meet at the library after lunch.
band\t乐队；带子\tThe school band played three songs at the fair.
bank\t银行；河岸\tWe sat on the bank and watched the ducks.
bar\t条；棒；酒吧\tHe broke a small bar of chocolate in half.
base\t基础；底部；基地\tThe lamp has a heavy base so it will not tip.
be\t是；成为；存在\tPlease be quiet while the baby sleeps.
beach\t海滩\tWe collected smooth stones along the beach.
bed\t床；花坛\tThe cat curled up at the foot of the bed.
best\t最好的；最好的人或物\tHer best drawing won a place on the wall.
bet\t打赌；赌注\tI bet the blue team will score first.
bill\t账单；纸币\tDad paid the electricity bill before Friday.
bit\t一点；小块\tAdd a bit of salt to the soup.
board\t木板；黑板；董事会\tThe teacher wrote the new words on the board.
box\t盒子；箱子\tPlease put the old toys in this box.
break\t休息；中断；打破\tLet's take a short break after the next page.
but\t但是\tThe shoes were pretty, but they did not fit.
by\t在……旁边；通过；由\tThe little girl sat by the window and read.
can\t能；可以；罐头\tYou can borrow my umbrella if you bring it back.
card\t卡片；纸牌\tShe wrote a thank-you card for her neighbor.
care\t关心；照料；小心\tHandle the glass bowl with care.
case\t情况；箱子；案件\tIn that case, we should leave a little earlier.
cash\t现金\tHe paid with cash and put the receipt in his pocket.
cause\t原因；导致\tHeavy rain was the cause of the canceled game.
cell\t细胞；小房间；电池\tA plant cell has a wall around it.
center\t中心；中央\tA fountain stands in the center of the square.
chance\t机会；可能性\tTake a chance and try the new recipe.
change\t改变；零钱\tI need some change for the bus fare.
check\t检查；核对；支票\tCheck your answers before you hand in the paper.
chief\t首领；主要的\tThe chief reason for the delay was the storm.
child\t孩子\tEvery child in the group chose a song to sing.
church\t教堂\tAn old stone church stands at the end of the lane.
clean\t干净的；打扫\tPlease keep the kitchen clean after cooking.
clear\t清楚的；晴朗的；清除\tThe instructions are clear enough for everyone to follow.
club\t俱乐部；社团\tOur reading club meets every Wednesday afternoon.
coach\t教练；长途汽车\tThe coach showed us how to hold the bat.
code\t代码；密码；规则\tHe wrote a short code to sort the numbers.
cost\t花费；成本\tThe repair will cost more than we expected.
couple\t一对；几个\tA couple of birds built a nest on the roof.
course\t课程；路线；过程\tShe is taking a painting course this term.
court\t法院；球场；宫廷\tThe children played basketball on the outdoor court.
cup\t杯子；奖杯\tShe poured hot cocoa into a blue cup.
cut\t切；剪；削减\tCut the paper along the dotted line.
dad\t爸爸\tDad fixed the squeaky hinge on the gate.
data\t数据；资料\tWe collected data about the weather for one week.
date\t日期；约会；枣\tWrite today's date in the top corner.
deal\t交易；处理；大量\tThey made a deal to share the book.
dear\t亲爱的；昂贵的\tDear Grandma, thank you for the scarf.
do\t做；干\tPlease do your homework before dinner.
drop\t滴；下降；落下\tA single drop of rain fell on my nose.
due\t到期的；应有的\tThe library book is due on Friday.
earth\t地球；泥土\tThe earth is home to millions of living things.
east\t东方；东部\tThe sun rises in the east.
end\t结束；末端\tWe waited for the end of the long movie.
event\t事件；活动\tThe sports day is our favorite school event.
face\t脸；面对\tA wide smile spread across her face.
fact\t事实；真相\tIt is a fact that ice melts in warm water.
fall\t落下；秋天\tYellow leaves fall from the trees in autumn.
fan\t风扇；粉丝\tA small fan kept us cool in the summer heat.
far\t远的；远\tThe station is not far from our house.
felt\t感觉；毛毡\tShe felt happy when her friend arrived.
field\t田野；场地；领域\tCows grazed in the green field beyond the fence.
film\t电影；胶片\tWe watched a short film about life in the desert.
fire\t火；火灾；解雇\tWe sat around the fire and sang songs.
first\t第一；首先\tShe was the first to finish the puzzle.
five\t五\tFive birds landed on the wire.
fix\t修理；固定\tCan you fix the loose wheel on my bike?
focus\t聚焦；焦点；专注\tIt is hard to focus on reading with so much noise.
food\t食物\tWe packed enough food for the whole afternoon.
for\t为了；给；持续\tI made a card for my teacher.
force\t力量；强迫\tThe wind could force the door open.
form\t形式；表格；形成\tPlease fill out this form with your name and address.
four\t四\tFour cats slept in a row on the fence.
free\t自由的；免费的；空闲的\tThe museum is free on the first Sunday of the month.
from\t从；来自\tThe train from the city arrives at noon.
front\t前面；正面\tA small garden is in front of the house.
full\t满的；完整的\tThe jar is full of colorful buttons.
fun\t乐趣；有趣的\tWe had a lot of fun at the beach.
fund\t基金；资金\tThe school fund will buy new books for the library.
future\t未来\tShe wants to be a doctor in the future.
gain\t获得；增加\tHe hopes to gain more confidence by speaking in class.
gas\t气体；汽油\tThe balloon filled with gas and rose quickly.
get\t得到；到达；变得\tI need to get my coat from the car.
girl\t女孩\tA girl in a yellow hat waved at the bus.
goal\t目标；球门；进球\tOur goal is to read ten short books this month.
gold\t金；黄金；金色的\tThe ring is made of gold, not brass.
great\t伟大的；极好的；大的\tWe had a great view from the top of the hill.
ground\t地面；场地\tThe ground was wet after the night rain.
group\t小组；群体\tEach group will present one page on Friday.
guess\t猜测\tCan you guess which box holds the gift?
had\t有；吃；经历（have 的过去式）\tShe had a warm scarf around her neck.
hair\t头发\tHis hair was still wet from the rain.
half\t一半\tHalf the class chose to walk to the museum.
hall\t大厅；礼堂\tThe concert will begin in the main hall.
has\t有（have 的第三人称单数现在式）\tThe garden has a small apple tree.
have\t有；吃；进行\tWe have enough chairs for everyone.
he\t他\tHe carried his little sister's bag upstairs.
health\t健康\tGood sleep is important for your health.
heat\t热；热量；加热\tThe heat from the stove warmed the kitchen.
her\t她的；她（宾格）\tI gave her a map so she would not get lost.
hi\t嗨；你好\tHe waved and said, "Hi, Mia!"
high\t高的；高度\tA high fence keeps the rabbits out of the garden.
hill\t小山；山丘\tWe rolled down the grassy hill and laughed.
him\t他（宾格）\tThe teacher asked him to read the last line.
his\t他的\tHis notebook has a green cover.
hit\t击打；碰撞；热门\tThe ball hit the fence and bounced back.
hold\t握住；容纳；举行\tPlease hold the door for the person behind you.
hope\t希望\tI hope the rain stops before the picnic.
hour\t小时\tThe train leaves in half an hour.
human\t人；人类的\tEvery human needs clean water and safe shelter.
i\t我\tI wrote a short poem about the sea.
idea\t想法；主意\tYour idea for a class garden sounds wonderful.
if\t如果；是否\tIf it snows, we will build a snowman.
ill\t生病的；坏的\tHe stayed home because he felt ill.
in\t在……里面；在（某段时间）\tThe keys are in the top drawer.
is\t是（be 的第三人称单数现在式）\tThe soup is hot, so stir it slowly.
issue\t问题；议题；发行\tThe class discussed the issue of litter in the park.
it\t它\tThe puppy found a ball and chased it.
its\t它的\tThe tree lost its leaves in the autumn wind.
kid\t小孩\tEvery kid laughed at the puppet show.
lake\t湖\tWe rowed a small boat across the quiet lake.
large\t大的\tA large map hangs beside the classroom door.
last\t最后的；上一个\tWe saved the last piece of cake for Grandpa.
law\t法律；规律\tThe new law protects old forests.
lead\t带领；领先；铅\tShe will lead the group through the museum.
league\t联盟；联赛\tOur school joined a local reading league.
least\t最少；最小\tOf all the chores, he likes washing dishes least.
left\t左边的；剩下；离开\tTurn left at the bakery and walk two blocks.
leg\t腿\tThe table has one short leg, so it wobbles.
less\t更少；较少\tThis route takes less time than the other one.
level\t水平；级别；楼层\tThe game has a new level with a moving bridge.
life\t生活；生命\tSea turtles begin life on a sandy beach.
light\t光；灯；轻的\tPlease turn off the light when you leave.
like\t喜欢；像\tI like to draw boats, but my brother draws trains.
line\t线；队伍；台词\tDraw a straight line under the date.
link\t连接；链接\tThe bridge provides a link between the two villages.
list\t名单；清单\tShe made a list of things to pack for camp.
lord\t领主；主人；勋爵\tThe old story tells of a kind lord and his castle.
loss\t损失；失去\tThe team felt the loss, but they shook hands with the winners.
lost\t丢失的；迷路的\tWe found the lost kitten under the porch.
lot\t许多；一块地\tThere is a lot of snow on the roof.
low\t低的；低声的\tThe bench is too low for the tall table.
luck\t运气\tGood luck with your violin test today!
male\t男性的；雄性的\tThe male bird has brighter feathers than the female.
man\t男人；人\tAn old man fed the pigeons in the square.
march\t行进；游行；三月\tThe children march into the hall in two lines.
market\t市场；集市\tWe bought fresh peaches at the Saturday market.
mass\t大量；质量；群众\tA mass of dark clouds gathered above the sea.
match\t比赛；火柴；匹配\tThe tennis match lasted almost two hours.
matter\t事情；物质；要紧\tThis small matter can wait until tomorrow.
me\t我（宾格）\tPlease pass me the blue cup.
means\t方法；手段\tA bicycle is a clean means of getting to school.
media\t媒体\tThe story appeared in several newspapers and other media.
men\t男人们\tTwo men repaired the road outside our school.
middle\t中间；中部\tThe table stands in the middle of the room.
mind\t头脑；介意\tA quiet walk can clear your mind.
miss\t错过；想念；小姐\tHurry, or we will miss the first bus.
model\t模型；榜样；模特\tHe built a model of a windmill from wood.
mom\t妈妈\tMom packed apples and sandwiches for our trip.
month\t月；月份\tWe will visit Grandma next month.
more\t更多；更\tWould you like some more soup?
movie\t电影\tThe whole family watched a funny movie on Friday.
my\t我的\tMy umbrella is the one with yellow stripes.
name\t名字；命名\tWrite your name at the top of the page.
need\t需要\tThe plants need water every morning.
net\t网\tThe fisherman mended his net before sunrise.
news\t新闻；消息\tThe news about the school play spread quickly.
next\t下一个；紧接着\tThe next train arrives at ten past four.
no\t不；没有\tThere is no milk left in the fridge.
north\t北方；北部\tA cold wind blows from the north in winter.
not\t不；没有\tThe store is not open on Sunday mornings.
note\t笔记；便条；注意\tHe left a note on the table to remind us.
number\t数字；号码；数量\tWrite the number of books you read this week.
of\t……的；属于\tThe cover of the book is torn.
oil\t油；石油\tAdd a little oil to the pan before frying.
ok\t好的；可以\tIs it okay if I open the window?
on\t在……上面；开启\tThe cat is sleeping on the warm rug.
one\t一；一个\tOne bird sat on the fence and sang.
online\t在线的；网上的\tThe library lets us renew books online.
only\t只有；唯一的\tOnly two cookies were left on the plate.
or\t或者；还是\tWould you like tea or juice?
order\t顺序；订单；命令\tPut the cards in alphabetical order.
our\t我们的\tOur garden is full of yellow flowers.
out\t外面；出去\tThe children ran out to play in the snow.
own\t自己的；拥有\tShe drew the picture on her own.
pain\t疼痛；痛苦\tHe felt a sharp pain in his ankle after the fall.
paper\t纸；报纸；论文\tUse a sheet of paper to fold a paper boat.
park\t公园；停车\tWe flew a kite in the park after school.
part\t部分；角色\tThe best part of the trip was the boat ride.
pass\t传递；通过；经过\tPlease pass the bread to your aunt.
peace\t和平；平静\tEveryone hoped for peace and quiet after the storm.
people\t人们\tMany people came to watch the parade.
period\t一段时间；句号\tWe stayed quiet for a short period while the teacher read.
person\t人\tA kind person helped us carry the groceries.
photo\t照片\tShe took a photo of the sunset over the river.
pick\t挑选；采摘\tWe pick strawberries every June.
piece\t一块；一片\tHe ate a piece of toast and drank his milk.
place\t地方；放置\tThis is a good place for a picnic.
plan\t计划；打算\tOur plan is to visit the museum first.
point\t点；观点；指向\tThe teacher used a red pin to mark the point on the map.
pop\t流行音乐；砰的一声\tMy sister listens to pop while she cleans her room.
post\t邮寄；帖子；柱子\tPlease post the letter before noon.
power\t力量；电力；权力\tThe storm cut the power to our street.
press\t按压；新闻界\tPress the green button to start the machine.
push\t推；推动\tPush the door gently and it will open.
quick\t快的；迅速的\tWe took a quick walk to the corner shop.
race\t比赛；赛跑；种族\tThe school race starts at nine in the morning.
range\t范围；一系列\tThe shop sells a wide range of art supplies.
rare\t稀有的；罕见的\tIt is rare to see snow in this warm town.
rate\t比率；速度；评价\tThe bus moves at a slow rate in heavy traffic.
reason\t原因；理由\tGive one reason why you like this story.
record\t记录；唱片；录制\tKeep a record of the books you finish.
report\t报告；报道\tOur group will write a short report about recycling.
rest\t休息；剩余部分\tTake a short rest before the next game.
right\t右边的；正确的；权利\tRaise your right hand if you know the answer.
rise\t上升；升起\tWe watched the sun rise behind the hills.
risk\t风险；冒险\tWalking on the icy path carries some risk.
rock\t岩石；石头；摇滚\tA smooth rock skipped across the water.
role\t角色；作用\tShe played the role of a brave sailor in the play.
room\t房间；空间\tThere is enough room for one more chair.
rose\t玫瑰；升起（rise 的过去式）\tA red rose grew beside the garden gate.
rule\t规则；统治\tFollow the rule of raising your hand before speaking.
sale\t销售；特卖\tThe bookstore has a sale on notebooks this week.
same\t相同的\tWe chose the same color for our kites.
saw\t锯子；看见（see 的过去式）\tHe used a saw to cut the board in half.
say\t说；表达\tPlease say your name clearly for the recording.
scene\t场景；现场\tThe last scene of the play takes place at a train station.
season\t季节\tAutumn is my favorite season because the air is cool.
seat\t座位；使就座\tPlease take a seat near the window.
second\t第二；秒\tShe finished the puzzle in less than a minute, then tried a second one.
see\t看见；明白\tWe can see the lighthouse from our window.
self\t自我；本人\tA short rest helped him feel like his old self again.
sense\t感觉；意义；判断\tShe had a strong sense that someone was following her.
series\t系列；一连串\tWe watched a series of short films about ocean life.
set\t一套；放置；设定\tHe bought a set of colored pencils for art class.
share\t分享；份额\tI will share my apple with my little brother.
she\t她\tShe paints pictures of birds and flowers.
ship\t船；运送\tThe ship carried tea and spices across the sea.
shut\t关闭\tPlease shut the gate when you leave.
side\t边；侧面\tThe shop is on the other side of the street.
sign\t标志；签名；迹象\tA sign near the pond says, "Do not feed the ducks."
sir\t先生\t"Excuse me, sir," said the boy, "you dropped your glove."
site\t地点；网站\tThe old mill site is now a quiet garden.
six\t六\tThere are six eggs in the basket.
size\t尺寸；大小\tWhat size are your new shoes?
skin\t皮肤；果皮\tThe lemon's yellow skin smells fresh.
so\t所以；如此\tIt was raining, so we played cards inside.
son\t儿子\tTheir son plays the trumpet in the school band.
sort\t种类；整理\tWhat sort of music do you like?
soul\t灵魂；心灵\tThe quiet song touched her soul.
sound\t声音；听起来\tA soft sound came from the box.
source\t来源；源头\tThe river's source is high in the mountains.
south\t南方；南部\tThey grew oranges in the warm south.
space\t空间；太空\tLeave some space between the chairs.
spot\t地点；斑点；发现\tWe found a shady spot under the tree.
staff\t员工；全体职员\tThe library staff helped us find the old maps.
start\t开始；起点\tThe race will start when the bell rings.
state\t州；状态；陈述\tThe lake is in a beautiful state this spring.
step\t步骤；台阶；迈步\tOne step at a time will get you to the top.
stop\t停止；车站\tThe bus will stop outside the hospital.
store\t商店；储存\tWe bought bread at the corner store.
street\t街道\tOur street is full of birds in the early morning.
stuff\t东西；材料\tPlease clear your stuff off the table.
style\t风格；样式\tHer writing style is clear and gentle.
super\t超级的；极好的\tWe had a super time at the science fair.
sure\t确信的；当然\tAre you sure this is the right road?
table\t桌子；表格\tThe map is spread out on the table.
talk\t谈话；演讲\tWe had a long talk about our favorite books.
tax\t税\tThe price includes a small tax.
tea\t茶\tGrandma poured hot tea into two cups.
team\t团队；队伍\tOur team worked together to build the bridge.
term\t学期；术语；期限\tThe new term begins on Monday.
test\t测试；考试\tWe have a short spelling test every Friday.
text\t文本；发短信\tRead the text carefully before answering the question.
thank\t感谢\tI want to thank you for helping me.
that\t那个；那\tThat book on the shelf belongs to me.
the\t这个；那个（定冠词）\tThe moon looked huge tonight.
they\t他们；她们；它们\tThey planted six trees along the path.
third\t第三；三分之一\tOur house is the third one on the left.
this\t这个；这\tThis puzzle has a missing piece.
three\t三\tThree ducks swam across the pond.
title\t标题；称号\tThe title of the story is "The Lost Key."
to\t到；向；对于\tWe walked to the park after lunch.
top\t顶部；最高的\tA flag flies at the top of the hill.
tour\t参观；旅行\tWe took a tour of the old castle.
town\t城镇\tThe town has a library, a market, and a small cinema.
track\t轨道；小道；追踪\tThe runners raced around the track.
trade\t贸易；交换\tThe two towns trade fruit for fresh fish.
trip\t旅行；绊倒\tOur class trip to the museum was fun.
truth\t真相；真实\tHe finally told the truth about the broken vase.
tv\t电视\tWe watched a nature program on TV.
two\t二\tTwo yellow birds sat on the wire.
type\t类型；打字\tWhat type of soup do you like?
union\t联盟；工会；结合\tThe club is a union of students who love chess.
unit\t单位；单元\tA meter is a unit of length.
up\t向上；起来\tThe balloon floated up into the sky.
us\t我们（宾格）\tThe guide showed us the secret garden.
use\t使用；用途\tMay I use your eraser for a moment?
value\t价值；重视\tThis old coin has great value to my family.
van\t厢式货车\tA delivery van stopped in front of the shop.
video\t视频；录像\tWe made a short video of our science project.
view\t风景；观点；观看\tThe view from the bridge is lovely at sunset.
visit\t参观；拜访\tWe plan to visit our cousins next weekend.
vote\t投票；选票\tEach student will vote for a class leader.
wall\t墙\tA colorful map hangs on the wall.
want\t想要\tI want a glass of cold water.
was\t是（be 的单数过去式）\tThe soup was too hot to eat.
watch\t手表；观看\tMy grandfather gave me his old watch.
way\t方法；道路\tCan you show me the way to the station?
we\t我们\tWe made paper boats and raced them.
web\t网；网络\tA spider built a web between two branches.
were\t是（be 的复数过去式）\tThe cookies were still warm from the oven.
west\t西方；西部\tThe sun sets in the west.
what\t什么\tWhat is inside the small wooden box?
when\t当……时；什么时候\tWhen the bell rings, we line up outside.
who\t谁\tWho left this umbrella by the door?
wife\t妻子\tHis wife is a doctor at the village clinic.
will\t将；会；意愿\tI will water the plants tomorrow morning.
wish\t愿望；希望\tShe made a wish before blowing out the candles.
with\t和；带着；用\tI wrote the letter with a blue pen.
woman\t女人\tA woman in a green coat opened the door.
women\t女人们\tTwo women sold flowers at the market.
word\t词；话语\tWrite each new word in your notebook.
world\t世界\tChildren around the world love to fly kites.
worth\t值得；价值\tThis old book is worth keeping.
wow\t哇（表示惊讶）\t"Wow!" said Ben when he saw the huge pumpkin.
yeah\t是的；对\t"Yeah, I can come," said Mia.
you\t你；你们\tYou can borrow my blue pen.
your\t你的；你们的\tPut your coat on the hook.
"""


def _parse() -> List[Tuple[str, str, str]]:
    out: List[Tuple[str, str, str]] = []
    for raw in _G1_TSV.strip().splitlines():
        parts = raw.split("\t")
        if len(parts) != 3:
            raise ValueError(f"原创 G1 内容行格式错误：{raw!r}")
        out.append((parts[0].strip(), parts[1].strip(), parts[2].strip()))
    return out


G1_ENTRIES: List[Tuple[str, str, str]] = _parse()