"""v1.56 内容审校工作台：为高频前 N 词生成风险排序的审校队列（不是真人审校）。

输出：
- ``reports/v1.18/content_review_queue_v156.tsv``：带风险分与空白复核列的可操作队列；
- ``reports/v1.18/content_review_summary_v156.json``：规则预检摘要；
- ``docs/CONTENT_REVIEW_QUEUE_v1.56.md``：审校说明与高优先样例。

重要边界：本脚本只做确定性规则预检（``synthetic_rule_precheck``），不修改词库、核心内容或
``review_status``；队列中的 ``human_*`` 列留空，必须由真人审校填写后才可宣称“已人工复核”。
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

from cijie.grade_alignment import gai_level_posterior

ROOT = Path(__file__).resolve().parent.parent

SENSITIVE_CHILD = {
    "kill", "killed", "killing", "die", "died", "dead", "death", "gun", "guns", "war", "wars",
    "blood", "murder", "drug", "drugs", "alcohol", "beer", "wine", "sex",
    "divorce", "god", "church", "prison", "crime", "suicide", "cigarette", "smoke", "smoking",
    "violence", "weapon", "bomb", "shoot", "shot", "hate",
}
_WORD_RE = re.compile(r"[a-z][a-z'-]*")
_NON_ASCII_RE = re.compile(r"[^\x00-\x7F]")
_SENT_END_RE = re.compile(r"[.!?]")


def read_tsv(path: Path) -> List[Dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def _f(v: Any, default: float = 0.0) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def _metrics(v: Any) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return None  # type: ignore[return-value]


def evaluate_entry(lex: Dict[str, str], core: Dict[str, str], senses_n: int, usage_n: int, phrases_n: int) -> Dict[str, Any]:
    word = str(lex.get("word", "")).strip().lower()
    grade = str(lex.get("grade_band", "")).strip().upper()
    meaning = str(core.get("meaning_zh", "")).strip()
    example = str(core.get("example_original", "")).strip()
    flags: List[str] = []
    score = 0
    if not core:
        flags.append("missing_core")
        score += 8
    else:
        low_ex = example.lower()
        if word and word not in low_ex:
            flags.append("example_missing_headword_surface")
            score += 5
        if len(example) > 140:
            flags.append("example_long")
            score += 2
        if len(example) < 20:
            flags.append("example_short")
            score += 1
        if len(_SENT_END_RE.findall(example)) > 1:
            flags.append("example_multiple_sentences")
            score += 3
        if _NON_ASCII_RE.search(example):
            flags.append("example_non_ascii")
            score += 3
        if len(meaning) > 16 or any(sep in meaning for sep in ("；", ";", "，", ",")):
            flags.append("meaning_long_or_multi")
            score += 2
        if grade in ("G1", "G2"):
            toks = set(_WORD_RE.findall(low_ex))
            hits = sorted(toks & SENSITIVE_CHILD)
            if hits:
                flags.append("child_sensitive:" + ",".join(hits[:3]))
                score += 6
    cji, lo, hi = _f(lex.get("cji")), _f(lex.get("cji_low")), _f(lex.get("cji_high"))
    if hi - lo >= 25:
        flags.append("cji_interval_wide")
        score += 1
    margin = _metrics(lex.get("gai_margin"))
    if margin is not None and margin < 5:
        flags.append("gai_boundary_margin_small")
    gai = _f(lex.get("gai"))
    post = gai_level_posterior(gai)
    gai_conf = max(post.values()) if post else 0.0
    if gai_conf < 0.8:
        flags.append("gai_low_confidence")
    if senses_n >= 3:
        flags.append("polysemy_ge3")
        score += 1
    if grade in ("G1", "G2", "G3", "G4", "G5") and usage_n == 0:
        flags.append("no_usage_note")
    if str(lex.get("content_flag", "")).strip() == "high":
        flags.append("content_flag_high")
        score += 5
    elif str(lex.get("content_flag", "")).strip() == "medium":
        flags.append("content_flag_medium")
        score += 3
    return {
        "risk_score": score,
        "risk_flags": flags,
        "gai_confidence": round(gai_conf, 4),
        "meaning_zh": meaning,
        "example_original": example,
        "senses_n": senses_n,
        "phrases_n": phrases_n,
        "usage_n": usage_n,
        "has_core": bool(core),
    }


def build_queue(top_n: int = 3000) -> Dict[str, Any]:
    lex_rows = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
    core_rows = read_tsv(ROOT / "data" / "cijie_core_content.tsv")
    sp_rows = read_tsv(ROOT / "data" / "cijie_senses_phrases.tsv")
    usage_rows = read_tsv(ROOT / "data" / "cijie_usage_notes.tsv")
    core_map = {r["word"].strip().lower(): r for r in core_rows if r.get("word")}
    senses_n: Counter = Counter()
    phrases_n: Counter = Counter()
    for r in sp_rows:
        if r.get("type") == "sense":
            senses_n[str(r.get("text", r.get("word", ""))).strip().lower()] += 1
        elif r.get("type") == "phrase":
            w = str(r.get("word", "")).strip().lower()
            if not w:
                toks = _WORD_RE.findall(str(r.get("text", "")).lower())
                w = toks[0] if toks else ""
            phrases_n[w] += 1
    usage_n: Counter = Counter()
    for r in usage_rows:
        usage_n[str(r.get("word", "")).strip().lower()] += 1

    ranked = sorted(lex_rows, key=lambda r: (-_f(r.get("zipf")), str(r.get("word", ""))))[:top_n]
    records: List[Dict[str, Any]] = []
    for freq_rank, row in enumerate(ranked, 1):
        word = str(row.get("word", "")).strip().lower()
        core = core_map.get(word, {})
        m = evaluate_entry(row, core, senses_n[word], usage_n[word], phrases_n[word])
        cji, lo, hi = _f(row.get("cji")), _f(row.get("cji_low")), _f(row.get("cji_high"))
        gai = _f(row.get("gai"))
        records.append({
            "freq_rank": freq_rank,
            "word": word,
            "grade_band": row.get("grade_band", ""),
            "grade_band_zh": row.get("grade_band_zh", ""),
            "pos": row.get("pos", ""),
            "zipf": round(_f(row.get("zipf")), 3),
            "cji": cji,
            "cji_low": lo,
            "cji_high": hi,
            "gai": gai,
            "gai_margin": _metrics(row.get("gai_margin")),
            "gai_confidence": m["gai_confidence"],
            "meaning_zh": m["meaning_zh"],
            "example_original": m["example_original"],
            "senses_n": m["senses_n"],
            "phrases_n": m["phrases_n"],
            "usage_n": m["usage_n"],
            "risk_score": m["risk_score"],
            "risk_flags": ";".join(m["risk_flags"]),
            "review_status": row.get("review_status", ""),
            "precheck_origin": "cijie_rule_queue_v1.56_synthetic_rule_precheck",
            "human_decision": "",
            "corrected_meaning_zh": "",
            "corrected_example_original": "",
            "reviewer_notes": "",
            "reviewed_by": "",
            "reviewed_at": "",
        })
    records.sort(key=lambda r: (-r["risk_score"], r["freq_rank"], r["word"]))
    for i, r in enumerate(records, 1):
        r["priority_rank"] = i
    flag_counts: Counter = Counter()
    for r in records:
        for fl in filter(None, r["risk_flags"].split(";")):
            flag_counts[fl.split(":")[0]] += 1
    score_counts = Counter(str(r["risk_score"]) for r in records)
    return {
        "version": "1.56.0",
        "origin": "cijie_rule_queue_v1.56_synthetic_rule_precheck",
        "synthetic": True,
        "human_review": False,
        "reviewed_count": 0,
        "top_n": top_n,
        "n_queue": len(records),
        "flag_counts": dict(flag_counts.most_common()),
        "score_counts": dict(sorted(score_counts.items(), key=lambda kv: int(kv[0]))),
        "high_priority_n": sum(1 for r in records if r["risk_score"] >= 5),
        "medium_priority_n": sum(1 for r in records if 3 <= r["risk_score"] < 5),
        "low_priority_n": sum(1 for r in records if r["risk_score"] < 3),
        "records": records,
    }


TSV_FIELDS = [
    "priority_rank", "risk_score", "risk_flags", "freq_rank", "word", "grade_band", "grade_band_zh", "pos",
    "zipf", "cji", "cji_low", "cji_high", "gai", "gai_margin", "gai_confidence", "meaning_zh",
    "example_original", "senses_n", "phrases_n", "usage_n", "review_status", "precheck_origin",
    "human_decision", "corrected_meaning_zh", "corrected_example_original", "reviewer_notes", "reviewed_by", "reviewed_at",
]


def write_queue(result: Dict[str, Any], out_dir: Path, doc_path: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    tsv_path = out_dir / "content_review_queue_v156.tsv"
    with tsv_path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=TSV_FIELDS, delimiter="\t", extrasaction="ignore")
        w.writeheader()
        for r in result["records"]:
            w.writerow(r)
    summary = {k: v for k, v in result.items() if k != "records"}
    summary["top_priority_examples"] = [
        {k: r[k] for k in ("priority_rank", "risk_score", "risk_flags", "word", "grade_band", "meaning_zh", "example_original")}
        for r in result["records"][:30]
    ]
    (out_dir / "content_review_summary_v156.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "# 内容审校工作台（v1.56）",
        "",
        f"- 队列范围：按自有词频 zipf 降序的高频前 **{result['top_n']}** 词；实际入队 {result['n_queue']} 词。",
        "- 性质：**规则预检队列**（`synthetic_rule_precheck`），不是真人审校，不修改词库/内容/`review_status`。",
        f"- 高优先（风险分 ≥5）：{result['high_priority_n']}；中优先（3–4）：{result['medium_priority_n']}；低优先（<3）：{result['low_priority_n']}。",
        f"- 已真人审校：**{result['reviewed_count']}**（`human_review=false`）。",
        "",
        "## 风险标记分布",
        "",
        "| 标记 | 词数 | 含义 |",
        "|---|---:|---|",
    ]
    meanings = {
        "missing_core": "高频词缺原创核心释义/例句",
        "example_missing_headword_surface": "例句未出现词头原形（可能仅用屈折形或漏词，需人工确认）",
        "example_long": "例句 >140 字符，可能增加低龄阅读负担",
        "example_short": "例句 <20 字符，语境可能不足",
        "example_multiple_sentences": "例句含多个句末标点，需确认是否过长/多句",
        "example_non_ascii": "英文例句含非 ASCII 字符（如弯引号/破折号）",
        "meaning_long_or_multi": "中文释义较长或含多义分隔符，需确认是否应拆义项",
        "child_sensitive": "G1/G2 例句命中敏感词表，需儿童适龄复核",
        "cji_interval_wide": "CJI 95% 区间宽度 ≥25，难度不确定性较大",
        "gai_boundary_margin_small": "GAI 距学段边界 <5，学段归属不稳定",
        "gai_low_confidence": "GAI 后验最大概率 <0.8（低置信）",
        "polysemy_ge3": "义项 ≥3，需检查义项排序与覆盖",
        "no_usage_note": "G1–G5 高频词暂无用法提示（建设项，不是错误）",
        "content_flag_high": "内容敏感标记 high；需人工判断是否保留",
        "content_flag_medium": "内容敏感标记 medium；需人工判断是否保留",
    }
    for flag, count in result["flag_counts"].items():
        lines.append(f"| `{flag}` | {count} | {meanings.get(flag, '—')} |")
    lines += [
        "",
        "## 优先审校样例（前 30）",
        "",
        "| 优先级 | 风险分 | 单词 | 学段 | 标记 | 释义 | 例句 |",
        "|---:|---:|---|---|---|---|---|",
    ]
    for r in result["records"][:30]:
        ex = str(r["example_original"]).replace("|", "\\|")[:70]
        lines.append(f"| {r['priority_rank']} | {r['risk_score']} | {r['word']} | {r['grade_band']} | `{r['risk_flags']}` | {r['meaning_zh']} | {ex} |")
    lines += [
        "",
        "## 审校闭环",
        "",
        "1. 打开 `reports/v1.18/content_review_queue_v156.tsv`，按 `priority_rank` 从小到大处理。",
        "2. 真人审校后填写 `human_decision`（`pass` / `fix` / `remove`）、`corrected_meaning_zh`、`corrected_example_original`、`reviewer_notes`、`reviewed_by`、`reviewed_at`。",
        "3. 只有填写了 `reviewed_by` 与 `reviewed_at` 的条目才算人工复核；AI 模拟或规则预检不得计入人审率。",
        "4. 修订内容必须进入测试与版本发布记录，不得直接覆盖历史版本而无审计痕迹。",
        "",
        "> 说明：本队列是“把有限的人审时间用在最可能出错/最影响学生的位置”的工作台；未完成真人审校前，对外只能表述为“规则预检完成，真人复核尚未完成”。",
        "",
    ]
    doc_path.parent.mkdir(parents=True, exist_ok=True)
    doc_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=3000)
    ap.add_argument("--out-dir", type=Path, default=ROOT / "reports" / "v1.18")
    ap.add_argument("--doc", type=Path, default=ROOT / "docs" / "CONTENT_REVIEW_QUEUE_v1.56.md")
    args = ap.parse_args()
    result = build_queue(args.top)
    write_queue(result, args.out_dir, args.doc)
    print(json.dumps({k: v for k, v in result.items() if k not in ("records", "flag_counts", "score_counts")}, ensure_ascii=False, indent=2))
    print("flag_counts:", json.dumps(result["flag_counts"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())