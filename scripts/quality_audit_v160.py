"""v1.60 全量内容与台账审计：核心内容 15,753/15,753 覆盖、例句唯一性、来源台账与 AI 模拟审校抽样。"""

from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from cijie.core_content import CORE_BY_WORD, CORE_ENTRIES

AUDIT_VERSION = "1.60.0"
from cijie.core_content_v160 import CORE_V160_ENTRIES

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "v1.18" / "quality_audit_v160.json"
REVIEW_OUT = ROOT / "reports" / "v1.18" / "ai_simulated_review_v160.json"


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    lexicon = _rows(ROOT / "data" / "cijie_lexicon.tsv")
    provenance = _rows(ROOT / "data" / "cijie_core_provenance.tsv")
    words = {r["word"] for r in lexicon}
    new_words = {e["word"] for e in CORE_V160_ENTRIES}

    band_counts = Counter(r["grade_band"] for r in lexicon)
    band_covered = Counter(CORE_BY_WORD[w]["grade_band"] for w in words & set(CORE_BY_WORD))
    coverage_by_band = {
        b: round(band_covered[b] / band_counts[b], 6) if band_counts[b] else None
        for b in sorted(band_counts)
    }
    missing = sorted(words - set(CORE_BY_WORD))
    extra = sorted(set(CORE_BY_WORD) - words)
    example_words_missing = sorted(e["word"] for e in CORE_ENTRIES if e["word"].lower() not in e["example_original"].lower())
    examples = Counter(e["example_original"].strip().lower() for e in CORE_ENTRIES)
    duplicate_examples = sorted(k for k, v in examples.items() if v > 1)
    lengths = [len(e["example_original"].split()) for e in CORE_ENTRIES]
    no_cjk = sorted(e["word"] for e in CORE_ENTRIES if not re.search(r"[\u4e00-\u9fff]", e["meaning_zh"]))
    new_latin = sorted(e["word"] for e in CORE_V160_ENTRIES if re.search(r"[A-Za-z]", e["meaning_zh"]))
    new_bad_len = sorted(e["word"] for e in CORE_V160_ENTRIES if not (5 <= len(e["example_original"].split()) <= 12))
    new_missing_word = sorted(e["word"] for e in CORE_V160_ENTRIES if e["word"].lower() not in e["example_original"].lower())

    prov_words = {r["word"] for r in provenance}
    new_prov = [r for r in provenance if r["word"] in new_words]
    provenance_issues = {
        "rows": len(provenance),
        "missing_words": sorted(words - prov_words)[:20],
        "extra_words": sorted(prov_words - words)[:20],
        "new_rows": len(new_prov),
        "new_batch_versions": dict(sorted(Counter(r["batch_version"] for r in new_prov).items())),
        "non_synthetic": sum(1 for r in provenance if r.get("ai_assisted") != "true"),
        "human_reviewed_claims": sum(1 for r in provenance if r.get("human_review") != "false"),
    }

    # 确定性抽样 384 条新增条目（约 95% 置信度、±5% 边际误差的保守样本量），执行可复核评分规则。
    # 这是 AI 规则自检/模拟审校，不是真人教师评审。
    sample = sorted(CORE_V160_ENTRIES, key=lambda e: hashlib.sha256(e["word"].encode()).hexdigest())[:384]
    review_rows = []
    for e in sample:
        checks = {
            "meaning_has_cjk": bool(re.search(r"[\u4e00-\u9fff]", e["meaning_zh"])),
            "meaning_no_latin": not bool(re.search(r"[A-Za-z]", e["meaning_zh"])),
            "example_contains_word": e["word"].lower() in e["example_original"].lower(),
            "example_len_5_12": 5 <= len(e["example_original"].split()) <= 12,
            "example_has_no_placeholder": not any(t in e["example_original"].lower() for t in ("todo", "xxx", "lorem", "placeholder")),
        }
        review_rows.append({"word": e["word"], "meaning_zh": e["meaning_zh"], "example_original": e["example_original"], "checks": checks, "pass": all(checks.values())})
    review_fail = [r for r in review_rows if not r["pass"]]
    review = {
        "version": AUDIT_VERSION,
        "kind": "ai_simulated_teacher_review",
        "reviewer": "AI self-review with deterministic rubric (simulated teacher)",
        "synthetic": True,
        "human_review": False,
        "sampling": "deterministic SHA-256 ordering, first 384 of 1,846 new entries",
        "population": len(CORE_V160_ENTRIES),
        "sample_size": len(sample),
        "rubric": ["中文释义含汉字", "新增释义不含拉丁字母", "例句包含词头（不区分大小写）", "例句 5–12 词", "无占位符"],
        "passed": len(sample) - len(review_fail),
        "failed": len(review_fail),
        "failures": review_fail[:20],
        "note": "仅为合成规则审校，不替代真人教师逐条审读；不构成效度或法律意见。",
    }

    report = {
        "version": AUDIT_VERSION,
        "core": {
            "entries": len(CORE_ENTRIES),
            "unique_words": len(CORE_BY_WORD),
            "missing": len(missing),
            "extra": len(extra),
            "band_counts": dict(sorted(band_counts.items())),
            "coverage_by_band": coverage_by_band,
            "new_entries": len(CORE_V160_ENTRIES),
            "new_unique": len(new_words),
            "new_missing_word_in_example": new_missing_word,
            "new_latin_meanings": new_latin,
            "new_bad_length": new_bad_len,
            "examples_missing_word_all": example_words_missing,
            "duplicate_examples": duplicate_examples,
            "example_len_min": min(lengths),
            "example_len_max": max(lengths),
            "no_cjk_meanings": no_cjk,
        },
        "provenance": provenance_issues,
        "ai_simulated_review": {k: v for k, v in review.items() if k != "failures"},
        "files": {
            "data/cijie_core_content.tsv": _sha(ROOT / "data" / "cijie_core_content.tsv"),
            "data/cijie_core_provenance.tsv": _sha(ROOT / "data" / "cijie_core_provenance.tsv"),
            "data/cijie_lexicon.tsv": _sha(ROOT / "data" / "cijie_lexicon.tsv"),
        },
        "passed": (
            len(CORE_ENTRIES) == len(lexicon) == 15753
            and not missing and not extra
            and all(v == 1.0 for v in coverage_by_band.values())
            and not new_missing_word and not new_latin and not new_bad_len
            and not example_words_missing and not duplicate_examples
            and not no_cjk
            and provenance_issues["rows"] == 15753
            and not provenance_issues["missing_words"] and not provenance_issues["extra_words"]
            and provenance_issues["new_rows"] == 1846
            and provenance_issues["non_synthetic"] == 0 and provenance_issues["human_reviewed_claims"] == 0
            and review["failed"] == 0
        ),
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    REVIEW_OUT.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({
        "version": AUDIT_VERSION, "passed": report["passed"], "core_entries": len(CORE_ENTRIES),
        "missing": len(missing), "coverage_by_band": coverage_by_band,
        "duplicate_examples": len(duplicate_examples), "new_entries": len(CORE_V160_ENTRIES),
        "provenance_rows": len(provenance), "review_sample": review["sample_size"], "review_failed": review["failed"],
        "out": str(OUT),
    }, ensure_ascii=False))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())