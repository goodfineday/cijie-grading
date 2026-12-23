"""v1.21 G5 核心高频原创释义/例句（100 条）。"""

from __future__ import annotations

from typing import List, Tuple

_G5_V121_TSV = """
god\t神\tThe old story speaks of a kind god.
government\t政府\tThe government built a new road.
actually\t实际上\tActually, the shop closes at six.
information\t信息\tThe website gives useful information.
death\t死亡\tThe old story tells of a king's death.
university\t大学\tShe hopes to study at a university.
probably\t很可能\tIt will probably rain tonight.
community\t社区\tThe community built a small garden.
development\t发展\tThe town has seen steady development.
political\t政治的\tThe class discussed a political issue.
available\t可获得的；有空的\tThe book is available in the library.
education\t教育\tEducation helps people grow.
sometimes\t有时\tSometimes we walk home together.
experience\t经验；经历\tTravel gives us new experience.
department\t部门；系\tThe science department has new labs.
sex\t性别\tThe form asks for age and sex.
shot\t镜头；射击；注射\tThe nurse gave him a flu shot.
security\t安全；安保\tThe building has tight security.
dead\t死的；不动的\tThe plant looked dead after the frost.
performance\t表演；表现\tThe class gave a great performance.
themselves\t他们自己\tThey built the model themselves.
production\t生产；产量\tThe farm increased its production.
management\t管理\tGood management keeps the team calm.
attention\t注意；关注\tPlease pay attention to the sign.
hell\t地狱；痛苦\tThe old tale speaks of heaven and hell.
decision\t决定\tIt was a hard decision to make.
kill\t杀死\tDo not kill the spider; take it outside.
situation\t情况；形势\tThe situation is better today.
technology\t技术\tTechnology changes how we learn.
currently\t目前\tThe library is currently closed.
election\t选举\tThe school held a class election.
financial\t财务的；金融的\tShe asked for financial advice.
die\t死亡；枯萎\tPlants die without water.
recently\t最近\tI saw him recently at the park.
addition\t增加；加法\tThe new room is a useful addition.
conference\t会议\tThe teacher spoke at a conference.
difference\t差异；区别\tWhat is the difference between them?
population\t人口\tThe city population is growing.
potential\t潜力；潜在的\tThe young player has great potential.
treatment\t治疗；对待\tThe treatment helped her sleep.
beginning\t开始；开端\tThe beginning of the book is slow.
certainly\t当然；确实\tI certainly agree with you.
interesting\t有趣的\tThe museum is very interesting.
particular\t特定的；特别的\tShe has a particular love of birds.
previous\t以前的\tThe previous owner planted this tree.
positive\t积极的；正的\tKeep a positive attitude toward study.
throughout\t遍及；贯穿\tThe song was popular throughout the school.
significant\t重要的；显著的\tThere is a significant change in the weather.
movement\t运动；移动\tThe slow movement of the boat was calm.
statement\t陈述；声明\tThe principal made a short statement.
ability\t能力\tReading is a basic ability.
collection\t收藏；收集\tThe library has a large collection.
developed\t发达的；发展的\tThe town developed quickly.
generally\t一般地；通常\tWe generally eat lunch at noon.
interested\t感兴趣的\tShe is interested in space.
secretary\t秘书\tThe secretary answered the phone.
insurance\t保险\tTravel insurance gives peace of mind.
majority\t大多数\tThe majority of students walk to school.
physical\t身体的；物理的\tPhysical exercise keeps us strong.
seriously\t认真地；严重地\tPlease take the warning seriously.
australian\t澳大利亚的；澳大利亚人\tThe Australian team arrived today.
cancer\t癌症\tThe clinic helps people with cancer.
direction\t方向；指导\tWe walked in the wrong direction.
independent\t独立的\tShe is an independent thinker.
operation\t手术；运作\tThe operation went well.
commission\t委员会；佣金\tThe city formed a planning commission.
literally\t字面上；确实地\tThe box was literally full of books.
necessary\t必要的\tA coat is necessary in winter.
yesterday\t昨天\tWe visited the museum yesterday.
directly\t直接地\tThe road goes directly to the station.
professor\t教授\tThe professor explained the theory.
effective\t有效的\tThis is an effective way to study.
reality\t现实\tThe story mixes dream and reality.
agreement\t协议；同意\tThey reached an agreement after lunch.
comment\t评论；意见\tShe left a kind comment.
equipment\t设备\tThe lab has new equipment.
otherwise\t否则；另外\tHurry, otherwise we will be late.
drug\t药物\tThe doctor gave a drug for the pain.
executive\t主管；行政的\tThe executive approved the plan.
therefore\t因此\tThe road was closed; therefore, we walked.
activity\t活动\tReading is a quiet activity.
condition\t条件；状况\tThe car is in good condition.
division\t分割；部门\tThe class learned long division.
location\t位置；地点\tThe location of the shop is perfect.
murder\t谋杀\tThe novel begins with a murder.
distance\t距离\tThe distance between the towns is short.
protection\t保护\tThe park needs better protection.
religious\t宗教的\tThe old building has religious art.
wonderful\t精彩的；极好的\tWe had a wonderful time.
everybody\t每个人\tEverybody enjoyed the concert.
solution\t解决方案\tWe found a simple solution.
critical\t关键的；批判的\tWater is critical for life.
generation\t一代；产生\tThe older generation shares stories.
sexual\t性的；性别的\tThe book explains sexual health.
authority\t权威；当局\tThe local authority repaired the road.
foundation\t基础；基金会\tReading is the foundation of learning.
edition\t版本；版次\tThis edition has a new cover.
prison\t监狱\tThe old prison is now a museum.
negative\t消极的；否定的\tDo not keep a negative view.
television\t电视\tWe watched the news on television.
"""


def _parse() -> List[Tuple[str, str, str]]:
    out: List[Tuple[str, str, str]] = []
    for raw in _G5_V121_TSV.strip().splitlines():
        parts = raw.split("\t")
        if len(parts) != 3:
            raise ValueError(f"原创 G5 v121 行格式错误：{raw!r}")
        out.append((parts[0].strip(), parts[1].strip(), parts[2].strip()))
    return out


CORE_G5_V121_ENTRIES: List[Tuple[str, str, str]] = _parse()