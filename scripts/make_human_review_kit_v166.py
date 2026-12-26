"""v1.66 真人审校工具包：生成可直接发给真人教师的盲评工作表与使用说明。

工作表不预填任何分数（避免 AI 评分锚定真人）；不冒充真人数据。
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "sources" / "v1.66" / "semantic_sample.json"
OUT_TSV = ROOT / "reports" / "v1.18" / "human_review_worksheet_v166.tsv"
OUT_JSON = ROOT / "reports" / "v1.18" / "human_review_kit_v166.json"


def main() -> int:
    items = json.loads(SAMPLE.read_text(encoding="utf-8"))
    fields = ["item_id", "item_type", "source_id", "grade_band", "text_en", "text_zh", "meta",
              "reviewer_id", "review_date", "accuracy_1_5", "naturalness_1_5", "age_fit_1_5", "translation_1_5",
              "overall_pass", "comment"]
    OUT_TSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_TSV.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t")
        w.writeheader()
        for it in items:
            w.writerow({**{k: it.get(k, "") for k in ("item_id", "item_type", "source_id", "grade_band", "text_en", "text_zh", "meta")},
                        "reviewer_id": "", "review_date": "", "accuracy_1_5": "", "naturalness_1_5": "",
                        "age_fit_1_5": "", "translation_1_5": "", "overall_pass": "", "comment": ""})
    summary = {
        "version": "1.66.0",
        "worksheet": str(OUT_TSV.relative_to(ROOT)).replace("\\", "/"),
        "rows": len(items),
        "by_type": {t: sum(1 for i in items if i["item_type"] == t) for t in sorted({i["item_type"] for i in items})},
        "instructions": "至少 2 位真人教师独立填写四位评分列（1-5 整数）与 comment；不得查看 AI 评分或其他评分员结果；完成后运行 scripts/analyze_human_review_v166.py 汇总。",
        "synthetic": False,
        "note": "工作表为空白真人采集工具，不代表已经获得真人数据；任何 AI 模拟分不得填入冒充真人。",
    }
    OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"worksheet": str(OUT_TSV), "rows": len(items)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())