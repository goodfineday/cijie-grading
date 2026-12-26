"""v1.52-v1.62 用法易错层：高频搭配 + 中国学生 L1 负迁移提示 + 语域标记。

数据文件：``data/cijie_usage_notes.tsv``（包内同名副本随 wheel 分发）。
每条均为本项目原创撰写，AI 辅助生成且尚未经真人逐条审读，
在数据契约与报告中以 ``synthetic=true / human_review=false`` 如实标注。

v1.62 校验升级：
- 词头边界匹配（允许常见屈折/派生与缩写，不再用宽松子串放过 hard/hardly）；
- 学段不得低于词头学段（grade_band >= 词库学段）；
- 例句必须出现词头（含常见不规则屈折）；
- 词性统一为词库同款受控简写（article→art 等）；
- 检查所有格节日专名大小写（Mother's Day）。
"""

from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List

USAGE_COLUMNS = [
    "word",
    "pos",
    "collocation",
    "collocation_zh",
    "l1_pitfall_zh",
    "register",
    "grade_band",
    "example_original",
    "example_zh",
]

GRADE_ORDER = ("G1", "G2", "G3", "G4", "G5", "G6", "G7")
_REGISTER_SET = {"neutral", "informal", "formal", "academic"}

# 用法层内部早期使用完整词性名，v1.62 起统一映射到与主词库一致的受控简写。
USAGE_POS_CANONICAL: Dict[str, str] = {
    "noun": "noun",
    "verb": "verb",
    "adj": "adj",
    "adjective": "adj",
    "adv": "adv",
    "adverb": "adv",
    "prep": "prep",
    "preposition": "prep",
    "pron": "pron",
    "pronoun": "pron",
    "conj": "conj",
    "conjunction": "conj",
    "det": "det",
    "determiner": "det",
    "art": "art",
    "article": "art",
    "aux": "aux",
    "auxiliary": "aux",
    "modal": "modal",
    "interj": "interj",
    "interjection": "interj",
    "num": "num",
    "numeral": "num",
    "number": "num",
}
USAGE_POS_SET = frozenset(USAGE_POS_CANONICAL.values())

USAGE_PROVENANCE: Dict[str, Any] = {
    "origin": "cijie_original_synthetic_v1.52-v1.64",
    "generation_method": "ai_assisted_original_authorship",
    "validation": "rule_based_token_boundary_grade_example_case_pos_audit",
    "synthetic": True,
    "human_review": False,
    "license": "CiJie-Original-Content-1.0",
    "note": "AI 辅助原创并规则校验，v1.64 完成高频用法扩容；未冒充真人研究，正式商用前建议教师抽检。",
}

_IRREGULAR_FORMS: Dict[str, set[str]] = {
    "be": {"be", "am", "is", "are", "was", "were", "been", "being"},
    "take": {"took", "taken"},
    "have": {"had", "has", "having"},
    "say": {"said"},
    "lend": {"lent"},
    "bring": {"brought"},
    "spend": {"spent"},
    "win": {"won"},
    "teach": {"taught"},
    "know": {"knew", "known"},
    "meet": {"met"},
    "forget": {"forgot", "forgotten"},
    "run": {"ran"},
    "become": {"became"},
    "fight": {"fought"},
    "send": {"sent"},
    "grow": {"grew", "grown"},
    "break": {"broke", "broken"},
    "lose": {"lost"},
    "buy": {"bought"},
    "make": {"made"},
    "do": {"did", "done", "does"},
    "go": {"went", "gone"},
    "come": {"came"},
    "give": {"gave", "given"},
    "write": {"wrote", "written"},
    "speak": {"spoke", "spoken"},
    "choose": {"chose", "chosen"},
    "begin": {"began", "begun"},
    "drink": {"drank", "drunk"},
    "eat": {"ate", "eaten"},
    "fall": {"fell", "fallen"},
    "feel": {"felt"},
    "find": {"found"},
    "fly": {"flew", "flown"},
    "get": {"got", "gotten"},
    "hear": {"heard"},
    "hold": {"held"},
    "keep": {"kept"},
    "lead": {"led"},
    "leave": {"left"},
    "lie": {"lay", "lain"},
    "pay": {"paid"},
    "put": {"put"},
    "read": {"read"},
    "ride": {"rode", "ridden"},
    "rise": {"rose", "risen"},
    "sell": {"sold"},
    "set": {"set"},
    "show": {"showed", "shown"},
    "sing": {"sang", "sung"},
    "sit": {"sat"},
    "sleep": {"slept"},
    "stand": {"stood"},
    "swim": {"swam", "swum"},
    "think": {"thought"},
    "understand": {"understood"},
    "wear": {"wore", "worn"},
    "will": {"would"},
    "can": {"could"},
    "may": {"might"},
    "shake": {"shook", "shaken"},
    "shoot": {"shot"},
    "wake": {"woke", "woken"},
    "draw": {"drew", "drawn"},
    "throw": {"threw", "thrown"},
    "drive": {"drove", "driven"},
    "catch": {"caught"},
    "build": {"built"},
    "strike": {"struck"},
    "hide": {"hid", "hidden"},
    "tear": {"tore", "torn"},
    "seek": {"sought"},
    "feed": {"fed"},
    "flee": {"fled"},
    "kneel": {"knelt"},
    "deal": {"dealt"},
    "mean": {"meant"},
}
_TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z'\-]*")


