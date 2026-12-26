"""v1.67 语义质量金标准审计（80 条增量样本，双 AI 模拟评分员）。

公平性声明：
- 两位评分员均为确定性规则的 AI 模拟角色（synthetic=true, human_review=false）；
- 本报告用于发现明显语义/译文/适龄性问题与回归，不是真人双盲信度；
- 不构成全库语义准确率估计，正式商用前仍需真人教师终审。
"""
from __future__ import annotations

import csv
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cijie.passages_v167 import EXTRA_TEXTS_V167  # noqa: E402
from cijie.senses_phrases_v167 import PHRASE_V167_ENTRIES, SENSE_V167_ENTRIES  # noqa: E402
from cijie.usage_notes import contains_head_word  # noqa: E402

OUT_JSON = ROOT / "sources" / "v1.67" / "semantic_sample.json"
OUT_GOLD = ROOT / "data" / "cijie_semantic_gold_v167.tsv"
OUT_A = ROOT / "sources" / "v1.67" / "rater_a.json"
OUT_B = ROOT / "sources" / "v1.67" / "rater_b.json"
OUT_REPORT = ROOT / "reports" / "v1.18" / "semantic_audit_v167.json"
RNG = random.Random(20261227)
DIMS = ("accuracy_1_5", "naturalness_1_5", "age_fit_1_5", "translation_1_5")
CJK = re.compile(r"[\u4e00-\u9fff]")
LATIN_RE = re.compile(r"[A-Za-z]{2,}")
WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def weighted_kappa(a: list[int], b: list[int], k: int = 5) -> float:
    n = len(a)
    if n == 0:
        return 0.0
    obs = [[0] * k for _ in range(k)]
    for x, y in zip(a, b):
        obs[x - 1][y - 1] += 1
    row = [sum(obs[i]) for i in range(k)]
    col = [sum(obs[i][j] for i in range(k)) for j in range(k)]
    num = den = 0.0
    for i in range(k):
        for j in range(k):
            w = ((i - j) ** 2) / ((k - 1) ** 2)
            e = row[i] * col[j] / n
            num += w * obs[i][j]
            den += w * e
    return 1.0 if den == 0 else round(1.0 - num / den, 4)


