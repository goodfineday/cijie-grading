"""计算 CGF-1.5 影子分并评估其与 CGF-1.4、外部 AoA 的一致性。

用法：
    python scripts/cgf15_shadow.py --lexicon data/cijie_lexicon.tsv \
        --aoa-xlsx reports/v1.16/external_data/Table_1.xlsx \
        --out reports/v1.18/cgf15_shadow.json
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np

from cijie.external_validation import load_l2aoa_xlsx
from cijie.scoring import analyze
from cijie.scoring_v15 import cgf15_from_result


def _spearman(xs: List[float], ys: List[float]) -> Optional[float]:
    if len(xs) < 3 or len(xs) != len(ys):
        return None

    def ranks(vals: List[float]) -> np.ndarray:
        arr = np.asarray(vals, dtype=float)
        order = arr.argsort()
        r = np.empty(len(arr), dtype=float)
        r[order] = np.arange(1, len(arr) + 1, dtype=float)
        return r

    rx, ry = ranks(xs), ranks(ys)
    if float(np.std(rx)) == 0 or float(np.std(ry)) == 0:
        return None
    return round(float(np.corrcoef(rx, ry)[0, 1]), 4)


def _quantile_map(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    out = []
    for lo in range(0, 100, 10):
        subset = [r for r in rows if lo <= r["cji_v14"] < lo + 10]
        if len(subset) >= 10:
            vals = sorted(r["cji_v15"] for r in subset)
            out.append(
                {
                    "cji_v14_range": f"{lo}-{lo + 10}",
                    "n": len(subset),
                    "v15_p10": round(vals[int(0.10 * (len(vals) - 1))], 1),
                    "v15_median": round(vals[len(vals) // 2], 1),
                    "v15_p90": round(vals[int(0.90 * (len(vals) - 1))], 1),
                }
            )
    return out


def run(lexicon: Path, aoa_xlsx: Optional[Path], out: Path, rows_out: Optional[Path]) -> Dict[str, Any]:
    raw = list(csv.DictReader(lexicon.open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    rows: List[Dict[str, Any]] = []
    for r in raw:
        word = (r.get("word") or "").strip().lower()
        if not word:
            continue
        res = analyze(
            word,
            ipa=(r.get("ipa") or "").strip() or None,
            zipf=float(r["zipf"]) if r.get("zipf") else None,
            pos=(r.get("pos") or "").strip() or None,
            register=(r.get("register") or "").strip() or None,
            concreteness=float(r["concreteness"]) if r.get("concreteness") else None,
            opacity=float(r["opacity"]) if r.get("opacity") else None,
            lemma=(r.get("lemma") or "").strip() or None,
        )
        shadow = cgf15_from_result(res)
        rows.append(
            {
                "word": word,
                "grade_band": r.get("grade_band", ""),
                "zipf": float(r["zipf"]) if r.get("zipf") else None,
                "cji_v14": float(r["cji"]),
                "cji_v15": float(shadow["cji_v15"]),
                "delta": round(float(shadow["cji_v15"]) - float(r["cji"]), 1),
                "bottleneck_v15": shadow["bottleneck_dimension"],
            }
        )

    old = [x["cji_v14"] for x in rows]
    new = [x["cji_v15"] for x in rows]
    slope, intercept = np.polyfit(old, new, 1)
    pred = [intercept + slope * v for v in old]
    ss_res = float(np.sum((np.asarray(new) - np.asarray(pred)) ** 2))
    ss_tot = float(np.sum((np.asarray(new) - np.mean(new)) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0

    by_grade: Dict[str, Dict[str, float]] = {}
    for g in sorted({x["grade_band"] for x in rows}):
        vals = [x for x in rows if x["grade_band"] == g]
        by_grade[g] = {
            "n": len(vals),
            "mean_v14": round(float(np.mean([v["cji_v14"] for v in vals])), 2),
            "mean_v15": round(float(np.mean([v["cji_v15"] for v in vals])), 2),
        }

    top_up = sorted(rows, key=lambda x: x["delta"], reverse=True)[:15]
    top_down = sorted(rows, key=lambda x: x["delta"])[:15]

    aoa_results: Dict[str, Any] = {}
    if aoa_xlsx and aoa_xlsx.exists():
        recs = load_l2aoa_xlsx(aoa_xlsx)
        aoa = {}
        for rec in recs:
            w = str(rec.get("word", "")).strip().lower()
            v = rec.get("l2_aoa")
            if w and v is not None:
                try:
                    aoa[w] = float(v)
                except (TypeError, ValueError):
                    pass
        matched = [x for x in rows if x["word"] in aoa]
        if len(matched) >= 3:
            aoa_vals = [aoa[x["word"]] for x in matched]
            aoa_results = {
                "n_matched": len(matched),
                "spearman_v14": _spearman([x["cji_v14"] for x in matched], aoa_vals),
                "spearman_v15": _spearman([x["cji_v15"] for x in matched], aoa_vals),
                "note": "外部 AoA 越大表示越晚习得，预期与难度正相关。",
            }

    summary: Dict[str, Any] = {
        "model": "CGF-1.5-shadow",
        "n_words": len(rows),
        "weights": {"F": 0.30, "PO": 0.18, "C": 0.15, "X": 0.37},
        "comparison_vs_v14": {
            "spearman": _spearman(old, new),
            "pearson": round(float(np.corrcoef(old, new)[0, 1]), 4),
            "legacy_linear_map": {
                "intercept": round(float(intercept), 4),
                "slope": round(float(slope), 4),
                "r2": round(r2, 4),
                "formula": "cji_v15 ≈ intercept + slope * cji_v14",
            },
            "mean_abs_delta": round(float(np.mean(np.abs(np.asarray(new) - np.asarray(old)))), 2),
            "max_abs_delta": round(float(np.max(np.abs(np.asarray(new) - np.asarray(old)))), 1),
        },
        "by_grade": by_grade,
        "quantile_map": _quantile_map(rows),
        "largest_increases": top_up,
        "largest_decreases": top_down,
        "external_aoa": aoa_results,
        "caveats": [
            "影子模型只用于研究，不替换冻结的 CGF-1.4。",
            "CGF-1.5 与 CGF-1.4 高度相关，不能把相关性当作新增效度。",
            "M 被移出总分后只作为教学提示，形态负担重但不难理解的词分数会下降。",
            "任何正式切换都需要先用真实学习者样本做等值（equating）与标准设定。",
        ],
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    if rows_out:
        rows_out.parent.mkdir(parents=True, exist_ok=True)
        with rows_out.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(
                fh,
                fieldnames=["word", "grade_band", "zipf", "cji_v14", "cji_v15", "delta", "bottleneck_v15"],
                delimiter="\t",
            )
            w.writeheader()
            w.writerows(rows)
    return summary


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lexicon", type=Path, default=Path("data/cijie_lexicon.tsv"))
    ap.add_argument("--aoa-xlsx", type=Path, default=None)
    ap.add_argument("--out", type=Path, default=Path("reports/v1.18/cgf15_shadow.json"))
    ap.add_argument("--rows-out", type=Path, default=None)
    args = ap.parse_args()
    summary = run(args.lexicon, args.aoa_xlsx, args.out, args.rows_out)
    print(json.dumps({k: summary[k] for k in ("model", "n_words", "comparison_vs_v14", "external_aoa")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()