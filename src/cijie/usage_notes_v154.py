"""v1.54 用法易错层扩充：240 条高频搭配、介词用法与中国学生 L1 提示（原创，AI 辅助）。

本模块仅保存原始行，由 ``scripts/export_usage_v154.py`` 与 v1.52–v1.53 的 518 条合并、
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
like|verb|like doing sth|喜欢做某事|like 表示习惯性喜好时常用 like doing，like to do 多指具体一次选择|neutral|My sister likes drawing animals.
people|noun|people are|people 作“人们”时视为复数|people 本身是复数，不说 peoples are，也不说 people is|neutral|Many people are waiting outside the hall.
mother|noun|Mother's Day|母亲节|Mother's Day 是节日专名，Mother 和 Day 首字母都大写|neutral|We made a card for Mother's Day.
father|noun|father's job|父亲的工作|谈论某人的父亲时常用 father's，不用 fathers|neutral|What is your father's job?
house|noun|house + 介词|房屋的位置搭配|house 指建筑，home 指家；地址前常用 in/at the house|neutral|They live in a small house near the park.
head|noun|head for|朝……前进|head for 表示朝某地走，for 不可省|neutral|We headed for the station after lunch.
water|noun|a glass of water|一杯水|water 不可数，不说 a water，用 a glass of water|neutral|Please give me a glass of water.
door|noun|next door|隔壁|next door 是固定搭配，不加 the|neutral|A new family moved in next door.
small|adj|small + noun|小的|small 修饰名词，不加 -ly 当形容词，不说 smallly|neutral|They live in a small flat.
girl|noun|a girl of...|……岁的女孩|表达年龄用 a girl of ten，不用 a girl ten years|neutral|She is a girl of ten with bright eyes.
voice|noun|in a low voice|低声地|in a low voice 是固定搭配，voice 前有形容词时加 a|neutral|He spoke in a low voice at the back.
black|adj|black tea|红茶|black tea 指红茶，不是“黑茶”；绿茶是 green tea|neutral|My grandfather drinks black tea every morning.
country|noun|in the country|在乡下|in the country 可指乡下，in a country 指在一个国家|neutral|They spent the weekend in the country.
woman|noun|a woman doctor|女医生|woman 作定语修饰名词时通常用单数，复数用 women doctors|neutral|A woman doctor checked the students.
dear|adj|Dear + 称呼|书信开头的称呼|Dear 后接姓名或称呼，正式信件常用 Dear Mr. Li|neutral|Dear Mr. Li, thank you for your help.
money|noun|much money|很多钱|money 不可数，不说 many moneys，用 much money|neutral|We do not have much money for the trip.
project|noun|work on a project|做一个项目|project 常与 on 搭配，work on a project 表示从事项目|neutral|Our group is working on a project about rain.
story|noun|tell a story|讲故事|tell a story 是固定搭配，不用 say a story|neutral|Grandma told us a story about the sea.
high|adj|high price|高价|high 指高度或数值高，不用 expensive 修饰 price 时注意搭配|neutral|The high price kept many buyers away.
chapter|noun|in Chapter One|在第一章|章节前用 in，Chapter 和序数词首字母大写|neutral|The hero appears in Chapter One.
read|verb|read aloud|大声朗读|read aloud 表示朗读，aloud 不加 -ly|neutral|Please read the passage aloud after me.
alone|adj|leave...alone|让……独自待着|leave sb alone 中 alone 是副词，不能用 lonely|neutral|Please leave the tired child alone.
family|noun|family members|家庭成员|family 作“家人”整体时可接复数动词，作“家庭”时多接单数|neutral|My family members all like hiking.
general|adj|in general|总的来说|in general 是固定短语，不加 the|neutral|In general, the plan works well.
able|adj|be able to do|能够做某事|be able to 后接动词原形，不能用 can 重复，不说 be able to can|neutral|She is able to solve the problem herself.
town|noun|in town|在城里|in town 常不加 the，表示在本地城区|neutral|We met an old friend in town yesterday.
captain|noun|captain of...|……的队长|captain of 后接团队，表示队长或船长|neutral|He is captain of the school team.
river|noun|across the river|在河对岸|across the river 表示在河的另一边，through 表示穿过|neutral|The small village lies across the river.
land|verb|land on|降落在|land on 后接表面，表示降落在某处|neutral|The bird landed on the narrow branch.
lost|adj|get lost|迷路|lose 的过去分词 lost 可作形容词，get lost 表示迷路|neutral|We got lost in the old streets.
body|noun|body language|肢体语言|body language 是固定搭配，不用 body's language|neutral|Her body language showed that she was nervous.
lady|noun|the lady in...|穿……的女士|lady 前常加 the，in 后接衣服表示穿着|neutral|The lady in blue is our new teacher.
live|verb|live in/on/at|居住在某地|live in 大城市/国家，live on 街道/楼层，live at 具体门牌|neutral|They live on Green Street near the park.
street|noun|on the street|在街上|street 前用 on，表示在街道上|neutral|The children played on the quiet street.
early|adverb|early in the morning|清早|early 作副词时不加 -ly，early in the morning 是固定搭配|neutral|She always wakes up early in the morning.
master|noun|a master of...|……的主人/大师|master of 后接领域或技能，表示掌握者|neutral|She is a master of paper cutting.
order|noun|in order to do|为了做某事|in order to 后接动词原形，不用 in order that doing|neutral|Speak slowly in order to be understood.
table|noun|at the table|在桌旁/用餐|at the table 表示在桌旁或吃饭，on the table 表示在桌面上|neutral|The family sat at the table and talked.
cold|adj|catch a cold|感冒|catch a cold 是固定搭配，cold 前加 a|neutral|He caught a cold after the long walk.
different|adj|be different from|与……不同|different from 是常见搭配，不用 different with|neutral|Her answer is different from mine.
forward|adv|look forward to|期待|look forward to 后接名词或 doing，to 是介词|neutral|I look forward to seeing you again.
question|noun|ask a question|提问|ask a question 是固定搭配，不用 make a question|neutral|May I ask a question about the rule?
sound|noun|make a sound|发出声音|sound 作“声音”可数，make a sound 表示发出声响|neutral|The old door made a strange sound.
boat|noun|by boat|乘船|by boat 表示方式时不加 the，take a boat 表示乘船|neutral|They crossed the lake by boat.
city|noun|in the city|在城市里|city 前常加 the，表示所在城市|neutral|There are many old trees in the city.
understand|verb|understand + 宾语|理解某人/某事|understand 是及物动词，直接接宾语，不说 understand about|neutral|I understand your worry about the exam.
become|verb|become + 形容词/名词|变得；成为|become 是系动词，后接形容词，不用 become + 副词|neutral|The sky became dark before the rain.
fine|adj|That's fine.|没关系；很好|fine 可表示“可以、没问题”，不表示“罚款”作此用法|neutral|That's fine, we can meet at four.
front|noun|in front of|在……前面|in front of 指在外部前面，in the front of 指内部前部|neutral|A tall tree stands in front of the house.
idea|noun|have no idea|不知道|have no idea 表示不知道，后接从句时用 that/where 等|neutral|I have no idea where he went.
number|noun|a number of|许多|a number of 后接可数名词复数，谓语用复数|neutral|A number of students joined the club.
ought|modal|ought to do|应该做某事|ought 后接 to do，不用 ought do|neutral|You ought to apologize to your friend.
reason|noun|the reason for|……的原因|reason for 后接名词或 doing，不用 reason of|neutral|What is the reason for the delay?
strange|adj|be strange to|对……陌生|be strange to sb 表示对某人来说陌生|neutral|The streets were strange to the new visitor.
answer|noun|the answer to|……的答案|answer to 后接问题或对象，不用 answer of|neutral|Do you know the answer to this question?
chance|noun|by chance|偶然|by chance 表示偶然，不加 the|neutral|We met by chance at the bookstore.
fear|noun|in fear of|害怕|in fear of 后接名词或 doing，表示害怕某事|neutral|Many people live in fear of the future.
food|noun|food and drink|食物和饮料|food 一般不可数，指种类时可说 foods|neutral|We packed food and drink for the trip.
hair|noun|have short hair|留短发|hair 指全部头发时不可数，不用 hairs|neutral|She has short black hair.
power|noun|the power to do|做某事的能力/权力|power 后接 to do，不用 power of doing 表示能力时|neutral|The tool has the power to save time.
road|noun|on the road|在路上|on the road 表示在路上或旅途中|neutral|The bus broke down on the road.
earth|noun|on earth|究竟；在世上|on earth 可表示究竟，也可表示在地球上|neutral|What on earth are you doing here?
green|adj|green with envy|非常嫉妒|green with envy 是固定表达，不表示绿色|neutral|He was green with envy at her prize.
line|noun|in line|排队|in line 表示排队，on line 可表示在线|neutral|Please wait in line for your turn.
sleep|verb|go to sleep|入睡|go to sleep 表示入睡，go to bed 表示上床|neutral|The baby went to sleep in my arms.
free|adj|be free to do|可以自由做某事|be free to do 表示可以随意做，不用 be free doing|neutral|You are free to ask any questions.
stand|verb|cannot stand doing|无法忍受做某事|cannot stand 后接 doing，表示无法忍受|neutral|I cannot stand waiting in long lines.
trouble|noun|have trouble doing|做某事有困难|have trouble doing 中 trouble 后接 doing，不加 to|neutral|She has trouble remembering long words.
form|noun|in the form of|以……的形式|in the form of 后接名词，表示以某种形式|neutral|The gift came in the form of a book.
state|noun|in a state of|处于……状态|in a state of 后接名词，表示处于某种状态|neutral|The old house is in a state of disrepair.
wind|noun|strong wind|大风|wind 表示风时通常不可数，强调一阵风可说 a strong wind|neutral|A strong wind blew all night.
party|noun|at the party|在聚会上|at the party 表示在聚会现场，party 前加 the|neutral|We sang two songs at the party.
wild|adj|in the wild|在野外|in the wild 是固定短语，表示在自然环境中|neutral|These birds rarely appear in the wild.
afraid|adj|be afraid of|害怕|be afraid of 后接名词或 doing，不用 be afraid to 表示害怕时混用|neutral|The little girl is afraid of the dark.
bear|noun|bear in mind|记住|bear in mind 表示记住，bear 是动词“承担”|neutral|Bear in mind that the train leaves early.
doctor|noun|go to the doctor|去看医生|go to the doctor 是固定表达，doctor 前加 the|neutral|You should go to the doctor if the pain continues.
public|adj|in public|公开地|in public 表示在公共场合，不加 the|neutral|He is shy and seldom speaks in public.
seem|verb|seem to do|似乎做某事|seem 后接 to do 或形容词，不用 seem doing|neutral|They seem to enjoy the new game.
stay|verb|stay at home|待在家里|stay at home 中 home 前不加 to|neutral|We stayed at home during the storm.
foot|noun|on foot|步行|on foot 表示步行，不加 the|neutral|We go to school on foot every day.
person|noun|in person|亲自|in person 是固定短语，表示本人亲自|neutral|You must sign the form in person.
clear|adj|make it clear that|明确表示|make it clear that 中 it 不可省|neutral|She made it clear that she needed help.
distance|noun|in the distance|在远处|in the distance 表示在远处，不加 the 以外的词|neutral|A small light appeared in the distance.
paper|noun|a piece of paper|一张纸|paper 不可数，用 a piece of paper，不说 a paper|neutral|He drew a map on a piece of paper.
therefore|adv|therefore + 结果|因此|therefore 是副词，连接结果时前面常加分号或句号|formal|The road was closed; therefore, we took another route.
company|noun|keep sb company|陪伴某人|keep sb company 中 company 前不加 a|neutral|My dog keeps me company when I read.
doubt|verb|doubt whether/if|怀疑是否|doubt 后接 whether/if 表示怀疑是否，不用 doubt that 表示怀疑|neutral|I doubt whether he will arrive on time.
game|noun|play a game|玩游戏|play a game 是固定搭配，不用 do a game|neutral|The children played a game in the yard.
letter|noun|write a letter to|给……写信|write a letter to sb 中 to 不可省|neutral|She wrote a letter to her pen friend.
slow|adj|slow down|慢下来|slow 作动词时与 down/up 搭配，表示减速|neutral|Please slow down near the school gate.
wood|noun|made of wood|木制的|wood 表示材料时不可数，不用 woods|neutral|The little chair is made of wood.
deal|noun|a great deal of|大量的|a great deal of 后接不可数名词|neutral|He spent a great deal of time on the project.
human|noun|human beings|人类|human 作名词可数，泛指人类常用 human beings|neutral|Climate change affects all human beings.
manner|noun|in a ... manner|以……的方式|in a ... manner 中 manner 前有形容词时加 a|formal|She answered in a calm manner.
wait|verb|wait for|等待|wait for 后接人或物，wait 后不直接接宾语|neutral|We waited for the bus in the rain.
wonder|verb|wonder if/whether|想知道是否|wonder 后接 if/whether 从句，不用 wonder that 表示想知道|neutral|I wonder if you can help me.
late|adj|be late for|迟到|be late for 后接活动，不用 be late to 表示迟到时|neutral|He was late for the morning meeting.
sense|noun|make sense|有道理；讲得通|make sense 是固定搭配，不加 a|neutral|Your explanation makes sense to me.
attention|noun|pay attention to|注意|pay attention to 中 to 是介词，后接名词或 doing|neutral|Please pay attention to the road signs.
heavy|adj|heavy rain|大雨|heavy 可修饰 rain/traffic，表示量大，不用 big rain|neutral|Heavy rain stopped the football match.
present|verb|present sth to sb|把某物呈交给某人|present 作动词时重音在后，present sth to sb 不用 present sb sth|formal|The head teacher presented the prize to the winner.
nature|noun|by nature|天生地|by nature 表示天生，不加 a|neutral|She is quiet by nature.
business|noun|on business|出差|on business 表示因公出差，不加 a|neutral|My father is away on business this week.
question|noun|out of the question|不可能|out of the question 表示不可能，out of question 旧式表“无疑”|formal|Another trip this month is out of the question.
number|noun|the number of|……的数量|the number of 后接复数名词，谓语用单数|neutral|The number of visitors is increasing.
interest|noun|take an interest in|对……感兴趣|take an interest in 中 an 不可省|neutral|He took an interest in ancient maps.
fear|noun|for fear of|以免；生怕|for fear of 后接名词或 doing，表示生怕|formal|She spoke softly for fear of waking the baby.
power|noun|come to power|上台执政|come to power 是固定短语，不加 the|formal|The new leader came to power last year.
account|noun|take...into account|把……考虑在内|take sth into account 中 account 前不加 the|formal|We must take the weather into account.
character|noun|in character|符合性格|in character 表示符合某人性格，out of character 表示反常|neutral|His quiet reply was in character.
especially|adv|especially + 强调部分|尤其|especially 是副词，修饰形容词、副词或整个句子|academic|The course is useful, especially for new students.
field|noun|in the field of|在……领域|in the field of 后接学科或行业|academic|She works in the field of language teaching.
knowledge|noun|knowledge of|对……的了解|knowledge 不可数，a good knowledge of 可加 a|academic|He has a good knowledge of Chinese history.
length|noun|at length|详细地；终于|at length 可表示详细地，也可表示终于|formal|The teacher explained the rule at length.
service|noun|be of service to|对……有帮助|be of service to sb 表示对某人有帮助|formal|The map was of great service to us.
youth|noun|in one's youth|在年轻时|in one's youth 表示在某人的青年时期|formal|My grandfather wrote poetry in his youth.
army|noun|join the army|参军|join the army 中 the 不可省|neutral|He joined the army after graduation.
bill|noun|pay the bill|付账|pay the bill 是固定搭配，不用 pay for the bill|neutral|Could we have the bill, please?
born|adj|be born in/on|出生在|be born in 后接地点或年份，on 后接具体日期|neutral|She was born on a cold winter morning.
daughter|noun|the daughter of|……的女儿|daughter of 后接父母，表示某人的女儿|neutral|She is the daughter of a village teacher.
forest|noun|in the forest|在森林里|forest 前用 in，表示在森林内部|neutral|They camped in the forest for one night.
husband|noun|her husband|她的丈夫|husband 前常用物主代词，不用 the husband 泛指|neutral|Her husband teaches maths at a primary school.
island|noun|on the island|在岛上|island 前用 on，表示在岛屿表面|neutral|A small village sits on the island.
office|noun|at the office|在办公室|at the office 表示在办公地点，in the office 指在办公室内|neutral|I will be at the office until six.
professor|noun|professor of|……教授|professor of 后接学科，表示某学科的教授|academic|She is a professor of environmental science.
strength|noun|strengths and weaknesses|优点和缺点|strength 可数，表示优点或长处|neutral|Knowing your strengths and weaknesses helps you learn.
board|noun|on board|在船/飞机上|on board 表示在交通工具上，不加 the|neutral|All passengers are now on board.
fresh|adj|fresh air|新鲜空气|fresh air 不可数，不加 a|neutral|We opened the window to let in fresh air.
history|noun|in history|在历史上|in history 表示在历史中，不加 the|neutral|He is one of the greatest writers in history.
plan|noun|make a plan|制定计划|make a plan 是固定搭配，不用 do a plan|neutral|We made a plan for the summer holiday.
safe|adj|keep...safe|保护……安全|keep sb/sth safe 中 safe 是形容词|neutral|Wearing a helmet keeps your head safe.
position|noun|in a position to do|有条件做某事|in a position to do 表示有能力或条件做|formal|We are not in a position to answer yet.
silence|noun|in silence|沉默地|in silence 表示沉默地，不加 a|neutral|They walked home in silence.
soul|noun|heart and soul|全心全意|heart and soul 是固定短语，作副词用|neutral|She devoted herself heart and soul to teaching.
blood|noun|in cold blood|冷酷地|in cold blood 表示冷酷无情地，不加 a|formal|The rule was enforced in cold blood.
direction|noun|in the direction of|朝……方向|in the direction of 后接名词，表示朝某方向|neutral|He walked in the direction of the station.
education|noun|get a good education|接受良好教育|education 不可数，get a good education 中加 a|neutral|Every child should get a good education.
follow|verb|follow one's advice|听从建议|follow advice 是固定搭配，不用 listen advice|neutral|I followed my teacher's advice and reviewed early.
quiet|adj|keep quiet|保持安静|keep quiet 中 quiet 是形容词，不用 quietly|neutral|Please keep quiet during the test.
wrong|adj|be wrong with|……出毛病|What's wrong with...? 是固定句型|neutral|What is wrong with the old clock?
floor|noun|on the floor|在地板上|on the floor 表示在楼层表面，on the third floor 表示在第三层|neutral|The papers were spread on the floor.
garden|noun|in the garden|在花园里|garden 前用 in，表示在花园内部|neutral|We planted tomatoes in the garden.
probably|adv|probably + 动词|很可能|probably 通常放在助动词后、实义动词前|neutral|She will probably arrive before noon.
save|verb|save time|节省时间|save 可表示节省，也可表示拯救，注意语境|neutral|Taking the subway can save a lot of time.
smile|verb|smile at|对……微笑|smile at 后接对象，不用 smile to|neutral|The nurse smiled at the nervous child.
village|noun|in the village|在村里|village 前用 in，表示在村庄里|neutral|He grew up in a quiet mountain village.
wide|adj|wide range of|广泛的|a wide range of 后接复数名词|academic|The library offers a wide range of books.
piece|noun|a piece of advice|一条建议|advice 不可数，用 a piece of advice|neutral|She gave me a piece of advice before the interview.
shot|noun|a shot at|一次尝试|a shot at doing 表示尝试做某事|informal|Give me a shot at solving the puzzle.
subject|noun|be subject to|易受……影响|be subject to 后接名词，表示受某种影响|academic|The plan is subject to final approval.
wall|noun|on the wall|在墙上|on the wall 表示在墙面上，in the wall 表示嵌入墙内|neutral|A map of China hangs on the wall.
warm|adj|warm up|热身；变暖|warm up 可表示运动前热身，也可表示天气变暖|neutral|We warmed up for ten minutes before running.
corner|noun|around the corner|在拐角处；即将到来|around the corner 可表示在拐角处，也可表示即将来临|neutral|The summer holiday is around the corner.
duty|noun|on duty|值班|on duty 表示值班，不加 the|neutral|Two nurses are on duty at night.
finally|adv|finally + 结果|终于|finally 通常放在句首或动词前，表示经过过程后终于|neutral|We finally found the lost key under the mat.
purpose|noun|on purpose|故意地|on purpose 表示故意，不加 the|neutral|He knocked over the cup on purpose.
shore|noun|on the shore|在岸边|on the shore 表示在岸上，off the shore 表示离岸|neutral|They collected shells on the shore.
snow|noun|heavy snow|大雪|snow 不可数，heavy snow 表示大雪|neutral|Heavy snow closed the mountain road.
danger|noun|in danger|处于危险中|in danger 不加 the，表示处境危险|neutral|The lost hikers were in great danger.
force|noun|by force|强行地|by force 表示用武力或强行，不加 the|formal|We should not settle the argument by force.
likely|adj|be likely to do|很可能做某事|be likely to do 后接动词原形|neutral|The team is likely to win the final.
natural|adj|It is natural to do|做某事很自然|It is natural to do 中 it 是形式主语|neutral|It is natural to feel nervous before a speech.
soft|adj|soft drink|软饮料|soft drink 指不含酒精的饮料，不是“软饮”|neutral|He ordered a soft drink instead of coffee.
view|noun|in my view|在我看来|in my view 表示依我看，不加 the|neutral|In my view, the plan needs more time.
force|noun|come into force|生效|come into force 表示法律或规则生效|formal|The new rule will come into force next month.
knowledge|noun|to my knowledge|据我所知|to my knowledge 是固定表达，不加 the|formal|To my knowledge, no one has complained.
account|noun|on account of|因为|on account of 后接名词，表示由于|formal|The match was put off on account of rain.
character|noun|character building|品格培养|character building 指品格塑造，不用 character's building|academic|The program emphasizes character building through service.
service|noun|out of service|停止使用|out of service 表示设备停用，不加 the|neutral|The lift is out of service today.
save|verb|save...from|把……从……中救出|save sb from doing 表示使某人免于|neutral|The new rule saved us from making a costly mistake.
board|noun|across the board|全面地|across the board 表示普遍地、全面地|formal|Prices rose across the board last year.
turn|noun|in turn|依次；反过来|in turn 表示依次或反过来，不加 the|formal|The students read the poem in turn.
change|noun|for a change|换换口味|for a change 表示换个方式或新鲜一下|informal|Let's walk home for a change.
mind|noun|change one's mind|改变主意|change one's mind 中 mind 前用物主代词|neutral|She changed her mind and stayed home.
mind|verb|keep in mind|记住|keep sth in mind 中用 in，不用 on；mind 前不加 the|neutral|Please keep the rules in mind during the test.
point|noun|to the point|切题；中肯|to the point 表示简洁切题，beside the point 表示离题|formal|Her answer was short and to the point.
point|verb|point to|指向；表明|point to 可表示指向某处，也可表示表明某种可能|neutral|The facts point to a simple answer.
practice|noun|in practice|实际上|in practice 表示实际上，in theory 表示理论上|neutral|In practice, the plan is harder to carry out.
practice|noun|put into practice|把……付诸实践|put sth into practice 中 practice 前不加 the|formal|The class put the new method into practice.
process|noun|the whole process|整个过程|the whole process 表示全过程，process 前用 the，不用 whole of process|neutral|We watched the whole process with care.
process|verb|process information|处理信息|process 作动词表示加工、处理，直接接宾语|academic|The brain processes information very quickly.
report|verb|report to|向……汇报|report to sb 表示向某人汇报，report on 表示报道|academic|All teams report to the project leader every Friday.
offer|noun|make an offer|出价；提议|make an offer 是固定搭配，表示提出报价|neutral|The company made an offer for the old building.
serve|verb|serve as|充当；担任|serve as 后接名词，表示起……作用|formal|The small room serves as a meeting place.
direct|adj|direct contact|直接接触|direct 作形容词表示直接的，不用 directly 修饰名词|academic|The disease spreads through direct contact.
support|noun|in support of|支持|in support of 后接名词，表示支持某人或某观点|formal|Many students spoke in support of the plan.
value|verb|value...for...|因……而重视|value sth for sth 表示因某特点而重视|academic|We value the book for its clear explanations.
reason|verb|reason with sb|与某人讲理|reason with sb 表示试图说服某人|formal|It is hard to reason with an angry child.
chance|noun|chances are|很可能|chances are that... 表示很有可能|informal|Chances are that the train will be late.
interest|verb|interest sb in|使某人对……感兴趣|interest sb in sth 表示使某人对某物感兴趣|formal|The teacher interested us in local history.
sense|verb|sense that|感觉到|sense 作动词可直接接从句，表示察觉到|formal|She sensed that something was wrong.
sense|noun|in a sense|在某种意义上|in a sense 是固定短语，不加 the|formal|In a sense, failure can teach us more.
law|noun|by law|依法|by law 表示按照法律规定，不加 the|formal|Smoking is banned in public places by law.
spirit|noun|in high spirits|情绪高涨|in high spirits 中 spirits 用复数|neutral|The students were in high spirits after the match.
truth|noun|tell the truth|说实话|tell the truth 中 the 不可省|neutral|Please tell me the truth about the broken window.
sort|noun|sort of|有点；种类|sort of 可表示有点，sort of book 表示某类书|informal|I am sort of tired after the long trip.
try|noun|have a try|试一试|have a try 表示尝试一次，try 前加 a|neutral|Why not have a try at the new game?
learn|verb|learn a lesson|吸取教训|learn a lesson 表示从中吸取教训，不用 learn lesson from 时漏 a|neutral|The team learned a lesson from the defeat.
carry|verb|carry out|执行；实施|carry out 表示执行计划或实验，不用 carry on 表示实施|academic|The class carried out a simple experiment.
course|noun|take a course|修一门课|take a course in 表示修某方面的课程，不用 take a course of|neutral|She plans to take a course in design.
moment|noun|in a moment|马上；一会儿|in a moment 表示很快，不加 the；at the moment 表示此刻|neutral|The doctor will be here in a moment.
voice|verb|voice one's opinion|表达意见|voice 作动词表示表达，直接接 opinion/view|formal|Students are encouraged to voice their opinions.
wonder|noun|no wonder|难怪|no wonder 后接从句，表示难怪|neutral|No wonder you are tired after that walk.
experience|verb|experience difficulty|经历困难|experience 作动词表示经历，直接接名词|academic|The team experienced difficulty in finding a guide.
experience|noun|work experience|工作经验|experience 表示经验时不可数，表示经历时可数|neutral|She has three years of work experience.
control|noun|under control|得到控制|under control 表示处于控制之下，out of control 表示失控|neutral|The fire was soon brought under control.
control|verb|control for|控制（变量）|control for 表示在研究中控制某变量|academic|The study controlled for age and prior knowledge.
trade|noun|trade with|与……贸易|trade with 后接国家或伙伴，trade in 后接商品|academic|The port trades with many countries.
trade|verb|trade...for...|用……交换……|trade A for B 表示用 A 换 B|neutral|He traded his old bike for a new one.
factor|noun|a key factor in|……的关键因素|factor in 后接名词，表示某方面的因素|academic|Time is a key factor in the experiment.
feature|noun|a feature of|……的特点|feature of 后接整体，表示其特征|academic|The main feature of the design is its simplicity.
function|noun|a function of|……的函数；取决于|a function of 可表示取决于某因素|academic|The cost is a function of time and distance.
impact|noun|have an impact on|对……有影响|have an impact on 中 an 不可省，on 不可换为 to|academic|Exercise has a positive impact on sleep.
issue|noun|raise an issue|提出问题|raise an issue 表示提出问题或议题|academic|The report raised an important issue about safety.
involve|verb|involve doing|包含做某事|involve 后接 doing，不用 involve to do|academic|The job involves working with children.
occur|verb|it occurs to sb that|某人想到|it occurs to sb that 中 it 是形式主语|formal|It occurred to me that I had left the door open.
prove|verb|prove to be|证明是|prove to be 后接形容词或名词，表示结果是|academic|The method proved to be reliable.
provide|verb|provide sb with sth|向某人提供某物|provide sb with sth，也可 provide sth for sb|academic|The school provides students with free lunch.
require|verb|require that...|要求……|require that 从句常用 should + 动词原形|academic|The rules require that every member attend the meeting.
result|noun|as a result of|由于|as a result of 后接名词，as a result 后接结果|academic|The flight was canceled as a result of the storm.
result|noun|as a result|因此|as a result 单独使用，as a result of 后接名词|academic|The rain stopped; as a result, the game began.
tend|verb|tend to do|倾向于做某事|tend to do 表示往往，tend to 后接动词原形|academic|Young children tend to imitate adults.
term|noun|in terms of|就……而言|in terms of 后接名词，表示从某方面看|academic|In terms of cost, the second plan is better.
vary|verb|vary from...to...|从……到……不等|vary from A to B 表示因对象而异|academic|Prices vary from store to store.
compare|verb|compare...with...|把……与……比较|compare A with B 表示比较异同，compare A to B 常表示比喻|academic|The report compares the two methods with care.
consider|verb|consider doing|考虑做某事|consider 后接 doing，不用 consider to do|academic|We are considering moving the office.
develop|verb|develop into|发展成为|develop into 后接名词，表示演变成|academic|The small club developed into a national group.
include|verb|include...in...|把……包括在内|include 是及物动词，直接接宾语|academic|Please include your name in the form.
increase|noun|on the increase|在增加|on the increase 表示正在增长|formal|Road traffic is on the increase.
influence|noun|under the influence of|在……影响下|under the influence of 后接名词，表示受影响|formal|The decision was made under the influence of emotion.
lack|noun|a lack of|缺乏|a lack of 后接不可数或复数名词|academic|The project failed because of a lack of time.
lack|verb|lack sth|缺乏某物|lack 是及物动词，直接接宾语，不用 lack of|academic|The team lacks enough experience.
lead|verb|lead a quiet life|过着安静的生活|lead a ... life 表示过着某种生活，不说 live a life 时混用 lead|neutral|They lead a quiet life in the countryside.
matter|verb|It doesn't matter.|没关系|It doesn't matter 是固定表达，matter 作动词|neutral|It doesn't matter if you arrive a little late.
means|noun|by means of|通过|by means of 后接名词或 doing，表示借助|formal|They solved the problem by means of a simple test.
mistake|noun|by mistake|错误地|by mistake 表示无意中弄错，不加 a|neutral|I took your umbrella by mistake.
need|noun|in need of|需要|in need of 后接名词，表示需要某物|formal|The old building is in need of repair.
opinion|noun|in one's opinion|在某人看来|in one's opinion 中用物主代词，不用 the|neutral|In my opinion, the film is worth seeing.
purpose|noun|for the purpose of|为了……目的|for the purpose of 后接名词或 doing|formal|The meeting was held for the purpose of planning the trip.
depend|verb|depend upon|依靠|depend upon 与 depend on 同义，正式语体更常用 upon|formal|The village depends upon the river for water.
"""

USAGE_V154_ROWS: List[Dict[str, str]] = []
for _line in _RAW.strip().splitlines():
    _line = _line.strip()
    if not _line:
        continue
    _parts = _line.split("|")
    if len(_parts) != len(_FIELDS):
        raise ValueError(f"bad usage row ({len(_parts)} fields): {_line[:80]}")
    USAGE_V154_ROWS.append(dict(zip(_FIELDS, _parts)))

USAGE_V154_PROVENANCE = {
    "origin": "cijie_original_synthetic_v1.54",
    "generation_method": "ai_assisted_original_authorship",
    "synthetic": True,
    "human_review": False,
    "license": "CiJie-Original-Content-1.0",
}