"""v1.74 留出探针事后评估：不参与选词的词表在 11 档学段预设中的覆盖。"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cijie.curriculum_probes import PROBES  # noqa: E402
from cijie.grade_alignment import SCHOOL_PRESETS, select_school_preset  # noqa: E402
from cijie.holdout_probes_v165 import HOLDOUT_NOTE, HOLDOUT_PROBES_V165  # noqa: E402

ORDER = [
    "primary_basic", "primary_core", "junior_basic", "junior_core",
    "senior_compulsory", "senior_basic", "senior_selective", "senior_core",
    "senior_elective", "cet4_core", "cet6_core",
]
RELEVANT = {
    "primary_holdout": ["primary_basic", "primary_core"],
    "junior_holdout": ["junior_basic", "junior_core"],
    "academic_holdout": ["senior_basic", "senior_selective", "senior_core", "cet4_core", "cet6_core"],
}


def main() -> int:
    lex_rows = list(csv.DictReader((ROOT / "data" / "cijie_lexicon.tsv").open(encoding="utf-8-sig", newline=""), delimiter="\t"))
    lex_words = {r["word"].strip().lower() for r in lex_rows}
    original = {w.lower() for vs in PROBES.values() for w in vs}
    preset_sets = {k: {r["word"].strip().lower() for r in select_school_preset(lex_rows, k)} for k in ORDER}

    report = {
        "version": "1.74.0",
        "note": HOLDOUT_NOTE,
        "caveat": "留出探针由 AI 辅助自行挑选，未参与 v1.74 预设选词；覆盖结果只说明预设对这批词的包含情况，不构成真人外部效度、第三方基准或官方课标覆盖率。",
        "used_for_selection": False,
        "original_probe_overlap": {},
        "sets": {},
    }
    for name, words in HOLDOUT_PROBES_V165.items():
        uniq = sorted({w.strip().lower() for w in words})
        in_lex = [w for w in uniq if w in lex_words]
        missing_lex = sorted(set(uniq) - set(in_lex))
        overlap = sorted(set(uniq) & original)
        report["original_probe_overlap"][name] = len(overlap)
        by_preset = {k: round(len(set(uniq) & preset_sets[k]) / len(uniq), 4) for k in ORDER}
        rec = {
            "n": len(uniq),
            "in_lexicon": len(in_lex),
            "missing_from_lexicon": missing_lex,
            "overlap_with_original_probes": len(overlap),
            "by_preset": by_preset,
            "relevant_presets": RELEVANT[name],
            "relevant_coverage": {k: {"covered": len(set(uniq) & preset_sets[k]), "coverage": by_preset[k]} for k in RELEVANT[name]},
        }
        report["sets"][name] = rec
        print(name, "n", len(uniq), "missing_lex", len(missing_lex), "overlap", len(overlap), "relevant", rec["relevant_coverage"])
    out = ROOT / "reports" / "v1.18" / "holdout_eval_v174.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("wrote", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
