"""验证高阶学术/文学词与熟词僻义检查集（独立原创抽样，不使用教材或商业词表）。

输出：reports/v1.13/advanced_check.json
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

STAGE_ORDER = ["S1", "S2", "S3", "S4", "S5", "S6"]
STAGE_INDEX = {s: i for i, s in enumerate(STAGE_ORDER)}


def load_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def evaluate(lexicon_path: Path) -> dict:
    lex = {r["word"]: r for r in load_tsv(lexicon_path)}

    adv_rows = load_tsv(Path("data/validation/advanced_check.tsv"))
    poly_rows = load_tsv(Path("data/validation/polysemy_collocation.tsv"))

    adv_present = []
    adv_missing = []
    for row in adv_rows:
        item = lex.get(row["word"])
        if item is None:
            adv_missing.append(row["word"])
            continue
        stage = item["stage_code"]
        adv_present.append(
            {
                "word": row["word"],
                "category": row["category"],
                "expected_min_stage": row["expected_min_stage"],
                "stage_code": stage,
                "cji": float(item["cji"]),
                "meets_min": STAGE_INDEX[stage]
                >= STAGE_INDEX[row["expected_min_stage"]],
            }
        )

    poly_present = []
    poly_missing = []
    for row in poly_rows:
        item = lex.get(row["word"])
        if item is None:
            poly_missing.append(row["word"])
            continue
        stage = item["stage_code"]
        poly_present.append(
            {
                "word": row["word"],
                "expected_max_stage": row["expected_max_stage"],
                "stage_code": stage,
                "cji": float(item["cji"]),
                "meets_max": STAGE_INDEX[stage]
                <= STAGE_INDEX[row["expected_max_stage"]],
            }
        )

    adv_stage_counts = Counter(x["stage_code"] for x in adv_present)
    poly_stage_counts = Counter(x["stage_code"] for x in poly_present)

    def pct(num: int, den: int) -> float:
        return round(num / den, 4) if den else 0.0

    return {
        "lexicon": str(lexicon_path),
        "advanced": {
            "n_total": len(adv_rows),
            "n_present": len(adv_present),
            "coverage": pct(len(adv_present), len(adv_rows)),
            "missing": adv_missing,
            "stage_counts": {s: adv_stage_counts.get(s, 0) for s in STAGE_ORDER},
            "s5_s6_share": pct(
                adv_stage_counts.get("S5", 0) + adv_stage_counts.get("S6", 0),
                len(adv_present),
            ),
            "meets_min_share": pct(
                sum(x["meets_min"] for x in adv_present), len(adv_present)
            ),
            "mean_cji": round(
                sum(x["cji"] for x in adv_present) / len(adv_present), 2
            )
            if adv_present
            else None,
            "below_min": [x for x in adv_present if not x["meets_min"]],
        },
        "polysemy_collocation": {
            "n_total": len(poly_rows),
            "n_present": len(poly_present),
            "coverage": pct(len(poly_present), len(poly_rows)),
            "missing": poly_missing,
            "stage_counts": {s: poly_stage_counts.get(s, 0) for s in STAGE_ORDER},
            "meets_max_share": pct(
                sum(x["meets_max"] for x in poly_present), len(poly_present)
            ),
            "mean_cji": round(
                sum(x["cji"] for x in poly_present) / len(poly_present), 2
            )
            if poly_present
            else None,
            "above_max": [x for x in poly_present if not x["meets_max"]],
        },
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lexicon", default="data/cijie_lexicon.tsv")
    ap.add_argument("--out", default="reports/v1.13/advanced_check.json")
    args = ap.parse_args()

    result = evaluate(Path(args.lexicon))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
