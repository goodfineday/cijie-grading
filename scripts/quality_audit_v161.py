"""v1.61 全量用法易错层审计：1,311 条 / 1,079 词、高频覆盖 SLA、规则校验与 AI 模拟审校。"""

from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from cijie import __version__
from cijie.usage_notes import USAGE_NOTES, usage_note_summary, validate_usage_notes
from cijie.usage_notes_v161 import USAGE_V161_ROWS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "v1.18" / "quality_audit_v161.json"
REVIEW_OUT = ROOT / "reports" / "v1.18" / "ai_simulated_review_v161.json"
TIER_SLA = {"top_500": 0.90, "top_1000": 0.70, "top_2000": 0.50, "top_3000": 0.35}


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    lexicon = _rows(ROOT / "data" / "cijie_lexicon.tsv")
    usage = _rows(ROOT / "data" / "cijie_usage_notes.tsv")
    lex_words = {r["word"].lower() for r in lexicon}
    usage_words = {r["word"].lower() for r in usage if r.get("word")}
    new_words = {str(r.get("word") or "").strip().lower() for r in USAGE_V161_ROWS}

    ranked = sorted(lexicon, key=lambda r: float(r.get("zipf") or 0), reverse=True)
    tiers = {}
    for name, n in (("top_500", 500), ("top_1000", 1000), ("top_2000", 2000), ("top_3000", 3000)):
        hits = sum(1 for r in ranked[:n] if r["word"].lower() in usage_words)
        tiers[name] = {"n": n, "covered": hits, "ratio": round(hits / n, 4), "sla": TIER_SLA[name], "met": hits / n >= TIER_SLA[name]}

    issues = validate_usage_notes(USAGE_NOTES)
    examples = Counter(r["example_original"].strip().lower() for r in usage)
    duplicate_examples = sorted(k for k, v in examples.items() if v > 1)
    lengths = [len(r["example_original"].split()) for r in usage if r.get("example_original")]
    new_rows = [r for r in usage if r["word"].lower() in new_words]
    new_keys = {(str(r.get("word") or "").strip().lower(), str(r.get("collocation") or "").strip().lower()) for r in USAGE_V161_ROWS}
    tsv_keys = {(r["word"].lower(), r["collocation"].lower()) for r in usage}
    missing_new_keys = sorted(new_keys - tsv_keys)
    new_outside_lexicon = sorted(new_words - lex_words)
    new_missing_fields = sorted(
        w for w in new_words
        if not all((r.get(field) or "").strip() for r in new_rows if r["word"].lower() == w for field in ("pos", "collocation", "collocation_zh", "l1_pitfall_zh", "register", "grade_band", "example_original"))
    )
    summary = usage_note_summary()

    sample = sorted(USAGE_V161_ROWS, key=lambda r: hashlib.sha256(str(r.get("word", "")).encode()).hexdigest())[:240]
    review_rows = []
    for r in sample:
        ex = str(r.get("example_original") or "").strip()
        checks = {
            "collocation_contains_word": str(r.get("word", "")).lower() in str(r.get("collocation", "")).lower(),
            "collocation_zh_has_cjk": bool(re.search(r"[\u4e00-\u9fff]", str(r.get("collocation_zh", "")))),
            "pitfall_has_cjk": bool(re.search(r"[\u4e00-\u9fff]", str(r.get("l1_pitfall_zh", "")))),
            "example_shape": bool(ex) and ex[0].isupper() and ex[-1] in ".!?",
            "example_len_4_20": 4 <= len(ex.split()) <= 20,
            "example_no_placeholder": not any(t in ex.lower() for t in ("todo", "xxx", "lorem", "placeholder", "http")),
            "register_valid": r.get("register") in {"neutral", "informal", "formal", "academic"},
        }
        review_rows.append({"word": r["word"], "collocation": r["collocation"], "checks": checks, "pass": all(checks.values())})
    review_fail = [r for r in review_rows if not r["pass"]]
    review = {
        "version": __version__,
        "kind": "ai_simulated_teacher_review",
        "reviewer": "AI self-review with deterministic rubric (simulated teacher)",
        "synthetic": True,
        "human_review": False,
        "sampling": "deterministic SHA-256 ordering, first 240 of 553 new v1.61 usage entries",
        "population": len(USAGE_V161_ROWS),
        "sample_size": len(sample),
        "rubric": ["搭配包含词头", "中文搭配释义含汉字", "中文 L1 负迁移提示含汉字", "例句首字母大写且以句末标点结尾", "例句 4–20 词", "无占位符或网址", "语域合法"],
        "passed": len(sample) - len(review_fail),
        "failed": len(review_fail),
        "failures": review_fail[:20],
        "note": "仅为 AI 模拟规则审校，不替代真人教师逐条审读；不构成效度或法律意见。",
    }

    report = {
        "version": __version__,
        "usage_layer": {
            "notes": len(USAGE_NOTES),
            "words_covered": summary["words_covered"],
            "new_notes": len(USAGE_V161_ROWS),
            "new_unique_words": len(new_words),
            "new_overlap_with_old_words": len(new_words & (usage_words - new_words)),
            "missing_new_keys_in_tsv": missing_new_keys,
            "new_words_outside_lexicon": new_outside_lexicon,
            "new_missing_fields": new_missing_fields,
            "by_grade_band": summary["by_grade_band"],
            "by_register": summary["by_register"],
            "validation_issues": issues,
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
            len(USAGE_NOTES) == len(usage) == 1311
            and summary["words_covered"] == 1079
            and len(USAGE_V161_ROWS) == 553 and len(new_words) == 553
            and not missing_new_keys and not new_outside_lexicon and not new_missing_fields
            and not issues and not duplicate_examples
            and all(t["met"] for t in tiers.values())
            and review["failed"] == 0
        ),
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    REVIEW_OUT.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({
        "version": __version__, "passed": report["passed"], "notes": len(USAGE_NOTES),
        "words": summary["words_covered"], "new_notes": len(USAGE_V161_ROWS),
        "tiers": {k: v["ratio"] for k, v in tiers.items()},
        "validation_issues": len(issues), "duplicate_examples": len(duplicate_examples),
        "review_sample": review["sample_size"], "review_failed": review["failed"], "out": str(OUT),
    }, ensure_ascii=False))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
