"""v1.52-v1.53 用法易错层：高频搭配 + 中国学生 L1 负迁移提示 + 语域标记。

数据文件：``data/cijie_usage_notes.tsv``（包内同名副本随 wheel 分发）。
每条均为本项目原创撰写，AI 辅助生成且尚未经真人逐条审读，
在数据契约与报告中以 ``synthetic=true / human_review=false`` 如实标注。
"""

from __future__ import annotations

import csv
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
]

USAGE_PROVENANCE: Dict[str, Any] = {
    "origin": "cijie_original_synthetic_v1.52-v1.53",
    "generation_method": "ai_assisted_original_authorship",
    "synthetic": True,
    "human_review": False,
    "license": "CiJie-Original-Content-1.0",
    "note": "AI 辅助原创并规则校验，未冒充真人研究；正式商用前建议教师抽检。",
}


def _load_usage_notes() -> List[Dict[str, str]]:
    path = Path(__file__).with_name("data") / "cijie_usage_notes.tsv"
    if not path.exists():
        return []
    rows: List[Dict[str, str]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            item = {k: (row.get(k) or "").strip() for k in USAGE_COLUMNS}
            if item["word"] and item["collocation"]:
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
    for r in USAGE_NOTES:
        by_band[r["grade_band"]] = by_band.get(r["grade_band"], 0) + 1
        by_register[r["register"]] = by_register.get(r["register"], 0) + 1
    return {
        "usage_notes": len(USAGE_NOTES),
        "words_covered": words,
        "by_grade_band": dict(sorted(by_band.items())),
        "by_register": dict(sorted(by_register.items())),
        "provenance": dict(USAGE_PROVENANCE),
    }


def validate_usage_notes(rows: Iterable[Dict[str, str]] | None = None) -> List[Dict[str, Any]]:
    """规则校验：字段完整、中文释义含汉字、搭配包含词头、例句完整。"""
    import re

    cjk = re.compile(r"[\u4e00-\u9fff]")
    data = list(USAGE_NOTES if rows is None else rows)
    issues: List[Dict[str, Any]] = []
    seen = set()
    for i, r in enumerate(data):
        flags: List[str] = []
        missing = [c for c in USAGE_COLUMNS if not str(r.get(c, "")).strip()]
        if missing:
            flags.append("missing_fields:" + ",".join(missing))
        key = (r.get("word", "").lower(), r.get("collocation", "").lower())
        if key in seen:
            flags.append("duplicate_word_collocation")
        seen.add(key)
        if not cjk.search(r.get("collocation_zh", "")):
            flags.append("collocation_zh_no_cjk")
        if not cjk.search(r.get("l1_pitfall_zh", "")):
            flags.append("pitfall_no_cjk")
        if r.get("word") and r["word"].lower() not in r.get("collocation", "").lower():
            flags.append("word_not_in_collocation")
        ex = r.get("example_original", "").strip()
        if ex and (not ex[0].isupper() or ex[-1] not in ".!?"):
            flags.append("example_shape")
        if r.get("register") not in {"neutral", "informal", "formal", "academic"}:
            flags.append("bad_register")
        if flags:
            issues.append({"row": i, "word": r.get("word"), "collocation": r.get("collocation"), "flags": flags})
    return issues