"""v1.65 语义质量金标准审计（样本为 AI 模拟教师审读，非真人）。"""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GOLD = ROOT / "data" / "cijie_semantic_gold_v165.tsv"
OUT = ROOT / "reports" / "v1.18" / "semantic_audit_v165.json"


def main() -> int:
    rows = list(csv.DictReader(GOLD.open(encoding="utf-8-sig", newline=""), delimiter="\t"))
    dims = ["accuracy_1_5", "naturalness_1_5", "age_fit_1_5", "translation_1_5"]
    means = {d: round(sum(float(r[d]) for r in rows) / len(rows), 3) for d in dims}
    by_type: dict[str, dict] = {}
    for t in sorted({r["item_type"] for r in rows}):
        sub = [r for r in rows if r["item_type"] == t]
        by_type[t] = {
            "n": len(sub),
            "mean_overall": round(sum(sum(float(r[d]) for d in dims) / 4 for r in sub) / len(sub), 3),
            "below_5_items": [r["item_id"] for r in sub if any(float(r[d]) < 5 for d in dims)],
        }
    report = {
        "version": "1.65.0",
        "rows": len(rows),
        "by_type": by_type,
        "mean_scores": means,
        "mean_overall": round(sum(means.values()) / 4, 3),
        "pass_rate": round(sum(1 for r in rows if r["overall_pass"] == "true") / len(rows), 4),
        "below_5_count": sum(1 for r in rows if any(float(r[d]) < 5 for d in dims)),
        "below_5_sample": [
            {"item_id": r["item_id"], "type": r["item_type"], "source_id": r["source_id"], "comment": r["comment"]}
            for r in rows if any(float(r[d]) < 5 for d in dims)
        ],
        "reviewer_type": "ai_simulated_teacher",
        "synthetic": True,
        "human_review": False,
        "caveat": "本审计为 42 条分层样本的 AI 模拟教师评分，用于发现明显语义与译文问题；不是真人双盲评分，不构成全库语义准确率估计。",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())