"""从 FrequencyWords en_full.txt 生成 lexicon 级 word,count,zipf 映射（v1.28）。"""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--en-full", type=Path, required=True)
    ap.add_argument("--lexicon", type=Path, default=ROOT / "data" / "cijie_lexicon.tsv")
    ap.add_argument("--out", type=Path, default=ROOT / "data" / "external" / "frequencywords_en_zipf.tsv")
    args = ap.parse_args()
    cnt = {}
    with args.en_full.open("r", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            p = line.split()
            if len(p) >= 2 and p[1].isdigit():
                cnt[p[0].lower()] = int(p[1])
    total = sum(cnt.values())
    rows = list(csv.DictReader(args.lexicon.open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    missing = 0
    with args.out.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["word", "count", "zipf"])
        for r in rows:
            wd = r["word"]
            c = cnt.get(wd.lower(), 0)
            if c == 0:
                missing += 1
            z = round(math.log10(c / total * 1_000_000.0) + 3.0, 4) if c > 0 else 2.0
            w.writerow([wd, c, z])
    print(f"wrote {len(rows)} rows, missing={missing}, total_tokens={total}")


if __name__ == "__main__":
    main()