def canonical_usage_pos(pos: str) -> str:
    """把用法层词性规范为与主词库一致的受控简写；未知值原样返回小写。"""
    p = (pos or "").strip().lower()
    return USAGE_POS_CANONICAL.get(p, p)


def _word_forms(word: str) -> set[str]:
    """生成词头的常见屈折候选（保守集合，不包含 -ly 派生，避免 hard→hardly 误通过）。"""
    w = (word or "").strip().lower()
    forms = {w, w + "s", w + "es", w + "'s", w + "ed", w + "d", w + "ing", w + "er", w + "est"}
    if w.endswith("y") and len(w) > 1:
        forms |= {w[:-1] + "ies", w[:-1] + "ied", w[:-1] + "ier", w[:-1] + "iest"}
    if w.endswith("e") and len(w) > 1:
        forms |= {w[:-1] + "ing", w[:-1] + "ed", w[:-1] + "er", w[:-1] + "est"}
    if w.endswith("c"):
        forms |= {w + "ked", w + "king"}
    # 常见双写辅音：stop→stopped/stopping, plan→planned/planning
    if len(w) >= 3 and w[-1] not in "aeiouwxy" and w[-2] in "aeiou" and w[-3] not in "aeiou":
        forms |= {w + w[-1] + "ed", w + w[-1] + "ing", w + w[-1] + "er", w + w[-1] + "est"}
    forms |= _IRREGULAR_FORMS.get(w, set())
    return forms


def _token_bases(token: str) -> set[str]:
    tok = token.strip().lower().replace("’", "'")
    out = {tok}
    if tok.endswith("'s"):
        out.add(tok[:-2])
    if tok.endswith("n't"):
        out.add(tok[:-3])
    if "-" in tok:
        out.update(p for p in tok.split("-") if p)
    if "'" in tok:
        out.update(p for p in tok.split("'") if p)
    return out


def contains_head_word(text: str, word: str) -> bool:
    """按词边界判断 text 是否包含词头或其常见屈折形式（而非任意子串）。"""
    w = (word or "").strip().lower()
    if not w:
        return False
    forms = _word_forms(w)
    for token in _TOKEN_RE.findall(text or ""):
        if any(base in forms for base in _token_bases(token)):
            return True
    return False


def _load_lexicon_grades() -> Dict[str, str]:
    path = Path(__file__).with_name("data") / "cijie_lexicon.tsv"
    if not path.exists():
        # 源码仓库运行路径（data/ 在仓库根）
        path = Path(__file__).resolve().parents[2] / "data" / "cijie_lexicon.tsv"
    out: Dict[str, str] = {}
    if not path.exists():
        return out
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            w = (row.get("word") or "").strip().lower()
            g = (row.get("grade_band") or "").strip().upper()
            if w and g in GRADE_ORDER:
                out[w] = g
    return out


