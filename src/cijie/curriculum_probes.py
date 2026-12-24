"""原创 K12 基础词覆盖探针（v1.40）。

用途：作为“课标量级预设是否真正覆盖常见基础词”的内部验收探针，而不是官方词表。
每一条都是本项目按通用英语学习经验独立挑选的高频基础词（公有领域基础词汇），
不来自任何教材附录、课标词表、词典或第三方词库；因此不能用于宣称“官方覆盖率”，
只能作为本库课程适配度的方向性自检。
"""

from __future__ import annotations

PRIMARY_PROBE = """
red blue green yellow black white brown pink orange purple grey gray
zero one two three four five six seven eight nine ten eleven twelve
thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty
thirty forty fifty sixty seventy eighty ninety hundred
first second third fourth fifth sixth seventh eighth ninth tenth
monday tuesday wednesday thursday friday saturday sunday
january february march april may june july august september october november december
spring summer autumn winter
father mother dad mum mom parent brother sister grandma grandpa family friend boy girl
head hand eye ear nose mouth face hair arm leg foot body tooth finger knee neck
apple banana pear grape peach watermelon lemon strawberry tomato potato carrot
rice bread egg milk water juice tea meat fish chicken beef pork
cat dog bird pig duck cow sheep horse monkey panda rabbit tiger lion elephant bear mouse frog bee ant
school teacher student classroom book pen pencil ruler eraser bag desk chair window door
ball kite toy doll bike car bus train plane boat ship
shirt dress skirt coat hat shoe sock trousers glasses
sun moon star sky rain snow wind cloud tree flower grass
happy sad angry tired hungry thirsty big small long short old new hot cold warm cool
run jump swim walk sing dance read write draw play eat drink sleep open close
colour color number
""".split()

JUNIOR_PROBE = """
ability accident activity advantage advice afford agree allow ancient anxious apply
argue arrange arrive attend attitude attract average avoid balance benefit borrow
brave breathe celebrate challenge character choice community compare complete
confident connect consider continue culture curious custom decide develop difference
discover discuss effort encourage energy environment especially event exchange
experience explain express fail famous fear field foreign forget forgive future habit
health hobby honest improve include independent influence interest invent invite
journey knowledge language local manage material memory mention message modern natural
necessary neighbor notice offer opinion opportunity organize patient peace perform
pollution popular prepare prevent project protect provide public realize reason
receive record reduce refuse relationship remember repair repeat report respect
responsible result review safety science search secret serious share simple situation
skill society solve special spread standard strange stress study succeed suggest
support surface surprise technology traditional traffic trouble truth understand
useful value village volunteer waste weather whole worry youth
""".split()

SENIOR_COMMON_PROBE = """
ability achieve active admire advantage affect aim allow amount ancient announce apply
appreciate approach argue arrange aspect attend attitude attract average avoid balance
behave benefit borrow celebrate challenge character choice communicate community compare
complete concentrate concern condition confident connect consider contain continue
contribute control culture cure curious damage deal decide decrease defend delay
deliver demand deny depend describe deserve design destroy determine devote differ
direct disagree disappear disappoint discover discuss disease distance doubt effort
elect encourage enemy energy environment equal escape especially event examine exchange
exist expand expect experience expert explain explore express fail familiar fear figure
focus force forget forgive function gain gather guide habit handle harm health honest
hope ignore imagine improve include increase independent influence inform insist intend
introduce invent invite involve judge knowledge lack leader limit local manage material
measure mention method modern nature neighbor notice offer opinion opportunity organize
patient perform permit persuade pollution popular positive prepare prevent project
protect provide realize reasonable recognize recommend reduce refuse regret relationship
remind remove repair repeat replace require research responsible review reward satisfy
science search secret serious share simple situation skill society solve special spread
standard stress succeed suggest support suppose surface surprise technology traditional
traffic trouble trust truth understand useful value village volunteer waste weather whole
wonder worry youth
""".split()

# 超过高中核心的进阶学术词：用于诚实观察“G6/G7 与 CET 扩展层”的边界，
# 不作为高中核心预设必须 100% 覆盖的目标。
SENIOR_ADVANCED_PROBE = """
abstract academic accumulate acknowledge acquire adapt adequate adjust administration
advocate affect alternative analysis anticipate apparent approach appropriate
approximate assess assist assume attitude authority available aware barrier benefit
bias capacity challenge circumstance civil clarify collapse commit complex
comprehensive compromise concept conclude consequence considerable consistent
constitute constraint contribute controversy conventional convince cooperate core
corporate crucial culture decline definite demonstrate derive despite detect determine
devote dimension diminish distinguish diverse dominate dynamic economy efficient
elaborate eliminate emerge emphasis encounter enhance ensure entire environment
establish estimate evaluate evident evolve exceed exclude expand expose external
factor feature finance flexible focus fundamental generate grant guarantee hence
hypothesis identify illustrate impact implement imply impose incentive indicate
inevitable initial insight instance integrate intend interpret involve isolate issue
justify maintain major manipulate mature maximize mechanism minimize modify monitor
motive negative objective obstacle occupy occur perceive persist perspective phenomenon
policy positive potential precise predict preliminary preserve primary principle
priority proceed process professional prohibit promote proportion prospect pursue
qualitative quote radical random range ratio rational reaction realm reasonable
recession recognition recommend recovery recruit reduce refer reference reform regard
regime region register regulate reject relate relative release relevant reliable
relief religion reluctant rely remark remote remove render repair repeat replace
represent reproduce reputation require research resemble reserve resident resist
resolve resource respond restore restrict retain retire retreat reveal revenue reverse
review revise revolution reward rhythm rigid risk ritual routine rural sample scenario
scheme scholar
""".split()

PROBES = {
    "primary": PRIMARY_PROBE,
    "junior": JUNIOR_PROBE,
    "senior": SENIOR_COMMON_PROBE,
    "senior_advanced": SENIOR_ADVANCED_PROBE,
}

PROBE_NOTE = (
    "原创方向性探针，不是官方词表；只用于检查本库预设是否覆盖常见基础词，"
    "不得对外表述为官方课标覆盖率。"
)