"""汇总真人审校工作表：校验两位真人评分员填写完整性并计算一致性。

用法：
    python scripts/analyze_human_review_v173.py 路径/审校员A.tsv 路径/审校员B.tsv
输出：reports/v1.18/human_review_summary_v173.json（仅当输入确为真人填写数据时才有统计意义）。
本脚本不生成任何伪造真人分数；未填写的空白工作表会被拒绝。
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIMS = ("human_accuracy_1_5", "human_naturalness_1_5", "human_age_fit_1_5", "human_translation_1_5")
OUT = ROOT / "reports" / "v1.18" / "human_review_summary_v173.json"


def qwk(a: list[int], b: list[int], k: int = 5) -> float:
    n = len(a)
    obs = [[0] * k for _ in range(k)]
    for x, y in zip(a, b):
        obs[x - 1][y - 1] += 1
    row = [sum(obs[i]) for i in range(k)]
    col = [sum(obs[i][j] for i in range(k)) for j in range(k)]
    num = den = 0.0
    for i in range(k):
        for j in range(k):
            w = ((i - j) ** 2) / ((k - 1) ** 2)
            num += w * obs[i][j]
            den += w * row[i] * col[j] / n
    return 1.0 if den == 0 else round(1 - num / den, 4)


def load(path: Path) -> dict[str, dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    out = {}
    reviewers = set()
    for r in rows:
        if not str(r.get("human_rater_id", "")).strip():
            raise SystemExit(f"{path.name}: {r.get('item_id')} 缺少 human_rater_id，拒绝汇总匿名/空白工作表。")
        reviewers.add(r["human_rater_id"].strip())
        vals = [str(r.get(d, "")).strip() for d in DIMS]
        if any(not v for v in vals):
            raise SystemExit(f"{path.name}: {r.get('item_id')} 存在未填评分列，拒绝汇总空白/不完整工作表。")
        try:
            nums = [int(v) for v in vals]
        except ValueError:
            raise SystemExit(f"{path.name}: {r.get('item_id')} 评分必须为 1-5 整数。")
        if any(n < 1 or n > 5 for n in nums):
            raise SystemExit(f"{path.name}: {r.get('item_id')} 评分超出 1-5。")
        out[r["item_id"]] = r
    if len(reviewers) != 1:
        raise SystemExit(f"{path.name}: 一个工作表只能对应一位评分员，当前发现 {sorted(reviewers)}。")
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("rater_a")
    ap.add_argument("rater_b")
    args = ap.parse_args()
    a, b = load(Path(args.rater_a)), load(Path(args.rater_b))
    ids = sorted(set(a) & set(b))
    if not ids:
        raise SystemExit("两位评分员没有共同 item_id，无法汇总。")
    per_dim = {}
    all_a, all_b = [], []
    for d in DIMS:
        xa = [int(a[i][d]) for i in ids]
        xb = [int(b[i][d]) for i in ids]
        eq = sum(1 for x, y in zip(xa, xb) if x == y)
        per_dim[d] = {
            "rater_a_mean": round(sum(xa) / len(xa), 3), "rater_b_mean": round(sum(xb) / len(xb), 3),
            "exact_agreement": round(eq / len(xa), 4), "quadratic_weighted_kappa": qwk(xa, xb),
            "pabak": round(2 * (eq / len(xa)) - 1, 4),
        }
        all_a.extend(xa); all_b.extend(xb)
    eq_all = sum(1 for x, y in zip(all_a, all_b) if x == y)
    report = {
        "version": "1.73.0", "common_items": len(ids), "reviewer_a": str(args.rater_a), "reviewer_b": str(args.rater_b),
        "reviewer_a_id": sorted({a[i]["human_rater_id"].strip() for i in ids})[0],
        "reviewer_b_id": sorted({b[i]["human_rater_id"].strip() for i in ids})[0],
        "per_dimension": per_dim, "exact_agreement_all_cells": round(eq_all / len(all_a), 4),
        "quadratic_weighted_kappa_all_cells": qwk(all_a, all_b),
        "pabak_all_cells": round(2 * (eq_all / len(all_a)) - 1, 4),
        "reviewer_type": "human_teacher", "synthetic": False, "human_review": True,
        "note": "仅汇总本次传入的真人填写文件；不代表全库效度，也不能与 AI 模拟评分混用。",
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "per_dimension"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
