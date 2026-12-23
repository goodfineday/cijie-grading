"""v1.25 G7 原创释义/例句（第 3 批 B，100 条）。"""

from __future__ import annotations

from typing import List, Tuple

_G7_V125B_TSV = """
designation	指定；名称	The site received a new designation as a reserve.
extinction	灭绝；消亡	The museum explains the causes of extinction.
mentality	心态；思维方式	A short-term mentality hurts long planning.
photographic	摄影的；逼真的	The archive keeps a photographic record of the town.
predictable	可预测的	The bus schedule is fairly predictable.
restriction	限制	A parking restriction applies on market day.
conception	概念；构想	The design changed from its first conception.
eligibility	资格	The notice explains eligibility for the grant.
endorsement	认可；背书	The plan won the endorsement of local doctors.
inspirational	鼓舞人心的	Her story is inspirational to young athletes.
noticeable	明显的	The paint has a noticeable green tint.
specification	规格；说明	The builder followed every specification.
thickness	厚度	The ice reached a thickness of ten centimeters.
unreasonable	不合理的	The delay was unreasonable.
valuation	估值；评价	The bank ordered a valuation of the land.
allocation	分配；拨款	The council approved an allocation for road repairs.
amusement	娱乐；消遣	The little train is a simple amusement for children.
anticipation	预期；期待	The audience waited in anticipation.
appropriately	恰当地	Please dress appropriately for the weather.
authorization	授权；批准	The work needs written authorization.
disappearance	消失	The disappearance of the wetland worried farmers.
emergence	出现；兴起	The emergence of cheap sensors changed the study.
endurance	耐力；持久	The race tests endurance rather than speed.
evacuation	疏散；撤离	The drill practiced a safe evacuation.
exceptionally	异常地；特别地	The summer was exceptionally dry.
expenditure	支出；开支	The report lists each expenditure.
frightened	害怕的	The loud bang left the puppy frightened.
ironically	讽刺地	Ironically, the rain stopped after we left.
overweight	超重的	The airline charges extra for overweight bags.
understandable	可以理解的	His caution is understandable.
acceleration	加速；加速度	The car showed strong acceleration uphill.
analytical	分析的	The job calls for analytical thinking.
anticipate	预期；预见	We anticipate a busy summer.
bacterial	细菌的	The test looks for bacterial growth.
contention	争论；观点	The main contention concerns funding.
ethnicity	族裔；民族	The survey records age and ethnicity.
quantitative	定量的	The study uses quantitative data.
unsuccessful	不成功的	The first attempt was unsuccessful.
arbitration	仲裁	The dispute went to arbitration.
bilateral	双边的	A bilateral agreement covers river water.
cholesterol	胆固醇	The clinic checks cholesterol levels.
confrontation	对抗；冲突	The meeting ended without confrontation.
dismissal	解雇；驳回	The court ordered the dismissal of the case.
downstairs	楼下	The kitchen is downstairs.
hydraulic	液压的；水力的	The bridge uses a hydraulic lift.
incapable	无能力的	The old pump was incapable of lifting that much water.
intentional	故意的；有意的	The change was intentional and clearly marked.
nationality	国籍	The form asks for nationality.
occupational	职业的	The clinic offers occupational therapy.
philosopher	哲学家	The philosopher wrote about memory and time.
plantation	种植园；林场	Rubber trees cover the old plantation.
realization	认识；实现	The realization came slowly.
reconciliation	和解；核对	The accounts need reconciliation.
sponsorship	赞助	The league found a new sponsorship deal.
temptation	诱惑	He resisted the temptation to skip the check.
undertaking	任务；承诺	Repairing the roof is a major undertaking.
unfinished	未完成的	The manuscript remained unfinished.
consolidation	合并；巩固	The merger led to consolidation of offices.
continuation	延续；继续	The rain was a continuation of yesterday's storm.
directive	指令；指示	A new directive limits water use.
disadvantage	缺点；不利	The main disadvantage is the long drive.
disruption	干扰；中断	The repair caused little disruption.
energetic	精力充沛的	The puppy is energetic and curious.
greatness	伟大；卓越	The book explores the greatness of small acts.
hazardous	危险的	Hazardous waste must be stored safely.
illustrate	说明；图解	The diagram will illustrate the water cycle.
indirectly	间接地	The change indirectly helped nearby shops.
induction	归纳；引导	The course begins with induction into lab safety.
instability	不稳定	The slope shows signs of instability.
limitation	限制；局限	Every method has a limitation.
linguistic	语言的；语言学的	The study examines linguistic change.
magistrate	地方法官	The magistrate reviewed the minor case.
municipality	市政当局；市	The municipality manages the water supply.
preferably	最好；更可取地	Please reply by Friday, preferably by email.
rebuilding	重建	Rebuilding the wall took three weeks.
relaxation	放松；宽松	The park is a place of relaxation.
respectable	体面的；可观的	The team achieved a respectable result.
respectful	尊重的	The students were respectful during the visit.
routinely	例行地；常规地	The filters are routinely checked.
spontaneous	自发的	The crowd broke into spontaneous applause.
unexpectedly	出乎意料地	The path unexpectedly opened onto a lake.
apprentice	学徒	He works as an apprentice electrician.
comprehend	理解	The diagram helps students comprehend the process.
contamination	污染	A leak caused contamination of the soil.
counterpart	对应物；同事	The minister met her counterpart from the north.
dissertation	学位论文	She wrote her dissertation on urban trees.
domination	支配；主导	The team's domination lasted only one season.
functionality	功能性	The update improved the app's functionality.
indictment	起诉书；控诉	The report reads as an indictment of neglect.
meaningless	无意义的	Without context, the number is meaningless.
misunderstanding	误解	A simple misunderstanding caused the delay.
psychiatrist	精神科医生	A psychiatrist assessed his sleep problem.
responsive	反应迅速的；响应的	The site is not responsive on small screens.
verification	核实；验证	The bank requires verification of identity.
vulnerability	脆弱性；漏洞	The audit found a vulnerability in the login.
accomplishment	成就	Finishing the bridge was a real accomplishment.
allegiance	忠诚；效忠	The oath expresses allegiance to the town.
constituency	选区；支持群体	The library serves a wide constituency.
inconvenience	不便	We apologize for any inconvenience.
irrigation	灌溉	Drip irrigation saves water.
"""


def _parse() -> List[Tuple[str, str, str]]:
    rows: List[Tuple[str, str, str]] = []
    for line in _G7_V125B_TSV.strip().splitlines():
        if not line.strip():
            continue
        w, zh, ex = line.split("\t")
        rows.append((w.strip(), zh.strip(), ex.strip()))
    return rows


CORE_G7_V125B_ENTRIES: List[Tuple[str, str, str]] = _parse()