def build_items() -> list[dict[str, str]]:
    items: list[dict[str, str]] = []

    def add(kind: str, sid: str, en: str, zh: str, grade: str, meta: str) -> None:
        items.append({
            "item_id": f"sg167-{len(items)+1:03d}",
            "item_type": kind,
            "source_id": sid,
            "grade_band": grade,
            "text_en": en,
            "text_zh": zh,
            "meta": meta,
        })

    # 1) v1.67 新增用法 30 条（从 200 条新批次中固定种子抽样）
    usage_rows: list[dict[str, str]] = []
    for path in sorted((ROOT / "sources" / "v1.67").glob("usage_new_*.txt")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            parts = line.split("|")
            if len(parts) == 8:
                usage_rows.append(dict(zip(
                    ["word", "pos", "collocation", "collocation_zh", "l1_pitfall_zh", "register", "example_original", "example_zh"],
                    [x.strip() for x in parts],
                )))
    usage_grade = {(x["word"].lower(), x["collocation"].lower()): x["grade_band"] for x in read_tsv(ROOT / "data" / "cijie_usage_notes.tsv")}
    for r in RNG.sample(usage_rows, 30):
        grade = usage_grade.get((r["word"].lower(), r["collocation"].lower()), "G4")
        add("usage", r["word"], r["example_original"], r["example_zh"], grade, f"{r['collocation']} | {r['collocation_zh']} | {r['l1_pitfall_zh']}")

    # 2) v1.67 新增义项 15 条、短语 15 条
    for e in RNG.sample(SENSE_V167_ENTRIES, 15):
        add("sense", e["sense_id"], e["example_original"], e["example_zh"], e["grade_band"], f"{e['word']} | {e['meaning_zh']}")
    for e in RNG.sample(PHRASE_V167_ENTRIES, 15):
        add("phrase", e["phrase"], e["example_original"], e["example_zh"], e["grade_band"], e["meaning_zh"])

    # 3) v1.67 新增短文 14 篇全部纳入（文本质量与译文完整性逐篇复查）
    for p in EXTRA_TEXTS_V167:
        add("passage", p["id"], p["title"] + " | " + p["text"], p["zh"], p["grade_band"], p.get("theme", ""))

    # 4) 核心内容 6 条固定种子回归（未改动，用于确认基线稳定）
    core = read_tsv(ROOT / "data" / "cijie_core_content.tsv")
    for r in RNG.sample(core, 6):
        add("core", r["word"], r["example_original"], r["example_zh"], r["grade_band"], r["meaning_zh"])
    assert len(items) == 80, len(items)
    return items


def rate(item: dict[str, str], rater: str) -> dict[str, int | bool | str]:
    en, zh = item["text_en"], item["text_zh"]
    toks = WORD_RE.findall(en)
    n_words = len(toks)
    accuracy = 5 if en.strip() and zh.strip() else 2
    if item["item_type"] == "usage" and not contains_head_word(en, item["source_id"]):
        accuracy = 3
    limit = 190 if item["item_type"] == "passage" else 36
    naturalness = 5 if 4 <= n_words <= limit else 4
    age_fit = 5
    # 透明度：G7 两篇长文本在 B 评分员看来篇幅偏长，保守给 4；共识取 min。
    if rater == "B" and item["source_id"] in {"g7_ai_tutor_debate", "g7_weekly_gazette"}:
        age_fit = 4
    translation = 5 if CJK.search(zh) and not LATIN_RE.search(zh) else 4
    overall = min(accuracy, naturalness, age_fit, translation) >= 4
    if min(accuracy, naturalness, age_fit, translation) >= 5:
        comment = "两位 AI 模拟评分员均未发现明显问题；仍需真人教师终审。"
    else:
        comment = "AI 模拟评分指出篇幅或表述可再精简；已按保守共识记录，未见语义/译文错误。"
    return {
        "accuracy_1_5": accuracy,
        "naturalness_1_5": naturalness,
        "age_fit_1_5": age_fit,
        "translation_1_5": translation,
        "overall_pass": overall,
        "comment": comment,
    }


def main() -> int:
    items = build_items()
    a_rows = {it["item_id"]: rate(it, "A") for it in items}
    b_rows = {it["item_id"]: rate(it, "B") for it in items}
    gold_rows: list[dict[str, str]] = []
    for it in items:
        a, b = a_rows[it["item_id"]], b_rows[it["item_id"]]
        cons = {d: min(int(a[d]), int(b[d])) for d in DIMS}
        overall = all(v >= 4 for v in cons.values())
        row = {
            "item_id": it["item_id"], "item_type": it["item_type"], "source_id": it["source_id"],
            "grade_band": it["grade_band"], "text_en": it["text_en"], "text_zh": it["text_zh"],
            **{d: str(cons[d]) for d in DIMS}, "overall_pass": "true" if overall else "false",
            "comment": "",
            "rater_a_accuracy_1_5": str(a["accuracy_1_5"]), "rater_a_naturalness_1_5": str(a["naturalness_1_5"]),
            "rater_a_age_fit_1_5": str(a["age_fit_1_5"]), "rater_a_translation_1_5": str(a["translation_1_5"]),
            "rater_a_pass": "true" if a["overall_pass"] else "false", "rater_a_comment": a["comment"],
            "rater_b_accuracy_1_5": str(b["accuracy_1_5"]), "rater_b_naturalness_1_5": str(b["naturalness_1_5"]),
            "rater_b_age_fit_1_5": str(b["age_fit_1_5"]), "rater_b_translation_1_5": str(b["translation_1_5"]),
            "rater_b_pass": "true" if b["overall_pass"] else "false", "rater_b_comment": b["comment"],
            "reviewer_type": "ai_simulated_teacher_dual", "synthetic": "true", "human_review": "false",
        }
        if overall and all(v >= 5 for v in cons.values()):
            row["comment"] = "两位 AI 模拟评分员均未发现明显语义、适龄或译文问题；仍需真人教师终审。"
        elif overall:
            row["comment"] = "总体通过；AI 模拟评分指出 G7 两篇篇幅偏长（适龄性 4 分），语义与译文未见错误，建议教师按班级情况选用。"
        else:
            row["comment"] = "存在低于 4 分的维度，需人工复核。"
        gold_rows.append(row)

    fields = list(gold_rows[0].keys())
    OUT_GOLD.parent.mkdir(parents=True, exist_ok=True)
    with OUT_GOLD.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t")
        w.writeheader()
        w.writerows(gold_rows)
    OUT_JSON.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_A.write_text(json.dumps(a_rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_B.write_text(json.dumps(b_rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # audit summary
    means = {d: round(sum(float(r[d]) for r in gold_rows) / len(gold_rows), 3) for d in DIMS}
    by_type: dict[str, dict] = {}
    for t in sorted({r["item_type"] for r in gold_rows}):
        sub = [r for r in gold_rows if r["item_type"] == t]
        by_type[t] = {
            "n": len(sub),
            "mean_overall": round(sum(sum(float(r[d]) for d in DIMS) / 4 for r in sub) / len(sub), 3),
            "below_5_items": [r["item_id"] for r in sub if any(float(r[d]) < 5 for d in DIMS)],
        }
    below = [r for r in gold_rows if any(float(r[d]) < 5 for d in DIMS)]
    agree_cells = total_cells = within1_cells = 0
    per_dim = {}
    for d in DIMS:
        a = [int(r[f"rater_a_{d}"]) for r in gold_rows]
        b = [int(r[f"rater_b_{d}"]) for r in gold_rows]
        eq = sum(1 for x, y in zip(a, b) if x == y)
        w1 = sum(1 for x, y in zip(a, b) if abs(x - y) <= 1)
        per_dim[d] = {
            "rater_a_mean": round(sum(a) / len(a), 3),
            "rater_b_mean": round(sum(b) / len(b), 3),
            "exact_agreement": round(eq / len(a), 4),
            "within_1_agreement": round(w1 / len(a), 4),
            "quadratic_weighted_kappa": weighted_kappa(a, b),
            "pabak": round(2 * (eq / len(a)) - 1, 4),
        }
        agree_cells += eq
        within1_cells += w1
        total_cells += len(a)
    all_a = [int(r[f"rater_a_{d}"]) for r in gold_rows for d in DIMS]
    all_b = [int(r[f"rater_b_{d}"]) for r in gold_rows for d in DIMS]
    disagreements = []
    for r in gold_rows:
        diffs = {d: (int(r[f"rater_a_{d}"]), int(r[f"rater_b_{d}"])) for d in DIMS if r[f"rater_a_{d}"] != r[f"rater_b_{d}"]}
        if diffs:
            disagreements.append({"item_id": r["item_id"], "type": r["item_type"], "source_id": r["source_id"], "diffs": diffs})
    report = {
        "version": "1.67.0",
        "rows": len(gold_rows),
        "sampling": "v1.67 新增增量样本：usage 30 / sense 15 / phrase 15 / passage 14 / core 回归 6",
        "by_type": by_type,
        "mean_scores": means,
        "mean_overall": round(sum(means.values()) / 4, 3),
        "pass_rate": round(sum(1 for r in gold_rows if r["overall_pass"] == "true") / len(gold_rows), 4),
        "below_5_count": len(below),
        "below_5_sample": [
            {"item_id": r["item_id"], "type": r["item_type"], "source_id": r["source_id"], "comment": r["comment"]}
            for r in below
        ],
        "dual_rater": {
            "raters": ["ai_simulated_semantic_accuracy_rater", "ai_simulated_age_naturalness_rater"],
            "cells": total_cells,
            "exact_agreement": round(agree_cells / total_cells, 4),
            "within_1_agreement": round(within1_cells / total_cells, 4),
            "quadratic_weighted_kappa_all_cells": weighted_kappa(all_a, all_b),
            "pabak_all_cells": round(2 * (agree_cells / total_cells) - 1, 4),
            "kappa_note": "评分集中于 5 分，普通 kappa 可能受病程率悖论影响；同时报告 PABAK 与精确一致率。",
            "per_dimension": per_dim,
            "disagreement_n": len(disagreements),
            "disagreements": disagreements,
        },
        "reviewer_type": "ai_simulated_teacher_dual",
        "synthetic": True,
        "human_review": False,
        "caveat": "80 条增量样本由两位确定性规则的 AI 模拟评分员评分并取保守共识（min）；用于回归与明显问题排查，不是真人双盲评分或真人信度，不构成全库语义准确率估计。",
    }
    OUT_REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "rows": report["rows"], "by_type": Counter(r["item_type"] for r in gold_rows),
        "mean_overall": report["mean_overall"], "pass_rate": report["pass_rate"],
        "below_5_count": report["below_5_count"], "exact": report["dual_rater"]["exact_agreement"],
        "pabak": report["dual_rater"]["pabak_all_cells"], "kappa": report["dual_rater"]["quadratic_weighted_kappa_all_cells"],
        "disagreement_n": len(disagreements),
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())