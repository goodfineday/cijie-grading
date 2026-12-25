"""v1.59 综合质量审计：IPA、学段预设、SDK 词元/短语、内容缺口与导出计划。

只读数据并输出可复现的 JSON 报告；不修改词库、核心内容或导出产物。
"""
from __future__ import annotations

import csv
import json
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from cijie import __version__, sdk  # noqa: E402
from cijie.core_content import CORE_BY_WORD  # noqa: E402
from cijie.exporters import MINIPROGRAM_DAILY_NEW_LIMIT, export_learning_pack  # noqa: E402
from cijie.grade_alignment import (  # noqa: E402
    CURRICULUM_MODERN_SEED_TERMS,
    PRESET_SEED_CJI_CEILING_V159,
    SCHOOL_PRESETS,
    select_school_preset,
)
from cijie.ipa import VOWEL_PHONES  # noqa: E402

OUT = ROOT / "reports" / "v1.18" / "quality_audit_v159.json"
ALLOWED_CHARS = set("abdefghijklmnoprstuvwzæðŋθʃʒʧʤɪɛɑɔʊʌəɜˈˌ")
VOWEL_CHARS = set("aeiouæɑɔɛɜəɪʊʌ")


def _vowel_groups(ipa: str) -> int:
    s = re.sub(r"[ˈˌ]", "", ipa)
    s = s.replace("eɪ", "V").replace("aɪ", "V").replace("ɔɪ", "V").replace("aʊ", "V").replace("oʊ", "V")
    s = s.replace("ɜr", "V").replace("ər", "V")
    return sum(1 for ch in s if ch in VOWEL_CHARS or ch == "V")


def _stressed_starts_with_schwa(ipa: str) -> bool:
    for m in re.finditer(r"[ˈˌ]([^ˈˌ]*)", ipa):
        seg = m.group(1)
        for ch in seg:
            if ch in VOWEL_CHARS:
                if ch == "ə":
                    return True
                break
    return False


