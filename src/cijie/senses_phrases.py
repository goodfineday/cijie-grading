"""原创多义词与短语种子库（v1.15）。

每条义项与短语示例均由本项目独立撰写，不复制任何词典、教材或第三方例句。
"""

from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional

from .phrases_v120 import PHRASE_V120_ENTRIES
from .phrases_v121 import PHRASE_V121_ENTRIES
from .senses_v120 import SENSE_V120_ENTRIES
from .senses_v121 import SENSE_V121_ENTRIES
from .senses_phrases_v131 import SENSE_V131_ENTRIES, PHRASE_V131_ENTRIES
from .senses_phrases_v132 import SENSE_V132_ENTRIES, PHRASE_V132_ENTRIES
from .senses_phrases_v135 import SENSE_V135_ENTRIES, PHRASE_V135_ENTRIES
from .senses_phrases_v143 import PHRASE_V143_ENTRIES
from .senses_phrases_v144 import PHRASE_V144_ENTRIES
from .senses_phrases_v145 import PHRASE_V145_ENTRIES
from .senses_phrases_v146 import PHRASE_V146_ENTRIES
from .senses_v143 import ENTRIES as SENSE_V143_ENTRIES
from .senses_v147 import SENSE_V147_ENTRIES
from .phrases_v147 import PHRASE_V147_ENTRIES
from .senses_v152 import SENSE_V152_ENTRIES
from .phrases_v152 import PHRASE_V152_ENTRIES
from .senses_v153 import SENSE_V153_ENTRIES
from .phrases_v153 import PHRASE_V153_ENTRIES
from .senses_v154 import SENSE_V154_ENTRIES
from .phrases_v154 import PHRASE_V154_ENTRIES
from .senses_phrases_v165 import PHRASE_V165_ENTRIES, SENSE_V165_ENTRIES

