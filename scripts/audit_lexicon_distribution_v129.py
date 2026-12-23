"""词库分布与内容覆盖审计（v1.29）。

只做统计与缺口盘点：学段分布、CJI/GAI 分位、多词性/义项/短语覆盖、核心原创内容覆盖。
不引用任何教材目录、单元标题或课标原文。
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent


def pct(values: List[float], q: float) -> float:
    if not values:
        return 0.0
    s = sorted(values)
    idx = min(len(s) - 1, max(0, int(round(q * (len(s) - 1)))))
    return round(s[idx], 1)


def main() -> None:
    lex = list(csv.DictReader((ROOT / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    n = len(lex)
    cji = [float(r["cji"]) for r in lex]
    gai = [float(r["gai"]) for r in lex if str(r.get("gai", "")).strip()]
    grades = Counter(r["grade_band"] for r in lex)
    levels = Counter(r.get("level", "") for r in lex)
    pos = Counter((r.get("pos") or "").split("|")[0] for r in lex)
    multi_pos = sum(1 for r in lex if str(r.get("pos_secondary", "")).strip())
    family = len({r.get("word_family_id") for r in lex if str(r.get("word_family_id", "")).strip()})
    child_eligible = sum(1 for r in lex if str(r.get("child_eligible")) == "1")

    # 义项与短语
    sp = list(csv.DictReader((ROOT / "data" / "cijie_senses_phrases.tsv").open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    sense_words = {r["id"].split(".")[0] for r in sp if r.get("type") == "sense"}
    sp_words = {r["id"].split(".")[0] for r in sp if r.get("type") == "sense"}
    phrases = [r for r in sp if r.get("type") == "phrase"]
    sp_by_band = Counter(next((r["grade_band"] for r in lex if r["word"] == w), "") for w in sp_words)

    # 核心原创内容
    core = list(csv.DictReader((ROOT / "data" / "cijie_core_content.tsv").open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    core_by_band = Counter(r["grade_band"] for r in core)
    core_cov = {g: round(core_by_band.get(g, 0) / grades[g], 4) if grades.get(g) else 0.0 for g in sorted(grades)}
    total_cov = round(len(core) / n, 4)

    # 多词性词的义项缺口
    multi_pos_words = [r["word"] for r in lex if str(r.get("pos_secondary", "")).strip()]
    multi_pos_missing = [w for w in multi_pos_words if w not in sense_words]

    report: Dict[str, Any] = {
        "framework": "LexiconDistributionAudit-1.0",
        "n_words": n,
        "grade_counts": dict(sorted(grades.items())),
        "grade_share": {g: round(c / n, 4) for g, c in sorted(grades.items())},
        "cji": {"min": round(min(cji), 1), "p25": pct(cji, 0.25), "median": pct(cji, 0.5), "mean": round(sum(cji) / n, 2),
                "p75": pct(cji, 0.75), "max": round(max(cji), 1)},
        "gai": {"n": len(gai), "min": round(min(gai), 1), "median": pct(gai, 0.5), "max": round(max(gai), 1)} if gai else None,
        "level_counts": dict(sorted(levels.items())),
        "pos_top": dict(pos.most_common(8)),
        "multi_pos_words": multi_pos,
        "word_families": family,
        "child_pool_eligible": child_eligible,
        "senses_phrases": {
            "n_rows": len(sp),
            "n_sense_rows": sum(1 for r in sp if r.get("type") == "sense"),
            "n_sense_words": len(sense_words),
            "sense_word_coverage_ratio": round(len(sense_words) / n, 4),
            "n_phrase_rows": len(phrases),
            "sense_words_by_band": dict(sorted(sp_by_band.items())),
            "multi_pos_words_missing_sense": {"count": len(multi_pos_missing), "sample": multi_pos_missing[:30]},
        },
        "core_content": {
            "n_entries": len(core),
            "total_coverage_ratio": total_cov,
            "by_band": dict(sorted(core_by_band.items())),
            "coverage_by_band": core_cov,
        },
        "note": "本报告只盘点自有词库的统计分布与自有内容覆盖；G1–G7 是原创学段适配带，不对应任何教材或官方课标。",
    }
    out = ROOT / "reports" / "v1.18" / "lexicon_distribution_audit_v129.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()