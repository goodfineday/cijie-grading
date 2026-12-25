"""v1.42 外部方向性验证 + AI 模拟教师面板（非真人）。

重要边界：
- 这里的“验证”不是人类外部效标；四套探针是本项目原创方向性探针，
  不是任何官方课标词表。
- “AI 模拟教师面板”是由三个确定性的启发式评分者模拟教师视角，
  用于发现排序异常与一致性，不得写成真人研究。
"""

from __future__ import annotations

import csv
import json
import math
import random
from pathlib import Path

from cijie.curriculum_probes import PROBES
from cijie.grade_alignment import SCHOOL_PRESETS, select_school_preset

ROOT = Path(__file__).resolve().parent.parent


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def rankdata(xs: list[float]) -> list[float]:
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    ranks = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def spearman(a: list[float], b: list[float]) -> float:
    if len(a) < 2:
        return 0.0
    ra, rb = rankdata(a), rankdata(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return round(num / den, 4) if den else 0.0


def main() -> int:
    rows = read_tsv(ROOT / "data" / "cijie_lexicon.tsv")
    by_word = {r["word"].strip().lower(): r for r in rows}

    probe_sets: dict[str, list[str]] = {k: [w.strip().lower() for w in v] for k, v in PROBES.items()}
    unique = sorted(set().union(*[set(v) for v in probe_sets.values()]))

    # 确定性 500 词样本：按探针分层抽取，保持原始顺序可复现。
    rng = random.Random(20261224)
    sample: list[str] = []
    per_set = {"primary": 160, "junior": 110, "senior": 120, "senior_advanced": 110}
    seen: set[str] = set()
    for k, n in per_set.items():
        pool = [w for w in probe_sets[k] if w in by_word]
        rng.shuffle(pool)
        for w in pool:
            if w not in seen and len(sample) < 500:
                sample.append(w)
                seen.add(w)
                if sum(1 for x in sample if x in set(pool)) >= n:
                    break
    for w in unique:
        if len(sample) >= 500:
            break
        if w in by_word and w not in seen:
            sample.append(w)
            seen.add(w)
    sample = sample[:500]

    # 模拟教师面板：三个确定性的启发式“评分者”，只作一致性诊断。
    def r1_frequency(r: dict[str, str]) -> float:
        return float(r.get("zipf") or 0.0)

    def r2_form(r: dict[str, str]) -> float:
        syl = float(r.get("syllable_count") or 1.0)
        opacity = float(r.get("opacity") or 0.5)
        return 10.0 - syl * 0.8 - len(r["word"]) * 0.12 - opacity * 2.0

    def r3_curriculum(r: dict[str, str]) -> float:
        band = r.get("grade_band", "G1")
        order = {"G1": 1, "G2": 2, "G3": 3, "G4": 4, "G5": 5, "G6": 6, "G7": 7}
        return float(order.get(band, 4))

    panel = []
    for w in sample:
        r = by_word[w]
        panel.append(
            {
                "word": w,
                "rater_frequency": round(r1_frequency(r), 4),
                "rater_form": round(r2_form(r), 4),
                "rater_curriculum": round(r3_curriculum(r), 4),
                "cji": float(r.get("cji") or 0.0),
                "grade_band": r.get("grade_band", ""),
                "stage_code": r.get("stage_code", ""),
            }
        )
    cji = [x["cji"] for x in panel]
    corr = {
        "frequency_vs_cji": spearman([x["rater_frequency"] for x in panel], cji),
        "form_vs_cji": spearman([x["rater_form"] for x in panel], cji),
        "curriculum_vs_cji": spearman([x["rater_curriculum"] for x in panel], cji),
    }

    probe_report = {}
    for k, words in probe_sets.items():
        relevant = {
            "primary": "primary_core",
            "junior": "junior_core",
            "senior": "senior_core",
            "senior_advanced": "cet6_core",
        }[k]
        selected = {str(r["word"]).strip().lower() for r in select_school_preset(rows, relevant)}
        in_lex = [w for w in words if w in by_word]
        in_preset = [w for w in in_lex if w in selected]
        probe_report[k] = {
            "n": len(words),
            "in_lexicon": len(in_lex),
            "relevant_preset": relevant,
            "in_relevant_preset": len(in_preset),
            "coverage": round(len(in_preset) / len(words), 4) if words else 0.0,
        }

    report = {
        "version": "1.46.0",
        "review_type": "ai_simulated_panel_not_human",
        "human_review": False,
        "synthetic": True,
        "gold_sample": {
            "n": len(sample),
            "seed": 20261224,
            "note": "500 词分层样本来自四套原创方向性探针，不是官方课标词表，也不是真人标注金标准。",
        },
        "panel_correlations": corr,
        "panel_interpretation": {
            "note": "模拟面板相关性只用于内部一致性诊断；与 CJI 高相关不代表外部效度。",
            "frequency_rater": "以自有词频 zipf 为主要线索",
            "form_rater": "以音节数、词长、透明度为线索",
            "curriculum_rater": "以学段带位为线索",
        },
        "probes": probe_report,
        "presets_n": len(SCHOOL_PRESETS),
        "honest_boundary": [
            "不是真人研究，报告中的 synthetic=true 与 human_review=false 必须保留。",
            "四套探针是原创方向性自检，不能宣称官方课标覆盖率。",
            "模拟面板使用词库已有特征，存在循环性，不能替代独立外部效标。",
        ],
    }
    out = ROOT / "reports" / "v1.18" / "external_validation_v146.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())