SENSE_ENTRIES: List[Dict[str, str]] = [
    {"word": "bank", "sense_id": "bank.1", "pos": "noun", "meaning_zh": "银行", "example_original": "The bank opens at nine in the morning.", "grade_band": "G1"},
    {"word": "bank", "sense_id": "bank.2", "pos": "noun", "meaning_zh": "河岸", "example_original": "We sat on the bank and watched the boats.", "grade_band": "G2"},
    {"word": "light", "sense_id": "light.1", "pos": "noun", "meaning_zh": "光；光线", "example_original": "Morning light filled the room.", "grade_band": "G1"},
    {"word": "light", "sense_id": "light.2", "pos": "adj", "meaning_zh": "轻的；不重的", "example_original": "This box is light enough to carry alone.", "grade_band": "G1"},
    {"word": "book", "sense_id": "book.1", "pos": "noun", "meaning_zh": "书；书本", "example_original": "I borrowed a book about birds.", "grade_band": "G1"},
    {"word": "book", "sense_id": "book.2", "pos": "verb", "meaning_zh": "预订", "example_original": "Please book a table for six tonight.", "grade_band": "G3"},
    {"word": "right", "sense_id": "right.1", "pos": "adj", "meaning_zh": "正确的", "example_original": "Your first answer is right.", "grade_band": "G1"},
    {"word": "right", "sense_id": "right.2", "pos": "noun", "meaning_zh": "右边", "example_original": "Turn right at the small bridge.", "grade_band": "G1"},
    {"word": "left", "sense_id": "left.1", "pos": "noun", "meaning_zh": "左边", "example_original": "The library is on the left.", "grade_band": "G1"},
    {"word": "left", "sense_id": "left.2", "pos": "verb", "meaning_zh": "离开（leave 的过去式）", "example_original": "She left her umbrella on the bus.", "grade_band": "G2"},
    {"word": "watch", "sense_id": "watch.1", "pos": "verb", "meaning_zh": "观看；注视", "example_original": "We watch the birds from the window.", "grade_band": "G1"},
    {"word": "watch", "sense_id": "watch.2", "pos": "noun", "meaning_zh": "手表", "example_original": "My watch is five minutes fast.", "grade_band": "G2"},
    {"word": "play", "sense_id": "play.1", "pos": "verb", "meaning_zh": "玩；参加比赛", "example_original": "The children play tag in the yard at noon.", "grade_band": "G1"},
    {"word": "play", "sense_id": "play.2", "pos": "noun", "meaning_zh": "戏剧；剧本", "example_original": "Our class prepared a short play.", "grade_band": "G3"},
    {"word": "set", "sense_id": "set.1", "pos": "verb", "meaning_zh": "放置；设定", "example_original": "Please set the cups on the table.", "grade_band": "G2"},
    {"word": "set", "sense_id": "set.2", "pos": "noun", "meaning_zh": "一套；一组", "example_original": "He bought a set of coloured pencils.", "grade_band": "G3"},
    {"word": "kind", "sense_id": "kind.1", "pos": "adj", "meaning_zh": "友善的；体贴的", "example_original": "It was kind of her to wait for us.", "grade_band": "G1"},
    {"word": "kind", "sense_id": "kind.2", "pos": "noun", "meaning_zh": "种类", "example_original": "What kind of music do you like?", "grade_band": "G2"},
    {"word": "fine", "sense_id": "fine.1", "pos": "adj", "meaning_zh": "很好的；健康的", "example_original": "I feel fine after a good sleep.", "grade_band": "G2"},
    {"word": "fine", "sense_id": "fine.2", "pos": "noun", "meaning_zh": "罚款", "example_original": "There is a fine for parking here.", "grade_band": "G4"},
    {"word": "mean", "sense_id": "mean.1", "pos": "verb", "meaning_zh": "意思是；意味着", "example_original": "What does this word mean in Chinese?", "grade_band": "G2"},
    {"word": "mean", "sense_id": "mean.2", "pos": "adj", "meaning_zh": "刻薄的；不友善的", "example_original": "It is mean to laugh at someone's mistake.", "grade_band": "G3"},
    {"word": "park", "sense_id": "park.1", "pos": "noun", "meaning_zh": "公园", "example_original": "We had a picnic in the park.", "grade_band": "G1"},
    {"word": "park", "sense_id": "park.2", "pos": "verb", "meaning_zh": "停放（车辆）", "example_original": "You can park your bike behind the shop.", "grade_band": "G2"},
    {"word": "train", "sense_id": "train.1", "pos": "noun", "meaning_zh": "火车", "example_original": "The train leaves at seven thirty.", "grade_band": "G1"},
    {"word": "train", "sense_id": "train.2", "pos": "verb", "meaning_zh": "训练；培养", "example_original": "She trains her dog to sit quietly.", "grade_band": "G3"},
    {"word": "change", "sense_id": "change.1", "pos": "verb", "meaning_zh": "改变；更换", "example_original": "The wind changed direction in the afternoon.", "grade_band": "G1"},
    {"word": "change", "sense_id": "change.2", "pos": "noun", "meaning_zh": "零钱；变化", "example_original": "Keep the change, please.", "grade_band": "G2"},
    {"word": "order", "sense_id": "order.1", "pos": "noun", "meaning_zh": "顺序；命令", "example_original": "Put the pictures in the right order.", "grade_band": "G2"},
    {"word": "order", "sense_id": "order.2", "pos": "verb", "meaning_zh": "点（餐）；订购", "example_original": "We ordered two bowls of noodles.", "grade_band": "G2"},
    {"word": "class", "sense_id": "class.1", "pos": "noun", "meaning_zh": "班级；课", "example_original": "Our class has twenty-eight students.", "grade_band": "G1"},
    {"word": "class", "sense_id": "class.2", "pos": "noun", "meaning_zh": "类别；等级", "example_original": "This ticket is for first-class travel.", "grade_band": "G4"},
]

