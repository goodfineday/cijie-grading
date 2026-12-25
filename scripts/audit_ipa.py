"""音标质量审计：覆盖率、来源透明性与可疑模式（v1.14）。"""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

VOWELS = set("aeiouæɛɪəɑɔʊʌɜ")
ALLOWED_CHARS = set("abcdefghijklmnopqrstuvwxyzʤʧəɪɛæʊɑɔɜʌˈˌŋθðʃʒ")
ALLOWED_SOURCES = {
    "cmudict_ipa",
    "cmudict_spelling_variant",
    "misaki_lexicon_ipa",
    "cijie_morph_ipa",
    "cijie_rule_ipa",
    "cijie_manual_ipa",
    "affix_composed_approx",
}


def audit(path: Path) -> dict:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    sources = Counter(r["ipa_source"] or "missing" for r in rows)
    missing = [r["word"] for r in rows if not r["ipa"].strip()]
    bad_chars = []
    bad_source = []
    no_vowel = []
    multi_primary = []
    for r in rows:
        ipa = r["ipa"].strip()
        src = r["ipa_source"].strip()
        if ipa:
            if src not in ALLOWED_SOURCES:
                bad_source.append(r["word"])
            if any(c not in ALLOWED_CHARS for c in ipa):
                bad_chars.append(r["word"])
            if not any(c in VOWELS for c in ipa):
                no_vowel.append(r["word"])
            if ipa.count("ˈ") > 1:
                multi_primary.append(r["word"])
        else:
            if src:
                bad_source.append(r["word"])
    return {
        "n_words": len(rows),
        "missing_ipa": len(missing),
        "coverage": round((len(rows) - len(missing)) / len(rows), 4) if rows else 0.0,
        "source_counts": dict(sources),
        "bad_source_words": bad_source[:50],
        "bad_char_words": bad_chars[:50],
        "no_vowel_words": no_vowel[:50],
        "multi_primary_stress_words": multi_primary[:50],
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lexicon", default="data/cijie_lexicon.tsv")
    ap.add_argument("--out", default="reports/v1.14/ipa_audit.json")
    args = ap.parse_args()
    result = audit(Path(args.lexicon))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())