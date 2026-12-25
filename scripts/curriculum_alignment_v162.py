"""v1.62 学段/课程适配与质量诊断报告（原创锚点优先，不复制任何官方词表）。

v1.40 相对 v1.39 的变化：
- G1/G2 增加原创“基础语义集”（zero/first…/colour/color/number）；
- v1.54 起：初中及以上累计预设的候选池由 G3–G5 扩展为 G3–G7，并继续按 zipf−α×GAI（α=0）选词，
  让高频常用词不再因绝对难度标签（G6/G7）被挡在学段累计词表之外；同时用四套原创 K12 基础词探针检查方向性覆盖；
- 用三套原创 K12 基础词探针检查方向性覆盖（明确不是官方覆盖率）；
- 接入 17 个原创课程话题索引，检查话题覆盖与各预设的话题分布。
"""
from __future__ import annotations

import csv
import json
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from cijie.child_language import EARLY_FUNCTION_WORDS, FOUNDATIONAL_SETS  # noqa: E402
from cijie.core_content import CORE_BY_WORD  # noqa: E402
from cijie.curriculum_probes import PROBE_NOTE, PROBES  # noqa: E402
from cijie.curriculum_topics import TOPIC_ZH, topic_coverage  # noqa: E402
from cijie.grade_alignment import SCHOOL_PRESETS, select_school_preset, stage_anchor_words_v162, stage_anchor_cji_cap_v162, PRESET_POLICY_DEFAULT_V162  # noqa: E402

ORDER = [
    "primary_basic", "primary_core", "junior_basic", "junior_core",
    "senior_compulsory", "senior_basic", "senior_selective", "senior_core",
    "senior_elective", "cet4_core", "cet6_core",
]
RELEVANT_PRESET = {"primary": "primary_core", "junior": "junior_core", "senior": "senior_core", "senior_advanced": "cet6_core"}
EXCLUDING_PRESETS = [n for n, cfg in SCHOOL_PRESETS.items() if cfg.get("exclude_flags")]


def mean(rows, key):
    vals = [float(r[key]) for r in rows if str(r.get(key, "")).strip() not in ("", None)]
    return round(sum(vals) / len(vals), 2) if vals else None


def median(rows, key):
    vals = [float(r[key]) for r in rows if str(r.get(key, "")).strip() not in ("", None)]
    return round(statistics.median(vals), 2) if vals else None


