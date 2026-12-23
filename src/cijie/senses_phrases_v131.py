"""v1.31 多义词与短语扩展（10 词 × 2 义项 = 20 条义项；20 条短语；全部原创）。"""

from __future__ import annotations

from typing import Dict, List

SENSE_V131_ENTRIES: List[Dict[str, str]] = [
    {"word": "bark", "sense_id": "bark.1", "pos": "noun", "meaning_zh": "树皮", "example_original": "The bark of the old tree felt rough and warm.", "grade_band": "G3"},
    {"word": "bark", "sense_id": "bark.2", "pos": "verb", "meaning_zh": "（狗）叫", "example_original": "The little dog likes to bark at passing bicycles.", "grade_band": "G3"},
    {"word": "bear", "sense_id": "bear.1", "pos": "noun", "meaning_zh": "熊", "example_original": "A brown bear walked slowly along the riverbank.", "grade_band": "G1"},
    {"word": "bear", "sense_id": "bear.2", "pos": "verb", "meaning_zh": "承受；忍受", "example_original": "I cannot bear the noise from the street at night.", "grade_band": "G2"},
    {"word": "match", "sense_id": "match.1", "pos": "noun", "meaning_zh": "比赛", "example_original": "The match starts at four on the main field.", "grade_band": "G2"},
    {"word": "match", "sense_id": "match.2", "pos": "noun", "meaning_zh": "火柴", "example_original": "He struck one match to light the candle.", "grade_band": "G3"},
    {"word": "spring", "sense_id": "spring.1", "pos": "noun", "meaning_zh": "春天", "example_original": "In spring, the hills are covered with small flowers.", "grade_band": "G2"},
    {"word": "spring", "sense_id": "spring.2", "pos": "noun", "meaning_zh": "泉水", "example_original": "The villagers bring bottles to the spring for drinking water.", "grade_band": "G4"},
    {"word": "fly", "sense_id": "fly.1", "pos": "verb", "meaning_zh": "飞；飞行", "example_original": "We watched the birds fly over the lake at dusk.", "grade_band": "G2"},
    {"word": "fly", "sense_id": "fly.2", "pos": "noun", "meaning_zh": "苍蝇", "example_original": "A fly landed on the edge of my notebook.", "grade_band": "G3"},
    {"word": "coach", "sense_id": "coach.1", "pos": "noun", "meaning_zh": "教练", "example_original": "The coach told the players to drink enough water.", "grade_band": "G3"},
    {"word": "coach", "sense_id": "coach.2", "pos": "noun", "meaning_zh": "长途汽车", "example_original": "They took a coach from the city to the seaside town.", "grade_band": "G4"},
    {"word": "tip", "sense_id": "tip.1", "pos": "noun", "meaning_zh": "提示；建议", "example_original": "Here is a useful tip for remembering new words.", "grade_band": "G3"},
    {"word": "tip", "sense_id": "tip.2", "pos": "noun", "meaning_zh": "小费", "example_original": "We left a small tip for the driver on the table.", "grade_band": "G4"},
    {"word": "fan", "sense_id": "fan.1", "pos": "noun", "meaning_zh": "风扇；扇子", "example_original": "The fan on the desk kept the room cool.", "grade_band": "G2"},
    {"word": "fan", "sense_id": "fan.2", "pos": "noun", "meaning_zh": "粉丝；爱好者", "example_original": "She is a fan of old films about trains.", "grade_band": "G3"},
    {"word": "duck", "sense_id": "duck.1", "pos": "noun", "meaning_zh": "鸭子", "example_original": "A yellow duck followed its mother across the pond.", "grade_band": "G1"},
    {"word": "duck", "sense_id": "duck.2", "pos": "verb", "meaning_zh": "躲避；低头躲开", "example_original": "He had to duck when the ball flew past his head.", "grade_band": "G4"},
    {"word": "bow", "sense_id": "bow.1", "pos": "verb", "meaning_zh": "鞠躬", "example_original": "The performers bow together at the end of the show.", "grade_band": "G3"},
    {"word": "bow", "sense_id": "bow.2", "pos": "noun", "meaning_zh": "蝴蝶结", "example_original": "She tied a blue bow in her hair before the party.", "grade_band": "G3"},
]

PHRASE_V131_ENTRIES: List[Dict[str, str]] = [
    {"phrase": "account for", "meaning_zh": "解释；占（比例）", "example_original": "Can you account for the missing pages in the report?", "grade_band": "G4"},
    {"phrase": "break into", "meaning_zh": "闯入；突然开始（笑等）", "example_original": "The whole class seemed to break into laughter at the same moment.", "grade_band": "G4"},
    {"phrase": "bring about", "meaning_zh": "带来；引起", "example_original": "The new bridge will bring about shorter trips for farmers.", "grade_band": "G4"},
    {"phrase": "by heart", "meaning_zh": "靠记忆；熟记", "example_original": "She learned the poem by heart before the festival.", "grade_band": "G3"},
    {"phrase": "catch up with", "meaning_zh": "赶上；追上", "example_original": "Walk faster so we can catch up with the others.", "grade_band": "G3"},
    {"phrase": "come up with", "meaning_zh": "想出；提出", "example_original": "Our group hopes to come up with a clever name for the garden.", "grade_band": "G4"},
    {"phrase": "cut off", "meaning_zh": "切断；中断", "example_original": "The storm cut off the power for several hours.", "grade_band": "G4"},
    {"phrase": "do without", "meaning_zh": "没有……也能应付", "example_original": "We can do without sugar in this recipe.", "grade_band": "G4"},
    {"phrase": "fall behind", "meaning_zh": "落后；跟不上", "example_original": "He does not want to fall behind in the reading challenge.", "grade_band": "G4"},
    {"phrase": "get over", "meaning_zh": "克服；从（疾病等）恢复", "example_original": "It took her a week to get over the bad cold.", "grade_band": "G4"},
    {"phrase": "go through", "meaning_zh": "经历；仔细检查", "example_original": "We need to go through the list before we print it.", "grade_band": "G4"},
    {"phrase": "make up for", "meaning_zh": "弥补", "example_original": "Extra practice can make up for the missed lessons.", "grade_band": "G4"},
    {"phrase": "pass down", "meaning_zh": "传下来", "example_original": "The family likes to pass down songs from one generation to the next.", "grade_band": "G4"},
    {"phrase": "set aside", "meaning_zh": "留出；搁置", "example_original": "Please set aside ten minutes to check your answers.", "grade_band": "G4"},
    {"phrase": "take over", "meaning_zh": "接管；承担", "example_original": "The vice captain will take over while she is away.", "grade_band": "G4"},
    {"phrase": "look into", "meaning_zh": "调查；研究", "example_original": "The librarian will look into the missing book report.", "grade_band": "G4"},
    {"phrase": "set off", "meaning_zh": "出发；使爆炸", "example_original": "We set off at dawn to reach the top before noon.", "grade_band": "G4"},
    {"phrase": "give in", "meaning_zh": "让步；屈服", "example_original": "He would not give in, even after three failed tries.", "grade_band": "G4"},
    {"phrase": "leave out", "meaning_zh": "遗漏；不包括", "example_original": "Do not leave out the last question on the page.", "grade_band": "G3"},
    {"phrase": "live on", "meaning_zh": "继续存在；以……为食", "example_original": "The old songs still live on in the village.", "grade_band": "G4"},
]