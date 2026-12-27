"""v1.77 逐条复核状态索引：把全局 evidence_level 下钻到条目级（仍全部待真人复核）。"""
from __future__ import annotations
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REP = ROOT / "reports" / "v1.18"


def main() -> int:
    src = REP / "content_review_ledger_v176.tsv"
    out_rows = []
    with src.open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            out_rows.append({
                "layer": r["layer"], "item_id": r["item_id"], "word": r["word"], "grade_band": r["grade_band"],
                "review_status": "ai_simulated_pass_pending_human" if r.get("verdict") == "pass_rubric" else "flagged_pending_human",
                "human_reviewed": "false", "evidence_level": "synthetic_ai_assisted",
            })
    cols = ["layer", "item_id", "word", "grade_band", "review_status", "human_reviewed", "evidence_level"]
    for dest in (ROOT / "data" / "cijie_review_status_v177.tsv", ROOT / "src" / "cijie" / "data" / "cijie_review_status_v177.tsv"):
        with dest.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", lineterminator="\n"); w.writeheader(); w.writerows(out_rows)
    summary = {"version": "1.77.0", "rows": len(out_rows), "layers": {}, "human_reviewed_rows": 0,
               "review_status_counts": {}, "note": "逐条状态由 AI 规则审校台账下钻而来；human_reviewed=false，不代表真人认可。"}
    for r in out_rows:
        summary["layers"][r["layer"]] = summary["layers"].get(r["layer"], 0) + 1
        summary["review_status_counts"][r["review_status"]] = summary["review_status_counts"].get(r["review_status"], 0) + 1
    (REP / "review_status_index_v177.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())