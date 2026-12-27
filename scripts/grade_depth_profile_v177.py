"""v1.77 学段深度画像：三层教学目标 + 期望深度/充分度。

与 v1.76 画像并行存档，不覆盖 v1.76 报告；使用 lexical_overrides 修订层与
teaching_tiers_v177 三层分类，量化 depth / usage / recognition 三类目标。
"""
from __future__ import annotations
import csv, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cijie.exporters import preset_word_list  # noqa: E402
from cijie.grade_alignment import SCHOOL_PRESETS  # noqa: E402
from cijie.sdk import _phrase_index  # noqa: E402
from cijie.teaching_tiers_v177 import GRADE_BANDS, classify_teaching_tier, depth_adequacy, depth_demand  # noqa: E402
from cijie.lexical_overrides import effective_row  # noqa: E402

BAND_LABELS = {"G1": "小学低段（1–2 年级）", "G2": "小学中段（3–4 年级）", "G3": "小学高段（5–6 年级）",
               "G4": "初中（7–9 年级）", "G5": "高中（10–12 年级）", "G6": "大学基础 / 四六级核心", "G7": "学术与专业拓展"}


def rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def pct(a: int, b: int) -> float:
    return round(a / b * 100, 2) if b else 0.0


def mean(vals) -> float:
    return round(sum(vals) / len(vals), 4) if vals else 0.0


