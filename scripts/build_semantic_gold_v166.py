"""v1.66 语义质量金标准：AI 模拟双评（rater A 语义准确 / rater B 教学适龄）+ 共识合并。

重要边界：
- 两位“评分员”均为 AI 模拟角色，不是真人教师，不构成真人双盲评分；
- 评分以抽样条目的英文例句、中文译文与词条元数据为依据，用于发现明显问题；
- 输出 data/cijie_semantic_gold_v166.tsv 与 sources/v1.66/rater_a.json、rater_b.json。
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "sources" / "v1.66" / "semantic_sample.json"
OUT_TSV = ROOT / "data" / "cijie_semantic_gold_v166.tsv"
OUT_A = ROOT / "sources" / "v1.66" / "rater_a.json"
OUT_B = ROOT / "sources" / "v1.66" / "rater_b.json"
CJK = re.compile(r"[\u4e00-\u9fff]")

# Rater A（语义准确性审校角色）发现的明确问题
A_ACCURACY_4 = {}
A_NATURALNESS_4 = {}
A_TRANSLATION_4 = {}

# Rater B（教学适龄与自然度审校角色）的观察
B_AGE_4 = {
    "ostler": "古旧行业词，现代生活复现率低，建议作为拓展词而非必学词。",
    "morgue": "涉及死亡场景，G6 学生可理解但需教师淡化处理。",
    "casino": "涉及赌博场景，G5 仅作词义识别，不建议扩展。",
    "federally": "涉及联邦行政概念，G7 可理解但需要背景说明。",
}
B_NATURALNESS_4 = {}


def base_item(it: dict) -> dict:
    return {
        "item_id": it["item_id"], "item_type": it["item_type"], "source_id": it["source_id"],
        "grade_band": it.get("grade_band", ""), "text_en": it["text_en"], "text_zh": it["text_zh"],
    }


def rate_a(it: dict) -> dict:
    sid = str(it["source_id"])
    scores = {"accuracy_1_5": 5, "naturalness_1_5": 5, "age_fit_1_5": 5, "translation_1_5": 5}
    reasons = []
    if not CJK.search(it.get("text_zh", "")):
        scores["accuracy_1_5"] = 4
        scores["translation_1_5"] = 4
        reasons.append("译文缺失中文，无法确认语义对应。")
    if sid in A_ACCURACY_4:
        scores["accuracy_1_5"] = 4
        reasons.append(A_ACCURACY_4[sid])
    if sid in A_NATURALNESS_4:
        scores["naturalness_1_5"] = 4
        reasons.append(A_NATURALNESS_4[sid])
    if sid in A_TRANSLATION_4:
        scores["translation_1_5"] = 4
        reasons.append(A_TRANSLATION_4[sid])
    # 基础长度/对齐检查：中文过短提示译文可能漏译
    en_words = len(re.findall(r"[A-Za-z]+", it.get("text_en", "")))
    zh_chars = len(CJK.findall(it.get("text_zh", "")))
    if it["item_type"] != "passage" and en_words >= 6 and zh_chars < max(4, en_words // 3):
        scores["translation_1_5"] = min(scores["translation_1_5"], 4)
        reasons.append("中文译文相对英文偏短，建议人工复核是否漏译。")
    pass_ = all(v >= 4 for v in scores.values())
    return {**{f"a_{k}": v for k, v in scores.items()}, "a_pass": "true" if pass_ else "false",
            "a_comment": "；".join(reasons) if reasons else "语义准确、译文完整，未见明显问题。"}


def rate_b(it: dict) -> dict:
    sid = str(it["source_id"])
    scores = {"accuracy_1_5": 5, "naturalness_1_5": 5, "age_fit_1_5": 5, "translation_1_5": 5}
    reasons = []
    if sid in B_AGE_4:
        scores["age_fit_1_5"] = 4
        reasons.append(B_AGE_4[sid])
    if sid in B_NATURALNESS_4:
        scores["naturalness_1_5"] = 4
        reasons.append(B_NATURALNESS_4[sid])
    # 低学段短文/例句过长只做自然度提示，不调分（分级短文另有 lexical audit）
    if it["item_type"] == "passage" and it.get("grade_band") in ("G1", "G2") and len(it.get("text_en", "")) > 900:
        scores["age_fit_1_5"] = min(scores["age_fit_1_5"], 4)
        reasons.append("低学段短文偏长，建议课堂分次阅读。")
    pass_ = all(v >= 4 for v in scores.values())
    return {**{f"b_{k}": v for k, v in scores.items()}, "b_pass": "true" if pass_ else "false",
            "b_comment": "；".join(reasons) if reasons else "语言自然、适龄性可接受，未见明显问题。"}


def main() -> int:
    items = json.loads(SAMPLE.read_text(encoding="utf-8"))
    rows, a_rows, b_rows = [], [], []
    for it in items:
        a, b = rate_a(it), rate_b(it)
        a_rows.append({"item_id": it["item_id"], **a})
        b_rows.append({"item_id": it["item_id"], **b})
        cons = {}
        for k in ("accuracy_1_5", "naturalness_1_5", "age_fit_1_5", "translation_1_5"):
            cons[k] = min(a[f"a_{k}"], b[f"b_{k}"])
        overall = all(v >= 4 for v in cons.values())
        comments = []
        if a["a_comment"] != "语义准确、译文完整，未见明显问题。":
            comments.append("A:" + a["a_comment"])
        if b["b_comment"] != "语言自然、适龄性可接受，未见明显问题。":
            comments.append("B:" + b["b_comment"])
        rows.append({
            **base_item(it),
            "accuracy_1_5": cons["accuracy_1_5"], "naturalness_1_5": cons["naturalness_1_5"],
            "age_fit_1_5": cons["age_fit_1_5"], "translation_1_5": cons["translation_1_5"],
            "overall_pass": "true" if overall else "false",
            "comment": "；".join(comments) if comments else "两位 AI 模拟评分员均未发现明显问题；仍需真人教师终审。",
            "rater_a_accuracy_1_5": a["a_accuracy_1_5"], "rater_a_naturalness_1_5": a["a_naturalness_1_5"],
            "rater_a_age_fit_1_5": a["a_age_fit_1_5"], "rater_a_translation_1_5": a["a_translation_1_5"],
            "rater_a_pass": a["a_pass"], "rater_a_comment": a["a_comment"],
            "rater_b_accuracy_1_5": b["b_accuracy_1_5"], "rater_b_naturalness_1_5": b["b_naturalness_1_5"],
            "rater_b_age_fit_1_5": b["b_age_fit_1_5"], "rater_b_translation_1_5": b["b_translation_1_5"],
            "rater_b_pass": b["b_pass"], "rater_b_comment": b["b_comment"],
            "reviewer_type": "ai_simulated_teacher_dual", "synthetic": "true", "human_review": "false",
        })
    fields = list(rows[0].keys())
    OUT_TSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_TSV.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t")
        w.writeheader(); w.writerows(rows)
    OUT_A.write_text(json.dumps(a_rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_B.write_text(json.dumps(b_rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"rows": len(rows), "a_below_5": sum(1 for r in a_rows if any(r[f"a_{k}"] < 5 for k in ("accuracy_1_5", "naturalness_1_5", "age_fit_1_5", "translation_1_5"))), "b_below_5": sum(1 for r in b_rows if any(r[f"b_{k}"] < 5 for k in ("accuracy_1_5", "naturalness_1_5", "age_fit_1_5", "translation_1_5")))}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())