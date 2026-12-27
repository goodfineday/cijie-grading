"""v1.71 基础上，v1.76 新增 30 条 G4/G5 学段实词用法条（初/高中教学核心缺口实词）。

输入（全部纳入版本控制）：
- sources/v1.64/usage_base_1311.tsv：v1.63 末的 1,311 条基线；
- sources/v1.64/usage_new_*.txt：v1.64 新增 564 条；
- sources/v1.65/usage_new_*.txt：v1.65 新增 G6/G7 学术与高阶用法条；
- sources/v1.66/usage_new_*.txt：v1.66 新增 200 条中高频（top3000–5000）用法条；
- sources/v1.69/usage_new_*.txt：v1.69 新增 54 条 top3000 高频缺口用法条；
- sources/v1.70/usage_new_*.txt：v1.70 新增 160 条 G4/G5 学段用法条；
- sources/v1.71/usage_new_*.txt：v1.71 新增 284 条用法条（junior_core 缺口词 224 + G6/G7 60）。

处理：按批次顺序合并、同键幂等替换、词头/搭配/学段/例句/译文规则校验，
输出 data/cijie_usage_notes.tsv 与包内副本。该脚本不依赖 out/ 目录。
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
BATCH_DIRS = (
    ROOT / "sources" / "v1.64",
    ROOT / "sources" / "v1.65",
    ROOT / "sources" / "v1.66",
    ROOT / "sources" / "v1.67",
    ROOT / "sources" / "v1.68",
    ROOT / "sources" / "v1.69",
    ROOT / "sources" / "v1.70",
    ROOT / "sources" / "v1.71",
    ROOT / "sources" / "v1.75",
    ROOT / "sources" / "v1.76",
)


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


def load_batch_rows(grades: dict[str, str]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for base in BATCH_DIRS:
        files = sorted(base.glob("usage_new_*.txt"))
        if not files:
            raise SystemExit(f"no usage_new_*.txt found in {base}")
        for path in files:
            for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if not line.strip():
                    continue
                parts = line.split("|")
                if len(parts) != len(NEW_FIELDS):
                    raise SystemExit(f"{path}:{lineno}: expected {len(NEW_FIELDS)} fields, got {len(parts)}")
                row = {k: v.strip() for k, v in zip(NEW_FIELDS, parts)}
                row["word"] = row["word"].lower()
                row["pos"] = canonical_usage_pos(row["pos"])
                head = grades.get(row["word"], "")
                if head not in GRADE_ORDER:
                    raise SystemExit(f"{path}:{lineno}: word not in lexicon: {row['word']}")
                colloc = infer_collocation_grade(row["collocation"], grades, head)
                row["grade_band"] = max([head, colloc], key=GRADE_ORDER.index)
                rows.append(row)
    return rows


def main() -> int:
    data_path = ROOT / "data" / "cijie_usage_notes.tsv"
    grades = load_grade_map(ROOT / "data" / "cijie_lexicon.tsv")
    base_path = ROOT / "sources" / "v1.64" / "usage_base_1311.tsv"
    with base_path.open("r", encoding="utf-8-sig", newline="") as fh:
        base_rows = [{k: (row.get(k) or "").strip() for k in USAGE_COLUMNS} for row in csv.DictReader(fh, delimiter="\t")]
    base_rows = [r for r in base_rows if r["word"] and r["collocation"]]
    new_rows = load_batch_rows(grades)

    merged = list(base_rows)
    for row in new_rows:
        key = (row["word"], row["collocation"].lower())
        merged = [r for r in merged if (r["word"].lower(), r["collocation"].lower()) != key]
        merged.append(row)

    # v1.66 AI 模拟双评抽检后的 1 条定点修复：sharp 原搭配标签“sharp + noun”与表语例句不匹配。
    for row in merged:
        if row["word"].lower() == "sharp" and row["collocation"].strip().lower() == "sharp + noun":
            row["collocation"] = "sharp enough to"
            row["collocation_zh"] = "锋利得足以……"
            row["l1_pitfall_zh"] = "sharp 可指刀刃锋利或感官敏锐；sharp enough to do 表示锋利（或敏锐）得足以做某事。"
            row["example_original"] = "The knife is sharp enough to cut bread."
            row["example_zh"] = "这把刀很锋利，足以切开面包。"

    zh_re = re.compile(r"[\u4e00-\u9fff]")
    problems: list[str] = []
    for r in new_rows:
        for col in ("collocation_zh", "l1_pitfall_zh", "example_zh"):
            if not zh_re.search(r[col]):
                problems.append(f"NO_ZH {r['word']} {col}")
    for label, keyfn, source_rows in (
        ("DUP_EXAMPLE", lambda r: r["example_original"].lower().strip(), merged),
        ("DUP_EXAMPLE_ZH", lambda r: r["example_zh"].strip(), merged),
        ("DUP_COLLOCATION", lambda r: r["word"].lower() + "||" + r["collocation"].lower().strip(), merged),
    ):
        seen: dict[str, str] = {}
        for r in source_rows:
            k = keyfn(r)
            if k in seen and seen[k] != r["word"]:
                problems.append(f"{label} {r['word']} vs {seen[k]} | {k}")
            seen.setdefault(k, r["word"])

    issues = validate_usage_notes(merged, lexicon_grades=grades)
    for item in issues[:80]:
        print("ISSUE", item)
    for p in problems[:40]:
        print("PROBLEM", p)
    counts: dict[str, int] = {}
    for r in merged:
        counts[r["grade_band"]] = counts.get(r["grade_band"], 0) + 1
    print(f"base={len(base_rows)} new_batches={len(new_rows)} merged={len(merged)} words={len({r['word'] for r in merged})}")
    print("by_grade", dict(sorted(counts.items())))
    if issues or problems:
        print(f"TOTAL issues={len(issues)} problems={len(problems)}")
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


