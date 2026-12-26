"""生成 v1.40 原创课程话题索引（data/cijie_word_topics.tsv）。

用法：python scripts/build_topic_index_v140.py [--lexicon data/cijie_lexicon.tsv]
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from cijie.curriculum_topics import TOPIC_DEFS, TOPIC_EN, TOPIC_ZH, academic_suffix_topic, topics_for_word  # noqa: E402
from cijie.curriculum_topics_v164 import supplemental_topics  # noqa: E402
from cijie.curriculum_topics_v165 import apply_precision_overrides  # noqa: E402
from cijie.curriculum_topics_v167 import supplemental_topics_v167  # noqa: E402
from cijie.curriculum_topics_v169 import supplemental_topics_v169  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lexicon", default="data/cijie_lexicon.tsv")
    ap.add_argument("--out", default="data/cijie_word_topics.tsv")
    ap.add_argument("--summary", default="reports/v1.18/word_topics_v140.json")
    args = ap.parse_args()

    lex_path = Path(args.lexicon)
    if not lex_path.is_absolute():
        lex_path = ROOT / lex_path
    with lex_path.open("r", encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))

    core_path = ROOT / "data" / "cijie_core_content.tsv"
    meaning = {}
    if core_path.exists():
        with core_path.open("r", encoding="utf-8-sig", newline="") as fh:
            for row in csv.DictReader(fh, delimiter="\t"):
                meaning[(row.get("word") or "").strip().lower()] = (row.get("meaning_zh") or "").strip()

    out_rows: list[dict[str, str]] = []
    per_word: dict[str, list[str]] = {}
    method_counts: Counter = Counter()
    for r in rows:
        w = str(r.get("word", "")).strip()
        if not w:
            continue
        ts = topics_for_word(w, family_base=r.get("word_family_id", ""))
        grade = str(r.get("grade_band", r.get("grade", ""))).strip()
        method = "v1.40_theme"
        if not ts and grade in ("G6", "G7") and academic_suffix_topic(w):
            ts = ["academic_inquiry"]
            method = "v1.43_academic_suffix"
        if not ts:
            sup = supplemental_topics(w, meaning.get(w.lower(), ""), grade, str(r.get("pos", "")))
            if sup:
                ts = sup
                method = "v1.64_meaning_cue"
        if not ts:
            sup167 = supplemental_topics_v167(w, meaning.get(w.lower(), ""), grade, str(r.get("pos", "")))
            if sup167:
                ts = sup167
                method = "v1.67_semantic_cue"
        if not ts:
            sup169 = supplemental_topics_v169(w, meaning.get(w.lower(), ""), grade, str(r.get("pos", "")))
            if sup169:
                ts = sup169
                method = "v1.69_curated_high_precision"
        before = list(ts)
        ts = apply_precision_overrides(w, ts)
        if ts != before:
            method = "v1.65_precision_override"
        method_counts[method if ts else "untagged"] += 1
        per_word[w.lower()] = ts
        for t in ts:
            out_rows.append({"word": w, "topic": t, "topic_zh": TOPIC_ZH.get(t, ""), "topic_en": TOPIC_EN.get(t, "")})

    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = ROOT / out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["word", "topic", "topic_zh", "topic_en"], delimiter="\t")
        writer.writeheader()
        writer.writerows(out_rows)

    topic_counts = Counter(r["topic"] for r in out_rows)
    tagged = sum(1 for ts in per_word.values() if ts)
    summary = {
        "lexicon": str(lex_path.relative_to(ROOT)) if str(lex_path).startswith(str(ROOT)) else str(lex_path),
        "words_total": len(per_word),
        "words_tagged": tagged,
        "words_coverage": round(tagged / len(per_word), 4) if per_word else 0.0,
        "multi_topic_words": sum(1 for ts in per_word.values() if len(ts) > 1),
        "word_topic_rows": len(out_rows),
        "topics": len(TOPIC_DEFS),
        "topic_order": [k for k, *_ in TOPIC_DEFS],
        "topic_labels_zh": TOPIC_ZH,
        "topic_counts": dict(sorted(topic_counts.items(), key=lambda kv: (-kv[1], kv[0]))),
        "tag_method_counts": dict(sorted(method_counts.items())),
        "note": "18 个原创课程话题为多标签归类，不来自任何教材单元或官方附录；v1.64 起对无主题线索的词按自有中文释义的高精度线索与形态规则补标，功能词/通用词仍可无标签。",
    }
    sp = Path(args.summary)
    if not sp.is_absolute():
        sp = ROOT / sp
    sp.parent.mkdir(parents=True, exist_ok=True)
    sp.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"topic rows {len(out_rows)} / tagged words {tagged}/{len(per_word)} ({summary['words_coverage']}) -> {out_path}")
    print("topic counts", summary["topic_counts"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())