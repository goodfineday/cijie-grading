"""审计原创核心释义/例句的内容质量与儿童安全边界。"""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

from cijie.core_content import CORE_ENTRIES

ROOT = Path(__file__).resolve().parent.parent

_SENSITIVE = {
    "beer", "wine", "alcohol", "cigarette", "tobacco", "smoking", "kill", "killed",
    "murder", "death", "dead", "die", "gun", "guns", "war", "wars", "drug", "drugs",
    "sex", "porn", "rape", "suicide", "bomb", "violence", "prison", "blood", "fight",
}
_A_BEFORE_VOWEL = re.compile(
    r"\ba\s+(apple|egg|orange|umbrella|elephant|ant|animal|ice|idea|hour|honest|uncle|aunt|old|open|easy|early|empty|angry|eight|eleven|october|april|august|airport|airline|eraser|onion|insect|owl|ostrich|actress|athlete|exercise|example|exam)\b",
    re.I,
)
_AN_BEFORE_CONSONANT = re.compile(
    r"\ban\s+(university|user|useful|uniform|unit|union|unique|european|one)\b", re.I
)


def audit(lexicon_path: Path) -> Dict[str, Any]:
    rows = list(csv.DictReader(lexicon_path.open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    by_word = {r["word"]: r for r in rows}
    issues: List[Dict[str, str]] = []
    notes: List[Dict[str, str]] = []
    seen = set()
    for e in CORE_ENTRIES:
        w = e["word"].strip().lower()
        ex = e["example_original"].strip()
        zh = e["meaning_zh"].strip()
        if w in seen:
            issues.append({"word": w, "type": "duplicate", "detail": ex})
        seen.add(w)
        if not zh:
            issues.append({"word": w, "type": "empty_meaning", "detail": ""})
        if len(ex.split()) < 4:
            issues.append({"word": w, "type": "short_example", "detail": ex})
        if not re.search(r"\b" + re.escape(w) + r"\b", ex, re.I):
            issues.append({"word": w, "type": "headword_missing", "detail": ex})
        if _A_BEFORE_VOWEL.search(ex):
            issues.append({"word": w, "type": "article_a", "detail": ex})
        if _AN_BEFORE_CONSONANT.search(ex):
            issues.append({"word": w, "type": "article_an", "detail": ex})
        hits = sorted(set(re.findall(r"[a-z]+", ex.lower())) & _SENSITIVE)
        if hits and set(hits) != {w}:
            issues.append({"word": w, "type": "sensitive_example_word", "detail": ",".join(hits)})
        elif hits and set(hits) == {w}:
            notes.append({"word": w, "type": "headword_is_sensitive", "detail": "例句仅提及词头本身，需按内容标记过滤"})
        if w in by_word:
            lex_flag = str(by_word[w].get("content_flag", "none"))
            if lex_flag in {"medium", "high"}:
                notes.append({"word": w, "type": "flagged_headword_in_core", "detail": lex_flag})
    by_type = dict(Counter(i["type"] for i in issues))
    return {
        "n_entries": len(CORE_ENTRIES),
        "n_unique": len(seen),
        "grade_counts": dict(Counter(e.get("grade_band", "") for e in CORE_ENTRIES)),
        "issue_counts": by_type,
        "issues": issues,
        "review_notes": notes,
        "ok": len(issues) == 0,
        "note": "检查词头出现、冠词搭配、敏感词示例、重复/空字段；flagged_headword_in_core 仅作提示，需按内容标记过滤；不替代真人语义审校。",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="审计原创核心释义/例句")
    ap.add_argument("--lexicon", default=str(ROOT / "data" / "cijie_lexicon.tsv"))
    ap.add_argument("--out", default=str(ROOT / "reports" / "v1.18" / "core_content_audit.json"))
    args = ap.parse_args()
    report = audit(Path(args.lexicon))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"n_entries": report["n_entries"], "issue_counts": report["issue_counts"], "ok": report["ok"]}, ensure_ascii=False))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())