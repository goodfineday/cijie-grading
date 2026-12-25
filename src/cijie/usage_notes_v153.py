"""v1.53 用法易错层扩充：高频功能词、核心搭配与学术用法（原创，AI 辅助）。

本模块仅保存原始行，由 ``scripts/export_usage_v153.py`` 与 v1.52 的 216 条合并、
按词库词频自动补全 grade_band、规则校验并写入 ``data/cijie_usage_notes.tsv``。
全部条目均为本项目独立撰写，synthetic=true / human_review=false。
"""

from __future__ import annotations

from typing import Dict, List

_FIELDS = (
    "word",
    "pos",
    "collocation",
    "collocation_zh",
    "l1_pitfall_zh",
    "register",
    "example_original",
)

_RAW = r"""
the|article|the + unique thing|独一无二的事物前用 the|世界上独一无二的事物前加 the，不说 Sun is hot|neutral|The sun rises in the east.
the|article|the + comparative, the + comparative|越……就越……|“越……越……”用 the + 比较级，the + 比较级，两个 the 都不能省|neutral|The more you practice, the better you speak.
a|article|a + consonant sound|辅音音素开头的单数可数名词前用 a|看读音不看字母，不说 an book，也不说 a hour|neutral|She bought a book yesterday.
an|article|an + vowel sound|元音音素开头的单数可数名词前用 an|hour 的 h 不发音，要用 an hour，不用 a hour|neutral|We waited an hour for the bus.
be|verb|be + adjective|系动词 be 后接形容词|be 后作表语要用形容词，不说 He is very happily|neutral|The children are very happy today.
be|verb|be + to do|按计划将要发生|be to do 表示安排或计划，不说 is to going|formal|The president is to visit our school next week.
been|verb|have been to|去过某地已经回来|have been to 是去过已回，have gone to 是去了未回|neutral|I have been to Beijing twice.
being|verb|being + adjective/noun|being 作动名词或分词|being 后接形容词或名词，注意不要与 be 动词原形混用|neutral|Being kind to others makes life happier.
can|modal|can + base verb|情态动词后接动词原形|can 后接原形，不加 s 或 to，不说 He can sings|neutral|My sister can swim very fast.
could|modal|could + base verb|could 表示过去能力或委婉请求|could 后接动词原形，不说 Could you to open the window|neutral|Could you please open the window?
will|modal|will + base verb|will 后接动词原形|will 后不加 to，第三人称也不加 s，不说 He will goes|neutral|We will visit the museum tomorrow.
shall|modal|Shall I...?|用于第一人称征求意见|Shall I...? 表示主动提出帮忙，不用 Will I...? 问自己意见|neutral|Shall I carry the bag for you?
should|modal|should + base verb|表示建议或义务|should 后接动词原形，不说 You should to drink more water|neutral|You should drink more water every day.
may|modal|may + base verb|表示许可或可能|may 后接动词原形，表示允许时不加 to|neutral|You may sit here if you like.
might|modal|may/might have done|对过去的推测|对过去事情的推测用 may/might have done，不用 may did|formal|She might have missed the early train.
must|modal|must be|表示肯定推测“一定是”|must be 表示肯定推测，否定推测用 can't be，不用 mustn't be|neutral|The light is on, so he must be at home.
must|modal|mustn't vs needn't|mustn't 禁止；needn't 不必|mustn't 是禁止，needn't 是不必，意思相反，不说 You mustn't worry about me 表示“不必”|neutral|You mustn't smoke here, but you needn't worry about me.
need|verb|need to do|need 作实义动词后接 to do|need 作实义动词时后接 to do，不说 need do|neutral|We need to finish the work today.
no|determiner|no + noun|no 后直接接名词|no 后直接接名词，不加 a 或 any，不说 no a milk|neutral|There is no milk in the fridge.
no|adverb|no longer|表示“不再”|no longer 放在 be 后、实义动词前，不说 He lives no longer here|neutral|He no longer lives in that old house.
and|conjunction|both...and...|连接两个并列成分|both...and... 连接并列主语时谓语用复数，不说 Both Tom and Lucy is|neutral|Both Tom and Lucy are good at music.
or|conjunction|either...or...|连接两个并列成分|either...or... 连接并列主语时谓语与最近的主语一致|neutral|Either you or he has to clean the room.
but|conjunction|not...but...|不是……而是……|not...but... 连接并列成分，不用 and 代替 but|neutral|The problem is not money but time.
though|conjunction|even though|即使；尽管|even though 引导让步状语从句，不与 but 连用|neutral|Even though it was raining, we went out.
while|conjunction|while + doing|while 后接进行时或省略主语|while 作连词后可接 doing，主从句主语一致时省略主语和 be|neutral|He listened to music while doing his homework.
if|conjunction|if + present, will|条件句主将从现|if 条件状语从句用一般现在时，主句用 will，不从用 will|neutral|If it rains tomorrow, we will stay at home.
when|conjunction|when + clause|when 引导时间状语从句|when 引导时间状语从句，主从句时态要合理搭配|neutral|When I got home, my mother was cooking.
until|preposition|not...until...|直到……才……|not...until... 表示直到……才，肯定句 until 表示动作持续到某时|neutral|He did not go to bed until eleven.
since|preposition|since + past time|since 后接时间点|since 后接过去时间点，主句常用现在完成时|neutral|She has worked here since 2020.
after|preposition|after + doing|after 作介词后接动名词|after 作介词时后接 doing，不说 after finish|neutral|After finishing the work, he went home.
before|preposition|before + doing|before 作介词后接动名词|before 作介词时后接 doing，不说 before have lunch|neutral|Wash your hands before having lunch.
during|preposition|during + noun|during 后接名词|during 是介词，后接名词或代词，不接句子|neutral|We visited many places during the holiday.
between|preposition|between A and B|用于两者之间|between 用于两者之间，among 用于三者或以上|neutral|The bank is between the school and the hospital.
among|preposition|among + plural|用于三者或以上之间|among 后接复数名词或集体代词，不接单数|neutral|She is popular among her classmates.
through|preposition|through + noun|从内部穿过|through 表示从空间内部穿过，across 表示从表面横过|neutral|The train went through a long tunnel.
across|preposition|across from|在……对面|across from 表示在对面，不直接接“从……穿过”|neutral|The library is across from the park.
over|preposition|over + number|超过（数量）|over 表示数量超过，可用 more than 替换|neutral|Over two hundred students joined the sports meeting.
under|preposition|under + noun|在……下面|under 表示垂直在下方，不表示“在……里面”|neutral|The cat is sleeping under the table.
above|preposition|above all|最重要的是|above all 表示首先、最重要的是，不用 above all things|neutral|Above all, we must be honest with others.
behind|preposition|fall behind|落后|fall behind 表示落后，宾语放 behind 后|neutral|Study hard, or you will fall behind others.
near|preposition|near + noun|near 作介词直接接名词|near 作介词时不加 to，不说 near to the station|neutral|My home is near the train station.
without|preposition|without + doing/noun|without 后接名词或动名词|without 是介词，后接 doing，不说 without say|neutral|He left the room without saying a word.
within|preposition|within + time|在……之内|within 表示时间或范围之内，不与 in 混用为“within three days 内”|neutral|Please reply to my email within three days.
toward|preposition|toward + noun|朝向|toward 表示方向，后接名词，不接 to|neutral|The little boy ran toward his mother.
against|preposition|be against doing|反对做某事|against 是介词，后接 doing，不说 be against to cut|neutral|Many people are against cutting down the old trees.
in|preposition|in + month/year|月份、年份、季节前用 in|月份、年份、季节前用 in，具体某天用 on|neutral|Our school trip is in October.
in|preposition|in time|及时；on time 准时|in time 是及时，on time 是准时，别混用|neutral|We arrived at the station in time for the train.
on|preposition|on + day/date|具体某天或星期前用 on|星期、具体日期前用 on，月份前用 in|neutral|We have a math test on Friday.
on|preposition|on time|准时|on time 表示准时，in time 表示及时|neutral|Please come to the meeting on time.
at|preposition|at + clock time|具体时刻前用 at|钟点前用 at，不说 in seven o'clock|neutral|The film starts at seven o'clock.
at|preposition|at night|在夜间|at night 不加 the，不说 at the night|neutral|My father often reads newspapers at night.
to|preposition|to + place|去某地用 to + 地点|go home、go there、go here 不加 to，不说 go to home|neutral|She goes to school by bike every day.
for|preposition|for + period|for 后接时间段表示持续|for 后接时间段，表示持续多久，不与 since 混用|neutral|We stayed in the village for a week.
with|preposition|with + tool|表示“用”某种工具|表示使用具体工具用 with，不用 by|neutral|Please write your name with a blue pen.
by|preposition|by + transport|by 后接交通工具|by 后接交通工具不加冠词，不说 by a subway|neutral|My aunt goes to work by subway.
by|preposition|by + doing|by 后接动名词表示方式|by 表示方式时后接 doing，不说 by watch|neutral|You can learn English by watching films.
from|preposition|from...to...|从……到……|from...to... 表示起止，不用 from...until 替换 to|neutral|The shop is open from eight to six.
about|preposition|about to do|即将做某事|be about to do 后不接时间状语，不说 about to go tomorrow|neutral|The train is about to leave the station.
into|preposition|turn into|变成|turn into 表示变成，into 后接名词|neutral|Water can turn into ice in cold weather.
as|preposition|as + adjective/adverb|as...as 中间用原级|as...as 中间用原级，不用比较级，不说 as taller as|neutral|This box is as heavy as that one.
as|conjunction|as + subject + verb|as 引导时间或原因状语从句|as 可表示“当……时”或“因为”，后接句子|neutral|As he was ill, he stayed at home.
than|conjunction|comparative + than|than 前用比较级|than 前用比较级，不说 taller than me 中的 than 后接动词原形|neutral|My sister is taller than me.
every|determiner|every + singular noun|every 后接单数名词|every 后接单数名词，谓语用单数，不说 every students have|neutral|Every student has a new textbook.
each|determiner|each of + plural|each of 后接复数|each of 后接复数名词或代词，谓语用单数|neutral|Each of the boys has a football.
both|determiner|both of + plural|both of 后接复数|both of 后接复数，表示两者都，不用 both of the two 的重复|neutral|Both of my parents are teachers.
all|determiner|all of + plural/uncount|all of 后接复数或不可数|all of 后接复数或不可数名词，谓语随后面名词变化|neutral|All of the water is clean.
some|determiner|some + plural/uncount|some 用于肯定句|some 后接可数复数或不可数名词，不说 some book|neutral|I need some paper and two pens.
any|determiner|any + plural/uncount|any 多用于否定和疑问|any 多用于否定句和疑问句，疑问句不用 some 更自然|neutral|Do you have any questions about the lesson?
many|determiner|many + plural noun|many 修饰可数名词复数|many 修饰可数复数，much 修饰不可数，不说 many water|neutral|Many students like playing basketball after school.
much|determiner|much + uncountable noun|much 修饰不可数名词|much 修饰不可数名词，不说 much books|neutral|We don't have much time left.
much|adverb|much + comparative|much 修饰比较级|much 可修饰比较级，不说 much wider 改为 very wider|neutral|This road is much wider than that one.
few|determiner|a few vs few|a few 有一些；few 几乎没有|a few 表示肯定“有几个”，few 表示否定“几乎没有”|neutral|He has a few friends, but few of them live nearby.
little|determiner|a little + uncountable|a little 修饰不可数名词|a little 后接不可数名词，a few 后接可数复数|neutral|Please add a little salt to the soup.
little|adjective|little + noun|little 作形容词表示“小的”|little 作形容词修饰名词，表示小巧或年幼|neutral|The little girl is playing with her dog.
more|determiner|more + noun|more 修饰名词|more 后接名词表示更多，more of 后接限定词或代词|neutral|We need more time to finish the project.
most|determiner|most of + noun|most of 后接限定词或代词|most of 后接 the/my/these 等限定词或代词，most students 不加 of|neutral|Most of the students have finished their homework.
less|determiner|less + uncountable|less 修饰不可数名词|less 修饰不可数，fewer 修饰可数复数，不说 less books|neutral|We should eat less junk food and exercise more.
other|determiner|other + plural noun|other 后接复数名词|other 后接复数名词表示“其他的”，another 后接单数|neutral|Some students are reading; other students are writing.
another|determiner|another + singular noun|another 后接单数名词|another 后接单数名词，不说 another books|neutral|Would you like another cup of tea?
same|adjective|the same as|与……相同|same 前通常加 the，比较对象用 as，不说 same like|neutral|My bag is the same color as yours.
only|adverb|not only...but also...|连接并列成分|not only...but also... 连接并列主语时谓语就近一致|neutral|She is not only clever but also hard-working.
even|adverb|even + comparative|even 修饰比较级|even 可修饰比较级表示“更”，不能用 very 代替|neutral|It was cold this morning, and it is even colder now.
still|adverb|still + verb|仍然|still 放在 be 后、实义动词前，不说 He still is waiting|neutral|He is still waiting for his friend.
just|adverb|just + past participle|刚刚|just 与现在完成时连用表示刚刚，不用 just now 替换|neutral|The train has just arrived at the station.
already|adverb|already + perfect|already 用于完成时肯定句|already 用于肯定句，疑问和否定句用 yet|neutral|I have already finished my homework.
yet|adverb|not yet|还没|yet 用于否定句和疑问句句末，not yet 表示还没|neutral|Have you seen the new film yet?
ever|adverb|ever + perfect|曾经|ever 常用于疑问句和完成时，表示曾经|neutral|Have you ever been to the Great Wall?
never|adverb|never + verb|从不|never 置于实义动词前、be 后，不说 He never is late|neutral|She never eats breakfast at home.
always|adverb|always + verb|总是|always 位于 be 后、实义动词前，不说 He always is late|neutral|He always helps his classmates.
often|adverb|often + verb|经常|often 表示频率，可放主语后或句末，注意别与 always 混用|neutral|We often play football after school.
sometimes|adverb|sometimes at sentence start|有时|sometimes 放句首时后面加逗号，与 some times 不同|neutral|Sometimes I walk to school with my friends.
soon|adverb|as soon as|一……就……|as soon as 引导时间状语从句，主将从现|neutral|I will call you as soon as I arrive.
now|adverb|now that|既然|now that 表示“既然”，引导原因状语从句|neutral|Now that you are here, we can start the meeting.
then|adverb|by then|到那时为止|by then 表示到那时为止，常与完成时连用|neutral|The letter will arrive by then.
there|adverb|there be|表示“有”|there be 的 be 与后面第一个名词一致，不说 There have many books|neutral|There are many books on the shelf.
here|adverb|here is/are|引出某人或某物|here is/are 后接名词，谓语与最近名词一致|neutral|Here is the money you asked for.
again|adverb|again and again|反复地|again and again 表示反复地，不与 repeat 重复使用|neutral|He read the sentence again and again.
away|adverb|away from|远离|away from 表示远离，away 后接 from 再接宾语|neutral|The old man lives away from his children.
back|adverb|back to|回到|back to 表示回到某地，back 本身已含“回”，不再加 return|neutral|After lunch, we went back to the classroom.
up|adverb|up to|多达；由……决定|up to 表示多达或由……决定，不表示“向上到”|neutral|The hall can hold up to five hundred people.
down|adverb|fall down|跌倒；倒塌|fall down 表示跌倒或倒塌，不与 fall off 混用|neutral|The little boy fell down on the playground.
out|adverb|out of|从……出来；缺乏|out of 表示从内部出来或没有，后接名词|neutral|She took a book out of her bag.
off|adverb|set off|出发|set off 表示出发，不用 set off to 再加地点前的 to 重复|neutral|We set off early in the morning.
it|pronoun|it + is + adjective + to do|it 作形式主语|it 作形式主语，真正主语 to do 放在后面，不说 Is important to learn|neutral|It is important to learn English well.
one|pronoun|one of + plural noun|one of 后接复数名词|one of 后接复数名词，谓语用单数，不说 one of my friend|neutral|One of my friends comes from Canada.
this|determiner|this + singular noun|this 后接单数名词|this 后接单数名词，复数用 these|neutral|This book is very interesting.
that|determiner|that + singular noun|that 后接单数名词|that 后接单数名词，复数用 those|neutral|That building is our new library.
that|conjunction|so...that...|如此……以至于……|so 后接形容词或副词，that 引导结果状语从句|neutral|He was so tired that he fell asleep at once.
these|determiner|these + plural noun|these 后接复数名词|these 后接复数名词，谓语用复数|neutral|These apples are fresh and sweet.
those|determiner|those + plural noun|those 后接复数名词|those 后接复数名词，谓语用复数|neutral|Those children are playing games.
those|pronoun|those who|那些……的人|those who 表示“那些……的人”，谓语用复数|formal|We should help those who are in trouble.
which|determiner|which + noun|哪一个|which 后接名词或 of 短语，表示在范围内选择|neutral|Which season do you like best?
who|pronoun|the person who|who 引导定语从句修饰人|先行词是人时用 who，不用 which|neutral|The girl who is singing is my sister.
whose|determiner|whose + noun|表示所属|whose 后接名词，表示“谁的”|neutral|Do you know whose bag this is?
how|adverb|how + adjective|how 引导感叹句|how 后接形容词或副词，what 后接名词|neutral|How beautiful the flowers are!
where|adverb|where + clause|引导地点状语从句|where 引导地点状语从句，不引导定语从句时也用 where|neutral|Please stay where you are.
myself|pronoun|by myself|独自地|by myself 表示独自，不表示“我自己做”时用 myself|neutral|I finished the work by myself.
himself|pronoun|by himself|独自地|by himself 表示独自，反身代词不能作主语|neutral|He cleaned the room by himself.
themselves|pronoun|by themselves|独自地|by themselves 表示他们自己，注意与 themselves 拼写|neutral|They finished the project by themselves.
whom|pronoun|to whom|介词后指人用 whom|介词后指人用 whom，不用 who，不说 to who|formal|The teacher to whom I spoke was very kind.
time|noun|spend time doing|花时间做某事|spend time doing 用 doing，不说 spend time to read|neutral|She spends her time reading every evening.
time|noun|it is time to do|该做某事了|It is time to do，不说 It is time go|neutral|It is time to go to bed.
man|noun|a man of few words|沉默寡言的人|a man of few words 中 words 用复数|formal|Our new teacher is a man of few words.
well|adverb|as well as|也；和|as well as 连接并列成分，谓语与前面主语一致|neutral|He plays basketball as well as football.
well|adjective|well done|做得好|well done 表示称赞，不写成 well doing|informal|Well done, everyone! You won the game.
good|adjective|be good at|擅长|good at 后接名词或 doing，不说 good at draw|neutral|My sister is good at drawing.
good|adjective|be good for|对……有益|be good for 表示有益，be good to 表示对……友好|neutral|Reading is good for your mind.
old|adjective|how old|询问年龄|how old 询问年龄，回答用 years old|neutral|How old is your grandmother?
come|verb|come from|来自|come from 表示来自，不用 come from China 的 of|neutral|The pandas come from China.
come|verb|come true|实现|come true 主语常是 dream、wish，不用 come true it|neutral|I hope your dream will come true.
day|noun|day and night|日夜不停|day and night 表示日夜不停，注意 day 在前|neutral|The workers built the bridge day and night.
day|noun|the other day|前几天|the other day 表示前几天，与一般过去时连用|neutral|I met an old friend in the park the other day.
great|adjective|a great deal of|大量（不可数）|a great deal of 修饰不可数名词，不接复数可数|neutral|They have collected a great deal of information.
long|adjective|as long as|只要|as long as 表示只要，引导条件状语从句|neutral|You can go out as long as you finish your homework.
think|verb|think of|想到；想起|think of 表示想到，think about 表示考虑|neutral|I cannot think of his name right now.
think|verb|think twice|三思而行|think twice 表示三思，后常接 before doing|neutral|You should think twice before you make a promise.
child|noun|as a child|小时候|as a child 表示小时候，不用 as child|neutral|As a child, he lived near the sea.
work|verb|work on|从事；致力于|work on 后接项目或问题，不接人|neutral|She is working on a new project.
work|verb|work as|担任|work as 后接职业，work for 后接公司或人|neutral|His father works as a doctor in a hospital.
life|noun|all one's life|一生|all one's life 表示一生，注意 one's 随主语变化|neutral|My grandfather lived in the village all his life.
own|adjective|on one's own|独立地|on one's own 表示独立地，of one's own 表示自己的|neutral|She learned to cook on her own.
right|adverb|right away|立刻|right away 表示立刻，不写成 right now 替换“马上”|neutral|Please send me the file right away.
home|adverb|go home|回家|go home 中间不加 to，不说 go to home|neutral|We usually go home at five.
place|noun|take place|发生；举行|take place 是不及物短语，不用被动语态|neutral|The sports meeting will take place next Friday.
night|noun|good night|晚安|good night 用于晚上告别，good evening 用于见面问候|neutral|We said good night and went home.
hand|noun|hand in|上交|hand in 表示上交，宾语可放中间|neutral|Please hand in your homework tomorrow morning.
hand|noun|on the other hand|另一方面|on the other hand 用于对比，不写成 on another hand|neutral|The plan is cheap; on the other hand, it is slow.
new|adjective|be new to|对……不熟悉|be new to 表示对某事物不熟悉，to 是介词|neutral|The students are new to this kind of task.
last|verb|last for|持续多长时间|last for 后接时间段，last 本身已含持续之意|neutral|The meeting lasted for two hours.
once|adverb|once upon a time|从前|once upon a time 用于故事开头，时态常用一般过去时|neutral|Once upon a time, there lived a wise king.
once|adverb|at once|立刻|at once 表示立刻，不表示“一次”|neutral|The doctor came to see the boy at once.
let|verb|let sb do|let 后接宾语和动词原形|let 后接原形，不加 to，不说 let me to help|neutral|Let me help you carry the box.
face|verb|face to face|面对面|face to face 作状语，不用 faces to faces|neutral|They had a long talk face to face.
face|verb|face the problem|面对问题|face 作动词直接接宾语，不说 face with the problem|neutral|We must face the problem bravely.
nothing|pronoun|nothing but|只有；只不过|nothing but 后接名词，表示“只有”|neutral|He eats nothing but vegetables.
something|pronoun|something else|别的东西|形容词修饰 something 要后置，不说 else something|neutral|I am hungry; let us eat something else.
room|noun|make room for|为……腾出空间|room 表示空间时不可数，不说 make a room for|neutral|Please make room for the old lady.
thing|noun|for one thing|一方面；首先|for one thing 用于列举理由，常与 for another 搭配|neutral|The house is too small; for one thing, it has only one bedroom.
left|adjective|on the left|在左边|on the left 表示在左边，不用 in the left|neutral|The shop is on the left of the bank.
school|noun|at school|在校求学|at school 表示在校上课，不加 the|neutral|My brother is at school now.
school|noun|after school|放学后|after school 不加 the，表示放学后|neutral|We often play basketball after school.
find|verb|find it + adjective + to do|it 作形式宾语|find it + 形容词 + to do 中 it 不能省，不说 find easy to do|neutral|I find it easy to understand this story.
far|adjective|far from|远离；远非|far from 后接名词或形容词，不写成 far to|neutral|The village is far from the city.
far|adverb|so far|到目前为止|so far 常与现在完成时连用，不与过去时连用|neutral|So far, we have learned five new words.
better|adjective|had better do|had better 后接原形|had better 后接动词原形，否定是 had better not do|neutral|You had better see a doctor at once.
side|noun|side by side|并肩地|side by side 作状语，不用 sides by sides|neutral|The two friends walked side by side.
half|noun|half past|……点半|half past 后接钟点，不用 half to|neutral|The class begins at half past eight.
quite|adverb|quite a few|相当多|quite a few 后接可数名词复数，表示“不少”|neutral|She has quite a few friends in the city.
want|verb|want sb to do|希望某人做某事|want sb to do，不能说 want sb do|neutral|My mother wants me to go to bed early.
course|noun|of course|当然|of course 表示当然，回答感谢时也可用 You're welcome|neutral|Of course you can borrow my book.
course|noun|in the course of|在……过程中|in the course of 后接名词，表示在……期间|formal|We visited many famous places in the course of the trip.
part|noun|play a part in|在……中起作用|play a part in 后接 doing 或名词，part 前可加形容词|neutral|Friends play an important part in our lives.
part|noun|in part|部分地|in part 表示部分地，不用 in the part|formal|The success is in part due to good luck.
set|verb|set up|建立；搭建|set up 表示建立，不用 set up 接 building 的被动错误|neutral|They set up a small company last year.
set|noun|a set of|一套|a set of 后接复数名词，谓语可用单数或复数|neutral|She bought a set of new dishes.
world|noun|around the world|全世界|around the world 表示全世界，不用 in the world 表示“全世界”|neutral|People around the world love peace.
almost|adverb|almost + all/every|几乎|almost 可修饰 all、every，不与 very 连用|neutral|Almost all the students passed the exam.
moment|noun|at the moment|此刻|at the moment 表示此刻，用现在进行时|neutral|My father is reading a newspaper at the moment.
moment|noun|for a moment|片刻|for a moment 表示片刻，不用 for a moment 接完成时强行|neutral|Please wait for a moment.
heart|noun|by heart|凭记忆|by heart 表示凭记忆，动词常用 learn、know|neutral|The children learned the poem by heart.
heart|noun|lose heart|灰心|lose heart 表示灰心，heart 前不加 a|neutral|Do not lose heart when you fail.
anything|pronoun|anything but|决不；根本不|anything but 表示根本不，not anything but 表示“只是”|neutral|The old house is anything but comfortable.
morning|noun|in the morning|在上午|in the morning 表示在上午，具体某天上午用 on|neutral|We have four classes in the morning.
end|noun|in the end|最后|in the end 表示最后，at the end of 后接名词|neutral|In the end, they found the lost dog.
end|verb|end up doing|最终做了某事|end up doing 表示最终做了某事，不用 end up to do|neutral|He ended up taking the early bus.
poor|adjective|be poor at|不擅长|be poor at 后接名词或 doing，与 be good at 相对|neutral|I am poor at telling stories.
love|verb|would love to|很愿意|would love to 后接动词原形，表示很愿意|neutral|I would love to visit your hometown.
love|noun|fall in love with|爱上|fall in love with 表示爱上，不用 fall in love to|neutral|She fell in love with the little town.
best|adjective|do one's best|尽力|do one's best 表示尽力，one's 随主语变化|neutral|Just do your best in the exam.
next|preposition|next to|紧挨着|next to 表示紧挨着，不表示“下一个”|neutral|The library is next to the post office.
sure|adjective|be sure to do|一定会做|be sure to do 表示一定会做，be sure of doing 表示确信|neutral|Be sure to lock the door before you leave.
sure|adjective|make sure|确保|make sure 后接 that 从句或 of 短语，不用 make sure to do|neutral|Make sure that the window is closed.
along|preposition|along with|连同；与……一起|along with 连接主语时谓语与前一个主语一致|neutral|She sent a letter along with a small gift.
round|adverb|all year round|一年到头|all year round 表示一年到头，不用 all years round|neutral|The park is open all year round.
light|verb|light a candle|点燃蜡烛|light 的过去式是 lit，也可用 lighted 作定语|neutral|Please light a candle for the birthday girl.
full|adjective|be full of|充满|be full of 表示充满，不用 full with|neutral|The box is full of old toys.
help|verb|help sb with|帮助某人做某事|help sb with 后接名词或 doing，help sb do 用原形|neutral|She often helps me with my English.
help|verb|cannot help doing|禁不住做某事|cannot help doing 表示禁不住，不能换成 cannot help to do|neutral|I cannot help laughing when I hear the joke.
around|preposition|around the corner|在拐角处；即将来临|around the corner 表示在拐角处或即将到来|neutral|The bookstore is around the corner.
miss|verb|miss doing|错过做某事|miss doing 表示错过，不用 miss to do|neutral|He missed watching the football match last night.
name|noun|in the name of|以……的名义|in the name of 后接名词，表示以……名义|formal|The letter was written in the name of the whole class.
use|noun|make use of|利用|make use of 表示利用，good 可插在 use 前|neutral|We should make good use of our time.
use|verb|use up|用完；耗尽|use up 表示用完，代词作宾语放中间：use it up|neutral|We used up all the paper this morning.
however|adverb|however + adjective|无论多么|however 修饰形容词或副词，后接从句，不写成 however hard is the work|formal|However hard the work is, we will finish it on time.
rather|adverb|would rather do|宁愿做|would rather do 后接原形，否定是 would rather not do|neutral|I would rather stay at home than go out.
rather|adverb|rather than|而不是|rather than 连接并列成分，前后形式一致|neutral|He chose to walk rather than take a taxi.
kind|noun|a kind of|一种|a kind of 后接单数或不可数名词，表示一种|neutral|The panda is a kind of bear.
kind|adverb|kind of|有点儿|kind of 作副词表示有点儿，口语中常用|informal|The story is kind of sad.
whole|adjective|on the whole|总的来说|on the whole 表示总的来说，不用 on the whole of|neutral|On the whole, the trip was very pleasant.
whole|adjective|the whole + noun|整个|the whole 后接单数名词，谓语用单数|neutral|The whole class went to the museum.
together|adverb|get together|相聚|get together 表示相聚，不用 get together with each other 重复|neutral|We get together every Spring Festival.
together|adverb|together with|连同|together with 连接主语时谓语与前面主语一致|neutral|The teacher together with the students is planting trees.
matter|noun|no matter what|无论什么|no matter what 引导让步状语从句，不与 but 连用|neutral|No matter what happens, keep calm.
matter|verb|it doesn't matter|没关系|it doesn't matter 表示没关系，后接 if 从句|neutral|It doesn't matter if you are a little late.
fire|noun|catch fire|着火|catch fire 表示着火，不用 catch a fire|neutral|The dry grass caught fire quickly.
fire|noun|on fire|着火|on fire 表示正在燃烧，不作动词用|neutral|The kitchen was on fire when we arrived.
air|noun|by air|乘飞机|by air 表示乘飞机，不用 by the air|neutral|We will send the books to Beijing by air.
air|noun|in the air|在空中|in the air 表示在空中，也可表示“弥漫着”|neutral|I can smell rain in the air.
large|adjective|a large number of|大量|a large number of 修饰可数复数，谓语用复数|neutral|A large number of people came to the concert.
hard|adverb|work hard|努力工作|work hard 中 hard 是副词，hardly 表示几乎不|neutral|The students work hard to improve their grades.
hard|adjective|hard to do|很难做|hard to do 中 hard 是形容词，后接动词原形|neutral|This question is hard to answer.
word|noun|in other words|换句话说|in other words 表示换句话说，words 用复数|neutral|In other words, you disagree with the plan.
word|noun|keep one's word|遵守诺言|keep one's word 中 word 用单数，one's 随主语变化|neutral|She always keeps her word.
care|verb|care about|关心|care about 表示关心，care for 表示照顾|neutral|Young people care about the environment.
care|verb|care for|照顾|care for 表示照顾，也可表示喜欢|neutral|The nurse cares for the old man every day.
ground|noun|ground floor|一楼|ground floor 表示底楼，楼层前用 on|neutral|The library is on the ground floor.
fact|noun|in fact|事实上|in fact 表示事实上，不用 in the fact|neutral|In fact, the problem is not difficult.
believe|verb|believe in|信任；信仰|believe in 表示信任，believe sb 表示相信某人的话|neutral|You should believe in yourself.
book|verb|book a room|预订房间|book 作动词表示预订，不用 book a room 的 make 搭配|neutral|We booked a room near the station.
friend|noun|make friends with|与……交朋友|make friends with 中 friends 用复数|neutral|It is easy to make friends with her.
year|adverb|year by year|逐年|year by year 表示逐年，不用 year after year 替换“逐年”|neutral|The city is getting more beautiful year by year.
bed|noun|go to bed|上床睡觉|go to bed 不加 the，表示上床睡觉|neutral|I usually go to bed at nine.
bed|noun|in bed|卧床|in bed 表示卧床，不加 the|neutral|The boy stayed in bed because of a cold.
hour|noun|half an hour|半小时|half an hour 中 an 不能省，不说 half hour|neutral|She reads for half an hour every morning.
dark|noun|in the dark|在暗处|in the dark 表示在暗处，dark 作名词前加 the|neutral|The children were afraid of walking in the dark.
leave|verb|leave for|出发前往|leave for 后接目的地，不表示“离开某地”|neutral|They will leave for Shanghai tomorrow morning.
leave|verb|leave sb alone|让某人独处|leave sb alone 表示不打扰某人，代词放中间|neutral|Please leave me alone for a minute.
call|verb|call back|回电话|call back 表示回电话，代词放中间：call me back|neutral|I will call you back after the meeting.
call|verb|call on|号召；拜访|call on 后接人，表示号召或拜访|neutral|The teacher called on us to protect the river.
sea|noun|by sea|乘船|by sea 表示乘船，不用 by the sea 表示“乘船”|neutral|The goods were sent to the island by sea.
sea|noun|at sea|在海上|at sea 表示在海上，by sea 表示经海路|neutral|The sailors were at sea for three months.
rest|noun|take a rest|休息一下|take a rest 表示休息，rest 前加 a|neutral|You look tired; take a rest.
rest|noun|the rest of|其余的|the rest of 后接名词，谓语随名词单复数变化|neutral|The rest of the students are cleaning the classroom.
feel|verb|feel like doing|想做某事|feel like doing 表示想做，不用 feel like to do|neutral|I feel like eating some ice cream.
ready|adjective|be ready for|为……做好准备|be ready for 后接名词，be ready to do 后接动词|neutral|We are ready for the coming exam.
ready|adjective|get ready to do|准备做某事|get ready to do 后接动词原形，get ready for 后接名词|neutral|She got ready to go to school.
true|adjective|be true of|对……来说也是如此|be true of 表示适用于，be true to 表示忠实于|formal|This rule is true of every class.
play|verb|play a role in|在……中发挥作用|play a role in 后接 doing 或名词|neutral|Parents play a role in their children's growth.
run|verb|run out of|用完|run out of 后接宾语，run out 不及物|neutral|We ran out of milk this morning.
run|verb|run a business|经营企业|run a business 表示经营，不用 make a business|neutral|His uncle runs a small business in town.
mean|verb|mean to do|打算做|mean to do 表示打算，mean doing 表示意味着|neutral|I did not mean to hurt your feelings.
mean|verb|mean doing|意味着做|mean doing 表示意味着，主语常是事物|neutral|This new job will mean working on weekends.
certain|adjective|be certain of|确信|be certain of 后接名词或 doing，be certain to do 表示一定|neutral|She is certain of winning the game.
short|adjective|in short|简而言之|in short 表示简而言之，不与 in a word 混用|formal|In short, we need more time and money.
short|adjective|be short of|缺少|be short of 表示缺少，short 后接 of|neutral|The shop is short of fresh fruit today.
case|noun|in case|以防万一|in case 后接句子，in case of 后接名词|neutral|Take an umbrella in case it rains.
case|noun|in any case|无论如何|in any case 表示无论如何，不用 in any cases|neutral|In any case, we must arrive before noon.
show|verb|show sb around|带某人参观|show sb around 表示带某人参观，代词放中间|neutral|Let me show you around our school.
show|verb|show off|炫耀|show off 表示炫耀，代词放中间：show it off|neutral|He likes to show off his new bike.
later|adverb|sooner or later|迟早|sooner or later 表示迟早，不用 soon or late|neutral|Sooner or later, he will understand the truth.
least|adverb|at least|至少|at least 表示至少，否定是 at most|neutral|You should sleep at least eight hours a night.
point|verb|point out|指出|point out 表示指出，代词放中间：point it out|neutral|The teacher pointed out my spelling mistake.
point|noun|at this point|此时|at this point 表示此时，不用 in this point|neutral|At this point, we still cannot agree.
second|noun|in a second|马上|in a second 表示马上，不用 in second|neutral|The bus will arrive in a second.
sort|verb|sort out|整理；解决|sort out 表示整理或解决，代词放中间|neutral|I need to sort out my old books.
hundred|number|hundreds of|数以百计|hundreds of 后接复数名词，前不加 a|neutral|Hundreds of birds fly over the lake.
sight|noun|at first sight|乍一看|at first sight 表示乍一看，不用 in first sight|neutral|At first sight, the problem seemed easy.
sight|noun|lose sight of|看不见；忘记|lose sight of 后接宾语，sight 前不加 a|neutral|Never lose sight of your goal.
hold|verb|hold on|等一下；抓紧|hold on 表示等一下或抓紧，电话用语常用|neutral|Hold on! I need to find my keys.
hold|verb|hold a meeting|开会|hold a meeting 表示举行会议，不用 make a meeting|neutral|The school will hold a meeting for parents.
ask|verb|ask sb to do|请某人做某事|ask sb to do 表示请某人做，不说 ask sb do|neutral|The teacher asked us to finish the exercise.
possible|adjective|if possible|如果可能的话|if possible 表示如果可能，省略 it is|neutral|Please reply before Friday if possible.
happy|adjective|be happy with|对……满意|be happy with 表示对……满意，be happy to do 表示乐意|neutral|My parents are happy with my progress.
bad|adjective|be bad for|对……有害|be bad for 表示对……有害，be bad at 表示不擅长|neutral|Staying up late is bad for your health.
achieve|verb|achieve a goal|实现目标|achieve a goal 表示实现目标，不用 achieve a success 的搭配错误|formal|She worked hard to achieve her goal.
approach|noun|approach to|做某事的方法|approach to 中 to 是介词，后接 doing 或名词|academic|We need a new approach to teaching reading.
benefit|verb|benefit from|从……受益|benefit from 表示从……受益，benefit 是及物动词时直接接宾语|academic|Students benefit from reading every day.
challenge|noun|face a challenge|面对挑战|face a challenge 表示面对挑战，不用 face to a challenge|neutral|Young people should face every challenge bravely.
communicate|verb|communicate with|与……交流|communicate with 表示与……交流，不用 communicate to sb|neutral|We can communicate with people around the world.
concentrate|verb|concentrate on|专注于|concentrate on 后接名词或 doing，on 不可省|academic|Please concentrate on your own work.
decrease|verb|decrease by|下降了（幅度）|decrease by 后接幅度，decrease to 后接最终数值|academic|The price decreased by ten percent.
define|verb|define...as...|把……定义为|define A as B 表示把 A 定义为 B，as 不可省|academic|We can define this word as a kind of job.
describe|verb|describe...as...|把……描述为|describe A as B 表示把 A 描述为 B|academic|The reporter described the trip as a great success.
develop|verb|develop a habit|养成习惯|develop a habit 表示养成习惯，不用 develop a habit of doing 时漏 of|academic|It is important to develop a good reading habit.
discuss|verb|discuss...with...|与……讨论|discuss 是及物动词，直接接宾语，不说 discuss about|academic|We will discuss the plan with our teacher.
environment|noun|protect the environment|保护环境|environment 前通常加 the，表示自然环境|neutral|Everyone should do something to protect the environment.
evidence|noun|evidence for|支持……的证据|evidence 不可数，不说 evidences；evidence for 后接支持对象|academic|There is no evidence for his story.
explore|verb|explore the possibility|探索可能性|explore the possibility 后接 of doing|academic|The school is exploring the possibility of starting a club.
function|verb|function as|充当|function as 后接名词，表示充当某种角色|academic|The small room functions as a library.
ignore|verb|ignore the fact|无视事实|ignore 是及物动词，直接接宾语，不说 ignore of|academic|We cannot ignore the fact that he is right.
increase|verb|increase by|增加了（幅度）|increase by 后接幅度，increase to 后接最终值|academic|The number of readers increased by twenty percent.
involve|verb|be involved in|参与|be involved in 后接名词或 doing，in 不可省|academic|Many students are involved in the music festival.
method|noun|method of doing|做某事的方法|method of doing 用 of + doing，不用 method to do|academic|We learned a new method of remembering words.
occur|verb|occur to|某人想到|occur to sb 表示某人想到，主语是想法，不用 I occur|academic|A good idea occurred to me on my way home.
require|verb|require sb to do|要求某人做某事|require sb to do，不说 require sb do|academic|The rules require us to wear school uniforms.
respond|verb|respond to|回应|respond to 后接宾语，不用 respond 直接接人|academic|The manager responded to our email quickly.
theory|noun|in theory|理论上|in theory 表示理论上，in practice 表示实际上|academic|In theory, the plan should work well.
process|noun|in the process of|在……过程中|in the process of 后接 doing，表示在……过程中|academic|The old building is in the process of being repaired.
research|noun|do research on|对……进行研究|research 不可数，不说 researches；do research on 后接对象|academic|The scientist does research on sea animals.
strategy|noun|strategy for doing|做某事的策略|strategy for doing 用 for + doing，不用 strategy to do|academic|We need a better strategy for learning words.
common|adjective|have...in common|有共同之处|have sth in common 中 in common 固定，不加 a|neutral|The two brothers have a lot in common.
available|adjective|be available to|为……所可用|be available to 后接人，be available for 后接用途|academic|The new library is available to all students.
"""

USAGE_V153_ROWS: List[Dict[str, str]] = []
for _line in _RAW.strip().splitlines():
    _line = _line.strip()
    if not _line:
        continue
    _parts = _line.split("|")
    if len(_parts) != len(_FIELDS):
        raise ValueError(f"bad usage row ({len(_parts)} fields): {_line[:80]}")
    USAGE_V153_ROWS.append(dict(zip(_FIELDS, _parts)))

USAGE_V153_PROVENANCE = {
    "origin": "cijie_original_synthetic_v1.53",
    "generation_method": "ai_assisted_original_authorship",
    "synthetic": True,
    "human_review": False,
    "license": "CiJie-Original-Content-1.0",
}