"""v1.64 用法易错层扩容：合并 564 条新用法并严格校验。

- 输入：out/v164/usage_new_01..08.txt（8 列：word|pos|collocation|collocation_zh|
  l1_pitfall_zh|register|example_original|example_zh）
- 学段：grade_band = max(词头在词库中的学段, 搭配中实词最高学段)
- 校验：逐条验证覆盖 usage_targets_564.txt 全部目标词；validate_usage_notes 全量校验；
  例句/搭配/译文重复检查；写回 data 与包内副本。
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

from cijie.usage_notes import (  # noqa: E402
    GRADE_ORDER,
    USAGE_COLUMNS,
    canonical_usage_pos,
    validate_usage_notes,
)

TOKEN_RE = re.compile(r"[a-zA-Z][a-zA-Z'-]*")
NEW_FIELDS = [
    "word", "pos", "collocation", "collocation_zh", "l1_pitfall_zh",
    "register", "example_original", "example_zh",
]
BASE_ROWS = 1311
TARGET_COUNT = 564


def load_grade_map(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            w = (row.get("word") or "").strip().lower()
            g = (row.get("grade_band") or "").strip().upper()
            if w and g in GRADE_ORDER and w not in out:
                out[w] = g
    return out


def infer_collocation_grade(collocation: str, grades: dict[str, str], fallback: str) -> str:
    found = [grades[t] for t in TOKEN_RE.findall((collocation or "").lower()) if t in grades]
    if not found:
        return fallback
    return max(found, key=GRADE_ORDER.index)


def load_new_rows(grades: dict[str, str]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    files = sorted((ROOT / "sources" / "v1.64").glob("usage_new_*.txt"))
    if not files:
        raise SystemExit("no usage_new_*.txt found")
    for path in files:
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            parts = line.split("|")
            if len(parts) != len(NEW_FIELDS):
                raise SystemExit(f"{path.name}:{lineno}: expected {len(NEW_FIELDS)} fields, got {len(parts)}")
            row = {k: v.strip() for k, v in zip(NEW_FIELDS, parts)}
            row["word"] = row["word"].lower()
            row["pos"] = canonical_usage_pos(row["pos"])
            head = grades.get(row["word"], "")
            if head not in GRADE_ORDER:
                raise SystemExit(f"{path.name}:{lineno}: word not in lexicon: {row['word']}")
            colloc = infer_collocation_grade(row["collocation"], grades, head)
            row["grade_band"] = max([head, colloc], key=GRADE_ORDER.index)
            rows.append(row)
    return rows


def main() -> int:
    data_path = ROOT / "data" / "cijie_usage_notes.tsv"
    grades = load_grade_map(ROOT / "data" / "cijie_lexicon.tsv")
    targets = [
        ln.split("|")[0].strip().lower()
        for ln in (ROOT / "sources" / "v1.64" / "usage_targets_564.txt").read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    with data_path.open("r", encoding="utf-8-sig", newline="") as fh:
        existing = [{k: (row.get(k) or "").strip() for k in USAGE_COLUMNS} for row in csv.DictReader(fh, delimiter="\t")]
    existing = [r for r in existing if r["word"] and r["collocation"]]
    existing_words = {r["word"].lower() for r in existing}
    existing_keys = {(r["word"].lower(), r["collocation"].lower()) for r in existing}
    new_rows = load_new_rows(grades)

    if len(new_rows) != TARGET_COUNT:
        print(f"NOTE new rows={len(new_rows)} targets={len(targets)}")
    missing = [w for w in targets if w not in {r["word"] for r in new_rows}]
    extra = sorted({r["word"] for r in new_rows} - set(targets))
    if missing:
        print("MISSING", len(missing), missing)
    if extra:
        print("EXTRA (not in targets)", len(extra), extra)

    # 与已有数据合并（幂等：新行若已存在则替换同键行）
    new_by_key = {(r["word"], r["collocation"].lower()): r for r in new_rows}
    dup_new = len(new_rows) - len(new_by_key)
    if dup_new:
        raise SystemExit(f"duplicate keys inside new rows: {dup_new}")
    overlap = sorted(existing_keys & set(new_by_key))
    if overlap:
        print("OVERLAP with existing rows:", len(overlap), overlap[:10])
    merged = [r for r in existing if (r["word"].lower(), r["collocation"].lower()) not in new_by_key]
    merged.extend(new_rows)

    # 逐条轻量检查
    zh_re = re.compile(r"[\u4e00-\u9fff]")
    for r in new_rows:
        for col in ("collocation_zh", "l1_pitfall_zh", "example_zh"):
            if not zh_re.search(r[col]):
                print("NO_ZH", r["word"], col, r[col])
    seen_ex: dict[str, str] = {}
    for r in merged:
        ex = r["example_original"].lower().strip()
        if ex in seen_ex and seen_ex[ex] != r["word"]:
            print("DUP_EXAMPLE", r["word"], "vs", seen_ex[ex], "|", r["example_original"])
        seen_ex[ex] = r["word"]
    seen_zh: dict[str, str] = {}
    for r in merged:
        z = r["example_zh"].strip()
        if z in seen_zh and seen_zh[z] != r["word"]:
            print("DUP_EXAMPLE_ZH", r["word"], "vs", seen_zh[z], "|", z)
        seen_zh[z] = r["word"]

    issues = validate_usage_notes(merged, lexicon_grades=grades)
    if issues:
        for item in issues[:80]:
            print("ISSUE", item)
        print(f"TOTAL ISSUES {len(issues)}")
    print(f"existing={len(existing)} new={len(new_rows)} merged={len(merged)} words={len({r['word'] for r in merged})}")
    if missing or issues:
        return 1
    with data_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=USAGE_COLUMNS, delimiter="\t")
        writer.writeheader()
        writer.writerows(merged)
    pkg = SRC / "cijie" / "data" / "cijie_usage_notes.tsv"
    pkg.write_bytes(data_path.read_bytes())
    print("written", data_path, "and", pkg)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())