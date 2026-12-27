"""v1.74 例句中文译文全量审计与 AI 模拟教师审校（15,753 核心 + 3,085 用法 + 4,153 义项/短语）。

审计口径：
- 核心层 data/cijie_core_content.tsv：每条必须有 example_original 与 example_zh，译文含汉字、无占位符、与英文句在数字/长度上基本对应；
- 用法层 data/cijie_usage_notes.tsv：每条必须有 example_original 与 example_zh，字段齐全、例句含词头或常见屈折；
- 义项/短语层 data/cijie_senses_phrases.tsv：每条必须有 example_zh，译文含汉字、长度比合理；
- 原创性：译文全部为本项目 AI 原创（synthetic=true / human_review=false），不接外部机翻；
- AI 模拟教师审校使用确定性规则，不冒充真人。
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from cijie import __version__
from cijie.usage_notes import USAGE_NOTES, contains_head_word, validate_usage_notes

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "v1.18" / "quality_audit_v174.json"
REVIEW_OUT = ROOT / "reports" / "v1.18" / "ai_simulated_review_v174.json"
EXPECTED_CORE = 15753
EXPECTED_USAGE = 3085
EXPECTED_SENSES = 4284

CJK_RE = re.compile(r"[\u4e00-\u9fff]")
PLACEHOLDER = ("todo", "xxx", "lorem", "placeholder", "http")
NUM_RE = re.compile(r"\d+")
CN_NUM_RE = re.compile(r"[零一二三四五六七八九十百千万亿两]+")
EN_NUM_WORDS = {"zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety", "hundred", "thousand", "million", "billion", "half", "quarter", "dozen"}


def _shape_ok(ex: str) -> bool:
    if not ex:
        return False
    first_ok = ex[0].isupper() or ex[0] in "\"'\u201c\u2018([" 
    last_ok = ex[-1] in ".!?\"\u201d\u2019')\u2026"
    return first_ok and last_ok


def _numbers_ok(ex: str, zh: str) -> bool:
    en_nums = NUM_RE.findall(ex)
    zh_nums = NUM_RE.findall(zh)
    if en_nums and zh_nums:
        return sorted(en_nums) == sorted(zh_nums)
    if en_nums and not zh_nums:
        return bool(CN_NUM_RE.search(zh)) or bool(EN_NUM_WORDS & set(re.findall(r"[a-z]+", zh.lower())))
    if zh_nums and not en_nums:
        return bool(EN_NUM_WORDS & set(re.findall(r"[a-z]+", ex.lower())))
    return True


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _ratio(a: int, b: int) -> float:
    return round(a / b, 4) if b else 0.0


def _core_checks(r: dict[str, str]) -> dict[str, bool]:
    ex = (r.get("example_original") or "").strip()
    zh = (r.get("example_zh") or "").strip()
    w = (r.get("word") or "").strip().lower()
    zh_len = len(CJK_RE.findall(zh))
    en_len = len(re.findall(r"[A-Za-z]+(?:'[a-z]+)?", ex))
    checks = {
        "example_present": bool(ex),
        "example_shape": _shape_ok(ex),
        "example_len_3_28": 3 <= en_len <= 28,
        "translation_present": bool(zh),
        "translation_has_cjk": bool(CJK_RE.search(zh)),
        "translation_no_ascii_only": not (zh and not CJK_RE.search(zh)),
        "translation_len_ratio_ok": 0.4 <= (zh_len / en_len) <= 4.0 if en_len else False,
        "translation_no_placeholder": not any(t in zh.lower() for t in PLACEHOLDER),
        "numbers_match": _numbers_ok(ex, zh),
        "no_replacement_char": "\ufffd" not in zh and "\ufffd" not in ex,
    }
    if w:
        checks["head_word_or_inflection"] = contains_head_word(ex, w)
    return checks


def _usage_checks(r: dict[str, str]) -> dict[str, bool]:
    ex = (r.get("example_original") or "").strip()
    zh = (r.get("example_zh") or "").strip()
    w = (r.get("word") or "").strip().lower()
    zh_len = len(CJK_RE.findall(zh))
    en_len = len(re.findall(r"[A-Za-z]+(?:'[a-z]+)?", ex))
    checks = {
        "example_present": bool(ex),
        "example_shape": _shape_ok(ex),
        "example_len_4_20": 4 <= en_len <= 20,
        "head_word_or_inflection": contains_head_word(ex, w) if w else False,
        "translation_present": bool(zh),
        "translation_has_cjk": bool(CJK_RE.search(zh)),
        "translation_len_ratio_ok": 0.4 <= (zh_len / en_len) <= 4.0 if en_len else False,
        "translation_no_placeholder": not any(t in zh.lower() for t in PLACEHOLDER),
        "numbers_match": _numbers_ok(ex, zh),
        "no_replacement_char": "\ufffd" not in zh and "\ufffd" not in ex,
    }
    return checks


def _sense_checks(r: dict[str, str]) -> dict[str, bool]:
    ex = (r.get("example_original") or "").strip()
    zh = (r.get("example_zh") or "").strip()
    zh_len = len(CJK_RE.findall(zh))
    en_len = len(re.findall(r"[A-Za-z]+(?:'[a-z]+)?", ex))
    return {
        "example_present": bool(ex),
        "example_shape": _shape_ok(ex),
        "translation_present": bool(zh),
        "translation_has_cjk": bool(CJK_RE.search(zh)),
        "translation_len_ratio_ok": 0.4 <= (zh_len / en_len) <= 4.0 if en_len else False,
        "translation_no_placeholder": not any(t in zh.lower() for t in PLACEHOLDER),
        "no_replacement_char": "\ufffd" not in zh and "\ufffd" not in ex,
    }


def main() -> int:
    core = _rows(ROOT / "data" / "cijie_core_content.tsv")
    usage = _rows(ROOT / "data" / "cijie_usage_notes.tsv")
    senses = _rows(ROOT / "data" / "cijie_senses_phrases.tsv")
    lex = _rows(ROOT / "data" / "cijie_lexicon.tsv")

    core_review = []
    for r in core:
        checks = _core_checks(r)
        core_review.append({"word": r.get("word", ""), "checks": checks, "pass": all(checks.values())})
    usage_review = []
    for r in usage:
        checks = _usage_checks(r)
        usage_review.append({"word": r.get("word", ""), "collocation": r.get("collocation", ""), "checks": checks, "pass": all(checks.values())})

    sense_review = []
    for r in senses:
        checks = _sense_checks(r)
        sense_id = r.get("id") or (r.get("word", "") + "|" + r.get("kind", ""))
        sense_review.append({"id": sense_id, "checks": checks, "pass": all(checks.values())})
    sense_fail = [x for x in sense_review if not x["pass"]]
    sense_fail_by_check = Counter(k for x in sense_fail for k, v in x["checks"].items() if not v)

    core_fail = [x for x in core_review if not x["pass"]]
    usage_fail = [x for x in usage_review if not x["pass"]]
    core_fail_by_check = Counter(k for x in core_fail for k, v in x["checks"].items() if not v)
    usage_fail_by_check = Counter(k for x in usage_fail for k, v in x["checks"].items() if not v)

    core_zh = [(r.get("example_zh") or "").strip() for r in core]
    usage_zh = [(r.get("example_zh") or "").strip() for r in usage]
    core_ex = [(r.get("example_original") or "").strip() for r in core]
    usage_ex = [(r.get("example_original") or "").strip() for r in usage]

    core_missing_zh = [r.get("word", "") for r in core if not (r.get("example_zh") or "").strip()]
    usage_missing_zh = [r.get("word", "") for r in usage if not (r.get("example_zh") or "").strip()]
    core_missing_ex = [r.get("word", "") for r in core if not (r.get("example_original") or "").strip()]
    usage_missing_ex = [r.get("word", "") for r in usage if not (r.get("example_original") or "").strip()]

    dup_core_zh = sorted(k for k, v in Counter(core_zh).items() if v > 1)
    dup_usage_zh = sorted(k for k, v in Counter(usage_zh).items() if v > 1)
    dup_core_ex = sorted(k for k, v in Counter(core_ex).items() if v > 1)
    dup_usage_ex = sorted(k for k, v in Counter(usage_ex).items() if v > 1)

    # 纯 ASCII 残余（仅统计，供人工查看；元语言示例属可接受）
    ascii_only_core = [r.get("word", "") for r, z in zip(core, core_zh) if z and not CJK_RE.search(z)]
    ascii_only_usage = [r.get("word", "") for r, z in zip(usage, usage_zh) if z and not CJK_RE.search(z)]

    # 译文长度统计
    core_ratio = [len(CJK_RE.findall(z)) / max(1, len(re.findall(r"[A-Za-z]+(?:'[a-z]+)?", e))) for e, z in zip(core_ex, core_zh) if z]
    usage_ratio = [len(CJK_RE.findall(z)) / max(1, len(re.findall(r"[A-Za-z]+(?:'[a-z]+)?", e))) for e, z in zip(usage_ex, usage_zh) if z]

    # 重复译文是否属于同形短句（如“是的。”）——单列说明，不视为错误
    short_dup_core = [z for z in dup_core_zh if len(z) <= 8]
    long_dup_core = [z for z in dup_core_zh if len(z) > 8]

    usage_issues = validate_usage_notes(USAGE_NOTES, lexicon_grades={r["word"].strip().lower(): r["grade_band"].strip().upper() for r in lex if r.get("word")})

    review = {
        "version": __version__,
        "kind": "ai_simulated_teacher_review",
        "reviewer": "AI self-review with deterministic rubric (simulated teacher; not a human)",
        "synthetic": True,
        "human_review": False,
        "population": len(core) + len(usage) + len(senses),
        "sample_size": len(core_review) + len(usage_review) + len(sense_review),
        "sampling": f"full population ({len(core):,} core + {len(usage):,} usage + {len(senses):,} sense/phrase rows), deterministic rubric",
        "core": {"population": len(core), "sample_size": len(core_review), "passed": len(core_review) - len(core_fail), "failed": len(core_fail), "failure_by_check": dict(core_fail_by_check), "failures_sample": [{"word": x["word"], "failed": [k for k, v in x["checks"].items() if not v]} for x in core_fail[:30]]},
        "usage": {"population": len(usage), "sample_size": len(usage_review), "passed": len(usage_review) - len(usage_fail), "failed": len(usage_fail), "failure_by_check": dict(usage_fail_by_check), "failures_sample": [{"word": x["word"], "collocation": x["collocation"], "failed": [k for k, v in x["checks"].items() if not v]} for x in usage_fail[:30]]},
        "senses_phrases": {"population": len(senses), "sample_size": len(sense_review), "passed": len(sense_review) - len(sense_fail), "failed": len(sense_fail), "failure_by_check": dict(sense_fail_by_check), "failures_sample": [{"id": x["id"], "failed": [k for k, v in x["checks"].items() if not v]} for x in sense_fail[:30]]},
        "rubric": [
            "英文例句存在、首字母大写、以句末标点结尾、词数在合理区间",
            "英文例句包含词头或常见屈折",
            "中文译文存在且含汉字、无占位符、无替换字符",
            "中文译文与英文句长度比在 0.4–4.0（汉字数/英文词数）",
            "数字信息在中英文句中一致",
            "用法例句包含词头或常见屈折且 4–20 词",
        ],
        "note": "仅为 AI 模拟规则审校，不替代真人教师逐条审读；不构成外部效度或法律意见。译文与英文例句均为本项目原创合成内容（synthetic=true / human_review=false）。",
    }

    report = {
        "version": __version__,
        "audit_scope": "full v1.74 core + usage + senses/phrases example Chinese translations (all rows)",
        "core_layer": {
            "entries": len(core),
            "unique_words": len({r.get("word", "").lower() for r in core}),
            "with_example_original": len(core) - len(core_missing_ex),
            "with_example_zh": len(core) - len(core_missing_zh),
            "translation_coverage": _ratio(len(core) - len(core_missing_zh), len(core)),
            "missing_example_original": core_missing_ex[:20],
            "missing_example_zh": core_missing_zh[:20],
            "duplicate_examples_n": len(dup_core_ex),
            "duplicate_zh_n": len(dup_core_zh),
            "duplicate_zh_short_n": len(short_dup_core),
            "duplicate_zh_long_n": len(long_dup_core),
            "duplicate_zh_long_sample": long_dup_core[:20],
            "unicode_ratio_min": round(min(core_ratio), 4) if core_ratio else 0.0,
            "unicode_ratio_max": round(max(core_ratio), 4) if core_ratio else 0.0,
            "unicode_ratio_mean": round(sum(core_ratio) / len(core_ratio), 4) if core_ratio else 0.0,
            "checks_passed": len(core_review) - len(core_fail),
            "checks_failed": len(core_fail),
            "failure_by_check": dict(core_fail_by_check),
            "failures_sample": [{"word": x["word"], "failed": [k for k, v in x["checks"].items() if not v]} for x in core_fail[:30]],
        },
        "usage_layer": {
            "notes": len(usage),
            "words_covered": len({r.get("word", "").lower() for r in usage}),
            "with_example_original": len(usage) - len(usage_missing_ex),
            "with_example_zh": len(usage) - len(usage_missing_zh),
            "translation_coverage": _ratio(len(usage) - len(usage_missing_zh), len(usage)),
            "missing_example_original": usage_missing_ex[:20],
            "missing_example_zh": usage_missing_zh[:20],
            "duplicate_examples_n": len(dup_usage_ex),
            "duplicate_zh_n": len(dup_usage_zh),
            "duplicate_zh_sample": dup_usage_zh[:20],
            "unicode_ratio_min": round(min(usage_ratio), 4) if usage_ratio else 0.0,
            "unicode_ratio_max": round(max(usage_ratio), 4) if usage_ratio else 0.0,
            "unicode_ratio_mean": round(sum(usage_ratio) / len(usage_ratio), 4) if usage_ratio else 0.0,
            "validation_issues": usage_issues,
            "checks_passed": len(usage_review) - len(usage_fail),
            "checks_failed": len(usage_fail),
            "failure_by_check": dict(usage_fail_by_check),
            "failures_sample": [{"word": x["word"], "collocation": x["collocation"], "failed": [k for k, v in x["checks"].items() if not v]} for x in usage_fail[:30]],
        },
        "senses_phrases_layer": {
            "entries": len(senses),
            "with_example_zh": sum(1 for r in senses if (r.get("example_zh") or "").strip()),
            "unique_zh": len({(r.get("example_zh") or "").strip() for r in senses}),
            "checks_passed": len(sense_review) - len(sense_fail),
            "checks_failed": len(sense_fail),
            "failure_by_check": dict(sense_fail_by_check),
            "failures_sample": [{"id": x["id"], "failed": [k for k, v in x["checks"].items() if not v]} for x in sense_fail[:30]],
        },
        "provenance": {
            "origin": "cijie_original_synthetic_v1.74",
            "translator": "CiJie original AI-authored translations (no external machine-translation API)",
            "synthetic": True,
            "human_review": False,
            "license": "CiJie Original Content License 1.0",
        },
        "ai_simulated_review": {k: v for k, v in review.items() if k not in ("core", "usage")},
        "ai_simulated_review_core": review["core"],
        "ai_simulated_review_usage": review["usage"],
        "ai_simulated_review_senses_phrases": review["senses_phrases"],
        "files": {
            "data/cijie_core_content.tsv": _sha(ROOT / "data" / "cijie_core_content.tsv"),
            "data/cijie_usage_notes.tsv": _sha(ROOT / "data" / "cijie_usage_notes.tsv"),
            "src/cijie/data/cijie_example_zh.tsv": _sha(ROOT / "src" / "cijie" / "data" / "cijie_example_zh.tsv"),
        },
        "passed": (
            len(core) == EXPECTED_CORE
            and len(usage) == EXPECTED_USAGE
            and len(senses) == EXPECTED_SENSES
            and len(usage) == EXPECTED_USAGE
            and len(senses) == EXPECTED_SENSES
            and not core_missing_zh and not core_missing_ex
            and not usage_missing_zh and not usage_missing_ex
            and not core_fail and not usage_fail and not sense_fail
            and not usage_issues
            and len(dup_core_ex) == 0
            and len(dup_usage_ex) == 0
            and len(dup_core_zh) == 0
            and len(dup_usage_zh) == 0
        ),
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    REVIEW_OUT.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({
        "version": __version__, "passed": report["passed"],
        "core": {"n": len(core), "with_zh": report["core_layer"]["with_example_zh"], "failed": len(core_fail), "fail_by_check": dict(core_fail_by_check), "dup_ex": len(dup_core_ex), "dup_zh": len(dup_core_zh), "ratio_mean": report["core_layer"]["unicode_ratio_mean"]},
        "usage": {"n": len(usage), "with_zh": report["usage_layer"]["with_example_zh"], "failed": len(usage_fail), "fail_by_check": dict(usage_fail_by_check), "dup_ex": len(dup_usage_ex), "dup_zh": len(dup_usage_zh), "ratio_mean": report["usage_layer"]["unicode_ratio_mean"]},
        "out": str(OUT),
    }, ensure_ascii=False))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())



