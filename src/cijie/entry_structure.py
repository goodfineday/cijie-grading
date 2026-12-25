"""词条结构与词族归并（v1.22）。

把“词条数”和“词族数”分开：
- entry_type：base / derived / inflected / proper_name / abbreviation
- lemma：屈折词形回到词元；派生词保留自身为 lemma
- word_family_id：屈折词形与可确认的派生词归到同一词族
- family_method：base / inflection / derivation / proper

派生归并采取保守规则：只接受能还原到词库中真实词元、且词类匹配的常见后缀；
不追求全覆盖，宁可不并也不误并。所有判断可复现、可审计。
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Mapping, Optional, Tuple

from .lemmatize import candidate_lemmas
from .morphology import MORPH_OPAQUE
from .word_family import plural_forms, verb_forms, adjective_forms

PROPER_NAMES = frozenset("""
monday tuesday wednesday thursday friday saturday sunday
january february march april may june july august september october november december
christmas thanksgiving halloween easter
china america britain england france germany japan korea russia italy spain india
australia canada mexico brazil egypt greece netherlands sweden switzerland thailand
vietnam singapore malaysia indonesia africa europe africa asia
beijing shanghai london paris tokyo
chinese american british french german japanese korean russian italian spanish indian
australian canadian mexican brazilian egyptian greek dutch swedish swiss thai
vietnamese singaporean malaysian indonesian african european asian english
""".split())

ABBREVIATIONS = frozenset("""
tv uk usa http etc vs inc ii mr mrs ms dr st dna rna cia fbi
""".split())

# 已经词汇化的屈折形：不当作 inflected，避免 building→build、funding→fund 之类误归。
LEXICALIZED_FORMS = frozenset("""
building morning evening wedding meeting painting drawing writing learning clothing
feeling meaning opening closing ending beginning setting finding saving funding
healing wrestling understanding lightning offspring boring interesting exciting
tiring amazing freezing missing willing talented married retired developed excited
surprised connected committed appointed collected extended remaining dedicated
concerned advanced detailed qualified experienced skilled crowded polluted wrapped
mixed cooked fried boiled baked canned frozen dried broken woven wooden golden
silken woolen fallen hidden stolen written spoken chosen given proven known shown
grown blown flown drawn seen done gone been left right kind fine mean light book
watch play set train park change order class present store close fair last case
date free open clear hard fast early late high deep well wrong own return leave
mind rock wave plant water film picture record sound
""".split())

DERIVATION_STOP = frozenset(MORPH_OPAQUE) | frozenset("""
flower corner mother father brother sister butter water power tower shower lower
paper letter matter better bitter dinner summer winter finger number member chapter
liver cover deliver offer suffer neighbor colour color harbour harbor labour labor
rumour rumor humour humor liquor manor tenor donor major minor prior senior junior
interior exterior ulcer other either neither weather whether leather feather heather
treasure pressure nature future feature creature measure pleasure picture gesture
temperature furniture signature literature architecture mixture creature
""".split())


def _pos_has(pos: str, *want: str) -> bool:
    p = (pos or "").lower()
    return any(w in p.split("/") or w in p.split(",") or p == w for w in want)


def _regular_inflection(word: str, cand: str, cand_pos: str, word_pos: str) -> bool:
    if _pos_has(cand_pos, "noun") and _pos_has(word_pos, "noun"):
        if word in plural_forms(cand, "noun"):
            return True
    if _pos_has(cand_pos, "verb") and _pos_has(word_pos, "verb"):
        forms = verb_forms(cand)
        pool = {x for v in forms.values() for x in v}
        if word in pool:
            return True
    if _pos_has(cand_pos, "adj") and _pos_has(word_pos, "adj", "adv"):
        forms = adjective_forms(cand, "adj")
        pool = {x for v in forms.values() for x in v}
        if word in pool:
            return True
    return False


def _try_base(word: str, candidates: Iterable[str]) -> Optional[str]:
    for c in candidates:
        if c and len(c) >= 3:
            return c
    return None


def _derivation_root(word: str, pos: str, pos_map: Mapping[str, str]) -> Optional[str]:
    if word in DERIVATION_STOP or len(word) < 6:
        return None
    rules: List[Tuple[str, Tuple[str, ...]]] = [
        ("ness", ("noun", "adj", "verb")),
        ("ment", ("verb", "noun")),
        ("able", ("verb",)),
        ("ible", ("verb",)),
        ("less", ("noun", "verb")),
        ("ful", ("noun", "verb")),
        ("ity", ("adj", "noun")),
        ("ive", ("verb", "adj")),
        ("ous", ("noun", "verb")),
        ("ism", ("noun", "adj")),
        ("ist", ("noun", "adj", "verb")),
        ("ly", ("adj",)),
        ("er", ("verb",)),
        ("or", ("verb",)),
        ("al", ("noun",)),
        ("ic", ("noun",)),
    ]
    for suf, allowed in rules:
        if not word.endswith(suf) or len(word) - len(suf) < 3:
            continue
        stem = word[: -len(suf)]
        cands = [stem, stem + "e", stem + "y"]
        if len(stem) > 2 and stem[-1] == stem[-2]:
            cands.insert(1, stem[:-1])
        if stem.endswith("i"):
            cands.append(stem[:-1] + "y")
        if suf in ("er", "or") and len(word) - len(suf) < 4:
            # actor 例外：长度 5 但 act 是有效动词；其余短词仍允许
            pass
        for c in cands:
            if c != word and c in pos_map and _pos_has(pos_map[c], *allowed):
                # -er/-or 还要求派生词是名词；否则容易把比较级并进形容词族
                if suf in ("er", "or") and not _pos_has(pos, "noun"):
                    continue
                return c
    # 前缀：只做名词/形容词/动词的高频、低歧义前缀
    for pre in ("un", "re", "dis", "mis", "non"):
        if word.startswith(pre) and len(word) - len(pre) >= 4:
            base = word[len(pre):]
            if base in pos_map:
                if pre == "un" and _pos_has(pos, "adj") and _pos_has(pos_map[base], "adj"):
                    return base
                if pre in ("re", "dis", "mis") and _pos_has(pos, "verb") and _pos_has(pos_map[base], "verb"):
                    return base
                if pre == "non" and _pos_has(pos, "noun") and _pos_has(pos_map[base], "noun"):
                    return base
    return None


def classify_word(word: str, pos: str, pos_map: Mapping[str, str]) -> Dict[str, str]:
    """返回单条词的结构信息（不计算 family_size）。"""
    w = (word or "").strip().lower()
    p = (pos or "").strip().lower()
    # v1.58：同形词/月份词的显式结构修正优先于通用规则与 PROPER_NAMES。
    try:
        from .content_overrides_v158 import HOMOGRAPH_METADATA_V158
        meta = HOMOGRAPH_METADATA_V158.get(w)
    except Exception:
        meta = None
    if meta:
        return {
            "entry_type": meta["entry_type"],
            "lemma": meta["lemma"],
            "word_family_id": meta["word_family_id"],
            "family_method": meta["family_method"],
        }
    if w in PROPER_NAMES:
        return {"entry_type": "proper_name", "lemma": w, "word_family_id": w, "family_method": "proper"}
    if w in ABBREVIATIONS:
        return {"entry_type": "abbreviation", "lemma": w, "word_family_id": w, "family_method": "proper"}
    if w not in LEXICALIZED_FORMS:
        for cand in candidate_lemmas(w):
            if cand in pos_map and _regular_inflection(w, cand, pos_map[cand], p):
                return {
                    "entry_type": "inflected",
                    "lemma": cand,
                    "word_family_id": cand,
                    "family_method": "inflection",
                }
    root = _derivation_root(w, p, pos_map)
    if root:
        return {
            "entry_type": "derived",
            "lemma": w,
            "word_family_id": root,
            "family_method": "derivation",
        }
    return {"entry_type": "base", "lemma": w, "word_family_id": w, "family_method": "base"}


def classify_lexicon(rows: Iterable[Mapping[str, Any]]) -> Dict[str, Dict[str, str]]:
    """对整套词库分类，并回填 family_size。"""
    rows = list(rows)
    pos_map = {str(r.get("word", "")).strip().lower(): str(r.get("pos", "")).strip().lower() for r in rows}
    out: Dict[str, Dict[str, str]] = {}
    for r in rows:
        w = str(r.get("word", "")).strip().lower()
        out[w] = classify_word(w, str(r.get("pos", "")), pos_map)
    sizes: Dict[str, int] = {}
    for info in out.values():
        fid = info["word_family_id"]
        sizes[fid] = sizes.get(fid, 0) + 1
    for info in out.values():
        info["family_size"] = str(sizes.get(info["word_family_id"], 1))
    return out


def structure_summary(rows: Iterable[Mapping[str, Any]]) -> Dict[str, Any]:
    rows = list(rows)
    pos_map = {str(r.get("word", "")).strip().lower(): str(r.get("pos", "")).strip().lower() for r in rows}
    infos = [classify_word(str(r.get("word", "")), str(r.get("pos", "")), pos_map) for r in rows]
    types: Dict[str, int] = {}
    for i in infos:
        types[i["entry_type"]] = types.get(i["entry_type"], 0) + 1
    fams: Dict[str, int] = {}
    for i in infos:
        fams[i["word_family_id"]] = fams.get(i["word_family_id"], 0) + 1
    sizes = sorted(fams.values(), reverse=True)
    return {
        "n_entries": len(rows),
        "n_word_families": len(fams),
        "n_multi_entry_families": sum(1 for n in sizes if n > 1),
        "mean_entries_per_family": round(len(rows) / max(1, len(fams)), 3),
        "max_family_size": sizes[0] if sizes else 0,
        "entry_type_counts": types,
        "note": "词族归并只含可确认的屈折与保守派生；未识别派生词各自成族，因此词族数仍偏保守。",
    }