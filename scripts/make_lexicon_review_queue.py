"""从分级词库生成人工复核队列（按风险优先级排序）。

用法：
    PYTHONPATH=src python scripts/make_lexicon_review_queue.py \
        --input data/cijie_lexicon.tsv \
        --out reports/lexicon_v1/review_queue.tsv \
        --limit 400
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from cijie.lexicon_review import review_priority

COLUMNS = [
    "review_rank",
    "word",
    "zipf",
    "pos",
    "register",
    "concreteness",
    "stage_code",
    "cji",
    "confidence",
    "evidence_ratio",
    "review_priority",
    "reasons",
]


def main() -> int:
    ap = argparse.ArgumentParser(description="生成分级词库人工复核队列")
    ap.add_argument("--input", default="data/cijie_lexicon.tsv")
    ap.add_argument("--out", default="reports/lexicon_v1/review_queue.tsv")
    ap.add_argument("--limit", type=int, default=800)
    args = ap.parse_args()

    with Path(args.input).open("r", encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    ranked = []
    for row in rows:
        info = review_priority(row)
        ranked.append((info["review_priority"], float(row.get("zipf") or 0.0), row["word"], row, info))
    ranked.sort(key=lambda x: (-x[0], -x[1], x[2]))

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS, delimiter="\t")
        writer.writeheader()
        for i, (_, _, _, row, info) in enumerate(ranked[: args.limit], start=1):
            writer.writerow(
                {
                    "review_rank": i,
                    "word": row["word"],
                    "zipf": row["zipf"],
                    "pos": row["pos"],
                    "register": row["register"],
                    "concreteness": row["concreteness"],
                    "stage_code": row["stage_code"],
                    "cji": row["cji"],
                    "confidence": row["confidence"],
                    "evidence_ratio": row["evidence_ratio"],
                    "review_priority": info["review_priority"],
                    "reasons": info["reasons"],
                }
            )
    print(f"已生成复核队列 {min(args.limit, len(ranked))} 条 / 总计 {len(ranked)} 条 → {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
