"""v1.76 扩展 AI 模拟审校（800 条分层样本，其中 20% 双规则代理评分员复核）。

重要声明：
- 两位“评分员”均为确定性规则的 AI 模拟代理（synthetic=true, human_review=false）；
- 本报告用于扩大机检覆盖、发现结构性风险与生成真人复核工作表，
  不是真人双评，也不是全库语义准确率的无偏估计；
- 正式对外证据仍需真人教师双评与真实学生试点。
"""
from __future__ import annotations

import csv
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cijie.usage_notes import contains_head_word  # noqa: E402

RNG = random.Random(20261270)
GRADES = ["G1", "G2", "G3", "G4", "G5", "G6", "G7"]
WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
LATIN_RE = re.compile(r"[A-Za-z]{2,}")
DIMS = ("accuracy_1_5", "naturalness_1_5", "age_fit_1_5", "translation_1_5")

OUT_SAMPLE = ROOT / "sources" / "v1.76" / "review_sample.json"
OUT_A = ROOT / "sources" / "v1.76" / "review_rater_a.json"
OUT_B = ROOT / "sources" / "v1.76" / "review_rater_b.json"
OUT_REPORT = ROOT / "reports" / "v1.18" / "ai_human_sim_review_v176.json"
OUT_SHEET = ROOT / "reports" / "v1.18" / "human_review_worksheet_v176.tsv"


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
            num += w * obs[i][j]
            den += w * row[i] * col[j] / n
    return 1.0 if den == 0 else round(1.0 - num / den, 4)


def pabak_binary(a: list[int], b: list[int]) -> float:
    n = len(a)
    if n == 0:
        return 0.0
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    return round(2 * po - 1, 4)


def build_items() -> list[dict[str, str]]:
    items: list[dict[str, str]] = []

    def add(kind: str, sid: str, en: str, zh: str, grade: str, meta: str, extra: dict | None = None) -> None:
        row = {
            "item_id": f"rv176-{len(items)+1:03d}",
            "item_type": kind,
            "source_id": sid,
            "grade_band": grade,
            "text_en": en,
            "text_zh": zh,
            "meta": meta,
        }
        if extra:
            row.update(extra)
        items.append(row)

    core = read_tsv(ROOT / "data" / "cijie_core_content.tsv")
    by_grade = defaultdict(list)
    for r in core:
        by_grade[r["grade_band"]].append(r)
    for g in GRADES:
        for r in RNG.sample(sorted(by_grade[g], key=lambda x: x["word"]), 40):
            add("core", r["word"], r["example_original"], r["example_zh"], g, r["meaning_zh"])

    usage = read_tsv(ROOT / "data" / "cijie_usage_notes.tsv")
    by_grade = defaultdict(list)
    for r in usage:
        by_grade[r["grade_band"]].append(r)
    for g in GRADES:
        for r in RNG.sample(sorted(by_grade[g], key=lambda x: (x["word"], x["collocation"])), 35):
            add("usage", r["word"], r["example_original"], r["example_zh"], g,
                f"{r['collocation']} | {r['collocation_zh']} | {r['l1_pitfall_zh']}")

    sp = read_tsv(ROOT / "data" / "cijie_senses_phrases.tsv")
    for kind in ("sense", "phrase"):
        rows = sorted([r for r in sp if r["type"] == kind], key=lambda x: x["id"])
        for r in RNG.sample(rows, 92):
            add(kind, r["id"], r["example_original"], r["example_zh"], r["grade_band"],
                f"{r['text']} | {r['meaning_zh']}")

    from cijie.passages import TEXTS

    pq = json.loads((ROOT / "reports" / "v1.18" / "passage_quality_v176.json").read_text(encoding="utf-8"))
    detail = {}
    for g, rows_ in pq["details_by_band"].items():
        for x in rows_:
            detail[x["id"]] = x
    for p in sorted(TEXTS, key=lambda x: x["id"]):
        d = detail.get(p["id"], {})
        add("passage", p["id"], p["title"] + " | " + p["text"], p["zh"], p["grade_band"],
            f"{p.get('theme', '')} | questions={len(p.get('questions', []))}",
            {"above_grade_ratio": d.get("above_grade_ratio", 0.0), "words": d.get("words", 0)})
    assert len(items) == 800, len(items)
    return items


def _clip(n: int) -> int:
    return max(1, min(5, n))


