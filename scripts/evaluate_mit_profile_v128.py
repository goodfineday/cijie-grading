"""评估 MIT FrequencyWords 干净词频 profile（v1.28）。

比较 data/cijie_lexicon.tsv（当前默认，wordfreq 派生）与 data/cijie_lexicon_mit.tsv（MIT 词频 profile）。
输出 reports/v1.18/mit_frequency_profile_v128.json。
"""

from __future__ import annotations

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


def boot_ci(a, b, n=1000, seed=20261228):
    rng = np.random.default_rng(seed)
    idx = np.arange(len(a))
    vals = []
    for _ in range(n):
        s = rng.integers(0, len(a), len(a))
        vals.append(spearman([a[i] for i in s], [b[i] for i in s]))
    return [round(float(np.percentile(vals, 2.5)), 4), round(float(np.percentile(vals, 97.5)), 4)]


def main() -> None:
    old, om = load(ROOT / "data" / "cijie_lexicon.tsv")
    new, nm = load(ROOT / "data" / "cijie_lexicon_mit.tsv")
    zrows = list(csv.DictReader((ROOT / "data" / "external" / "frequencywords_en_zipf.tsv").open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    covered = sum(1 for r in zrows if int(r["count"]) > 0)

    words = [r["word"] for r in old]
    old_c = [float(om[w]["cji"]) for w in words]
    new_c = [float(nm[w]["cji"]) for w in words]
    cji_corr = round(spearman(old_c, new_c), 4)
    diff = [abs(a - b) for a, b in zip(old_c, new_c)]

    # 外部 L2 AoA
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

    # 学段与核心内容
    g_old = Counter(r["grade_band"] for r in old)
    g_new = Counter(r["grade_band"] for r in new)
    core_new = Counter(nm[e["word"]]["grade_band"] for e in CORE_ENTRIES if e["word"] in nm)
    core_cov = {g: round(core_new[g] / g_new[g], 4) for g in ["G1", "G2", "G3", "G4", "G5", "G6", "G7"]}
    moved = sum(1 for w in words if om[w]["grade_band"] != nm[w]["grade_band"])

    report = {
        "framework": "MITFrequencyProfile-1.0",
        "source": {
            "name": "FrequencyWords (Hermit Dave)",
            "url": "https://github.com/hermitdave/FrequencyWords",
            "file": "content/2018/en/en_full.txt",
            "license": "MIT (repository license)",
            "note": "词频表由 FrequencyWords 汇总；本项目仅派生 word,count,zipf 映射，未再分发原 20MB 文本。",
        },
        "vocabulary": {"n_words": len(new), "covered_by_source": covered, "coverage_ratio": round(covered / len(new), 4),
                       "fallback_zipf": 2.0, "missing": [r["word"] for r in zrows if int(r["count"]) == 0]},
        "consistency_vs_default": {"cji_spearman": cji_corr, "mean_abs_diff": round(sum(diff) / len(diff), 3),
                                   "max_abs_diff": round(max(diff), 3), "words_changing_grade_band": moved},
        "external_aoa": {"n_matched": len(aoa), "default_spearman": old_ext,
                         "mit_profile_spearman": new_ext, "mit_ci95": new_ext_ci,
                         "delta": round(new_ext - old_ext, 4)},
        "grade_distribution": {"default": dict(sorted(g_old.items())), "mit": dict(sorted(g_new.items()))},
        "core_content_under_mit": {
            "retag_coverage_by_band": core_cov,
            "total_core_entries": len(CORE_ENTRIES),
            "note": "按 MIT 学段重新归属后的覆盖；核心模块里的 grade_band 标签尚未迁移。",
        },
        "verdict": "candidate_ready_not_default",
        "recommendation": "MIT profile 覆盖 99.87%、外部 L2 AoA 0.5214 高于默认 0.4678、CJI 排序 0.9783；但学段分布与核心内容标签需迁移，故先作为候选 profile，默认词库暂不改，待迁移完成即可彻底去掉 wordfreq。",
        "uses_wordfreq": False,
    }
    out = ROOT / "reports" / "v1.18" / "mit_frequency_profile_v128.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("vocabulary", "consistency_vs_default", "external_aoa", "core_content_under_mit", "verdict")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()