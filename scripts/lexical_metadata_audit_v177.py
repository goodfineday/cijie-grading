"""v1.77 词性/词条元数据审计：可疑缺口头部词 + 可审计覆盖层输出。"""
from __future__ import annotations
import csv, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cijie.lexical_overrides import LEXICAL_OVERRIDES, SUSPICIOUS_HEADWORDS, effective_row, override_profile  # noqa: E402
from cijie.teaching_tiers_v177 import classify_teaching_tier  # noqa: E402


def rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def main() -> int:
    lex = {r["word"].strip().lower(): r for r in rows(ROOT / "data" / "cijie_lexicon.tsv")}
    def raw_tier(row):
        et = str(row.get("entry_type", "") or "").lower()
        pos = str(row.get("pos", "") or "").lower()
        if et in ("inflected", "proper_name", "abbreviation"):
            return "recognition"
        return "depth" if pos in ("noun", "verb", "adj") else "usage"
    audit = []
    for w in SUSPICIOUS_HEADWORDS:
        r = lex.get(w)
        if not r:
            continue
        before = raw_tier(r)
        after = classify_teaching_tier(effective_row(r))["tier"]
        audit.append({
            "word": w,
            "pos_before": r.get("pos", ""),
            "entry_type_before": r.get("entry_type", ""),
            "pos_after": effective_row(r).get("pos", ""),
            "entry_type_after": effective_row(r).get("entry_type", ""),
            "tier_before": before,
            "tier_after": after,
            "override": w in LEXICAL_OVERRIDES,
            "reason": LEXICAL_OVERRIDES.get(w, {}).get("reason", "no_override"),
            "grade_band": r.get("grade_band", ""),
            "zipf": r.get("zipf", ""),
        })
    out = {
        "version": "1.77.0",
        "kind": "lexical_metadata_audit_ai_assisted",
        "synthetic": True,
        "human_review": False,
        "override_profile": override_profile(),
        "audited_headwords": len(audit),
        "changed_by_override": sum(1 for a in audit if a["pos_before"] != a["pos_after"] or a["entry_type_before"] != a["entry_type_after"]),
        "tier_moved_out_of_depth": sum(1 for a in audit if a["tier_before"] == "depth" and a["tier_after"] != "depth"),
        "items": audit,
        "note": "本审计是 AI 辅助规则与词条编辑判断，不修改冻结主词库；覆盖只作用于 v1.77 教学分层与队列，仍待真人教师复核。",
    }
    rep = ROOT / "reports" / "v1.18"
    (rep / "lexical_metadata_audit_v177.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with (rep / "lexical_overrides_v177.tsv").open("w", encoding="utf-8", newline="") as fh:
        cols = ["word", "pos_before", "entry_type_before", "pos_after", "entry_type_after", "tier_before", "tier_after", "override", "reason", "grade_band", "zipf"]
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for a in audit:
            w.writerow({k: a[k] for k in cols})
    print(json.dumps({"audited": len(audit), "overrides": len(LEXICAL_OVERRIDES), "changed": out["changed_by_override"], "moved_out_of_depth": out["tier_moved_out_of_depth"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())