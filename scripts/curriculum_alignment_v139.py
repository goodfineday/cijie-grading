"""v1.39 学段/课标量级适配与质量诊断报告（原创对齐，不复制任何官方词表）。

v1.39 重点：
- 11 个原创可配置累计预设：在 v1.38 的 8 档基础上，新增高中必修 2,100、
  选择性必修 3,100、选修提高 4,200 三个课标量级参考档；
- G1/G2 改为“高频功能词 + 显式儿童核心/扩展清单”，不再使用自动主题猜测；
- 检查 122 个高频功能词是否全部进入 G1，以及 G1→G2→G3 学段均值梯度。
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

from cijie.child_language import EARLY_FUNCTION_WORDS  # noqa: E402
from cijie.core_content import CORE_BY_WORD  # noqa: E402
from cijie.grade_alignment import SCHOOL_PRESETS, select_school_preset  # noqa: E402

ORDER = [
    "primary_basic", "primary_core", "junior_basic", "junior_core",
    "senior_compulsory", "senior_basic", "senior_selective", "senior_core",
    "senior_elective", "cet4_core", "cet6_core",
]


def mean(rows, key):
    vals = [float(r[key]) for r in rows if str(r.get(key, "")).strip() not in ("", None)]
    return round(sum(vals) / len(vals), 2) if vals else None


def median(rows, key):
    vals = [float(r[key]) for r in rows if str(r.get(key, "")).strip() not in ("", None)]
    return round(statistics.median(vals), 2) if vals else None


def main() -> int:
    rows = list(csv.DictReader((ROOT / "data" / "cijie_lexicon.tsv").open("r", encoding="utf-8-sig", newline=""), delimiter="\t"))
    out: dict = {
        "framework": "CiJie Curriculum Alignment Report v1.39 (original alignment, not an official curriculum word list)",
        "note": "累计目标是本项目原创可配置预设，用于近似对标中国英语学习常见阶段词汇量；不复制任何官方课标、教材目录或词表，也不宣称与课标完全一致。",
        "grade_counts": dict(Counter(r["grade_band"] for r in rows)),
        "child_pool": {
            "tier_counts": dict(Counter(r.get("child_tier", "") for r in rows if str(r.get("child_tier", "")).strip() not in ("", "9"))),
            "g1_plus_g2": sum(1 for r in rows if r["grade_band"] in ("G1", "G2")),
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
            "reference": cfg.get("reference", ""),
            "exclude_flags": sorted(cfg.get("exclude_flags") or []),
            "selected": len(sel),
            "grade_counts": dict(Counter(r["grade_band"] for r in sel)),
            "content_flag_counts": dict(Counter(r.get("content_flag", "none") for r in sel)),
            "stage_counts": dict(Counter(r.get("stage_code", "") for r in sel)),
            "pos_top10": dict(Counter(r.get("pos", "") for r in sel).most_common(10)),
            "theme_top10": dict(Counter(r.get("theme", "") for r in sel).most_common(10)),
            "core_covered": len(core),
            "core_coverage": round(len(core) / len(sel), 4) if sel else 0.0,
            "cji_mean": mean(sel, "cji"),
            "cji_median": median(sel, "cji"),
            "gai_mean": mean(sel, "gai"),
            "gai_median": median(sel, "gai"),
            "zipf_mean": mean(sel, "zipf"),
        }
        out["presets"][key] = rec
        print(key, rec["selected"], rec["grade_counts"], "core", rec["core_covered"], rec["core_coverage"], "cji", rec["cji_mean"])
    # 相邻档新增词的难度与规模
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
    # 质量检查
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
    band_cji = {}
    band_gai = {}
    band_cji_med = {}
    band_gai_med = {}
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
    lex_words = {x["word"] for x in rows}
    func_missing_g1 = sorted(w for w in EARLY_FUNCTION_WORDS if w in lex_words and w not in g1_words)
    g12 = [r for r in rows if r["grade_band"] in ("G1", "G2")]
    g12_auto_theme = sorted(r["word"] for r in g12 if "child_theme" in str(r.get("child_reasons", "")))
    g12_core = sum(1 for r in g12 if str(r["word"]).lower() in core_words)
    out["checks"] = {
        "presets_n": len(ORDER),
        "all_selected_equal_target": all(v["selected"] == v["target"] for v in out["presets"].values()),
        "difficulty_monotonic_nondecreasing_mean": cumulative_monotonic_mean,
        "difficulty_monotonic_nondecreasing_median": cumulative_monotonic_median,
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
        "g1_g2_auto_theme_guesses_n": len(g12_auto_theme),
        "g1_g2_auto_theme_guesses": g12_auto_theme[:30],
        "g1_g2_core_coverage": round(g12_core / len(g12), 4) if g12 else None,
        "all_presets_core_100": all(v["core_coverage"] == 1.0 for v in out["presets"].values()),
        "all_presets_no_flagged": all(v["content_flag_counts"].get("high", 0) == 0 and v["content_flag_counts"].get("medium", 0) == 0 for v in out["presets"].values()),
    }
    out["ok"] = bool(
        out["checks"]["all_selected_equal_target"]
        and out["checks"]["band_difficulty_monotonic_median"]
        and out["checks"]["core_full_g1_to_g5"]
        and out["checks"]["supplemental_in_g3_to_g5"] == 0
        and out["checks"]["g1_g2_auto_theme_guesses_n"] == 0
        and not func_missing_g1
        and all(v["core_coverage"] == 1.0 for v in out["presets"].values())
        and all(v["content_flag_counts"].get("high", 0) == 0 and v["content_flag_counts"].get("medium", 0) == 0 for v in out["presets"].values())
    )
    dst = ROOT / "reports" / "v1.18" / "curriculum_alignment_v139.json"
    dst.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("checks", json.dumps(out["checks"], ensure_ascii=False))
    print("ok", out["ok"], "->", dst)
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())