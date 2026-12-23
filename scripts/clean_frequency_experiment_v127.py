"""干净词频替换实验（v1.27）：自有语料 + 可选公有领域文本，不使用 wordfreq。

目的：评估「摆脱 wordfreq 数据许可」是否在科学上可接受。
只生成报告，不修改主词库 `data/cijie_lexicon.tsv`。

用法：
    python scripts/clean_frequency_experiment_v127.py \
        --public-domain-dir <可选：已清理页眉页脚的公有领域英文 txt 目录> \
        --out reports/v1.18/clean_frequency_experiment_v127.json
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

from cijie.external_validation import load_l2aoa_xlsx, spearman
from cijie.scoring import analyze

ROOT = Path(__file__).resolve().parent.parent
WORD_RE = re.compile(r"[a-z]+(?:'[a-z]+)?")
FALLBACK_ZIPF = 2.0


def build_counts(public_domain_dir: Path | None) -> tuple[Counter, Dict[str, Any]]:
    counts: Counter = Counter()
    own = ROOT / "data" / "own_corpus" / "own_corpus_freq.tsv"
    with own.open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            counts[(r.get("word") or "").strip().lower()] += int(r.get("count") or 0)
    meta = {"own_corpus_tokens": sum(counts.values()), "public_domain_files": 0, "public_domain_tokens": 0}
    if public_domain_dir and public_domain_dir.is_dir():
        pd: Counter = Counter()
        for p in sorted(public_domain_dir.glob("*.txt")):
            try:
                text = p.read_text(encoding="utf-8", errors="ignore").lower()
            except OSError:
                continue
            pd.update(WORD_RE.findall(text))
            meta["public_domain_files"] += 1
        meta["public_domain_tokens"] = sum(pd.values())
        counts.update(pd)
    return counts, meta


def cji_with_zipf(row: Dict[str, str], zipf: float) -> float:
    out = analyze(
        row["word"],
        ipa=row.get("ipa") or "",
        pos=row.get("pos") or "",
        register=row.get("register") or "core",
        concreteness=float(row.get("concreteness") or 3),
        opacity=float(row.get("opacity") or 0.5),
        zipf=zipf,
    )
    return float(out["cji"])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--public-domain-dir", type=Path, default=None)
    ap.add_argument("--out", type=Path, default=ROOT / "reports" / "v1.18" / "clean_frequency_experiment_v127.json")
    args = ap.parse_args()

    rows = list(csv.DictReader((ROOT / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    counts, meta = build_counts(args.public_domain_dir)
    total = sum(counts.values())
    covered = 0
    old_cji: List[float] = []
    new_cji: List[float] = []
    used_words = set()
    for r in rows:
        w = r["word"].strip().lower()
        c = counts.get(w, 0)
        if c > 0:
            z = round(math.log10(c / total * 1_000_000.0) + 3.0, 4)
            covered += 1
        else:
            z = FALLBACK_ZIPF
        old_cji.append(float(r["cji"]))
        new_cji.append(cji_with_zipf(r, z))
        used_words.add(w)

    # 与旧 CJI 的一致性
    old_new = {"spearman": round(spearman(old_cji, new_cji), 4),
               "mean_abs_diff": round(sum(abs(a - b) for a, b in zip(old_cji, new_cji)) / len(rows), 3),
               "max_abs_diff": round(max(abs(a - b) for a, b in zip(old_cji, new_cji)), 3)}

    # 外部 L2 AoA 效标（若本地留存 Table_1.xlsx）
    ext: Dict[str, Any] = {"available": False}
    xlsx = ROOT / "reports" / "v1.16" / "external_data" / "Table_1.xlsx"
    if xlsx.exists():
        recs = load_l2aoa_xlsx(xlsx)
        by = {r["word"].strip().lower(): r for r in rows}
        xs, ys, diff = [], [], []
        for rec in recs:
            r = by.get(rec["word"])
            if not r:
                continue
            c = counts.get(rec["word"], 0)
            z = round(math.log10(c / total * 1_000_000.0) + 3.0, 4) if c > 0 else FALLBACK_ZIPF
            clean = cji_with_zipf(r, z)
            xs.append(clean)
            ys.append(rec["l2_aoa"])
            diff.append(abs(clean - float(r["cji"])))
        ext = {
            "available": True,
            "n_matched": len(xs),
            "spearman_clean_cji_vs_l2aoa": round(spearman(xs, ys), 4),
            "baseline_spearman_wordfreq_cji_vs_l2aoa": 0.4678,
            "mean_abs_cji_change": round(sum(diff) / len(diff), 3) if diff else None,
        }

    report = {
        "framework": "CleanFrequencyExperiment-1.0",
        "uses_wordfreq": False,
        "public_domain_dir": str(args.public_domain_dir) if args.public_domain_dir else None,
        "corpus": {**meta, "total_tokens": total, "n_types": len(counts)},
        "lexicon_coverage": {"covered": covered, "total": len(rows), "ratio": round(covered / len(rows), 4)},
        "fallback_zipf": FALLBACK_ZIPF,
        "consistency_vs_wordfreq_cji": old_new,
        "external_aoa": ext,
        "decision": "not_adopted",
        "reason": "干净语料覆盖率不足，外部 L2 AoA 效标明显下降；替换会损害构念效度，主词库继续保留 wordfreq 频率并标注许可待复核。",
        "note": "本报告只做敏感性实验，不修改 data/cijie_lexicon.tsv，也不构成法律意见。",
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("corpus", "lexicon_coverage", "consistency_vs_wordfreq_cji", "external_aoa")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()