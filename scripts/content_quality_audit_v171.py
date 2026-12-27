"""v1.71 内容质量与覆盖仪表：用法覆盖、模板化开头、句长、译文长度比、短文多样性。

说明：这些是可机检的结构/统计指标，不等同于真人语义审校或教学适龄性评审。
"""
from __future__ import annotations

import csv
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cijie.passages import TEXTS  # noqa: E402

OUT = ROOT / "reports" / "v1.18" / "content_quality_v171.json"
WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
FUNC_POS = {"pron", "prep", "conj", "det", "art", "aux", "modal", "interj", "num"}


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def layer_stats(items: list[dict[str, str]], en_key: str, zh_key: str) -> dict:
    lens = []
    ratios = []
    openings = Counter()
    dup_en: Counter = Counter()
    for r in items:
        en = (r.get(en_key) or "").strip()
        zh = (r.get(zh_key) or "").strip()
        ws = [w.lower() for w in WORD_RE.findall(en)]
        lens.append(len(ws))
        ratios.append(len(CJK_RE.findall(zh)) / max(1, len(ws)))
        if len(ws) >= 3:
            openings[" ".join(ws[:3])] += 1
        dup_en[en] += 1
    ratios_sorted = sorted(ratios)
    def pct(xs, p):
        if not xs: return None
        k = (len(xs) - 1) * p
        lo, hi = int(k), min(len(xs) - 1, int(k) + 1)
        return round(xs[lo] + (xs[hi] - xs[lo]) * (k - lo), 4)
    return {
        "rows": len(items),
        "unique_examples": len({(r.get(en_key) or "").strip() for r in items}),
        "unique_zh": len({(r.get(zh_key) or "").strip() for r in items}),
        "sentence_words_mean": round(statistics.mean(lens), 2) if lens else None,
        "sentence_words_median": round(statistics.median(lens), 2) if lens else None,
        "sentence_words_p95": pct(sorted(lens), 0.95),
        "translation_ratio_mean": round(statistics.mean(ratios), 3) if ratios else None,
        "translation_ratio_p05": pct(ratios_sorted, 0.05),
        "translation_ratio_p95": pct(ratios_sorted, 0.95),
        "translation_ratio_outliers": sum(1 for x in ratios if x < 0.35 or x > 2.4),
        "top_opening_trigrams": openings.most_common(8),
        "template_opening_share_gt5": round(sum(v for v in openings.values() if v > 5) / max(1, len(items)), 4),
        "repeated_exact_examples": sum(1 for v in dup_en.values() if v > 1),
    }


def main() -> int:
    lex = rows(ROOT / "data" / "cijie_lexicon.tsv")
    usage = rows(ROOT / "data" / "cijie_usage_notes.tsv")
    core = rows(ROOT / "data" / "cijie_core_content.tsv")
    sp = rows(ROOT / "data" / "cijie_senses_phrases.tsv")
    uw = {r["word"].lower() for r in usage}
    lex_sorted = sorted(lex, key=lambda r: float(r.get("zipf") or 0), reverse=True)
    coverage = {}
    for n in (2000, 3000, 5000):
        top = lex_sorted[:n]
        cov = sum(1 for r in top if r["word"].lower() in uw)
        content = [r for r in top if r.get("pos") not in FUNC_POS]
        ccov = sum(1 for r in content if r["word"].lower() in uw)
        coverage[f"top{n}"] = {
            "words": n, "covered": cov, "coverage_pct": round(cov / n * 100, 2),
            "content_words": len(content), "content_covered": ccov,
            "content_coverage_pct": round(ccov / len(content) * 100, 2) if content else None,
        }
    themes = Counter(t.get("theme", "") for t in TEXTS)
    kinds = Counter(t.get("kind", "") for t in TEXTS)
    by_band = Counter(t.get("grade_band", "") for t in TEXTS)
    report = {
        "version": "1.71.0",
        "kind": "deterministic_structural_quality_dashboard",
        "synthetic": False,
        "note": "本报告是确定性统计指标，不是真人语义审校；synthetic=false 表示指标由真实数据计算，不表示有人工评审。",
        "usage_coverage": coverage,
        "layers": {
            "core": layer_stats(core, "example_original", "example_zh"),
            "usage": layer_stats(usage, "example_original", "example_zh"),
            "senses_phrases": layer_stats(sp, "example_original", "example_zh"),
            "passages": {
                "n_texts": len(TEXTS),
                "by_grade": dict(sorted(by_band.items())),
                "by_kind": dict(sorted(kinds.items())),
                "by_theme": dict(sorted(themes.items())),
                "all_have_zh": all(bool(t.get("zh")) for t in TEXTS),
                "all_have_2_questions": all(len(t.get("questions", [])) >= 2 for t in TEXTS),
            },
        },
        "counts": {
            "lexicon": len(lex), "core": len(core), "usage": len(usage),
            "usage_words": len(uw), "senses": sum(1 for r in sp if r["type"] == "sense"),
            "phrases": sum(1 for r in sp if r["type"] == "phrase"), "passages": len(TEXTS),
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"usage_coverage": coverage, "layers": {k: {kk: vv for kk, vv in v.items() if kk in ("rows", "sentence_words_mean", "translation_ratio_outliers", "top_opening_trigrams", "template_opening_share_gt5")} for k, v in report["layers"].items() if k != "passages"}, "counts": report["counts"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
