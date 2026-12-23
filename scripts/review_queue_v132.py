"""v1.32 风险分层审校队列 + AI 模拟预审报告（不把 AI 预审写成真人复核）。

输出：
- reports/v1.18/review_queue_v132.tsv
- reports/v1.18/ai_pre_review_v132.json
"""

from __future__ import annotations

import csv
import json
import re
from collections import Counter
from pathlib import Path

from cijie.core_content import CORE_BY_WORD

ROOT = Path(__file__).resolve().parent.parent
WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")


def main() -> None:
    lex = list(csv.DictReader((ROOT / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    n = len(lex)
    top1000 = {r["word"] for r in sorted(lex, key=lambda x: (-float(x["zipf"]), x["word"]))[:1000]}
    top3000 = {r["word"] for r in sorted(lex, key=lambda x: (-float(x["zipf"]), x["word"]))[:3000]}

    queue = []
    tier_counts = Counter()
    for r in lex:
        reasons = []
        if r["grade_band"] in {"G1", "G2", "G3", "G4"}:
            reasons.append("early_grade")
        if r.get("content_flag") in {"medium", "high"}:
            reasons.append("content_sensitive")
        if r["word"] in top1000:
            reasons.append("top1000_freq")
        elif r["word"] in top3000:
            reasons.append("top3000_freq")
        if r.get("pos_secondary"):
            reasons.append("multi_pos")
        if r["zipf_source"] != "own_profile":
            reasons.append("low_frequency_evidence")
        if r["word"] not in CORE_BY_WORD:
            reasons.append("core_content_missing")
        if "content_sensitive" in reasons:
            tier = "P0_content_sensitive"
        elif "early_grade" in reasons:
            tier = "P0_early_grades"
        elif "top1000_freq" in reasons or "multi_pos" in reasons:
            tier = "P1_high_value"
        elif "low_frequency_evidence" in reasons:
            tier = "P1_low_freq_evidence"
        elif "top3000_freq" in reasons:
            tier = "P2_high_freq"
        elif "core_content_missing" in reasons:
            tier = "P3_content_backlog"
        else:
            tier = "P3_routine"
        tier_counts[tier] += 1
        queue.append({
            "word": r["word"],
            "grade_band": r["grade_band"],
            "zipf": r["zipf"],
            "zipf_source": r["zipf_source"],
            "zipf_confidence": r.get("zipf_confidence", ""),
            "review_tier": tier,
            "reasons": ",".join(reasons),
            "review_status": r.get("review_status", ""),
            "has_core_content": "1" if r["word"] in CORE_BY_WORD else "0",
            "gai_margin": r.get("gai_margin", ""),
        })
    order = {"P0_content_sensitive": 0, "P0_early_grades": 1, "P1_high_value": 2,
             "P1_low_freq_evidence": 3, "P2_high_freq": 4, "P3_content_backlog": 5, "P3_routine": 6}
    queue.sort(key=lambda x: (order[x["review_tier"]], -float(x["zipf"]), x["word"]))
    qpath = ROOT / "reports" / "v1.18" / "review_queue_v132.tsv"
    with qpath.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(queue[0].keys()), delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(queue)

    # AI 模拟预审：确定性规则检查原创释义与例句，只作为预筛，不修改 review_status。
    issues = []
    band_checked = Counter()
    max_words = {"G1": 12, "G2": 12, "G3": 15, "G4": 15, "G5": 17, "G6": 20, "G7": 24}
    for word, e in CORE_BY_WORD.items():
        band = e.get("grade_band", "")
        band_checked[band] += 1
        zh = (e.get("meaning_zh") or "").strip()
        ex = (e.get("example_original") or "").strip()
        flags = []
        if not zh or len(zh) > 24:
            flags.append("meaning_length")
        if not ex or not ex.rstrip('"').endswith((".", "!", "?")):
            flags.append("example_punctuation")
        wc = len(WORD_RE.findall(ex))
        if wc < 3 or wc > max_words.get(band, 24):
            flags.append("example_length")
        if word.lower() not in ex.lower() and word.lower()[:max(3, len(word) - 2)] not in ex.lower():
            flags.append("word_missing_in_example")
        if flags:
            issues.append({"word": word, "grade_band": band, "flags": flags, "example": ex})
    ai_report = {
        "framework": "AISimulatedPreReview-1.0",
        "note": "本报告为规则化 AI 预审（synthetic precheck），不是真人教师审校；review_status 保持原值，不将预审标为 human_reviewed。",
        "queue": {"n_rows": len(queue), "tier_counts": dict(tier_counts)},
        "precheck": {
            "n_checked": len(CORE_BY_WORD),
            "n_flagged": len(issues),
            "flagged_ratio": round(len(issues) / len(CORE_BY_WORD), 4) if CORE_BY_WORD else 0.0,
            "by_band_checked": dict(sorted(band_checked.items())),
            "flag_counts": dict(Counter(f for i in issues for f in i["flags"]).most_common()),
            "samples": issues[:30],
        },
    }
    apath = ROOT / "reports" / "v1.18" / "ai_pre_review_v132.json"
    apath.write_text(json.dumps(ai_report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"tiers": dict(tier_counts), "precheck_flagged": len(issues), "flag_counts": ai_report["precheck"]["flag_counts"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()