"""v1.77 教师证据回收分析：未填写时如实返回 awaiting_human_data。"""
from __future__ import annotations
import csv, json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REP = ROOT / "reports" / "v1.18"


def rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def mean(xs): return round(sum(xs) / len(xs), 3) if xs else None


def main() -> int:
    rv = rows(REP / "teacher_review_worksheet_v177.tsv")
    pw = rows(REP / "teacher_pairwise_difficulty_v177.tsv")
    dims = ["accuracy_1_5", "naturalness_1_5", "age_fit_1_5", "translation_1_5"]
    completed = []
    for r in rv:
        vals = []
        for d in dims:
            try: vals.append(float(r[d]))
            except Exception: pass
        if len(vals) == 4 and r.get("teacher_id", "").strip():
            completed.append(r)
    pw_done = [r for r in pw if r.get("harder_word_A_or_B_or_equal", "").strip() and r.get("teacher_id", "").strip()]
    report = {
        "version": "1.77.0", "kind": "human_teacher_review_analysis", "synthetic": False, "human_review": bool(completed or pw_done),
        "status": "awaiting_human_data" if not completed and not pw_done else "human_data_present",
        "teacher_review_assignments": len(rv), "teacher_review_completed": len(completed),
        "pairwise_assignments": len(pw), "pairwise_completed": len(pw_done),
        "note": "未填写时所有统计为空；不得把空白表或 AI 模拟数据冒充真人证据。",
    }
    if completed:
        report["means"] = {d: mean([float(r[d]) for r in completed]) for d in dims}
        report["overall_mean"] = mean([sum(float(r[d]) for d in dims) / 4 for r in completed])
        report["pass_ge_4"] = round(sum(1 for r in completed if sum(float(r[d]) for d in dims) / 4 >= 4) / len(completed), 4)
        report["by_type"] = {t: len([r for r in completed if r["item_type"] == t]) for t in sorted({r["item_type"] for r in completed})}
        # overlap agreement: same item reviewed by 2 teachers, exact mean rounded half-point only descriptive
        by_item = defaultdict(list)
        for r in completed: by_item[r["item_id"]].append(r)
        overlaps = {k: v for k, v in by_item.items() if len({x["teacher_id"] for x in v}) >= 2}
        report["double_reviewed_items"] = len(overlaps)
        if overlaps:
            agree = 0; pairs = 0
            for k, v in overlaps.items():
                a, b = v[0], v[1]
                for d in dims:
                    pairs += 1; agree += int(a[d] == b[d])
            report["exact_cell_agreement"] = round(agree / pairs, 4) if pairs else None
    if pw_done:
        consistent = 0; directional = 0
        for r in pw_done:
            ans = r["harder_word_A_or_B_or_equal"].strip().upper()
            if ans in ("A", "B", "E"):
                directional += 1
                if ans == "E" or (ans == "B" and r["band_b"] > r["band_a"]) or (ans == "A" and r["band_a"] > r["band_b"]):
                    consistent += 1
        report["pairwise_directional_answers"] = directional
        report["pairwise_greater_band_judged_harder_pct"] = round(consistent / directional * 100, 2) if directional else None
    (REP / "teacher_review_analysis_v177.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())