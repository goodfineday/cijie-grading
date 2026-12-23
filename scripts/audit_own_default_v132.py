"""v1.32 默认词库、内容与证据字段收口审计。

输出：reports/v1.18/own_default_v132.json
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

from cijie.core_content import CORE_ENTRIES
from cijie.frequency import OWN_FREQUENCY_PROFILE
from cijie.provenance import CONTENT_LICENSE, audit_lexicon
from cijie.senses_phrases import PHRASE_ENTRIES, SENSE_ENTRIES

ROOT = Path(__file__).resolve().parent.parent


def pct(values: List[float], q: float) -> float:
    if not values:
        return 0.0
    vals = sorted(values)
    idx = min(len(vals) - 1, max(0, int(round(q * (len(vals) - 1)))))
    return round(vals[idx], 1)


def read_tsv(path: Path) -> List[Dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def main() -> None:
    lex = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
    pkg = read_tsv(ROOT / "src" / "cijie" / "data" / "cijie_lexicon.tsv")
    fields = list(lex[0].keys())
    same = [{k: r.get(k, "") for k in fields} for r in lex] == [{k: r.get(k, "") for k in fields} for r in pkg]
    n = len(lex)
    grades = Counter(r["grade_band"] for r in lex)
    cji = [float(r["cji"]) for r in lex]
    gai = [float(r["gai"]) for r in lex]
    margins = [float(r["gai_margin"]) for r in lex if r.get("gai_margin") not in ("", None)]
    ipa_sources = Counter(r["ipa_source"] or "missing" for r in lex)
    zipf_sources = Counter(r.get("zipf_source", "") or "unspecified" for r in lex)
    evidence = Counter(r.get("frequency_evidence", "") or "unspecified" for r in lex)
    conf = Counter(r.get("zipf_confidence", "") or "unspecified" for r in lex)
    review = Counter(r.get("review_status", "") for r in lex)
    fallback_by_grade = Counter(r["grade_band"] for r in lex if r["zipf_source"] == "fallback_1")

    core_words = {e["word"] for e in CORE_ENTRIES}
    core_bands = Counter(e["grade_band"] for e in CORE_ENTRIES)
    core_cov = {g: round(core_bands.get(g, 0) / grades[g], 4) if grades.get(g) else 0.0 for g in sorted(grades)}
    core_in_lex = sum(1 for e in CORE_ENTRIES if e["word"] in {r["word"] for r in lex})

    sense_words = {e["word"] for e in SENSE_ENTRIES}
    multi_pos = [r["word"] for r in lex if r.get("pos_secondary")]
    multi_pos_with_senses = sum(1 for w in multi_pos if w in sense_words)

    audit = audit_lexicon(ROOT / "data" / "cijie_lexicon.tsv")
    report: Dict[str, Any] = {
        "framework": "OwnFrequencyAdoption-1.1",
        "release": "v1.32.0",
        "decision": "retained_own_frequency_default_with_modern_supplement_and_evidence_tiers",
        "frequency": {
            "name": OWN_FREQUENCY_PROFILE,
            "license": CONTENT_LICENSE,
            "uses_wordfreq": False,
            "uses_third_party_frequency_table": False,
            "profile_file": "data/own_corpus/own_frequency_profile.tsv",
            "sources_file": "data/own_corpus/own_pd_sources_v129.tsv",
            "kids_ids_file": "data/own_corpus/own_pd_kids_ids_v129.txt",
            "modern_manifest": "data/own_corpus/manifest.tsv (source_type=original_modern_supplement)",
            "zipf_source_column": dict(sorted(zipf_sources.items())),
            "frequency_evidence_column": dict(sorted(evidence.items())),
            "zipf_confidence_column": dict(sorted(conf.items())),
            "resolved_since_v131": 1010 - zipf_sources.get("fallback_1", 0),
            "fallback_words": zipf_sources.get("fallback_1", 0),
            "fallback_by_grade": dict(sorted(fallback_by_grade.items())),
            "fallback_zipf": 1.0,
            "lexicon_root_equals_package": same,
            "lexicon_columns": len(fields),
        },
        "lexicon": {
            "n_words": n,
            "grade_counts": dict(sorted(grades.items())),
            "cji": {
                "min": round(min(cji), 1),
                "p25": pct(cji, 0.25),
                "median": pct(cji, 0.5),
                "mean": round(sum(cji) / n, 2),
                "p75": pct(cji, 0.75),
                "max": round(max(cji), 1),
            },
            "gai": {"min": round(min(gai), 1), "median": pct(gai, 0.5), "max": round(max(gai), 1)},
            "gai_margin": {
                "median": pct(margins, 0.5),
                "lt_1": sum(1 for x in margins if x < 1.0),
                "lt_2": sum(1 for x in margins if x < 2.0),
                "note": "gai_margin 为 GAI 到最近 LEVEL_CUTS 切点的绝对距离；越小表示学段边界越敏感。",
            },
            "ipa_sources": dict(ipa_sources.most_common()),
            "review_status": dict(review.most_common()),
        },
        "core_content": {
            "n_entries": len(CORE_ENTRIES),
            "core_in_lexicon": core_in_lex,
            "total_coverage_ratio": round(len(core_entries := CORE_ENTRIES) / n, 4),
            "by_current_band": dict(sorted(core_bands.items())),
            "coverage_by_current_band": core_cov,
            "v1_32_added": 420,
            "note": "v1.32 新增 420 条原创释义/例句（G5 200 / G6 120 / G7 100），选自各学段高频但缺内容的词；未覆盖词仍不编造释义。",
        },
        "senses_phrases": {
            "sense_rows": len(SENSE_ENTRIES),
            "phrase_rows": len(PHRASE_ENTRIES),
            "sense_word_count": len(sense_words),
            "sense_word_coverage_ratio": round(len(sense_words) / n, 4),
            "multi_pos_words": len(multi_pos),
            "multi_pos_with_senses": multi_pos_with_senses,
            "multi_pos_coverage_ratio": round(multi_pos_with_senses / len(multi_pos), 4) if multi_pos else 0.0,
            "v1_32_added_senses": 104,
            "v1_32_added_phrases": 109,
        },
        "license_audit": {
            "notice_present": audit.get("notice_present"),
            "notice_path": "NOTICE (repo root and src/cijie/NOTICE in package)",
            "zipf_sources": audit.get("zipf_sources"),
        },
        "known_limitations": [
            f"{zipf_sources.get('fallback_1', 0)} 个词仍无自有语料覆盖，保留 fallback_1（zipf=1.0）并标记 frequency_evidence=missing / zipf_confidence=none；不伪装成实测词频。",
            f"{zipf_sources.get('own_morph_backoff', 0)} 个词使用形态回退弱先验（zipf_confidence=low），只适合作为排序占位，不应与实测词频等价使用。",
            f"{zipf_sources.get('own_modern_supplement', 0)} 个词仅由 23 篇、约 2,835 词元的原创现代补充语料覆盖（zipf_confidence=medium），现代语域证据仍不构成平衡通用语料。",
            "公版语料时代偏差仍在（florid/pariah/reprobate/stalwart/surfeit 已补现代用法但未做全局回归重校准）。",
            "外部效标仍仅一个（Wang & Chen 2020 L2 AoA，CC BY 4.0）；全部验证为 AI 模拟，无真人教师/学生数据。",
            "核心原创内容覆盖 56.21%（G5 90.76%、G6 45.22%、G7 17.96%）；义项 236 条/118 词，短语 309 条，仍为种子扩展层。",
            "IPA 仍主要来自 CMUdict 与 Misaki 转换结果，非本项目原创；已补 NOTICE 与发行包携带，但未自建全量 G2P。",
            "review_status 仍以 auto_assisted_unreviewed 为主；v1.32 只产出风险分层队列与 AI 预审，不把 AI 预审判定为真人复核。",
            "未做律师复核、软著或商标登记；GitHub 对不可达旧对象可能有缓存、无法由用户侧物理清除。",
        ],
        "rationale": (
            "保持 CGF-1.4 冻结；v1.32 先修复证据链与工程自洽："
            "移除 CI 的 wordfreq 依赖、为词频证据增加分级字段、补 23 篇原创现代语料与保守形态回退、"
            "新增 420 条核心释义/例句与 104 条义项/109 条短语、增加 gai_margin 与数据契约导出。"
        ),
    }
    out = ROOT / "reports" / "v1.18" / "own_default_v132.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "release": report["release"],
        "decision": report["decision"],
        "core_content": report["core_content"],
        "senses_phrases": report["senses_phrases"],
        "frequency": report["frequency"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()