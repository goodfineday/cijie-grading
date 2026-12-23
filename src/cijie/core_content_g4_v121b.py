"""v1.21 G4 第二批高频原创释义/例句（100 条）。"""

from __future__ import annotations

from typing import List, Tuple

_G4_V121B_TSV = """
rage\t愤怒\tThe lost key filled him with rage.
sergeant\t中士\tThe sergeant guided the young team.
throne\t王座\tThe old king sat on the throne.
array\t一排；一系列\tAn array of stars shone above us.
hunger\t饥饿\tA good breakfast keeps hunger away.
import\t进口；输入\tThe shop will import tea from abroad.
laughter\t笑声\tLaughter filled the classroom.
provider\t提供者\tThe farm is a provider of fresh milk.
advise\t建议\tThe teacher will advise us on the project.
dairy\t乳制品；乳品店\tThe dairy sells fresh milk and cheese.
intend\t打算\tWe intend to visit the museum today.
lawsuit\t诉讼\tThe company faced a lawsuit over the contract.
receiver\t接收者；听筒\tShe placed the receiver back on the phone.
riot\t骚乱\tThe story describes a small riot in the market.
servant\t仆人\tThe old servant opened the heavy door.
tender\t温柔的；嫩的\tThe poem has a tender and gentle tone.
vacuum\t真空；吸尘器\tThe vacuum cleaner is in the cupboard.
butler\t管家\tThe butler brought the guests some tea.
cartoon\t动画片；漫画\tWe watched a cartoon about a clever fox.
console\t安慰；控制台\tShe tried to console the crying child.
diameter\t直径\tThe tree had a trunk of great diameter.
dynamics\t动力学；动态\tThe class studied the dynamics of moving water.
fairy\t仙女；童话的\tThe fairy left a small gift by the bed.
layout\t布局\tThe layout of the garden is simple and neat.
merchant\t商人\tThe merchant traded salt along the river.
pale\t苍白的；浅色的\tThe pale moon rose above the hill.
poison\t毒药\tThe bottle had a clear poison warning.
subtle\t微妙的\tThere is a subtle change in the color.
trainer\t教练\tThe trainer showed us how to warm up.
adjust\t调整\tPlease adjust the seat before you start.
assess\t评估\tThe teacher will assess our reading progress.
basket\t篮子\tShe carried the fruit in a small basket.
blanket\t毯子\tA soft blanket kept the baby warm.
bucket\t桶\tHe filled the bucket with clean water.
horizon\t地平线\tThe sun sank slowly toward the horizon.
matrix\t矩阵\tThe table is arranged as a simple matrix.
momentum\t动力；势头\tThe cart gained momentum down the hill.
ninth\t第九\tShe finished ninth in the school race.
outlook\t前景；观点\tThe weather outlook is bright for tomorrow.
quantum\t量子\tThe class learned a simple idea about quantum.
reed\t芦苇\tA tall reed grew beside the pond.
assure\t使确信；保证\tI assure you that the door is locked.
ballot\t选票；投票\tEach student put a ballot in the box.
deficit\t赤字；不足\tThe club has a small deficit this year.
elder\t年长的；长辈\tThe elder sister read to the younger one.
guinea\t几内亚\tGuinea is a country in West Africa.
password\t密码\tDo not share your password with anyone.
sierra\t山脉\tThe sierra is covered with pine trees.
streak\t条纹；一阵\tA white streak appeared in the sky.
comeback\t回归；逆转\tThe team made a strong comeback.
detect\t察觉；发现\tThe sensor can detect smoke in the hall.
diesel\t柴油\tThe truck runs on diesel.
median\t中位数\tThe median of the set is easy to find.
passport\t护照\tPlease show your passport at the gate.
retire\t退休\tShe plans to retire next year.
rhythm\t节奏\tThe drum set a steady rhythm.
stance\t立场；站姿\tThe dancer held a balanced stance.
tablet\t平板电脑；药片\tHe reads on a tablet every evening.
thesis\t论文；论点\tHer thesis is about clean energy.
warfare\t战争；作战\tThe book explains old warfare.
blonde\t金发的\tThe blonde girl waved from the bus.
collar\t衣领\tHe turned up his collar in the wind.
donate\t捐赠\tWe donate old books to the school.
finale\t终曲；结局\tThe concert ended with a lively finale.
lineup\t阵容；排列\tThe lineup for the show is on the poster.
meantime\t其间\tIn the meantime, finish your drawing.
pipeline\t管道\tA long pipeline carries water to the town.
shanghai\t上海\tShanghai is a big city with a busy port.
sunset\t日落\tThe sunset turned the river orange.
analyst\t分析师\tThe analyst studied the sales report.
chapel\t小教堂\tA small chapel stands by the lake.
eager\t渴望的\tThe children were eager to open the box.
elect\t选举\tThe class will elect a new monitor.
harvest\t收获\tThe harvest was good this autumn.
headline\t标题\tThe headline of the story caught my eye.
ladder\t梯子\tHe climbed the ladder to reach the shelf.
mineral\t矿物\tSalt is a common mineral.
modest\t谦虚的；适度的\tShe is modest about her achievement.
reject\t拒绝\tThe editor may reject the short story.
semester\t学期\tThe new semester begins in September.
vampire\t吸血鬼\tThe story is a funny tale about a vampire.
verdict\t裁决\tThe jury reached a verdict after lunch.
bounce\t弹跳\tThe ball can bounce over the fence.
cannon\t大炮\tThe museum shows an old cannon.
fridge\t冰箱\tPut the milk in the fridge.
fusion\t融合\tThe music is a fusion of jazz and folk.
helmet\t头盔\tWear a helmet when you ride a bike.
keeper\t看守人；管理员\tThe zoo keeper fed the seals.
platinum\t铂金\tThe ring is made of platinum.
premises\t场所；房屋\tThe shop moved to larger premises.
ruins\t废墟\tWe visited the ruins of an old castle.
workout\t锻炼\tA short workout helps me wake up.
aluminum\t铝\tThe can is made of aluminum.
goddess\t女神\tThe story tells of a kind goddess.
insert\t插入\tInsert the key into the lock.
loser\t失败者\tThe game teaches us to respect the loser.
salmon\t鲑鱼\tWe had grilled salmon for dinner.
seller\t卖家\tThe seller sent the book by post.
timber\t木材\tThe old house is built of oak timber.
upside\t好处；上面\tThe upside of the plan is its low cost.
"""


def _parse() -> List[Tuple[str, str, str]]:
    out: List[Tuple[str, str, str]] = []
    for raw in _G4_V121B_TSV.strip().splitlines():
        parts = raw.split("\t")
        if len(parts) != 3:
            raise ValueError(f"原创 G4 v121b 行格式错误：{raw!r}")
        out.append((parts[0].strip(), parts[1].strip(), parts[2].strip()))
    return out


CORE_G4_V121B_ENTRIES: List[Tuple[str, str, str]] = _parse()