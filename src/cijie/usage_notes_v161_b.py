"""v1.61 用法易错层扩充 B（第 113–222 个高频缺口词，原创 AI 辅助）。"""
from __future__ import annotations
from typing import Dict, List
_FIELDS = ("word","pos","collocation","collocation_zh","l1_pitfall_zh","register","example_original")
_RAW = r"""
illustration|noun|an illustration of|一幅……插图|illustration 可数，指具体插图或例证|academic|The book opens with an illustration of a leaf.
window|noun|look out of the window|从窗户向外看|窗外用 out of the window，不用 through the window|neutral|She looked out of the window at the rain.
english|noun|in English|用英语|表示用某种语言用 in，不用 with|neutral|Please answer the question in English.
past|preposition|walk past|走过|past 作介词直接接宾语，不说 walk pass the shop|neutral|We walk past the library every day.
quickly|adverb|quickly + verb|快速地|quickly 修饰动词，quick 是形容词|neutral|She quickly found the right page.
guess|verb|guess what|猜猜看|guess 后接宾语从句或 what，口语中可单独使用|neutral|Guess what happened at school today?
arm|noun|arm in arm|臂挽臂|arm 可数，in one's arms 表示在某人怀里|neutral|The two friends walked arm in arm.
bright|adjective|bright + noun|明亮的；聪明的|bright 可指光线亮，也可指人聪明|neutral|The room is bright in the morning.
certainly|adverb|certainly + clause|当然；确实|certainly 多用于肯定回答，不用于否定猜测|neutral|Certainly, I can help you with that.
outside|preposition|outside the door|在门外|outside 作介词直接接名词，美式可加 of|neutral|Someone is waiting outside the door.
slowly|adverb|slowly + verb|缓慢地|slowly 修饰动词，slow 作形容词|neutral|The old man walked slowly along the path.
thinking|noun|critical thinking|批判性思维|thinking 作名词指思考，think 是动词|academic|The teacher encourages critical thinking in class.
ago|adverb|three days ago|三天前|ago 放在时间表达之后，与一般过去时连用|neutral|We met three days ago.
beyond|preposition|beyond the river|河那边；超出|beyond 作介词直接接宾语，不加 to|neutral|The village lies beyond the river.
none|pronoun|none of|一个也没有|none of 后接复数名词或代词，谓语可用单复数|neutral|None of the answers are correct.
eat|verb|eat breakfast|吃早餐|eat 后直接接三餐名称，不加 the|neutral|I eat breakfast at seven.
further|adjective|further study|进一步学习|further 作形容词指进一步的，far 的比较级可表距离|neutral|She plans to go abroad for further study.
mouth|noun|open your mouth|张开嘴|mouth 的复数是 mouths，注意 th 发音|neutral|Open your mouth and say ah.
necessary|adjective|it is necessary to|有必要做|necessary 后接 to do，不说 necessary for do|neutral|It is necessary to check your answers.
towards|preposition|towards the door|朝门|towards 与 toward 同义，英式更常用 towards|neutral|He walked towards the door slowly.
below|preposition|below zero|零度以下|below 表示位置或温度低于，under 强调正下方|neutral|The temperature is below zero today.
dinner|noun|have dinner|吃晚饭|三餐前不加冠词，have dinner 中不加 the|neutral|We usually have dinner at six.
hardly|adverb|hardly ever|几乎从不|hardly 表示否定“几乎不”，不是 hard 的副词|neutral|He hardly ever watches television.
living|noun|make a living|谋生|make a living 后接 by doing，表示靠……谋生|neutral|She makes a living by teaching piano.
sweet|adjective|sweet + noun|甜的|sweet 可指味道甜，也可指人温柔|neutral|The soup tastes a little sweet.
walk|verb|walk to school|步行去学校|walk 后接地点用 to，home 前不加 to|neutral|We walk to school when it is fine.
week|noun|last week|上周|last week 前不加介词，谓语用一般过去时|neutral|Last week we visited a farm.
afternoon|noun|in the afternoon|在下午|in the afternoon 泛指下午，具体某天下午用 on|neutral|We have art in the afternoon.
chief|adjective|chief + noun|主要的；首领|chief 作形容词指主要的，作名词指首领|neutral|The chief reason is lack of time.
church|noun|go to church|去教堂礼拜|go to church 指做礼拜不加 the，指去教堂建筑可加 the|neutral|They go to church on Sunday mornings.
easy|adjective|easy to do|容易做|easy 后接 to do，不说 easy doing|neutral|This question is easy to answer.
fast|adverb|fast + verb|快地|fast 形容词和副词同形，不说 fastly|neutral|The train runs fast.
fight|verb|fight for|为……而战|fight for 后接目标，fight against 后接对手|neutral|They fought for better working conditions.
minute|noun|in a minute|马上；一会儿|minute 可数，in a minute 表示很快|neutral|The bus will arrive in a minute.
summer|noun|in summer|在夏天|季节前用 in，不加 the|neutral|We often swim in summer.
beside|preposition|beside the window|在窗边|beside 表示在旁边，besides 表示除……之外|neutral|She sat beside the window.
cry|verb|cry for|哭着要；呼喊|cry for 表示哭着要某物，cry over 表示为……哭泣|neutral|The baby cried for his mother.
fall|verb|fall down|跌倒；落下|fall 的过去式是 fell，过去分词是 fallen|neutral|Be careful not to fall down.
send|verb|send for|派人去请|send for a doctor 表示派人请医生|neutral|They sent for a doctor at once.
straight|adverb|go straight|直走|straight 作副词不加 -ly，不说 go straightly|neutral|Go straight and turn left at the corner.
brown|adjective|brown + noun|棕色的|颜色词直接修饰名词，不加 color|neutral|He wore a brown coat.
fair|adjective|a fair race|公平的比赛|fair 可指公平或集市，注意语境|neutral|The teacher made a fair rule for the game.
gold|noun|a gold ring|一枚金戒指|gold 作定语指金制的，golden 指金色的|neutral|She wore a gold ring.
mine|pronoun|a friend of mine|我的一个朋友|mine 是名词性物主代词，后不加名词|neutral|This seat is mine.
neither|determiner|neither of|两者都不|neither of 后接复数名词，谓语常用单数|neutral|Neither of the two answers is right.
please|interjection|please + imperative|请|please 可放句首或句末，不改变祈使句结构|neutral|Please close the window.
self|noun|self-confidence|自信|self 作前缀表示自我，单用较少|neutral|Self-confidence helps you speak in class.
stone|noun|a stone bridge|一座石桥|stone 作定语指石制的，不用 stonen|neutral|They crossed a stone bridge.
thousand|numeral|two thousand|两千|thousand 前有具体数字时不加 s，加 of 时用 thousands of|neutral|Two thousand people joined the event.
winter|noun|in winter|在冬天|季节前用 in，不加 the|neutral|The lake freezes in winter.
bird|noun|a bird in the tree|树上的鸟|鸟在树上用 in the tree，不用 on the tree|neutral|A bird is singing in the tree.
hot|adjective|hot + noun|热的|hot 的比较级是 hotter，注意双写 t|neutral|It is hot today.
lot|noun|a lot of|许多|a lot of 后接可数复数或不可数名词|neutral|A lot of students like the club.
ship|noun|by ship|乘船|交通方式用 by + 交通工具单数，不加冠词|neutral|They travelled to the island by ship.
yourself|pronoun|by yourself|你自己；独自|反身代词 yourself 与主语 you 对应|neutral|Can you finish it by yourself?
aunt|noun|my aunt|我的姑妈；阿姨|aunt 可指姑姨舅母，英语不细分|neutral|My aunt sends me a card every year.
quick|adjective|a quick look|快速看一眼|quick 是形容词，quickly 是副词|neutral|She took a quick look at the note.
sister|noun|my sister|我的姐妹|sister 可指姐姐或妹妹，英语不区分长幼|neutral|My sister plays the violin.
broken|adjective|a broken window|一扇破窗户|broken 是形容词，表示破碎的|neutral|The broken window was repaired yesterday.
unless|conjunction|unless + clause|除非|unless 相当于 if...not，不与否定动词连用|neutral|You will miss the bus unless you hurry.
american|adjective|American English|美式英语|American 作形容词或指美国人，首字母大写|neutral|He speaks American English clearly.
box|noun|a box of|一盒|box 可数，复数是 boxes|neutral|She bought a box of pencils.
learned|verb|learned a lot|学到了很多|learned 是 learn 的过去式，也可作形容词表示博学的|neutral|We learned a lot from the visit.
library|noun|in the library|在图书馆|library 可数，注意与 bookshop 区分|neutral|We read quietly in the library.
pass|verb|pass by|经过|pass 是动词，表示传递或经过，不是 past|neutral|I pass by the park on my way home.
presently|adverb|presently + verb|目前；不久|presently 可指现在或不久，需看语境|neutral|The manager will be back presently.
sky|noun|in the sky|在天空中|sky 通常加 the，表示天空整体|neutral|The moon is bright in the sky.
act|verb|act as|担任；充当|act as 后接身份或角色|neutral|She acted as the guide for the visitors.
die|verb|die of|死于（疾病等）|die of 后接内因，die from 后接外因|neutral|The old tree died of lack of water.
england|noun|in England|在英格兰|England 是专有名词，首字母大写|neutral|They live in England.
ill|adjective|feel ill|感到不舒服|ill 作表语表示生病，sick 可作定语|neutral|She felt ill after lunch.
spring|noun|in spring|在春天|季节前用 in，不加 the|neutral|The flowers open in spring.
beginning|noun|at the beginning of|在……开始时|at the beginning of 后接时间或事件，不用 in|neutral|We read a story at the beginning of class.
clothes|noun|wear clothes|穿衣服|clothes 是复数名词，谓语用复数|neutral|She wears warm clothes in winter.
dr|noun|Dr + surname|博士；医生|Dr 后接姓氏，可指医生或博士|neutral|Dr Li checked the patient carefully.
nice|adjective|nice to meet you|很高兴见到你|初次见面用 nice to meet you，不说 nice meeting you|neutral|Nice to meet you.
north|noun|in the north of|在……北部|内部北部用 in the north of，境外用 to the north of|neutral|The city is in the north of the province.
pleasure|noun|with pleasure|乐意地|with pleasure 用于愉快答应请求|neutral|I will help you with pleasure.
chair|noun|on the chair|在椅子上|chair 可数，on the chair 指放在椅面|neutral|The bag is on the chair.
easily|adverb|easily + verb|容易地|easily 修饰动词，easy 是形容词|neutral|She easily passed the test.
reading|noun|reading room|阅览室|reading 作名词或动名词，reading room 是固定搭配|neutral|We studied in the reading room.
sit|verb|sit down|坐下|sit 的过去式是 sat，不写 sitted|neutral|Please sit down and wait.
sudden|adjective|all of a sudden|突然|all of a sudden 是固定短语，不说 all of sudden|neutral|All of a sudden, it began to rain.
whatever|pronoun|whatever + clause|无论什么|whatever 引导让步或名词性从句，相当于 anything that|neutral|Whatever you decide, I will support you.
wonderful|adjective|wonderful + noun|精彩的；极好的|wonderful 是形容词，wonderfully 是副词|neutral|We had a wonderful time at the museum.
christmas|noun|at Christmas|在圣诞节|节日用 at Christmas，具体当天用 on Christmas Day|neutral|The family gets together at Christmas.
class|noun|in class|在课堂上|in class 指上课时，in the class 指班级里|neutral|Please speak English in class.
decided|verb|decided to|决定做|decide 的过去式是 decided，后接 to do|neutral|She decided to join the reading club.
hill|noun|on the hill|在山上|hill 指小山，on the hill 指在坡面|neutral|They flew a kite on the hill.
important|adjective|it is important to|做……很重要|important 后接 to do，不说 important for do|neutral|It is important to review every day.
indian|adjective|Indian food|印度食物|Indian 首字母大写，可指印度人或印度人的|neutral|We tried Indian food last night.
inside|preposition|inside the room|在房间里面|inside 作介词直接接宾语，不加 in|neutral|It is warm inside the room.
instant|adjective|in an instant|瞬间|in an instant 是固定短语，表示立刻|neutral|The cat disappeared in an instant.
london|noun|in London|在伦敦|London 是专有名词，首字母大写|neutral|My cousin studies in London.
besides|preposition|besides + noun|除……之外（还有）|besides 表示包括，except 表示排除|neutral|Besides English, she speaks French.
french|noun|French + noun|法国的；法语的|French 首字母大写，指语言时不可数|neutral|She is learning French.
hall|noun|in the hall|在大厅|hall 可数，in the hall 指在室内大厅|neutral|The meeting will be held in the hall.
plain|noun|plain + noun|平原；朴素的|plain 作名词指平原，作形容词指朴素的|neutral|The river runs across the plain.
sorry|adjective|be sorry for|为……感到抱歉|sorry 后接 for 或 about，不说 sorry to sth|neutral|I am sorry for being late.
south|noun|in the south of|在……南部|内部南部用 in the south of，境外用 to the south of|neutral|The village is in the south of the county.
spot|noun|on the spot|当场；现场|on the spot 是固定短语，表示立刻或现场|neutral|The teacher answered the question on the spot.
tired|adjective|be tired of|厌烦|be tired of 表示厌倦，be tired from 表示因……累|neutral|I am tired of waiting.
tone|noun|in a tone of|以……语气|tone 可数，in a ... tone 表示用某种语气|neutral|She spoke in a gentle tone.
visit|verb|visit + place|参观某地|visit 是及物动词，不接 to|neutral|We visited the science museum.
yellow|adjective|yellow + noun|黄色的|颜色词直接修饰名词，不加 color|neutral|She picked a yellow flower.
ah|interjection|Ah, I see.|啊，我明白了|ah 独立成句，表示恍然或惊讶|neutral|Ah, I see what you mean.
charge|verb|charge for|收取……费用|charge sb for sth 表示向某人收取某物费用|neutral|They charge ten yuan for the repair.
enemy|noun|a former enemy|从前的敌人|enemy 可数，复数是 enemies；make enemies 表示树敌|neutral|The two friends talked about a former enemy.
future|noun|in the future|在未来|in the future 指将来，in future 英式指从今以后|neutral|I hope to visit the island in the future.
gentleman|noun|a gentleman|一位绅士|gentleman 的复数是 gentlemen|neutral|A gentleman offered to carry the bag.
"""
USAGE_V161_B_ROWS: List[Dict[str, str]] = []
for _line in _RAW.strip().splitlines():
    _line = _line.strip()
    if not _line:
        continue
    _parts = _line.split("|")
    if len(_parts) != len(_FIELDS):
        raise ValueError(f"bad usage row ({len(_parts)} fields): {_line[:80]}")
    USAGE_V161_B_ROWS.append(dict(zip(_FIELDS, _parts)))

