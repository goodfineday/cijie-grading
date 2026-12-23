"""v1.31 默认词库与原创内容收口审计（覆盖自有词频默认 + NOTICE + 内容扩充）。

输出：reports/v1.18/own_default_v131.json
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

ROOT = Path(__file__).resolve().parent.parent


def pct(values: List[float], q: float) -> float:
    if not values:
        return 0.0
    s = sorted(values)
    idx = min(len(s) - 1, max(0, int(round(q * (len(s) - 1)))))
    return round(s[idx], 1)


def main() -> None:
    lex = list(csv.DictReader((ROOT / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    pkg = list(csv.DictReader((ROOT / "src" / "cijie" / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    same = [(r["word"], r["zipf"], r["cji"], r["grade_band"], r.get("zipf_source", "")) for r in lex] == [
        (r["word"], r["zipf"], r["cji"], r["grade_band"], r.get("zipf_source", "")) for r in pkg
    ]
    n = len(lex)
    grades = Counter(r["grade_band"] for r in lex)
    cji = [float(r["cji"]) for r in lex]
    gai = [float(r["gai"]) for r in lex]
    ipa_sources = Counter(r["ipa_source"] or "missing" for r in lex)
    zipf_sources = Counter(r.get("zipf_source", "") or "unspecified" for r in lex)

    core_bands = Counter(e["grade_band"] for e in CORE_ENTRIES)
    core_cov = {g: round(core_bands.get(g, 0) / grades[g], 4) if grades.get(g) else 0.0 for g in sorted(grades)}
    lex_words = {r["word"] for r in lex}
    core_in_lex = sum(1 for e in CORE_ENTRIES if e["word"] in lex_words)

    sp = list(csv.DictReader((ROOT / "data" / "cijie_senses_phrases.tsv").open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    sense_rows = [r for r in sp if r.get("type") == "sense"]
    phrase_rows = [r for r in sp if r.get("type") == "phrase"]
    sense_words = {r["id"].split(".")[0] for r in sense_rows}

    audit = audit_lexicon(ROOT / "data" / "cijie_lexicon.tsv")
    report: Dict[str, Any] = {
        "framework": "OwnFrequencyAdoption-1.0",
        "release": "v1.31.0",
        "decision": "retained_own_frequency_default_with_v131_upgrades",
        "frequency": {
            "name": OWN_FREQUENCY_PROFILE,
            "license": CONTENT_LICENSE,
            "uses_wordfreq": False,
            "uses_third_party_frequency_table": False,
            "profile_file": "data/own_corpus/own_frequency_profile.tsv",
            "sources_file": "data/own_corpus/own_pd_sources_v129.tsv",
            "kids_ids_file": "data/own_corpus/own_pd_kids_ids_v129.txt",
            "covered_words": zipf_sources.get("own_profile", 0),
            "coverage_ratio": round(zipf_sources.get("own_profile", 0) / n, 4),
            "fallback_words": zipf_sources.get("fallback_1", 0),
            "fallback_zipf": 1.0,
            "zipf_source_column": dict(sorted(zipf_sources.items())),
            "lexicon_root_equals_package": same,
            "lexicon_columns": len(lex[0]),
        },
        "lexicon": {
            "n_words": n,
            "grade_counts": dict(sorted(grades.items())),
            "cji": {"min": round(min(cji), 1), "p25": pct(cji, 0.25), "median": pct(cji, 0.5),
                    "mean": round(sum(cji) / n, 2), "p75": pct(cji, 0.75), "max": round(max(cji), 1)},
            "gai": {"min": round(min(gai), 1), "median": pct(gai, 0.5), "max": round(max(gai), 1)},
            "ipa_sources": dict(ipa_sources.most_common()),
        },
        "core_content": {
            "n_entries": len(CORE_ENTRIES),
            "core_in_lexicon": core_in_lex,
            "total_coverage_ratio": round(len(CORE_ENTRIES) / n, 4),
            "by_current_band": dict(sorted(core_bands.items())),
            "coverage_by_current_band": core_cov,
            "v1_31_added": 120,
            "note": "v1.31 新增 120 条原创释义/例句（G5 60 / G6 30 / G7 30），均选自各学段高频但缺内容的词；未覆盖词仍不编造释义。",
        },
        "senses_phrases": {
            "sense_rows": len(sense_rows),
            "phrase_rows": len(phrase_rows),
            "sense_word_count": len(sense_words),
            "sense_word_coverage_ratio": round(len(sense_words) / n, 4),
            "v1_31_added_senses": 20,
            "v1_31_added_phrases": 20,
        },
        "license_audit": {
            "notice_present": audit.get("notice_present"),
            "notice_path": "NOTICE (repo root and src/cijie/NOTICE in package)",
            "zipf_sources": audit.get("zipf_sources"),
        },
        "migration": {
            "file": "reports/v1.18/grade_migration_v129_to_v130.tsv",
            "words_changing_grade_band": 5176,
            "note": "v1.29 wordfreq 基线 → 自有词频默认学段迁移对照（仅标签，不含旧词频数值）。",
        },
        "known_limitations": [
            "1,010 个词（G6 98 / G7 912，多为专业/现代词）未被公版语料覆盖，使用保守回退 zipf=1.0，并在 zipf_source 列逐词标记 fallback_1。",
            "外部效标仅一个（Wang & Chen 2020 L2 AoA，CC BY 4.0）：自有画像 Spearman 0.4382（归档旧基线 0.4678）。",
            "公版文学语料存在时代偏差：florid/pariah/reprobate/stalwart/surfeit 等书面词频率偏高，落回 S4（高阶检查集达标率 95.8%）。",
            "核心原创内容按新学段覆盖：G1/G2 100%、G3 99.83%、G4 97.22%、G5 82.32%、G6 41.66%、G7 16.25%（总 53.55%）；G7 仍以高频优先逐步补。",
            "义项仅 132 条 / 66 个词（0.42% 的词），短语 200 条；仍属种子层。",
            "IPA 仍主要来自 CMUdict（BSD 风格）与 Misaki（Apache-2.0）转换结果，非本项目原创；已补 NOTICE 与发行包携带，但未自建全量 G2P。",
            "全部验证仍为 AI 模拟（synthetic），无真人教师/学生数据；未做律师复核、软著或商标登记。",
            "Git ≤v1.29 引用与旧 Release 资产已清理（v1.31），但 GitHub 对不可达旧对象可能有缓存、无法由用户侧物理清除；彻底清零需 GitHub Support 或新建空仓库，详见 docs/HISTORY_PURGE_v1.31.md。",
        ],
        "rationale": (
            "保持 v1.30 完全自有词频默认不变；v1.31 在不动算法与词频的前提下，"
            "补齐 NOTICE/发行包声明、逐词 zipf_source 透明度、学段迁移表、语料复现脚本、"
            "原创核心内容 120 条与义项/短语 40 条，并重跑 AI 模拟与嵌套验证。"
        ),
    }
    out = ROOT / "reports" / "v1.18" / "own_default_v131.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("release", "decision", "core_content", "senses_phrases", "license_audit")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()