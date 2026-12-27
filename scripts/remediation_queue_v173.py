"""v1.73 真人复核优先队列：把高风险/高收益的例句与译文挑出来，供真人教师逐条复核。

只读 data/cijie_core_content.tsv、usage 与 passages，不修改数据；输出：
- reports/v1.18/content_remediation_queue_v173.tsv（按优先级排序的复核队列）
- reports/v1.18/content_remediation_queue_v173.json（汇总与规则说明）

说明：规则只能提示“值得先看”，不等于已发现错误；队列是给真人教师的效率工具。
"""
from __future__ import annotations

import csv
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
OUT_TSV = ROOT / "reports" / "v1.18" / "content_remediation_queue_v173.tsv"
OUT_JSON = ROOT / "reports" / "v1.18" / "content_remediation_queue_v173.json"
WORD_RE = re.compile(r"[A-Za-z][A-Za-z'-]*")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
TOP_N = 300


def rows(path: Path) -> List[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def ratio(zh: str, en: str) -> float:
    n = len(WORD_RE.findall(en))
    return len(CJK_RE.findall(zh)) / max(1, n)


def main() -> int:
    core = rows(ROOT / "data" / "cijie_core_content.tsv")
    openings = Counter()
    for r in core:
        toks = [w.lower() for w in WORD_RE.findall(r["example_original"])]
        if len(toks) >= 3:
            openings[" ".join(toks[:3])] += 1
    queue: List[Dict[str, Any]] = []
    reason_counts: Counter[str] = Counter()
    for r in core:
        word = r["word"].strip()
        en = (r.get("example_original") or "").strip()
        zh = (r.get("example_zh") or "").strip()
        grade = (r.get("grade_band") or "").strip().upper()
        toks = [w.lower() for w in WORD_RE.findall(en)]
        rr = ratio(zh, en)
        trigram = " ".join(toks[:3]) if len(toks) >= 3 else ""
        opening_count = openings.get(trigram, 0) if trigram else 0
        reasons: List[str] = []
        score = 0
        if rr > 3.8 or rr < 0.60:
            reasons.append("translation_ratio_extreme")
            score += 5
        if opening_count >= 10:
            reasons.append(f"template_opening_{opening_count}")
            score += 4
        elif opening_count >= 5:
            reasons.append(f"template_opening_{opening_count}")
            score += 2
        if grade in ("G1", "G2") and len(toks) > 12:
            reasons.append("young_band_long_sentence")
            score += 3
        # 主语代词与中文开头明显不一致（仅提示，需人工确认）
        if re.match(r"^She\b", en) and zh.startswith("他") and not zh.startswith("他们"):
            reasons.append("pronoun_mismatch_she_he")
            score += 6
        if re.match(r"^He\b", en) and zh.startswith("她"):
            reasons.append("pronoun_mismatch_he_she")
            score += 6
        if not zh or not CJK_RE.search(zh):
            reasons.append("missing_or_non_cjk_zh")
            score += 10
        if any(x in zh for x in ("TODO", "XXX", "待补", "机翻")):
            reasons.append("placeholder_or_mt_marker")
            score += 8
        if score > 0:
            for rr_code in reasons:
                reason_counts[rr_code + ("_5" if rr_code == "template_opening_5" else "")] += 1
            priority = "high" if score >= 6 else ("medium" if score >= 4 else "low")
            queue.append({
                "layer": "core",
                "word": word,
                "grade_band": grade,
                "example_original": en,
                "example_zh": zh,
                "translation_char_per_word_ratio": round(rr, 3),
                "opening_trigram": trigram,
                "opening_trigram_count": opening_count,
                "priority_score": score,
                "priority": priority,
                "reason_codes": ";".join(reasons),
                "suggested_action": "请真人教师核对译文是否准确自然、例句是否适龄；如确认问题再进入 content_overrides_v173。",
            })
    # 稳定排序：分数降序，再按学段容易度、词
    grade_order = {"G1": 1, "G2": 2, "G3": 3, "G4": 4, "G5": 5, "G6": 6, "G7": 7}
    queue.sort(key=lambda x: (-x["priority_score"], grade_order.get(x["grade_band"], 99), x["word"]))
    top = queue[:TOP_N]
    fields = [
        "layer", "word", "grade_band", "example_original", "example_zh",
        "translation_char_per_word_ratio", "opening_trigram", "opening_trigram_count",
        "priority_score", "priority", "reason_codes", "suggested_action",
    ]
    OUT_TSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_TSV.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t")
        w.writeheader()
        w.writerows(top)
    report = {
        "version": "1.73.0",
        "kind": "human_review_priority_queue",
        "synthetic": False,
        "human_review": False,
        "note": "队列由确定性规则计算（synthetic=false 指规则统计来自真实数据，不代表有人工审校）；仅用于安排真人复核优先级，红旗不等于确认错误。",
        "core_rows": len(core),
        "flagged_rows": len(queue),
        "exported_rows": len(top),
        "priority_counts": dict(Counter(x["priority"] for x in queue)),
        "reason_counts": {k: v for k, v in sorted(Counter(
            code for x in queue for code in x["reason_codes"].split(";") if code
        ).items(), key=lambda kv: (-kv[1], kv[0]))},
        "rules": {
            "translation_ratio_extreme": "中文汉字数/英文词数 >3.8 或 <0.60，+5（v1.73 调整阈值，减少对简洁自然译文的误报）",
            "template_opening_>=10": "同三词开头在核心层出现 >=10 次，+4；>=5 次，+2",
            "young_band_long_sentence": "G1/G2 例句超过 12 词，+3",
            "pronoun_mismatch": "She→他 / He→她 的主语不一致，+6（需人工确认）",
            "missing_or_placeholder": "+8 或 +10",
        },
        "file": "reports/v1.18/content_remediation_queue_v173.tsv",
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({
        "core_rows": len(core), "flagged": len(queue), "exported": len(top),
        "priority": report["priority_counts"], "reasons": report["reason_counts"],
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
