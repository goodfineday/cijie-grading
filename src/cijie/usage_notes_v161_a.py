"""v1.61 用法易错层扩充 A（第 1–112 个高频缺口词，原创 AI 辅助）。"""
from __future__ import annotations
from typing import Dict, List
_FIELDS = ("word","pos","collocation","collocation_zh","l1_pitfall_zh","register","example_original")
_RAW = r"""
of|preposition|a friend of mine|我的一个朋友|of 后接名词或名词性物主代词，不说 a friend of me|neutral|She is a friend of mine.
he|pronoun|he + verb|他（主格）|作主语用 he，不说 Him is my brother|neutral|He walks to school every day.
was|auxiliary|was born|出生|be 的过去式单数用于 I/he/she/it，不说 I were born|neutral|She was born in a small town.
i|pronoun|I + verb|我（主格）|作主语用 I，不说 Me am ready；I 在任何位置都大写|neutral|I read for twenty minutes every night.
his|pronoun|his + noun|他的|形容词性物主代词后接名词，不说 he book|neutral|His bike is outside the gate.
you|pronoun|you + verb|你；你们|you 单复数同形，谓语随语境用复数形式|neutral|You can ask the teacher for help.
had|auxiliary|had better|最好|had better 后接动词原形，不说 had better to do|neutral|You had better take an umbrella today.
is|auxiliary|is + adjective|是|第三人称单数用 is，不说 He are busy|neutral|The soup is ready.
not|adverb|not + verb|不；没有|实义动词否定用 do/does/did + not，不直接加 not|neutral|He does not like cold weather.
they|pronoun|they + verb|他们；她们；它们|作主语用 they，不说 Them are playing|neutral|They play football after class.
her|pronoun|her + noun|她的；她|her 作定语后接名词，作宾语时也指“她”|neutral|Her mother is a nurse.
him|pronoun|give him|给他|作宾语用 him，不说 give he the book|neutral|Please give him the notebook.
she|pronoun|she + verb|她|作主语用 she，不说 Her is a teacher|neutral|She writes a short diary every night.
were|auxiliary|were born|出生（复数或 you）|复数主语或 you 用 were，不说 They was born|neutral|They were born in the same year.
we|pronoun|we + verb|我们|作主语用 we，不说 Us are ready|neutral|We clean the classroom every Friday.
are|auxiliary|are + adjective|是|复数主语或 you 用 are，第一人称单数用 am|neutral|The books are on the desk.
my|pronoun|my + noun|我的|形容词性物主代词后接名词，不说 my is new|neutral|My brother likes drawing.
me|pronoun|help me|帮助我|作宾语用 me，不说 help I|neutral|Can you help me carry the box?
their|pronoun|their + noun|他们的；她们的|形容词性物主代词后接名词，不说 they books|neutral|Their garden is full of flowers.
them|pronoun|invite them|邀请他们|作宾语用 them，不说 invite they|neutral|We invited them to the party.
very|adverb|very + adjective|非常|very 修饰形容词或副词，不直接修饰动词|neutral|The story is very interesting.
your|pronoun|your + noun|你的；你们的|后接名词，不说 your is wrong|neutral|Your answer is correct.
did|auxiliary|did + base verb|做（过去式助动词）|过去时疑问和否定用 did + 动词原形，不说 did went|neutral|Did you finish the homework?
has|auxiliary|has + past participle|已经|第三人称单数用 has，后接过去分词构成完成时|neutral|She has finished her lunch.
two|numeral|two + plural noun|两个|基数词 two 后接复数名词，不说 two book|neutral|Two birds sat on the wall.
go|verb|go to school|去上学|去某地用 go to + 地点，home/here/there 前不加 to|neutral|We go to school by bus.
our|pronoun|our + noun|我们的|形容词性物主代词后接名词，不说 us teacher|neutral|Our teacher speaks slowly.
upon|preposition|once upon a time|从前|故事开头固定用 once upon a time，upon 不换成 on|neutral|Once upon a time, a girl lived by the river.
us|pronoun|let us|让我们|作宾语用 us，不说 let we begin|neutral|Let us begin the meeting now.
way|noun|on the way|在路上|on the way 后接地点时用 to + 地点|neutral|I met him on the way home.
boy|noun|a boy of ten|十岁的男孩|表达年龄用 a boy of ten，不说 a boy ten years|neutral|A boy of ten carried the box.
its|pronoun|its + noun|它的|its 是物主代词，it's 是 it is 的缩写|neutral|The dog wagged its tail.
first|numeral|first of all|首先|first of all 是固定短语，first 前不加 the|neutral|First of all, read the question carefully.
children|noun|children + plural verb|孩子们|children 是 child 的复数，不说 childrens|neutral|The children are singing in the hall.
mr|noun|Mr + surname|先生|Mr 后接姓氏，不加点，也不单独使用|neutral|Mr Green teaches us English.
men|noun|men + plural verb|男人们|men 是 man 的复数，不说 mans|neutral|Two men repaired the road.
thought|noun|have a thought|有个想法|thought 作名词指想法，作动词是 think 的过去式|neutral|She had a sudden thought about the answer.
young|adjective|young + noun|年轻的；年幼的|young 的比较级是 younger，不说 more young|neutral|A young girl offered her seat.
found|verb|found a school|创办学校|find 的过去式是 found；found 作动词原形意为建立、创办|neutral|They founded a small library in the village.
am|auxiliary|I am|我是|第一人称单数用 am，不说 I is ready|neutral|I am ready to help you.
saw|noun|a saw|一把锯子|saw 作名词是锯子，作动词是 see 的过去式|neutral|He cut the wood with a saw.
three|numeral|three + plural noun|三个|基数词后接复数名词，不说 three book|neutral|Three students answered the question.
mrs|noun|Mrs + surname|夫人；太太|Mrs 用于已婚女性姓氏前，不加点|neutral|Mrs Brown runs a small shop.
yes|adverb|yes, please|好的，请|肯定回答用 yes，否定用 no，回答事实与问句形式无关|neutral|Yes, please. I would like some tea.
oh|interjection|Oh dear!|哎呀|oh 独立成句或后接感叹词，不与动词直接连用|neutral|Oh dear! I forgot my keys.
white|adjective|white + noun|白色的|颜色形容词直接修饰名词，不说 white color shirt|neutral|She wore a white dress.
also|adverb|also + verb|也|also 多用于肯定句，位于 be 或助动词后、实义动词前|neutral|He also plays the piano.
felt|verb|felt tired|感到累|feel 的过去式是 felt，后接形容词，不说 felt tiredly|neutral|I felt tired after the long walk.
big|adjective|big + noun|大的|big 的比较级是 bigger，最高级是 biggest|neutral|They live in a big house.
perhaps|adverb|Perhaps + clause|也许|perhaps 表示不确定，常放句首，后接完整句子|neutral|Perhaps she will come later.
does|auxiliary|does + base verb|做（第三人称单数助动词）|第三人称单数疑问和否定用 does + 动词原形|neutral|Does he play basketball?
sir|noun|Dear Sir|先生|sir 作称呼语单独使用；信函开头 Dear Sir 首字母大写|neutral|Excuse me, sir, where is the station?
till|preposition|till + time|直到|till 与 until 同义，后接时间点或从句|neutral|The shop stays open till nine.
red|adjective|red + noun|红色的|颜色词作定语直接修饰名词|neutral|A red bus stopped at the corner.
four|numeral|four + plural noun|四个|基数词后接复数名词，不说 four book|neutral|Four children shared the cake.
god|noun|believe in God|信仰上帝|专指一神教的上帝时首字母大写，泛指神时小写|neutral|Many people believe in God.
nor|conjunction|neither...nor...|既不……也不……|neither...nor... 连接并列成分，谓语遵循就近原则|neutral|Neither Tom nor his sisters were at home.
really|adverb|really + adjective|真的；非常|really 修饰形容词或副词，口语中也可单独回应|neutral|The film is really moving.
lay|verb|lay the table|摆放餐具|lay 作“放置”讲时过去式是 laid；lie 的过去式才是 lay|neutral|Please lay the table for dinner.
five|numeral|five + plural noun|五个|基数词 five 后接复数名词|neutral|Five students joined the club.
indeed|adverb|Indeed.|的确|indeed 用来肯定或加强语气，不是动词|neutral|Indeed, the task was harder than expected.
king|noun|the king|国王|指具体国王时常用 the king，称呼时首字母可大写|neutral|The king listened to the old man.
suddenly|adverb|suddenly + verb|突然|suddenly 修饰动词或整个句子，不修饰名词|neutral|Suddenly, the lights went out.
tree|noun|in the tree|在树上|外来物在树上用 in the tree，树本身长出的用 on the tree|neutral|A cat climbed the tree and looked around.
herself|pronoun|by herself|她独自|反身代词 herself 与主语 she 对应，不说 by she|neutral|She finished the project by herself.
thus|adverb|thus + clause|因此|thus 较正式，后接结果，不用于日常口语回答|neutral|He saved enough money; thus he could buy the bike.
pretty|adverb|pretty + adjective|相当；漂亮的|pretty 作副词意为“相当”，作形容词意为“漂亮”|neutral|The test was pretty easy for us.
son|noun|my son|我的儿子|son 指儿子，sun 指太阳，注意拼写|neutral|Their son is in Grade Three.
cannot|modal|cannot + base verb|不能|cannot 合写，后接动词原形；can not 分开多用于对比|neutral|We cannot finish the work today.
dead|adjective|be dead|死了|dead 是形容词表示状态，die 是动词，不说 He is died|neutral|The old tree is dead.
fellow|noun|a fellow student|同学；同伴|fellow 作定语意为同伴的，作名词意为同伴或家伙|neutral|He shared notes with a fellow student.
several|determiner|several + plural noun|几个|several 后接复数可数名词，谓语用复数|neutral|Several books are missing from the shelf.
beautiful|adjective|beautiful + noun|美丽的|beautiful 修饰人或事物，比较级用 more beautiful|neutral|The garden looks beautiful in spring.
blue|adjective|blue + noun|蓝色的|blue 作形容词或名词，作名词指蓝色|neutral|The sky is clear and blue.
death|noun|the death of|……的死|death 是名词，die 是动词，dead 是形容词|neutral|The death of the old tree saddened the village.
everything|pronoun|everything + singular verb|一切|everything 作主语时谓语用单数，不说 everything are ready|neutral|Everything is ready for the trip.
either|determiner|either...or...|要么……要么……|either...or... 连接并列成分，谓语遵循就近原则|neutral|Either you or he has to go.
strong|adjective|strong + noun|强壮的|strong 的比较级是 stronger，不说 more strong|neutral|The strong wind blew all night.
brother|noun|my brother|我的兄弟|brother 可指哥哥或弟弟，英语不区分长幼|neutral|My brother is taller than me.
cut|verb|cut down|砍倒；削减|cut 的过去式仍是 cut，不写 cutted|neutral|They cut down the old tree.
else|adverb|something else|别的；其他|else 放在不定代词或疑问词之后，不说 else something|neutral|Do you need anything else?
evening|noun|in the evening|在晚上|in the evening 泛指晚上，具体某天晚上用 on|neutral|We take a walk in the evening.
sun|noun|the sun|太阳|世界上独一无二的事物前加 the，不说 Sun rises|neutral|The sun warms the garden in spring.
whether|conjunction|whether or not|是否|whether 可接从句或 to do，介词后只能用 whether|neutral|I wonder whether he will join us.
wife|noun|his wife|他的妻子|wife 的复数是 wives，注意 f 变 v 加 es|neutral|His wife teaches at a primary school.
suppose|verb|be supposed to|应该|be supposed to 后接动词原形，表示按计划或规定应该|neutral|We are supposed to hand in the form today.
ten|numeral|ten + plural noun|十个|基数词 ten 后接复数名词|neutral|Ten minutes is enough for a short break.
glad|adjective|be glad to|高兴做某事|glad 后接 to do 或从句，不说 glad for do|neutral|I am glad to meet you.
women|noun|women + plural verb|女人们|women 是 woman 的复数，不说 womans|neutral|The women are talking by the gate.
age|noun|at the age of|在……岁时|at the age of 后接数词，不用 in the age of|neutral|She learned to swim at the age of six.
horse|noun|ride a horse|骑马|horse 可数，ride a horse 中不加 the|neutral|He rides a horse on Sundays.
lord|noun|the lord|领主；勋爵|lord 作称谓置于姓名前首字母大写，泛指领主时小写|neutral|The lord lived in a stone castle.
rose|noun|a red rose|一朵红玫瑰|rose 作名词是玫瑰，作动词是 rise 的过去式|neutral|He gave her a red rose.
war|noun|in the war|在战争中|war 指具体战争时加 the，泛指战争概念常不加冠词|neutral|Many families moved away during the war.
frank|adjective|to be frank|坦白说|Frank 作人名首字母大写；frank 作形容词意为坦率的|neutral|To be frank, I do not agree with the plan.
twenty|numeral|twenty + plural noun|二十|twenty 后接复数名词，注意 twenty 的拼写|neutral|Twenty students joined the reading club.
low|adjective|low + noun|低的|low 作形容词，lowly 多作副词表示“卑贱地”|neutral|The chair is too low for the desk.
nearly|adverb|nearly + number|几乎；差不多|nearly 表示接近，注意与 almost 的否定搭配|neutral|Nearly half of the class finished early.
six|numeral|six + plural noun|六个|基数词 six 后接复数名词|neutral|Six eggs are in the box.
spoke|verb|spoke to|对……说话|speak 的过去式是 spoke；作名词指轮辐，需看语境|neutral|She spoke to the new student kindly.
deep|adjective|deep + noun|深的|deep 形容深度，deeply 多用于抽象意义的“深深地”|neutral|The lake is too deep for children.
dog|noun|walk the dog|遛狗|walk the dog 表示遛狗，不说 go the dog|neutral|He walks the dog every morning.
real|adjective|real + noun|真实的|real 作形容词，really 作副词|neutral|This is a real story from the village.
baby|noun|a baby|婴儿|baby 可数，复数是 babies，注意 y 变 i|neutral|The baby is sleeping quietly.
bit|noun|a bit|一点儿|a bit 修饰形容词，a bit of 后接不可数名词|neutral|I am a bit tired after the trip.
itself|pronoun|by itself|它自己|反身代词 itself 指物，不与 themselves 混用|neutral|The cat opened the door by itself.
camp|noun|at the camp|在营地|camp 作名词指营地，go camping 用动名词|neutral|We sang songs at the camp.
top|noun|on top of|在……顶部|on top of 指表面之上，at the top of 指空间顶部|neutral|The book is on top of the desk.
uncle|noun|my uncle|我的叔叔；舅舅|uncle 可指叔伯姑舅，英语不细分|neutral|My uncle lives near the river.
except|preposition|except + noun|除……之外|except 后接排除对象，besides 表示包括在内|neutral|Everyone came except Tom.
eye|noun|in my eye|在我眼里|eye 可数，复数 eyes 表示双眼|neutral|She has a bright look in her eye.
feeling|noun|a feeling of|一种……的感觉|feeling 可数，表示整体感受时常用 feelings|neutral|A feeling of joy filled the room.
"""
USAGE_V161_A_ROWS: List[Dict[str, str]] = []
for _line in _RAW.strip().splitlines():
    _line = _line.strip()
    if not _line:
        continue
    _parts = _line.split("|")
    if len(_parts) != len(_FIELDS):
        raise ValueError(f"bad usage row ({len(_parts)} fields): {_line[:80]}")
    USAGE_V161_A_ROWS.append(dict(zip(_FIELDS, _parts)))

