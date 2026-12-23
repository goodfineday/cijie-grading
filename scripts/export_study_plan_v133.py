"""导出 N 天学习计划（原创间隔排程）。"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from cijie.study_plan import build_study_plan

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lexicon", type=Path, default=ROOT / "data" / "cijie_lexicon.tsv")
    ap.add_argument("--band", default="G5")
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--daily-new", type=int, default=20)
    ap.add_argument("--out", type=Path, default=ROOT / "reports" / "v1.18" / "study_plan_v133.json")
    args = ap.parse_args()
    with args.lexicon.open("r", encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    plan = build_study_plan(rows, band=None if args.band == "ALL" else args.band, days=args.days, daily_new=args.daily_new)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: plan[k] for k in ("schema", "band", "days", "daily_new", "introduced_total", "review_events_total")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())