PHRASE_ENTRIES: List[Dict[str, str]] = [
    {"phrase": "get up", "meaning_zh": "起床", "example_original": "I get up at six on school days.", "grade_band": "G1"},
    {"phrase": "go to bed", "meaning_zh": "上床睡觉", "example_original": "The children go to bed before nine.", "grade_band": "G1"},
    {"phrase": "look after", "meaning_zh": "照看；照顾", "example_original": "Could you look after my cat this weekend?", "grade_band": "G2"},
    {"phrase": "take care of", "meaning_zh": "照顾；处理", "example_original": "She takes care of the plants by the window.", "grade_band": "G2"},
    {"phrase": "pick up", "meaning_zh": "捡起；接（人）", "example_original": "I will pick you up at the station.", "grade_band": "G2"},
    {"phrase": "put on", "meaning_zh": "穿上；戴上", "example_original": "Put on your boots before walking in the snow.", "grade_band": "G1"},
    {"phrase": "turn off", "meaning_zh": "关掉（电器、灯）", "example_original": "Remember to turn off the fans after class.", "grade_band": "G2"},
    {"phrase": "turn on", "meaning_zh": "打开（电器、灯）", "example_original": "Turn on the radio if you like.", "grade_band": "G1"},
    {"phrase": "look for", "meaning_zh": "寻找", "example_original": "We are looking for a quiet place to read.", "grade_band": "G2"},
    {"phrase": "find out", "meaning_zh": "查明；发现", "example_original": "Let's find out when the museum closes.", "grade_band": "G3"},
    {"phrase": "come back", "meaning_zh": "回来", "example_original": "He will come back before dinner.", "grade_band": "G1"},
    {"phrase": "get on", "meaning_zh": "上车；相处", "example_original": "We got on the bus near the park.", "grade_band": "G2"},
    {"phrase": "get off", "meaning_zh": "下车", "example_original": "Get off at the second stop.", "grade_band": "G2"},
    {"phrase": "wake up", "meaning_zh": "醒来；叫醒", "example_original": "The bird's song woke me up early.", "grade_band": "G1"},
    {"phrase": "hurry up", "meaning_zh": "赶快；快点", "example_original": "Hurry up, or we will miss the bus.", "grade_band": "G1"},
    {"phrase": "give up", "meaning_zh": "放弃", "example_original": "Don't give up after one wrong answer.", "grade_band": "G2"},
    {"phrase": "look out", "meaning_zh": "小心；留神", "example_original": "Look out! The floor is wet.", "grade_band": "G2"},
    {"phrase": "come in", "meaning_zh": "进来", "example_original": "Come in and close the door, please.", "grade_band": "G1"},
    {"phrase": "sit down", "meaning_zh": "坐下", "example_original": "Sit down and tell me what happened.", "grade_band": "G1"},
    {"phrase": "stand up", "meaning_zh": "站起来", "example_original": "Please stand up when your name is called.", "grade_band": "G1"},
    {"phrase": "write down", "meaning_zh": "写下；记下", "example_original": "Write down the new words in your notebook.", "grade_band": "G2"},
    {"phrase": "talk about", "meaning_zh": "谈论", "example_original": "They talked about their favourite books.", "grade_band": "G2"},
    {"phrase": "think about", "meaning_zh": "考虑；思考", "example_original": "Think about it before you answer.", "grade_band": "G2"},
    {"phrase": "look at", "meaning_zh": "看；注视", "example_original": "Look at the clouds over the mountain.", "grade_band": "G1"},
    {"phrase": "listen to", "meaning_zh": "听", "example_original": "I listen to the news while making breakfast.", "grade_band": "G1"},
    {"phrase": "wait for", "meaning_zh": "等待", "example_original": "They wait for the rain to stop.", "grade_band": "G1"},
    {"phrase": "ask for", "meaning_zh": "请求；要求", "example_original": "She asked for a glass of water.", "grade_band": "G2"},
    {"phrase": "look forward to", "meaning_zh": "期待", "example_original": "We look forward to seeing you again.", "grade_band": "G3"},
    {"phrase": "at last", "meaning_zh": "终于；最后", "example_original": "At last, the bus came around the corner.", "grade_band": "G2"},
    {"phrase": "in front of", "meaning_zh": "在……前面", "example_original": "A tall tree stands in front of the house.", "grade_band": "G1"},
]

SENSE_ENTRIES = SENSE_ENTRIES + SENSE_V120_ENTRIES + SENSE_V121_ENTRIES + SENSE_V131_ENTRIES + SENSE_V132_ENTRIES + SENSE_V135_ENTRIES + SENSE_V143_ENTRIES
PHRASE_ENTRIES = PHRASE_ENTRIES + PHRASE_V120_ENTRIES + PHRASE_V121_ENTRIES + PHRASE_V131_ENTRIES + PHRASE_V132_ENTRIES + PHRASE_V135_ENTRIES + PHRASE_V143_ENTRIES + PHRASE_V144_ENTRIES + PHRASE_V145_ENTRIES + PHRASE_V146_ENTRIES

