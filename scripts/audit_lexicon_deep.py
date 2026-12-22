"""v1.17 深度词库审计：可发现错误、覆盖度、形态还原与诚实边界。

用法（仓库根目录）：
    PYTHONPATH=src python scripts/audit_lexicon_deep.py \
        --lexicon data/cijie_lexicon.tsv \
        --out reports/v1.17/deep_audit.json

只读取本地词库；若安装了 wordfreq>=3.1.1，则同时统计前 5k/10k 英文高频词
的「词形还原后覆盖率」。这是工程审计，不替代人工词典审校或法律意见。
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path
from typing import Iterable

from cijie.core_content import CORE_BY_WORD
from cijie.lemmatize import candidate_lemmas, lemma_form
from cijie.pos_core_g1 import CORE_G1_POS
from cijie.pos_review_v118 import POS_FIXES

IRREGULAR_PROBES = """
went gone goes took taken came saw seen said got gotten gave given found thought told
became left felt brought began begun kept held wrote written stood heard meant met ran paid
sat spoke spoken led grew grown lost fell fallen sent built understood drew drawn broke broken
spent rose risen drove driven bought wore worn chose chosen ate eaten drank drunk slept
swam swum threw thrown sang sung flew flown caught taught fought sought sold won knew known
made lay lain lying laid stuck forgot forgotten beaten dealt lit hung torn fled shook shaken
struck swept burnt dug bred proven shown dreamed dreamt woke woken
""".split()


def _read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def _has_primary_stress_twice(ipa: str) -> bool:
    return ipa.count("ˈ") > 1


def _coverage(lex: set[str], top: Iterable[str], limit: int) -> dict:
    words = list(top)[:limit]
    alpha = [w for w in words if re.fullmatch(r"[a-z]+", w) and len(w) >= 2]
    missing: list[str] = []
    for w in alpha:
        if w in lex:
            continue
        if any(c in lex for c in candidate_lemmas(w)):
            continue
        missing.append(w)
    return {
        "limit": limit,
        "alpha_words": len(alpha),
        "covered_after_lemmatization": len(alpha) - len(missing),
        "missing_count": len(missing),
        "coverage_ratio": round((len(alpha) - len(missing)) / len(alpha), 4) if alpha else None,
        "missing_sample": missing[:60],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="深度审计 CGF 词库")
    ap.add_argument("--lexicon", default="data/cijie_lexicon.tsv")
    ap.add_argument("--out", default="reports/v1.17/deep_audit.json")
    args = ap.parse_args()

    rows = _read_rows(Path(args.lexicon))
    words = [r["word"] for r in rows]
    lex = set(words)
    n = len(rows)

    duplicate_words = sorted(w for w, c in Counter(words).items() if c > 1)
    bad_words = [w for w in words if not re.fullmatch(r"[a-z]+", w)]
    lemma_id_mismatch = [r["word"] for r in rows if r.get("lemma_id", "") != r["word"]]

    g1_rows = [r for r in rows if r.get("grade_band") == "G1"]
    g1_missing_core = sorted(r["word"] for r in g1_rows if r["word"] not in CORE_BY_WORD)
    g1_pos_mismatch = sorted(
        r["word"]
        for r in g1_rows
        if r["word"] in CORE_G1_POS and r["word"] not in POS_FIXES
        and r.get("pos", "") != CORE_G1_POS.get(r["word"])
    )
    g1_unmapped = sorted(r["word"] for r in g1_rows if not r.get("pos", "").strip())
    g1_flagged = sorted(
        r["word"]
        for r in g1_rows
        if str(r.get("content_flag", "none")).strip().lower() in {"high", "medium"}
    )
    pos_probes = {
        "children": "noun", "grandchildren": "noun", "moment": "noun", "awful": "adj",
        "naive": "adj", "waive": "verb", "pious": "adj", "lily": "noun",
        "edible": "adj", "usable": "adj", "viable": "adj", "liable": "adj",
        "stable": "adj", "abdomen": "noun", "oxygen": "noun", "golden": "adj",
    }
    by_word = {r["word"]: r for r in rows}
    pos_probe_failures = [
        {"word": w, "expected": p, "actual": by_word.get(w, {}).get("pos", "")}
        for w, p in pos_probes.items()
        if w in by_word and by_word[w].get("pos", "") != p
    ]
    en_verb_offpos = sorted(
        r["word"] for r in rows
        if r["word"].endswith("en") and r.get("pos") == "verb"
        and r["word"] in {
            "abdomen", "acumen", "allergen", "androgen", "antigen", "bracken",
            "canteen", "carcinogen", "children", "collagen", "denizen", "estrogen",
            "glycogen", "grandchildren", "hydrogen", "kindergarten", "kitten",
            "lichen", "linden", "mangosteen", "mitten", "nitrogen", "oxygen",
            "pathogen", "pigpen", "pollen", "specimen", "stamen", "warden",
        }
    )

    lemma_failures: list[dict[str, str]] = []
    for token in IRREGULAR_PROBES:
        target = lemma_form(token)
        if target not in lex:
            lemma_failures.append({"form": token, "lemma": target, "issue": "target_not_in_lexicon"})
        elif target == token:
            lemma_failures.append({"form": token, "lemma": target, "issue": "not_reduced"})

    pos_blank = [r["word"] for r in rows if not r.get("pos", "").strip()]
    reg_blank = [r["word"] for r in rows if not r.get("register", "").strip()]
    conc_blank = [r["word"] for r in rows if not r.get("concreteness", "").strip()]
    opacity_blank = [r["word"] for r in rows if not r.get("opacity", "").strip()]
    theme_counts = Counter(r.get("theme", "") or "(blank)" for r in rows)
    ipa_missing = [r["word"] for r in rows if not r.get("ipa", "").strip()]
    multi_primary = [r["word"] for r in rows if _has_primary_stress_twice(r.get("ipa", ""))]
    syllable_blank = [r["word"] for r in rows if not r.get("syllable_count", "").strip()]
    phoneme_blank = [r["word"] for r in rows if not r.get("phoneme_count", "").strip()]

    frequency = {}
    try:
        from wordfreq import top_n_list  # type: ignore

        top = top_n_list("en", 10000)
        for limit in (5000, 10000):
            frequency[f"top_{limit}"] = _coverage(lex, top, limit)
    except Exception as exc:  # pragma: no cover
        frequency = {"available": False, "error": str(exc)}

    report = {
        "schema": "CJ-DEEP-AUDIT-1.0",
        "n_words": n,
        "distinct_words": len(lex),
        "duplicate_words": duplicate_words,
        "invalid_word_chars": bad_words,
        "lemma_id_equals_word_ratio": round(1 - len(lemma_id_mismatch) / n, 4) if n else None,
        "lemma_id_mismatch_sample": lemma_id_mismatch[:30],
        "irregular_probe_count": len(IRREGULAR_PROBES),
        "irregular_probe_failures": lemma_failures,
        "g1": {
            "n": len(g1_rows),
            "missing_core_content": g1_missing_core,
            "pos_mismatch": g1_pos_mismatch,
            "pos_unmapped": g1_unmapped,
            "flagged_content_words": g1_flagged,
        },
        "pos_review": {
            "known_probe_failures": pos_probe_failures,
            "en_suffix_false_verbs": en_verb_offpos,
            "pos_secondary_filled": sum(1 for r in rows if str(r.get("pos_secondary", "")).strip()),
        },
        "levels": {
            "level_counts": dict(Counter(r.get("level", "") for r in rows)),
            "child_eligible": sum(1 for r in rows if str(r.get("child_eligible", "")) == "1"),
        },
        "metadata": {
            "pos_blank_count": len(pos_blank),
            "pos_blank_sample": pos_blank[:30],
            "register_blank_count": len(reg_blank),
            "concreteness_blank_count": len(conc_blank),
            "opacity_blank_count": len(opacity_blank),
            "theme_blank_count": theme_counts.get("(blank)", 0),
            "theme_general_count": theme_counts.get("general", 0),
            "theme_non_general_coverage": round(
                1 - (theme_counts.get("general", 0) + theme_counts.get("(blank)", 0)) / n, 4
            ) if n else None,
            "ipa_missing_count": len(ipa_missing),
            "multi_primary_stress_count": len(multi_primary),
            "syllable_count_blank": len(syllable_blank),
            "phoneme_count_blank": len(phoneme_blank),
        },
        "frequency_coverage": frequency,
        "core_content_entries": len(CORE_BY_WORD),
        "core_content_in_lexicon": sum(1 for w in CORE_BY_WORD if w in lex),
        "status_counts": dict(Counter(r.get("review_status", "") for r in rows)),
        "notes": [
            "覆盖率审计使用词频表词形经 lemmatize.py 还原后是否命中词库；词频表含大量专名、缩写、粗俗语与屈折形式，未命中不等于词库错误。",
            "G1 词性以原创核心例句与首个中文义项核定；多词性词只固定首要词性。",
            "本审计为工程质检，不替代逐词人工词典审校或法律意见。",
        ],
    }

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"已写入 {out}")
    print(json.dumps({k: report[k] for k in ("n_words", "g1", "metadata", "frequency_coverage")}, ensure_ascii=False, indent=2)[:3000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())