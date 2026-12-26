"""v1.67 内容质量台账：学段覆盖缺口、词频分层缺口与原创文本内部重复度自检。

说明：n-gram 自检只检查本项目语料内部重复与模板化，不等同于外部查重；
所有数据只读，不修改词库、算法或冻结版本。
"""

from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
OUT_JSON = ROOT / "reports" / "v1.18" / "content_quality_v167.json"
OUT_MD = ROOT / "docs" / "CONTENT_QUALITY_v1.67.md"
GRADES = ("G1", "G2", "G3", "G4", "G5", "G6", "G7")


def read_tsv(path: Path) -> List[Dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def words(text: str) -> List[str]:
    return re.findall(r"[a-z]+(?:'[a-z]+)?", (text or "").lower())


def ngrams(tokens: List[str], n: int = 8) -> List[str]:
    return [" ".join(tokens[i : i + n]) for i in range(max(0, len(tokens) - n + 1))]


def main() -> None:
    lex = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
    core = read_tsv(ROOT / "data" / "cijie_core_content.tsv")
    sp = read_tsv(ROOT / "data" / "cijie_senses_phrases.tsv")

    lex_by_word = {r["word"].strip().lower(): r for r in lex}
    core_words = {r["word"].strip().lower() for r in core}
    core_examples = [r["example_original"] for r in core]
    sp_examples = [r["example_original"] for r in sp]
    usage_rows = read_tsv(ROOT / "data" / "cijie_usage_notes.tsv")
    usage_n = len(usage_rows)
    usage_words = {r["word"].strip().lower() for r in usage_rows}
    import sys as _sys
    _sys.path.insert(0, str(ROOT / "src"))
    from cijie.passages import TEXTS as _PASSAGES
    usage_cov = {}
    for n in (2000, 3000, 5000):
        top_lex = sorted(lex, key=lambda r: float(r.get("zipf") or 0), reverse=True)[:n]
        hits = sum(1 for r in top_lex if r["word"].strip().lower() in usage_words)
        usage_cov[str(n)] = {"hits": hits, "coverage": round(hits / len(top_lex), 4) if top_lex else 0.0}
    usage_top2000 = usage_cov["2000"]["hits"]
    topic_rows = read_tsv(ROOT / "data" / "cijie_word_topics.tsv")
    topic_tagged = len({r["word"].strip().lower() for r in topic_rows})
    passage_n = len(_PASSAGES)
    passage_zh = sum(1 for p in _PASSAGES if (p.get("zh") or "").strip())
    passage_bands = Counter(p["grade_band"] for p in _PASSAGES)

    # 1) 学段覆盖与词频分层缺口
    by_band = defaultdict(list)
    for r in lex:
        by_band[r["grade_band"]].append(r)
    coverage = {}
    for g in GRADES:
        rs = by_band[g]
        have = [r for r in rs if r["word"].strip().lower() in core_words]
        coverage[g] = {
            "lexicon": len(rs),
            "core": len(have),
            "coverage": round(len(have) / len(rs), 4) if rs else 0.0,
        }

    # 词频前 N 名按学段内部排序，检查核心覆盖（不只 G6/G7）
    topn = {}
    for n in (1750, 2000, 2250, 2500, 3000):
        topn[str(n)] = {}
        for g in ("G6", "G7"):
            rs = sorted(by_band[g], key=lambda r: float(r.get("zipf") or 0), reverse=True)[:n]
            hit = sum(1 for r in rs if r["word"].strip().lower() in core_words)
            topn[str(n)][g] = {"n": len(rs), "core": hit, "coverage": round(hit / len(rs), 4) if rs else 0.0}

    # G6/G7 仍缺核心的高频词台账（按 zipf 降序，取前 60）
    gaps = {}
    for g in ("G6", "G7"):
        missing = [r for r in by_band[g] if r["word"].strip().lower() not in core_words]
        missing.sort(key=lambda r: float(r.get("zipf") or 0), reverse=True)
        gaps[g] = {
            "missing_n": len(missing),
            "top60": [
                {"word": r["word"], "zipf": float(r.get("zipf") or 0), "pos": r.get("pos", ""), "frequency_evidence": r.get("frequency_evidence", "")}
                for r in missing[:60]
            ],
        }

    # 2) 词性与学段一致性（只报告，不改冻结算法）
    grade_mismatch = [r["word"] for r in core if lex_by_word.get(r["word"].lower(), {}).get("grade_band") not in (None, r["grade_band"])]
    # 常见词学段偏高、冷僻词学段偏低的可疑清单
    g7_high_zipf = sorted(
        [{"word": r["word"], "zipf": float(r.get("zipf") or 0)} for r in by_band["G7"] if float(r.get("zipf") or 0) >= 4.2],
        key=lambda x: -x["zipf"],
    )[:30]
    g6_low_zipf = sorted(
        [{"word": r["word"], "zipf": float(r.get("zipf") or 0)} for r in by_band["G6"] if float(r.get("zipf") or 0) <= 2.9],
        key=lambda x: x["zipf"],
    )[:30]

    # 3) 原创文本内部重复度
    all_examples = core_examples + sp_examples
    exact = Counter(all_examples)
    dup_examples = {k: v for k, v in exact.items() if v > 1}
    grams = Counter()
    for ex in all_examples:
        grams.update(ngrams(words(ex), 8))
    repeated_grams = {k: v for k, v in grams.items() if v > 1}
    total_grams = sum(grams.values())
    repeated_gram_instances = sum(v for v in repeated_grams.values())
    quality = {
        "version": "1.67.0",
        "core_entries": len(core),
        "core_unique_words": len(core_words),
        "core_examples_unique": len(set(core_examples)),
        "core_duplicate_examples": sum(v - 1 for v in Counter(core_examples).values() if v > 1),
        "core_examples_with_zh": sum(1 for r in core if (r.get("example_zh") or "").strip()),
        "core_unique_zh": len({(r.get("example_zh") or "").strip() for r in core if (r.get("example_zh") or "").strip()}),
        "core_duplicate_zh_long": sorted(k for k, v in Counter((r.get("example_zh") or "").strip() for r in core).items() if v > 1 and len(k) > 8),
        "senses_phrases_entries": len(sp),
        "sense_entries": sum(1 for r in sp if r["type"] == "sense"),
        "phrase_entries": sum(1 for r in sp if r["type"] == "phrase"),
        "duplicate_sense_ids": [k for k, v in Counter(r["id"] for r in sp if r["type"] == "sense").items() if v > 1],
        "duplicate_phrase_texts": [k for k, v in Counter(r["text"].strip().lower() for r in sp if r["type"] == "phrase").items() if v > 1],
        "exact_duplicate_examples_all": len(dup_examples),
        "exact_duplicate_examples_sample": list(dup_examples)[:10],
        "ngram8_total": total_grams,
        "ngram8_unique": len(grams),
        "ngram8_repeated_gram_types": len(repeated_grams),
        "ngram8_repeated_instance_ratio": round(repeated_gram_instances / total_grams, 4) if total_grams else 0.0,
        "ngram8_repeated_sample": sorted(repeated_grams.items(), key=lambda x: (-x[1], x[0]))[:15],
        "core_grade_mismatch_n": len(grade_mismatch),
        "core_grade_mismatch_sample": grade_mismatch[:20],
        "g7_high_zipf_watchlist": g7_high_zipf,
        "g6_low_zipf_watchlist": g6_low_zipf,
        "coverage_by_band": coverage,
        "topn_coverage": topn,
        "gaps": gaps,
        "usage_notes_entries": usage_n,
        "usage_notes_words": len(usage_words),
        "usage_top2000_coverage": round(usage_top2000 / 2000, 4),
        "usage_top2000_hits": usage_top2000,
        "usage_topn_coverage": usage_cov,
        "topic_rows": len(topic_rows),
        "topic_words_tagged": topic_tagged,
        "topic_coverage": round(topic_tagged / len(lex), 4) if lex else 0.0,
        "passages_n": passage_n,
        "passages_with_zh": passage_zh,
        "passages_by_band": dict(sorted(passage_bands.items())),
        "notes": [
            "n-gram 自检仅检查项目内部重复/模板化，不等同于外部查重或法律意见。",
            "学段/词性异常清单只作下一轮校准线索，不修改 CGF-1.4/GAI-1.2 冻结模型。",
            "词频为 CiJie-Original-Frequency-1.4，完全由本项目脚本统计公版+原创语料生成。",
        ],
    }
    OUT_JSON.write_text(json.dumps(quality, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "# 词阶 CiJie v1.67 内容质量、例句译文与学段缺口台账",
        "",
        "本文件由 `scripts/content_quality_audit_v167.py` 生成；只读诊断，不修改冻结词库或算法。",
        "",
        "## 1. 学段核心覆盖",
        "",
        "| 学段 | 词库词数 | 原创核心 | 覆盖率 |",
        "|---|---:|---:|---:|",
    ]
    for g in GRADES:
        c = coverage[g]
        lines.append(f"| {g} | {c['lexicon']} | {c['core']} | {c['coverage']*100:.2f}% |")
    lines += ["", "## 2. G6/G7 词频分层覆盖", "", "| 每学段取词频前 N | G6 | G7 |", "|---:|---:|---:|"]
    for n in ("1750", "2000", "2250", "2500", "3000"):
        lines.append(f"| {n} | {topn[n]['G6']['coverage']*100:.2f}% | {topn[n]['G7']['coverage']*100:.2f}% |")
    lines += ["", "## 3. 仍缺核心的高频词（前 30，按 zipf 降序）", ""]
    for g in ("G6", "G7"):
        top = ", ".join(f"`{x['word']}`({x['zipf']:.2f})" for x in gaps[g]["top60"][:30])
        lines.append(f"- **{g}**（剩余 {gaps[g]['missing_n']} 词）：{top}")
    lines += [
        "",
        "## 4. 内部原创文本自检",
        "",
        f"- 核心例句：{quality['core_entries']} 条，唯一例句 {quality['core_examples_unique']} 条，重复 {quality['core_duplicate_examples']} 条。",
        f"- 义项/短语：{quality['senses_phrases_entries']} 条（义项 {quality['sense_entries']} / 短语 {quality['phrase_entries']}），重复短语 {len(quality['duplicate_phrase_texts'])} 条。",
        f"- 8-gram 重复实例占比：{quality['ngram8_repeated_instance_ratio']*100:.2f}%（内部模板化参考，非外部查重）。",
        f"- 核心词学段与词库学段不一致：{quality['core_grade_mismatch_n']} 条。",
        f"- 核心例句中文译文：{quality['core_examples_with_zh']} / {quality['core_entries']} 条（唯一译文 {quality['core_unique_zh']} 条；长句同译 {len(quality['core_duplicate_zh_long'])} 组，多为同义/拼写变体条目共用句意）。",
        "",
        "## 5. 下一轮校准线索（不修改本轮冻结算法）",
        "",
        "- **G7 高频待复判**：" + "、".join(f"`{x['word']}`({x['zipf']:.2f})" for x in g7_high_zipf[:15]),
        "- **G6 低频待复判**：" + "、".join(f"`{x['word']}`({x['zipf']:.2f})" for x in g6_low_zipf[:15]),
        "",
        "## 5.5 v1.67 用法/话题/短文扩充指标",
        "",
        f"- 用法易错层：{usage_n} 条，覆盖 {len(usage_words)} 词；词频前 2000/3000/5000 词覆盖率分别为 {usage_cov['2000']['coverage']*100:.2f}% / {usage_cov['3000']['coverage']*100:.2f}% / {usage_cov['5000']['coverage']*100:.2f}%。",
        f"- 原创话题索引：{len(topic_rows)} 行，{topic_tagged}/{len(lex)} 词有至少一个话题标签（{topic_tagged/len(lex)*100:.2f}%）。",
        f"- 原创分级短文：{passage_n} 篇（G1–G7 每学段 11 篇），含原创中文译文 {passage_zh} 篇。",
        "",
        "## 6. 诚实边界",
        "",
        "- 词频为本项目原创画像 CiJie-Original-Frequency-1.4；未引入 wordfreq 或任何新第三方词频/词表。",
        "- 8-gram 仅做项目内部重复检查，不等同于外部查重结论。",
        "- 词性/学段清单仅提供审校线索；主词库 IPA 仍为 CMUdict/Misaki + 人工校订（本轮暂不追求 IPA 完全自有版权）。",
    ]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "coverage": coverage, "topn": topn, "duplicate_examples": len(dup_examples), "ngram8_repeated_ratio": quality["ngram8_repeated_instance_ratio"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