# v1.47：按 sense_id 与“词+词性+释义”双重去重后并入，避免不同批次重复解释同一义项。
_sense_ids = {e["sense_id"] for e in SENSE_ENTRIES}
_sense_keys = {(e["word"].lower(), e["pos"], e["meaning_zh"]) for e in SENSE_ENTRIES}
for _e in SENSE_V147_ENTRIES:
    _key = (_e["word"].lower(), _e["pos"], _e["meaning_zh"])
    if _e["sense_id"] in _sense_ids or _key in _sense_keys:
        continue
    SENSE_ENTRIES.append(_e)
    _sense_ids.add(_e["sense_id"])
    _sense_keys.add(_key)

# v1.47：按短语文本小写去重后并入。
_phrase_keys = {e["phrase"].strip().lower() for e in PHRASE_ENTRIES}
for _e in PHRASE_V147_ENTRIES:
    _pk = _e["phrase"].strip().lower()
    if _pk in _phrase_keys:
        continue
    PHRASE_ENTRIES.append(_e)
    _phrase_keys.add(_pk)

# v1.52：新增 100 条高频多义词义项与 215 条日常/学术搭配，沿用同一去重规则。
for _e in SENSE_V152_ENTRIES:
    _key = (_e["word"].lower(), _e["pos"], _e["meaning_zh"])
    if _e["sense_id"] in _sense_ids or _key in _sense_keys:
        continue
    SENSE_ENTRIES.append(_e)
    _sense_ids.add(_e["sense_id"])
    _sense_keys.add(_key)

for _e in PHRASE_V152_ENTRIES:
    _pk = _e["phrase"].strip().lower()
    if _pk in _phrase_keys:
        continue
    PHRASE_ENTRIES.append(_e)
    _phrase_keys.add(_pk)

# v1.53：新增 80 条高频多义词义项与 106 条缺失固定搭配/学术短语，沿用去重规则。
for _e in SENSE_V153_ENTRIES:
    _key = (_e["word"].lower(), _e["pos"], _e["meaning_zh"])
    if _e["sense_id"] in _sense_ids or _key in _sense_keys:
        continue
    SENSE_ENTRIES.append(_e)
    _sense_ids.add(_e["sense_id"])
    _sense_keys.add(_key)

for _e in PHRASE_V153_ENTRIES:
    _pk = _e["phrase"].strip().lower()
    if _pk in _phrase_keys:
        continue
    PHRASE_ENTRIES.append(_e)
    _phrase_keys.add(_pk)

# v1.54：新增 80 条高频多义词义项与 100 条学术/固定短语，沿用去重规则。
for _e in SENSE_V154_ENTRIES:
    _key = (_e["word"].lower(), _e["pos"], _e["meaning_zh"])
    if _e["sense_id"] in _sense_ids or _key in _sense_keys:
        continue
    SENSE_ENTRIES.append(_e)
    _sense_ids.add(_e["sense_id"])
    _sense_keys.add(_key)

for _e in PHRASE_V154_ENTRIES:
    _pk = _e["phrase"].strip().lower()
    if _pk in _phrase_keys:
        continue
    PHRASE_ENTRIES.append(_e)
    _phrase_keys.add(_pk)

# v1.65：新增 41 条高学段学术多义义项与 60 条学术搭配/逻辑短语，沿用同一去重规则。
for _e in SENSE_V165_ENTRIES:
    _key = (_e["word"].lower(), _e["pos"], _e["meaning_zh"])
    if _e["sense_id"] in _sense_ids or _key in _sense_keys:
        continue
    SENSE_ENTRIES.append(_e)
    _sense_ids.add(_e["sense_id"])
    _sense_keys.add(_key)

for _e in PHRASE_V165_ENTRIES:
    _pk = _e["phrase"].strip().lower()
    if _pk in _phrase_keys:
        continue
    PHRASE_ENTRIES.append(_e)
    _phrase_keys.add(_pk)

# v1.66：新增 40 条高学段学术多义义项与 40 条学术搭配/逻辑短语，沿用同一去重规则。
from .senses_phrases_v166 import PHRASE_V166_ENTRIES, SENSE_V166_ENTRIES

for _e in SENSE_V166_ENTRIES:
    _key = (_e["word"].lower(), _e["pos"], _e["meaning_zh"])
    if _e["sense_id"] in _sense_ids or _key in _sense_keys:
        continue
    SENSE_ENTRIES.append(_e)
    _sense_ids.add(_e["sense_id"])
    _sense_keys.add(_key)

