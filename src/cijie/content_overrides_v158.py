"""v1.58 同形词元数据与原创核心内容修正。

修正两类已审计问题：
1. 词形还原把独立词义并入屈折词（found/saw/lay/rose/shot/spoke/thought/bit/felt/drunk）；
2. 月份/国家/形容词同形词被简单标成 proper_name（may/march/august/china）。

本模块只覆盖原词条（不新增词条、不改变词库总量），所有释义与例句仍为
项目原创/AI 辅助撰写，synthetic=true / human_review=false。词库总量保持
15,753 条；核心内容总量保持 13,907 条。
"""

from __future__ import annotations

from typing import Any, Dict, List

# 同形词结构：entry_type / lemma / word_family_id / family_method / pos / pos_secondary
HOMOGRAPH_METADATA_V158: Dict[str, Dict[str, str]] = {
    "found": {
        "entry_type": "base", "lemma": "found", "word_family_id": "found",
        "family_method": "base", "pos": "verb", "pos_secondary": "",
    },
    "may": {
        "entry_type": "base", "lemma": "may", "word_family_id": "may",
        "family_method": "base", "pos": "modal", "pos_secondary": "",
    },
    "march": {
        "entry_type": "base", "lemma": "march", "word_family_id": "march",
        "family_method": "base", "pos": "noun", "pos_secondary": "",
    },
    "august": {
        "entry_type": "base", "lemma": "august", "word_family_id": "august",
        "family_method": "base", "pos": "noun", "pos_secondary": "",
    },
    "china": {
        "entry_type": "base", "lemma": "china", "word_family_id": "china",
        "family_method": "base", "pos": "noun", "pos_secondary": "",
    },
    "polish": {
        "entry_type": "base", "lemma": "polish", "word_family_id": "polish",
        "family_method": "base", "pos": "verb", "pos_secondary": "",
    },
    "saw": {
        "entry_type": "base", "lemma": "saw", "word_family_id": "saw",
        "family_method": "base", "pos": "noun", "pos_secondary": "",
    },
    "lay": {
        "entry_type": "base", "lemma": "lay", "word_family_id": "lay",
        "family_method": "base", "pos": "verb", "pos_secondary": "",
    },
    "rose": {
        "entry_type": "base", "lemma": "rose", "word_family_id": "rose",
        "family_method": "base", "pos": "noun", "pos_secondary": "",
    },
    "shot": {
        "entry_type": "base", "lemma": "shot", "word_family_id": "shot",
        "family_method": "base", "pos": "noun", "pos_secondary": "",
    },
    "spoke": {
        "entry_type": "base", "lemma": "spoke", "word_family_id": "spoke",
        "family_method": "base", "pos": "noun", "pos_secondary": "",
    },
    "thought": {
        "entry_type": "base", "lemma": "thought", "word_family_id": "thought",
        "family_method": "base", "pos": "noun", "pos_secondary": "",
    },
    "bit": {
        "entry_type": "base", "lemma": "bit", "word_family_id": "bit",
        "family_method": "base", "pos": "noun", "pos_secondary": "",
    },
    "felt": {
        "entry_type": "base", "lemma": "felt", "word_family_id": "felt",
        "family_method": "base", "pos": "verb", "pos_secondary": "",
    },
    "drunk": {
        "entry_type": "base", "lemma": "drunk", "word_family_id": "drunk",
        "family_method": "base", "pos": "adj", "pos_secondary": "",
    },
    "had": {
        "entry_type": "inflected", "lemma": "have", "word_family_id": "have",
        "family_method": "inflection", "pos": "aux", "pos_secondary": "",
    },
    "was": {
        "entry_type": "inflected", "lemma": "be", "word_family_id": "be",
        "family_method": "inflection", "pos": "aux", "pos_secondary": "",
    },
    # v1.59：系统补齐 be/do/have 的屈折形与形容词化分词，消除“entry_type=base 但 lemma 不同”的元数据矛盾。
    "is": {
        "entry_type": "inflected", "lemma": "be", "word_family_id": "be",
        "family_method": "inflection", "pos": "aux", "pos_secondary": "",
    },
    "am": {
        "entry_type": "inflected", "lemma": "be", "word_family_id": "be",
        "family_method": "inflection", "pos": "aux", "pos_secondary": "",
    },
    "are": {
        "entry_type": "inflected", "lemma": "be", "word_family_id": "be",
        "family_method": "inflection", "pos": "aux", "pos_secondary": "",
    },
    "were": {
        "entry_type": "inflected", "lemma": "be", "word_family_id": "be",
        "family_method": "inflection", "pos": "aux", "pos_secondary": "",
    },
    "been": {
        "entry_type": "inflected", "lemma": "be", "word_family_id": "be",
        "family_method": "inflection", "pos": "aux", "pos_secondary": "",
    },
    "being": {
        "entry_type": "inflected", "lemma": "be", "word_family_id": "be",
        "family_method": "inflection", "pos": "aux", "pos_secondary": "",
    },
    "does": {
        "entry_type": "inflected", "lemma": "do", "word_family_id": "do",
        "family_method": "inflection", "pos": "aux", "pos_secondary": "",
    },
    "did": {
        "entry_type": "inflected", "lemma": "do", "word_family_id": "do",
        "family_method": "inflection", "pos": "aux", "pos_secondary": "",
    },
    "has": {
        "entry_type": "inflected", "lemma": "have", "word_family_id": "have",
        "family_method": "inflection", "pos": "aux", "pos_secondary": "",
    },
    "broken": {
        "entry_type": "inflected", "lemma": "break", "word_family_id": "break",
        "family_method": "inflection", "pos": "adj", "pos_secondary": "",
    },
    "hidden": {
        "entry_type": "inflected", "lemma": "hide", "word_family_id": "hide",
        "family_method": "inflection", "pos": "adj", "pos_secondary": "",
    },
    "driven": {
        "entry_type": "inflected", "lemma": "drive", "word_family_id": "drive",
        "family_method": "inflection", "pos": "adj", "pos_secondary": "",
    },
    "lost": {
        "entry_type": "inflected", "lemma": "lose", "word_family_id": "lose",
        "family_method": "inflection", "pos": "adj", "pos_secondary": "",
    },
}

