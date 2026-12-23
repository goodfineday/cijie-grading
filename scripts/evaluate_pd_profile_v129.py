"""评估「公版文本 + 原创语料」自有词频 profile（v1.29）。

比较 data/cijie_lexicon.tsv（当前默认，wordfreq 派生）与候选词库（--candidate）。
输出 reports/v1.18/own_pd_profile_v129.json。
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np

from cijie.core_content import CORE_ENTRIES
from cijie.external_validation import load_l2aoa_xlsx, spearman

ROOT = Path(__file__).resolve().parent.parent


def load(path: Path):
    rows = list(csv.DictReader(path.open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    return rows, {r["word"]: r for r in rows}


def boot_ci(a, b, n=500, seed=20261229):
    rng = np.random.default_rng(seed)
    idx = np.arange(len(a))
    vals = []
    for _ in range(n):
        s = rng.integers(0, len(a), len(a))
        vals.append(spearman([a[i] for i in s], [b[i] for i in s]))
    return [round(float(np.percentile(vals, 2.5)), 4), round(float(np.percentile(vals, 97.5)), 4)]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", type=Path, default=ROOT / "data" / "cijie_lexicon_pd.tsv")
    ap.add_argument("--zipf-tsv", type=Path, default=ROOT / "data" / "own_corpus" / "own_pd_zipf_v129.tsv")
    ap.add_argument("--out", type=Path, default=ROOT / "reports" / "v1.18" / "own_pd_profile_v129.json")
    args = ap.parse_args()

    old, om = load(ROOT / "data" / "cijie_lexicon.tsv")
    new, nm = load(args.candidate)
    zrows = list(csv.DictReader(args.zipf_tsv.open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    zc = {r["word"]: int(r["count"]) for r in zrows}

    words = [r["word"] for r in old if r["word"] in nm]
    covered = sum(1 for w in words if zc.get(w, 0) > 0)
    old_c = [float(om[w]["cji"]) for w in words]
    new_c = [float(nm[w]["cji"]) for w in words]
    cji_corr = round(spearman(old_c, new_c), 4)
    diff = [abs(a - b) for a, b in zip(old_c, new_c)]
    z_old = [float(om[w]["zipf"]) for w in words]
    z_new = [float(nm[w]["zipf"]) for w in words]
    z_corr = round(spearman(z_old, z_new), 4)

    recs = load_l2aoa_xlsx(ROOT / "reports" / "v1.16" / "external_data" / "Table_1.xlsx")
    oh, nh, aoa = [], [], []
    for rec in recs:
        w = rec["word"].lower()
        if w in om and w in nm:
            oh.append(float(om[w]["cji"]))
            nh.append(float(nm[w]["cji"]))
            aoa.append(rec["l2_aoa"])
    old_ext = round(spearman(oh, aoa), 4)
    new_ext = round(spearman(nh, aoa), 4)
    new_ext_ci = boot_ci(nh, aoa, n=500)

    g_old = Counter(r["grade_band"] for r in old)
    g_new = Counter(r["grade_band"] for r in new)
    core_new = Counter(nm[e["word"]]["grade_band"] for e in CORE_ENTRIES if e["word"] in nm)
    core_cov = {g: round(core_new[g] / g_new[g], 4) if g_new[g] else 0.0 for g in sorted(g_new)}
    core_by_old = Counter(e["grade_band"] for e in CORE_ENTRIES)
    moved = sum(1 for w in words if om[w]["grade_band"] != nm[w]["grade_band"])

    verdict = "candidate"
    reason = ""
    cov_ratio = round(covered / len(words), 4)
    if len(zrows) and cov_ratio >= 0.95 and new_ext >= old_ext - 0.01:
        verdict = "recommended_switch"
        reason = "覆盖率达到 95% 门槛且外部 L2 AoA 效标不低于默认（容差 0.01）。"
    else:
        verdict = "not_adopted"
        reason = (
            f"自有公版词频覆盖 {cov_ratio:.2%}、外部 L2 AoA {new_ext}（默认 {old_ext}，Δ {round(new_ext - old_ext, 4)}），"
            f"未达到采用门槛（覆盖率≥95% 且效标不低于默认−0.01）；且学段变动 {moved} 词会改变核心内容学段覆盖，"
            "故默认词库不切换，保留为“零第三方许可风险”的干净备选 profile（可用 --zipf-map 显式采用）。"
        )
    report = {
        "framework": "OwnPDProfile-1.0",
        "source": {"name": "Project Gutenberg public-domain texts + CiJie original corpus (own computation)",
                   "uses_wordfreq": False, "uses_third_party_frequency_table": False},
        "vocabulary": {"n_words": len(new), "covered_by_corpus": covered, "coverage_ratio": round(covered / len(words), 4),
                       "fallback_zipf": 1.0, "missing": [w for w in words if zc.get(w, 0) == 0][:40],
                       "n_missing": sum(1 for w in words if zc.get(w, 0) == 0)},
        "zipf_consistency_vs_default": {"spearman": z_corr},
        "consistency_vs_default": {"cji_spearman": cji_corr, "mean_abs_diff": round(sum(diff) / len(diff), 3),
                                   "max_abs_diff": round(max(diff), 3), "words_changing_grade_band": moved},
        "external_aoa": {"n_matched": len(aoa), "default_spearman": old_ext,
                         "pd_profile_spearman": new_ext, "pd_ci95": new_ext_ci,
                         "delta": round(new_ext - old_ext, 4)},
        "grade_distribution": {"default": dict(sorted(g_old.items())), "pd": dict(sorted(g_new.items()))},
        "core_content_under_pd": {
            "retag_coverage_by_band": core_cov,
            "total_core_entries": len(CORE_ENTRIES),
            "core_entries_by_old_band": dict(sorted(core_by_old.items())),
        },
        "verdict": verdict,
        "recommendation": reason,
        "uses_wordfreq": False,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("vocabulary", "zipf_consistency_vs_default", "consistency_vs_default", "external_aoa", "grade_distribution", "core_content_under_pd", "verdict")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()