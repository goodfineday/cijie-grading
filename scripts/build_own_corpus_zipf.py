"""用项目自有的原创英文文本构建词频表（zipf），不依赖 wordfreq 数值。

语料来源（全部为本项目原创或自有文档）：
- src/cijie/core_content*.py 中的原创英文例句；
- src/cijie/passages.py 中的原创短文/对话/听力脚本；
- 可选：README、docs/*.md 中的英文说明。

输出：
- own_corpus_freq.tsv：全量词形频次；
- own_corpus_zipf_map.tsv：与词库 15,753 条对齐的覆盖率表（仅含命中词）；
- own_corpus_zipf_report.json：覆盖率与局限说明。

注意：该语料规模远小于通用语料，不能直接替代 wordfreq 作为全库 F 值；
它证明「自有语料 → zipf → build_lexicon --zipf-map」链路可用，并为后续扩语料提供基线。
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

from cijie.core_content import CORE_ENTRIES
from cijie.corpus import build_frequency_table, write_frequency_tsv
from cijie.passages import TEXTS


def collect_texts(include_docs: bool) -> List[str]:
    texts = [e.get("example_original", "") for e in CORE_ENTRIES if e.get("example_original")]
    for t in TEXTS:
        texts.append(str(t.get("title", "")))
        texts.append(str(t.get("text", "")))
        for q in t.get("questions", []) or []:
            texts.append(str(q.get("q", "")))
            texts.append(str(q.get("answer", "")))
    if include_docs:
        root = Path(__file__).resolve().parent.parent
        for p in [root / "README.md", root / "CHANGELOG.md", *sorted((root / "docs").glob("*.md"))]:
            if p.exists():
                try:
                    texts.append(p.read_text(encoding="utf-8"))
                except OSError:
                    pass
    return texts


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lexicon", type=Path, default=Path("data/cijie_lexicon.tsv"))
    ap.add_argument("--out-dir", type=Path, default=Path("data/own_corpus"))
    ap.add_argument("--report", type=Path, default=Path("reports/v1.18/own_corpus_zipf_report.json"))
    ap.add_argument("--include-docs", action="store_true", default=True)
    args = ap.parse_args()

    texts = collect_texts(args.include_docs)
    freq_rows = build_frequency_table(texts)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    freq_path = args.out_dir / "own_corpus_freq.tsv"
    n_types = write_frequency_tsv(freq_rows, str(freq_path))
    counts = Counter({str(r["word"]): int(r["count"]) for r in freq_rows})
    total_tokens = sum(counts.values())

    lex_rows = list(
        csv.DictReader(args.lexicon.open("r", encoding="utf-8-sig", newline=""), delimiter="\t")
    )
    mapped: List[Dict[str, Any]] = []
    by_grade: Dict[str, Dict[str, int]] = {}
    for r in lex_rows:
        w = (r.get("word") or "").strip().lower()
        lemma = (r.get("lemma") or "").strip().lower() or w
        c = counts.get(w, 0) + (counts.get(lemma, 0) if lemma != w else 0)
        g = r.get("grade_band", "")
        by_grade.setdefault(g, {"total": 0, "covered": 0})
        by_grade[g]["total"] += 1
        if c > 0:
            by_grade[g]["covered"] += 1
            zipf = 3.0 + (c / total_tokens)  # placeholder overwritten below
            import math

            zipf = round(math.log10(c / total_tokens * 1e9), 3)
            mapped.append({"word": w, "own_count": c, "own_zipf": zipf})

    map_path = args.out_dir / "own_corpus_zipf_map.tsv"
    with map_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["word", "own_count", "own_zipf"], delimiter="\t")
        w.writeheader()
        w.writerows(mapped)

    report = {
        "n_texts": len(texts),
        "total_tokens": total_tokens,
        "n_types": n_types,
        "lexicon_words": len(lex_rows),
        "lexicon_covered": len(mapped),
        "lexicon_coverage_ratio": round(len(mapped) / len(lex_rows), 4) if lex_rows else 0.0,
        "by_grade": {
            g: {
                **v,
                "coverage_ratio": round(v["covered"] / v["total"], 4) if v["total"] else 0.0,
            }
            for g, v in sorted(by_grade.items())
        },
        "outputs": {
            "freq": str(freq_path),
            "map": str(map_path),
        },
        "caveats": [
            "语料来自项目原创例句、短文和文档，规模约数万词，远小于通用语料。",
            "覆盖率不足时不能直接替换 wordfreq；需先扩充自有语料到百万级以上并复核分布。",
            "自有语料偏向教学文本与项目文档，zipf 绝对值不可与通用语料直接比较。",
            "该表可作为 build_lexicon.py --zipf-map 的输入，但默认不要覆盖主词库。",
        ],
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("total_tokens", "n_types", "lexicon_covered", "lexicon_coverage_ratio")}, ensure_ascii=False))


if __name__ == "__main__":
    main()