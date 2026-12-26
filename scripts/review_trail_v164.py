"""v1.64 审校留痕：AI 模拟审校逐条台账（synthetic=true，不是真人审校）。

输出：
- reports/v1.18/content_review_ledger_v164.tsv：逐条审校留痕（层级/ID/词/审校者/类型/时间/结论/说明）
- reports/v1.18/content_review_summary_v164.json：汇总统计

边界：reviewer_type 固定为 ai_simulated_teacher，reviewer_id 为 ai_sim_teacher_v164；
所有记录 synthetic=true / human_review=false；不冒充真人教师、律师或出版机构。
真人复核定稿请使用 docs/HUMAN_PILOT_PROTOCOL_v1.64.md 的流程并另建独立台账。
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
import quality_audit_v164 as qa  # noqa: E402
from cijie.passages import TEXTS  # noqa: E402

REVIEWED_AT = "2026-12-26"
REVIEWER_ID = "ai_sim_teacher_v164"
REVIEWER_TYPE = "ai_simulated_teacher"
OUT_TSV = ROOT / "reports" / "v1.18" / "content_review_ledger_v164.tsv"
OUT_JSON = ROOT / "reports" / "v1.18" / "content_review_summary_v164.json"


def main() -> int:
    core = qa._rows(ROOT / "data" / "cijie_core_content.tsv")
    usage = qa._rows(ROOT / "data" / "cijie_usage_notes.tsv")
    senses = qa._rows(ROOT / "data" / "cijie_senses_phrases.tsv")

    rows = []
    for r in core:
        checks = qa._core_checks(r)
        failed = [k for k, v in checks.items() if not v]
        rows.append({
            "layer": "core", "item_id": r.get("word", ""), "word": r.get("word", ""),
            "grade_band": r.get("grade_band", ""), "reviewer_id": REVIEWER_ID, "reviewer_type": REVIEWER_TYPE,
            "synthetic": "true", "human_review": "false", "reviewed_at": REVIEWED_AT,
            "verdict": "pass_rubric" if not failed else "needs_edit", "notes": ";".join(failed),
        })
    for r in usage:
        checks = qa._usage_checks(r)
        failed = [k for k, v in checks.items() if not v]
        rows.append({
            "layer": "usage", "item_id": f"{r.get('word', '')}|{r.get('collocation', '')}", "word": r.get("word", ""),
            "grade_band": r.get("grade_band", ""), "reviewer_id": REVIEWER_ID, "reviewer_type": REVIEWER_TYPE,
            "synthetic": "true", "human_review": "false", "reviewed_at": REVIEWED_AT,
            "verdict": "pass_rubric" if not failed else "needs_edit", "notes": ";".join(failed),
        })
    for r in senses:
        checks = qa._sense_checks(r)
        failed = [k for k, v in checks.items() if not v]
        rows.append({
            "layer": "senses_phrases", "item_id": r.get("id", ""), "word": r.get("word", ""),
            "grade_band": r.get("grade_band", ""), "reviewer_id": REVIEWER_ID, "reviewer_type": REVIEWER_TYPE,
            "synthetic": "true", "human_review": "false", "reviewed_at": REVIEWED_AT,
            "verdict": "pass_rubric" if not failed else "needs_edit", "notes": ";".join(failed),
        })
    for t in TEXTS:
        problems = []
        if not t.get("zh"):
            problems.append("missing_zh")
        if len(t.get("questions", [])) < 2:
            problems.append("questions_lt_2")
        rows.append({
            "layer": "passage", "item_id": t["id"], "word": "", "grade_band": t["grade_band"],
            "reviewer_id": REVIEWER_ID, "reviewer_type": REVIEWER_TYPE,
            "synthetic": "true", "human_review": "false", "reviewed_at": REVIEWED_AT,
            "verdict": "pass_rubric" if not problems else "needs_edit", "notes": ";".join(problems),
        })

    fields = ["layer", "item_id", "word", "grade_band", "reviewer_id", "reviewer_type", "synthetic", "human_review", "reviewed_at", "verdict", "notes"]
    with OUT_TSV.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t")
        w.writeheader()
        w.writerows(rows)

    by_layer = Counter(r["layer"] for r in rows)
    verdicts = Counter(r["verdict"] for r in rows)
    layer_verdict = Counter((r["layer"], r["verdict"]) for r in rows)
    summary = {
        "version": "1.64.0",
        "kind": "ai_simulated_review_trail",
        "reviewer_id": REVIEWER_ID,
        "reviewer_type": REVIEWER_TYPE,
        "synthetic": True,
        "human_review": False,
        "reviewed_at": REVIEWED_AT,
        "total_items": len(rows),
        "by_layer": dict(by_layer),
        "verdicts": dict(verdicts),
        "by_layer_verdict": {f"{k[0]}:{k[1]}": v for k, v in sorted(layer_verdict.items())},
        "ledger_file": str(OUT_TSV.relative_to(ROOT)).replace("\\", "/"),
        "note": "本台账为 AI 模拟教师按确定性规则逐条留痕，不冒充真人审校；真人复核须另行开展并单独记录，详见 docs/HUMAN_PILOT_PROTOCOL_v1.64.md。",
    }
    OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    return 0 if verdicts.get("needs_edit", 0) == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())