"""为外部人工评分生成匿名评分表与协调者映射表（纯标准库）。

用法（仓库根目录）：
    python scripts/make_rating_sheets.py \
        --input data/anchor_lexicon.tsv \
        --out reports/external_kit \
        --raters 3 --seed 42

输出：
  rater_1.csv ... rater_N.csv   评分者用表：blind_id, word, difficulty_1_6, confidence_1_5, notes
  blind_key.csv                 协调者留存：blind_id, word, refer_stage（不得发给评分者）
  README.txt                    使用说明与导入格式
"""

from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path


def read_words(path: Path) -> list[dict[str, str]]:
    text = path.read_text(encoding="utf-8-sig")
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if not lines:
        raise ValueError("输入词表为空")
    first = lines[0]
    delimiter = "\t" if "\t" in first else ","
    reader = csv.DictReader(lines, delimiter=delimiter)
    fieldnames = [f.strip().lower() for f in (reader.fieldnames or [])]
    if "word" not in fieldnames:
        raise ValueError("输入词表需要 word 列")
    rows = []
    for raw in reader:
        row = {(k or "").strip().lower(): (v or "").strip() for k, v in raw.items()}
        if row.get("word"):
            rows.append(row)
    if not rows:
        raise ValueError("输入词表没有有效 word")
    return rows


def write_rating_sheets(
    rows: list[dict[str, str]],
    out_dir: Path,
    *,
    raters: int = 3,
    seed: int = 42,
) -> dict[str, int]:
    if raters < 2:
        raise ValueError("raters 至少为 2")
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    idx = list(range(len(rows)))
    rng.shuffle(idx)
    blind_ids = {i: f"W{i + 1:04d}" for i in range(len(rows))}
    key_path = out_dir / "blind_key.csv"
    with key_path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["blind_id", "word", "refer_stage"])
        for i in idx:
            w.writerow([blind_ids[i], rows[i]["word"], rows[i].get("expect_stage", "")])
    for r in range(1, raters + 1):
        order = idx[:]
        rng.shuffle(order)
        path = out_dir / f"rater_{r}.csv"
        with path.open("w", encoding="utf-8-sig", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(
                ["blind_id", "word", "difficulty_1_6", "confidence_1_5", "notes"]
            )
            for i in order:
                w.writerow([blind_ids[i], rows[i]["word"], "", "", ""])
    readme = out_dir / "README.txt"
    readme.write_text(
        "外部盲评工具包（自动生成）\n"
        "1. 把 rater_1.csv ... rater_N.csv 分别发给独立评分者；不要发送 blind_key.csv。\n"
        "2. 评分者只看到 blind_id、word 与 1–6 难度分，不看到算法分、锚点阶段或他人评分。\n"
        "3. 回收后按 blind_id 汇总为 ratings.csv：第一列为 blind_id，其余每列一名评分者（数值 1–6）。\n"
        "4. 一致性：python -m cijie irr ratings.csv --level ordinal\n"
        "5. 学习者作答导入见 docs/EXTERNAL_VALIDATION_KIT.md 的 Rasch 模板。\n",
        encoding="utf-8",
    )
    return {"n_words": len(rows), "n_raters": raters}


def main() -> int:
    ap = argparse.ArgumentParser(description="生成外部盲评评分表")
    ap.add_argument("--input", default="data/anchor_lexicon.tsv")
    ap.add_argument("--out", default="reports/external_kit")
    ap.add_argument("--raters", type=int, default=3)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    info = write_rating_sheets(
        read_words(Path(args.input)), Path(args.out), raters=args.raters, seed=args.seed
    )
    print(
        f"已生成 {info['n_raters']} 份评分表（{info['n_words']} 词）→ {args.out}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())