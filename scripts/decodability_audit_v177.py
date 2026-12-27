"""v1.77 分级短文可解码性审计：按 G1–G7 累计词库计算覆盖率与句长。"""
from __future__ import annotations
import csv, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cijie.lemmatize import candidate_lemmas  # noqa: E402
from cijie.passages import TEXTS  # noqa: E402
from cijie.lexical_overrides import LEXICAL_OVERRIDES  # noqa: E402

GRADES = ("G1", "G2", "G3", "G4", "G5", "G6", "G7")
WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
PROPER = {"mina", "sam", "ben", "pip", "nora", "leo", "lily", "ada", "rosa", "hugo", "ivy", "tom", "kai", "bo", "ana", "mia", "ella", "owen", "priya", "ethan", "lina", "daniel", "sofia", "maya", "toby", "rina", "aron", "liam", "anna"}


def main() -> int:
    lex = {}
    with (ROOT / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline="") as fh:
        import csv
        for r in csv.DictReader(fh, delimiter="\t"):
            lex[r["word"].strip().lower()] = r["grade_band"].strip().upper()
    def band_index(b): return GRADES.index(b) if b in GRADES else 99
    def lemma(tok):
        t = tok.lower()
        if t in lex: return t
        for c in candidate_lemmas(t):
            if c in lex: return c
        return None
    items = []
    grade_cov = defaultdict(list)
    grade_words = Counter()
    for t in TEXTS:
        g = str(t.get("grade_band", "")).upper()
        text = t.get("text", "")
        toks = WORD_RE.findall(text)
        lemmas, names = [], []
        for tok in toks:
            lm = lemma(tok)
            nm = (tok.lower() in PROPER) or (tok[:1].isupper() and not lm)
            lemmas.append(lm); names.append(nm and not lm)
        content = [lm for lm, nm in zip(lemmas, names) if lm and not nm]
        name_n = sum(1 for x in names if x)
        unknown = [toks[i].lower() for i, lm in enumerate(lemmas) if not lm and not names[i]]
        sent_lens = [len(WORD_RE.findall(s)) for s in re.split(r"[.!?]+", text) if s.strip()]
        rows = {}
        for band in GRADES:
            bi = band_index(band)
            known = sum(1 for lm in content if band_index(lex[lm]) <= bi)
            rows[band] = round(known / len(content) * 100, 2) if content else 0.0
        own_cov = rows.get(g, 0.0)
        grade_cov[g].append(own_cov)
        grade_words[g] += len(toks)
        items.append({"id": t.get("id") or t.get("title") or str(len(items) + 1), "title": t.get("title", ""), "grade_band": g,
                      "words": len(toks), "unique_lemmas": len(set(content)), "ttr": round(len(set(content)) / max(1, len(content)), 3),
                      "sentences": len(sent_lens), "avg_sentence_words": round(sum(sent_lens) / max(1, len(sent_lens)), 2),
                      "max_sentence_words": max(sent_lens) if sent_lens else 0, "proper_names": name_n,
                      "unknown_tokens": sorted(set(unknown)), "own_band_coverage_pct": own_cov,
                      "coverage_by_band_pct": rows, "decodable_95_at_own_band": own_cov >= 95.0, "decodable_98_at_own_band": own_cov >= 98.0})
    by_grade = {}
    for g in GRADES:
        its = [x for x in items if x["grade_band"] == g]
        by_grade[g] = {"passages": len(its), "words": sum(x["words"] for x in its),
                       "mean_own_coverage_pct": round(sum(x["own_band_coverage_pct"] for x in its) / max(1, len(its)), 2),
                       "min_own_coverage_pct": min([x["own_band_coverage_pct"] for x in its], default=0.0),
                       "decodable_95_pct": round(sum(1 for x in its if x["decodable_95_at_own_band"]) / max(1, len(its)) * 100, 2),
                       "decodable_98_pct": round(sum(1 for x in its if x["decodable_98_at_own_band"]) / max(1, len(its)) * 100, 2),
                       "avg_sentence_words": round(sum(x["avg_sentence_words"] for x in its) / max(1, len(its)), 2)}
    out = {"version": "1.77.0", "kind": "passage_decodability_audit_internal", "synthetic": True, "human_review": False,
           "total_passages": len(items), "thresholds": {"decodable_95": 95.0, "decodable_98": 98.0},
           "by_grade": by_grade, "items": items,
           "note": "覆盖率按主词库原始学段与候选词形还原计算；专名单独排除。95%/98% 为项目内部可解码性参考，不是官方分级或学生实测。"}
    rep = ROOT / "reports" / "v1.18"
    remediation = [x for x in items if not x["decodable_95_at_own_band"]]
    remediation.sort(key=lambda x: (GRADES.index(x["grade_band"]), x["own_band_coverage_pct"], x["id"]))
    remed_path = rep / "decodability_remediation_v177.tsv"
    with remed_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["grade_band", "passage_id", "title", "own_band_coverage_pct", "avg_sentence_words", "max_sentence_words", "unknown_token_count", "unknown_tokens", "priority_note"])
        for x in remediation:
            w.writerow([x["grade_band"], x["id"], x["title"], x["own_band_coverage_pct"], x["avg_sentence_words"], x["max_sentence_words"], len(x["unknown_tokens"]), ",".join(x["unknown_tokens"]), "below_95pct_own_band_review_or_pretag"])
    out["remediation_rows"] = len(remediation)
    out["remediation_tsv"] = "reports/v1.18/decodability_remediation_v177.tsv"
    (rep / "passage_decodability_v177.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = ["# 分级短文可解码性审计 v1.77.0", "", f"> 共 {len(items)} 篇；覆盖率 = 非专名实词中原始学段 ≤ 当前学段的词元占比。阈值 95% / 98% 为内部参考，不是官方分级或学生实测。", "",
          "| 学段 | 篇数 | 总词数 | 篇均本学段覆盖率 | 最低覆盖率 | ≥95% 篇占比 | ≥98% 篇占比 | 平均句长 |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for g in GRADES:
        v = by_grade[g]
        md.append(f"| {g} | {v['passages']} | {v['words']} | {v['mean_own_coverage_pct']}% | {v['min_own_coverage_pct']}% | {v['decodable_95_pct']}% | {v['decodable_98_pct']}% | {v['avg_sentence_words']} |")
    (ROOT / "docs" / "DECODABILITY_AUDIT_v1.77.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"passages": len(items), "by_grade": by_grade}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())