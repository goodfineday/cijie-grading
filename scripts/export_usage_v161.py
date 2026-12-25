"""把 v1.61 用法易错层（553 条）并入 v1.52–v1.54 用法库（758 条），导出并校验 TSV。

- grade_band 按搭配中实词在词库中的最高学段自动计算；
- 词头保持小写；去重键为 (word.lower(), collocation.lower())；
- 同步写入 data/ 与 src/cijie/data/（UTF-8 BOM）；
- 规则校验失败或计数不符时以非零码退出。
"""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cijie.usage_notes import USAGE_COLUMNS, validate_usage_notes  # noqa: E402
from cijie.usage_notes_v161 import USAGE_V161_ROWS  # noqa: E402

GRADE_ORDER = ["G1", "G2", "G3", "G4", "G5", "G6", "G7"]
TOKEN_RE = re.compile(r"[a-zA-Z][a-zA-Z'-]*")
BASE_COUNT = 758
ADD_COUNT = 553


def load_grade_map(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            w = (row.get("word") or "").strip().lower()
            g = (row.get("grade_band") or "").strip().upper()
            if w and g in GRADE_ORDER:
                out[w] = g
    return out


def infer_grade(collocation: str, grades: dict[str, str], fallback: str) -> str:
    found = [grades[t] for t in TOKEN_RE.findall(collocation.lower()) if t in grades]
    if not found:
        return fallback
    return max(found, key=GRADE_ORDER.index)


def main() -> int:
    data_path = ROOT / "data" / "cijie_usage_notes.tsv"
    if not data_path.exists():
        raise SystemExit(f"missing {data_path}")
    grades = load_grade_map(ROOT / "data" / "cijie_lexicon.tsv")

    with data_path.open("r", encoding="utf-8-sig", newline="") as fh:
        existing = [
            {k: (row.get(k) or "").strip() for k in USAGE_COLUMNS}
            for row in csv.DictReader(fh, delimiter="\t")
        ]
    existing = [r for r in existing if r["word"] and r["collocation"]]
    v161_words = {str(x.get("word") or "").strip().lower() for x in USAGE_V161_ROWS}
    # v1.61 词头与 v1.52–v1.54 基础 758 条完全不相交；按词头剔除可保证改写搭配后重跑仍幂等
    existing = [r for r in existing if r["word"].lower() not in v161_words]
    if len(existing) != BASE_COUNT:
        raise SystemExit(f"expected {BASE_COUNT} base v1.52-v1.54 rows, got {len(existing)}")

    seen = {(r["word"].lower(), r["collocation"].lower()) for r in existing}
    merged = list(existing)
    added = 0
    for raw in USAGE_V161_ROWS:
        row = {k: str(raw.get(k) or "").strip() for k in USAGE_COLUMNS}
        row["word"] = row["word"].lower()
        row["grade_band"] = infer_grade(row["collocation"], grades, grades.get(row["word"], "G3"))
        key = (row["word"], row["collocation"].lower())
        if key in seen:
            raise SystemExit(f"duplicate usage key: {key}")
        seen.add(key)
        merged.append(row)
        added += 1
    if added != ADD_COUNT:
        raise SystemExit(f"expected {ADD_COUNT} new rows, got {added}")

    issues = validate_usage_notes(merged)
    if issues:
        for item in issues[:30]:
            print("ISSUE", item)
        raise SystemExit(f"usage validation failed: {len(issues)} issue(s)")

    with data_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=USAGE_COLUMNS, delimiter="\t")
        writer.writeheader()
        writer.writerows(merged)
    pkg_copy = SRC / "cijie" / "data" / "cijie_usage_notes.tsv"
    pkg_copy.parent.mkdir(parents=True, exist_ok=True)
    pkg_copy.write_bytes(data_path.read_bytes())

    by_band: dict[str, int] = {}
    by_reg: dict[str, int] = {}
    for r in merged:
        by_band[r["grade_band"]] = by_band.get(r["grade_band"], 0) + 1
        by_reg[r["register"]] = by_reg.get(r["register"], 0) + 1
    print(f"usage rows={len(merged)} words={len({r['word'] for r in merged})}")
    print("by_grade_band=", dict(sorted(by_band.items())))
    print("by_register=", dict(sorted(by_reg.items())))
    print(f"written {data_path} and {pkg_copy}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

