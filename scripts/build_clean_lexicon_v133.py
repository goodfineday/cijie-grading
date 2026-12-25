"""v1.33 clean-room 词库构建：完全不读取 CMUdict / Misaki / 任何第三方音标数据。

与默认版共享同一套 CGF-1.4 评分代码、同一份自有词频画像与同一套原创标注，
唯一差异是 P（语音）维度不注入第三方 IPA，而是由 CGF 的拼写估计器计算
（可靠性 r=0.76，来源标记 spelling-estimate）。输出 data/cijie_lexicon_clean.tsv。
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))
import build_lexicon as bl  # noqa: E402

from cijie.autolabel import auto_annotate  # noqa: E402
from cijie.grade_alignment import enrich_rows as enrich_grade_rows  # noqa: E402
from cijie.grade_alignment import grade_summary  # noqa: E402
from cijie.scoring import analyze, estimate_uncertainty  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src-dir", default=str(ROOT / "data" / "lexicon_src"))
    ap.add_argument("--out", default=str(ROOT / "data" / "cijie_lexicon_clean.tsv"))
    ap.add_argument("--summary", default=str(ROOT / "reports" / "lexicon_v1" / "summary_clean.json"))
    ap.add_argument("--zipf-map", default=str(ROOT / "data" / "own_corpus" / "own_frequency_profile.tsv"))
    ap.add_argument("--samples", type=int, default=300)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    words, _dups = bl.load_candidates(Path(args.src_dir))
    zipf_map = bl._load_zipf_map(Path(args.zipf_map))
    rows: list[dict[str, str]] = []
    stage_counts: Counter = Counter()
    confidence_counts: Counter = Counter()
    cji_values: list[float] = []

    for word in words:
        if word in zipf_map:
            zipf, raw_src = bl._zipf_entry(zipf_map[word])
            norm_src = {
                "own_pd": "own_profile",
                "own_corpus": "own_profile",
                "own_profile": "own_profile",
                "own_modern_supplement": "own_modern_supplement",
                "own_morph_backoff": "own_morph_backoff",
            }.get(raw_src, raw_src)
            zipf_source = norm_src
            if norm_src == "own_modern_supplement":
                frequency_evidence, zipf_confidence = "supplemental_corpus", "medium"
            elif norm_src == "own_morph_backoff":
                frequency_evidence, zipf_confidence = "morphological_backoff", "low"
            else:
                frequency_evidence, zipf_confidence = "corpus_measured", "high"
        else:
            zipf = 1.0
            zipf_source = "fallback_1"
            frequency_evidence, zipf_confidence = "missing", "none"

        auto = auto_annotate(word, zipf)
        pos = auto.pos or ""
        register = auto.register or ""
        concreteness = "" if auto.concreteness is None else f"{float(auto.concreteness):g}"
        opacity = "" if auto.opacity is None else f"{float(auto.opacity):g}"

        res = analyze(word, ipa=None, zipf=zipf, auto_annotate=True)
        unc = estimate_uncertainty(res, n_samples=args.samples, seed=args.seed, calibrate_probabilities=True)
        stage = res["stage"]
        stage_counts[stage["code"]] += 1
        confidence_counts[res["confidence"]] += 1
        cji_values.append(float(res["cji"]))
        rows.append(
            {
                "word": word,
                "ipa": "",
                "ipa_source": "clean_room_none",
                "pos": pos,
                "register": register,
                "concreteness": concreteness,
                "opacity": opacity,
                "zipf": f"{zipf:.2f}",
                "zipf_source": zipf_source,
                "frequency_evidence": frequency_evidence,
                "zipf_confidence": zipf_confidence,
                "stage_code": stage["code"],
                "stage_name_zh": stage["name_zh"],
                "stage_name_en": stage["name_en"],
                "cji": f"{res['cji']:.1f}",
                "cji_low": f"{unc['low']:.1f}",
                "cji_high": f"{unc['high']:.1f}",
                "stage_probability": ",".join(f"{k}:{v:.4f}" for k, v in unc["stage_probability"].items()),
                "probability_model": unc["probability_model"],
                "confidence": res["confidence"],
                "evidence_ratio": f"{res['evidence_ratio']:.4f}",
                "auto_annotated": ",".join(k for k, v in res.get("auto_annotated", {}).items() if v),
                "profile": res["profile"],
                "source": "original_curated_v1",
                "review_status": (
                    "curated_overrides_unreviewed" if word in bl.CURATED_WORDS else "auto_assisted_unreviewed"
                ),
                "syllable_count": "",
                "phoneme_count": "",
            }
        )

    rows = enrich_grade_rows(rows)
    summary = {
        "algorithm_version": bl.__algorithm_version__,
        "edition": "clean-room",
        "ipa_mode": "none_spelling_estimate",
        "third_party_ipa_used": False,
        "n_words": len(rows),
        "samples": args.samples,
        "seed": args.seed,
        "ipa_coverage": 0.0,
        "cji_mean": round(sum(cji_values) / len(cji_values), 2) if cji_values else None,
        "stage_counts": dict(stage_counts),
        "confidence_counts": dict(confidence_counts),
        "grade_summary": grade_summary(rows),
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=bl.COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    pkg_copy = ROOT / "src" / "cijie" / "data" / "cijie_lexicon_clean.tsv"
    if pkg_copy.parent.exists():
        pkg_copy.write_bytes(out.read_bytes())
    sp = Path(args.summary)
    sp.parent.mkdir(parents=True, exist_ok=True)
    sp.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ("edition", "n_words", "cji_mean", "stage_counts", "confidence_counts")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())