"""v1.61 用法易错层扩充 C（第 223–332 个高频缺口词，原创 AI 辅助）。"""
from __future__ import annotations
from typing import Dict, List
_FIELDS = ("word","pos","collocation","collocation_zh","l1_pitfall_zh","register","example_original")
_RAW = r"""
grass|noun|on the grass|在草地上|grass 通常不可数，不说 on the grasses|neutral|The children sat on the grass.
news|noun|a piece of news|一条新闻|news 不可数，不说 a news 或 two news|neutral|She shared a piece of news with us.
seven|numeral|seven + plural noun|七个|基数词 seven 后接复数名词|neutral|Seven students passed the test.
sharp|adjective|sharp + noun|锋利的；敏锐的|sharp 可指刀刃锋利或感官敏锐|neutral|The knife is sharp enough to cut bread.
simple|adjective|simple + noun|简单的|simple 的比较级是 simpler，不说 more simple|neutral|The task looks simple at first.
step|noun|step by step|一步一步地|step by step 是固定短语，作状语|neutral|Learn the words step by step.
surprise|noun|to one's surprise|令某人惊讶的是|to one's surprise 用所有格，不用 to one surprise|neutral|To our surprise, the old map proved useful.
west|noun|in the west of|在……西部|内部西部用 in the west of，境外用 to the west of|neutral|The town is in the west of the province.
colonel|noun|Colonel + surname|上校|colonel 拼写与读音不对应，注意读作 /ˈkɜːnl/|neutral|Colonel Smith led the parade.
desire|noun|a desire to|做……的愿望|desire 后接 to do 或 for sth，不说 desire doing|neutral|She had a desire to learn another language.
eight|numeral|eight + plural noun|八个|基数词 eight 后接复数名词|neutral|Eight books fit on the shelf.
gun|noun|a toy gun|一把玩具枪|gun 可数，注意与 water gun 等复合词搭配|neutral|The boy played with a toy gun.
joy|noun|with joy|高兴地|joy 多不可数，表示具体乐事时可数|neutral|The children jumped with joy.
laugh|verb|laugh at|嘲笑；因……笑|laugh at 表示嘲笑，laugh with 表示与某人一起笑|neutral|Do not laugh at others by mistake.
milk|noun|a glass of milk|一杯牛奶|milk 不可数，计量用 a glass of 等|neutral|She drinks a glass of milk every morning.
third|numeral|the third + noun|第三个|序数词前通常加 the，third 表示第三|neutral|The third question is harder.
art|noun|art class|美术课|art 指艺术时不可数，art class 前通常不加 the|neutral|We painted leaves in art class.
battle|noun|win a battle|赢得一场战斗|battle 可数，常与 win/lose 搭配|neutral|The team won an important battle in the game.
bound|adjective|be bound to|一定会|be bound to 后接动词原形，表示必然|neutral|Hard work is bound to help.
carefully|adverb|carefully + verb|仔细地|carefully 修饰动词，careful 是形容词|neutral|Please read the instructions carefully.
figure|noun|a figure of|一个……的形象|figure 可指人物、数字或图形，需看语境|neutral|The figure on the wall is a simple circle.
lake|noun|by the lake|在湖边|lake 可数，by the lake 指湖边|neutral|We had a picnic by the lake.
move|verb|move to|搬到；移动到|move to 后接地点，move in 表示搬入|neutral|They will move to a new house next month.
music|noun|listen to music|听音乐|music 不可数，不说 listen to a music|neutral|He likes to listen to music before bed.
picture|noun|draw a picture|画画|picture 可数，draw a picture of 表示画……的图|neutral|She drew a picture of her family.
rich|adjective|rich in|富含……的|rich in 后接营养或资源，不接 with|neutral|This fruit is rich in vitamin C.
secret|noun|keep a secret|保守秘密|secret 作名词可数，keep a secret 不加 the|neutral|Can you keep a secret?
usual|adjective|as usual|照常|as usual 是固定短语，usual 前不加 the|neutral|As usual, he arrived early.
begin|verb|begin with|从……开始|begin 后接 to do 或 doing，begin with 表示以……开始|neutral|The lesson will begin with a short review.
edge|noun|at the edge of|在……边缘|at the edge of 后接具体事物，不用 in|neutral|A small boat stayed at the edge of the lake.
grow|verb|grow into|长成；成长为|grow 的过去式是 grew，过去分词是 grown|neutral|The small plant grew into a strong tree.
immediately|adverb|immediately + verb|立刻|immediately 修饰动词或句子，不修饰名词|academic|She immediately answered the question.
information|noun|a piece of information|一条信息|information 不可数，不说 an information|academic|Here is a piece of information you need.
middle|noun|in the middle of|在……中间|in the middle of 指空间或过程中央|neutral|A desk stands in the middle of the room.
pleasant|adjective|pleasant + noun|令人愉快的|pleasant 修饰事物，pleased 修饰人的感受|neutral|We had a pleasant walk in the park.
silent|adjective|keep silent|保持安静|silent 是形容词，silently 是副词|neutral|Please keep silent during the reading time.
train|noun|by train|乘火车|交通方式用 by + 交通工具单数，不加冠词|neutral|They travelled to the city by train.
usually|adverb|usually + verb|通常|usually 位于实义动词前、be 动词后|neutral|She usually walks to school.
ahead|adverb|ahead of|在……前面；领先|ahead of 是固定搭配，后接宾语|neutral|The guide walked ahead of the group.
catch|verb|catch up with|赶上|catch 的过去式是 caught，catch up with 后接人或事物|neutral|Hurry, or you will not catch up with them.
note|noun|take notes|记笔记|note 可数，take notes 用复数|neutral|Please take notes during the talk.
notice|verb|notice that|注意到|notice 后接 that 从句或宾语，不接 to do|neutral|I noticed that the door was open.
rock|noun|a big rock|一块大石头|rock 可数，指石头；也可作不可数名词指岩石|neutral|The child sat on a big rock.
single|adjective|a single + noun|一个|single 强调只有一个，后接单数名词|neutral|She did not make a single mistake.
sunday|noun|on Sunday|在星期日|星期几前用 on，专有名词首字母大写|neutral|We visit our grandparents on Sunday.
tall|adjective|tall + noun|高的|tall 多形容人、树或建筑，high 多形容位置|neutral|The tall boy helped reach the book.
write|verb|write to|给……写信|write to sb 表示给某人写信，write down 表示写下|neutral|She writes to her friend every month.
breath|noun|take a deep breath|深呼吸|breath 是名词，breathe 是动词|neutral|Take a deep breath before you speak.
electronic|adjective|electronic + noun|电子的|electronic 是形容词，electricity 是名词|neutral|The electronic clock needs a new battery.
fish|noun|a fish|一条鱼|fish 作鱼肉时不可数，作活鱼时复数可用 fish|neutral|We saw a fish jump out of the water.
heaven|noun|in heaven|在天堂；在天上|heaven 作宗教或文学用语，通常不加 the|neutral|The old song speaks of peace in heaven.
neck|noun|around the neck|围着脖子|neck 可数，around one's neck 表示围绕颈部|neutral|She wore a scarf around her neck.
pocket|noun|in the pocket|在口袋里|pocket 可数，in one's pocket 不加 the|neutral|He put the key in his pocket.
tea|noun|a cup of tea|一杯茶|tea 通常不可数，计量用 a cup of|neutral|Would you like a cup of tea?
training|noun|training course|培训课程|training 作名词指训练，常作定语|neutral|She joined a training course for new teachers.
car|noun|by car|乘汽车|by car 不加冠词，in the car 指在车内|neutral|They went to the seaside by car.
dry|adjective|dry + noun|干的|dry 的比较级是 drier，注意 y 变 i|neutral|The towel is dry now.
glass|noun|a glass of|一杯|glass 指玻璃杯可数，指玻璃材料时不可数|neutral|Please bring me a glass of water.
hat|noun|wear a hat|戴帽子|英语中帽子用 wear，不用 put on a hat 表示状态|neutral|He wears a hat in strong sunlight.
hole|noun|a hole in|一个洞|hole 可数，in the wall 表示墙上有个洞|neutral|There is a small hole in the wall.
latter|adjective|the latter|后者|the latter 指两者中的后者，与 the former 相对|academic|Of the two plans, the latter seems simpler.
lie|verb|lie down|躺下|lie 表示躺时过去式是 lay，表示撒谎时过去式是 lied|neutral|She felt tired and decided to lie down.
object|noun|a small object|一件小物件|object 可数，作动词时重音在后表示反对|neutral|The museum showed a small stone object.
officer|noun|a police officer|一名警察|officer 可指军官或警官，police officer 更常用|neutral|A police officer helped the child cross the road.
page|noun|on page ten|第十页|页码表达用 on page + 数字，不加 the|neutral|Open your book on page ten.
song|noun|sing a song|唱一首歌|song 可数，sing a song 不加 the|neutral|The class sang a song together.
touch|verb|touch + noun|触摸|touch 是及物动词，不接 to，keep in touch 表示保持联系|neutral|Please do not touch the paintings.
appearance|noun|in appearance|在外表上|appearance 指外观时不可数，指出现时可数|neutral|In appearance, the two stones look alike.
cross|verb|cross the road|过马路|cross 是动词，across 是介词，不说 cross across|neutral|Look both ways before you cross the road.
darkness|noun|in the darkness|在黑暗中|darkness 不可数，in the darkness 不加 the|neutral|The stars shone in the darkness.
expression|noun|an expression of|一种……的表情|expression 可数，指表情或表达方式|neutral|Her face wore an expression of calm.
impossible|adjective|impossible to|不可能做|impossible 后接 to do，不用 impossible doing|neutral|It is impossible to finish the work in an hour.
journey|noun|on a journey|在旅途中|journey 可数，on a journey 表示在旅行中|neutral|They met a kind family on a journey.
nurse|noun|a nurse|一名护士|nurse 可数，复数是 nurses|neutral|A nurse took the child's temperature.
particular|adjective|in particular|尤其；特别|in particular 是固定短语，后接被强调内容|academic|I like fruit, in particular apples.
peace|noun|in peace|平静地；和平地|peace 不可数，in peace 不加 the|neutral|They lived in peace by the sea.
pleased|adjective|be pleased with|对……满意|pleased 修饰人的感受，pleasant 修饰事物|neutral|The teacher was pleased with our work.
remain|verb|remain silent|保持沉默|remain 作系动词后接形容词，不用 remain to be silent|neutral|He chose to remain silent.
reply|verb|reply to|回复|reply 是不及物动词，接对象要用 reply to|neutral|Please reply to this message before Friday.
sand|noun|on the sand|在沙滩上|sand 通常不可数，复数 sands 指大片沙地|neutral|The children played on the sand.
shoulder|noun|on one's shoulder|在某人肩上|shoulder 可数，on one's shoulder 不加 the|neutral|The bird sat on his shoulder.
shut|verb|shut the door|关门|shut 的过去式仍是 shut，不写 shutted|neutral|Please shut the door quietly.
simply|adverb|simply + verb|简单地；只是|simply 修饰动词或整个句子，simple 是形容词|neutral|She simply forgot to bring her book.
working|adjective|working day|工作日|working 作形容词指工作的，也可作动名词|neutral|Monday is a busy working day for us.
worse|adjective|worse than|比……更差|worse 是 bad 的比较级，不与 more 连用|neutral|The weather today is worse than yesterday.
animal|noun|a wild animal|一只野生动物|animal 可数，an animal 不用 a|neutral|A wild animal appeared near the field.
ball|noun|play ball|打球；玩球|play ball 中 ball 不加冠词，play with a ball 指玩球|neutral|The children went out to play ball.
breakfast|noun|have breakfast|吃早餐|三餐前不加冠词，have breakfast 不加 the|neutral|We have breakfast together at seven.
cloth|noun|a piece of cloth|一块布|cloth 指布料时不可数，指抹布时可数|neutral|She wiped the table with a piece of cloth.
crowd|noun|a crowd of|一群|crowd 可数，a crowd of 后接复数名词|neutral|A crowd of people waited at the gate.
dress|noun|a red dress|一条红裙子|dress 作连衣裙可数，作衣服统称不可数|neutral|She wore a red dress to the party.
effort|noun|make an effort|努力|effort 可数，make an effort to do 表示努力做|neutral|Please make an effort to arrive on time.
exactly|adverb|exactly + adjective|恰好；完全|exactly 修饰形容词或动词，也可表示同意|neutral|The box is exactly the right size.
foundation|noun|the foundation of|……的基础|foundation 指基础可数，指基金会可数|neutral|Reading is the foundation of learning.
hurt|verb|hurt oneself|伤到自己|hurt 的过去式仍是 hurt，不写 hurted|neutral|Be careful not to hurt yourself.
nobody|pronoun|nobody + singular verb|没有人|nobody 作主语谓语用单数，不说 nobody are|neutral|Nobody knows the answer.
pain|noun|a pain in|……疼痛|pain 可数或不可数，in the leg 表示疼痛部位|neutral|She felt a pain in her knee.
pale|adjective|pale + noun|苍白的|pale 可形容脸色或颜色浅，比较级 paler|neutral|He looked pale after the long ride.
path|noun|along the path|沿着小路|path 可数，along the path 表示沿路|neutral|We walked along the path to the lake.
quietly|adverb|quietly + verb|安静地|quietly 修饰动词，quiet 是形容词|neutral|The students read quietly in class.
scarcely|adverb|scarcely + verb|几乎不；刚……就|scarcely 表示否定“几乎不”，常与 when 连用|neutral|He had scarcely arrived when the bell rang.
sick|adjective|be sick|生病；恶心|sick 可作表语或定语，ill 多作表语|neutral|She stayed home because she felt sick.
various|adjective|various + plural noun|各种各样的|various 后接复数名词，不说 various of|neutral|Various books are on the display table.
action|noun|take action|采取行动|action 作行为可数，take action 不加 the|neutral|We must take action to protect the trees.
beauty|noun|the beauty of|……的美|beauty 指美通常不可数，指美人或美物可数|neutral|We enjoyed the beauty of the lake.
break|verb|break down|出故障；分解|break 的过去式是 broke，过去分词是 broken|neutral|The old bike broke down on the way.
cabin|noun|a small cabin|一间小木屋|cabin 可数，常指小木屋或船舱|neutral|They stayed in a small cabin near the forest.
difficult|adjective|difficult to|难以……|difficult 后接 to do，不说 difficult doing|neutral|The question is difficult to answer.
fifty|numeral|fifty + plural noun|五十|fifty 后接复数名词，注意 y 变 ie 加 ty 的拼写|neutral|Fifty students joined the clean-up.
generally|adverb|generally speaking|一般来说|generally speaking 是独立短语，修饰整句|academic|Generally speaking, the plan works well.
"""
USAGE_V161_C_ROWS: List[Dict[str, str]] = []
for _line in _RAW.strip().splitlines():
    _line = _line.strip()
    if not _line:
        continue
    _parts = _line.split("|")
    if len(_parts) != len(_FIELDS):
        raise ValueError(f"bad usage row ({len(_parts)} fields): {_line[:80]}")
    USAGE_V161_C_ROWS.append(dict(zip(_FIELDS, _parts)))

