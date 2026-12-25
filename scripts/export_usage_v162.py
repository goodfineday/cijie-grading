"""v1.62 用法易错层导出与全量规范化。

v1.61 的 export 脚本只对新增 553 条重算学段，导致 v1.52–v1.54 中 8 条用法
的 grade_band 低于词头学段；同时验证只做宽松子串判断，放过 hard/hardly。
v1.62 起对全部 1,311 条统一：
- grade_band = max(词头在词库中的学段, 搭配中实词最高学段)；
- pos 映射为与词库一致的受控简写（article→art 等）；
- 同步修复 hard / Mother's Day / serious 三条历史用法内容；
- 使用升级后的严格 validate_usage_notes（词边界、学段、例句、大小写、词性）。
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

EXPECTED_ROWS = 1311
TOKEN_RE = re.compile(r"[a-zA-Z][a-zA-Z'-]*")

# 历史内容修正表：按 (word, 旧/新搭配, pos) 兼容幂等重跑。
_FIX_HARD = {
    "word": "hard", "pos": "adjective", "collocation": "hard to do", "collocation_zh": "很难做",
    "l1_pitfall_zh": "hard to do 中 hard 是形容词，后接动词原形", "register": "neutral",
    "example_original": "This question is hard to answer.",
    "example_zh": "这个问题很难回答。",
}
_FIX_MOTHER = {
    "word": "mother", "pos": "noun", "collocation": "Mother's Day", "collocation_zh": "母亲节",
    "l1_pitfall_zh": "Mother's Day 是节日专名，Mother 和 Day 首字母都大写", "register": "neutral",
    "example_original": "We made a card for Mother's Day.",
    "example_zh": "我们为母亲节做了一张卡片。",
}
_FIX_SERIOUS = {
    "word": "serious", "pos": "adjective", "collocation": "serious + noun", "collocation_zh": "严重的；认真的",
    "l1_pitfall_zh": "serious 是形容词，seriously 是副词", "register": "neutral",
    "example_original": "This is a serious problem for the whole team.",
    "example_zh": "这对整个团队来说是个严重的问题。",
}


def load_grade_map(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            w = (row.get("word") or "").strip().lower()
            g = (row.get("grade_band") or "").strip().upper()
            if w and g in GRADE_ORDER:
                out[w] = g
    return out


def infer_collocation_grade(collocation: str, grades: dict[str, str], fallback: str) -> str:
    found = [grades[t] for t in TOKEN_RE.findall((collocation or "").lower()) if t in grades]
    if not found:
        return fallback
    return max(found, key=GRADE_ORDER.index)


def normalize_row(raw: dict[str, str], grades: dict[str, str]) -> dict[str, str]:
    row = {k: str(raw.get(k) or "").strip() for k in USAGE_COLUMNS}
    row["word"] = row["word"].lower()
    row["pos"] = canonical_usage_pos(row["pos"])
    head_grade = grades.get(row["word"], row.get("grade_band", "") or "G3")
    colloc_grade = infer_collocation_grade(row["collocation"], grades, head_grade)
    if head_grade not in GRADE_ORDER:
        head_grade = row.get("grade_band", "G3")
    row["grade_band"] = max([head_grade, colloc_grade], key=GRADE_ORDER.index)
    return row


def apply_historical_fixes(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    seen_keys: set[tuple[str, str]] = set()
    hard_fixed = False
    mother_fixed = False
    serious_fixed = False
    for r in rows:
        w = r["word"].strip().lower()
        col = r["collocation"].strip()
        if w == "hard" and col.lower() == "hardly ever":
            if not hard_fixed:
                out.append(dict(_FIX_HARD)); hard_fixed = True
            continue
        if w == "hard" and col.lower() == "hard to do":
            out.append(dict(_FIX_HARD)); hard_fixed = True
            continue
        if w == "mother" and col.lower() == "mother's day":
            if not mother_fixed:
                out.append(dict(_FIX_MOTHER)); mother_fixed = True
            continue
        if w == "mother" and col == "Mother's Day":
            out.append(dict(_FIX_MOTHER)); mother_fixed = True
            continue
        if w == "time" and col.lower() == "spend time doing":
            fixed = dict(r)
            fixed["example_original"] = "She spends her time reading every evening."
            out.append(fixed)
            continue
        if w == "serious" and col.lower() == "serious + noun":
            if not serious_fixed:
                fixed = dict(r)
                fixed["example_original"] = _FIX_SERIOUS["example_original"]
                fixed["pos"] = _FIX_SERIOUS["pos"]
                out.append(fixed); serious_fixed = True
            continue
        key = (w, col.lower())
        if key in seen_keys:
            continue
        seen_keys.add(key)
        out.append(r)
    for flag, payload in ((hard_fixed, _FIX_HARD), (mother_fixed, _FIX_MOTHER), (serious_fixed, _FIX_SERIOUS)):
        if not flag:
            raise SystemExit(f"missing expected historical row to fix: {payload['collocation']}")
    return out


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
    if len(existing) != EXPECTED_ROWS:
        raise SystemExit(f"expected {EXPECTED_ROWS} rows before normalization, got {len(existing)}")
    fixed = apply_historical_fixes(existing)
    if len(fixed) != EXPECTED_ROWS:
        raise SystemExit(f"expected {EXPECTED_ROWS} rows after fixes, got {len(fixed)}")
    merged = [normalize_row(r, grades) for r in fixed]

    # 二次去重（修正后 key 可能变化）
    seen: set[tuple[str, str]] = set()
    deduped = []
    for r in merged:
        key = (r["word"], r["collocation"].lower())
        if key in seen:
            raise SystemExit(f"duplicate usage key after normalization: {key}")
        seen.add(key)
        deduped.append(r)
    merged = deduped

    issues = validate_usage_notes(merged, lexicon_grades=grades)
    if issues:
        for item in issues[:40]:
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
    by_pos: dict[str, int] = {}
    for r in merged:
        by_band[r["grade_band"]] = by_band.get(r["grade_band"], 0) + 1
        by_pos[r["pos"]] = by_pos.get(r["pos"], 0) + 1
    print(f"usage rows={len(merged)} words={len({r['word'] for r in merged})}")
    print("by_grade_band=", dict(sorted(by_band.items())))
    print("by_pos=", dict(sorted(by_pos.items())))
    print(f"written {data_path} and {pkg_copy}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