def rate_a(item: dict) -> dict:
    en, zh = item["text_en"], item["text_zh"]
    kind = item["item_type"]
    toks = WORD_RE.findall(en)
    n_words = len(toks)
    has_zh = bool(CJK_RE.search(zh))
    score = 5
    if not has_zh:
        score -= 2
    if kind != "passage":
        target = item["source_id"]
        if kind == "core" and not contains_head_word(en, target):
            score -= 1
        if kind == "usage" and not contains_head_word(en, target):
            score -= 1
        if kind == "sense":
            head = item["meta"].split("|")[0].strip()
            if not contains_head_word(en, head):
                score -= 1
        if kind == "phrase":
            head = item["meta"].split("|")[0].strip().split()[0]
            if not contains_head_word(en, head):
                score -= 1
    accuracy = _clip(score)

    limits = {"G1": 12, "G2": 14, "G3": 17, "G4": 20, "G5": 22, "G6": 26, "G7": 30}
    limit = limits.get(item["grade_band"], 24)
    if kind == "passage":
        naturalness = 5 if n_words <= limit * 8 and len(en) > 20 else 4
    else:
        naturalness = 5 if 4 <= n_words <= limit else 4

    if kind == "passage":
        agr = float(item.get("above_grade_ratio", 0.0))
        age_fit = 5 if agr <= 0.12 else (4 if agr <= 0.2 else 3)
    else:
        age_fit = 5 if n_words <= limit else 4

    ratio = len(CJK_RE.findall(zh)) / max(1, n_words)
    translation = 5
    if not has_zh:
        translation = 1
    elif not (0.35 <= ratio <= 2.4):
        translation = 4
    return {"accuracy_1_5": accuracy, "naturalness_1_5": naturalness, "age_fit_1_5": age_fit, "translation_1_5": translation}


def rate_b(item: dict, opening_counts: Counter) -> dict:
    en, zh = item["text_en"], item["text_zh"]
    kind = item["item_type"]
    n_words = len(WORD_RE.findall(en))
    sents = [s.strip() for s in re.split(r"[.!?]+", en.strip()) if s.strip()]
    avg_sent = n_words / max(1, len(sents))
    has_zh = bool(CJK_RE.search(zh))
    ratio = len(CJK_RE.findall(zh)) / max(1, n_words)

    accuracy = 5 if has_zh and n_words >= 3 else 3
    if kind == "passage":
        if "questions=" in item["meta"] and int(item["meta"].split("questions=")[1]) < 2:
            accuracy -= 1
        accuracy = _clip(accuracy)

    punct = 5
    if en and en[0].islower():
        punct -= 1
    if "  " in en or " ," in en or " ." in en:
        punct -= 1
    if en.count('"') % 2 or en.count("(") != en.count(")"):
        punct -= 1
    opening = " ".join(w.lower() for w in WORD_RE.findall(en)[:3])
    if kind != "passage" and opening_counts.get(opening, 0) > 12:
        punct -= 1
    naturalness = _clip(punct)

    sent_limits = {"G1": 9, "G2": 11, "G3": 13, "G4": 16, "G5": 19, "G6": 22, "G7": 26}
    age_fit = 5 if avg_sent <= sent_limits.get(item["grade_band"], 20) else 4

    translation = 5
    if not has_zh:
        translation = 1
    elif LATIN_RE.search(zh) or not (0.35 <= ratio <= 2.4):
        translation = 4
    return {"accuracy_1_5": accuracy, "naturalness_1_5": naturalness, "age_fit_1_5": age_fit, "translation_1_5": translation}