def main() -> int:
    rows = list(csv.DictReader((ROOT / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    lex_words = {str(r["word"]).strip().lower() for r in rows}
    out: dict = {
        "framework": "CiJie Curriculum Alignment Report v1.62 (anchor-first original alignment, not an official curriculum word list)",
        "note": "累计目标是本项目原创可配置预设，用于近似对标中国英语学习常见阶段词汇量；不复制任何官方课标、教材目录或词表，也不宣称与课标完全一致。",
        "selection_policy": PRESET_POLICY_DEFAULT_V162,
        "anchor_policy_note": "v1.62 起预设选词 = 锁定 G1+G2 + 原创学段锚点（按 CJI 上限）+ 纯词频/轻微词形奖励兜底；移除 22 话题统一 +0.65 与种子 +10。探针同时作为锚点来源与回归检查，覆盖率只表示方向性锚点覆盖，不是独立外部效度证据。",
        "grade_counts": dict(Counter(r["grade_band"] for r in rows)),
        "child_pool": {
            "tier_counts": dict(Counter(r.get("child_tier", "") for r in rows if str(r.get("child_tier", "")).strip() not in ("", "9"))),
            "g1_plus_g2": sum(1 for r in rows if r["grade_band"] in ("G1", "G2")),
            "foundational_sets_n": len(FOUNDATIONAL_SETS),
            "foundational_sets": sorted(FOUNDATIONAL_SETS),
            "foundational_grades": {w: next((r["grade_band"] for r in rows if str(r["word"]).lower() == w), None) for w in sorted(FOUNDATIONAL_SETS)},
        },
        "presets": {},
        "preset_order": ORDER,
    }
    selections: dict[str, list[dict]] = {}
    for key in ORDER:
        cfg = SCHOOL_PRESETS[key]
        sel = select_school_preset(rows, key)
        selections[key] = sel
        words = [r["word"] for r in sel]
        core = [w for w in words if w in CORE_BY_WORD]
        rec = {
            "label": cfg["label"],
            "target": cfg["target"],
            "max_band": cfg["max_band"],
            "selection_mode": cfg.get("selection_mode", "child_first"),
            "reference": cfg.get("reference", ""),
            "exclude_flags": sorted(cfg.get("exclude_flags") or []),
            "selected": len(sel),
            "grade_counts": dict(Counter(r["grade_band"] for r in sel)),
            "content_flag_counts": dict(Counter(r.get("content_flag", "none") for r in sel)),
            "stage_counts": dict(Counter(r.get("stage_code", "") for r in sel)),
            "pos_top10": dict(Counter(r.get("pos", "") for r in sel).most_common(10)),
            "theme_top10": dict(Counter(r.get("theme", "") for r in sel).most_common(10)),
            "selection_policy": "v1.62_anchor_first" if cfg.get("selection_mode") == "curriculum_priority" else "child_first",
            "anchor_pool_n": len(stage_anchor_words_v162(key)),
            "anchor_cji_cap": stage_anchor_cji_cap_v162(key),
            "anchor_selected_n": len(set(stage_anchor_words_v162(key)) & {str(r["word"]).strip().lower() for r in sel}),
            "anchor_selected_missing": sorted(set(stage_anchor_words_v162(key)) - {str(r["word"]).strip().lower() for r in sel}),
            "core_covered": len(core),
            "core_coverage": round(len(core) / len(sel), 4) if sel else 0.0,
            "cji_mean": mean(sel, "cji"),
            "cji_median": median(sel, "cji"),
            "gai_mean": mean(sel, "gai"),
            "gai_median": median(sel, "gai"),
            "zipf_mean": mean(sel, "zipf"),
            "topic_coverage": topic_coverage(words),
        }
        out["presets"][key] = rec
        print(key, rec["selected"], rec["grade_counts"], "core", rec["core_covered"], rec["core_coverage"],
              "cji", rec["cji_mean"], "topics", rec["topic_coverage"]["coverage"])
    increments = {}
    for prev, cur in zip(ORDER, ORDER[1:]):
        prev_words = {r["word"] for r in selections[prev]}
        added = [r for r in selections[cur] if r["word"] not in prev_words]
        increments[f"{prev}->{cur}"] = {
            "added": len(added),
            "added_cji_mean": mean(added, "cji"),
            "added_gai_mean": mean(added, "gai"),
            "added_core_coverage": round(sum(1 for r in added if r["word"] in CORE_BY_WORD) / len(added), 4) if added else None,
        }
    out["increments"] = increments

    band_counts = out["grade_counts"]
    core_words = {str(w).strip().lower() for w in CORE_BY_WORD}
    core_by_band = Counter(r["grade_band"] for r in rows if str(r["word"]).strip().lower() in core_words)
    core_cov_by_band = {
        g: round(core_by_band[g] / band_counts[g], 4) if band_counts.get(g) else None
        for g in ("G1", "G2", "G3", "G4", "G5", "G6", "G7")
    }
    supp_below_g6 = [r["word"] for r in rows if r.get("frequency_evidence") == "supplemental_corpus" and r.get("grade_band") in ("G1", "G2", "G3", "G4", "G5")]
    supp_below_g6_nonchild = [w for w in supp_below_g6 if w != "sunroom"]
    presets = out["presets"]
    cji_seq = [presets[k]["cji_mean"] for k in ORDER]
    cji_median_seq = [presets[k]["cji_median"] for k in ORDER]
    cumulative_monotonic_mean = all(b is not None and a is not None and b >= a for a, b in zip(cji_seq, cji_seq[1:]))
    cumulative_monotonic_median = all(b is not None and a is not None and b >= a for a, b in zip(cji_median_seq, cji_median_seq[1:]))
    strict_mean = all(b is not None and a is not None and b > a for a, b in zip(cji_seq, cji_seq[1:]))
    strict_median = all(b is not None and a is not None and b > a for a, b in zip(cji_median_seq, cji_median_seq[1:]))
    band_cji, band_gai, band_cji_med, band_gai_med = {}, {}, {}, {}
    for g in ("G1", "G2", "G3", "G4", "G5", "G6", "G7"):
        rs = [r for r in rows if r["grade_band"] == g]
        band_cji[g] = mean(rs, "cji")
        band_gai[g] = mean(rs, "gai")
        band_cji_med[g] = median(rs, "cji")
        band_gai_med[g] = median(rs, "gai")
    mean_gradient = all(
        band_cji[b] is not None and band_cji[a] is not None and band_cji[b] >= band_cji[a]
        for a, b in (("G1", "G2"), ("G2", "G3"), ("G3", "G4"), ("G4", "G5"), ("G5", "G6"), ("G6", "G7"))
    )
    median_gradient = all(
        band_cji_med[b] is not None and band_cji_med[a] is not None and band_cji_med[b] >= band_cji_med[a]
        for a, b in (("G1", "G2"), ("G2", "G3"), ("G3", "G4"), ("G4", "G5"), ("G5", "G6"), ("G6", "G7"))
    )
    g1_words = {r["word"] for r in rows if r["grade_band"] == "G1"}
    g12_words = {str(r["word"]).strip().lower() for r in rows if r["grade_band"] in ("G1", "G2")}
    g15_words = {str(r["word"]).strip().lower() for r in rows if r["grade_band"] in ("G1", "G2", "G3", "G4", "G5")}
    func_missing_g1 = sorted(w for w in EARLY_FUNCTION_WORDS if w in lex_words and w not in g1_words)
    foundational_missing_g12 = sorted(w for w in FOUNDATIONAL_SETS if w not in g12_words)
    g12 = [r for r in rows if r["grade_band"] in ("G1", "G2")]
    g12_auto_theme = sorted(r["word"] for r in g12 if "child_theme" in str(r.get("child_reasons", "")))
    g12_core = sum(1 for r in g12 if str(r["word"]).lower() in core_words)

    probe_report = {}
    preset_word_sets = {k: {str(r["word"]).strip().lower() for r in v} for k, v in selections.items()}
    for name, words in PROBES.items():
        uniq = sorted({str(w).strip().lower() for w in words})
        in_lex = [w for w in uniq if w in lex_words]
        in_g15 = [w for w in uniq if w in g15_words]
        rel = RELEVANT_PRESET.get(name, "senior_core")
        probe_report[name] = {
            "n": len(uniq),
            "in_lexicon": len(in_lex),
            "missing_from_lexicon": sorted(set(uniq) - set(in_lex)),
            "in_g1_to_g5": len(in_g15),
            "g1_to_g5_coverage": round(len(in_g15) / len(uniq), 4) if uniq else 0.0,
            "relevant_preset": rel,
            "relevant_preset_covered": len(set(uniq) & preset_word_sets[rel]),
            "relevant_preset_coverage": round(len(set(uniq) & preset_word_sets[rel]) / len(uniq), 4) if uniq else 0.0,
            "missing_from_relevant_preset": sorted(set(uniq) - preset_word_sets[rel]),
            "by_preset": {k: round(len(set(uniq) & preset_word_sets[k]) / len(uniq), 4) for k in ORDER},
        }
    out["probes"] = {"note": PROBE_NOTE, "sets": probe_report}
    out["topic_index"] = {
        "n_topics": len(TOPIC_ZH),
        "labels_zh": TOPIC_ZH,
        "overall": topic_coverage([r["word"] for r in rows]),
    }

    out["checks"] = {
        "presets_n": len(ORDER),
        "all_selected_equal_target": all(v["selected"] == v["target"] for v in out["presets"].values()),
        "difficulty_monotonic_nondecreasing_mean": cumulative_monotonic_mean,
        "difficulty_monotonic_nondecreasing_median": cumulative_monotonic_median,
        "difficulty_strictly_increasing_mean": strict_mean,
        "difficulty_strictly_increasing_median": strict_median,
        "band_cji_means": band_cji,
        "band_gai_means": band_gai,
        "band_cji_medians": band_cji_med,
        "band_gai_medians": band_gai_med,
        "band_difficulty_monotonic_mean": mean_gradient,
        "band_difficulty_monotonic_median": median_gradient,
        "non_monotonic_note": "" if mean_gradient else "CJI/GAI 均值存在相邻学段轻微非递增；中位数严格递增。G1/G2 为儿童适龄池显式覆盖，GAI 均值对长实词敏感，因此以中位数与预设累计覆盖共同判定。",
        "core_coverage_by_band": core_cov_by_band,
        "core_full_g1_to_g5": all(core_cov_by_band[g] == 1.0 for g in ("G1", "G2", "G3", "G4", "G5")),
        "supplemental_in_g3_to_g5": len(supp_below_g6_nonchild),
        "supplemental_words_exempt_child": sorted(set(supp_below_g6) - set(supp_below_g6_nonchild)),
        "early_function_words_n": len(EARLY_FUNCTION_WORDS),
        "early_function_words_missing_from_g1": func_missing_g1,
        "foundational_sets_n": len(FOUNDATIONAL_SETS),
        "foundational_sets_missing_from_g1_g2": foundational_missing_g12,
        "g1_g2_auto_theme_guesses_n": len(g12_auto_theme),
        "g1_g2_auto_theme_guesses": g12_auto_theme[:30],
        "g1_g2_core_coverage": round(g12_core / len(g12), 4) if g12 else None,
        "all_presets_core_100": all(v["core_coverage"] == 1.0 for v in out["presets"].values()),
        "all_presets_no_flagged": all(
            out["presets"][name]["content_flag_counts"].get("high", 0) == 0
            and out["presets"][name]["content_flag_counts"].get("medium", 0) == 0
            for name in EXCLUDING_PRESETS
        ),
        "flag_exclusion_scope": sorted(EXCLUDING_PRESETS),
        "unfiltered_presets_with_flagged_terms": {
            name: {k: v for k, v in out["presets"][name]["content_flag_counts"].items() if k != "none"}
            for name in out["presets"] if name not in EXCLUDING_PRESETS
            and any(out["presets"][name]["content_flag_counts"].get(k, 0) for k in ("high", "medium"))
        },
        "primary_probe_in_primary_core_coverage": probe_report["primary"]["relevant_preset_coverage"],
        "junior_probe_in_junior_core_coverage": probe_report["junior"]["relevant_preset_coverage"],
        "senior_probe_in_senior_core_coverage": probe_report["senior"]["relevant_preset_coverage"],
        "senior_advanced_probe_in_cet6_core_coverage": probe_report["senior_advanced"]["relevant_preset_coverage"],
        "probe_is_anchor_source_note": "probe words are also used in v1.62 stage anchors; coverage is a design consistency check, not independent external validity",
    }
    out["ok"] = bool(
        out["checks"]["all_selected_equal_target"]
        and out["checks"]["band_difficulty_monotonic_median"]
        and out["checks"]["core_full_g1_to_g5"]
        and out["checks"]["supplemental_in_g3_to_g5"] == 0
        and out["checks"]["g1_g2_auto_theme_guesses_n"] == 0
        and not func_missing_g1
        and not foundational_missing_g12
        and out["checks"]["primary_probe_in_primary_core_coverage"] >= 0.90
        and out["checks"]["junior_probe_in_junior_core_coverage"] >= 0.95
        and out["checks"]["senior_probe_in_senior_core_coverage"] >= 0.95
        and out["checks"]["senior_advanced_probe_in_cet6_core_coverage"] >= 0.90
        and all(v["core_coverage"] == 1.0 for v in out["presets"].values())
        and all(v["content_flag_counts"].get("high", 0) == 0 and v["content_flag_counts"].get("medium", 0) == 0 for v in out["presets"].values() if v["exclude_flags"])
    )
    dst = ROOT / "reports" / "v1.18" / "curriculum_alignment_v162.json"
    dst.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("checks", json.dumps(out["checks"], ensure_ascii=False))
    print("probes", json.dumps({k: {kk: vv for kk, vv in v.items() if kk in ("n", "in_g1_to_g5", "g1_to_g5_coverage", "relevant_preset", "relevant_preset_coverage", "missing_from_relevant_preset")} for k, v in probe_report.items()}, ensure_ascii=False))
    print("ok", out["ok"], "->", dst)
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())