def _load_usage_notes() -> List[Dict[str, str]]:
    path = Path(__file__).with_name("data") / "cijie_usage_notes.tsv"
    if not path.exists():
        return []
    rows: List[Dict[str, str]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            item = {k: (row.get(k) or "").strip() for k in USAGE_COLUMNS}
            if item["word"] and item["collocation"]:
                item["pos"] = canonical_usage_pos(item["pos"])
                rows.append(item)
    return rows


USAGE_NOTES: List[Dict[str, str]] = _load_usage_notes()
USAGE_BY_WORD: Dict[str, List[Dict[str, str]]] = {}
for _row in USAGE_NOTES:
    USAGE_BY_WORD.setdefault(_row["word"].lower(), []).append(_row)


def usage_notes_for_word(word: str) -> List[Dict[str, str]]:
    """返回某个词的全部用法提示（按数据文件顺序）。"""
    return list(USAGE_BY_WORD.get((word or "").strip().lower(), []))


def usage_note_summary() -> Dict[str, Any]:
    words = len(USAGE_BY_WORD)
    by_band: Dict[str, int] = {}
    by_register: Dict[str, int] = {}
    by_pos: Dict[str, int] = {}
    for r in USAGE_NOTES:
        by_band[r["grade_band"]] = by_band.get(r["grade_band"], 0) + 1
        by_register[r["register"]] = by_register.get(r["register"], 0) + 1
        pos = canonical_usage_pos(r["pos"])
        by_pos[pos] = by_pos.get(pos, 0) + 1
    return {
        "usage_notes": len(USAGE_NOTES),
        "words_covered": words,
        "by_grade_band": dict(sorted(by_band.items())),
        "by_register": dict(sorted(by_register.items())),
        "by_pos_canonical": dict(sorted(by_pos.items())),
        "provenance": dict(USAGE_PROVENANCE),
    }


def validate_usage_notes(
    rows: Iterable[Dict[str, str]] | None = None,
    lexicon_grades: Dict[str, str] | None = None,
) -> List[Dict[str, Any]]:
    """严格规则校验（v1.62）。

    检查字段完整、重复键、中文提示、受控词性、搭配词头边界（非子串）、搭配学段
    不低于词头学段、例句包含词头且形态完整、语域合法、所有格节日专名大小写。
    学段/词形规则若缺少词库则从包内主词库读取。
    """
    cjk = re.compile(r"[\u4e00-\u9fff]")
    data = list(USAGE_NOTES if rows is None else rows)
    grades = dict(lexicon_grades) if lexicon_grades is not None else _load_lexicon_grades()
    issues: List[Dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    for i, r in enumerate(data):
        flags: List[str] = []
        missing = [c for c in USAGE_COLUMNS if not str(r.get(c, "")).strip()]
        if missing:
            flags.append("missing_fields:" + ",".join(missing))
        word = str(r.get("word", "") or "").strip().lower()
        collocation = str(r.get("collocation", "") or "").strip()
        key = (word, collocation.lower())
        if key in seen:
            flags.append("duplicate_word_collocation")
        seen.add(key)
        if not cjk.search(str(r.get("collocation_zh", "") or "")):
            flags.append("collocation_zh_no_cjk")
        if not cjk.search(str(r.get("l1_pitfall_zh", "") or "")):
            flags.append("pitfall_no_cjk")
        pos_raw = str(r.get("pos", "") or "").strip().lower()
        if pos_raw and pos_raw not in USAGE_POS_SET:
            flags.append("noncanonical_pos")
        if word and collocation and not contains_head_word(collocation, word):
            flags.append("word_not_token_in_collocation")
        # 所有格 + Day 的节日专名：'s 前的词也须首字母大写（如 Mother's Day）。
        if re.search(r"\b[a-z][a-z'’]*'s\s+Day\b", collocation):
            flags.append("possessive_day_case")
        grade = str(r.get("grade_band", "") or "").strip().upper()
        if grade and grade not in GRADE_ORDER:
            flags.append("bad_grade_band")
        head_grade = grades.get(word)
        if grade in GRADE_ORDER and head_grade in GRADE_ORDER and GRADE_ORDER.index(grade) < GRADE_ORDER.index(head_grade):
            flags.append("grade_below_head_word")
        ex = str(r.get("example_original", "") or "").strip()
        if ex:
            if not ex[0].isupper() or ex[-1] not in ".!?":
                flags.append("example_shape")
            if word and not contains_head_word(ex, word):
                flags.append("example_missing_head_word")
        zh = str(r.get("example_zh", "") or "").strip()
        if zh and not cjk.search(zh):
            flags.append("example_zh_no_cjk")
        if str(r.get("register", "") or "").strip().lower() not in _REGISTER_SET:
            flags.append("bad_register")
        if flags:
            issues.append({"row": i, "word": r.get("word"), "collocation": r.get("collocation"), "flags": flags})
    return issues