def main() -> int:
    items = build_items()
    OUT_SAMPLE.parent.mkdir(parents=True, exist_ok=True)
    OUT_SAMPLE.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    opening_counts: Counter = Counter()
    for it in items:
        if it["item_type"] != "passage":
            opening_counts[" ".join(w.lower() for w in WORD_RE.findall(it["text_en"])[:3])] += 1

    ra = {it["item_id"]: rate_a(it) for it in items}
    # 20% 分层双评：每个题型按 20% 抽样，由第二位规则代理独立评分
    RNG2 = random.Random(20261271)
    double_ids = set()
    for kind in ("core", "usage", "sense", "phrase", "passage"):
        ids = [it["item_id"] for it in items if it["item_type"] == kind]
        k = max(1, round(len(ids) * 0.2))
        double_ids.update(RNG2.sample(ids, k))
    rb = {it["item_id"]: rate_b(it, opening_counts) for it in items if it["item_id"] in double_ids}
    OUT_A.write_text(json.dumps(ra, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_B.write_text(json.dumps(rb, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    rows = []
    for it in items:
        a = ra[it["item_id"]]
        b = rb.get(it["item_id"])
        consensus = {d: (min(a[d], b[d]) if b else a[d]) for d in DIMS}
        overall = round(sum(consensus.values()) / len(DIMS), 4)
        rows.append({"item": it, "a": a, "b": b, "double_rated": b is not None, "consensus": consensus, "overall": overall})

    n = len(rows)
    drows = [r for r in rows if r["double_rated"]]
    dn = len(drows)
    exact_cells = sum(1 for r in drows for d in DIMS if r["a"][d] == r["b"][d])
    cells = dn * len(DIMS)
    ab = [r["a"]["accuracy_1_5"] for r in drows]
    bb = [r["b"]["accuracy_1_5"] for r in drows]
    below4 = [r for r in rows if r["overall"] < 4]
    by_type = {}
    for kind in ("core", "usage", "sense", "phrase", "passage"):
        sub = [r for r in rows if r["item"]["item_type"] == kind]
        by_type[kind] = {
            "n": len(sub),
            "mean_overall": round(sum(r["overall"] for r in sub) / len(sub), 4) if sub else None,
            "pass_rate_ge4": round(sum(1 for r in sub if r["overall"] >= 4) / len(sub), 4) if sub else None,
        }
    flagged = [
        {
            "item_id": r["item"]["item_id"],
            "item_type": r["item"]["item_type"],
            "source_id": r["item"]["source_id"],
            "grade_band": r["item"]["grade_band"],
            "overall": r["overall"],
            "consensus": r["consensus"],
            "text_en": r["item"]["text_en"][:180],
            "text_zh": r["item"]["text_zh"][:120],
        }
        for r in sorted(below4, key=lambda x: x["overall"])[:40]
    ]
    report = {
        "version": "1.76.0",
        "kind": "rule_based_ai_simulated_expanded_review",
        "synthetic": True,
        "human_review": False,
        "reviewer_type": "rule_based_ai_simulated_proxy_dual",
        "sample_size": n,
        "double_rated_n": dn,
        "double_rated_pct": round(dn / n, 4),
        "double_rated_method": "stratified 20% per item type, second rule-based simulated rater",
        "by_type": by_type,
        "overall_mean": round(sum(r["overall"] for r in rows) / n, 4),
        "pass_rate_ge4": round(sum(1 for r in rows if r["overall"] >= 4) / n, 4),
        "below_4_count": len(below4),
        "all_5_rate": round(sum(1 for r in rows if all(r["consensus"][d] == 5 for d in DIMS)) / n, 4),
        "consensus_lt5_by_dimension": {d: sum(1 for r in rows if r["consensus"][d] < 5) for d in DIMS},
        "exact_cell_agreement_double_rated": round(exact_cells / cells, 4),
        "cells": cells,
        "pabak_accuracy_binary": pabak_binary(ab, bb),
        "weighted_kappa_accuracy": weighted_kappa(ab, bb),
        "flagged_examples": flagged,
        "interpretation": "规则代理只覆盖可机检维度（目标词出现、译文存在与长度比例、标点、句长、模板开头、短文题量与超学段词比例），不能替代真人语义/教学适龄性审校；below_4 条目应优先进入真人复核队列。",
        "note": "本报告为 AI 模拟规则审校，synthetic=true / human_review=false；不得作为真人双评或全库错误率证据。",
    }
    OUT_REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    fields = [
        "item_id", "item_type", "source_id", "grade_band",
        "text_en", "text_zh", "meta",
        "human_rater_id", "human_accuracy_1_5", "human_naturalness_1_5",
        "human_age_fit_1_5", "human_translation_1_5", "human_comment", "human_review_date",
    ]
    OUT_SHEET.parent.mkdir(parents=True, exist_ok=True)
    with OUT_SHEET.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t")
        w.writeheader()
        for it in items:
            w.writerow({
                "item_id": it["item_id"], "item_type": it["item_type"], "source_id": it["source_id"],
                "grade_band": it["grade_band"], "text_en": it["text_en"], "text_zh": it["text_zh"], "meta": it["meta"],
                "human_rater_id": "", "human_accuracy_1_5": "", "human_naturalness_1_5": "",
                "human_age_fit_1_5": "", "human_translation_1_5": "", "human_comment": "", "human_review_date": "",
            })
    print(json.dumps({k: report[k] for k in ("sample_size", "overall_mean", "pass_rate_ge4", "below_4_count", "exact_cell_agreement_double_rated", "pabak_accuracy_binary", "weighted_kappa_accuracy")}, ensure_ascii=False))
    print("by_type", json.dumps(by_type, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
