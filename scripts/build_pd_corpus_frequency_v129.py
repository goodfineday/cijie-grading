"""构建「公有领域文本 + 本项目原创语料」的自有词频表（v1.29）。

- 公有领域文本：Project Gutenberg（美国）英文书籍，作者版权已到期；文本只在本地临时目录参与统计，**不入库**。
- 原创语料：data/own_corpus/own_corpus_freq.tsv（本项目原创短文词频）。
- 输出：data/own_corpus/own_pd_zipf_v129.tsv（word,count,zipf）+ 报告 JSON。
  本产出为自行统计的计算结果，不复制任何第三方词频表或许可数据。

用法：
    python scripts/build_pd_corpus_frequency_v129.py --pd-dir <txt 目录> \
        --out-tsv data/own_corpus/own_pd_zipf_v129.tsv \
        --out-report reports/v1.18/own_pd_frequency_v129.json
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
WORD_RE = re.compile(r"[a-z]+(?:'[a-z]+)?")
START_RE = re.compile(r"\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\*\*\*", re.IGNORECASE)
END_RE = re.compile(r"\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\*\*\*", re.IGNORECASE)


def strip_boilerplate(text: str) -> str:
    m = START_RE.search(text)
    if m:
        text = text[m.end():]
    m = END_RE.search(text)
    if m:
        text = text[: m.start()]
    return text


def zipf_of(count: int, total: int) -> float:
    """与全项目一致的 zipf 口径：每十亿词频次取 log10。"""
    return round(math.log10(count / total * 1_000_000.0) + 3.0, 4)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pd-dir", type=Path, required=True)
    ap.add_argument("--kids-dir", type=Path, default=None, help="儿童/校园题材公版文本目录（可加权）")
    ap.add_argument("--kids-weight", type=float, default=12.0, help="儿童/校园题材语的计数权重（默认 12）")
    ap.add_argument("--out-tsv", type=Path, default=ROOT / "data" / "own_corpus" / "own_pd_zipf_v129.tsv")
    ap.add_argument("--out-report", type=Path, default=ROOT / "reports" / "v1.18" / "own_pd_frequency_v129.json")
    ap.add_argument("--sources-out", type=Path, default=ROOT / "data" / "own_corpus" / "own_pd_sources_v129.tsv")
    args = ap.parse_args()

    def collect(directory: Path):
        counts: Counter = Counter()
        srcs: List[Dict[str, Any]] = []
        for p in sorted(directory.glob("*.txt")):
            raw = p.read_bytes()
            text = strip_boilerplate(raw.decode("utf-8", errors="ignore")).lower()
            toks = WORD_RE.findall(text)
            if len(toks) < 3000:
                continue
            # 简单的英语纯度过滤：英语功能词占比过低视为非英语文本
            cnt = Counter(toks)
            n = len(toks)
            if (cnt.get("the", 0) + cnt.get("and", 0) + cnt.get("of", 0)) / n < 0.06:
                continue
            counts.update(cnt)
            srcs.append({
                "source_id": p.stem,
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "tokens": n,
            })
        return counts, srcs

    pd_counts, sources = collect(args.pd_dir)
    kids_counts: Counter = Counter()
    kids_sources: List[Dict[str, Any]] = []
    if args.kids_dir and args.kids_dir.is_dir():
        kids_counts, kids_sources = collect(args.kids_dir)
    general_counts = Counter(pd_counts)
    general_counts.subtract(kids_counts)
    general_counts = +general_counts
    sources = list({s["source_id"]: s for s in (sources + kids_sources)}.values())

    own_counts: Counter = Counter()
    own_path = ROOT / "data" / "own_corpus" / "own_corpus_freq.tsv"
    with own_path.open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            w = (r.get("word") or "").strip().lower()
            if w:
                own_counts[w] += int(r.get("count") or 0)

    counts: Counter = Counter()
    counts.update(general_counts)
    for w0, c0 in kids_counts.items():
        counts[w0] += int(round(c0 * args.kids_weight))
    counts.update(own_counts)
    total = sum(counts.values())
    rows = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    args.out_tsv.parent.mkdir(parents=True, exist_ok=True)
    with args.out_tsv.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["word", "count", "zipf"])
        for word, c in rows:
            w.writerow([word, c, f"{zipf_of(c, total):.4f}"])

    args.sources_out.parent.mkdir(parents=True, exist_ok=True)
    with args.sources_out.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["source_id", "bytes", "sha256", "tokens"], delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(sources)

    # 对 15,753 词库的覆盖统计
    lex_words = []
    with (ROOT / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            lex_words.append(r["word"].strip().lower())
    covered = sum(1 for w0 in lex_words if counts.get(w0, 0) > 0)
    report = {
        "framework": "OwnPDSFrequency-1.0",
        "uses_wordfreq": False,
        "uses_third_party_frequency_table": False,
        "sources": {
            "public_domain": "Project Gutenberg (US) English texts; texts processed locally, not redistributed",
            "n_pd_files": len(sources),
            "pd_tokens": sum(pd_counts.values()),
            "pd_types": len(pd_counts),
            "kids_dir": str(args.kids_dir) if args.kids_dir else None,
            "n_kids_files": len(kids_sources),
            "kids_tokens": sum(kids_counts.values()),
            "kids_weight": args.kids_weight,
            "own_corpus": "data/own_corpus/own_corpus_freq.tsv (ORIGINAL project texts)",
            "own_tokens": sum(own_counts.values()),
            "own_types": len(own_counts),
        },
        "corpus": {"total_tokens": total, "n_types": len(counts)},
        "lexicon_coverage": {"covered": covered, "total": len(lex_words), "ratio": round(covered / len(lex_words), 4)},
        "zipf_formula": "log10(count/total*1e6)+3",
        "note": "词频由本项目脚本从公有领域文本与原创语料自行统计；文本原件不入库，仅保留聚合计数与来源清单。",
    }
    args.out_report.parent.mkdir(parents=True, exist_ok=True)
    args.out_report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()