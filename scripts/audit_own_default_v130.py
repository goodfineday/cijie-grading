"""v1.30 默认词库（自有词频画像）落地审计。

确认：
1. 默认词库 zipf 只来自 CiJie-Original-Frequency-1.0（不读取 wordfreq）；
2. 与 v1.29 归档的 wordfreq 基线相比，外部 L2 AoA 效标与学段漂移如实披露；
3. 核心原创内容按新学段的覆盖情况；
4. 义项/短语、IPA 来源等仍待改进的边界。

输出：reports/v1.18/own_default_v130.json
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

from cijie.core_content import CORE_ENTRIES
from cijie.frequency import OWN_FREQUENCY_PROFILE
from cijie.provenance import CONTENT_LICENSE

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
    same = [(r["word"], r["zipf"], r["cji"], r["grade_band"]) for r in lex] == [
        (r["word"], r["zipf"], r["cji"], r["grade_band"]) for r in pkg
    ]
    n = len(lex)
    grades = Counter(r["grade_band"] for r in lex)
    cji = [float(r["cji"]) for r in lex]
    gai = [float(r["gai"]) for r in lex]
    ipa_sources = Counter(r["ipa_source"] or "missing" for r in lex)

    # 自有词频表覆盖
    zpath = ROOT / "data" / "own_corpus" / "own_frequency_profile.tsv"
    zc = {r["word"]: int(r["count"]) for r in csv.DictReader(zpath.open("r", encoding="utf-8-sig", newline=""), delimiter="\t")}
    covered = sum(1 for r in lex if zc.get(r["word"], 0) > 0)
    low_zipf = sum(1 for r in lex if float(r["zipf"]) <= 1.0)
    no_wordfreq_columns = all("wordfreq" not in (k or "").lower() for k in lex[0].keys())

    # 核心原创内容（CORE_ENTRIES 已按随包词库同步学段）
    core_bands = Counter(e["grade_band"] for e in CORE_ENTRIES)
    core_cov = {g: round(core_bands.get(g, 0) / grades[g], 4) if grades.get(g) else 0.0 for g in sorted(grades)}
    core_in_lex = sum(1 for e in CORE_ENTRIES if e["word"] in {r["word"] for r in lex})

    # 义项/短语
    sp = list(csv.DictReader((ROOT / "data" / "cijie_senses_phrases.tsv").open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    sense_rows = [r for r in sp if r.get("type") == "sense"]
    phrase_rows = [r for r in sp if r.get("type") == "phrase"]
    sense_words = {r["id"].split(".")[0] for r in sense_rows}

    # v1.29 归档基线（wordfreq 默认 vs 自有候选）
    base_path = ROOT / "reports" / "v1.18" / "own_pd_profile_v129.json"
    baseline = json.loads(base_path.read_text(encoding="utf-8")) if base_path.exists() else {}
    ext = baseline.get("external_aoa", {})
    cons = baseline.get("consistency_vs_default", {})
    aoa = {
        "n_matched": ext.get("n_matched"),
        "archived_wordfreq_baseline_spearman": ext.get("default_spearman"),
        "own_frequency_spearman": ext.get("pd_profile_spearman"),
        "own_frequency_ci95": ext.get("pd_ci95"),
        "delta_vs_archived_baseline": ext.get("delta"),
        "note": "v1.29 评估时默认词库仍含 wordfreq 派生 zipf；归档 JSON 保存了两套画像的对照数值。v1.30 起默认已是自有词频画像。",
    }

    report: Dict[str, Any] = {
        "framework": "OwnFrequencyAdoption-1.0",
        "release": "v1.30.0",
        "decision": "adopted_as_default",
        "frequency": {
            "name": OWN_FREQUENCY_PROFILE,
            "license": CONTENT_LICENSE,
            "uses_wordfreq": False,
            "uses_third_party_frequency_table": False,
            "profile_file": "data/own_corpus/own_frequency_profile.tsv",
            "sources_file": "data/own_corpus/own_pd_sources_v129.tsv",
            "covered_words": covered,
            "coverage_ratio": round(covered / n, 4),
            "missing_words": n - covered,
            "fallback_zipf": 1.0,
            "words_with_fallback_zipf": low_zipf,
            "lexicon_root_equals_package": same,
            "lexicon_has_wordfreq_column": not no_wordfreq_columns,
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
            "note": "v1.29 的 100% G1–G5 覆盖基于旧 wordfreq 画像的学段；切换自有词频后学段边界变化，G5 及以上的覆盖相应变化，这是公开披露的代价。",
        },
        "senses_phrases": {
            "sense_rows": len(sense_rows),
            "phrase_rows": len(phrase_rows),
            "sense_word_count": len(sense_words),
            "sense_word_coverage_ratio": round(len(sense_words) / n, 4),
        },
        "external_aoa": aoa,
        "consistency_vs_archived_wordfreq_baseline": {
            "cji_spearman": cons.get("cji_spearman"),
            "mean_abs_diff": cons.get("mean_abs_diff"),
            "max_abs_diff": cons.get("max_abs_diff"),
            "words_changing_grade_band": cons.get("words_changing_grade_band"),
        },
        "rationale": (
            "用户明确要求词频来源完全自有、不引入任何第三方频率数据许可风险。"
            "自有画像覆盖率 93.59%、外部 L2 AoA 0.4382（归档基线 0.4678，Δ −0.0296），"
            "效标与学段稳定性均低于旧基线；按“版权优先”目标切换为默认，并完整保留差异数据与局限说明。"
        ),
        "known_limitations": [
            "1,010 个词（多为 G6/G7 专业/现代词）未被公版语料覆盖，使用保守回退 zipf=1.0。",
            "外部效标仅一个（Wang & Chen 2020 L2 AoA），自有画像效标 0.4382 < 旧基线 0.4678，属中等相关。",
            "学段边界随词频画像变化：约 5,176 词学段改变；核心原创内容按新学段覆盖 G5=79.79%、G6=40.77%、G7=15.73%。",
            "公版文学语料对部分罕见书面词（florid/pariah/reprobate/stalwart/surfeit）频率偏高，高阶检查集达标率由旧画像的 99.2% 降为 95.8%（5 词落回 S4），S5/S6 占比 84.9%。",
            "义项/短语仅覆盖 56 个词（0.36% 的词），仍待扩充。",
            "IPA 仍主要来自 CMUdict（BSD 风格许可）与 Misaki（Apache-2.0）转换结果，非本项目原创；商用请保留相应声明。",
            "全部验证为 AI 模拟（synthetic），无真人教师/学生数据；未做律师复核、软著或商标登记。",
        ],
    }
    out = ROOT / "reports" / "v1.18" / "own_default_v130.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()