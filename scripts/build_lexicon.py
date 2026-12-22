"""从原创候选词构建 CGF-1.4 轻量分级词库（可复现）。

用法：
    PYTHONPATH=src python scripts/build_lexicon.py \
        --src-dir data/lexicon_src \
        --out data/cijie_lexicon.tsv \
        --summary reports/lexicon_v1/summary.json \
        --samples 300

依赖（仅构建时需要）：
    wordfreq==3.1.1  （F 维度 zipf）
    eng-to-ipa       （基于 CMUdict 生成 IPA 标注）
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import warnings
from collections import Counter
from pathlib import Path

from cijie import __algorithm_version__
from cijie.autolabel import auto_annotate
from cijie.scoring import analyze, estimate_uncertainty

COLUMNS = [
    "word",
    "ipa",
    "ipa_source",
    "pos",
    "register",
    "concreteness",
    "opacity",
    "zipf",
    "stage_code",
    "stage_name_zh",
    "stage_name_en",
    "cji",
    "cji_low",
    "cji_high",
    "stage_probability",
    "probability_model",
    "confidence",
    "evidence_ratio",
    "auto_annotated",
    "profile",
    "source",
    "review_status",
]


def load_candidates(src_dir: Path) -> tuple[list[str], int]:
    seen = set()
    words: list[str] = []
    duplicates = 0
    invalid = 0
    for path in sorted(src_dir.glob("*.txt")):
        for raw in path.read_text(encoding="utf-8").splitlines():
            line = raw.strip().lower()
            if not line or line.startswith("#"):
                continue
            if not re.fullmatch(r"[a-z]+", line) or len(line) > 18:
                invalid += 1
                continue
            if line in seen:
                duplicates += 1
                continue
            seen.add(line)
            words.append(line)
    words.sort()
    return words, duplicates


def build_lexicon(
    words: list[str],
    *,
    samples: int,
    seed: int,
) -> tuple[list[dict[str, str]], dict]:
    try:
        from wordfreq import zipf_frequency
    except Exception as exc:  # pragma: no cover
        raise RuntimeError("构建词库需要 wordfreq==3.1.1") from exc
    try:
        import eng_to_ipa
    except Exception as exc:  # pragma: no cover
        raise RuntimeError("构建 IPA 列需要 eng-to-ipa") from exc
    warnings.filterwarnings("ignore")

    # 第一遍：先建立 CMUdict/eng-to-ipa 的可信 IPA 表。
    # 对 CMUdict 未收录的词，仅用保守词缀拼接给出近似音标，并在 ipa_source 中显式标注。
    cmu_ipa: dict[str, str] = {}
    for word in words:
        try:
            ipa_raw = eng_to_ipa.convert(word).strip()
        except Exception:
            ipa_raw = ""
        if ipa_raw and "*" not in ipa_raw and " " not in ipa_raw:
            cmu_ipa[word] = ipa_raw

    affix_rules: list[tuple[str, str]] = [
        ("ability", "əˈbɪləti"),
        ("ibility", "əˈbɪləti"),
        ("ization", "aɪˈzeɪʃən"),
        ("isation", "aɪˈzeɪʃən"),
        ("ment", "mənt"),
        ("ness", "nəs"),
        ("less", "ləs"),
        ("able", "əbəl"),
        ("ible", "əbəl"),
        ("ship", "ʃɪp"),
        ("hood", "hʊd"),
        ("ward", "wərd"),
        ("wise", "waɪz"),
        ("like", "laɪk"),
        ("proof", "pruːf"),
        ("ful", "fəl"),
        ("ism", "ɪzəm"),
        ("ist", "ɪst"),
        ("dom", "dəm"),
        ("ly", "li"),
        ("er", "ər"),
        ("or", "ər"),
    ]

    def compose_ipa(word: str) -> str:
        for suffix, suffix_ipa in affix_rules:
            if word.endswith(suffix) and len(word) > len(suffix) + 2:
                base = word[: -len(suffix)]
                if base in cmu_ipa:
                    return cmu_ipa[base] + suffix_ipa
        return ""

    rows: list[dict[str, str]] = []
    stage_counts: Counter = Counter()
    confidence_counts: Counter = Counter()
    ipa_available = 0
    ipa_composed = 0
    pos_available = 0
    register_available = 0
    concreteness_available = 0
    cji_values: list[float] = []
    evidence_values: list[float] = []

    for word in words:
        zipf = float(zipf_frequency(word, "en"))
        ipa_source = ""
        if word in cmu_ipa:
            ipa = cmu_ipa[word]
            ipa_source = "cmudict_ipa"
        else:
            ipa = compose_ipa(word)
            ipa_source = "affix_composed_approx" if ipa else ""
        if ipa:
            ipa_available += 1
        if ipa_source == "affix_composed_approx":
            ipa_composed += 1
        auto = auto_annotate(word, zipf)
        pos = auto.pos or ""
        register = auto.register or ""
        concreteness = "" if auto.concreteness is None else f"{float(auto.concreteness):g}"
        if pos:
            pos_available += 1
        if register:
            register_available += 1
        if concreteness:
            concreteness_available += 1

        res = analyze(word, ipa=ipa or None, zipf=zipf, auto_annotate=True)
        unc = estimate_uncertainty(
            res,
            n_samples=samples,
            seed=seed,
            calibrate_probabilities=True,
        )
        stage = res["stage"]
        stage_counts[stage["code"]] += 1
        confidence_counts[res["confidence"]] += 1
        cji_values.append(float(res["cji"]))
        evidence_values.append(float(res["evidence_ratio"]))
        rows.append(
            {
                "word": word,
                "ipa": ipa,
                "ipa_source": ipa_source,
                "pos": pos,
                "register": register,
                "concreteness": concreteness,
                "opacity": "",
                "zipf": f"{zipf:.2f}",
                "stage_code": stage["code"],
                "stage_name_zh": stage["name_zh"],
                "stage_name_en": stage["name_en"],
                "cji": f"{res['cji']:.1f}",
                "cji_low": f"{unc['low']:.1f}",
                "cji_high": f"{unc['high']:.1f}",
                "stage_probability": ",".join(
                    f"{k}:{v:.4f}" for k, v in unc["stage_probability"].items()
                ),
                "probability_model": unc["probability_model"],
                "confidence": res["confidence"],
                "evidence_ratio": f"{res['evidence_ratio']:.4f}",
                "auto_annotated": ",".join(
                    k for k, v in res.get("auto_annotated", {}).items() if v
                ),
                "profile": res["profile"],
                "source": "original_curated_v1",
                "review_status": "auto_assisted_unreviewed",
            }
        )

    n = len(rows)
    summary = {
        "algorithm_version": __algorithm_version__,
        "n_words": n,
        "samples": samples,
        "seed": seed,
        "ipa_coverage": round(ipa_available / n, 4) if n else 0.0,
        "ipa_cmudict_count": sum(1 for r in rows if r["ipa_source"] == "cmudict_ipa"),
        "ipa_affix_composed_count": ipa_composed,
        "pos_coverage": round(pos_available / n, 4) if n else 0.0,
        "register_coverage": round(register_available / n, 4) if n else 0.0,
        "concreteness_coverage": round(concreteness_available / n, 4) if n else 0.0,
        "stage_counts": {k: stage_counts[k] for k in sorted(stage_counts)},
        "confidence_counts": dict(confidence_counts),
        "cji_mean": round(sum(cji_values) / n, 2) if n else None,
        "cji_min": round(min(cji_values), 1) if cji_values else None,
        "cji_max": round(max(cji_values), 1) if cji_values else None,
        "evidence_ratio_mean": round(sum(evidence_values) / n, 4) if n else None,
        "word_selection": "original curated candidate lists (data/lexicon_src), not from textbooks/dictionaries/commercial word lists",
        "ipa_notice": "Most IPA transcriptions generated from CMU Pronouncing Dictionary (BSD-style license; acknowledge Carnegie Mellon University); a small number are explicitly marked ipa_source=affix_composed_approx as conservative affix-composed approximations; see docs/LEXICON.md",
        "annotation": "cijie autolabel heuristics (pos/register/concreteness) + wordfreq 3.1.1 for zipf; opacity left blank (abstained)",
        "data_license": "CC-BY-NC-SA-4.0 (word list and generated annotation); commercial use requires written permission",
    }
    return rows, summary


def main() -> int:
    ap = argparse.ArgumentParser(description="构建 CGF 轻量分级词库")
    ap.add_argument("--src-dir", default="data/lexicon_src")
    ap.add_argument("--out", default="data/cijie_lexicon.tsv")
    ap.add_argument("--summary", default="reports/lexicon_v1/summary.json")
    ap.add_argument("--samples", type=int, default=300)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    words, duplicates = load_candidates(Path(args.src_dir))
    rows, summary = build_lexicon(words, samples=args.samples, seed=args.seed)
    summary["duplicates_removed"] = duplicates
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    summary_path = Path(args.summary)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"已生成 {len(rows)} 词 → {out_path}")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())