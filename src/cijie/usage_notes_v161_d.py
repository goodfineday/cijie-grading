"""v1.61 用法易错层扩充 D（第 333–442 个高频缺口词，原创 AI 辅助）。"""
from __future__ import annotations
from typing import Dict, List
_FIELDS = ("word","pos","collocation","collocation_zh","l1_pitfall_zh","register","example_original")
_RAW = r"""
teacher|noun|a teacher of|一位……老师|teacher 可数，a teacher of 后接学科或学生|neutral|She is a teacher of English.
terrible|adjective|terrible + noun|可怕的；糟糕的|terrible 是形容词，terribly 是副词|neutral|We heard terrible news about the storm.
thick|adjective|thick + noun|厚的；浓的|thick 可形容厚度或液体浓度|neutral|The walls are thick and warm.
wise|adjective|wise + noun|明智的|wise 的比较级是 wiser，注意与 wisely 区分|neutral|It was a wise choice to save the money.
anxious|adjective|anxious about|为……担心|anxious about 表示对某事担忧，anxious to do 表示渴望|neutral|She felt anxious about the exam.
beneath|preposition|beneath the tree|在树下|beneath 比 under 正式，多用于书面语|neutral|They rested beneath the tree.
coat|noun|put on a coat|穿上外套|coat 可数，put on 表示穿的动作|neutral|Put on a coat before you go out.
conversation|noun|have a conversation|谈话|conversation 可数，have a conversation with 表示与某人交谈|neutral|We had a short conversation after class.
court|noun|in the court|在球场；在法庭|court 可指球场或法庭，需看语境|neutral|The boys played ball in the court.
entirely|adverb|entirely + adjective|完全地|entirely 修饰形容词或动词，不修饰名词|academic|The plan is entirely different from before.
golden|adjective|golden + noun|金色的；黄金般的|golden 多作比喻或颜色，gold 指金制的|neutral|The field turned golden in autumn.
kill|verb|kill time|消磨时间|kill 是及物动词，kill time 为固定搭配|neutral|He read a magazine to kill time.
mountain|noun|climb a mountain|爬山|mountain 可数，climb a mountain 不加 the|neutral|They plan to climb a mountain this summer.
race|noun|win a race|赢得比赛|race 可数，指赛跑或竞争|neutral|She won a race at the sports meeting.
tail|noun|a tail of|一条……尾巴|tail 可数，注意与 tale 区分拼写|neutral|The dog wagged a tail of curly hair.
thirty|numeral|thirty + plural noun|三十|thirty 后接复数名词|neutral|Thirty pupils joined the choir.
bank|noun|on the bank of|在……岸上|bank 可指河岸或银行，需看语境|neutral|We sat on the bank of the river.
bread|noun|a piece of bread|一片面包|bread 不可数，计量用 a piece of|neutral|She ate a piece of bread for breakfast.
presence|noun|in the presence of|在……面前|presence 不可数，in the presence of 是固定搭配|formal|He spoke calmly in the presence of the class.
promise|verb|promise to|承诺做|promise 后接 to do 或 that 从句|neutral|I promise to return the book tomorrow.
rain|noun|heavy rain|大雨|rain 不可数，修饰用 heavy，不用 big|neutral|Heavy rain stopped the game.
remarked|verb|remarked that|评论说|remark 后接 that 从句或 on sth|formal|She remarked that the garden looked fresh.
rough|adjective|rough + noun|粗糙的；粗略的|rough 可指表面粗糙或估算粗略|neutral|The path is rough and hard to walk.
serious|adjective|serious + noun|严重的；认真的|serious 是形容词，seriously 是副词|neutral|This is a serious problem for the whole team.
silver|noun|silver + noun|银制的；银色的|silver 作定语指银制的，silvery 指银色的|neutral|She keeps her keys on a silver ring.
speech|noun|give a speech|发表演讲|speech 可数，give a speech 不加 the|neutral|He gave a short speech at the meeting.
supper|noun|have supper|吃晚饭|supper 不可数，三餐前不加冠词|neutral|We usually have supper at seven.
surely|adverb|surely + clause|想必；确实|surely 表示推断或强调，不用于否定猜测|neutral|Surely you can find a better way.
surprised|adjective|be surprised at|对……感到惊讶|surprised 修饰人，surprising 修饰事物|neutral|We were surprised at the news.
asleep|adjective|fall asleep|睡着|asleep 是表语形容词，不说 He is asleeping|neutral|The baby fell asleep in the car.
bottom|noun|at the bottom of|在……底部|at the bottom of 指底部位置，不用 in|neutral|The key is at the bottom of the bag.
brave|adjective|brave + noun|勇敢的|brave 是形容词，bravely 是副词|neutral|The brave boy helped the lost child.
clean|verb|clean up|打扫干净|clean 可作动词或形容词，clean up 表示清理|neutral|Please clean up the desk before you leave.
delight|noun|with delight|高兴地|delight 多不可数，with delight 作状语|neutral|The children clapped with delight.
everybody|pronoun|everybody + singular verb|每个人|everybody 作主语谓语用单数，不说 everybody are|neutral|Everybody is ready for the trip.
german|noun|learn German|学习德语|German 指语言或德国人时首字母必须大写|neutral|She is learning German at school.
group|noun|a group of|一群|group 可数，a group of 后接复数名词|neutral|A group of students visited the museum.
meeting|noun|at the meeting|在会上|meeting 可数，at the meeting 指会议现场|neutral|He spoke at the meeting.
opportunity|noun|an opportunity to|做……的机会|opportunity 可数，后接 to do 或 for sth|neutral|This is an opportunity to learn new skills.
plenty|pronoun|plenty of|许多；足够的|plenty of 后接可数和不可数名词，谓语随名词变化|neutral|There is plenty of water in the bottle.
proper|adjective|proper + noun|合适的；恰当的|proper 是形容词，properly 是副词|neutral|Wear proper shoes for the walk.
sign|noun|a sign of|……的迹象|sign 可数，a sign of 表示迹象或标牌|neutral|Dark clouds are a sign of rain.
society|noun|in society|在社会中|society 指社会时通常不加 the|academic|Reading plays an important role in society.
somewhat|adverb|somewhat + adjective|有点；稍微|somewhat 修饰形容词或动词，比 a little 正式|formal|The result was somewhat better than expected.
tiny|adjective|tiny + noun|极小的|tiny 是形容词，比较级 tinier|neutral|A tiny bird landed on the wire.
twelve|numeral|twelve + plural noun|十二|基数词 twelve 后接复数名词|neutral|Twelve months make a year.
weather|noun|the weather|天气|weather 通常不可数，不说 a weather|neutral|The weather is fine today.
angry|adjective|angry with|生……的气|angry with sb 表示对人生气，angry at sth 表示对事生气|neutral|She was angry with herself for being late.
attempt|noun|make an attempt|尝试|attempt 可数，make an attempt to do 表示尝试做|formal|He made an attempt to fix the chair.
blow|verb|blow out|吹灭；吹出|blow 的过去式是 blew，过去分词是 blown|neutral|Please blow out the candles.
building|noun|a tall building|一栋高楼|building 可数，指建筑物或楼房|neutral|A tall building stands near the station.
condition|noun|in good condition|状况良好|condition 可数，in ... condition 表示状态|academic|The old bike is still in good condition.
dream|noun|a dream of|……的梦|dream 可数，a dream of 表示关于……的梦|neutral|She had a dream of flying over the sea.
government|noun|the government|政府|government 作机构时常用 the government，谓语可用单复数|academic|The government built a new library.
interesting|adjective|interesting + noun|有趣的|interesting 修饰事物，interested 修饰人|neutral|We visited an interesting museum.
merely|adverb|merely + verb|仅仅|merely 修饰动词或句子，比 only 正式|formal|He merely smiled and said nothing.
noise|noun|make a noise|发出声音；制造噪音|noise 可数或不可数，make a noise 为固定搭配|neutral|Try not to make a noise in the library.
search|verb|search for|寻找|search 是及物动词，search for 表示寻找某物|neutral|They searched for the lost key.
seat|noun|take a seat|坐下|seat 可数，take a seat 表示请坐|neutral|Please take a seat by the window.
special|adjective|special + noun|特别的|special 是形容词，specially 是副词|neutral|We prepared a special dinner for her.
store|noun|in the store|在商店里|store 可数，in the store 指在店内|neutral|They bought the book in the store.
bent|adjective|be bent on|一心想要|bent 是 bend 的过去式，be bent on 表示决心做|neutral|He was bent on finishing the model.
command|noun|under one's command|由……指挥|command 作名词指命令或指挥，作动词指命令|formal|The team worked under her command.
determined|adjective|be determined to|决心做|determined 后接 to do，不说 determined doing|neutral|She was determined to improve her handwriting.
dozen|numeral|a dozen of|一打|dozen 前有具体数字时不加 s，复数 dozens of 表示许多|neutral|She bought a dozen of fresh eggs.
drawing|noun|a drawing of|一幅……的画|drawing 可数，a drawing of 表示画某物|neutral|The child made a drawing of a cat.
drink|verb|drink water|喝水|drink 的过去式是 drank，过去分词是 drunk|neutral|Remember to drink water during exercise.
farm|noun|on the farm|在农场|farm 可数，on the farm 不加 the|neutral|They grew vegetables on the farm.
fly|verb|fly a kite|放风筝|fly 的过去式是 flew，fly a kite 不加 the|neutral|We fly a kite in the park on windy days.
glance|verb|glance at|瞥一眼|glance at 后接对象，表示快速看一下|neutral|She glanced at the clock and hurried out.
moon|noun|the moon|月亮|世界上独一无二的事物前加 the|neutral|The moon is full tonight.
moral|adjective|moral + noun|道德的|moral 作形容词指道德的，作名词指寓意|academic|The story has a clear moral lesson.
sing|verb|sing a song|唱歌|sing 的过去式是 sang，过去分词是 sung|neutral|They sing a song at the start of class.
stick|noun|a stick|一根棍子|stick 可数，作动词意为粘贴，过去式 stuck|neutral|He used a stick to draw in the sand.
system|noun|a system of|一套……系统|system 可数，a system of 后接复数名词|academic|The school has a system of weekly reviews.
trail|noun|on the trail|在小路上|trail 可数，on the trail 指沿小路|neutral|We saw small prints on the trail.
writing|noun|in writing|以书面形式|writing 指写作时不可数，指作品时可数|academic|Please confirm the plan in writing.
afterwards|adverb|afterwards + clause|之后|afterwards 是副词，不作介词，后不直接接名词|neutral|We had lunch and went for a walk afterwards.
appear|verb|appear to|似乎；出现|appear 作系动词后接形容词，appear to do 表示似乎|neutral|She appears to know the answer.
curious|adjective|curious about|对……好奇|curious about 表示对某事好奇，curious to do 表示渴望知道|neutral|The children are curious about the stars.
ear|noun|in one's ear|在耳边|ear 可数，in one's ear 不加 the|neutral|He whispered a joke in my ear.
evidently|adverb|evidently + clause|显然|evidently 修饰整句，表示根据迹象判断|formal|He was evidently tired after the journey.
evil|adjective|evil + noun|邪恶的|evil 作形容词或名词，注意语境庄重|neutral|The story warns against evil deeds.
excitement|noun|with excitement|兴奋地|excitement 通常不可数，with excitement 作状语|neutral|The students shouted with excitement.
fairy|noun|a fairy tale|童话故事|fairy 可数，fairy tale 是固定搭配|neutral|Grandma told us a fairy tale.
frightened|adjective|be frightened of|害怕|frightened 修饰人，frightening 修饰事物|neutral|The little girl was frightened of the dark.
fun|noun|have fun|玩得开心|fun 不可数，不说 have a fun|neutral|We had fun at the beach.
gate|noun|at the gate|在门口|gate 可数，at the gate 指在入口处|neutral|My father waited at the gate.
mark|noun|a mark on|……上的痕迹|mark 可数，a mark on 表示表面痕迹|neutral|There is a mark on the wall.
nose|noun|on one's nose|在鼻子上|nose 可数，on one's nose 不加 the|neutral|He put a little paint on his nose.
ourselves|pronoun|by ourselves|我们自己|反身代词 ourselves 与主语 we 对应|neutral|We built the model by ourselves.
pair|noun|a pair of|一双；一副|pair 可数，a pair of 后接复数名词|neutral|She bought a pair of shoes.
perfectly|adverb|perfectly + adjective|完全地；完美地|perfectly 修饰形容词或动词，perfect 是形容词|neutral|The plan fits perfectly with our needs.
scene|noun|at the scene|在现场|scene 可数，at the scene 指现场|neutral|The police arrived at the scene quickly.
skin|noun|on the skin|在皮肤上|skin 可指皮肤时不可数，指外皮时可数|neutral|The cream left a cool feel on the skin.
smoke|noun|a cloud of smoke|一团烟雾|smoke 多不可数，cloud of smoke 表示数量|neutral|A cloud of smoke rose from the fire.
success|noun|a great success|巨大的成功|success 指成功时不可数，指成功的事时可数|neutral|The school play was a great success.
america|noun|in America|在美洲；在美国|America 首字母大写，注意与 American 区分|neutral|They travelled across America by train.
buy|verb|buy for|给……买|buy sb sth 或 buy sth for sb|neutral|She bought a gift for her friend.
childhood|noun|in childhood|在童年|childhood 通常不可数，in childhood 不加 the|neutral|He learned to swim in childhood.
difficulty|noun|have difficulty in|做……有困难|have difficulty in doing 或 have difficulty with sth|neutral|She had difficulty in solving the problem.
fancy|adjective|fancy + noun|精致的；花哨的|fancy 作形容词指精致的，作动词指想要|neutral|They stayed in a fancy hotel by the sea.
gray|adjective|gray + noun|灰色的|gray 是美式拼写，英式写作 grey|neutral|He wore a gray sweater.
guard|noun|a guard at|一名……警卫|guard 可数，a guard at 表示某处警卫|neutral|A guard at the gate checked our tickets.
loud|adjective|loud + noun|响亮的|loud 是形容词，loudly 是副词|neutral|We heard a loud knock at the door.
machine|noun|a machine for|一台……机器|machine 可数，a machine for doing 表示用途|neutral|The factory bought a machine for cutting wood.
perfect|adjective|perfect + noun|完美的|perfect 本身已含“完全”，一般不与 very 连用|neutral|The weather is perfect for a picnic.
proud|adjective|be proud of|为……骄傲|proud of 后接人或事物，proud to do 表示自豪做|neutral|Her parents are proud of her progress.
sad|adjective|sad + noun|悲伤的|sad 的比较级是 sadder，注意双写 d|neutral|The ending of the story made us sad.
speed|noun|at a speed of|以……速度|at a speed of 后接具体速度|neutral|The train runs at a speed of two hundred kilometres an hour.
"""
USAGE_V161_D_ROWS: List[Dict[str, str]] = []
for _line in _RAW.strip().splitlines():
    _line = _line.strip()
    if not _line:
        continue
    _parts = _line.split("|")
    if len(_parts) != len(_FIELDS):
        raise ValueError(f"bad usage row ({len(_parts)} fields): {_line[:80]}")
    USAGE_V161_D_ROWS.append(dict(zip(_FIELDS, _parts)))
