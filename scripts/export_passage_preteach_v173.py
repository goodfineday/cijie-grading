"""v1.73 分级短文课前预教清单导出（教师可直接打印/分发）。

只读 TEXTS、词库与原创核心释义，输出：
- reports/v1.18/passage_preteach_v173.tsv：每篇短文的超学段词（词、学段、IPA、中文释义、出现次数、是否已含原创核心内容）；
- reports/v1.18/passage_preteach_v173.json：按学段汇总与全部短文清单。
说明：这是基于词库学段标签的内部难度提示，不是官方课标分级；不替代教师判断。
"""
from __future__ import annotations

import csv
import json
import re
from collections import Counter
from pathlib import Path
from typing import Dict, List

from cijie.lemmatize import candidate_lemmas
from cijie.passages import TEXTS

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "reports" / "v1.18" / "passage_preteach_v173.json"
OUT_TSV = ROOT / "reports" / "v1.18" / "passage_preteach_v173.tsv"
GRADES = ["G1", "G2", "G3", "G4", "G5", "G6", "G7"]
WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
PROPER_NAMES = {
    "mina", "sam", "ben", "pip", "nora", "leo", "lily", "ada", "rosa", "hugo",
    "ivy", "tom", "kai", "bo", "ana", "mia", "ella", "owen", "priya", "ethan",
    "lina", "daniel", "sofia", "maya", "toby", "rina", "aron", "liam", "anna",
}


def rows(path: Path) -> List[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def lemma_for(tok: str, lexicon: Dict[str, dict]) -> str | None:
    t = tok.lower()
    if t in lexicon:
        return t
    for c in candidate_lemmas(t):
        if c in lexicon:
            return c
    return None


def main() -> int:
    lex = {r["word"].strip().lower(): r for r in rows(ROOT / "data" / "cijie_lexicon.tsv")}
    core = {r["word"].strip().lower(): r for r in rows(ROOT / "data" / "cijie_core_content.tsv")}
    detail: List[dict] = []
    tsv_rows: List[dict] = []
    by_band: Dict[str, dict] = {}
    for t in TEXTS:
        g = t["grade_band"]
        gi = GRADES.index(g)
        toks = WORD_RE.findall(t.get("text", ""))
        lemmas: List[str | None] = []
        names: List[bool] = []
        for tok in toks:
            lm = lemma_for(tok, lex)
            nm = (tok.lower() in PROPER_NAMES or tok[:1].isupper()) and not lm
            lemmas.append(lm)
            names.append(nm)
        counter: Counter[str] = Counter()
        for lm, nm in zip(lemmas, names):
            if lm and not nm and GRADES.index(lex[lm]["grade_band"].upper()) > gi:
                counter[lm] += 1
        items = []
        for word, cnt in sorted(counter.items(), key=lambda kv: (-kv[1], kv[0])):
            lx = lex[word]
            cr = core.get(word, {})
            item = {
                "word": word,
                "lex_grade": lx["grade_band"].upper(),
                "ipa": lx.get("ipa", ""),
                "pos": lx.get("pos", ""),
                "meaning_zh": (cr.get("meaning_zh") or "").strip(),
                "count_in_passage": cnt,
                "has_original_core": bool(cr),
            }
            items.append(item)
            tsv_rows.append({
                "passage_id": t["id"],
                "grade_band": g,
                "title": t.get("title", ""),
                "word": word,
                "lex_grade": item["lex_grade"],
                "ipa": item["ipa"],
                "pos": item["pos"],
                "meaning_zh": item["meaning_zh"],
                "count_in_passage": cnt,
                "has_original_core": "true" if item["has_original_core"] else "false",
            })
        detail.append({
            "passage_id": t["id"],
            "grade_band": g,
            "title": t.get("title", ""),
            "above_grade_types": len(items),
            "preteach": items,
        })
        b = by_band.setdefault(g, {"passages": 0, "words": Counter(), "types_per_passage": []})
        b["passages"] += 1
        b["words"].update(counter)
        b["types_per_passage"].append(len(items))
    summary_band = {}
    for g in GRADES:
        b = by_band.get(g, {"passages": 0, "words": Counter(), "types_per_passage": []})
        tp = b["types_per_passage"]
        summary_band[g] = {
            "passages": b["passages"],
            "mean_preteach_types": round(sum(tp) / len(tp), 2) if tp else 0.0,
            "max_preteach_types": max(tp) if tp else 0,
            "unique_preteach_words": len(b["words"]),
            "top_words": [[w, c] for w, c in b["words"].most_common(12)],
        }
    report = {
        "version": "1.73.0",
        "kind": "passage_preteach_pack",
        "synthetic": True,
        "human_review": False,
        "note": "超学段词来自本项目自有词库学段标签，仅作教师课前预教提示，不是官方分级或外部效度结论。",
        "passages": len(TEXTS),
        "tsv_rows": len(tsv_rows),
        "by_band": summary_band,
        "details": detail,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    fields = [
        "passage_id", "grade_band", "title", "word", "lex_grade", "ipa", "pos",
        "meaning_zh", "count_in_passage", "has_original_core",
    ]
    with OUT_TSV.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t")
        w.writeheader()
        w.writerows(tsv_rows)
    print(json.dumps({
        "passages": len(TEXTS),
        "tsv_rows": len(tsv_rows),
        "by_band": {g: summary_band[g]["mean_preteach_types"] for g in GRADES},
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
