"""v1.21 G5 第二批高频原创释义/例句（100 条）。"""

from __future__ import annotations

from typing import List, Tuple

_G5_V121B_TSV = """
advantage\t优势；好处\tOne advantage of the bike is its low cost.
function\t功能；作用\tThe main function of the heart is to keep us alive.
influence\t影响\tMusic can influence our mood.
marketing\t营销\tThe class made a simple marketing plan.
background\t背景\tThe photo has a soft green background.
leadership\t领导力\tThe team showed strong leadership.
possibly\t可能\tThe bus will possibly arrive late.
balance\t平衡\tShe kept her balance on the beam.
concerned\t担心的；相关的\tThe parents were concerned about the weather.
slightly\t稍微\tThe room is slightly warmer now.
surprise\t惊喜；惊讶\tThe party was a big surprise for her.
technical\t技术的\tThe manual uses simple technical words.
violence\t暴力\tThe story speaks against violence.
parliament\t议会\tThe parliament passed a new law.
reference\t参考；提及\tThe book is a useful reference for teachers.
somewhere\t在某处\tI left my hat somewhere in the house.
wine\t葡萄酒\tThe shop sells grape wine.
audience\t观众；听众\tThe audience clapped after the song.
excellent\t极好的\tShe did an excellent job on the project.
mention\t提到\tPlease mention the time in your note.
presence\t出席；存在\tThe presence of the teacher calmed the class.
reaction\t反应\tThe news brought a happy reaction.
shoot\t射击；拍摄\tThe students shoot arrows at the target.
assistant\t助手\tThe lab assistant cleaned the glass.
electric\t电动的\tAn electric bus runs quietly.
emergency\t紧急情况\tCall the front desk in an emergency.
entirely\t完全地\tThe garden is entirely covered in snow.
massive\t巨大的\tA massive tree stood by the gate.
regional\t地区的\tThe regional team won the cup.
session\t会议；一段时间\tThe reading session lasts forty minutes.
anywhere\t任何地方\tYou can sit anywhere in the hall.
capacity\t容量；能力\tThe hall has a capacity of two hundred.
fantastic\t极好的\tWe had a fantastic day at the beach.
terrible\t可怕的；糟糕的\tThe traffic was terrible this morning.
domestic\t国内的；家庭的\tThe airport handles domestic flights.
honestly\t诚实地；老实说\tHonestly, I like the blue one better.
suddenly\t突然\tThe light suddenly went out.
connected\t连接的；有联系的\tThe two rooms are connected by a corridor.
girlfriend\t女朋友\tHis girlfriend likes to paint birds.
surprised\t感到惊讶的\tWe were surprised by the early snow.
transport\t运输\tThe city needs better public transport.
regarding\t关于\tI have a question regarding the homework.
abuse\t滥用；虐待\tThe class learns how to report abuse.
candidate\t候选人\tEach candidate gave a short speech.
discuss\t讨论\tLet's discuss the story in small groups.
emotional\t情感的\tThe song has an emotional ending.
internal\t内部的\tThe internal door leads to the storeroom.
payment\t付款\tPlease make the payment at the desk.
advance\t前进；预先\tThe team moved forward in advance.
apartment\t公寓\tTheir apartment has a bright balcony.
committed\t投入的；承诺的\tThe staff are committed to good service.
confidence\t信心\tPractice builds confidence in speaking.
finance\t财务\tShe studies finance and business.
identity\t身份；特征\tThe old map shows the identity of the town.
numerous\t许多的\tNumerous birds gather near the lake.
argument\t争论；论点\tThey had a small argument about the plan.
corporate\t公司的\tThe hotel offers corporate rates.
extended\t延长的；扩展的\tThe library has extended its hours.
properly\t适当地；正确地\tPlease wash the bowl properly.
temperature\t温度\tThe temperature dropped after sunset.
collected\t收集的；镇定的\tThe collected leaves filled a big bag.
determine\t决定；查明\tThe test will determine your reading level.
obvious\t明显的\tIt is obvious that the door is open.
remaining\t剩余的\tThe remaining seats are near the back.
whenever\t无论何时\tPlease call whenever you need help.
literature\t文学\tShe reads classic literature for fun.
opposite\t相反的；对面的\tThe bank is opposite the park.
ourselves\t我们自己\tWe made the model ourselves.
selection\t选择；精选\tThe shop has a wide selection of pens.
alcohol\t酒精\tThe shop does not sell alcohol to children.
assembly\t集会；组装\tThe whole school met for a short assembly.
capable\t有能力的\tShe is capable of leading the team.
drunk\t醉的\tThe drunk man slept on the bench.
recommend\t推荐\tI recommend this book to young readers.
bomb\t炸弹\tThe old bomb is shown in a museum.
creative\t有创造力的\tThe class made creative posters.
facility\t设施\tThe new sports facility has a large pool.
newspaper\t报纸\tGrandpa reads the newspaper after breakfast.
republic\t共和国\tThe country became a republic long ago.
statistics\t统计数据\tThe statistics show a rise in reading.
territory\t领土；地区\tThe eagle guards its territory.
appointed\t任命的\tShe was appointed as the new leader.
delivery\t递送\tThe delivery arrives before noon.
instance\t实例\tThis is a good instance of teamwork.
typical\t典型的\tIt was a typical spring morning.
wednesday\t星期三\tWe have art class on Wednesday.
dedicated\t专注的；敬业的\tThe teacher is dedicated to her students.
recovery\t恢复\tThe patient made a quick recovery.
represent\t代表\tTwo students represent our class.
sentence\t句子；判决\tWrite a sentence with the new word.
academic\t学术的\tThe school focuses on academic skills.
accurate\t准确的\tThe clock is accurate to the minute.
category\t类别\tWhich category does this book belong to?
chemical\t化学的；化学品\tThe lab stores each chemical safely.
normally\t通常\tI normally walk to school.
permanent\t永久的\tThe museum has a permanent collection.
programme\t节目；计划\tWe watched a nature programme.
basketball\t篮球\tThey play basketball after school.
creation\t创造；作品\tThe painting is her latest creation.
depending\t取决于\tThe time may change depending on the weather.
"""


def _parse() -> List[Tuple[str, str, str]]:
    out: List[Tuple[str, str, str]] = []
    for raw in _G5_V121B_TSV.strip().splitlines():
        parts = raw.split("\t")
        if len(parts) != 3:
            raise ValueError(f"原创 G5 v121b 行格式错误：{raw!r}")
        out.append((parts[0].strip(), parts[1].strip(), parts[2].strip()))
    return out


CORE_G5_V121B_ENTRIES: List[Tuple[str, str, str]] = _parse()