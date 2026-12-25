"""v1.58 质量审计：学习闭环修复、现代主题预设覆盖、同形词元数据与原创内容。

只读取仓库数据与导出的预设词表，不修改任何数据。输出 JSON 供发布报告与
文档一致性脚本引用；所有判断均为项目自检，不是真人审校或真实学生学习
效果证据。
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

from cijie.core_content import CORE_ENTRIES, CORE_BY_WORD
from cijie.exporters import preset_word_list
from cijie.grade_alignment import SCHOOL_PRESETS
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "v1.18" / "upgrade_audit_v158.json"

MODERN_KEYWORDS = [
    "technology", "data", "software", "climate", "pollution", "volunteer",
    "stress", "sustainable", "innovation", "globalization", "assessment",
    "algorithm", "digital",
]
MODERN_PRESETS = [
    "junior_core", "senior_compulsory", "senior_basic", "senior_selective",
    "senior_core", "senior_elective", "cet4_core", "cet6_core",
]
HOMOGRAPH_EXPECTED = {
    "found": ("base", "found", "建立"),
    "may": ("base", "may", "五月"),
    "march": ("base", "march", "三月"),
    "august": ("base", "august", "八月"),
    "polish": ("base", "polish", "波兰"),
    "china": ("base", "china", "瓷器"),
    "saw": ("base", "saw", "锯子"),
    "lay": ("base", "lay", "放置"),
    "rose": ("base", "rose", "玫瑰"),
    "shot": ("base", "shot", "投篮"),
    "spoke": ("base", "spoke", "说话"),
    "thought": ("base", "thought", "想法"),
    "bit": ("base", "bit", "一点"),
    "felt": ("base", "felt", "毛毡"),
    "drunk": ("base", "drunk", "喝醉"),
    "had": ("inflected", "have", "有"),
    "was": ("inflected", "be", "是"),
}


def _read_tsv(path: Path) -> List[Dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def main() -> int:
    lex = _read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
    by_word = {r["word"].strip().lower(): r for r in lex}
    prov = _read_tsv(ROOT / "data" / "cijie_core_provenance.tsv")

    homograph_rows = []
    for word, (etype, lemma, token) in HOMOGRAPH_EXPECTED.items():
        row = by_word.get(word, {})
        core = CORE_BY_WORD.get(word, {})
        ok = (
            row.get("entry_type") == etype
            and row.get("lemma") == lemma
            and token in core.get("meaning_zh", "")
        )
        homograph_rows.append({
            "word": word,
            "entry_type": row.get("entry_type", ""),
            "lemma": row.get("lemma", ""),
            "meaning_zh": core.get("meaning_zh", ""),
            "example_original": core.get("example_original", ""),
            "ok": ok,
        })

    presets: Dict[str, Any] = {}
    modern_hits: Dict[str, List[str]] = {}
    for name in SCHOOL_PRESETS:
        words = preset_word_list(name)
        word_set = set(words)
        band_counts = Counter(str(by_word[w].get("grade_band", "")) for w in words if w in by_word)
        hits = [k for k in MODERN_KEYWORDS if k in word_set]
        missing = [k for k in MODERN_KEYWORDS if k not in word_set]
        presets[name] = {
            "target": SCHOOL_PRESETS[name]["target"],
            "count": len(words),
            "unique": len(word_set) == len(words),
            "core_coverage": round(sum(1 for w in words if w in CORE_BY_WORD) / max(1, len(words)), 4),
            "band_counts": dict(sorted(band_counts.items())),
            "modern_hits": hits,
            "modern_missing": missing,
        }
        if name in MODERN_PRESETS:
            modern_hits[name] = missing

    senior_core = set(preset_word_list("senior_core"))
    archaic = ["goodly", "wistful", "approbation", "hovel"]
    core_examples = [e["example_original"] for e in CORE_ENTRIES]
    all_examples = core_examples + [e["example_original"] for e in SENSE_ENTRIES] + [e["example_original"] for e in PHRASE_ENTRIES]

    report: Dict[str, Any] = {
        "schema": "cijie-upgrade-audit-1.58",
        "version": "1.58.0",
        "generated_at": "2026-12-25",
        "synthetic": True,
        "human_review": False,
        "is_official_curriculum": False,
        "lexicon": {
            "rows": len(lex),
            "columns": len(lex[0]) if lex else 0,
            "ipa_nonempty": sum(1 for r in lex if str(r.get("ipa", "")).strip()),
            "ipa_missing": [r["word"] for r in lex if not str(r.get("ipa", "")).strip()],
        },
        "core_content": {
            "entries": len(CORE_ENTRIES),
            "unique_words": len(CORE_BY_WORD),
            "examples": len(core_examples),
            "unique_core_examples": len(set(core_examples)),
            "duplicate_core_examples": len(core_examples) - len(set(core_examples)),
            "unique_all_examples": len(set(all_examples)),
            "duplicates_all": len(all_examples) - len(set(all_examples)),
            "by_band": dict(sorted(Counter(e["grade_band"] for e in CORE_ENTRIES).items())),
        },
        "senses_phrases": {
            "senses": len(SENSE_ENTRIES),
            "phrases": len(PHRASE_ENTRIES),
            "total": len(SENSE_ENTRIES) + len(PHRASE_ENTRIES),
        },
        "homographs": {
            "checked": len(homograph_rows),
            "passed": sum(1 for r in homograph_rows if r["ok"]),
            "rows": homograph_rows,
        },
        "provenance": {
            "rows": len(prov),
            "override_rows": sum(1 for r in prov if r.get("source_module") == "content_overrides_v158"),
            "human_review_true": sum(1 for r in prov if r.get("human_review") == "true"),
        },
        "presets": presets,
        "modern_keywords": MODERN_KEYWORDS,
        "modern_preset_missing": modern_hits,
        "modern_all_covered": all(not v for v in modern_hits.values()),
        "senior_core_excludes_archaic": {w: w not in senior_core for w in archaic},
        "boundaries": [
            "本审计为项目自检与规则校验，不是真人教师审校，也不构成真实学生学习效果证据。",
            "11 档学段预设是原创可配置累计预设，不是官方课标、教材或考试范围。",
            "主词库 IPA 按用户要求暂不追求完全自有版权；内容为 AI 辅助原创并标注 synthetic=true / human_review=false。",
            "G7 核心内容覆盖仍非 100%，未覆盖词不编造释义。",
        ],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({
        "out": str(OUT),
        "homographs_passed": report["homographs"]["passed"],
        "modern_all_covered": report["modern_all_covered"],
        "core_unique_examples": report["core_content"]["unique_core_examples"],
        "duplicates_all": report["core_content"]["duplicates_all"],
        "override_rows": report["provenance"]["override_rows"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
