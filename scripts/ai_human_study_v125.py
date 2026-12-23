"""AI 模拟真人研究 v3（v1.25）：多种子稳定性复核。

目的：检查 v1.24 的六维盲评与班级重测统计管线在不同随机种子下是否稳定，
避免把单次模拟结果当成“结论”。全部数据仍为合成数据，不是真人研究。

用法：
    python scripts/ai_human_study_v125.py --out reports/v1.18/ai_human_study_v125.json
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from statistics import mean
from typing import Any, Dict, List

from cijie.core_content import CORE_ENTRIES

from ai_human_study_v124 import retest_class_sim, teacher_dimension_sim


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lexicon", type=Path, default=Path("data/cijie_lexicon.tsv"))
    ap.add_argument("--out", type=Path, default=Path("reports/v1.18/ai_human_study_v125.json"))
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--base-seed", type=int, default=20261225)
    args = ap.parse_args()
    lex_rows = list(csv.DictReader(args.lexicon.open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    runs: List[Dict[str, Any]] = []
    for i in range(args.seeds):
        seed = args.base_seed + i * 101
        teacher = teacher_dimension_sim(CORE_ENTRIES, seed, 300)
        teacher.pop("rows", None)
        retest = retest_class_sim(lex_rows, seed + 1, 200, 45)
        runs.append({
            "seed": seed,
            "teacher_overall": teacher["overall"],
            "teacher_dim_icc_min": min(v["icc_2_1"] for v in teacher["dimensions"].values()),
            "teacher_dim_icc_max": max(v["icc_2_1"] for v in teacher["dimensions"].values()),
            "retest": {k: retest[k] for k in ("total_score_pearson", "total_score_icc_2_1", "sem_total_score", "item_p_pearson")},
        })
    def spread(vals: List[float]) -> Dict[str, float]:
        return {"min": round(min(vals), 4), "max": round(max(vals), 4), "mean": round(mean(vals), 4)}
    summary = {
        "teacher_alpha": spread([r["teacher_overall"]["krippendorff_alpha_interval"] for r in runs]),
        "teacher_icc": spread([r["teacher_overall"]["icc_2_1"] for r in runs]),
        "teacher_dim_icc_min": spread([r["teacher_dim_icc_min"] for r in runs]),
        "retest_total_icc": spread([r["retest"]["total_score_icc_2_1"] for r in runs]),
        "retest_item_p_r": spread([r["retest"]["item_p_pearson"] for r in runs]),
        "retest_sem": spread([r["retest"]["sem_total_score"] for r in runs]),
    }
    out = {
        "framework": "AI-Human-Study-3.0-multiseed",
        "disclaimer": "全部为 AI/随机模拟（synthetic），不是真人研究；多种子仅检查管线稳定性，不构成效度证据。",
        "n_runs": len(runs),
        "runs": runs,
        "summary": summary,
        "interpretation": "若各次模拟的 ICC/α 范围较窄，说明统计管线对随机种子不敏感；真人研究仍需按 v1.24 协议实际采集。",
        "synthetic": True,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()