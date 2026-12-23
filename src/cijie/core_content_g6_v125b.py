"""v1.25 G6 原创释义/例句（第 2 批 B，100 条）。"""

from __future__ import annotations

from typing import List, Tuple

_G6_V125B_TSV = """
invisible	看不见的	The gas is invisible but easily detected.
passionate	热情的；充满激情的	She is passionate about protecting wetlands.
surrender	投降；交出	The team refused to surrender the lead.
architect	建筑师	The architect sketched a low, bright house.
contractor	承包商	A local contractor repaired the roof.
exhausted	精疲力竭的	The hikers felt exhausted after the climb.
underneath	在……下面	A cat slept underneath the bench.
variation	变化；差异	There is wide variation in rainfall across the island.
warehouse	仓库	The warehouse stores winter coats.
altogether	总共；完全	The trip cost altogether less than we expected.
continent	大陆；洲	Africa is the second largest continent.
miserable	痛苦的；阴冷的	He felt miserable in the cold rain.
motorcycle	摩托车	He rode a motorcycle along the coast road.
nationwide	全国性的	The campaign has nationwide support.
supporter	支持者	Every supporter received a small flag.
ambulance	救护车	An ambulance arrived within minutes.
cigarette	香烟	He left a cigarette packet on the bench.
detection	检测；察觉	Early detection makes repair easier.
elaborate	详尽的；精心制作的	She gave an elaborate explanation of the process.
expertise	专业知识	The museum values her expertise in old maps.
intensive	密集的；深入的	The course offers intensive language practice.
pronounced	明显的；发音的	The valley has a pronounced echo.
smartphone	智能手机	The app works on any modern smartphone.
spectacular	壮观的	The view from the ridge is spectacular.
tolerance	容忍；耐受度	The test measures tolerance to heat.
mobility	流动性；行动能力	The new bus service improves mobility.
authentic	真实的；原汁原味的	The cafe serves authentic local bread.
ignorance	无知；不了解	The mistake came from ignorance, not bad will.
immigrant	移民	A new immigrant family opened a bakery.
invention	发明	The invention reduced water use by half.
placement	放置；安排	The placement test takes twenty minutes.
strengthen	加强	The bridge was rebuilt to strengthen its supports.
transform	转变；改造	Solar panels transform sunlight into power.
workplace	工作场所	The workplace has a quiet room for calls.
container	容器；集装箱	A glass container keeps the spices dry.
paragraph	段落	The essay has one clear paragraph per idea.
peninsula	半岛	A narrow peninsula stretches into the sea.
remainder	剩余部分	The remainder of the food went to the shelter.
sentiment	情绪；观点	Public sentiment shifted toward cleaner streets.
threshold	门槛；阈值	The alarm sounds above a set threshold.
aesthetic	审美的；美学	The garden has a quiet aesthetic.
algorithm	算法	The algorithm sorts words by difficulty.
dictionary	词典；字典	She checked the new word in a dictionary.
dimension	维度；尺寸	Height is one dimension of the box.
enthusiasm	热情；热忱	The children greeted the project with enthusiasm.
equation	方程；等式	Solve the equation for x.
ideology	意识形态；思想体系	The course compares several political ideology traditions.
inclusion	包容；纳入	The school promotes inclusion in every class.
isolation	隔离；孤立	The island's isolation shaped its culture.
machinery	机械；机器	The factory installed safer machinery.
subscribe	订阅；赞成	You can subscribe to the monthly newsletter.
utterly	完全地	The old sign was utterly unreadable.
orchestra	管弦乐队	The school orchestra played at the hall.
precision	精确；精密	The watch is built with great precision.
reasoning	推理；论证	Her reasoning was clear and careful.
voluntary	自愿的	The program is entirely voluntary.
disclosure	披露；公开	The report calls for full disclosure of costs.
disposal	处理；处置	The city improved waste disposal.
magnitude	规模；量级	The magnitude of the flood surprised residents.
publicity	宣传；曝光	The concert received little publicity.
telegraph	电报	The telegraph changed how news traveled.
affiliate	附属机构；使隶属	The clinic is an affiliate of the hospital.
cathedral	大教堂	The cathedral has a tall stone tower.
facilitate	促进；便利	The new path will facilitate access to the river.
negotiate	谈判；协商	The two sides will negotiate a new contract.
resistant	抵抗的；耐用的	This fabric is resistant to water.
successor	继任者	The new manager is the successor to Mr. Lee.
uncertain	不确定的	The date is still uncertain.
acoustic	声学的；原声的	The hall has excellent acoustic quality.
colleague	同事	My colleague shared a useful map.
construct	建造；构建	Workers will construct a footbridge.
defendant	被告	The defendant denied the charge.
geography	地理；地形	The geography of the valley shapes its weather.
irrelevant	无关的	The extra detail is irrelevant to the question.
manufacture	制造	The company will manufacture parts locally.
convincing	有说服力的	She gave a convincing explanation.
curiosity	好奇心	Curiosity led him to open the old atlas.
fortunate	幸运的	We were fortunate to find a dry shelter.
incentive	激励；动机	The rebate is an incentive to save power.
inclusive	包容的；包括的	The fee is inclusive of lunch.
memorable	难忘的	The trip included a memorable sunset.
randomly	随机地	Samples were randomly selected.
suspicion	怀疑	A small error raised suspicion.
therapist	治疗师	The therapist taught him simple breathing exercises.
wholesale	批发；大规模的	The shop sells wholesale to local cafes.
artillery	火炮；炮兵	The museum displays artillery from the last century.
clearance	清除；余量	Workers need clearance around the machine.
countless	无数的	Countless stars appeared above the desert.
detention	拘留；课后留校	The student received detention for being late.
forbidden	禁止的	Photography is forbidden inside the gallery.
integral	不可或缺的	Practice is integral to learning a language.
touchdown	着陆；达阵	The plane made a smooth touchdown.
underwear	内衣	She packed warm underwear for the mountain trip.
ambitious	雄心勃勃的	The town has an ambitious plan for its river.
appealing	吸引人的	The small cafe looks appealing.
collision	碰撞；冲突	The cyclist avoided a collision with the cart.
messenger	信使；送信者	A messenger delivered the letter on foot.
quarterback	四分卫	The quarterback threw a short pass.
salvation	拯救；救助	Clean water is the village's salvation.
synthetic	合成的；人造的	The jacket is made of synthetic fiber.
"""


def _parse() -> List[Tuple[str, str, str]]:
    rows: List[Tuple[str, str, str]] = []
    for line in _G6_V125B_TSV.strip().splitlines():
        if not line.strip():
            continue
        w, zh, ex = line.split("\t")
        rows.append((w.strip(), zh.strip(), ex.strip()))
    return rows


CORE_G6_V125B_ENTRIES: List[Tuple[str, str, str]] = _parse()
