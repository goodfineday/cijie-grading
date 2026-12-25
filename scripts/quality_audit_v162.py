"""v1.62 用法易错层全量审计与 AI 模拟教师审校（1,311 条 / 1,079 词）。

v1.62 相对 v1.61：
- 不再只审新增 553 条，而是对全部 1,311 条做词边界、学段、例句、大小写、词性校验；
- 删除恒为空集的无信息指标 new_overlap_with_old_words；
- AI 模拟教师审校覆盖全量 1,311 条（synthetic=true / human_review=false）。
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from cijie import __version__
from cijie.usage_notes import (
    GRADE_ORDER,
    USAGE_NOTES,
    USAGE_POS_SET,
    canonical_usage_pos,
    contains_head_word,
    usage_note_summary,
    validate_usage_notes,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "v1.18" / "quality_audit_v162.json"
REVIEW_OUT = ROOT / "reports" / "v1.18" / "ai_simulated_review_v162.json"
TIER_SLA = {"top_500": 0.90, "top_1000": 0.70, "top_2000": 0.50, "top_3000": 0.35}
EXPECTED_ROWS = 1311
EXPECTED_WORDS = 1079


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    lexicon = _rows(ROOT / "data" / "cijie_lexicon.tsv")
    usage = _rows(ROOT / "data" / "cijie_usage_notes.tsv")
    grades = {r["word"].strip().lower(): r["grade_band"].strip().upper() for r in lexicon if r.get("word")}
    lex_words = set(grades)
    usage_words = {r["word"].strip().lower() for r in usage if r.get("word")}

    ranked = sorted(lexicon, key=lambda r: float(r.get("zipf") or 0), reverse=True)
    tiers = {}
    for name, n in (("top_500", 500), ("top_1000", 1000), ("top_2000", 2000), ("top_3000", 3000)):
        hits = sum(1 for r in ranked[:n] if r["word"].lower() in usage_words)
        tiers[name] = {"n": n, "covered": hits, "ratio": round(hits / n, 4), "sla": TIER_SLA[name], "met": hits / n >= TIER_SLA[name]}

    issues = validate_usage_notes(USAGE_NOTES, lexicon_grades=grades)
    examples = Counter(r["example_original"].strip().lower() for r in usage)
    duplicate_examples = sorted(k for k, v in examples.items() if v > 1)
    lengths = [len(r["example_original"].split()) for r in usage if r.get("example_original")]
    keys = [(r["word"].lower(), r["collocation"].lower()) for r in usage]
    dup_keys = sorted(k for k, v in Counter(keys).items() if v > 1)
    outside_lexicon = sorted(usage_words - lex_words)
    summary = usage_note_summary()
    boundary_bad = [r["word"] for r in usage if not contains_head_word(r.get("collocation", ""), r.get("word", ""))]
    example_missing = [r["word"] for r in usage if not contains_head_word(r.get("example_original", ""), r.get("word", ""))]
    grade_bad = []
    for r in usage:
        hg = grades.get(r["word"].lower())
        ug = (r.get("grade_band") or "").upper()
        if ug not in GRADE_ORDER or (hg in GRADE_ORDER and GRADE_ORDER.index(ug) < GRADE_ORDER.index(hg)):
            grade_bad.append({"word": r["word"], "grade_band": ug, "head_grade": hg})
    pos_bad = [r["word"] for r in usage if (r.get("pos") or "").strip().lower() not in USAGE_POS_SET]
    case_bad = [r["word"] for r in usage if re.search(r"\b[a-z][a-z'’]*'s\s+Day\b", r.get("collocation", ""))]

    # AI 模拟教师规则审校：全量 1,311 条，逐条给出检查项与结论。
    review_rows = []
    for r in usage:
        ex = str(r.get("example_original") or "").strip()
        word = str(r.get("word") or "").strip().lower()
        ug = str(r.get("grade_band") or "").strip().upper()
        hg = grades.get(word)
        checks = {
            "collocation_word_boundary": contains_head_word(str(r.get("collocation", "")), word),
            "collocation_zh_has_cjk": bool(re.search(r"[\u4e00-\u9fff]", str(r.get("collocation_zh", "")))),
            "pitfall_has_cjk": bool(re.search(r"[\u4e00-\u9fff]", str(r.get("l1_pitfall_zh", "")))),
            "grade_not_below_head": bool(ug in GRADE_ORDER and hg in GRADE_ORDER and GRADE_ORDER.index(ug) >= GRADE_ORDER.index(hg)),
            "pos_canonical": (r.get("pos") or "").strip().lower() in USAGE_POS_SET,
            "example_contains_head": contains_head_word(ex, word),
            "example_shape": bool(ex) and ex[0].isupper() and ex[-1] in ".!?",
            "example_len_4_20": 4 <= len(ex.split()) <= 20,
            "example_no_placeholder": not any(t in ex.lower() for t in ("todo", "xxx", "lorem", "placeholder", "http")),
            "register_valid": r.get("register") in {"neutral", "informal", "formal", "academic"},
            "case_consistent": not re.search(r"\b[a-z][a-z'’]*'s\s+Day\b", str(r.get("collocation", ""))),
        }
        review_rows.append({"word": word, "collocation": r["collocation"], "checks": checks, "pass": all(checks.values())})
    review_fail = [r for r in review_rows if not r["pass"]]
    review = {
        "version": __version__,
        "kind": "ai_simulated_teacher_review",
        "reviewer": "AI self-review with deterministic rubric (simulated teacher; not a human)",
        "synthetic": True,
        "human_review": False,
        "population": len(usage),
        "sample_size": len(review_rows),
        "sampling": "full population (all 1,311 usage notes), deterministic rubric",
        "rubric": [
            "搭配按词边界包含词头", "中文搭配释义含汉字", "中文 L1 负迁移提示含汉字",
            "grade_band 不低于词头学段", "词性为受控简写", "例句包含词头或常见屈折",
            "例句首字母大写且以句末标点结尾", "例句 4–20 词", "无占位符或网址", "语域合法", "节日专名大小写一致",
        ],
        "passed": len(review_rows) - len(review_fail),
        "failed": len(review_fail),
        "failures": review_fail[:30],
        "note": "仅为 AI 模拟规则审校，不替代真人教师逐条审读；不构成外部效度或法律意见。",
    }

    report = {
        "version": __version__,
        "audit_scope": "full v1.52-v1.62 usage layer (all rows)",
        "usage_layer": {
            "notes": len(usage),
            "words_covered": len(usage_words),
            "distinct_word_collocation_keys": len(set(keys)),
            "duplicate_keys": dup_keys,
            "usage_words_outside_lexicon": outside_lexicon,
            "by_grade_band": summary["by_grade_band"],
            "by_register": summary["by_register"],
            "by_pos_canonical": summary["by_pos_canonical"],
            "validation_issues": issues,
            "boundary_bad_n": len(boundary_bad),
            "example_missing_head_n": len(example_missing),
            "grade_below_head_n": len(grade_bad),
            "grade_below_head_examples": grade_bad[:20],
            "noncanonical_pos_n": len(pos_bad),
            "case_issue_n": len(case_bad),
            "duplicate_examples": duplicate_examples,
            "example_len_min": min(lengths),
            "example_len_max": max(lengths),
        },
        "coverage_sla": {"tiers": tiers, "all_met": all(t["met"] for t in tiers.values())},
        "provenance": summary["provenance"],
        "ai_simulated_review": {k: v for k, v in review.items() if k != "failures"},
        "files": {
            "data/cijie_usage_notes.tsv": _sha(ROOT / "data" / "cijie_usage_notes.tsv"),
            "src/cijie/data/cijie_usage_notes.tsv": _sha(ROOT / "src" / "cijie" / "data" / "cijie_usage_notes.tsv"),
            "data/cijie_lexicon.tsv": _sha(ROOT / "data" / "cijie_lexicon.tsv"),
        },
        "passed": (
            len(usage) == len(USAGE_NOTES) == EXPECTED_ROWS
            and len(usage_words) == EXPECTED_WORDS
            and not issues and not duplicate_examples and not dup_keys and not outside_lexicon
            and not boundary_bad and not example_missing and not grade_bad and not pos_bad and not case_bad
            and summary["provenance"]["synthetic"] is True
            and summary["provenance"]["human_review"] is False
            and all(t["met"] for t in tiers.values())
            and review["failed"] == 0
        ),
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    REVIEW_OUT.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({
        "version": __version__, "passed": report["passed"], "notes": len(usage), "words": len(usage_words),
        "tiers": {k: v["ratio"] for k, v in tiers.items()},
        "validation_issues": len(issues), "duplicate_examples": len(duplicate_examples),
        "grade_below_head": len(grade_bad), "noncanonical_pos": len(pos_bad),
        "review_sample": review["sample_size"], "review_failed": review["failed"], "out": str(OUT),
    }, ensure_ascii=False))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
