"""v1.65 原创分级短文质量审计：长度、译文、题目、词汇难度与内部重复。

只读诊断；所有统计均为本项目内部指标，不等同于外部评审或真人审校。
"""
from __future__ import annotations

import csv
import json
import re
from collections import Counter
from pathlib import Path

from cijie.lemmatize import candidate_lemmas
from cijie.passages import TEXTS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "v1.18" / "passage_quality_v165.json"
GRADES = ["G1", "G2", "G3", "G4", "G5", "G6", "G7"]
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")


def rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def lemma_for(tok: str, lexicon: dict[str, str]) -> str | None:
    t = tok.lower()
    if t in lexicon:
        return t
    for c in candidate_lemmas(t):
        if c in lexicon:
            return c
    return None


def main() -> int:
    lex = {r["word"].strip().lower(): r["grade_band"].strip().upper() for r in rows(ROOT / "data" / "cijie_lexicon.tsv")}
    by_band = {g: [] for g in GRADES}
    unknown_counter: Counter[str] = Counter()
    above_counter: Counter[str] = Counter()
    total_words = 0
    total_known = 0
    total_above = 0
    for t in TEXTS:
        g = t["grade_band"]
        gi = GRADES.index(g)
        toks = WORD_RE.findall(t.get("text", ""))
        lem = [lemma_for(x, lex) for x in toks]
        known = sum(1 for x in lem if x)
        above = sum(1 for x in lem if x and GRADES.index(lex[x]) > gi)
        unknown = [toks[i].lower() for i, x in enumerate(lem) if not x]
        unknown_counter.update(unknown)
        above_counter.update(x for x in lem if x and GRADES.index(lex[x]) > gi)
        total_words += len(toks)
        total_known += known
        total_above += above
        qs = t.get("questions", [])
        by_band[g].append({
            "id": t["id"],
            "title": t.get("title", ""),
            "words": len(toks),
            "sentences": len(re.findall(r"[.!?]+", t.get("text", ""))),
            "zh_has_cjk": bool(CJK_RE.search(t.get("zh", ""))),
            "zh_len": len(CJK_RE.findall(t.get("zh", ""))),
            "questions": len(qs),
            "questions_with_answer": sum(1 for q in qs if (q.get("answer") or "").strip()),
            "known_ratio": round(known / len(toks), 4) if toks else 0.0,
            "above_grade_ratio": round(above / known, 4) if known else 0.0,
            "unknown_words": sorted(set(unknown))[:12],
        })
    # 内部重复（4-gram 及以上）
    grams = Counter()
    for t in TEXTS:
        w = [x.lower() for x in WORD_RE.findall(t.get("text", ""))]
        for n in (5, 8):
            for i in range(max(0, len(w) - n + 1)):
                grams[(n, " ".join(w[i:i + n]))] += 1
    repeated = [(k, v) for k, v in grams.items() if v > 1]
    per_band = {}
    for g in GRADES:
        items = by_band[g]
        per_band[g] = {
            "n": len(items),
            "mean_words": round(sum(x["words"] for x in items) / len(items), 1) if items else 0,
            "min_words": min((x["words"] for x in items), default=0),
            "max_words": max((x["words"] for x in items), default=0),
            "all_have_zh": all(x["zh_has_cjk"] for x in items),
            "all_have_2q": all(x["questions"] >= 2 and x["questions_with_answer"] == x["questions"] for x in items),
            "mean_known_ratio": round(sum(x["known_ratio"] for x in items) / len(items), 4) if items else 0,
            "mean_above_grade_ratio": round(sum(x["above_grade_ratio"] for x in items) / len(items), 4) if items else 0,
        }
    problems = []
    for g in GRADES:
        b = per_band[g]
        if b["n"] != 7:
            problems.append(f"{g}: passage count {b['n']} != 7")
        if not b["all_have_zh"]:
            problems.append(f"{g}: missing zh")
        if not b["all_have_2q"]:
            problems.append(f"{g}: question issue")
        if b["mean_known_ratio"] < 0.85:
            problems.append(f"{g}: low lexicon known ratio {b['mean_known_ratio']}")
    report = {
        "version": "1.65.0",
        "kind": "ai_rubric_and_lexical_audit",
        "synthetic": True,
        "human_review": False,
        "passages": len(TEXTS),
        "by_band": per_band,
        "all_words": total_words,
        "lemma_known_ratio": round(total_known / total_words, 4) if total_words else 0,
        "above_grade_ratio_of_known": round(total_above / total_known, 4) if total_known else 0,
        "top_unknown_words": unknown_counter.most_common(25),
        "top_above_grade_words": above_counter.most_common(20),
        "repeated_5_or_8_grams": len(repeated),
        "repeated_sample": [{"n": k[0], "gram": k[1], "count": v} for k, v in repeated[:10]],
        "problems": problems,
        "details_by_band": by_band,
        "notes": "词表匹配使用精确词形 + 规则词形还原候选，未匹配词含专名/合成词/屈折漏配；above_grade_ratio 仅作难度提示，不是外部分级结论。",
        "passed": not problems,
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"passed": report["passed"], "passages": report["passages"], "by_band": per_band, "lemma_known_ratio": report["lemma_known_ratio"], "problems": problems}, ensure_ascii=False))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())