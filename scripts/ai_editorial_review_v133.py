"""v1.33 AI 模拟编辑复审 + GAI 软概率诊断。

说明：这是规则化的 AI 预审（synthetic_ai_editorial_review），不是真人审校，也不修改
review_status。输出 reports/v1.18/ai_editorial_review_v133.json 与可选 TSV。
"""

from __future__ import annotations

import csv
import json
import math
import re
from pathlib import Path

from cijie.grade_alignment import LEVEL_CUTS, gai_level_posterior

ROOT = Path(__file__).resolve().parent.parent
CJK = re.compile(r"[\u4e00-\u9fff]")
LATIN_WORD = re.compile(r"[a-zA-Z][a-zA-Z'-]*")
HEADWORD = re.compile(r"^[a-z][a-z' -]*$")


def read_tsv(p: Path) -> list[dict[str, str]]:
    with p.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def _punct_ok(ex: str) -> bool:
    return ex.rstrip('"\'”’)]').strip().endswith((".", "!", "?"))


def _appears(token: str, ex: str) -> bool:
    low = ex.lower()
    t = token.lower()
    if t in low:
        return True
    if len(t) >= 3 and (t[:-1] in low or t + "s" in low or t + "ed" in low or t + "ing" in low):
        return True
    return False


def check_example(word: str, example: str) -> list[str]:
    flags: list[str] = []
    ex = (example or "").strip()
    if not ex:
        return ["empty_example"]
    if not _punct_ok(ex):
        flags.append("missing_end_punct")
    probe = word if " " not in word else word.split()[0]
    if not _appears(probe, ex):
        flags.append("word_not_in_example")
    if len(LATIN_WORD.findall(ex)) > 16:
        flags.append("too_long")
    if len(LATIN_WORD.findall(ex)) < 3:
        flags.append("too_short")
    return flags


def main() -> int:
    core = read_tsv(ROOT / "data" / "cijie_core_content.tsv")
    sp = read_tsv(ROOT / "data" / "cijie_senses_phrases.tsv")
    lex = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")

    core_issues: list[dict] = []
    for r in core:
        flags = check_example(r.get("word", ""), r.get("example_original", ""))
        if not CJK.search(r.get("meaning_zh", "")):
            flags.append("meaning_missing_cjk")
        if not HEADWORD.match(r.get("word", "")):
            flags.append("headword_shape")
        if flags:
            core_issues.append({"word": r["word"], "flags": flags})

    sp_issues: list[dict] = []
    for r in sp:
        flags = check_example(r.get("text", ""), r.get("example_original", ""))
        if not CJK.search(r.get("meaning_zh", "")):
            flags.append("meaning_missing_cjk")
        if flags:
            sp_issues.append({"id": r.get("id") or r.get("text", ""), "flags": flags})

    entropies: list[float] = []
    low_certainty = 0
    for r in lex:
        try:
            gai = float(r.get("gai", ""))
        except ValueError:
            continue
        probs = gai_level_posterior(gai, sigma=2.0)
        ent = -sum(p * math.log(p + 1e-12) for p in probs.values())
        entropies.append(ent)
        if max(probs.values()) < 0.8:
            low_certainty += 1
    entropies.sort()
    n = len(entropies)
    report = {
        "review_mode": "synthetic_ai_editorial_review_v1.33",
        "human_review": False,
        "modifies_review_status": False,
        "core_checked": len(core),
        "core_issues": len(core_issues),
        "core_issue_samples": core_issues[:30],
        "senses_phrases_checked": len(sp),
        "senses_phrases_issues": len(sp_issues),
        "senses_phrases_issue_samples": sp_issues[:30],
        "gai_posterior": {
            "sigma": 2.0,
            "n": n,
            "mean_entropy_nats": round(sum(entropies) / n, 4) if n else None,
            "p50_entropy_nats": round(entropies[n // 2], 4) if n else None,
            "low_certainty_lt_0_8": low_certainty,
            "low_certainty_ratio": round(low_certainty / n, 4) if n else None,
            "level_cuts": list(LEVEL_CUTS),
        },
        "caveat": "规则化 AI 预审只做形式与一致性检查，不能替代真人/教师逐条审读，也不构成任何官方审定。",
    }
    out = ROOT / "reports" / "v1.18" / "ai_editorial_review_v133.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("core_checked", "core_issues", "senses_phrases_checked", "senses_phrases_issues", "gai_posterior")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())