def main() -> int:
    with (ROOT / "data" / "cijie_lexicon.tsv").open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    by_word = {r["word"]: r for r in rows}
    ipa_bad_chars = []
    ipa_missing = 0
    ipa_multi_primary = []
    ipa_no_primary_multi = []
    ipa_stressed_schwa = []
    for r in rows:
        ipa = r.get("ipa", "").strip()
        if not ipa:
            ipa_missing += 1
            continue
        if set(ipa) - ALLOWED_CHARS:
            ipa_bad_chars.append({"word": r["word"], "ipa": ipa, "chars": sorted(set(ipa) - ALLOWED_CHARS)})
        if ipa.count("ˈ") > 1:
            ipa_multi_primary.append(r["word"])
        if _vowel_groups(ipa) >= 2 and "ˈ" not in ipa:
            ipa_no_primary_multi.append(r["word"])
        if _stressed_starts_with_schwa(ipa):
            ipa_stressed_schwa.append(r["word"])
    expected_ipa = {
        "but": "bʌt", "bus": "bʌs", "love": "lʌv", "mother": "ˈmʌðər", "study": "ˈstʌdi",
        "does": "dʌz", "just": "ʤʌst", "spring": "sprɪŋ", "hurry": "ˈhɜri", "worry": "ˈwɜri",
        "sustainable": "səˈsteɪnəbəl", "tv": "ˌtiˈvi",
    }
    ipa_expected_mismatch = [
        {"word": w, "expected": want, "actual": by_word[w]["ipa"]}
        for w, want in expected_ipa.items() if by_word.get(w, {}).get("ipa") != want
    ]

    presets = {}
    seeds = set(CURRICULUM_MODERN_SEED_TERMS)
    keywords = {"technology", "data", "software", "climate", "pollution", "volunteer", "stress", "sustainable", "innovation", "globalization", "assessment", "algorithm", "digital"}
    for name, cfg in SCHOOL_PRESETS.items():
        sel = select_school_preset(rows, name)
        words = {r["word"] for r in sel}
        ceiling = PRESET_SEED_CJI_CEILING_V159.get(name, 100.0)
        seed_hits = words & seeds
        presets[name] = {
            "count": len(sel),
            "target": cfg.get("target"),
            "seed_count": len(seed_hits),
            "seed_share": round(len(seed_hits) / len(sel), 4) if sel else 0.0,
            "selection_mode": cfg.get("selection_mode", "child_first"),
            "seed_priority_applied": cfg.get("selection_mode", "child_first") == "curriculum_priority",
            "seed_over_ceiling": sorted(w for w in seed_hits if float(by_word[w]["cji"]) > ceiling) if cfg.get("selection_mode", "child_first") == "curriculum_priority" else [],
            "max_seed_cji": round(max((float(by_word[w]["cji"]) for w in seed_hits), default=0.0), 1),
            "max_cji": round(max(float(r["cji"]) for r in sel), 1),
            "modern_keywords_hit": len(words & keywords),
            "modern_keywords_missing": sorted(keywords - words),
            "flagged_content_hits": sorted(w for w in words if by_word[w].get("content_flag") in {"medium", "high"}),
            "exclude_flags": sorted(cfg.get("exclude_flags", set())),
        }
    invariant = {
        "base_with_other_lemma": sorted(r["word"] for r in rows if r["entry_type"] == "base" and r["lemma"] != r["word"]),
        "inflected_family_mismatch": sorted(r["word"] for r in rows if r["entry_type"] == "inflected" and r["word_family_id"] != r["lemma"]),
    }
    lookup_checks = {}
    for q in ["was", "is", "has", "does", "went", "gone", "seen", "risen", "done", "broken", "care", "decision"]:
        rec = sdk.lookup_word(q, include_content=True)
        lookup_checks[q] = None if rec is None else {
            "word": rec["word"], "matched_form": rec["matched_form"], "lemma": rec.get("lemma"),
            "entry_type": rec.get("entry_type"), "word_family_id": rec.get("word_family_id"),
            "pos_secondary": rec.get("pos_secondary"),
            "phrases": [p["phrase"] for p in rec.get("phrases", [])],
            "content_status": rec.get("content_status"),
        }
    missing_words = [r for r in rows if r["word"] not in CORE_BY_WORD]
    content_gap = {
        "core_entries": len(CORE_BY_WORD),
        "missing_count": len(missing_words),
        "missing_by_band": dict(sorted(Counter(r["grade_band"] for r in missing_words).items())),
        "sample_missing": [r["word"] for r in missing_words[:20]],
        "example_zh_present": sum(1 for e in CORE_BY_WORD.values() if e.get("example_zh")),
        "example_zh_status": "pending_original_translation_no_external_mt",
    }
    plan_checks = {}
    with tempfile.TemporaryDirectory() as td:
        for preset in ["primary_basic", "junior_core", "cet6_core"]:
            out = Path(td) / preset
            export_learning_pack(preset=preset, out_dir=out, formats=["miniprogram"], bundle=False)
            plan = json.loads((out / "miniprogram" / "plan.json").read_text(encoding="utf-8"))
            plan_checks[preset] = {
                "total_words": plan["total_words"], "days": plan["days"],
                "daily_new_limit": plan["daily_new_limit"],
                "introduced_total": plan["introduced_total"],
                "remaining_count": plan["remaining_count"],
                "max_new_in_day": max(d["new_count"] for d in plan["schedule"]),
                "min_new_in_day": min(d["new_count"] for d in plan["schedule"]),
            }
    report = {
        "version": __version__,
        "ipa": {
            "missing": ipa_missing, "bad_chars": ipa_bad_chars, "multi_primary": ipa_multi_primary,
            "no_primary_multi": ipa_no_primary_multi, "stressed_schwa": ipa_stressed_schwa,
            "expected_mismatch": ipa_expected_mismatch,
            "sources": dict(sorted(Counter(r.get("ipa_source", "") for r in rows).items())),
            "ahas": sum(1 for r in rows if "ʌ" in r.get("ipa", "")),
            "nurse": sum(1 for r in rows if "ɜ" in r.get("ipa", "")),
        },
        "presets": presets,
        "metadata_invariants": invariant,
        "lookup_checks": lookup_checks,
        "content_gap": content_gap,
        "export_plan_checks": plan_checks,
        "passed": (
            ipa_missing == 0 and not ipa_bad_chars and not ipa_multi_primary and not ipa_no_primary_multi
            and not ipa_stressed_schwa and not ipa_expected_mismatch and not invariant["base_with_other_lemma"]
            and not invariant["inflected_family_mismatch"]
            and all(v["count"] == v["target"] for v in presets.values())
            and all(not v["seed_over_ceiling"] for v in presets.values())
            and all(v["max_new_in_day"] <= MINIPROGRAM_DAILY_NEW_LIMIT for v in plan_checks.values())
        ),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({
        "version": __version__, "passed": report["passed"], "ipa_missing": ipa_missing,
        "multi_primary": len(ipa_multi_primary), "no_primary_multi": len(ipa_no_primary_multi),
        "stressed_schwa": len(ipa_stressed_schwa), "expected_mismatch": ipa_expected_mismatch,
        "metadata_base_lemma": len(invariant["base_with_other_lemma"]), "missing_content": len(missing_words),
        "out": str(OUT),
    }, ensure_ascii=False))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