for _e in PHRASE_V166_ENTRIES:
    _pk = _e["phrase"].strip().lower()
    if _pk in _phrase_keys:
        continue
    PHRASE_ENTRIES.append(_e)
    _phrase_keys.add(_pk)

# v1.67：新增 40 条高频多义义项与 40 条动词/逻辑短语，沿用同一去重规则。
from .senses_phrases_v167 import PHRASE_V167_ENTRIES, SENSE_V167_ENTRIES

for _e in SENSE_V167_ENTRIES:
    _key = (_e["word"].lower(), _e["pos"], _e["meaning_zh"])
    if _e["sense_id"] in _sense_ids or _key in _sense_keys:
        continue
    SENSE_ENTRIES.append(_e)
    _sense_ids.add(_e["sense_id"])
    _sense_keys.add(_key)

for _e in PHRASE_V167_ENTRIES:
    _pk = _e["phrase"].strip().lower()
    if _pk in _phrase_keys:
        continue
    PHRASE_ENTRIES.append(_e)
    _phrase_keys.add(_pk)

# v1.71：新增 66 条小学/初中高频多义义项与 140 条缺口词搭配短语，沿用同一去重规则。
from .senses_phrases_v171 import PHRASE_V171_ENTRIES, SENSE_V171_ENTRIES

for _e in SENSE_V171_ENTRIES:
    _key = (_e["word"].lower(), _e["pos"], _e["meaning_zh"])
    if _e["sense_id"] in _sense_ids or _key in _sense_keys:
        continue
    SENSE_ENTRIES.append(_e)
    _sense_ids.add(_e["sense_id"])
    _sense_keys.add(_key)

for _e in PHRASE_V171_ENTRIES:
    _pk = _e["phrase"].strip().lower()
    if _pk in _phrase_keys:
        continue
    PHRASE_ENTRIES.append(_e)
    _phrase_keys.add(_pk)

# v1.72：新增 121 个高频实词的原创义项与搭配短语，沿用同一去重规则。
from .senses_phrases_v172 import PHRASE_V172_ENTRIES, SENSE_V172_ENTRIES

for _e in SENSE_V172_ENTRIES:
    _key = (_e["word"].lower(), _e["pos"], _e["meaning_zh"])
    if _e["sense_id"] in _sense_ids or _key in _sense_keys:
        continue
    SENSE_ENTRIES.append(_e)
    _sense_ids.add(_e["sense_id"])
    _sense_keys.add(_key)

for _e in PHRASE_V172_ENTRIES:
    _pk = _e["phrase"].strip().lower()
    if _pk in _phrase_keys:
        continue
    PHRASE_ENTRIES.append(_e)
    _phrase_keys.add(_pk)

# v1.73：新增 85 个高频实词的原创义项与搭配短语，沿用同一去重规则。
from .senses_phrases_v173 import PHRASE_V173_ENTRIES, SENSE_V173_ENTRIES

for _e in SENSE_V173_ENTRIES:
    _key = (_e["word"].lower(), _e["pos"], _e["meaning_zh"])
    if _e["sense_id"] in _sense_ids or _key in _sense_keys:
        continue
    SENSE_ENTRIES.append(_e)
    _sense_ids.add(_e["sense_id"])
    _sense_keys.add(_key)

for _e in PHRASE_V173_ENTRIES:
    _pk = _e["phrase"].strip().lower()
    if _pk in _phrase_keys:
        continue
    PHRASE_ENTRIES.append(_e)
    _phrase_keys.add(_pk)

# v1.74：面向高中 senior_core 缺口队列新增 40 个 G6 学术/多义实词的原创义项与搭配短语。
from .senses_phrases_v174 import PHRASE_V174_ENTRIES, SENSE_V174_ENTRIES

for _e in SENSE_V174_ENTRIES:
    _key = (_e["word"].lower(), _e["pos"], _e["meaning_zh"])
    if _e["sense_id"] in _sense_ids or _key in _sense_keys:
        continue
    SENSE_ENTRIES.append(_e)
    _sense_ids.add(_e["sense_id"])
    _sense_keys.add(_key)

for _e in PHRASE_V174_ENTRIES:
    _pk = _e["phrase"].strip().lower()
    if _pk in _phrase_keys:
        continue
    PHRASE_ENTRIES.append(_e)
    _phrase_keys.add(_pk)

