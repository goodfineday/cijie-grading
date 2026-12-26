"""v1.69 核心例句与译文定点修复（AI 模拟教师复审 + 模板多样性优化）。

- 修复 batik 例句英文主语为 She、中文却写成“他”的代词错误；
- 对核心层开头三词组重复度最高的 “The museum displays …” 句式做 10 条改写，
  在不改变词义与学段难度的前提下降低模板化开头比例；
- 所有改写均为本项目独立原创，仍标注 synthetic=true / human_review=false。
"""

from __future__ import annotations

CORE_CONTENT_OVERRIDES_V169 = [
    {
        "word": "batik",
        "example_original": "She wore a bright batik shirt to the school fair.",
        "example_zh": "她穿着一件鲜亮的蜡染衬衫去参加学校集市。",
    },
    {
        "word": "firearm",
        "example_original": "A rusty firearm lay inside the museum case.",
        "example_zh": "博物馆的展柜里放着一把生锈的旧枪械。",
    },
    {
        "word": "grenade",
        "example_original": "Visitors studied a deactivated grenade behind the glass.",
        "example_zh": "参观者隔着玻璃端详一枚已拆解引信的手榴弹。",
    },
    {
        "word": "ivory",
        "example_original": "Carved ivory was traded along this coast long ago.",
        "example_zh": "很久以前，这片海岸就有人交易象牙雕刻品。",
    },
    {
        "word": "torpedo",
        "example_original": "A scaled torpedo model hung above the naval exhibit.",
        "example_zh": "一艘按比例制作的鱼雷模型悬挂在海军展品上方。",
    },
    {
        "word": "chariot",
        "example_original": "Workers rebuilt the ancient chariot from bronze fragments.",
        "example_zh": "工作人员用青铜残片复原了那辆古代战车。",
    },
    {
        "word": "corset",
        "example_original": "A silk corset from the 1950s rested on the table.",
        "example_zh": "一件二十世纪五十年代的丝绸束身衣摆在桌上。",
    },
    {
        "word": "artillery",
        "example_original": "Old artillery once guarded the harbor entrance.",
        "example_zh": "旧式火炮曾守卫着港口入口。",
    },
    {
        "word": "frigate",
        "example_original": "The frigate model shows how sailors rigged the sails.",
        "example_zh": "这艘护卫舰模型展示了水手们如何装配船帆。",
    },
    {
        "word": "porcelain",
        "example_original": "A delicate porcelain bowl survived the shipwreck.",
        "example_zh": "一只精致的瓷碗从沉船中保存了下来。",
    },
    {
        "word": "coronation",
        "example_original": "The crown was made for a royal coronation.",
        "example_zh": "这顶王冠是为王室加冕礼而制作的。",
    },
]