# 核心释义/原创例句覆盖；word 必须已存在于 13,907 条核心内容中。
CORE_CONTENT_OVERRIDES_V158: List[Dict[str, str]] = [
    {
        "word": "found",
        "meaning_zh": "建立；创办；find 的过去式",
        "example_original": "They plan to found a school reading club this year.",
    },
    {
        "word": "may",
        "meaning_zh": "可以；可能；五月（May）",
        "example_original": "May I open the window after class?",
    },
    {
        "word": "march",
        "meaning_zh": "行进；游行；三月（March）",
        "example_original": "The students march in the school parade every spring.",
    },
    {
        "word": "august",
        "meaning_zh": "八月（August）；威严的",
        "example_original": "The new term begins in August.",
    },
    {
        "word": "polish",
        "meaning_zh": "擦亮；抛光；波兰的；波兰语",
        "example_original": "Please polish your shoes before the ceremony.",
    },
    {
        "word": "china",
        "meaning_zh": "中国；瓷器",
        "example_original": "China is famous for fine china.",
    },
    {
        "word": "saw",
        "meaning_zh": "锯子；看见（see 的过去式）",
        "example_original": "He used a saw to cut the wood.",
    },
    {
        "word": "lay",
        "meaning_zh": "放置；下蛋；lie 的过去式",
        "example_original": "Please lay the books on the desk.",
    },
    {
        "word": "rose",
        "meaning_zh": "玫瑰；rise 的过去式",
        "example_original": "A red rose is growing beside the gate.",
    },
    {
        "word": "shot",
        "meaning_zh": "射击；投篮；镜头；shoot 的过去式",
        "example_original": "He took a shot at the basket.",
    },
    {
        "word": "spoke",
        "meaning_zh": "辐条；说话（speak 的过去式）",
        "example_original": "One spoke of the wheel was broken.",
    },
    {
        "word": "thought",
        "meaning_zh": "想法；思考；think 的过去式",
        "example_original": "That is a useful thought for our project.",
    },
    {
        "word": "bit",
        "meaning_zh": "一点；少量；咬（bite 的过去式）",
        "example_original": "Add a bit of salt to the soup.",
    },
    {
        "word": "felt",
        "meaning_zh": "感觉（feel 的过去式）；毛毡",
        "example_original": "She felt happy after the good news.",
    },
    {
        "word": "drunk",
        "meaning_zh": "喝醉的；喝（drink 的过去分词）",
        "example_original": "He has drunk enough water for today.",
    },
    {
        "word": "had",
        "meaning_zh": "有；吃（have 的过去式/过去分词）",
        "example_original": "She had a red apple after lunch.",
    },
    {
        "word": "was",
        "meaning_zh": "是（be 的过去式）",
        "example_original": "The film was interesting from the first scene.",
    },
]

CORE_ENTRIES = CORE_CONTENT_OVERRIDES_V158
