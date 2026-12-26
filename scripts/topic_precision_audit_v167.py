"""v1.67 话题索引精度与覆盖审计（含 v1.66 金标准与 v1.67 新增补标回归样本）。"""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOPIC = ROOT / "data" / "cijie_word_topics.tsv"
LEX = ROOT / "data" / "cijie_lexicon.tsv"
GOLD = ROOT / "data" / "cijie_topic_gold_v165.tsv"
REPORT = ROOT / "reports" / "v1.18" / "topic_precision_v167.json"
FUNC = {"prep", "pron", "conj", "det", "art", "aux", "modal", "interj"}
TOPIC_ORDER = ["self_family", "school_learning", "language_media", "food_health", "body_sports",
               "emotion_character", "animals_plants", "nature_weather", "home_living",
               "clothing_shopping", "travel_transport", "time_calendar", "science_math_tech",
               "art_music", "society_business", "culture_history", "geography_places",
               "academic_inquiry"]


def main() -> int:
    lex = list(csv.DictReader(LEX.open(encoding="utf-8-sig", newline=""), delimiter="\t"))
    per: dict[str, list[str]] = {}
    for r in csv.DictReader(TOPIC.open(encoding="utf-8-sig", newline=""), delimiter="\t"):
        per.setdefault(r["word"].lower(), []).append(r["topic"])

    by_grade = Counter()
    tagged_by_grade = Counter()
    content_total = 0
    content_tagged = 0
    for r in lex:
        w = r["word"].lower()
        g = r["grade_band"]
        by_grade[g] += 1
        if per.get(w):
            tagged_by_grade[g] += 1
        pos = (r.get("pos") or "").split("/")[0]
        if pos not in FUNC and pos != "num":
            content_total += 1
            if per.get(w):
                content_tagged += 1

    gold_rows = list(csv.DictReader(GOLD.open(encoding="utf-8-sig", newline=""), delimiter="\t"))
    # v1.67：AI 模拟教师构造的补标回归样本（正例要求精确匹配，负例要求保持无标签）
    extra_gold = [
        ("alligator", "animals_plants"), ("albatross", "animals_plants"), ("appendicitis", "food_health"),
        ("bradycardia", "food_health"), ("chromosome", "science_math_tech"), ("anemia", "food_health"),
        ("defendant", "society_business"), ("parole", "society_business"), ("iguana", "animals_plants"),
        ("loquat", "food_health"), ("acoustic", "science_math_tech"), ("acoustics", "science_math_tech"),
    ]
    for w, topic in extra_gold:
        gold_rows.append({"word": w, "expected_primary": "", "expected_exact": topic})
    extra_negative = ["burrito", "paella", "paneer", "chronic", "feud", "gantry", "command", "disunite", "disunited"]
    for w in extra_negative:
        gold_rows.append({"word": w, "expected_primary": "", "expected_exact": ""})
    mismatches = []
    primary_hits = primary_total = 0
    neg_hits = neg_total = 0
    fix_hits = fix_total = 0
    for r in gold_rows:
        w = r["word"].strip().lower()
        pred = per.get(w, [])
        exp_primary = r["expected_primary"].strip()
        exp_exact = r["expected_exact"].strip()
        if exp_exact:
            fix_total += 1
            exp_list = [x for x in exp_exact.split(",") if x]
            if sorted(pred) == sorted(exp_list):
                fix_hits += 1
            else:
                mismatches.append({"word": w, "expected": exp_list, "predicted": pred, "kind": "exact"})
        elif exp_primary:
            primary_total += 1
            if exp_primary in pred:
                primary_hits += 1
            else:
                mismatches.append({"word": w, "expected_primary": exp_primary, "predicted": pred, "kind": "primary"})
        else:
            neg_total += 1
            if not pred:
                neg_hits += 1
            else:
                mismatches.append({"word": w, "expected": [], "predicted": pred, "kind": "negative"})

    total = len(per)
    tagged = total
    report = {
        "version": "1.67.0",
        "lexicon_words": len(lex),
        "tagged_words": tagged,
        "coverage_all_words": round(tagged / len(lex), 4),
        "content_words": content_total,
        "content_words_tagged": content_tagged,
        "coverage_content_words": round(content_tagged / content_total, 4) if content_total else 0.0,
        "word_topic_rows": sum(len(v) for v in per.values()),
        "multi_topic_words": sum(1 for v in per.values() if len(v) > 1),
        "tagged_by_grade": {g: {"tagged": tagged_by_grade[g], "total": by_grade[g], "coverage": round(tagged_by_grade[g] / by_grade[g], 4)} for g in sorted(by_grade)},
        "topic_counts": {t: sum(1 for v in per.values() if t in v) for t in TOPIC_ORDER},
        "gold_sample": {
            "rows": len(gold_rows),
            "primary_present_accuracy": round(primary_hits / primary_total, 4) if primary_total else None,
            "primary_n": primary_total,
            "negative_specificity": round(neg_hits / neg_total, 4) if neg_total else None,
            "negative_n": neg_total,
            "override_exact_accuracy": round(fix_hits / fix_total, 4) if fix_total else None,
            "override_n": fix_total,
            "mismatches": mismatches,
            "label_origin": "ai_simulated_teacher",
            "synthetic": True,
            "human_review": False,
            "caveat": "金标准样本由 AI 模拟教师构造，用于规则回归与明显错误排查，不替代真人双盲标注，也不构成全库精确率/召回率估计。",
        },
        "note": "覆盖率按全词表与内容词（剔除功能词/数词）两种口径报告；大量未标注词为通用词、功能词或低频派生词，属设计允许的无话题词。",
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k not in ("tagged_by_grade", "topic_counts", "gold_sample")}, ensure_ascii=False, indent=2))
    print("gold", {k: v for k, v in report["gold_sample"].items() if k != "mismatches"})
    for m in mismatches:
        print("MISMATCH", m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
