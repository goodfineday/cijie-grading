"""v1.32 GAI 学段边界敏感性分析（输出 gai_margin 分布与 ±1 分切点变化）。"""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path
from statistics import median

from cijie.grade_alignment import LEVEL_CUTS, difficulty_level

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    rows = list(csv.DictReader((ROOT / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    margins = [float(r["gai_margin"]) for r in rows if r.get("gai_margin") not in ("", None)]
    by_band = Counter()
    borderline = []
    for r in rows:
        if float(r["gai_margin"]) < 1.0:
            by_band[r["grade_band"]] += 1
    for r in sorted(rows, key=lambda x: float(x["gai_margin"]))[:20]:
        borderline.append({
            "word": r["word"], "gai": float(r["gai"]), "margin": float(r["gai_margin"]),
            "grade_band": r["grade_band"], "level": r["level"], "zipf_source": r["zipf_source"],
        })
    shifts = []
    for cut in LEVEL_CUTS:
        entry = {"cut": cut}
        for delta in (-2.0, -1.0, 1.0, 2.0):
            changed = 0
            for r in rows:
                old = difficulty_level(float(r["gai"]))
                gai = float(r["gai"])
                new_level = 1
                for idx, c in enumerate(cuts := tuple(x + (delta if abs(x - cut) < 1e-6 else 0.0) for x in LEVEL_CUTS), start=1):
                    if gai < c:
                        new_level = idx
                        break
                else:
                    new_level = 7
                if new_level != old:
                    changed += 1
            entry[f"delta_{delta:+.0f}"] = changed
        shifts.append(entry)
    out = {
        "framework": "GAIBoundarySensitivity-1.0",
        "n_words": len(rows),
        "level_cuts": list(LEVEL_CUTS),
        "margin": {
            "min": round(min(margins), 2),
            "p25": round(sorted(margins)[len(margins) // 4], 2),
            "median": round(median(margins), 2),
            "max": round(max(margins), 2),
            "lt_1": sum(1 for x in margins if x < 1.0),
            "lt_2": sum(1 for x in margins if x < 2.0),
            "lt_3": sum(1 for x in margins if x < 3.0),
            "lt_1_by_band": dict(sorted(by_band.items())),
        },
        "cut_shift_level_changes": shifts,
        "closest_words": borderline,
        "note": "只移动单个 LEVEL_CUTS 切点 ±1/±2 分统计绝对 L1–L7 层变化；G1/G2 儿童池与内容地板不受该测试影响。边界词应带不确定性阅读，不应当作硬性诊断结论。",
    }
    path = ROOT / "reports" / "v1.18" / "gai_boundary_v132.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out["margin"], ensure_ascii=False, indent=2))
    print(json.dumps(shifts, ensure_ascii=False))


if __name__ == "__main__":
    main()