# v1.75：面向高中 senior_core 缺口队列补全 40 个 G6/G7 核心实词的义项与搭配短语。
from .senses_phrases_v175 import PHRASE_V175_ENTRIES, SENSE_V175_ENTRIES

for _e in SENSE_V175_ENTRIES:
    _key = (_e["word"].lower(), _e["pos"], _e["meaning_zh"])
    if _e["sense_id"] in _sense_ids or _key in _sense_keys:
        continue
    SENSE_ENTRIES.append(_e)
    _sense_ids.add(_e["sense_id"])
    _sense_keys.add(_key)

for _e in PHRASE_V175_ENTRIES:
    _pk = _e["phrase"].strip().lower()
    if _pk in _phrase_keys:
        continue
    PHRASE_ENTRIES.append(_e)
    _phrase_keys.add(_pk)

# v1.76：面向真实初/高中学段（G4/G5）教学实词补全义项与搭配短语。
from .senses_phrases_v176 import PHRASE_V176_ENTRIES, SENSE_V176_ENTRIES

for _e in SENSE_V176_ENTRIES:
    _key = (_e["word"].lower(), _e["pos"], _e["meaning_zh"])
    if _e["sense_id"] in _sense_ids or _key in _sense_keys:
        continue
    SENSE_ENTRIES.append(_e)
    _sense_ids.add(_e["sense_id"])
    _sense_keys.add(_key)

for _e in PHRASE_V176_ENTRIES:
    _pk = _e["phrase"].strip().lower()
    if _pk in _phrase_keys:
        continue
    PHRASE_ENTRIES.append(_e)
    _phrase_keys.add(_pk)

def _load_sense_zh() -> Dict[str, str]:
    """v1.64：加载义项/短语示例中文译文（原创译文，AI 辅助，synthetic=true）。"""
    import csv
    from pathlib import Path

    path = Path(__file__).with_name("data") / "cijie_senses_phrases_zh.tsv"
    if not path.exists():
        return {}
    out: Dict[str, str] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r.get("id") and r.get("example_zh"):
                out[r["id"]] = r["example_zh"]
    return out


SENSE_EXAMPLE_ZH_V164 = _load_sense_zh()
for _idx, _e in enumerate(PHRASE_ENTRIES, start=1):
    if not _e.get("example_zh"):
        _e["example_zh"] = SENSE_EXAMPLE_ZH_V164.get(f"phrase.{_idx:04d}", "")
# v1.65 语义审校修正：bring in new bikes 的“新车”易被理解为机动车，改为“新自行车”。
_PHRASE_ZH_FIXES_V165 = {"phrase.0203": "学校将为安全课引进新自行车。"}
for _idx, _e in enumerate(PHRASE_ENTRIES, start=1):
    _pid = f"phrase.{_idx:04d}"
    if _pid in _PHRASE_ZH_FIXES_V165:
        _e["example_zh"] = _PHRASE_ZH_FIXES_V165[_pid]
for _e in SENSE_ENTRIES:
    if not _e.get("example_zh"):
        _e["example_zh"] = SENSE_EXAMPLE_ZH_V164.get(_e["sense_id"], "")

SENSE_BY_ID: Dict[str, Dict[str, str]] = {e["sense_id"]: e for e in SENSE_ENTRIES}
PHRASE_BY_TEXT: Dict[str, Dict[str, str]] = {e["phrase"].strip().lower(): e for e in PHRASE_ENTRIES}


def senses_for_word(word: str) -> List[Dict[str, str]]:
    w = (word or "").strip().lower()
    return [e for e in SENSE_ENTRIES if e["word"] == w]


def phrase_for_text(text: str) -> Optional[Dict[str, str]]:
    return PHRASE_BY_TEXT.get((text or "").strip().lower())


def content_seed_summary(lexicon_rows: Mapping[str, Any] | list) -> Dict[str, Any]:
    from .core_content import core_coverage
    rows = list(lexicon_rows) if not isinstance(lexicon_rows, Mapping) else list(lexicon_rows.values())
    out = core_coverage(rows)
    out.update(sense_entries=len(SENSE_ENTRIES), phrase_entries=len(PHRASE_ENTRIES))
    out["note"] = "种子层只覆盖部分高频词与常用多义/短语；未覆盖词不编造释义。"
    return out