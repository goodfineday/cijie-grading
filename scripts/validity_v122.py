"""v1.22 词库级效度/覆盖/共线性诊断（纯标准库）。"""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path


def rank(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1):
            r[order[k]] = avg
        i = j + 1
    return r


def pearson(xs, ys):
    mx, my = statistics.mean(xs), statistics.mean(ys)
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    vx = sum((x - mx) ** 2 for x in xs)
    vy = sum((y - my) ** 2 for y in ys)
    return cov / math.sqrt(vx * vy) if vx > 0 and vy > 0 else None


def spearman(xs, ys):
    return pearson(rank(xs), rank(ys))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lexicon", default="data/cijie_lexicon.tsv")
    ap.add_argument("--out", default="reports/v1.18/validity_v122.json")
    args = ap.parse_args()
    rows = list(csv.DictReader(open(args.lexicon, encoding="utf-8-sig", newline=""), delimiter="\t"))
    n = len(rows)
    cji = [float(r["cji"]) for r in rows]
    gai = [float(r["gai"]) for r in rows]
    zipf = [float(r["zipf"]) for r in rows]
    by_word = {r["word"]: r for r in rows}
    try:
        from cijie.core_content import CORE_BY_WORD
    except Exception:
        CORE_BY_WORD = {}
    cov = Counter()
    tot = Counter()
    for r in rows:
        g = r.get("grade_band", "")
        tot[g] += 1
        if r["word"] in CORE_BY_WORD:
            cov[g] += 1
    top = sorted(rows, key=lambda r: -float(r["zipf"]))[:5000]
    fams = defaultdict(list)
    for r in rows:
        fams[r.get("word_family_id") or r["word"]].append(r["word"])
    out = {
        "n_entries": n,
        "n_word_families": len(fams),
        "mean_entries_per_family": round(n / max(1, len(fams)), 3),
        "max_family_size": max(len(v) for v in fams.values()),
        "entry_type_counts": dict(Counter(r.get("entry_type", "") for r in rows)),
        "grade_coverage": {
            g: {"core": cov[g], "total": tot[g], "ratio": round(cov[g] / tot[g], 4)}
            for g in sorted(tot)
        },
        "core_total": len(CORE_BY_WORD),
        "core_coverage_ratio": round(len(CORE_BY_WORD) / n, 4),
        "correlations": {
            "cji_vs_zipf_spearman": round(spearman(cji, zipf), 4),
            "cji_vs_zipf_pearson": round(pearson(cji, zipf), 4),
            "gai_vs_zipf_spearman": round(spearman(gai, zipf), 4),
            "cji_vs_gai_spearman": round(spearman(cji, gai), 4),
            "note": "F 维度使用 zipf 且权重 0.30；CJI 与 zipf 的高相关是设计性共线，不应解释为独立效度。GAI 进一步纳入 easy 项，与 zipf 相关更高。",
        },
        "metadata": {
            "register_curated": round(sum(1 for r in rows if r.get("register", "").strip()) / n, 4),
            "register_estimate_all": round(sum(1 for r in rows if r.get("register_est", "").strip()) / n, 4),
            "theme_primary_non_general": round(sum(1 for r in rows if r.get("theme") not in ("", "general")) / n, 4),
            "themes_multilabel_non_general": round(sum(1 for r in rows if r.get("themes") not in ("", "general")) / n, 4),
            "themes_top5000_non_general": round(sum(1 for r in top if r.get("themes") not in ("", "general")) / len(top), 4),
            "opacity_curated": round(sum(1 for r in rows if r.get("opacity", "").strip()) / n, 4),
            "opacity_estimate_all": round(sum(1 for r in rows if r.get("opacity_est", "").strip()) / n, 4),
            "top5000_register_est": round(sum(1 for r in top if r.get("register_est", "").strip()) / len(top), 4),
            "top5000_opacity_est": round(sum(1 for r in top if r.get("opacity_est", "").strip()) / len(top), 4),
        },
        "external_aoa": {},
    }
    ext = Path("reports/v1.18/external_aoa/external_aoa_validation.json")
    if ext.exists():
        d = json.loads(ext.read_text(encoding="utf-8"))
        for k in ("spearman_rho", "spearman_ci95", "n_matched", "grade_means_strictly_increasing", "grade_aoa_summary"):
            if k in d:
                out["external_aoa"][k] = d[k]
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())