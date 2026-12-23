"""生成 v1.29(wangfreq 旧基线) → v1.30/v1.31(自有词频) 的学段迁移对照表（v1.31）。

仅输出 word / old_grade / new_grade / changed，不含任何旧词频数值。
用法：
    python scripts/grade_migration_v130.py \
        --old-lexicon <旧版词库tsv，可由 git show <rev>:data/cijie_lexicon.tsv 导出> \
        --new-lexicon data/cijie_lexicon.tsv \
        --out-tsv reports/v1.18/grade_migration_v129_to_v130.tsv \
        --out-json reports/v1.18/grade_migration_v129_to_v130.json
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_bands(path: Path) -> dict[str, str]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return {
            r["word"].strip().lower(): r.get("grade_band", "").strip()
            for r in csv.DictReader(fh, delimiter="\t")
            if r.get("word")
        }


def main() -> int:
    ap = argparse.ArgumentParser(description="生成学段迁移对照表")
    ap.add_argument("--old-lexicon", type=Path, required=True)
    ap.add_argument("--new-lexicon", type=Path, default=ROOT / "data" / "cijie_lexicon.tsv")
    ap.add_argument("--out-tsv", type=Path, default=ROOT / "reports" / "v1.18" / "grade_migration_v129_to_v130.tsv")
    ap.add_argument("--out-json", type=Path, default=ROOT / "reports" / "v1.18" / "grade_migration_v129_to_v130.json")
    args = ap.parse_args()

    old = load_bands(args.old_lexicon)
    new = load_bands(args.new_lexicon)
    shared = sorted(set(old) & set(new))
    rows = []
    matrix: dict[str, Counter] = {}
    for w in shared:
        o, n = old[w], new[w]
        matrix.setdefault(o, Counter())[n] += 1
        if o != n:
            rows.append({"word": w, "old_grade": o, "new_grade": n, "changed": "1"})
    changed = len(rows)
    by_grade_net = Counter()
    for r in rows:
        by_grade_net[r["old_grade"]] -= 1
        by_grade_net[r["new_grade"]] += 1

    args.out_tsv.parent.mkdir(parents=True, exist_ok=True)
    with args.out_tsv.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["word", "old_grade", "new_grade", "changed"], delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)

    summary = {
        "old_n": len(old),
        "new_n": len(new),
        "shared_n": len(shared),
        "changed_n": changed,
        "changed_ratio": round(changed / len(shared), 4) if shared else 0.0,
        "transition_matrix": {o: dict(sorted(c.items())) for o, c in sorted(matrix.items())},
        "net_change_by_grade": dict(sorted(by_grade_net.items())),
        "notes": [
            "old_grade 来自旧词频基线（v1.29 词库），new_grade 来自自有词频默认词库；只保留学段标签，不含旧词频数值。",
            "迁移表用于定位旧资料/旧预设需要人工复核的词，不表示旧学段是官方标准。",
        ],
    }
    args.out_json.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ("old_n", "new_n", "shared_n", "changed_n", "net_change_by_grade")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())