def main() -> int:
    lex = {r["word"].strip().lower(): r for r in rows(ROOT / "data" / "cijie_lexicon.tsv")}
    core = {r["word"].strip().lower() for r in rows(ROOT / "data" / "cijie_core_content.tsv")}
    usage, senses = {}, {}
    for r in rows(ROOT / "data" / "cijie_usage_notes.tsv"):
        w = r["word"].strip().lower(); usage[w] = usage.get(w, 0) + 1
    for r in rows(ROOT / "data" / "cijie_senses_phrases.tsv"):
        if r["type"] == "sense":
            w = r["text"].strip().lower(); senses[w] = senses.get(w, 0) + 1
    phrase_index = _phrase_index()
    phrases = {w: len({str(p.get("phrase", "")).lower() for p in ps}) for w, ps in phrase_index.items()}
    topics = {}
    for r in rows(ROOT / "data" / "cijie_word_topics.tsv"):
        topics[r["word"].strip().lower()] = topics.get(r["word"].strip().lower(), 0) + 1

    def metrics(words):
        rs = [dict(effective_row(lex[w]), word=w) for w in words if w in lex]
        n = len(rs)
        tiers = {"depth": [], "usage": [], "recognition": []}
        for r in rs:
            tiers[classify_teaching_tier(r)["tier"]].append(r)
        dw = [r["word"] for r in tiers["depth"]]
        uw = [r["word"] for r in tiers["usage"]]
        rw = [r["word"] for r in tiers["recognition"]]
        depth_sense = sum(1 for w in dw if senses.get(w, 0) > 0)
        depth_phrase = sum(1 for w in dw if phrases.get(w, 0) > 0)
        depth_both = sum(1 for w in dw if senses.get(w, 0) > 0 and phrases.get(w, 0) > 0)
        depth_usage = sum(1 for w in dw if usage.get(w, 0) > 0)
        usage_cov = sum(1 for w in uw if usage.get(w, 0) > 0)
        adequacy = [depth_adequacy(r, senses.get(r["word"], 0), phrases.get(r["word"], 0)) for r in tiers["depth"]]
        fully_adequate = sum(1 for a in adequacy if a["depth_adequacy"] >= 1.0)
        half_adequate = sum(1 for a in adequacy if a["depth_adequacy"] >= 0.5)
        missing_depth = sum(1 for a in adequacy if a["depth_gap_points"] > 0)
        return {
            "n_words": n,
            "depth_targets": len(dw), "usage_targets": len(uw), "recognition_targets": len(rw),
            "depth_usage_words": depth_usage, "depth_usage_coverage_pct": pct(depth_usage, len(dw)),
            "depth_sense_words": depth_sense, "depth_sense_coverage_pct": pct(depth_sense, len(dw)),
            "depth_phrase_words": depth_phrase, "depth_phrase_coverage_pct": pct(depth_phrase, len(dw)),
            "depth_both_words": depth_both, "depth_both_coverage_pct": pct(depth_both, len(dw)),
            "usage_target_words_with_usage": usage_cov, "usage_target_coverage_pct": pct(usage_cov, len(uw)),
            "depth_fully_adequate_words": fully_adequate, "depth_fully_adequate_pct": pct(fully_adequate, len(dw)),
            "depth_half_adequate_words": half_adequate, "depth_half_adequate_pct": pct(half_adequate, len(dw)),
            "depth_words_with_gap": missing_depth,
            "avg_depth_adequacy": mean([a["depth_adequacy"] for a in adequacy]),
            "avg_expected_senses": mean([a["expected_senses"] for a in adequacy]),
            "avg_expected_phrases": mean([a["expected_phrases"] for a in adequacy]),
            "avg_senses_per_depth_word": mean([senses.get(w, 0) for w in dw]),
            "avg_phrases_per_depth_word": mean([phrases.get(w, 0) for w in dw]),
            "legacy_all_word": {
                "usage_coverage_pct": pct(sum(1 for r in rs if usage.get(r["word"], 0) > 0), n),
                "sense_coverage_pct": pct(sum(1 for r in rs if senses.get(r["word"], 0) > 0), n),
                "phrase_coverage_pct": pct(sum(1 for r in rs if phrases.get(r["word"], 0) > 0), n),
            },
        }

    out = {
        "version": "1.77.0",
        "method": "three-tier teaching targets (depth/usage/recognition) + audited lexical override layer + heuristic expected depth (1-4 senses/phrases)",
        "synthetic": True, "human_review": False,
        "note": "三层分类、期望深度和充分度均为项目原创教学工程口径，不是官方课标，也未经真人/学生效度验证。",
        "presets": [], "grade_bands": [],
    }
    for name, cfg in SCHOOL_PRESETS.items():
        ws = [w.lower() for w in preset_word_list(name)]
        e = {"preset": name, "label": cfg.get("label", name), "target": cfg.get("target")}
        e.update(metrics(ws))
        out["presets"].append(e)
    for g in GRADE_BANDS:
        ws = [w for w, r in lex.items() if r.get("grade_band") == g]
        e = {"grade_band": g, "label": BAND_LABELS[g]}
        e.update(metrics(ws))
        out["grade_bands"].append(e)
    rep = ROOT / "reports" / "v1.18"
    (rep / "grade_depth_profile_v177.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = ["# 学段深度画像 v1.77.0（三层教学目标 + 深度充分度）", "",
          "> 口径：`depth` 为 noun/verb/adj 实词；`usage` 为副词/介词/连词等功能与话语词；`recognition` 为屈折/专名/缩写。`depth adequacy` 为对照原创期望深度（按词频与学段 1–4 条义项/短语）的达成比例；这是内部启发式，不是官方课标或常模。", "",
          "## 11 档预设", "", "| 预设 | 词数 | depth | usage | 义项覆盖 | 短语覆盖 | 两层都覆盖 | 充分度≥1 | 平均充分度 | usage 覆盖 |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for e in out["presets"]:
        md.append(f"| {e['preset']} | {e['n_words']} | {e['depth_targets']} | {e['usage_targets']} | {e['depth_sense_coverage_pct']}% | {e['depth_phrase_coverage_pct']}% | {e['depth_both_coverage_pct']}% | {e['depth_fully_adequate_pct']}% | {e['avg_depth_adequacy']} | {e['usage_target_coverage_pct']}% |")
    md += ["", "## G1–G7 原始学段带", "", "| 学段 | 词数 | depth | usage | 义项覆盖 | 短语覆盖 | 两层都覆盖 | 充分度≥1 | 平均充分度 | usage 覆盖 |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for e in out["grade_bands"]:
        md.append(f"| {e['grade_band']} | {e['n_words']} | {e['depth_targets']} | {e['usage_targets']} | {e['depth_sense_coverage_pct']}% | {e['depth_phrase_coverage_pct']}% | {e['depth_both_coverage_pct']}% | {e['depth_fully_adequate_pct']}% | {e['avg_depth_adequacy']} | {e['usage_target_coverage_pct']}% |")
    (ROOT / "docs" / "GRADE_DEPTH_PROFILE_v1.77.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"presets": len(out["presets"]), "grade_bands": len(out["grade_bands"])}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())