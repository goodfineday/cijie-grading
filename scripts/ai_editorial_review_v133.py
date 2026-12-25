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


_IRREGULAR = {
    "be": ("am", "is", "are", "was", "were", "been", "being"),
    "break": ("broke", "broken"),
    "bring": ("brought",),
    "come": ("came",),
    "draw": ("drew", "drawn"),
    "fall": ("fell", "fallen"),
    "get": ("got", "gotten"),
    "give": ("gave", "given"),
    "go": ("went", "gone"),
    "grow": ("grew", "grown"),
    "hold": ("held",),
    "pay": ("paid",),
    "run": ("ran",),
    "send": ("sent",),
    "sit": ("sat",),
    "stand": ("stood",),
    "take": ("took", "taken"),
    "tear": ("tore", "torn"),
    "wake": ("woke", "woken"),
}


def _forms(token: str) -> set[str]:
    t = token.lower().strip(".,!?;:\"'()[]")
    forms = {t}
    if t.endswith("y") and len(t) > 1:
        forms.add(t[:-1] + "ies")
        forms.add(t[:-1] + "ied")
    if t.endswith("e"):
        forms.add(t + "s")
        forms.add(t + "d")
        forms.add(t[:-1] + "ing")
    forms.add(t + "s")
    forms.add(t + "ed")
    forms.add(t + "ing")
    if len(t) >= 3 and t[-1] not in "aeiouwxy" and t[-2] in "aeiou" and t[-3] not in "aeiou":
        forms.add(t + t[-1] + "ed")
        forms.add(t + t[-1] + "ing")
    if t in _IRREGULAR:
        forms.update(_IRREGULAR[t])
    return forms


def _has_form(token: str, low: str) -> bool:
    for form in _forms(token):
        if re.search(r"\b" + re.escape(form) + r"\b", low):
            return True
    return False


def _appears(token: str, ex: str) -> bool:
    """Check that a word or phrase appears, allowing regular/irregular inflections.

    Phrasal entries such as ``get on`` are satisfied by ``got on``; the particle
    still has to appear literally so unrelated inflections are not accepted.
    """
    low = ex.lower()
    parts = [p for p in token.lower().split() if p]
    if not parts:
        return False
    if len(parts) == 1:
        return _has_form(parts[0], low)
    if not _has_form(parts[0], low):
        return False
    return all(re.search(r"\b" + re.escape(p) + r"\b", low) for p in parts[1:])


def check_example(word: str, example: str) -> list[str]:
    flags: list[str] = []
    ex = (example or "").strip()
    if not ex:
        return ["empty_example"]
    if not _punct_ok(ex):
        flags.append("missing_end_punct")
    if not _appears(word, ex):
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